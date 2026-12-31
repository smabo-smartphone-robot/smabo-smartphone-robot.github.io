---
title: "Environment requirements"
description: "The devices and versions needed to run smabo, and the tools used to build it."
---

<div class="points">

**Summary**

- Running it needs a phone, a microcontroller and a browser. A PC is only for smabo-ros and the simulator.
- Each component has its own language: Dart (phone), TypeScript (screens), MicroPython (microcontroller), Python (ROS 2, simulator).
- The components connect by one set of rules: WebSocket JSON compatible with rosbridge v2.0.

</div>

## Running environment

@tbl-j21 lists the running environment.

| Device | Needs | Component |
|---|---|---|
| Phone | Android 7.0 (API 24) or later, or iOS 13 or later. Uses the camera, microphone, IMU and GPS | smabo-app |
| Microcontroller | A microcontroller. MicroPython v1.22 or later | smabo-mcu |
| Browser | A browser on a PC or phone. Wi-Fi setup over Bluetooth needs Chrome or Edge | smabo-web |
| PC (optional) | Docker. Runs from a ROS 2 Jazzy image | smabo-ros |
| PC (optional) | Python 3.10 or later. Dart to run the server on a PC | smabo-sim, smabo_server |
| LLM (optional) | An OpenAI-compatible API or Claude's API. A cloud service or a local LLM on a PC | smabo-app |
| Network | Everything on the same Wi-Fi. If mDNS (`smabo-app.local`) works, no address has to be typed | All |

: Running environment {#tbl-j21}

The hardware parts (motors, servos, LiDAR and so on) are in [The microcontroller's hardware](/architecture/design/mcu-hardware/) and each guide.

## Build environment

The versions are those used in each repository's CI (@tbl-g81).

| Component | Language, tools | Version |
|---|---|---|
| smabo-app | Flutter, Dart | Flutter 3.44.1, Dart SDK 3.10 or later |
| smabo_server (the server) | Dart (no Flutter dependency) | Dart SDK 3.2 or later |
| smabo-web | TypeScript, React, Vite | Node.js 22, TypeScript 5.7, React 18, Vite 6 |
| smabo-mcu | MicroPython (tests in Python on a PC) | Tests on Python 3.11 |
| smabo-sim | Python | Python 3.10 or later (CI on 3.11) |
| smabo-ros | ROS 2 Jazzy, Python, Docker | Image `ros:jazzy`, control screen on Node.js 22 |
| smabo-protocol | JSON and a Python generator script | Python 3.11 |

: Build environment {#tbl-g81}

## Main libraries

@tbl-g84 lists the main libraries.

| Component | Library | Used for |
|---|---|---|
| smabo-app | `provider` | Managing the screen state |
| smabo-app | `web_socket_channel` | Connecting to the server |
| smabo-app | `shared_preferences`, `flutter_secure_storage` | Saving settings, encrypting API keys |
| smabo-app | `dartcv4` (OpenCV) | Image processing (faces, colors, ArUco, QR) |
| smabo-app | `speech_to_text`, `flutter_tts`, `record` | Speech recognition, reading aloud, recording |
| smabo-app | `sensors_plus`, `geolocator` | IMU, GPS |
| smabo-app | `flutter_webrtc` | Sending the camera video |
| smabo-app | `webview_flutter` | Opening smabo-web inside the app |
| smabo_server | `archive` | Opening and serving smabo-web's zip |
| smabo-web | `zustand` | Managing the screen state |
| smabo-web | Vitest | Tests |
| smabo-sim | `aiohttp`, `numpy`, `pyyaml`, `pillow` | Connecting to the server, REST API, calculation, images |
| smabo-sim (optional) | `mujoco`, `aiortc`, `sounddevice` | Physics and 3D view, video, audio |
| smabo-ros | Nav2, MoveIt 2, SLAM (Cartographer, slam_toolbox), rosbridge_suite | Navigation, motion planning, maps, connecting to the screen |
| smabo-ros's screen | `roslib`, `three` | Connecting to rosbridge, 3D view |

: Main libraries {#tbl-g84}

The technologies chosen, and why, are in [Technology choices](/architecture/design/tech-choices/).
