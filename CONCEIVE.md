# Conceive

ELEC281 Mini-Challenge 3: Scanning Ultrasonic Sonar. Updated 3 December 2026.

## Project purpose

Develop an affordable tabletop scanner that helps students see how distance measurements and sensor direction can be combined to estimate nearby object positions. A rotating ultrasonic sensor will send measurements to a computer display, which should update as objects appear, move or disappear.

Although the assignment uses the word radar, this prototype uses sound and is therefore a sonar system. It is intended for learning and demonstration, not navigation or safety-critical obstacle detection.

## Users and stakeholders

| People | What they need | Effect on the project |
| --- | --- | --- |
| Student operators and teammates | Clear setup, understandable code and repeatable operation | Keep the core system simple, document connections and provide readable status messages |
| Lecturers and assessors | Evidence of CDIO, modelling, testing and individual understanding | Retain dated decisions, measurements, limitations and reflections |
| Laboratory technicians and future maintainers | Inspectable wiring, suitable power arrangements and replaceable parts | Use labelled connections, accessible modules and a documented parts list |
| First-time users and people with accessibility needs | A display they can interpret without specialist knowledge or colour alone | Show numerical distance, direction and text status alongside graphics |
| Nearby people | A stable assembly with predictable movement | Secure the sensor, provide cable clearance and keep hands away from the sweep |

People without a smartphone, reliable internet access, colour vision or confidence with electronics could easily be overlooked. Success should include understandable operation and accessible information as well as measurement performance.

## Scope

The core system will scan a defined angular sector, measure distance, associate each reading with its direction and acquisition time, and display approximate detections on a computer. It should handle missing echoes and stop presenting old detections as current information.

The project work will follow Conceive, Design, Implement and Operate, include useful modelling or simulation, and retain practical evidence and reflections. The existing project overview records a demonstration by Session 6. The team should check the final deliverables and assessment wording against the course brief.

A phone interface or Wi-Fi connection is an optional extension after the USB-based scanner works. Autonomous navigation, identification of people and safety guarantees are outside the scope.

## Proposed requirements and success criteria

These are working project criteria for team review. Numerical values are provisional targets, not assignment-mandated specifications or achieved results.

| ID | Requirement or target | Planned verification |
| --- | --- | --- |
| C1 | Scan a sector of approximately 120 degrees without exceeding safe mechanical travel | Observe travel with an angle reference and inspect the mount and cable clearance |
| C2 | Measure flat targets at reference distances from 20 to 100 cm, aiming for absolute error within 5 cm for valid readings | Record repeated ruler comparisons, errors and invalid-reading counts at each test distance |
| C3 | Complete a one-way sweep within 5 seconds | Time repeated sweeps and compare them with the scan-time model |
| C4 | Associate each detection with angle, distance, acquisition time and validity status | Inspect serial records and compare displayed detections with controlled target positions |
| C5 | Update the display when an object moves or is removed | Run appearance, movement and removal tests; record the update delay |
| C6 | Mark or remove a detection as stale after one complete scan cycle without a valid update; visibly indicate a disconnected data source | Test missing echoes, target removal and a disconnected serial cable using the implemented cycle and connection timeout settings |
| C7 | Support basic operation without a smartphone or internet connection | Demonstrate local USB operation on the intended computer |
| C8 | Communicate distance and system state without relying on colour alone | Check labels and text status, then ask a teammate unfamiliar with the display to interpret it |
| C9 | Demonstrate stable movement and power without resets or loose wiring during a complete demonstration | Inspect the assembly and record supply behaviour, resets and faults during operation |

A missing echo is not a zero-distance measurement and does not prove that the area is empty. Report the valid-reading rate alongside distance error so that discarded measurements do not hide poor performance.

## Constraints and assumptions

The current concept uses the photographed Arduino UNO R4 WiFi, HC-SR04, SG90-labelled servo, BreadVolt supply, breadboard and computer. The detailed proposed connections are in the [project overview](README.md#hardware-design). Ratings, mounting and supply behaviour still require practical checks.

The initial use case assumes an indoor tabletop, a stable mount, access to a USB-equipped computer and targets within the chosen test area. Small, soft, angled or moving targets may behave differently from the flat targets used for the first accuracy tests. The project must explain those limits rather than generalise the initial results to every object.

We should not assume that users can handle small connectors easily, distinguish colours, understand serial diagnostics or buy additional equipment. Clear instructions, accessible mounting, readable labels and use of existing kit parts should guide the design. Additional purchases and the available project time must be agreed by the team; no fixed budget has been established here.

## Main responsible use issue

The most relevant issue is misleading information: an old detection or missing echo could be mistaken for the current state of the scene. Requirement C6 addresses this from the outset through data ageing and a visible connection state. The interface should describe the device as an educational sonar prototype and avoid claims that a region is safe or clear.

Use reusable kit parts, reversible connections and replaceable modules where practical. The core system has no need to collect personal identifiers or upload measurements to a cloud service.

## Concept choice and next steps

The selected approach is a servo-mounted ultrasonic sensor, an Arduino UNO R4 WiFi and a USB computer display. This makes the measurement path easy to inspect and test in separate stages. The earlier standalone ESP32 approach remains in the repository as historical design work.

The main trade-off is angular detail versus update speed: more measurement positions increase sweep time. Model that trade-off and test display behaviour with simulated moving and disappearing targets before evaluating the integrated hardware.

Next, the team should review these criteria, confirm the supply and mount, test stationary ranging and servo motion separately, and then integrate scanning and visualisation. Record actual results in [LOG.md](LOG.md). Current status remains design and planning; the targets above have not yet been validated on the assembled radar prototype.

Prepared with ChatGPT/Codex assistance from the existing project notes. Team review is needed before using this as an assessed submission.
