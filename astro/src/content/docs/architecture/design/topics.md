---
title: "Topics and messages"
description: "The list of data passing through the server, with each one's fields, units and JSON examples."
---

<div class="points">

**Summary**

- There are 46 topics in all, divided into 8 uses.
- The [list](#list) comes first, followed by a description of each one (sender and receiver, fields, example).
- The format is the same JSON as ROS 2's rosbridge. Where a standard ROS type exists it is used; otherwise smabo's own types (`smabo_interfaces`) are used.

</div>

## Reading the tables

@tbl-c73 explains how to read the tables.

| Name | Meaning |
|---|---|
| web | smabo-web (browser) |
| app | smabo-app's face, sensors and image processing |
| mcu | smabo-mcu |
| external | Programs added to and connected with smabo. The tables show what smabo-ros uses |
| server | The server itself |

: Reading the tables {#tbl-c73}

> The tables list which of smabo's programs use which topics; they are not restrictions. Every program can use all topics except [the server-only ones](/architecture/design/routing/#your-own-programs), and topics of its own.
> To read a topic, sign up with `subscribe` after connecting. It reaches only those who signed up, and what you send does not come back to you.

## Shared rules

The JSON is compatible with rosbridge v2.0. The examples on this page show only the contents of `msg` below.

```json
{"op": "publish", "topic": "/cmd_vel", "msg": {"linear": {"x": 0.2}, "angular": {"z": 0.3}}}
```

@tbl-n84 lists the shared rules.

| Rule | Contents |
|---|---|
| Types | Messages with fixed fields are sent as standard ROS types or smabo's own types (`smabo_interfaces`; the source of truth is `messages.json` in smabo-protocol) |
| Omitted fields | The same as the type's default (0, false, empty string, empty list). Exceptions are written in the tables |
| Time and coordinates | Every `header` has the form `{"stamp": {"sec": <int>, "nanosec": <int>}, "frame_id": <string>}` |
| Units | m, rad, seconds. Directions: x forward, y left, z up (REP-103) |
| `uint8[]` | Audio and photo data. Sent as a base64 string |
| `std_msgs/String` | JSON or text inside is used only for settings whose fields differ per device or firmware (`/config`, `/phone/config`, `/vision/config`, `/vision/config/set`) and for round-trip checks (`/ping`, `/pong`) |
| `id` | A string tying a request to its result. The result comes back with the same `id` |

: Shared rules {#tbl-n84}

## List

Pressing a topic name moves to its detailed description.

@tbl-c22 lists driving and joints.

| Topic | Contents | Sent by | Received by |
|---|---|---|---|
| [`/cmd_vel`](#cmd_vel) | Driving command (velocity and angular velocity) | web, app, external | mcu, external |
| [`/odom`](#odom) | Position integrated from wheel speeds | mcu | web, server, external |
| [`/joint_trajectory`](#joint_trajectory) | Servo trajectory | web, app, external | mcu, external |
| [`/joint_states`](#joint_states) | Joint angles and speeds (servos and wheels) | mcu | web, app, server, external |
| [`/joint_command`](#joint_command) | Commands for joints moved by speed | web, external | mcu, external |
| [`/emergency_stop`](#emergency_stop) | Stop, or stop stopping | web, server, external | web, mcu, server, external |

: Driving and joints {#tbl-c22}

@tbl-f69 lists robot information.

| Topic | Contents | Sent by | Received by |
|---|---|---|---|
| [`/mobile_robot_info`](#mobile_robot_info) | Driving information (whether it can drive now, whether it can measure how far it moved, speed limits, wheel spacing and radius, body size) | mcu, server | web, server, external |
| [`/joint_info`](#joint_info) | List of joints and, when known, the arm's shape | mcu, server | web, app, server, external |
| [`/sensor_info`](#sensor_info) | Mounting positions of distance-measuring sensors | mcu, server | server, external |
| [`/cameras`](#cameras) | List of cameras and their mounting positions | app, server | web, server, external |

: Robot information {#tbl-f69}

@tbl-c62 lists sensors.

| Topic | Contents | Sent by | Received by |
|---|---|---|---|
| [`/scan`](#scan) | LiDAR distances | mcu | web, server, external |
| [`/range`](#range) | The value of one range sensor | mcu | web, server, external |
| [`/imu/data`](#imudata) | The phone's IMU | app | web, server, external |
| [`/gps/fix`](#gpsfix) | The phone's GPS | app | web, server, external |
| [`/sensor_values`](#sensor_values) | Values from any kind of sensor (name, value, unit) | mcu | web, server, external |
| [`/battery_state`](#battery_state) | Battery state | app, mcu | web, server, external |
| [`/diagnostics`](#diagnostics) | Part status and problems | mcu | web, server, external |

: Sensors {#tbl-c62}

@tbl-f21 lists face and voice.

| Topic | Contents | Sent by | Received by |
|---|---|---|---|
| [`/robot_face/expression`](#robot_faceexpression) | Switching the expression | web, external | app, external |
| [`/robot_face/expression/result`](#robot_faceexpressionresult) | Result of /robot_face/expression | app | web, server, external |
| [`/robot_face/look_at`](#robot_facelook_at) | Where the eyes follow | web, external | app, external |
| [`/speech/say`](#speechsay) | Reading aloud | web, external | app, external |
| [`/speech/say/result`](#speechsayresult) | Result of /speech/say | app | web, server, external |
| [`/speech/audio`](#speechaudio) | Recorded audio (WAV) | app | server, external |
| [`/speech_to_text`](#speech_to_text) | Speech recognition result | app, server, external | web, server, external |

: Face and voice {#tbl-f21}

@tbl-k47 lists camera and image processing.

| Topic | Contents | Sent by | Received by |
|---|---|---|---|
| [`/vision/config`](#visionconfig) | Image processing settings (JSON) | app | web, server, external |
| [`/vision/config/set`](#visionconfigset) | Request to change image processing settings | web | app |
| [`/vision/detections`](#visiondetections) | Image processing detections | app | web, server, external |
| [`/vision/markers`](#visionmarkers) | AR marker numbers and QR contents seen by the camera | app | web, external |
| [`/camera/snapshot`](#camerasnapshot) | Ask for one photo from the camera | server | app |
| [`/camera/snapshot/result`](#camerasnapshotresult) | Result of /camera/snapshot | app | server |
| [`/webrtc/preview`](#webrtcpreview) | Start or stop the preview video (web → camera sender) | web | app, server |
| [`/webrtc/preview/offer`](#webrtcpreviewoffer) | WebRTC signaling (camera sender = app → web) | app | web |
| [`/webrtc/preview/answer`](#webrtcpreviewanswer) | WebRTC signaling (web → camera sender) | web | app |
| [`/webrtc/preview/ice_candidate`](#webrtcpreviewice_candidate) | WebRTC signaling (web → camera sender) | web | app |
| [`/webrtc/offer`](#webrtcoffer) | WebRTC signaling (app → external program) | app | external |
| [`/webrtc/answer`](#webrtcanswer) | WebRTC signaling (external program → app) | external | app |
| [`/webrtc/ice_candidate`](#webrtcice_candidate) | WebRTC signaling (app → external program) | app | external |

: Camera and image processing {#tbl-k47}

@tbl-e14 lists LLM and tools.

| Topic | Contents | Sent by | Received by |
|---|---|---|---|
| [`/llm/prompt`](#llmprompt) | Talk to the LLM conversation host in text, without voice | external | server |
| [`/llm/response`](#llmresponse) | The conversation host's answer | server | web, external |
| [`/tools/list`](#toolslist) | An external program registers tools for the LLM | external | server |
| [`/tools/status`](#toolsstatus) | Result of /tools/list | server | external |
| [`/tools/call`](#toolscall) | Calling a registered tool | server | external |
| [`/tools/result`](#toolsresult) | Result of /tools/call | external | server |
| [`/tools/cancel`](#toolscancel) | Asks for a running tool to stop | server | external |

: LLM and tools {#tbl-e14}

@tbl-k92 lists settings.

| Topic | Contents | Sent by | Received by |
|---|---|---|---|
| [`/config`](#config) | The microcontroller's current settings (JSON without Wi-Fi) | mcu | web, external |
| [`/phone/config`](#phoneconfig) | The phone's whole settings (JSON) | app | web, external |

: Settings {#tbl-k92}

@tbl-h65 lists connection.

| Topic | Contents | Sent by | Received by |
|---|---|---|---|
| [`/hello`](#hello) | Self-introduction (name, version, protocol number, REST port) | web, app, mcu, external | server |
| [`/server/info`](#serverinfo) | The server's (smabo-app's) protocol number and version | server | web, app, mcu, external |
| [`/server/clients`](#serverclients) | List of what is connected | server | web, app |
| [`/ping`](#ping) | WebSocket round-trip check (web → microcontroller) | web | mcu |
| [`/pong`](#pong) | Reply to /ping (microcontroller → web) | mcu | web |

: Connection {#tbl-h65}

## Driving and joints

Commands to drive and to move the arms and neck, and the resulting values.

### /cmd_vel

**Sent by**: web, app, external / **Received by**: mcu, external<br/>**Type**: `geometry_msgs/msg/Twist`

Driving command (velocity and angular velocity) (@tbl-j19).

| Field | Type and unit | Meaning |
|---|---|---|
| `linear.x` | `float64` m/s | Forward speed |
| `angular.z` | `float64` rad/s | Turning speed (counterclockwise positive) |

: /cmd_vel {#tbl-j19}

```json
{
  "linear":  {"x": 0.2,  "y": 0.0, "z": 0.0},
  "angular": {"x": 0.0,  "y": 0.0, "z": 0.3}
}
```

> To keep moving, keep sending. If it stops, the driving device stops (on the microcontroller, after [`dc.cmd_timeout` seconds](/architecture/design/mcu-protocol/#cmd_vel-driving-control)).

### /odom

**Sent by**: mcu / **Received by**: web, server, external<br/>**Type**: `nav_msgs/msg/Odometry`

Position integrated from wheel speeds. The device that can measure how far it moved (smabo-mcu) integrates and sends it itself, and the server delivers it (@tbl-f71).

| Field | Type and unit | Meaning |
|---|---|---|
| `header` | `std_msgs/Header` | Time and the coordinate frame name (`frame_id` is `odom`) |
| `child_frame_id` | `string` | Name of the body's coordinate frame |
| `pose.pose` | `geometry_msgs/Pose` m | Position and orientation (orientation as a quaternion) |
| `twist.twist` | `geometry_msgs/Twist` m/s, rad/s | Current velocity and angular velocity |
| `pose.covariance`, `twist.covariance` | `float64[36]` | How certain it is (variance) |

: /odom {#tbl-f71}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "odom"},
  "child_frame_id": "base_link",
  "pose":  {"pose":  {"position": {"x": 0.0, "y": 0.0, "z": 0.0},
                      "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0}},
            "covariance": ["…6×6 row-major, 36 elements…"]},
  "twist": {"twist": {"linear":  {"x": 0.0, "y": 0.0, "z": 0.0},
                      "angular": {"x": 0.0, "y": 0.0, "z": 0.0}},
            "covariance": ["…6×6 row-major, 36 elements…"]}
}
```

> On smabo-mcu, `covariance` (36 elements each) and the frame names come from the `encoder.*` settings (`odom.py`). Inside smabo-ros, `odom_node` restamps this `/odom` with ROS time and publishes `/odom` and tf.
> When the phone settings do not send "Odometry (/odom)" outside, starting smabo-ros with `odom_source:=ros` makes `odom_node` do the same calculation from the wheel angles in `/joint_states` and from `/mobile_robot_info` (wheel joint names, radius, spacing and so on). That smabo-mcu and smabo-ros calculate the same result is checked with `odometry_cases.json` in smabo-protocol.

### /joint_trajectory

**Sent by**: web, app, external / **Received by**: mcu, external<br/>**Type**: `trajectory_msgs/msg/JointTrajectory`

Servo trajectory (@tbl-e47).

| Field | Type and unit | Meaning |
|---|---|---|
| `joint_names` | `string[]` | Names of the joints to move, as announced in `/joint_info` |

: Fields of /joint_trajectory {#tbl-e47}

The contents of `points[]` are as in @tbl-k44.

| Field | Type and unit | Meaning |
|---|---|---|
| `positions` | `float64[]` rad | Goal angles, in the same order as `joint_names` |
| `velocities` | `float64[]` rad/s | May be empty |
| `time_from_start` | `Duration` s | Time from the start of the trajectory ([how the microcontroller handles it](/architecture/design/limits/)) |

: Fields of points[] {#tbl-k44}

```json
{
  "joint_names": ["head_pan", "arm_joint_1"],
  "points": [
    {
      "positions": [0.5, -0.2],
      "velocities": [],
      "time_from_start": {"sec": 1, "nanosec": 0}
    }
  ]
}
```

> How the microcontroller moves them (unknown joints, speed limits, multiple points) is in [Servo control](/architecture/design/mcu-protocol/#joint_trajectory-servo-control).

### /joint_states

**Sent by**: mcu / **Received by**: web, app, server, external<br/>**Type**: `sensor_msgs/msg/JointState`

Servo and wheel angles (@tbl-k62). Wheels are sent at the same rate as `/odom` when there are encoders. Their names are `wheel_joints` in `/mobile_robot_info` (`left_wheel_joint` and so on), in the same shape as ROS 2's joint_state_broadcaster.

| Field | Type and unit | Meaning |
|---|---|---|
| `header` | `std_msgs/Header` | Time and the coordinate frame name |
| `name` | `string[]` | Joint names |
| `position` | `float64[]` rad | Angles, in the same order as `name`. Whether a servo's angle is actually measured or commanded is told by `reads_position` in `/joint_info`. For wheels, the angle turned since startup |
| `velocity` | `float64[]` rad/s | Wheel speeds. Servos send 0 |
| `effort` | `float64[]` | The microcontroller sends 0 or omits it |

: /joint_states {#tbl-k62}

```json
{
  "header": {"stamp": {"sec": 1234, "nanosec": 0}, "frame_id": ""},
  "name":     ["left_hand", "right_hand", "head_pan",
               "arm_joint_1", "arm_joint_2", "arm_joint_3", "arm_joint_4"],
  "position": [0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0],
  "velocity": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
  "effort":   [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
}
```

An example for wheels.

```json
{
  "header": {"stamp": {"sec": 1234, "nanosec": 50000000}, "frame_id": ""},
  "name":     ["left_wheel_joint", "right_wheel_joint"],
  "position": [12.6, 13.1],
  "velocity": [6.1, 6.8]
}
```

### /joint_command

**Sent by**: web, external / **Received by**: mcu, external<br/>**Type**: `sensor_msgs/msg/JointState`

Commands for joints moved by speed (`command` is `velocity` in `/joint_info`; 360° servos and so on) (@tbl-q31). It stops if nothing arrives for 0.5 seconds. As with `/cmd_vel`, keep sending to keep it moving.

| Field | Type and unit | Meaning |
|---|---|---|
| `name` | `string[]` | Joint names |
| `velocity` | `float64[]` rad/s | Speeds. m/s for prismatic joints. In the same order as `name` |

: /joint_command {#tbl-q31}

```json
{"name": ["turntable"], "velocity": [1.5]}
```

> The server's LLM turns it for a set number of seconds and stops with the tool `spin_joint` ([LLM and MCP](/architecture/design/llm/)).

### /emergency_stop

**Sent by**: web, server, external / **Received by**: web, mcu, server, external<br/>**Type**: `std_msgs/msg/Bool`

Stops the robot (@tbl-q32). `true` stops it, and it stays stopped until `false` arrives. Anyone can send it. While stopped, the server does not deliver `/cmd_vel`, `/joint_trajectory` or `/joint_command`, and refuses the LLM's moving tools. The server re-delivers the current value, including to those who connect later.

| Field | Type and unit | Meaning |
|---|---|---|
| `data` | `bool` | `true` stops. `false` stops stopping |

: /emergency_stop {#tbl-q32}

```json
{"data": true}
```

> It is a stop in software, not a safety function. It does not arrive when Wi-Fi drops, so combine it with a hardware emergency stop ([Limits](/architecture/design/limits/)).

## Robot information

Tells what can be moved and where the sensors are.

### /mobile_robot_info

**Sent by**: mcu, server / **Received by**: web, server, external<br/>**Type**: `smabo_interfaces/msg/MobileRobotInfo`

Driving information (whether it can drive now, whether it can measure how far it moved, speed limits, wheel spacing, radius and joints, body size). The driving device sends it on connecting and when it changes. The server gathers and delivers those of the connected devices. Whatever drives (LLM tools, odometry calculation, smabo-web, smabo-ros) reads it. front, back, left and right are used to stop before obstacles (smabo's size if absent) (@tbl-h19).

| Field | Type and unit | Meaning |
|---|---|---|
| `enabled` | `bool` | Whether it can drive with `/cmd_vel` now |
| `measured` | `bool` | Whether it can measure how far it actually moved (sends its own `/odom`) |
| `max_linear` | `float64` m/s | Forward speed limit |
| `max_angular` | `float64` rad/s | Turning speed limit |
| `max_lateral` | `float64` m/s | Sideways speed limit (`linear.y` of `/cmd_vel`). 0 means it cannot move sideways and ignores `linear.y` |
| `min_turning_radius` | `float64` m | Radius of the smallest circle it can turn. 0 means it can turn in place (car-shaped bases cannot) |
| `wheel_separation` | `float64` m | Spacing between the left and right wheels |
| `wheel_radius` | `float64` m | Wheel radius |
| `wheel_joints` | `string[]` | Names of the wheel joints sent in `/joint_states`, in driving order; left, right for two wheels. Not sent if empty |
| `odom_frame` | `string` | Name of `/odom`'s coordinate frame (also used when smabo-ros builds it from the wheels' `/joint_states`) |
| `base_frame` | `string` | Name of the body's coordinate frame |
| `covariance` | `OdomCovariance` | Spread (variance) of the odometry. 0 means "unknown", and 0.001 is used |
| `front` | `float64` m | From `base_link` to the robot's front edge. Front, back, left and right are either all present or all absent |
| `back` | `float64` m | To the back edge |
| `left` | `float64` m | To the left edge |
| `right` | `float64` m | To the right edge |

: Fields of /mobile_robot_info {#tbl-h19}

The contents of `covariance` are as in @tbl-h97.

| Field | Type and unit | Meaning |
|---|---|---|
| `pose_xx` | `float64` m² | Forward-back position |
| `pose_yy` | `float64` m² | Left-right position |
| `pose_aa` | `float64` rad² | Heading |
| `twist_vv` | `float64` (m/s)² | Velocity |
| `twist_ww` | `float64` (rad/s)² | Angular velocity |

: Fields of covariance {#tbl-h97}

```json
{"enabled": true, "measured": true, "max_linear": 0.3, "max_angular": 1.5,
 "wheel_separation": 0.13, "wheel_radius": 0.03,
 "odom_frame": "odom", "base_frame": "base_footprint"}
```

> 0 (or omitted) for speed limits, wheel dimensions and body size means "unknown".
> How it is used is in [Shared information for joints and mobile robots](/architecture/design/robot-info/#how-it-works).

### /joint_info

**Sent by**: mcu, server / **Received by**: web, app, server, external<br/>**Type**: `smabo_interfaces/msg/JointInfo`

List of joints and, when known, the arm's shape. The device that moves joints sends it on connecting and when it changes. The server merges those of the connected devices into one and delivers it. Whatever moves joints (LLM tools, smabo-web, smabo-ros and so on) reads it. With arms, the server calculates the end effector position, and the LLM can move the end effector (@tbl-m24).

| Field | Type and unit | Meaning |
|---|---|---|
| `enabled` | `bool` | Whether it can be moved with `/joint_trajectory` now. `true` if omitted |
| `joints` | `Joint[]` | List of joints |
| `arms` | `Arm[]` | The arm's shape. Only when known |

: Fields of /joint_info {#tbl-m24}

The contents of `joints[]` are as in @tbl-k88.

| Field | Type and unit | Meaning |
|---|---|---|
| `name` | `string` | Joint name |
| `type` | `string` | `revolute` (rotating), `prismatic` (linear), `continuous` (keeps turning; no range). `revolute` if empty |
| `command` | `string` | `position` (position commanded with `/joint_trajectory`) or `velocity` (speed commanded with `/joint_command`). `position` if empty |
| `min` | `float64` rad | Lower limit of the range of motion |
| `max` | `float64` rad | Upper limit of the range of motion |
| `has_home` | `bool` | Whether `home` is set |
| `home` | `float64` rad | Resting position |
| `has_last` | `bool` | Whether `last` is set |
| `last` | `float64` rad | The last position it was at |
| `max_speed` | `float64` rad/s | Speed limit. 0 means "unknown" |
| `enabled` | `bool` | Whether it is powered. If `false`, it does not move. `true` if omitted |
| `reads_position` | `bool` | Whether `/joint_states` is the actual position. If `false`, the commanded position |

: Fields of joints[] {#tbl-k88}

The contents of `arms[]` are as in @tbl-g87.

| Field | Type and unit | Meaning |
|---|---|---|
| `name` | `string` | Arm name |
| `steps` | `ArmStep[]` | The chain from `base_link` to the end effector (same meaning as URDF joints) |
| `gripper_joint` | `string` | Name of the gripper joint. No gripper if empty |
| `gripper_open` | `float64` rad | Gripper open position |
| `gripper_closed` | `float64` rad | Gripper closed position |
| `keep_out` | `Box[]` | List of boxes the arm must not enter |

: Fields of arms[] {#tbl-g87}

The contents of `arms[].steps[]` are as in @tbl-h8.

| Field | Type and unit | Meaning |
|---|---|---|
| `xyz` | `float64[3]` m | Position from the previous step |
| `rpy` | `float64[3]` rad | Orientation from the previous step |
| `joint` | `string` | Name of the joint that moves here. Fixed if empty |
| `axis` | `float64[3]` | Axis the joint turns around. z if all 0 |

: Fields of arms[].steps[] {#tbl-h8}

The contents of `arms[].keep_out[]` are as in @tbl-d61.

| Field | Type and unit | Meaning |
|---|---|---|
| `min` | `float64[3]` m | One corner of the box (from `base_link`) |
| `max` | `float64[3]` m | The opposite corner |

: Fields of arms[].keep_out[] {#tbl-d61}

```json
{"enabled": true, "joints": [{"name": "head_pan", "type": "revolute", "min": -1.57, "max": 1.57,
                              "max_speed": 1.57, "enabled": true, "reads_position": false}]}
```

> For prismatic joints, rad becomes m.
> How it is used is in [Shared information for joints and mobile robots](/architecture/design/robot-info/#how-it-works).

### /sensor_info

**Sent by**: mcu, server / **Received by**: server, external<br/>**Type**: `smabo_interfaces/msg/SensorInfo`

Mounting positions of distance-measuring sensors. The device with the sensors sends it on connecting and when it changes. The server gathers and delivers those of the connected devices (@tbl-m76).

| Field | Type and unit | Meaning |
|---|---|---|
| `sensors` | `Sensor[]` | List of sensors |

: Fields of /sensor_info {#tbl-m76}

The contents of `sensors[]` are as in @tbl-m94.

| Field | Type and unit | Meaning |
|---|---|---|
| `name` | `string` | Sensor name. Make it the same as `header.frame_id` of `/range` and `/scan` |
| `x` | `float64` m | Position forward from `base_link` |
| `y` | `float64` m | Position to the left |
| `z` | `float64` m | Position upward. 0 means "unknown" |
| `yaw` | `float64` rad | Direction (left positive) |
| `pitch` | `float64` rad | Downward tilt (down positive, per REP 103). 0 is level |

: Fields of sensors[] {#tbl-m94}

```json
{"sensors": [{"name": "laser", "x": 0.0, "y": 0.0, "z": 0.12, "yaw": 0.0, "pitch": 0.0},
             {"name": "front", "x": 0.07, "y": 0.0, "z": 0.03, "yaw": 0.0, "pitch": 0.2}]}
```

> How it is used to stop before obstacles is in [Range sensors and obstacles](/architecture/design/robot-info/#range-sensors-and-obstacles-range-sensor_info).

### /cameras

**Sent by**: app, server / **Received by**: web, server, external<br/>**Type**: `smabo_interfaces/msg/Cameras`

List of cameras (@tbl-q33). The device with cameras (`phone` for the phone) sends it on connecting and when it changes. The server gathers and delivers those of the devices. The LLM tool `look` chooses a camera by the names here.

| Field | Type and unit | Meaning |
|---|---|---|
| `cameras` | `Camera[]` | List of cameras |

: Fields of /cameras {#tbl-q33}

The contents of `cameras[]` are as in @tbl-q34.

| Field | Type and unit | Meaning |
|---|---|---|
| `name` | `string` | The name to ask for with `/camera/snapshot`. `phone` for the phone |
| `parent` | `string` | Where it is attached. `base_link`, or an arm's name (moves with the end effector) |
| `xyz` | `float64[3]` m | Position from `parent` |
| `rpy` | `float64[3]` rad | Orientation from `parent`. If all 0, it looks forward (`base_link`'s x axis) |
| `hfov` | `float64` rad | Horizontal field of view. 0 means "unknown" |
| `width`, `height` | `uint32` px | Photo size in pixels. 0 means "unknown" |
| `depth` | `string` | If `rgbd`, it also measures distance per pixel. Not measured if empty |

: Fields of cameras[] {#tbl-q34}

```json
{"cameras": [{"name": "phone", "parent": "base_link", "hfov": 1.047}]}
```

> The phone takes its field of view from the image processing settings (60° by default), and does not send position or orientation.

## Sensors

Measured distance, tilt and position.

### /scan

**Sent by**: mcu / **Received by**: web, server, external<br/>**Type**: `sensor_msgs/msg/LaserScan`

LiDAR distances. Directions with no reflection are null (+Inf in ROS 2). smabo-web uses it for the point plot in the "Sensors" tab, and the server uses it to stop before obstacles (@tbl-j47).

| Field | Type and unit | Meaning |
|---|---|---|
| `header` | `std_msgs/Header` | Time the sweep started (microcontroller clock) and the sensor name |
| `angle_min`, `angle_max` | `float32` rad | Direction of the first and last points, converted to the robot's direction (counterclockwise positive) |
| `angle_increment` | `float32` rad | Angle between neighboring points |
| `time_increment` | `float32` s | Time between neighboring points |
| `scan_time` | `float32` s | Time one sweep took |
| `range_min`, `range_max` | `float32` m | Measurable range |
| `ranges` | `float32[]` m | Distances, in measured order. `null` means no reflection |

: /scan {#tbl-j47}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "laser"},
  "angle_min": 0.0,
  "angle_max": -6.26573,
  "angle_increment": -0.0174533,
  "time_increment": 0.000277778,
  "scan_time": 0.1,
  "range_min": 0.05,
  "range_max": 12.0,
  "ranges": [1.52, 1.53, null, 0.84]
}
```

> The example's `ranges` shows only the first 4 values.
> With a clockwise LiDAR (the default), `angle_increment` is negative (as above).

### /range

**Sent by**: mcu / **Received by**: web, server, external<br/>**Type**: `sensor_msgs/msg/Range`

The value of one range sensor. header.frame_id is the sensor name (name in /sensor_info), and range is in m. null or max_range and above means "nothing there", and 0 means "touching" (bumpers, and cliff sensors that report there is no floor, can also be sent in this form). Whatever the kind, the server uses it to stop before obstacles. Send it at least 5 times a second (@tbl-n31).

| Field | Type and unit | Meaning |
|---|---|---|
| `header` | `std_msgs/Header` | Time and the sensor name (`frame_id`) |
| `radiation_type` | `uint8` | Kind of sensor. 0 ultrasound, 1 infrared |
| `field_of_view` | `float32` rad | Width of the visible angle |
| `min_range`, `max_range` | `float32` m | Measurable range |
| `range` | `float32` m | Distance. `null` or `max_range` and above means "nothing there", 0 means "touching" |

: /range {#tbl-n31}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "front"},
  "radiation_type": 0,
  "field_of_view": 0.0,
  "min_range": 0.0,
  "max_range": 2.0,
  "range": 0.42
}
```

### /imu/data

**Sent by**: app / **Received by**: web, server, external<br/>**Type**: `sensor_msgs/msg/Imu`

The phone's IMU (@tbl-d85).

| Field | Type and unit | Meaning |
|---|---|---|
| `header` | `std_msgs/Header` | Time and the coordinate frame name (`frame_id` is `imu_link`) |
| `orientation` | `geometry_msgs/Quaternion` | The phone's orientation (quaternion) |
| `angular_velocity` | `geometry_msgs/Vector3` rad/s | Rotation speed |
| `linear_acceleration` | `geometry_msgs/Vector3` m/s² | Acceleration, including gravity |
| `…_covariance` | `float64[9]` | Spread. 0 is sent |

: /imu/data {#tbl-d85}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "imu_link"},
  "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0},
  "orientation_covariance": [0,0,0, 0,0,0, 0,0,0],
  "angular_velocity": {"x": 0.0, "y": 0.0, "z": 0.0},
  "angular_velocity_covariance": [0,0,0, 0,0,0, 0,0,0],
  "linear_acceleration": {"x": 0.0, "y": 0.0, "z": 9.81},
  "linear_acceleration_covariance": [0,0,0, 0,0,0, 0,0,0]
}
```

### /gps/fix

**Sent by**: app / **Received by**: web, server, external<br/>**Type**: `sensor_msgs/msg/NavSatFix`

The phone's GPS (@tbl-m82).

| Field | Type and unit | Meaning |
|---|---|---|
| `header` | `std_msgs/Header` | Time and the coordinate frame name (`frame_id` is `gps`) |
| `status` | `sensor_msgs/NavSatStatus` | `status` is 0 (FIX), `service` is 1 (GPS) |
| `latitude`, `longitude` | `float64` degrees | Latitude and longitude |
| `altitude` | `float64` m | Altitude |
| `position_covariance` | `float64[9]` m² | The diagonal is the horizontal accuracy squared (`horizontalAccuracy²`). The example is for 5 m accuracy |
| `position_covariance_type` | `uint8` | 1 (APPROXIMATED) |

: /gps/fix {#tbl-m82}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "gps"},
  "status": {"status": 0, "service": 1},
  "latitude": 35.681,
  "longitude": 139.767,
  "altitude": 40.0,
  "position_covariance": [25.0,0,0, 0,25.0,0, 0,0,25.0],
  "position_covariance_type": 1
}
```

### /sensor_values

**Sent by**: mcu / **Received by**: web, server, external<br/>**Type**: `smabo_interfaces/msg/SensorValues`

Values from any kind of sensor can be sent (@tbl-q35). Temperature, brightness and so on can be sent without adding a topic per kind to the tables. smabo-web lists them per sender, and the server gives the latest values to the LLM's `get_status`. Extensions can send it too.

| Field | Type and unit | Meaning |
|---|---|---|
| `device` | `string` | The sender (e.g. `smabo-mcu`, an extension's name) |
| `values` | `SensorValue[]` | The values. Each has `name` (e.g. `temperature`), `value` (`float64`) and `unit` (e.g. `C`, `%`, `lx`; no unit if empty) |

: /sensor_values {#tbl-q35}

```json
{"device": "smabo-mcu", "values": [{"name": "temperature", "value": 24.5, "unit": "C"}]}
```

> The server keeps the latest value per sender and value name, and does not give values older than 2 minutes.

### /battery_state

**Sent by**: app, mcu / **Received by**: web, server, external<br/>**Type**: `sensor_msgs/msg/BatteryState`

Battery state (@tbl-q36). Which battery is told by `location`: `phone` for the phone, and a name of the device's own choosing (e.g. `base`) for other devices. smabo-web's header and the LLM's `get_status` show them by location.

| Field | Type and unit | Meaning |
|---|---|---|
| `voltage` | `float32` V | Voltage. NaN if unknown |
| `percentage` | `float32` | Remaining (0–1). NaN if unknown |
| `power_supply_status` | `uint8` | Whether charging (0 unknown, 1 charging, 2 discharging, 3 not charging, 4 full) |
| `present` | `bool` | Whether there is a battery |
| `location` | `string` | Which battery |

: Main fields of /battery_state {#tbl-q36}

```json
{"voltage": 7.9, "percentage": 0.79, "power_supply_status": 2, "present": true, "location": "base"}
```

> smabo-mcu reads and sends the voltage of the batteries in its `batteries` setting ([Microcontroller settings](/architecture/design/mcu-config/)). The default is empty, so it sends nothing.

### /diagnostics

**Sent by**: mcu / **Received by**: web, server, external<br/>**Type**: `diagnostic_msgs/msg/DiagnosticArray`

Part status and problems (@tbl-q37). smabo-web's log and the LLM's `get_status` show warnings and worse. Level 0 clears them.

| Field | Type and unit | Meaning |
|---|---|---|
| `status[].level` | `byte` | 0 OK, 1 warning, 2 error, 3 stale |
| `status[].name` | `string` | Part name |
| `status[].message` | `string` | Description |
| `status[].hardware_id` | `string` | The device that sent it |

: Main fields of /diagnostics {#tbl-q37}

```json
{"status": [{"level": 2, "name": "smabo-mcu: encoder driver", "message": "OSError: ...",
             "hardware_id": "smabo-mcu", "values": []}]}
```

smabo-mcu also sends who is moving the joints of random motion groups, as level 0 `<host name>: random motion`, only when it changes (@tbl-q38). smabo-web's Servo tab and header change their display with it.

| Field | Type and unit | Meaning |
|---|---|---|
| `status[].values[].key` | `string` | Joint name |
| `status[].values[].value` | `string` | `random` (random motion moves it) or `paused <seconds>` (waiting because a command came; seconds until random motion resumes, rounded up) |

: random motion in /diagnostics {#tbl-q38}

```json
{"status": [{"level": 0, "name": "smabo-mcu: random motion", "message": "OK", "hardware_id": "smabo-mcu",
             "values": [{"key": "head_pan", "value": "paused 2"}, {"key": "head_tilt", "value": "random"}]}]}
```

## Face and voice

Expressions, gaze, reading aloud and speech recognition.

### /robot_face/expression

**Sent by**: web, external / **Received by**: app, external<br/>**Type**: `smabo_interfaces/msg/ExpressionCommand`

Switching the expression. The result comes back on /robot_face/expression/result with the same id (@tbl-g29).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | A unique string |
| `name` | `string` | Expression name |

: /robot_face/expression {#tbl-g29}

```json
{"id": "web-1", "name": "Angry"}
```

> Names are matched ignoring case and leading and trailing spaces. With an unknown name the display does not change, and rejected (unknown_name) comes back on `/robot_face/expression/result`. Expression names are kept unique within smabo-app.

### /robot_face/expression/result

**Sent by**: app / **Received by**: web, server, external<br/>**Type**: `smabo_interfaces/msg/CommandResult`

Result of /robot_face/expression. status is succeeded or rejected (reason: unknown_name, empty) (@tbl-k20).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | The `id` of `/robot_face/expression` |
| `status` | `string` | The result; one of those above |
| `reason` | `string` | Why it could not be done |

: /robot_face/expression/result {#tbl-k20}

```json
{"id": "web-1", "status": "rejected", "reason": "unknown_name"}
```

### /robot_face/look_at

**Sent by**: web, external / **Received by**: app, external<br/>**Type**: `geometry_msgs/msg/PoseStamped`

Where the eyes follow (@tbl-f17).

| Field | Type and unit | Meaning |
|---|---|---|
| `header` | `std_msgs/Header` | Time and the coordinate frame name (`frame_id` is `base_link`) |
| `pose.position` | `geometry_msgs/Point` m | Where to look. x forward, y left, z up |
| `pose.orientation` | `geometry_msgs/Quaternion` | Not used |

: /robot_face/look_at {#tbl-f17}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "base_link"},
  "pose": {
    "position":    {"x": 1.0, "y": -0.3, "z": 0.2},
    "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0}
  }
}
```

> `position` is interpreted as a direction vector (REP-103: x = forward / y = left / z = up).
> smabo-app converts it to the on-screen gaze direction with `gazeX = -y/x` and `gazeY = -z/x` (a bare `Pose` without `pose` is also accepted).

### /speech/say

**Sent by**: web, external / **Received by**: app, external<br/>**Type**: `smabo_interfaces/msg/SayCommand`

Reading aloud. The result comes back on /speech/say/result with the same id (@tbl-f40).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | A unique string |
| `text` | `string` | The sentence to read aloud |

: /speech/say {#tbl-f40}

```json
{"id": "web-2", "text": "Hello"}
```

### /speech/say/result

**Sent by**: app / **Received by**: web, server, external<br/>**Type**: `smabo_interfaces/msg/CommandResult`

Result of /speech/say (@tbl-f24). There are 4 statuses: accepted (started speaking), succeeded (finished speaking), aborted (stopped by another utterance; reason: preempted), and rejected (did not speak; reason: tts_off, repeated, empty).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | The `id` of `/speech/say` |
| `status` | `string` | The result; one of those above |
| `reason` | `string` | Why it could not be done |

: /speech/say/result {#tbl-f24}

```json
{"id": "web-2", "status": "succeeded"}
```

### /speech/audio

**Sent by**: app / **Received by**: server, external<br/>**Type**: `smabo_interfaces/msg/SpeechAudio`

Recorded audio (WAV). Sent when the phone is set to send audio data outside, or when "Send to an extension" is chosen as where speech recognition is done. One with an id is a speech recognition request: the receiving program turns it into text and returns it on /speech_to_text with the same id (@tbl-h66).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | If set, a speech recognition request. If empty, only a notice; no reply is needed |
| `data` | `uint8[]` | WAV file (16 kHz, mono) |
| `language` | `string` | Language to recognize (e.g. `ja_JP`). Empty means "unknown" |

: /speech/audio {#tbl-h66}

```json
{"data": "<base64-encoded 16 kHz mono WAV>"}
{"id": "stt-1a2b-1", "data": "<same>", "language": "ja_JP"}
```

> `data` is `uint8[]` (a base64 string in rosbridge). Its content is a self-describing WAV (the header holds
> the format, sample rate and channels), and `language` is the language to recognize. `id` is set only while the server is waiting for text
> (when "Send to an extension" is chosen as where speech recognition is done). The external program returns it on `/speech_to_text` with the same `id`.

### /speech_to_text

**Sent by**: app, server, external / **Received by**: web, server, external<br/>**Type**: `smabo_interfaces/msg/SpeechText`

Speech recognition result. It flows whether the LLM is on or off. When the LLM is on, the server also passes the same text to the LLM conversation host (resending it to /llm/prompt makes it answer twice). An empty id is only a notice (recognition by the phone's OS and so on). One carrying the id of /speech/audio is the reply to a speech recognition request, and only one within 60 seconds is accepted. On failure, error holds the reason (@tbl-f12).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | The `id` of the `/speech/audio` it answers. If empty, only a notice |
| `text` | `string` | The recognized text. Empty means nothing was heard |
| `error` | `string` | Why it failed. Empty means it did not fail |

: /speech_to_text {#tbl-f12}

```json
{"text": "Hello"}
{"id": "stt-1a2b-1", "text": "Hello"}
{"id": "stt-1a2b-2", "text": "", "error": "no model"}
```

> Without an `id` (if empty), it only reports the recognized text. One carrying the `id` of `/speech/audio` is the reply to a speech recognition request;
> on failure, `error` holds the reason.

## Camera and image processing

Image processing settings and results, photos, and the exchanges that connect video.

### Camera video (WebRTC)

Camera video is sent directly from smabo-app over WebRTC. The video media itself
flows P2P (local Wi-Fi host candidates only, no STUN/TURN), and WebSocket topics like
`/camera/image/compressed` are not used. Only signaling (SDP / ICE exchange) goes through the server's
WebSocket (@tbl-k65).

| Peer | Topics used |
|---|---|
| smabo-web's preview | `/webrtc/preview` and the three `/webrtc/preview/…` |
| External programs (e.g. smabo-ros) | `/webrtc/offer`, `/webrtc/answer`, `/webrtc/ice_candidate` |

: Camera video (WebRTC) {#tbl-k65}

> smabo-app sends video to web only while smabo-web has the preview on. smabo-web draws detection boxes over it
> from `/vision/detections`. Video goes to smabo-ros only while the bridge is connected and "Video" is on under
> "Data to send" in the phone settings (camera).

### /vision/config

**Sent by**: app / **Received by**: web, server, external<br/>**Type**: `std_msgs/msg/String`

The current image processing settings (JSON). The camera's owner sends it on connecting and when it changes. The server also hands the last one to those who sign up later (@tbl-n48).

| Field | Type and unit | Meaning |
|---|---|---|
| `data` | `string` | JSON string of the whole settings |

: /vision/config {#tbl-n48}

```json
{"data": "{\"enabled\": true, \"mode\": \"face\", \"capture_fps\": 30}"}
```

> The fields are in [Control messages](/architecture/design/vision/#control-message-visionconfig). The example shows only some fields.

### /vision/config/set

**Sent by**: web / **Received by**: app<br/>**Type**: `std_msgs/msg/String`

A request to change image processing settings (JSON of only the fields to change). The camera's owner receives and applies it, and sends the current settings on /vision/config (@tbl-j97).

| Field | Type and unit | Meaning |
|---|---|---|
| `data` | `string` | JSON string of only the fields to change |

: /vision/config/set {#tbl-j97}

```json
{"data": "{\"mode\": \"face\"}"}
```

> The fields are in [Control messages](/architecture/design/vision/#control-message-visionconfig).

### /vision/detections

**Sent by**: app / **Received by**: web, server, external<br/>**Type**: `vision_msgs/msg/Detection2DArray`

Image processing detections (@tbl-g75).

| Field | Type and unit | Meaning |
|---|---|---|
| `header` | `std_msgs/Header` | Time and the coordinate frame name (`frame_id` is `camera_optical_frame`) |
| `source_img_width`, `source_img_height` | `int` px | Size of the image used for detection |

: Fields of /vision/detections {#tbl-g75}

The contents of `detections[]` are as in @tbl-h57.

| Field | Type and unit | Meaning |
|---|---|---|
| `bbox.center.position` | `vision_msgs/Point2D` px | Center of the box (**pixel** coordinates) |
| `bbox.size_x`, `size_y` | `float64` px | Width and height of the box |

: Fields of detections[] {#tbl-h57}

The contents of `detections[].results[]` are as in @tbl-g54.

| Field | Type and unit | Meaning |
|---|---|---|
| `hypothesis.class_id` | `string` | AR = marker number, color = color name, face = `"face"`, qr = contents |
| `hypothesis.score` | `float64` 0–1 | Confidence |

: Fields of detections[].results[] {#tbl-g54}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "camera_optical_frame"},
  "source_img_width": 640, "source_img_height": 480,
  "detections": [{
    "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "camera_optical_frame"},
    "bbox": {"center": {"position": {"x": 320.0, "y": 180.0}, "theta": 0.0},
             "size_x": 96.0, "size_y": 96.0},
    "results": [{"hypothesis": {"class_id": "face", "score": 0.92}}]
  }]
}
```

> `source_img_width/height` are non-standard helper fields (a hint for receivers to normalize from pixels).

### /vision/markers

**Sent by**: app / **Received by**: web, external<br/>**Type**: `smabo_interfaces/msg/Markers`

AR marker numbers and QR contents seen by the camera (@tbl-f19).

| Field | Type and unit | Meaning |
|---|---|---|
| `values` | `string[]` | AR marker numbers and QR contents |

: /vision/markers {#tbl-f19}

```json
{"values": ["3", "7"]}
```

### /camera/snapshot

**Sent by**: server / **Received by**: app<br/>**Type**: `smabo_interfaces/msg/CameraSnapshot`

Asks for one photo from the camera. Used by the server's LLM tool look. Only the server can send it. The result is returned on /camera/snapshot/result with the same id (@tbl-g58). The device that announced the camera in `/cameras` answers.

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | A unique string |
| `camera` | `string` | A name from `/cameras`. The phone's camera if empty |

: /camera/snapshot {#tbl-g58}

```json
{"id": "server-12", "camera": "phone"}
```

### /camera/snapshot/result

**Sent by**: app / **Received by**: server<br/>**Type**: `smabo_interfaces/msg/CameraSnapshotResult`

Result of /camera/snapshot. status is succeeded (data is a JPEG with its long side up to 768 px), rejected (reason: camera_off) or aborted. Only the server receives it, and it is not delivered to anyone else (@tbl-f60).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | The `id` of `/camera/snapshot` |
| `status` | `string` | The result; one of those above |
| `reason` | `string` | Why it could not be done |
| `mime` | `string` | Image type (`image/jpeg`) |
| `data` | `uint8[]` | The image file |

: /camera/snapshot/result {#tbl-f60}

```json
{"id": "server-12", "status": "succeeded", "mime": "image/jpeg", "data": "<base64-encoded JPEG>"}
{"id": "server-13", "status": "rejected", "reason": "camera_off"}
```

### /webrtc/preview

**Sent by**: web / **Received by**: app, server<br/>**Type**: `smabo_interfaces/msg/CameraPreview`

Starts or stops the preview video (smabo-web → camera sender) (@tbl-j78).

| Field | Type and unit | Meaning |
|---|---|---|
| `enabled` | `bool` | `true` starts, `false` stops |
| `peer` | `string` | A string per smabo-web tab |

: /webrtc/preview {#tbl-j78}

```json
{"enabled": true, "peer": "web-1a2b"}
```

### /webrtc/preview/offer

**Sent by**: app / **Received by**: web<br/>**Type**: `smabo_interfaces/msg/SessionDescription`

WebRTC signaling (camera sender = smabo-app → smabo-web) (@tbl-g94).

| Field | Type and unit | Meaning |
|---|---|---|
| `type` | `string` | `offer` |
| `sdp` | `string` | The SDP WebRTC made |
| `peer` | `string` | A string per smabo-web tab |

: /webrtc/preview/offer {#tbl-g94}

```json
{"type": "offer", "sdp": "v=0…", "peer": "web-1a2b"}
```

### /webrtc/preview/answer

**Sent by**: web / **Received by**: app<br/>**Type**: `smabo_interfaces/msg/SessionDescription`

WebRTC signaling (smabo-web → camera sender) (@tbl-g41).

| Field | Type and unit | Meaning |
|---|---|---|
| `type` | `string` | `answer` |
| `sdp` | `string` | The SDP WebRTC made |
| `peer` | `string` | A string per smabo-web tab |

: /webrtc/preview/answer {#tbl-g41}

```json
{"type": "answer", "sdp": "v=0…", "peer": "web-1a2b"}
```

### /webrtc/preview/ice_candidate

**Sent by**: web / **Received by**: app<br/>**Type**: `smabo_interfaces/msg/IceCandidate`

WebRTC signaling (smabo-web → camera sender) (@tbl-g60).

| Field | Type and unit | Meaning |
|---|---|---|
| `candidate` | `string` | A connection candidate WebRTC made |
| `sdp_mid` | `string` | Which media the candidate is for (name) |
| `sdp_mline_index` | `int32` | Which media the candidate is for (number) |
| `peer` | `string` | A string per smabo-web tab |

: /webrtc/preview/ice_candidate {#tbl-g60}

```json
{"candidate": "candidate:1 1 udp 2122260223 192.0.2.20 51234 typ host", "sdp_mid": "0", "sdp_mline_index": 0, "peer": "web-1a2b"}
```

### /webrtc/offer

**Sent by**: app / **Received by**: external<br/>**Type**: `smabo_interfaces/msg/SessionDescription`

WebRTC signaling (smabo-app → the program receiving video). When someone has signed up for it, video is sent (@tbl-j93).

| Field | Type and unit | Meaning |
|---|---|---|
| `type` | `string` | `offer` |
| `sdp` | `string` | The SDP WebRTC made |
| `peer` | `string` | Not used (empty) |

: /webrtc/offer {#tbl-j93}

```json
{"type": "offer", "sdp": "v=0…"}
```

### /webrtc/answer

**Sent by**: external / **Received by**: app<br/>**Type**: `smabo_interfaces/msg/SessionDescription`

WebRTC signaling (the program receiving video → smabo-app) (@tbl-c53).

| Field | Type and unit | Meaning |
|---|---|---|
| `type` | `string` | `answer` |
| `sdp` | `string` | The SDP WebRTC made |
| `peer` | `string` | Not used (empty) |

: /webrtc/answer {#tbl-c53}

```json
{"type": "answer", "sdp": "v=0…"}
```

> smabo-ros bundles its own ICE candidates into the SDP (non-trickle).

### /webrtc/ice_candidate

**Sent by**: app / **Received by**: external<br/>**Type**: `smabo_interfaces/msg/IceCandidate`

WebRTC signaling (smabo-app → the program receiving video) (@tbl-e65).

| Field | Type and unit | Meaning |
|---|---|---|
| `candidate` | `string` | A connection candidate WebRTC made |
| `sdp_mid` | `string` | Which media the candidate is for (name) |
| `sdp_mline_index` | `int32` | Which media the candidate is for (number) |
| `peer` | `string` | Not used (empty) |

: /webrtc/ice_candidate {#tbl-e65}

```json
{"candidate": "candidate:1 1 udp 2122260223 192.0.2.20 51234 typ host", "sdp_mid": "0", "sdp_mline_index": 0}
```

## LLM and tools

Text conversation, and tools from external programs.

The flow from registering a tool to calling it is in [Tools from external programs](/architecture/design/llm/#tools-from-external-programs).

### /llm/prompt

**Sent by**: external / **Received by**: server<br/>**Type**: `smabo_interfaces/msg/LlmPrompt`

Talks to the LLM conversation host in text, without voice. The reply comes back on /llm/response with the same id. The same id from the same program is not processed again until 60 seconds after the reply (if the reply is done, the same reply is sent again). To ask again, use a new id (failure replies are treated the same; make the id a unique string such as a UUID). Without an id, it is processed every time. Whether it speaks aloud follows the conversation host's setting (it speaks) (@tbl-e70).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | A unique string. If empty, processed every time |
| `text` | `string` | The sentence to say |

: /llm/prompt {#tbl-e70}

```json
{"id": "6f1c…", "text": "Hello"}
```

> `id` ties a request to its reply and keeps the same request from being processed twice. When the same `id` arrives again from the same program, it is not processed;
> the previous reply is sent again (up to 60 seconds after the reply; if still processing, only the reply when it finishes). To ask again, use a new `id`.
> Refused requests (LLM off, too many) can be resent with the same `id`. `id` is attached only to the reply to the program that asked.
> `id` may be omitted, and then it is processed every time.

### /llm/response

**Sent by**: server / **Received by**: web, external<br/>**Type**: `smabo_interfaces/msg/LlmResponse`

The conversation host's answer, one per utterance. id is the one from /llm/prompt, attached only when sending to the program that asked (for voice, the server sets it and sends to everyone). text is the reply (including text after using tools, joined together) (@tbl-j98).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | The `id` of `/llm/prompt`. For voice, the server sets it |
| `prompt` | `string` | The sentence being answered |
| `via` | `string` | `speech` (voice) or `text` |
| `text` | `string` | The reply |
| `ok` | `bool` | Whether it could answer |
| `error` | `string` | The reason when `ok` is `false` |

: /llm/response {#tbl-j98}

```json
{"id": "6f1c…", "prompt": "Hello", "via": "text", "text": "Hello, I'm doing well.", "ok": true}
```

### /tools/list

**Sent by**: external / **Received by**: server<br/>**Type**: `smabo_interfaces/msg/ToolList`

A program registers tools for the LLM. Each send replaces that program's list of tools (empty removes them all). They disappear when it disconnects. Tools with moves true (also true when omitted) are treated as tools that move the body, and can be used only when the server's settings allow moving the body. Only one runs at a time, and /tools/cancel arrives to stop it. The result is /tools/status (@tbl-m17).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | The same comes back on `/tools/status`. May be omitted |
| `tools` | `Tool[]` | List of tools |

: Fields of /tools/list {#tbl-m17}

The contents of `tools[]` are as in @tbl-h45.

| Field | Type and unit | Meaning |
|---|---|---|
| `name` | `string` | Name. 1–64 characters of letters, digits, `_`, `.` and `-` |
| `description` | `string` | What it does and when to use it. The LLM reads it |
| `input_schema` | `string` | The arguments' JSON Schema as a string. No arguments if empty |
| `moves` | `bool` | Whether it moves the body. `true` if omitted |
| `timeout_s` | `float64` s | How long to wait for the result. 30 seconds if 0 |

: Fields of tools[] {#tbl-h45}

```json
{
  "id": "1",
  "tools": [{
    "name": "get_temperature",
    "description": "Returns the room temperature.",
    "input_schema": "{\"type\": \"object\", \"properties\": {}}",
    "moves": false,
    "timeout_s": 5.0
  }]
}
```

### /tools/status

**Sent by**: server / **Received by**: external<br/>**Type**: `smabo_interfaces/msg/ToolListStatus`

Result of /tools/list. reason is invalid (wrongly written) or duplicate (the same name already exists) (@tbl-m56).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | The `id` of `/tools/list` |
| `accepted` | `string[]` | Names of the registered tools |
| `rejected` | `ToolRejection[]` | Refused tools |

: Fields of /tools/status {#tbl-m56}

The contents of `rejected[]` are as in @tbl-j29.

| Field | Type and unit | Meaning |
|---|---|---|
| `name` | `string` | Tool name |
| `reason` | `string` | Why it was refused |

: Fields of rejected[] {#tbl-j29}

```json
{"id": "1", "accepted": ["get_temperature"], "rejected": []}
{"id": "2", "accepted": [], "rejected": [{"name": "say", "reason": "duplicate"}]}
```

### /tools/call

**Sent by**: server / **Received by**: external<br/>**Type**: `smabo_interfaces/msg/ToolCall`

Calls a registered tool. Return the result on /tools/result with the same id (@tbl-m31).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | A string per call |
| `name` | `string` | Tool name |
| `args` | `string` | The arguments' JSON as a string. Matches `input_schema` |

: /tools/call {#tbl-m31}

```json
{"id": "server-7", "name": "get_temperature", "args": "{}"}
```

### /tools/result

**Sent by**: external / **Received by**: server<br/>**Type**: `smabo_interfaces/msg/ToolResult`

Result of /tools/call. content is the text returned to the LLM (@tbl-j88).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | The `id` of `/tools/call` |
| `status` | `string` | `succeeded`, `aborted`, `rejected` |
| `reason` | `string` | Why it could not be done |
| `content` | `string` | Text returned to the LLM |

: /tools/result {#tbl-j88}

```json
{"id": "server-7", "status": "succeeded", "content": "24.5 degrees"}
```

### /tools/cancel

**Sent by**: server / **Received by**: external<br/>**Type**: `smabo_interfaces/msg/ToolCancel`

Asks for a running tool to stop. On receiving it, stop whatever is moving the body at once. The server is no longer waiting for the result (@tbl-e46).

| Field | Type and unit | Meaning |
|---|---|---|
| `id` | `string` | The `id` of the `/tools/call` to stop |
| `reason` | `string` | Why it stops: `stopped` (stop), `timeout` (time ran out), `driven_from_browser` (a person took control) and so on |

: /tools/cancel {#tbl-e46}

```json
{"id": "server-7", "reason": "stopped"}
```

## Settings

Devices' current settings. Used so the settings screen learns of changes.

### /config

**Sent by**: mcu / **Received by**: web, external<br/>**Type**: `std_msgs/msg/String`

smabo-mcu's current settings (JSON without Wi-Fi), sent when they change. Used by the settings screen to reload. The server does not read it. The fields change with the firmware, so no type is given (@tbl-j54).

| Field | Type and unit | Meaning |
|---|---|---|
| `data` | `string` | JSON string of the whole settings (without Wi-Fi) |

: /config {#tbl-j54}

```json
{"data": "{\"modes\": {\"servos\": true, \"lidar\": false}}"}
```

> The example shows only some fields. The fields are in [Microcontroller settings](/architecture/design/mcu-config/), and how to change them is in [REST API](/architecture/design/mcu-protocol/#rest-api-settings-and-modes).

### /phone/config

**Sent by**: app / **Received by**: web, external<br/>**Type**: `std_msgs/msg/String`

smabo-app's whole settings (JSON), sent when they change. Used by the settings screen to reload. The server does not read it (@tbl-k22).

| Field | Type and unit | Meaning |
|---|---|---|
| `data` | `string` | JSON string of the whole settings |

: /phone/config {#tbl-k22}

```json
{"data": "{\"sensors\": {\"imu\": {\"enabled\": true, \"rate_hz\": 100}}}"}
```

> The example shows only some fields. To change them, send to the phone's REST API ([Config relay](/architecture/design/config-relay/#config-relay)).

## Connection

Checks on connecting, and round-trip checks.

### /hello

**Sent by**: web, app, mcu, external / **Received by**: server<br/>**Type**: `smabo_interfaces/msg/Hello`

A self-introduction sent once after connecting (name, version, protocol number, port of the settings REST API). It connects without it, and is then shown by its address. The name is used only for display and for the REST relay address (/devices/<name>/…); handling does not change (@tbl-g43).

| Field | Type and unit | Meaning |
|---|---|---|
| `client` | `string` | Name |
| `version` | `string` | Version. For display |
| `protocol` | `int32` | Protocol number |
| `http_port` | `int32` | Port of the settings REST API. None if 0 or omitted |

: /hello {#tbl-g43}

```json
{"client": "smabo-mcu", "version": "0.3.0", "protocol": 8, "http_port": 80}
```

> Only `protocol` decides compatibility; `version` is for display.
> How to name it is in [Naming rules](/architecture/design/connect/#naming-rules).

### /server/info

**Sent by**: server / **Received by**: web, app, mcu, external<br/>**Type**: `smabo_interfaces/msg/ServerInfo`

The server's (smabo-app's) protocol number and version. Arrives on connecting (@tbl-d47).

| Field | Type and unit | Meaning |
|---|---|---|
| `protocol` | `int32` | Protocol number |
| `server` | `string` | Server name |
| `version` | `string` | Version. For display |
| `in_app` | `bool` | Whether the server runs inside smabo-app (false when run with `dart run` on a PC) |

: /server/info {#tbl-d47}

```json
{"protocol": 8, "server": "smabo-server", "version": "0.4.0", "in_app": true}
```

### /server/clients

**Sent by**: server / **Received by**: web, app<br/>**Type**: `smabo_interfaces/msg/ServerClients`

List of what is connected (name, version, protocol number, address, REST API port, time connected, whether treated as a robot device, topics sent, topics signed up for). Arrives on signing up and when it changes (@tbl-k76).

| Field | Type and unit | Meaning |
|---|---|---|
| `clients` | `Client[]` | List of what is connected |

: Fields of /server/clients {#tbl-k76}

The contents of `clients[]` are as in @tbl-k12.

| Field | Type and unit | Meaning |
|---|---|---|
| `name` | `string` | The name from `/hello`. The address if it has not introduced itself |
| `version` | `string` | Version |
| `protocol` | `int32` | Protocol number. 0 means "not stated" |
| `addr` | `string` | The address it connected from |
| `http_port` | `int32` | Port of the settings REST API. None if 0 |
| `since` | `float64` s | Time connected (UNIX time) |
| `robot` | `bool` | Whether it is treated as a robot device |
| `publishes` | `string[]` | Topics sent |
| `reads` | `string[]` | Topics signed up for |

: Fields of clients[] {#tbl-k12}

```json
{"clients": [{"name": "smabo-mcu", "version": "0.3.0", "protocol": 8, "addr": "192.0.2.10", "http_port": 80,
              "since": 1797866603, "robot": true, "publishes": ["/odom"], "reads": ["/cmd_vel"]}]}
```

### /ping

**Sent by**: web / **Received by**: mcu<br/>**Type**: `std_msgs/msg/String`

WebSocket round-trip check (smabo-web → smabo-mcu) (@tbl-m25).

| Field | Type and unit | Meaning |
|---|---|---|
| `data` | `string` | A string to match against |

: /ping {#tbl-m25}

```json
{"data": "<round-trip matching token>"}
```

### /pong

**Sent by**: mcu / **Received by**: web<br/>**Type**: `std_msgs/msg/String`

Reply to /ping (smabo-mcu → smabo-web) (@tbl-g22).

| Field | Type and unit | Meaning |
|---|---|---|
| `data` | `string` | The same string as the `/ping` received |

: /pong {#tbl-g22}

```json
{"data": "<token of the /ping received>"}
```

## Source of truth

The source of truth for topics, types, senders and receivers is **`protocol.json` in smabo-protocol** (protocol 8). The contents of the types (fields and descriptions) are in `messages.json`.

- `gen.py` makes copies for each repository: Python for smabo-sim, smabo-mcu and smabo-ros, TypeScript for smabo-web, Dart for smabo-app. Each repository's CI detects outdated copies.
- "server" means topics the server itself makes and sends, or receives and uses.
- "external" means external programs that connect to the server (e.g. smabo-ros).
- Topics with nobody signed up to receive them are discarded.
