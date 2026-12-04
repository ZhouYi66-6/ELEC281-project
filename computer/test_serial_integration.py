"""Exercise the real pySerial reader using a virtual terminal, not a board."""
import os
import queue
import select
import threading
import time
import unittest

try:
    import serial
except ImportError:
    serial = None

from sonar import RadarState, Recorder, serial_worker


@unittest.skipUnless(os.name == "posix" and serial is not None,
                     "Virtual serial check requires macOS/Linux and pySerial")
class SerialIntegrationTests(unittest.TestCase):
    def test_commands_fragmented_readings_and_cable_loss(self):
        import pty
        master, slave = pty.openpty()
        state = RadarState("HARDWARE")
        commands = queue.Queue()
        stop = threading.Event()
        worker = threading.Thread(target=serial_worker,
                                  args=(os.ttyname(slave), state, commands, stop, Recorder(None, "HARDWARE")),
                                  daemon=True)

        def wait_for(predicate):
            deadline = time.monotonic() + 3
            while time.monotonic() < deadline:
                if predicate():
                    return
                stop.wait(0.01)
            self.fail("Serial worker did not reach the expected state")

        def read_command():
            result = bytearray()
            deadline = time.monotonic() + 3
            while time.monotonic() < deadline:
                ready, _, _ = select.select([master], [], [], 0.1)
                if ready:
                    result.extend(os.read(master, 1024))
                    if b"\n" in result:
                        return bytes(result)
            self.fail("No serial command received")

        worker.start()
        try:
            self.assertIn(b"STOP\n", read_command())
            os.write(master, b"#SESSION,STOP\n")
            wait_for(lambda: state.snapshot()["status"] == "STOPPED")
            commands.put("SCAN")
            self.assertIn(b"SCAN\n", read_command())
            os.write(master, b"#SESSION,SCAN\n100,0,90,")
            stop.wait(0.15)  # Force a serial read timeout inside the CSV record.
            os.write(master, b"45.5,VALID\n")
            wait_for(lambda: state.snapshot()["total"] == 1)
            self.assertEqual(state.snapshot()["points"][0]["distance_cm"], 45.5)
            os.write(master, b"200,0,90,,NO_ECHO\n")
            wait_for(lambda: state.snapshot()["total"] == 2)
            self.assertEqual(state.snapshot()["points"], [])
            os.close(master)
            master = None
            wait_for(lambda: state.snapshot()["status"] == "DISCONNECTED")
        finally:
            stop.set()
            worker.join(timeout=3)
            if master is not None:
                os.close(master)
            os.close(slave)
        self.assertFalse(worker.is_alive())


if __name__ == "__main__":
    unittest.main()
