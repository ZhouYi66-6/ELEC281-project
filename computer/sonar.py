#!/usr/bin/env python3
"""Local sonar viewer. Simulation uses only Python 3.9+ standard libraries."""
import argparse
import csv
import json
import math
from pathlib import Path
import queue
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

FIELDS = "timestamp_ms,scan_id,angle_deg,distance_cm,status".split(",")
STATUSES = {"VALID", "NO_ECHO", "OUT_OF_RANGE", "ECHO_HIGH"}
COMMANDS = {"SCAN", "RANGE", "STOP"}
MAX_LINE = 256


def parse_record(line):
    """Return a validated measurement, or None for comments/CSV headers."""
    line = line.strip()
    if not line or line.startswith("#") or line == ",".join(FIELDS):
        return None
    parts = line.split(",")
    if len(parts) != 5:
        raise ValueError("Expected five CSV fields")
    stamp, scan, angle = (int(value) for value in parts[:3])
    status = parts[4]
    if not (0 <= stamp <= 0xFFFFFFFF and 0 <= scan <= 0xFFFFFFFF and 0 <= angle <= 180):
        raise ValueError("Invalid timestamp, scan ID or angle")
    if status not in STATUSES:
        raise ValueError("Unknown measurement status")
    distance = float(parts[3]) if parts[3] else None
    if status == "VALID":
        if distance is None or not math.isfinite(distance) or not 2 <= distance <= 400:
            raise ValueError("Invalid valid distance")
    elif distance is not None:
        raise ValueError("Invalid readings must have an empty distance field")
    return dict(zip(FIELDS, [stamp, scan, angle, distance, status]))


class LineBuffer:
    """Keep partial serial lines across read timeouts; discard overlong lines."""
    def __init__(self):
        self.buffer = bytearray()
        self.discarding = False

    def feed(self, chunk):
        lines = []
        for byte in chunk:
            if byte == 10:
                if not self.discarding:
                    try:
                        lines.append(self.buffer.decode("ascii").rstrip("\r"))
                    except UnicodeDecodeError:
                        lines.append("INVALID_SERIAL_BYTES")
                self.buffer.clear()
                self.discarding = False
            elif not self.discarding:
                self.buffer.append(byte)
                if len(self.buffer) > MAX_LINE:
                    self.buffer.clear()
                    self.discarding = True
                    lines.append("OVERLONG_SERIAL_LINE")
        return lines


class RadarState:
    def __init__(self, source, ttl=6.5, clock=time.monotonic):
        self.source = source
        self.ttl = ttl
        self.clock = clock
        self.lock = threading.Lock()
        self.connected = False
        self.message = "Starting"
        self.mode = "IDLE"
        self.points = {}
        self.recent = []
        self.last_received = None
        self.last_stamp = None
        self.last_scan = None
        self.latest = None
        self.total = 0
        self.valid = 0
        self.malformed = 0

    def link(self, connected, message):
        with self.lock:
            self.connected = connected
            self.message = message
            self.points.clear()
            self.recent.clear()
            self.latest = None
            self.last_received = self.last_stamp = self.last_scan = None
            self.mode = "UNKNOWN" if connected else "IDLE"

    def ingest(self, line):
        if line.startswith("#SESSION,"):
            mode = line.split(",", 1)[1]
            if mode in COMMANDS:
                with self.lock:
                    self.mode = mode
                    self.points.clear()
                    self.recent.clear()
                    self.latest = None
                    self.last_received = self.last_stamp = self.last_scan = None
            return None
        try:
            record = parse_record(line)
        except (ValueError, OverflowError):
            with self.lock:
                self.malformed += 1
            return None
        if record is None:
            return None
        now = self.clock()
        with self.lock:
            stamp = record["timestamp_ms"]
            # An uptime decrease means reboot unless it is the 32-bit rollover.
            rollover = self.last_stamp is not None and self.last_stamp > 0xF0000000 and stamp < 0x10000000
            if self.last_stamp is not None and stamp < self.last_stamp and not rollover:
                self.points.clear()
                self.recent.clear()
            self.last_stamp = stamp
            self.last_scan = record["scan_id"]
            self.last_received = now
            self.latest = record
            self.recent = ([record] + self.recent)[:8]
            self.total += 1
            angle = record["angle_deg"]
            if record["status"] == "VALID":
                self.valid += 1
                self.points[angle] = {**record, "received_at": now}
            else:
                # A new invalid reading cannot keep an old point at this angle alive.
                self.points.pop(angle, None)
        return record

    def snapshot(self):
        now = self.clock()
        with self.lock:
            age = None if self.last_received is None else now - self.last_received
            fresh = self.connected and age is not None and age < 2.0
            self.points = {angle: point for angle, point in self.points.items()
                           if now - point["received_at"] < self.ttl}
            if not self.connected:
                status = "DISCONNECTED"
            elif self.mode == "STOP":
                status = "STOPPED"
            elif age is None:
                status = "WAITING FOR DATA"
            else:
                status = "LIVE" if fresh else "DATA STALE"
            points = [{**{k: v for k, v in p.items() if k != "received_at"},
                       "age_s": round(now - p["received_at"], 2)}
                      for p in self.points.values()] if fresh else []
            return {"source": self.source, "status": status, "mode": self.mode,
                    "message": self.message, "points": points,
                    "latest": self.latest if fresh else None, "recent": list(self.recent),
                    "age_s": None if age is None else round(age, 2),
                    "ttl_s": self.ttl, "total": self.total, "valid": self.valid,
                    "malformed": self.malformed}


class Recorder:
    def __init__(self, filename, source):
        self.file = None
        self.writer = None
        self.source = source
        if filename:
            path = Path(filename)
            path.parent.mkdir(parents=True, exist_ok=True)
            self.file = path.open("x", newline="", encoding="utf-8")
            self.writer = csv.writer(self.file)
            self.writer.writerow(["host_utc", "source"] + FIELDS)
            self.file.flush()

    def write(self, record):
        if self.writer and record:
            self.writer.writerow([datetime.now(timezone.utc).isoformat(), self.source] +
                                 [record[field] if record[field] is not None else "" for field in FIELDS])
            self.file.flush()

    def close(self):
        if self.file:
            self.file.close()


def serial_worker(port, state, commands, stop, recorder):
    import serial
    while not stop.is_set():
        try:
            with serial.Serial(port, 115200, timeout=0.1, write_timeout=0.5, exclusive=True) as device:
                # Reconnection never replays old movement commands.
                while not commands.empty():
                    try:
                        commands.get_nowait()
                    except queue.Empty:
                        break
                state.link(True, f"USB serial: {port}. Select a mode to start.")
                device.write(b"STOP\n")
                framer = LineBuffer()
                while not stop.is_set():
                    try:
                        command = commands.get_nowait()
                    except queue.Empty:
                        command = None
                    if command:
                        device.write((command + "\n").encode("ascii"))
                    chunk = device.read(min(max(device.in_waiting, 1), 1024))
                    for line in framer.feed(chunk):
                        recorder.write(state.ingest(line))
                # Best effort only; board power/disconnection may prevent delivery.
                device.write(b"STOP\n")
        except (serial.SerialException, OSError) as error:
            state.link(False, f"Serial unavailable: {error}. Retrying; check cable and close other monitors.")
            stop.wait(1.0)


def simulation_worker(state, commands, stop, recorder):
    state.link(True, "Generated data only. No physical sensor is connected.")
    mode, angle, direction, scan_id = "SCAN", 30, 1, 0
    state.ingest("#SESSION,SCAN")
    started = time.monotonic()
    while not stop.is_set():
        try:
            command = commands.get_nowait()
        except queue.Empty:
            command = None
        if command:
            mode, angle, direction, scan_id = command, 90 if command == "RANGE" else 30, 1, 0
            state.ingest("#SESSION," + mode)
        if mode == "STOP":
            stop.wait(0.05)
            continue
        elapsed = time.monotonic() - started
        target_angle = 90 + 25 * math.sin(elapsed / 4)
        # The target disappears for eight seconds in each 24-second period.
        present = elapsed % 24 < 16
        distance = 70 + 15 * math.sin(elapsed / 3)
        valid = present and abs(angle - target_angle) < 10
        value = f"{distance:.1f}" if valid else ""
        status = "VALID" if valid else "NO_ECHO"
        line = f"{int(elapsed * 1000)},{scan_id},{angle},{value},{status}"
        recorder.write(state.ingest(line))
        if mode == "SCAN":
            if angle == 150:
                direction = -1
            elif angle == 30 and direction < 0:
                direction = 1
                scan_id += 1
            angle += direction * 5
        stop.wait(0.1)


def make_handler(state, commands):
    page = Path(__file__).with_name("radar.html").read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def respond(self, code, body, content_type="application/json; charset=utf-8"):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/":
                self.respond(200, page, "text/html; charset=utf-8")
            elif path == "/api/state":
                self.respond(200, json.dumps(state.snapshot(), allow_nan=False).encode())
            else:
                self.respond(404, b'{"error":"Not found"}')

        def do_POST(self):
            # Commands come only from this local viewer, not other websites.
            expected = {f"http://127.0.0.1:{self.server.server_port}",
                        f"http://localhost:{self.server.server_port}"}
            if self.headers.get("Origin") not in expected:
                self.respond(403, b'{"error":"Use the local viewer"}')
                return
            if self.path != "/api/command":
                self.respond(404, b'{"error":"Not found"}')
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 64:
                    raise ValueError("Invalid command length")
                command = self.rfile.read(length).decode("ascii").strip()
                if command not in COMMANDS:
                    raise ValueError("Unknown command")
                with state.lock:
                    if not state.connected:
                        self.respond(409, b'{"error":"Serial is disconnected"}')
                        return
                # Only the most recent user command matters; STOP cannot sit
                # behind a backlog of earlier requests.
                while not commands.empty():
                    try:
                        commands.get_nowait()
                    except queue.Empty:
                        break
                commands.put_nowait(command)
                self.respond(202, b'{"message":"Command queued; wait for board acknowledgement"}')
            except (ValueError, UnicodeError):
                self.respond(400, b'{"error":"Invalid command"}')

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--simulate", action="store_true", help="Use clearly labelled generated data")
    source.add_argument("--port", help="Explicit serial device, e.g. /dev/cu.usbmodemXXXX or COM3")
    source.add_argument("--list-ports", action="store_true", help="List ports without opening them")
    parser.add_argument("--http-port", type=int, default=8765)
    parser.add_argument("--ttl", type=float, default=6.5, help="Detection expiry seconds; tune against measured cycle time")
    parser.add_argument("--record", help="New CSV filename; existing files are never overwritten")
    args = parser.parse_args()
    if not math.isfinite(args.ttl) or args.ttl <= 0 or not 1 <= args.http_port <= 65535:
        parser.error("Use a positive finite TTL and an HTTP port from 1 to 65535")
    if not args.simulate:
        try:
            import serial.tools.list_ports
        except ImportError:
            parser.error("Install requirements.txt in a virtual environment, or use --simulate")
        if args.list_ports:
            for port in serial.tools.list_ports.comports():
                print(f"{port.device}\t{port.description}\t{port.hwid}")
            return
        if not args.port:
            parser.error("Select --simulate, --list-ports, or --port DEVICE")
    state = RadarState("SIMULATION" if args.simulate else "HARDWARE", args.ttl)
    try:
        recorder = Recorder(args.record, state.source)
    except OSError as error:
        parser.error(f"Cannot create a new recording: {error}")
    stop = threading.Event()
    commands = queue.Queue()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.http_port), make_handler(state, commands))
    except OSError as error:
        recorder.close()
        parser.error(f"Cannot start local viewer: {error}")
    worker = threading.Thread(target=simulation_worker if args.simulate else serial_worker,
                              args=(state, commands, stop, recorder) if args.simulate else
                                   (args.port, state, commands, stop, recorder), daemon=True)
    worker.start()
    print(f"{state.source}: http://127.0.0.1:{args.http_port}", flush=True)
    print("Ctrl+C stops the server. In hardware mode, press Stop in the viewer first.", flush=True)
    try:
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        worker.join(timeout=2)
        server.server_close()
        recorder.close()


if __name__ == "__main__":
    main()
