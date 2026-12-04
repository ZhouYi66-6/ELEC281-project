"""Host-side checks for data validity, stale data and serial framing."""
import json
from pathlib import Path
import tempfile
import unittest

from sonar import LineBuffer, RadarState, Recorder, parse_record


class ProtocolTests(unittest.TestCase):
    def test_valid_and_missing_echo(self):
        self.assertEqual(parse_record("120,0,90,45.5,VALID")["distance_cm"], 45.5)
        self.assertIsNone(parse_record("120,0,90,,NO_ECHO")["distance_cm"])
        self.assertIsNone(parse_record("#SESSION,SCAN"))

    def test_reject_malformed_or_misleading_data(self):
        for line in ["0,0,90,nan,VALID", "0,0,90,inf,VALID", "0,0,90,0,VALID",
                     "0,0,90,45,NO_ECHO", "0,0,90,,VALID", "-1,0,90,45,VALID",
                     "0,0,181,45,VALID", "0,0,90,45,UNKNOWN", "broken"]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                parse_record(line)

    def test_partial_and_overlong_serial_lines(self):
        framer = LineBuffer()
        self.assertEqual(framer.feed(b"12,0,90,"), [])
        self.assertEqual(framer.feed(b"50,VALID\r\n"), ["12,0,90,50,VALID"])
        self.assertEqual(framer.feed(b"x" * 300), ["OVERLONG_SERIAL_LINE"])
        self.assertEqual(framer.feed(b"more\n1,0,90,,NO_ECHO\n"), ["1,0,90,,NO_ECHO"])


class StateTests(unittest.TestCase):
    def setUp(self):
        self.now = 0.0
        self.state = RadarState("HARDWARE", ttl=5, clock=lambda: self.now)
        self.state.link(True, "test")
        self.state.ingest("#SESSION,SCAN")

    def test_invalid_update_removes_old_detection(self):
        self.state.ingest("1,0,90,40,VALID")
        self.assertEqual(len(self.state.snapshot()["points"]), 1)
        self.state.ingest("2,0,90,,NO_ECHO")
        self.assertEqual(self.state.snapshot()["points"], [])

    def test_expiry_while_other_angles_keep_updating(self):
        self.state.ingest("1,0,90,40,VALID")
        self.now = 5.1
        self.state.ingest("5101,1,95,50,VALID")
        self.assertEqual([p["angle_deg"] for p in self.state.snapshot()["points"]], [95])

    def test_stale_connection_clears_live_display(self):
        self.state.ingest("1,0,90,40,VALID")
        self.now = 2.1
        snapshot = self.state.snapshot()
        self.assertEqual(snapshot["status"], "DATA STALE")
        self.assertEqual(snapshot["points"], [])
        self.assertIsNone(snapshot["latest"])
        self.state.link(False, "unplugged")
        self.assertEqual(self.state.snapshot()["status"], "DISCONNECTED")

    def test_session_and_reboot_clear_old_points(self):
        self.state.ingest("1000,1,30,40,VALID")
        self.state.ingest("1,0,90,50,VALID")
        self.assertEqual([p["angle_deg"] for p in self.state.snapshot()["points"]], [90])
        self.state.ingest("#SESSION,STOP")
        self.assertEqual(self.state.snapshot()["status"], "STOPPED")
        self.assertEqual(self.state.snapshot()["points"], [])

    def test_millis_rollover_does_not_clear_other_points(self):
        self.state.ingest("4294967290,1,30,40,VALID")
        self.state.ingest("10,1,35,50,VALID")
        self.assertEqual(len(self.state.snapshot()["points"]), 2)

    def test_bad_data_count_and_json(self):
        self.state.ingest("0,0,90,nan,VALID")
        self.assertEqual(self.state.snapshot()["malformed"], 1)
        json.dumps(self.state.snapshot(), allow_nan=False)

    def test_recording_preserves_source_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "measurements.csv"
            recorder = Recorder(path, "SIMULATION")
            recorder.write(parse_record("1,0,90,,NO_ECHO"))
            recorder.close()
            self.assertIn(",SIMULATION,1,0,90,,NO_ECHO", path.read_text())
            with self.assertRaises(FileExistsError):
                Recorder(path, "HARDWARE")


if __name__ == "__main__":
    unittest.main()
