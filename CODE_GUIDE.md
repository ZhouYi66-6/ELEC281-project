# Running the sonar code

First software version, 4 December 2026. Hardware: Arduino UNO R4 WiFi, HC-SR04 and SG90-labelled positional servo. All software comments and interface text are in English.

## Files

| File | Purpose |
| --- | --- |
| [firmware/sonar/sonar.ino](firmware/sonar/sonar.ino) | Arduino ranging, scan scheduling and serial commands |
| [computer/sonar.py](computer/sonar.py) | Serial reader, data validation, CSV recording and local web server |
| [computer/radar.html](computer/radar.html) | Computer display and scan controls |
| [computer/test_sonar.py](computer/test_sonar.py) | Host protocol and data-ageing tests |
| [computer/test_serial_integration.py](computer/test_serial_integration.py) | Real pySerial reader tested against a virtual terminal |

## Preview without hardware

Use Python 3.9 or later. From the project folder:

```sh
python3 computer/sonar.py --simulate
```

Open http://127.0.0.1:8765 in a browser. No Python packages are needed for simulation. The yellow SIMULATION banner identifies generated data. A target moves across the sector, disappears for eight seconds, and then returns. Try Start scan, Stationary and Stop. This exercises the display, not physical sensor accuracy.

Press Ctrl+C in the terminal to close the server. If port 8765 is occupied, add `--http-port 8766` and open the address printed by the program.

## Prepare and upload the Arduino sketch

Check the current [wiring guide](hardware/uno-r4-physical-wiring.png) and the [power design notes](README.md#power-integrity-and-drawing-limitations). The code uses these standard UNO digital pins:

| Connection | Pin |
| --- | --- |
| HC-SR04 TRIG | D7 |
| HC-SR04 ECHO | D8 |
| Servo signal | D9 |

Keep sensor and servo on the checked external 5V supply, UNO on USB, and connect common ground. Do not join the external +5V output to UNO 5V, 3V3 or VIN. Decoupling, supply capability, mounting and cable clearance still need physical checks.

1. Install Arduino IDE from the [official website](https://www.arduino.cc/en/software).
2. In Boards Manager, install `Arduino UNO R4 Boards` by Arduino. Select `Arduino UNO R4 WiFi`, not an AVR Uno or ESP32 board.
3. In Library Manager, install `Servo` by Arduino. Its supported architectures include the UNO R4 Renesas core.
4. Open `firmware/sonar/sonar.ino`, select the actual USB port and click Verify.
5. Upload when the board and wiring have been checked. Uploading replaces the current program on that UNO.

The sketch starts IDLE with no servo pulses and no measurements. It does not start sweeping automatically. The code generation step itself does not upload anything to a board.

With Arduino CLI already installed, the equivalent build commands are:

```sh
arduino-cli core update-index
arduino-cli core install arduino:renesas_uno
arduino-cli lib install "Servo@1.3.0"
arduino-cli compile --fqbn arduino:renesas_uno:unor4wifi firmware/sonar
```

On the development Mac, tools are isolated in the ignored `.tools/arduino/` folder. The verified local build command is:

```sh
.tools/arduino/bin/arduino-cli compile --fqbn arduino:renesas_uno:unor4wifi --config-file .tools/arduino/arduino-cli.yaml --build-path build/sonar firmware/sonar
```

This local configuration contains this Mac's paths; other teammates should use their own Arduino IDE or CLI installation. On 4 December 2026, compilation passed with Arduino CLI 1.6.0, `arduino:renesas_uno` 1.6.0 and Servo 1.3.0: 56,140 bytes of program storage and 7,184 bytes of global RAM. The subsequent first upload to the identified UNO and STOP acknowledgement are recorded in [LOG.md](LOG.md). Physical measurement tests remain pending.

## Connect the real display

Create a Python virtual environment in the project folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r computer/requirements.txt
python computer/sonar.py --list-ports
```

On Windows, activate with `.venv\Scripts\activate` instead. The only Python dependency for hardware operation is pySerial 3.5.

Close Arduino Serial Monitor and any other program using the selected port. Replace the example device below with the actual listed UNO port:

```sh
python computer/sonar.py --port /dev/cu.usbmodemXXXX
```

On Windows, a device may be named `COM3`. The program does not guess which port is the board. Open the printed local URL; hardware mode is labelled HARDWARE — USB SERIAL. It never silently switches to simulated data.

Start with Stationary. This attaches the servo and commands 90 degrees; it is not a guarantee that the physical sensor points straight ahead. Compare valid readings against a ruler with a flat target before selecting Start scan. Scan uses commanded angles 30 to 150 in 5-degree steps. Stop ends measurements and detaches servo control pulses, but does not remove power or mechanically lock the servo.

The server sends STOP when it opens or reconnects the serial port. Movement commands are not replayed after reconnecting; select a mode again. Closing a browser tab alone does not stop a scan. Press Stop before closing the server. Shutdown attempts STOP, but cannot guarantee delivery if the cable or power has already failed.

## Serial protocol and behaviour

At 115200 baud, send one uppercase command followed by a newline:

```text
SCAN
RANGE
STOP
```

Each accepted command starts a session and returns `#SESSION,SCAN`, `#SESSION,RANGE` or `#SESSION,STOP`, followed by a CSV header. Measurement lines have five fields:

```text
timestamp_ms,scan_id,angle_deg,distance_cm,status
1200,0,90,42.5,VALID
1310,0,95,,NO_ECHO
```

`timestamp_ms` is board uptime when measurement begins. `scan_id` advances after returning to the minimum angle in a complete outward-and-return scan; it resets when a mode command is accepted. The angle is a commanded servo value, not independently measured direction. RANGE keeps the command at 90 and cycle ID at zero.

| Status | Meaning |
| --- | --- |
| VALID | Measured pulse corresponds to 2–400 cm |
| NO_ECHO | No complete pulse within the 25 ms measurement timeout |
| ECHO_HIGH | ECHO is already high before triggering, or remains high after a timeout |
| OUT_OF_RANGE | A completed pulse converts to a distance outside 2–400 cm |

Invalid distances are empty, never zero. Conversion uses the sensor datasheet approximation `distance_cm = echo_us / 58`. Temperature, target material, beam width and motion can affect results. No echo does not establish an empty scene.

At each angle, an invalid update removes the previous detection. The viewer also expires points after 6.5 seconds by default and hides all live points when measurements have been absent for two seconds. Expiry uses the computer's monotonic reception time, not browser time or the board uptime. Recent table rows remain explicitly historical. Sessions, serial reconnections and detected board restarts clear old detections.

## Timing and calibration

The first movement gets 600 ms settling time. Subsequent movements get 90 ms. Triggers are at least 65 ms apart; each echo wait is bounded at 25 ms. The regular point interval is approximately settling time plus actual measurement duration and software overhead. A full cycle contains 48 subsequent 5-degree movements, so an initial upper estimate is about `48 × (90 + 25) ms = 5.52 s`, plus overhead. This is a model, not a measured scan time. The first positioning delay is additional.

Measure the actual cycle duration under valid-echo and timeout conditions. Adjust settling only after testing the mount; set point expiry to the chosen maximum acceptable age using, for example, `--ttl 5.5`. For the one-cycle freshness requirement, compare expiry with the measured cycle duration. The provisional 5-second target applies to a one-way sweep, not a complete return cycle.

The initial servo pulse window is 1000–2000 microseconds to limit travel while bringing up the assembly. Commanded 30–150 degrees therefore does not establish 120 degrees of physical coverage. Check actual centre and endpoints against an angle reference, then calibrate the pulse window and scan limits within the servo and mount's demonstrated safe travel. Mirror display changes only the picture, not the servo command.

The first version intentionally sends individual raw measurements without smoothing. This makes error and invalid-reading behaviour visible. Filtering can be evaluated later against response delay.

## Record measurements

Choose a new CSV filename for every session:

```sh
python computer/sonar.py --port /dev/cu.usbmodemXXXX --record data/ranging-01.csv
python computer/sonar.py --simulate --record data/simulation-01.csv
```

Recordings contain host UTC reception time, source (`HARDWARE` or `SIMULATION`), and all five measurement fields, including invalid readings. Existing CSV files are never overwritten. Session-local scan IDs can repeat after changing modes; use host time and your session notes to interpret them. Keep ruler reference distances, physical angles and test conditions in your experiment notes; the software cannot supply ground truth.

The ignored `data/` folder is local by default. Deliberately select useful measured results for the project log later.

## Software checks

From the project folder:

```sh
python -m unittest discover -s computer -v
```

Use the activated virtual environment for all 11 checks. With only the standard library, 10 checks run and the virtual serial test is skipped. The virtual serial check needs macOS/Linux and pySerial; it does not open a physical board.

All 11 checks passed on the development Mac on 4 December 2026. They cover malformed data, serial framing, missing echoes, expiry, stale connections, sessions, uptime rollover, recording preservation and serial commands/disconnection. The browser simulation controls were also exercised successfully. These checks do not establish wiring correctness, physical range accuracy, servo travel or power stability. Record hardware results separately in [LOG.md](LOG.md).

## Technical references

- [Arduino UNO R4 setup](https://docs.arduino.cc/tutorials/uno-r4-wifi/r4-wifi-getting-started/)
- [Official Servo library and supported architectures](https://github.com/arduino-libraries/Servo)
- [HC-SR04 datasheet](https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf)
- [pySerial API](https://pyserial.readthedocs.io/en/latest/pyserial_api.html)

Developed with ChatGPT/Codex assistance. Team members should review and understand the code before demonstrating or submitting it.
