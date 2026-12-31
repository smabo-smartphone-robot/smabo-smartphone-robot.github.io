---
title: "smabo-sim"
description: "How the simulator that stands in for the real robot is built inside."
---

<div class="points">

**Summary**

- smabo-sim talks with the same topics and the same API as the real robot, so the other side cannot tell them apart.

</div>

Its role and how it connects are in [Component roles](/architecture/design/components/). This page describes how it is built inside.

- **The same as the real robot**: The connection to the server, the topics, and the REST API (`GET/POST /config`, `POST /mode`, `GET /status`; 8080 when port 80 is not available). So smabo-web and the server do not tell the simulator from the real robot.
- **Trying it without a phone**: Connect to `dart run smabo_server` on a PC.
- **Copies of the microcontroller**: The driving controller (`firmware.DriveFirmware`) is a copy of smabo-mcu's `dc_motors.py`. The base's kinematics (`firmware.DiffKinematics`) is a copy of `drive_diff.py`, and the simulator too has only two wheels, left and right. CI checks out smabo-mcu too and checks that the copies behave the same as the originals. The setting defaults (`config.DEFAULTS`) are a copy of `config.py`.
  `tests/test_firmware_parity.py` loads smabo-mcu's files from next door and checks that the defaults and the drive output (duty) match (skipped when smabo-mcu is not there).

@fig-f80 shows the copies of smabo-mcu.

![smabo-mcu's drive_diff.py, dc_motors.py, config.py and wheel_publisher.py are copied into smabo-sim's firmware (DiffKinematics, DriveFirmware), config and robot.py. tests/test_firmware_parity.py loads both and compares them. smabo-sim connects to the server with the same topics and REST as the real robot](/images/design/sim-copies.drawio.svg)

: Copies of smabo-mcu {#fig-f80}

## Inside the simulator

@fig-n98 shows smabo-sim's parts.

![smabo-sim has two stand-ins that connect to the server over WebSocket. The smabo-mcu stand-in is robot.py, firmware.py and an engine (kinematic or mujoco); the smabo-app stand-in is the face, voice, camera and settings in phone/. The engine uses the world (world.py) and models (models.py). HTTP is the REST on :80 and /view and /phone on :8090](/images/design/sim-parts.drawio.svg)

: smabo-sim's parts {#fig-n98}

@tbl-n10 lists what is inside the simulator.

| Part | Files (under `smabo_sim/`) | What it does |
|---|---|---|
| Microcontroller stand-in | `robot.py`, `firmware.py`, `random_motion.py`, `robot_info.py`, `odom.py`, `link.py` | The same connection, topics, modes and REST as smabo-mcu. Driving control, `/odom` and the wheels' `/joint_states`, stopping on `/emergency_stop`, and servo motion are copies of the microcontroller. There are no velocity-controlled joints, and `/joint_command` is received and ignored. Only the time differs from the microcontroller: it uses the host's clock |
| Phone stand-in | `phone/` | The face (expressions, gaze, blinking, speech bubble), `/imu/data`, `/gps/fix`, camera photos and WebRTC video, reading aloud, talking to it (typed text, synthesized voice, microphone, WAV), the phone's `/config` |
| Engines | `engines/` | What actually happens with the wheels, encoders, LiDAR and servos. @tbl-k67 |
| World | `world.py`, `worlds/room.yaml` | The shape of the room and the image processing targets. Described after this table |
| Models | `models.py` | The robot at each stage of the roadmap (phone, base, hand, neck, mobile, encmobile, arm, nav). Choosing one turns on only the modes and servos of the parts at that stage |
| HTTP | `http_api.py`, `view.py` | The REST (`:80`) has only what the microcontroller has. Simulator-only things are on `:8090`: the 3D view `/view` (switching models, moving targets) and the imitated phone `/phone` (screen, camera, talking to it with `POST /phone/speech`) |
| Exporting maps | `__main__.py`, `world.py` | `smabo-sim export-map <world> -o <name>` makes a Nav2 map from a world |
| Image processing targets | `scripts/make_vision_targets.py` | Makes the ArUco, QR code and face images |

: Inside the simulator {#tbl-n10}

There are two engines. The firmware layer (what it was told to do) stays the same, and only what happens changes (@tbl-k67).

| | kinematic (default, fast) | mujoco (physics, needs extra libraries) |
|---|---|---|
| Wheels | Approach the target speed with a first-order lag (`sim.motor_time_constant`) | Turned by DC motor torque that is strongest when stopped and zero at full speed. They move by tire-floor friction, so they slip |
| Walls | Motion into a wall does not happen. The wheels keep turning, so odometry drifts | Contact stops it. Even when the wheels slip, the encoders keep counting |
| Encoders | Multiplicative noise (`sim.encoder_noise`) on the wheels' travel | The same noise on the actual rotation of the wheel joints |
| LiDAR | Cast rays into the world from the `laser` position, with noise (`sim.lidar_noise`). 0 when nothing is hit | Cast 360 rays in the plane of `laser`. If the body tilts, the plane tilts too |
| Servos | Stay at the commanded angle. Do not hit anything | Position servos with a torque limit (SG90). Stopped by shelves and the floor. `/joint_states` gives the commanded angle, as on the microcontroller |
| Phone | None | Shows the face on the screen of the phone in the front holder, and makes the front camera and IMU |

: Differences between the engines {#tbl-k67}

A world is YAML that places shapes in `map` coordinates (m, degrees).

- **Shapes**: `room` (four walls), `box`, `wall`, `cylinder`. The LiDAR sees only one horizontal plane, so only the shapes' outlines are used.
- **Height**: MuJoCo also uses each shape's height (`height`).
- **Targets (`targets`)**: Image processing targets (ArUco, QR code and face images on posts, and colored balls and boxes). They are not obstacles and can be swayed sideways to try following.
