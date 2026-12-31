---
title: "Structure and design patterns"
description: "How each repository's code is split, and the design patterns used."
---

<div class="points">

**Summary**

- The whole is publish-subscribe with the server in the middle. Topics and types are generated from one definition.
- Things that may change, such as parts, physics engines and LLMs, sit behind replacement points (abstract classes, loading by file name).
- Calculations are kept apart from communication, so they can be checked in tests on a PC.
- DRY, KISS, YAGNI, SOLID, separation of concerns and the Law of Demeter are followed. Where they are intentionally broken, and why, is in @tbl-p03.

</div>

This page gathers the shapes each repository keeps in mind to stay maintainable.
The writing rules are in [Coding conventions](/architecture/design/coding/), and the checking tools in [Static analysis](/architecture/design/static-analysis/).
The "Basis" column is written the same way as in the coding conventions.

## In every repository

@tbl-p01 lists the shapes shared by every repository.

| Shape | Where | Basis |
|---|---|---|
| Publish-subscribe (Pub/Sub) | Components connect only to the server and send and receive topics. They do not know where the others are | Example: the same shape as ROS 2 [topics](https://docs.ros.org/en/jazzy/Concepts/Basic/About-Topics.html) |
| Generating from one definition | Topics and types are written in smabo-protocol, and `gen.py` makes the copies in each repository | Example: the same as [rosidl](https://docs.ros.org/en/jazzy/Concepts/Advanced/About-Internal-Interfaces.html) and [Protocol Buffers](https://protobuf.dev/overview/) |
| Shared test values | For the odometry calculation, each language's tests read smabo-protocol's `odometry_cases.json` | Own |
| Replacement points | Things that may change sit behind a fixed point (an abstract class, a file name) (Strategy) | Own |
| Separating calculation and communication | Calculations only return values, and sending and receiving sit outside. Time is passed in from outside | Own |

: Shapes shared by every repository {#tbl-p01}

## Per repository

@tbl-p02 lists how each repository is split, and its main design patterns.

| Repository | How it is split | Main design patterns | Basis |
|---|---|---|---|
| smabo-app | Layers `core` (communication, models) → `services` → `state` → `ui`. `state` does not import `ui` (drawing the face image is passed in by `main.dart`). The server (`smabo_server`) is a separate package that does not use Flutter | Telling the screens about state changes (Observer; `ChangeNotifier` and Provider). State used only by a screen sits in the screen's view model (`ui/chrome_view_model.dart`). The LLM, secret storage, tool registry and so on are abstract classes, replaced with fakes in tests (dependency injection) | Reference: Flutter's [guide to app architecture](https://docs.flutter.dev/app-architecture/guide) splits into a UI layer and a data layer and uses `ChangeNotifier` |
| smabo-web | `tabs` (screens), `components`, `hooks`, `store` (state), `ws`, `ble`, `rtc` (communication), `i18n` | State in one place, with the screens subscribing (zustand). The handling of each received topic is a table (`serverHandlers.ts`) | Own |
| smabo-ros | Packages by role (`smabo_bringup`, `smabo_description`, `smabo_interfaces`, `smabo_moveit_config`, `smabo_navigation`, `smabo_ros`, `smabo_ros_bridge`). Uploaded robot packages are split into checking (`robot_package_check.py`), saving (`robot_package.py`) and using for launch (`robot_package_launch.py`) | The bridge routes topics by a generated table. Node startup and shutdown are in one place, `node_main.run` | Standard: package names follow [REP-144](https://reps.openrobotics.org/rep-0144/) (`_description`, `_bringup`) |
| smabo-sim | `engines` (physics engines), `phone` (imitating the phone), `worlds` (what is placed) | Physics engines are the abstract class `Engine`, built by name (Strategy, Factory). The imitation of the microcontroller's processing (`firmware.py`) receives time from outside. Startup is `run` combining small functions for each role | Own |
| smabo-mcu | A driver file per part (`<kind>_<name>.py`), and the driving, servos and communication that use them. Board-specific default pins and how Wi-Fi is set up are in `board_<name>.py` (`board.py` chooses by `sys.platform`). Differences between MicroPython and Python on a PC are in one place, `compat.py` | Drivers are loaded from files by the name in the settings (plugins). Templates to copy (`*_example.py`) are provided | Reference: separating the processing above from the parts is the same idea as a hardware abstraction layer (HAL) and BSP ([Apache Mynewt](https://mynewt.apache.org/latest/os/modules/hal/hal.html)) |
| smabo-protocol | Only the definitions (`protocol.json`, `messages.json`) and the generator `gen.py` | Makes each language's copy from one definition | Same as @tbl-p01 |

: How each repository is split, and its design patterns {#tbl-p02}

## Design principles

@tbl-p03 lists the main principles for maintenance and how they are kept.
"Where it is intentionally broken" covers cases where breaking it is clearer, faster or safer, with the reason.

| Principle | How it is kept | Where it is intentionally broken (reason) | Basis |
|---|---|---|---|
| DRY (do not write the same thing in two places) | Topics and types are generated from one definition. Differences between MicroPython and a PC are in `compat.py`, node startup in `node_main.run`, and smabo-web's number inputs are one component | The same parsing in the microcontroller's `fastpath.py` (viper) and `lidar_ld06.py`: viper is fast on the microcontroller, and the Python one runs in tests on a PC. Parsing LD06 and YDLIDAR: similar, but the packet shapes differ. smabo-sim's `firmware.py`: a copy of the microcontroller's driving and servo processing, and `test_firmware_parity.py` checks it gives the same answers as the microcontroller's. Similar parts of smabo-ros's screen and smabo-web: smabo-ros's screen is a separate extension that connects to rosbridge and shares nothing with smabo-web | Reference: [DRY](https://en.wikipedia.org/wiki/Don%27t_repeat_yourself). The [Rule of three](https://en.wikipedia.org/wiki/Rule_of_three_(computer_programming)), making things shared the third time |
| KISS (keep it simple) | Long functions are split into small functions by role (smabo-sim's startup, smabo-ros's launch settings) | smabo-sim's `view.add_view_routes`: to match aiohttp's style, each route's handler is lined up inside one function | Reference: [KISS](https://en.wikipedia.org/wiki/KISS_principle) |
| YAGNI (do not build what is not needed now) | Do not keep unused code (static analysis finds unused variables and imports) | None | Reference: [YAGNI](https://martinfowler.com/bliki/Yagni.html) |
| Single responsibility (SRP) | One file or class has one role. The microcontroller's settings rules (`config_rules.py`) and the management of asynchronous work (`tasks.py`) are split from `robot.py` | smabo-app's `AppState`: holds the state of the face, voice, sensors and settings. Commands from the server, the settings REST and the screens rewrite the same state, so it is kept in one place to avoid mismatches. State used only by screens is split into view models | Reference: [SOLID](https://en.wikipedia.org/wiki/SOLID) |
| Open-closed, substitution, dependency inversion (OCP, LSP, DIP) | Parts, physics engines and LLMs sit behind replacement points, and the processing above uses only those points | The way of driving (kinematics) is fixed to two wheels: the current smabo has only two wheels | Reference: [SOLID](https://en.wikipedia.org/wiki/SOLID) |
| Interface segregation (ISP) | A replacement point has only what its user needs (for example, the microcontroller's drivers have a different point for each kind) | None | Reference: [SOLID](https://en.wikipedia.org/wiki/SOLID) |
| Separation of concerns | Separate calculation and communication, screens and state, and board and part processing | None | Reference: [Separation of concerns](https://en.wikipedia.org/wiki/Separation_of_concerns) |
| Law of Demeter (do not reach through to distant things) | A class uses only the interfaces of what it holds | Reaching into ROS 2 messages (`goal.pose.pose.position.x` and so on): messages are data without behavior, and their shape is fixed by the standard | Reference: [Law of Demeter](https://en.wikipedia.org/wiki/Law_of_Demeter). Exempting data containers is our own choice |

: Design principles, and where they are intentionally broken {#tbl-p03}
