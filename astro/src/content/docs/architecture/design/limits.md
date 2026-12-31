---
title: "Limits and open issues"
description: "What smabo cannot do, how to work around it, and what has not been checked yet."
---

<div class="points">

**Summary**

- Do not use it outside a trusted Wi-Fi network. There is no authentication or encryption.
- Only the LLM and MCP tools `move`, `move_sideways` and `turn` stop automatically before obstacles.
- Navigation driving on the floor and positioning (GPS) have not been checked on the real robot with the current version yet.

</div>

## Environment limits

@tbl-g86 lists the environment limits.

| Limit | Effect | Workaround |
|---|---|---|
| All components must be on the same Wi-Fi | It cannot be used over the internet, from outside and so on | Join the same Wi-Fi |
| It is meant to run only while the app is in the foreground | If the screen turns off and the phone sleeps, the server stops too | Keep the app in the foreground (the screen stays on meanwhile) |
| Some Wi-Fi networks cannot use the name `smabo-app.local` | The microcontroller and browser cannot find the phone | Give the phone's IP address directly |
| Wi-Fi setup over Bluetooth works only in Chrome or Edge | It cannot be set up in other browsers. The page must also be opened at `https://` or `http://localhost` | Write it in `config.json` and send it over USB |

: Environment limits {#tbl-g86}

The supported OSes are Android 7.0 (API 24) or later and iOS 13 or later.

## Feature limits

@tbl-g4 lists the feature limits.

| Limit | Effect | Details |
|---|---|---|
| Only the tools `move`, `move_sideways` and `turn` stop before obstacles | A person's operation does not stop even with an obstacle. Navigation avoids obstacles itself with Nav2 | [Range sensors and obstacles](/architecture/design/robot-info/) |
| Without range sensors, `move`, `move_sideways` and `turn` do not stop either | They drive, only saying "not watching" in the result | [Range sensors and obstacles](/architecture/design/robot-info/) |
| Standard servos cannot read their real angle | `/joint_states` is the commanded angle. Moving it by hand or getting stuck goes unnoticed | [Joints, driving and sensors](/architecture/design/robot-info/) |
| A base without encoders cannot measure how far it moved | No `/odom`. `move` and `turn` become estimates from time | [LLM and MCP](/architecture/design/llm/) |
| The microcontroller treats `time_from_start` in `/joint_trajectory` as "the time to start moving" | It does not arrive at that time but starts moving at the set speed from then. It arrives later than specified | [The microcontroller's communication](/architecture/design/mcu-protocol/#joint_trajectory-servo-control) |
| Encoders are counted in software | Pulses are missed at high speed | [The microcontroller's hardware](/architecture/design/mcu-hardware/) |
| The microphone can serve only one use at a time | Recognizing while also sending the recording needs Android 13 or later. On devices that cannot, text wins | [Speech](/architecture/design/speech/) |
| Stop (`/emergency_stop`) is a software stop | It does not arrive if Wi-Fi drops. It is not a safety function | [Camera, values, battery and stopping](/architecture/design/robot-info/#camera-values-battery-and-stopping) |
| Obstacles are seen only as points above the floor | A sensor pointed down sees only things nearer than the floor. Drops are reported by sensors that return 0 | [Range sensors and obstacles](/architecture/design/robot-info/) |
| The LLM answers 10 times a minute, with up to 3 waiting | Anything beyond is not answered | [LLM and MCP](/architecture/design/llm/) |

: Feature limits {#tbl-g4}

## Open security issues

These are avoided by the assumption (a Wi-Fi network used by people you trust). The full list is in [Security](/architecture/design/security/) (@tbl-k29).

| Issue | Effect |
|---|---|
| No authentication | Any device on the same Wi-Fi can move the robot and change its settings |
| Communication is not encrypted | Even API keys entered on the screens could be read within the same Wi-Fi |
| No limit on the number of connections or the size of data | Sending a lot can make the server or microcontroller unable to respond |
| smabo-ros's screen has no header against clickjacking | It could be embedded in other sites |
| No limit on LLM charges | The count per minute is limited, but not the total. Set a limit on the LLM service's side |
| The microcontroller's Wi-Fi password is not encrypted | It can be read if the device is handed over. Erase it before giving the device away |

: Open security issues {#tbl-k29}

## Not checked on the real robot yet

As of 2026-12-22. Apart from checks in the simulator and tests, this lists what remains on the real robot (@tbl-c17).

| What | How far it was checked |
|---|---|
| Navigation driving on the floor | With the wheels lifted, up to starting and saving the map. Driving commands from ROS 2 were checked with the wheels lifted |
| Speech recognition | Not checked on the real robot with this version |
| Positioning (GPS) | Not checked on the real robot with this version |
| Servos that can read their angle | Only with a simulated driver |
| `/odom` for bases that move sideways, cannot turn in place, or are not two-wheeled | Only unit tests and a program pretending to be a base |
| 360° servos (velocity-controlled joints) | Only unit tests |
| The circuit that reads the battery voltage | Only unit tests |
| Cloud LLMs | Only local LLMs |

: Not checked on the real robot yet {#tbl-c17}

## Open distribution issues

- The published APK is signed with a debug key. Switching to a release key means it cannot be installed over the old one, so the app has to be uninstalled once (the app's settings are lost too).
