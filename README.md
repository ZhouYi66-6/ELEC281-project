# ELEC281 Scanning Ultrasonic Sonar

Personal project notes for Mini-Challenge 3. Last updated: 4 December 2026.

Status: first firmware uploaded to the identified UNO R4 WiFi on 4 December 2026. Its STOP acknowledgement and CSV header were received. A local computer viewer supports hardware data, simulation and CSV recording. Physical ranging, servo travel, supply checks and integrated scanning remain to be tested.

## Start here

- [Conceive](CONCEIVE.md): purpose, stakeholders, scope, requirements and success criteria.
- [Code guide](CODE_GUIDE.md): simulation, Arduino build/upload, live display and measurement recording.
- [Project log](LOG.md): dated work, findings, evidence and next steps.
- [Current physical wiring guide](hardware/uno-r4-physical-wiring.png) ([PDF](hardware/uno-r4-physical-wiring.pdf)).
- [Current connection schematic](hardware/uno-r4-wifi-wiring.svg).

CONCEIVE.md explains the project needs, this overview records the design, CODE_GUIDE.md explains how to run the code, and LOG.md tracks progress. Diagrams stay in hardware/; firmware/ and computer/ contain the two software parts.

## Purpose and requirements

Build a tabletop scanner that measures nearby objects, associates measurements with direction, and displays approximate positions. The display should update when objects appear, move or disappear, and represent actual measurements rather than a simulated animation.

The project uses sound, so it is sonar rather than radio-wave radar. It is an educational prototype, not a safety-critical obstacle detector.

The work should follow CDIO, include a useful simulation/modelling activity, and retain test evidence and individual reflections. A computer display satisfies the core requirement; phone integration is optional. By Session 6 the team should demonstrate the prototype and explain its operation, testing, modelling and limitations.

Provisional targets previously discussed were approximately 120 degrees coverage, flat-target tests at 20-100 cm, distance error within 5 cm, and a one-way scan within 5 seconds. These are proposed targets, not assignment-mandated specifications or achieved results. Revise them after initial testing.

## High-level design

Servo changes sensor direction -> ultrasonic measurement -> UNO associates angle, distance, time and status -> USB serial -> computer display.

Start with USB serial because it simplifies debugging and data recording. Consider phone/Wi-Fi features only after the core scanner is reliable. The main trade-off is angular detail versus scan duration. Echoes come from a beam, not necessarily from the exact pointing direction; observations across a sweep are acquired at different times.

## Hardware design

The selected controller is now the Arduino UNO R4 WiFi from the kit, replacing the earlier standalone ESP32 proposal. Its main controller is the Renesas RA4M1; the onboard ESP32 connectivity coprocessor is not separately programmed in this plan.

| Item | Evidence / status |
| --- | --- |
| Arduino UNO R4 WiFi | Identified in supplied kit photographs; selected for this design |
| HC-SR04 | Model and VCC/Trig/Echo/Gnd markings visible |
| SG90 Micro Servo 9g | Label visible; yellow/red/brown wires; operation and supply compatibility still to test |
| SunFounder BreadVolt | Identified; selectable 3.3V/5V; official 5V rating is 1.5A |
| Breadboard and jumpers | Available in photographed kit |
| Resistors | 1k and 2k values visible; previous ESP32 divider is not used in the UNO design |
| Capacitors | 104-marked 100nF parts visible; 470uF availability not confirmed |
| Sensor mount | Still to design and verify |

| Signal | Planned connection |
| --- | --- |
| HC-SR04 TRIG | UNO D7 |
| HC-SR04 ECHO | UNO D8 directly |
| Servo signal | UNO D9 |
| Sensor VCC and servo power | BreadVolt regulated 5V output, subject to checking actual ratings |
| Ground | Common between UNO, BreadVolt, sensor and servo |
| UNO power and data | Computer USB-C |

The UNO's main digital headers use 5V logic, so the previous ESP32 ECHO voltage divider is unnecessary. This does not apply to the board's 3.3V Qwiic or ESP32 headers.

In this separate-supply arrangement, do not join BreadVolt +5V to UNO 5V, 3V3 or VIN. Never power the servo from D9. Set the relevant BreadVolt rail jumper to 5V and verify output voltage and polarity before connecting components.

### Power integrity and drawing limitations

The current physical guide shows basic connections, not a complete validated power design. Capacitors were omitted from that drawing because bulk-capacitor availability was unconfirmed, not because the UNO eliminates their purpose.

Retain local decoupling in the design: consider 100nF near module supply connections and provision for bulk capacitance near the servo. A previously proposed 470uF electrolytic is a candidate, not a tested requirement. Select the final arrangement after inspecting available parts and measuring supply behaviour during servo movement. Capacitors connect across supply and ground, not to the signal; observe electrolytic polarity.

The guide suggests breadboard positions, but verify printed pin labels, strip continuity and split power rails on the actual assembly. BreadVolt output-terminal callouts show electrical connections, not exact underside contact positions. A secure mount and adequate cable clearance remain to be designed.

All earlier ESP32 diagrams in hardware/ are historical only and must not be used for the UNO. The word `verified` in an old filename refers to checking the drawing, not successful hardware testing. Two incorrect AI-generated previews were rejected and are not current wiring references.

## Software design

| Module | Responsibility |
| --- | --- |
| Servo control | Convert commanded angles to position-control pulses |
| Ultrasonic measurement | Trigger the sensor, measure ECHO and enforce a timeout |
| Scan controller | Schedule angle changes, settling, measurements and scan reversal |
| Serial communication | Send consistently formatted measurement records |
| Computer visualisation | Parse data, plot detections, age points and indicate connection status |

Implemented state sequence:

Initialise in IDLE -> receive SCAN or RANGE -> command angle -> wait for settling -> trigger -> receive echo or timeout -> validate and transmit -> choose next angle -> repeat. STOP returns to IDLE and detaches servo pulses.

Record format:

```text
timestamp_ms,scan_id,angle_deg,distance_cm,status
```

Associate readings with the angle used for that measurement. Without independent position feedback, this is the commanded angle, not a verified physical direction. Use bounded measurement waits and respect the sensor's trigger interval. Do not substitute zero distance for invalid readings. Distinguish valid data, missing echoes, measurement errors and stale data. Assess filtering against both stability and response delay.

## Modelling and test plan

1. Feed simulated stationary, moving, disappearing and delayed detections to the display; compare expiry rules.
2. Estimate scan time from the number of measurement positions, settling, measurement timing and overhead; compare with hardware later.
3. Test stationary ranging against a ruler, recording repeated error and valid-reading rate.
4. Test servo travel and settling separately, then build a stable mount.
5. Integrate angle/range output before adding graphics.
6. Evaluate direction, target movement/removal, different surfaces, scan strategies, continuous operation and first-time user understanding.

A generated-data mode is now implemented for moving and disappearing targets. Hardware comparisons and formal modelling results remain to be recorded. Simulation cannot establish physical sensor accuracy.

## Users, accessibility and responsible use

Intended users are students and demonstrators; stakeholders include lecturers, technicians and nearby people. Avoid assuming technical expertise, colour vision, dexterity, internet access or smartphone ownership. Use clear controls, numerical distances and text status rather than colour alone; retain a USB-based core system.

The main identified risk is misleading information: no echo must not mean 'area safe'. Proposed requirement: timestamp detections and remove or explicitly mark them stale after one complete scan cycle without valid updates. Define the cycle/expiry time during implementation and verify removal, timeout and disconnection behaviour.

## Next practical steps

1. Check the actual UNO, servo and BreadVolt supply ratings; measure the selected rail.
2. Resolve decoupling and mounting details.
3. Validate stationary ranging on hardware before testing the integrated sweep.
4. Record real measurements in LOG.md, clearly distinguishing plans, simulation and hardware results.

## References and attribution

- [Arduino UNO R4 WiFi specifications](https://docs.arduino.cc/hardware/uno-r4-wifi/)
- [Official UNO R4 WiFi pinout](https://docs.arduino.cc/resources/pinouts/ABX00087-full-pinout.pdf)
- [HC-SR04 datasheet](https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf)
- [BreadVolt documentation](https://docs.sunfounder.com/projects/breadvolt/en/latest/hardware_introduction.html)
- [TowerPro SG90 information](https://towerpro.com.tw/product/sg90-analog/)

Prepared with ChatGPT/Codex assistance from the project discussion and supplied component photos. Historical notes were reconstructed on 3 December 2026 and require student review. They are not independent evidence of individual practical contributions. Original assignment and full photo archive are not uploaded here.
