# Project log

Initial historical entries were reconstructed on 3 December 2026 from the recorded project discussion. They describe design work, not completed hardware experiments. Correct them if actual team progress differs.

## 2026-12-04 - Upload the sonar firmware to the UNO

What was done:
- Identified the attached board as Arduino UNO R4 WiFi using Arduino CLI and USB product information (VID 2341, PID 1002).
- Rebuilt the sketch successfully, then uploaded it to the identified UNO through its USB serial interface.
- Sent STOP and received `#SESSION,STOP` followed by the expected CSV header. This confirms that the new firmware is running and responding to commands.
- Started the hardware viewer on local port 8766 with CSV recording enabled. Port 8765 was the separate generated-data preview.

Validation boundary:
- The board is left stopped; no SCAN or RANGE movement command was issued during upload verification.
- The upload command completed and the expected application responded over serial. The core's uploader pattern does not expose a separate flash readback verification step, so byte-for-byte readback is not claimed.
- This establishes board communication, not physical sensor accuracy, servo travel, completed wiring or supply stability. Check the assembly before starting stationary ranging.

## 2026-12-04 - Implement the first sonar software

What was done:
- Added an UNO R4 WiFi sketch for D7 TRIG, D8 ECHO and D9 servo signal. It starts idle and accepts SCAN, RANGE and STOP commands.
- Added a local Python/browser viewer with serial input, approximate detection plotting, numerical readings, generated-data mode and optional CSV recording.
- Implemented empty distances for invalid measurements, per-angle invalidation, configurable detection expiry, connection status and session clearing.
- Added the [code guide](CODE_GUIDE.md) and automated host checks. Existing design documents and diagrams remain available; the earlier spectrum projects were not changed.
- Installed official Arduino tools in an isolated ignored project folder and pySerial in a project virtual environment.

Software validation:
- UNO R4 WiFi build passed with Arduino CLI 1.6.0, Arduino Renesas UNO core 1.6.0 and Servo 1.3.0. Program storage: 56,140 / 262,144 bytes. Global RAM: 7,184 / 32,768 bytes.
- All 11 host tests passed, including fragmented serial records, invalid distances, stale-data removal, board uptime rollover and preservation of existing CSV files.
- Tested the real pySerial reader against a virtual terminal: initial STOP, SCAN command, fragmented valid reading, missing echo and simulated cable loss all passed. This used no physical sensor.
- Browser simulation displayed generated readings and acknowledged Stop, Stationary and Start scan. JavaScript syntax check passed.

Limitations and next steps:
- No physical board was flashed or moved. Ranging accuracy, servo calibration, power behaviour and mounting remain untested.
- The initial 1000–2000 microsecond servo window limits travel; commanded angles must be calibrated before claiming physical coverage.
- The 6.5-second point expiry is a provisional setting. Compare it with measured cycle time to evaluate the one-cycle freshness criterion.
- Review the code, verify actual wiring and supply, then upload to the checked UNO and start with stationary ruler tests. Record hardware measurements separately from simulation.

## 2026-12-03 - Add the Conceive stage

What was done:
- Added [CONCEIVE.md](CONCEIVE.md) in English, covering purpose, users and stakeholders, scope, assumptions, accessibility, constraints and responsible use.
- Set out proposed requirements with planned verification methods, separating provisional numerical targets from measured results.
- Linked the new document from the project overview while keeping the repository structure simple.

Findings and next steps:
- Data freshness and missing-echo handling are part of the initial requirements, not optional display details.
- Team review of the criteria and course deliverables is still needed. No hardware testing or firmware progress is claimed by this entry.

## 2026-12-03 - Review the design and prepare an English progress update

What was done:
- Reviewed kit photos and selected Arduino UNO R4 WiFi instead of the standalone ESP32.
- Updated high-level, hardware and software design proposals.
- Prepared a photo-based UNO/breadboard wiring guide and connection schematic.
- Consolidated the project overview and log into English while retaining the simple two-document structure.

Findings and decisions:
- Photos identify HC-SR04, an SG90-labelled servo, BreadVolt, breadboard, resistors and 100nF capacitors. A 470uF capacitor is not confirmed.
- The photographed ESP32 alternative is DevKitC-1 v1.1 with RGB on GPIO38, different from the earlier Freenove assumption. Its old servo pin assignment should not be reused unchanged.
- Selected UNO connections: D7 TRIG, D8 direct ECHO, D9 servo signal. The UNO's standard digital headers use 5V logic; the former ESP32 ECHO divider is not required.
- Keep UNO USB-powered, use BreadVolt for sensor/servo and connect common ground without joining the +5V supplies.
- The basic wiring guide omits capacitors. This is not proof they are unnecessary: local decoupling and bulk-capacitor provision remain design considerations pending measurements.
- Planned software: servo control, ranging with timeout, scan scheduling, serial output and computer display. USB first; phone features optional.
- Planned records contain timestamp, scan ID, angle, distance and status. Old/invalid data must not imply an empty or safe area.

Evidence:
- [UNO physical wiring guide](hardware/uno-r4-physical-wiring.png) / [PDF](hardware/uno-r4-physical-wiring.pdf)
- [UNO connection schematic](hardware/uno-r4-wifi-wiring.svg)
- Component photo archive inspected locally; not uploaded.
- [Official UNO R4 specifications](https://docs.arduino.cc/hardware/uno-r4-wifi/)

Validation status:
- Diagram and documentation prepared; no UNO radar code compiled or flashed.
- No physical ranging, servo, supply, mounting, integrated-scan or user tests recorded.
- Modelling and performance targets remain proposals, not results.

Next:
- Measure supply voltage and behaviour, confirm wiring and decoupling, then test stationary ranging.
- Test servo separately before integrating scanning and graphics.
- Record measured error, valid-reading rate, scan duration and stale-data behaviour.

## 2026-12-03 - Establish the simple GitHub log

What was done:
- Used the personal repository ZhouYi66-6/ELEC281-project.
- Uploaded an initial project overview, dated log and draft diagrams.
- Kept two main files: README.md for current design/status and LOG.md for dated progress; hardware/ holds drawings.

Findings:
- The repository is public. Initial entries are retrospective and do not establish practical hardware success.
- Existing spectrum work remains separate and unchanged by the radar documentation.

Next:
- Keep new entries short: work, findings, evidence and next action. Use actual test data when available.

## 2026-11-27 - Check the first wiring illustration

What was done:
- Prepared a vector component-wiring illustration alongside the earlier schematic.
- Discussed ECHO voltage division and separate servo signal/power/ground connections for the then-proposed ESP32.

Findings:
- Two AI-generated previews contained incorrect connections and were rejected.
- The final vector draft was not hardware-tested and did not specify exact board-header or breadboard positions.
- This ESP32 design is now superseded by the UNO proposal. The old files remain historical records only.

Evidence:
- [Historical ESP32 illustration - do not use for UNO](hardware/physical-wiring-verified.png)

Next at that time:
- Identify actual modules and check supply compatibility before powering anything.

## 2026-11-26 - Understand the brief and propose an architecture

What was done:
- Read the Mini-Challenge 3 brief and drafted a CDIO plan.
- Divided Design into high-level system analysis, hardware design and software design.
- Initially proposed an ESP32-S3, ultrasonic sensor, positional servo and USB computer display.

Findings and decisions:
- The system is sonar rather than radio-wave radar.
- A computer display satisfies the core requirement; phone integration is optional.
- Useful modelling, real measurements and test evidence matter more than animation alone.
- Keep the new project separate from the earlier spectrum project and explicitly indicate stale/missing data.

Next at that time:
- Identify components, then test stationary ranging and servo control separately.

---

## YYYY-MM-DD - Session title

Template only; copy it for a future session.

What was done:
- ...

Findings or problems:
- ...

Evidence (photos, data, code or test results):
- ...

Next:
- ...
