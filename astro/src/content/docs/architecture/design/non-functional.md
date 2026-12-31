---
title: "Non-functional requirements"
description: "The rules on stopping, speed, extensibility, maintenance, migration, safety and the environment."
---

<div class="points">

**Summary**

- Being safe when something stops is decided first. If commands stop, the wheels stop within 0.5 seconds.
- When a component goes down, it reconnects by itself. There are no spare devices (no redundancy).
- There is no authentication or encryption. Use it only on a Wi-Fi network used by people you trust.

</div>

Non-functional requirements are the rules on the "quality" of the features. This page follows the major categories of IPA's Non-Functional Requirements Grade (availability, performance and scalability, operability and maintainability, migration, security, system environment and ecology) ([IPA: Non-Functional Requirements Grade](https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ps6vr700000077he-att/000004622.pdf), in Japanese).
The grade is a table for the platforms of business systems, so only the items that concern smabo are written here.

## Availability

@tbl-n89 lists availability.

| Item | Rule |
|---|---|
| Redundancy | None. There is only one server, in the phone, and when it stops all communication stops |
| Safety when stopped | If driving commands stop for 0.5 seconds (`dc.cmd_timeout`), the microcontroller stops the wheels by itself. It also stops when the connection to the server drops |
| Detecting disconnection | The server sends a ping every 5 seconds, and treats even a microcontroller whose power was cut as disconnected in about 10 seconds |
| Reconnecting | The microcontroller reconnects to the server every 3 seconds, and smabo-ros's `server_bridge` every 2 seconds |
| When a part breaks | Only the part (driver) that does not work is stopped; the other features keep running (microcontroller) |
| The phone's screen | It runs only while the app is in the foreground. Meanwhile the screen is kept on ([Limits](/architecture/design/limits/)) |

: Availability {#tbl-n89}

## Performance

@tbl-j60 lists performance.

| Item | Value |
|---|---|
| Joint angles (`/joint_states`) | 20 Hz by default |
| Position and wheel rotation (`/odom`, `/joint_states`) | 20 Hz by default |
| Range sensors (`/range`) | 10 Hz by default |
| LiDAR (`/scan`) | Once per turn (about every 0.1 seconds) |
| Servo following | Every 20 ms |
| Dead-man check | Every 100 ms |
| Image processing | Up to 10 fps on the phone (`capture_fps`) |
| LLM conversation | Answers up to 10 times a minute, with up to 3 waiting. Tool round trips per request up to `max_steps` (5 by default) |
| Commands with a result | The same id is not handled twice within 60 seconds of the reply |
| Wi-Fi delay | Measured median of a few ms, occasionally close to 1 second ([Tuning smabo-ros](/architecture/design/smabo-ros-tuning/)) |

: Performance {#tbl-j60}

## Extensibility

@tbl-c74 lists extensibility.

| Item | Rule |
|---|---|
| Devices | Devices other than microcontrollers can be driven too, once they tell what they can move ([Joints, driving and sensors](/architecture/design/robot-info/)) |
| Sensors | Sensors that measure distance can be added just by writing them in the settings. Other kinds add topics to smabo-protocol |
| External programs | Just by connecting, they can add topics of their own and LLM tools. smabo-ros is one example |
| Topics and types | Add them to smabo-protocol's `protocol.json`, and `gen.py` makes the copies in each repository |
| Screens | smabo-web can split one screen into up to four, with tabs side by side |

: Extensibility {#tbl-c74}

## Operability and maintainability

@tbl-k58 lists operability and maintainability.

| Item | Rule |
|---|---|
| Logs | Seen on smabo-app's settings screen and in smabo-web's "Log" tab |
| Checking the state | smabo-web's "Connection check" shows what is connected. The round trip to the microcontroller is checked with Ping |
| Checking versions | On connecting, `/hello` sends the protocol number and version. A different number raises a warning |
| Checks | Each repository's CI runs the tests on every pull request ([Testing policy](/architecture/design/testing/)) |
| Distribution | smabo-web is released on GitHub Releases with a version tag, and smabo-app takes in that zip. smabo-app releases its APK on GitHub Releases |
| Keeping settings | Each device keeps its own settings (the microcontroller in `config.json`, the phone in the app's settings). The server has no database |

: Operability and maintainability {#tbl-k58}

## Migration

@tbl-d22 lists migration.

| Item | Rule |
|---|---|
| Compatibility with old versions | None. All components use the same protocol number (currently 7) |
| Mismatched numbers | The microcontroller and server warn when they find a different number |
| Replacing the app | An APK signed with a different key cannot be installed over the old one. When the key changes, uninstall first and then install (the settings are lost too) |

: Migration {#tbl-d22}

## Security

It is meant to be used on a Wi-Fi network used by people you trust. The details are in [Security](/architecture/design/security/) (@tbl-d66).

| Item | Rule |
|---|---|
| Authentication | None |
| Encryption | None (it can be read within the same Wi-Fi) |
| Operation from other sites | WebSocket, REST and MCP connections from other sites' pages, and DNS rebinding, are refused |
| LLM and MCP | Only the tools the user allowed can be used. API keys are stored encrypted in the phone's Keystore or Keychain |

: Security {#tbl-d66}

## System environment

@tbl-j73 lists the system environment.

| Item | Rule |
|---|---|
| Network | All components join the same Wi-Fi. Not used over the internet |
| Phone | Android 7.0 (API 24) or later, iOS 13 or later |
| Browser | Wi-Fi setup over Bluetooth works only in Chrome or Edge |
| Languages | The screens are in Japanese and English |

: System environment {#tbl-j73}

The list of devices and versions used is in [Environment requirements](/architecture/design/environment/).
