---
title: "smabo-app"
description: "How the phone app, and the server running inside it (smabo_server), are built inside."
---

<div class="points">

**Summary**

- smabo-app's server is a Dart package that does not depend on Flutter, and it runs on a PC too.
- smabo-app is used with the face screen in front. Background operation is intentionally not supported for now.

</div>

Its role and how it connects are in [Component roles](/architecture/design/components/). This page describes how it is built inside.

The app itself also connects to `ws://127.0.0.1:9090` as a client and publishes the sensors.
It receives `/robot_face/look_at`, `/robot_face/expression` and `/speech/say` and controls the eyes and speech.
Its settings are read and written through the device's REST API (`:8081`, `GET/POST /config`, `/face/…` for expressions).

`smabo_server` is a Dart package with no Flutter dependency (`packages/smabo_server`), and it can also run on a PC with `dart run smabo_server`. It is used to connect smabo-sim without a phone.
The bundled smabo-web is the zip from smabo-web's GitHub Releases, taken in with `tools/fetch_web.sh`.

## Inside the server (smabo_server)

@tbl-n83 lists what is inside the server (smabo_server).

| Part | File |
|---|---|
| Assembling the parts and accepting HTTP and WebSocket | `server.dart` |
| Routing topics (without knowing their content) | `router.dart` |
| One connection (the name given in `/hello` and so on) | `conn.dart` |
| Gathering the robot's devices (`/joint_info` and so on) | `robot.dart` |
| The screens that drive, and control | `operators.dart`, `control.dart` |
| Connecting voice and text to the LLM | `conversation.dart` |
| Reading and checking the joint list, mobile robot information and arm shape | `joints.dart`, `mobile_robot.dart`, `arm.dart` |
| Connection state of the parts (for `get_status`) | `parts.dart` |
| Range sensor positions (`/sensor_info`) and obstacles ahead | `obstacles.dart` |
| The latest sensor values, battery and part problems (`/sensor_values`, `/battery_state`, `/diagnostics`; for `get_status`) | `readings.dart` |
| The stopping mechanism (`/emergency_stop`; no motion commands are delivered while stopped) | `emergency_stop.dart` |
| LLM conversation, tools, MCP server, settings | `llm/` ([LLM and MCP](/architecture/design/llm/#how-it-works)) |
| Config relay (`/devices/…`) and serving smabo-web | `gateway.dart` |
| mDNS (`smabo-app.local`) | `mdns.dart` |

: Inside the server (smabo_server) {#tbl-n83}

The phone's IMU (`/imu/data`) is converted to ROS time by smabo-ros's `server_bridge` and published on `/imu/data`.
For how it is used in SLAM, see [Evaluating the phone's IMU](/architecture/design/smabo-ros-tuning/#evaluating-the-phones-imu-measured-2026-11-22).

## Used in front (no background support)

smabo-app is used with the face screen in front.
Behavior while another app is in front (background) is intentionally not supported for now.
@tbl-b31 lists the state of the code involved.

| Item | Current state | Basis |
|---|---|---|
| Mechanism to keep running in the background | Not added. There is no Android foreground service and no handling of app state changes | Own |
| Keeping the screen on | `FLAG_KEEP_SCREEN_ON` in `MainActivity.kt` on Android, `isIdleTimerDisabled` in `AppDelegate.swift` on iOS | Own |
| Communication in the background | On a real Android device, other devices cannot connect to the server (`:9090`) or the settings REST API (`:8081`). They connect again when it comes back to the front | Own |
| iOS declarations | `UIBackgroundModes` in `Info.plist` is `audio` only. The server's behavior in the background has not been checked | Own |

: State of the code involved in the background {#tbl-b31}

## Inside the app (the Flutter side)

@fig-f82 shows smabo-app's four layers.

![smabo-app has four layers inside. The screens (ui/: face, settings, face settings, smabo-web) use the state (AppState in state/). AppState runs the services (services/: sensors, speech, reading aloud, image processing, camera, settings API). The communication layer (core/wire/) connects to the server at 127.0.0.1:9090. Hiding and showing what is around the face is held by the face screen's ChromeViewModel](/images/design/app-parts.drawio.svg)

: smabo-app's four layers {#fig-f82}

@tbl-m5 lists what each layer contains and its files.

| Layer | What | Files (under `lib/`) |
|---|---|---|
| Screens | The face, settings, face settings, smabo-web inside the app. A connection and voice bar is laid over the top of the face and a sensor on/off bar over the bottom, hidden after a while without touching | `ui/face/`, `ui/settings/`, `ui/web/`, `ui/home_pager.dart`, `ui/widgets/` |
| State | Connects the services and the connection, and tells the screens when things change. Choosing and editing expressions, the phone's settings (REST) | `state/app_state.dart`, `app_state_expressions.dart`, `app_state_config.dart` |
| Services | Running the server, IMU and GPS, speech recognition, reading aloud, image processing, camera video, the phone's battery, settings API (`:8081`) | `services/server_service.dart`, `sensor_service.dart`, `speech_service.dart`, `tts_service.dart`, `vision_service.dart`, `webrtc_service.dart`, `battery_service.dart`, `config_server.dart` |
| Communication | WebSocket to the server (reconnects when dropped), making and reading JSON in the same form as ROS, commands with a result | `core/connection/`, `core/wire/ws_client.dart`, `ros_compat.dart`, `commands.dart` |
| Data shapes and calculations | App settings, eye shapes and expressions, the phone settings JSON, image processing settings and decisions (the part without OpenCV), the screen text | `core/models/`, `core/vision/`, `core/i18n/` |

: What each layer contains, and its files {#tbl-m5}

- Only `ros_compat.dart` knows the shape of ROS messages. The app does not run ROS; it sends and receives JSON in the same form as ROS.
- The services know nothing about the screens. `AppState` connects both.
- The phone's battery is sent on `/battery_state` (`location` is `phone`) every minute and when the charging state changes (`battery_plus`).
- The phone's camera is announced on `/cameras` as `phone` (the field of view comes from the image processing settings). `/camera/snapshot` is answered only when `camera` is empty or `phone`.
- The screen text uses the English sentences themselves as keys, and the Japanese is in `core/i18n/ja.dart`. `test/i18n_test.dart` checks that every string in `lib/` has Japanese.

## The phone IMU's orientation

`sensor_service.dart` makes one IMU value each time a gyro value comes in. The time is when the sensor measured it, not when it was sent.
Values less than `0.8 / rate_hz` seconds after the previous one are dropped (slightly early ones pass, so jitter does not halve the number sent).

The orientation (`orientation`) is found with a complementary filter that blends the gyro and acceleration ([Calculations](/architecture/design/algorithms/#the-phone-imus-orientation-complementary-filter)).

## Distance traveled (odometry)

The server does not calculate odometry. It delivers the `/odom` integrated by the device that drives (smabo-mcu), and uses it for the distance traveled in the LLM's tools too ([Calculations](/architecture/design/algorithms/#calculating-distance-traveled-odometry)).

- The wheels in `/joint_states` (`wheel_joints` in `/mobile_robot_info`) are only delivered, and used in `get_status` to tell which wheels turned.
- `/odom` that the phone's settings say not to send out is delivered only to smabo-web.

## Calculating how to move the arm's tip

When the LLM tool `move_arm` moves the tip, the server's `arm.dart` finds the joint angles.
It is solved by inverse kinematics with damped least squares ([Calculations](/architecture/design/algorithms/#calculating-how-to-move-the-arms-tip-inverse-kinematics)).
