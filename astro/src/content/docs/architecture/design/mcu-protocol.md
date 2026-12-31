---
title: "The microcontroller's communication"
description: "The messages the microcontroller receives and sends, and its settings REST API."
---

<div class="points">

**Summary**

- Commands come in over WebSocket, and settings and modes over REST.
- It receives six things: driving, servos, stopping and checks. It sends angles, odometry, distances, sensor values, battery, the current settings and so on.
- "No reflection" and "nothing there" for distances are `null`.
- Fields, units and JSON examples are in [Topics and messages](/architecture/design/topics/); this page describes what the microcontroller does.

</div>

@fig-p52 shows what the microcontroller exchanges with the server.

![The microcontroller receives /cmd_vel, /joint_trajectory, /joint_command, /emergency_stop, /ping and /server/info over WebSocket, and sends /joint_states, /odom, /scan, /range, /sensor_values, /battery_state, /diagnostics, /joint_info, /mobile_robot_info, /sensor_info, /config, /hello, /pong and notices. Settings and modes come from the server over REST (GET and POST /config, POST /mode, GET /status). Commands and settings from smabo-web are also relayed by the server](/images/design/mcu-io.drawio.svg)

: What the microcontroller exchanges {#fig-p52}

## Connection information

@tbl-h47 lists the connection information.

| Item | Value |
|---|---|
| WebSocket | RFC 6455 (text frames). The microcontroller connects to the server (smabo-app) as a **client** |
| Where it connects | `ws://<server-host>:<port>` (`server.host` / `server.port`, default port `9090`) |
| Format | UTF-8 JSON, 1 message = 1 frame |
| Authentication | None (meant for use on a trusted LAN) |
| REST API | `http://<microcontroller IP>:<http.port>/` (default 80). Settings and modes ([REST API](#rest-api-settings-and-modes)) |

: Connection information {#tbl-h47}

> Below, publishes "server → microcontroller" and "microcontroller → server" are logical exchanges with smabo-web and others,
> relayed by the server (the physical peer is always the server).
>
> How the server handles the `/joint_info`, `/mobile_robot_info` and `/sensor_info` the microcontroller sends is in [The robot's devices](/architecture/design/routing/#the-robots-devices).
> Topic names are the same for sending and receiving (the `/odom` the microcontroller sends also reaches smabo-web as `/odom`).

## Server → microcontroller (receiving)

The microcontroller handles only `publish` and ignores other ops (settings and modes come over REST).

### `/cmd_vel` (driving control)

Fields and example: [`/cmd_vel`](/architecture/design/topics/#cmd_vel)

> If the next message does not arrive within `dc.cmd_timeout` seconds, the motors stop automatically.
> In open loop (`dc_drive`), `_full_duty_speed()`, decided by `max_linear` / `max_angular`, is duty 1.0.

### `/joint_trajectory` (servo control)

Fields and example: [`/joint_trajectory`](/architecture/design/topics/#joint_trajectory)

> - `joint_names` gives the target servos. Names not registered in `servos.joints` and joints with `enabled=false` are ignored
> - The unit of `positions` is **radians** (ROS standard)
> - Single and multiple points are handled the same way by `load_trajectory()`
> - Each point's `time_from_start` is converted to an absolute time and queued, and the `run()` loop updates `_target` when that time is reached
> - A single point with `time_from_start=0` is applied at the next `run()` tick (≤20 ms)
> - It follows smoothly within the speed limit of `max_speed` (deg/s) (`0` = move at once)
> - Manual commands are accepted even when `behavior` is `"random"` (overwritten at the next random firing)
> - The angle of the last point is saved at once as `last_angle`, so it returns to that angle at the next startup even after power is cut

### `/joint_command` (velocity-controlled servos)

Fields and example: [`/joint_command`](/architecture/design/topics/#joint_command)

> - Only joints with `"mode": "velocity"` (360° servos) receive it. Other names are ignored
> - The middle of the pulse range is stop, and both ends are the top speed (`max_speed`) in each direction
> - It stops if no command arrives for 0.5 seconds (the same rule as the wheels)

### `/emergency_stop` (stopping)

Fields and example: [`/emergency_stop`](/architecture/design/topics/#emergency_stop)

> - `true` stops the wheels, holds the servos where they are, and stops velocity-controlled servos too
> - Until `false` comes, `/cmd_vel`, `/joint_trajectory` and `/joint_command` are not accepted
> - Stopping and releasing are announced to smabo-web with a notice. It is a software stop, not a safety function

### `/ping` (connectivity check)

Fields and example: [`/ping`](/architecture/design/topics/#ping)

→ The microcontroller returns the same `data` on `/pong`.

### `/server/info` (checking the protocol)

Fields and example: [`/server/info`](/architecture/design/topics/#serverinfo)

> When the protocol number differs from the microcontroller's `protocol_gen.PROTOCOL_VERSION`, the microcontroller warns with a notice (each warning only once).

## Microcontroller → server (sending)

**Right after connecting** (`ServerLink.handshake`): it `advertise`s the topics it sends and `subscribe`s to the topics it reads. Then it sends
`/hello`, `/joint_info`, `/mobile_robot_info`, `/sensor_info` and `/config`, in that order.

```json
{"op": "advertise", "topic": "/odom", "type": "nav_msgs/msg/Odometry"}
{"op": "subscribe", "topic": "/cmd_vel", "type": "geometry_msgs/msg/Twist"}
```

### `/joint_states` — `sensor_msgs/JointState`

Fields and example: [`/joint_states`](/architecture/design/topics/#joint_states)

> The unit of `position` is **radians** (ROS standard). Servos send at **20 Hz** by default.
> It can be changed with `servos.joint_states_rate` (`0` disables it). Sent only when `modes.servos = true`.
> The wheels (`<wheel name>_wheel_joint`) send their angle and speed (rad/s) in a separate `/joint_states`, at the same rate as `/odom`.

### `/odom` — `nav_msgs/Odometry`

Fields and example: [`/odom`](/architecture/design/topics/#odom)

> The body velocity is worked out from the wheel speeds measured by the encoders, and the microcontroller integrates it and sends it (`odom.py`). The server delivers it as it is.
> Sent at **20 Hz** by default (`encoder.publish_rate`). Not sent when `encoder_drive` mode is disabled.
> The covariance and frame names come from `encoder.covariance.*`, `encoder.odom_frame` and `encoder.base_frame` in the settings.

### `/scan` — `sensor_msgs/LaserScan`

Fields and example: [`/scan`](/architecture/design/topics/#scan)

> For each turn, it sends `lidar.bins` distances. Only when `modes.lidar = true`. Angles are already converted to the robot's direction (counterclockwise positive), and
> `lidar.clockwise` and `lidar.angle_offset` match the LiDAR's direction (the offset goes into `angle_min`).
> `ranges` are in the order measured (from the start of the turn = raw angle 0), and `header.stamp` is the start of the turn (microcontroller clock).
> For a clockwise LiDAR (the default), `angle_increment` is negative.

### `/range` — `sensor_msgs/Range`

Fields and example: [`/range`](/architecture/design/topics/#range)

> For each sensor in `sensors` in the settings, it sends at `rate` (10 Hz by default). `header.frame_id` is the name written in the settings.
> When nothing is within range, `range` is `null`; when something is touching, it is 0. Nothing is sent when the sensor does not answer.

### `/sensor_values` — `smabo_interfaces/SensorValues`

Fields and example: [`/sensor_values`](/architecture/design/topics/#sensor_values)

> The values of sensor drivers that return values other than distance (those with `UNITS`) are sent every `rate`.
> Value names are `<sensor name>/<value name>`, and `device` is the microcontroller's host name.

### `/battery_state` — `sensor_msgs/BatteryState`

Fields and example: [`/battery_state`](/architecture/design/topics/#battery_state)

> For each battery in `batteries` in the settings, it sends at 0.2 Hz by default. `location` is the name written in the settings.
> The remaining charge (`percentage`) is worked out from the `full` and `empty` voltages. The default is empty, so nothing is sent.

### `/diagnostics` — `diagnostic_msgs/DiagnosticArray`

Fields and example: [`/diagnostics`](/architecture/design/topics/#diagnostics)

> Sent at level 2 when a part (driver) can no longer be read, and at level 0 when it can be read again.

### `/joint_info`, `/mobile_robot_info`, `/sensor_info`

Fields and examples: [`/joint_info`](/architecture/design/topics/#joint_info), [`/mobile_robot_info`](/architecture/design/topics/#mobile_robot_info), [`/sensor_info`](/architecture/design/topics/#sensor_info)

> Sent each time it connects to the server and each time settings or modes change over REST. `robot_info.py` makes the shared form from the settings.
> What they contain is in [Shared information for joints, driving and sensors](/architecture/design/robot-info/).

### `/config` — `std_msgs/String`

Fields and example: [`/config`](/architecture/design/topics/#config)

> Sent at the same times as the three above. smabo-web's settings screen receives it as a notice of change. The server does not read it.
> Any program can receive it, so Wi-Fi is not included.

### `/hello` — `smabo_interfaces/Hello` / `/pong` — `std_msgs/String`

Fields and examples: [`/hello`](/architecture/design/topics/#hello), [`/pong`](/architecture/design/topics/#pong)

### `notice` — notices (shown in smabo-web)

```json
{"op": "notice", "message": "Rebooting to apply pin/hw changes: dc.pins"}
```

> Used to announce a restart (it restarts after about 500 ms; restarting takes about 3–5 seconds) and to warn about a protocol number mismatch.

## REST API (settings and modes)

This is `ConfigHTTPServer` in `http_server.py`. smabo-web calls it through the server's (smabo-app's) `/devices/smabo-mcu/…` (@tbl-m48).

| Method, path | Body | Response | What it does |
|---|---|---|---|
| `GET /config` | ― | All settings (JSON) | `wifi.password` is `"****"` |
| `POST /config` | A partial patch of the settings | `{"ok": true}` | Deep-merges and saves. Pin and bus changes [restart it](/architecture/design/mcu-config/#forced-restart-machinereset) |
| `POST /mode` | Partial modes | `{"ok": true}` | Enables or disables subsystems ([Switching modes](/architecture/design/mcu-flows/#switching-modes)) |
| `GET /status` | None | `{"servo_driver", "lidar", "encoders", "sensors", "modes"}` | Connection state of the parts. What cannot be checked is `null` |
| `OPTIONS *` | ― | 204 | CORS preflight |

: REST API (settings and modes) {#tbl-m48}

```json
{"servos": {"behavior": "random",
            "random_groups": [{"name": "neck", "joints": ["head_pan", "head_tilt"], "interval": [1.0, 3.0]}]}}
```

```json
{"servos": true, "encoder_drive": true, "lidar": true}
```

> - `POST /config` deep-merges only the part sent (keys left out are unchanged). `wifi.password` is ignored when it is `"****"`, so sending back what `GET` returned does not erase the password.
> - `modes` in `POST /mode` can be partial. Modes not given keep their current value. `dc_drive` and `encoder_drive` cannot both be `true` (`encoder_drive` wins).
> - 400 if the body is not JSON, 404 for unknown paths.
> - From a browser, only pages opened inside the LAN can call it (that `Origin` is allowed with CORS). Pages from other sites get 403.
