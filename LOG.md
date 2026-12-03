# Project log

Initial historical entries were reconstructed on 3 December 2026 from the recorded project discussion. They describe design work, not completed hardware experiments. Correct them if actual team progress differs.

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
