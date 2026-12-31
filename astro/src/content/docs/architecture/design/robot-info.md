---
title: "Shared information for joints, driving and sensors"
description: "The information that lets the parts above stay unchanged even when the devices or sensors that move the robot change."
---

<div class="points">

**Summary**

- The side that moves things does not read the microcontroller's settings; it reads only `/joint_info` and `/mobile_robot_info`, delivered by the server.
- Other devices can stand in for the microcontroller by sending the same information themselves.
- A range sensor only has to send `/range` to be used for stopping before obstacles.
- Cameras, arbitrary values, batteries, part status and stopping are used from any device, as long as they are sent on the set topics.

</div>

## How position and direction are measured

Position, direction and size are always measured from `base_link` in the same directions (@fig-g63).

![smabo seen from above. base_link is the center of the bottom of the body box, with x forward, y left and counterclockwise positive. The wheel spacing is dc.wheel_separation, the body's edges are body's front, back, left and right, and range sensors are given by x, y and yaw. The LiDAR's raw angle is turned into counterclockwise-positive angles with lidar.clockwise and angle_offset](/images/design/robot-frames.drawio.svg)

: How position and direction are measured {#fig-g63}

## Information from the devices that move things (/joint_info, /mobile_robot_info)

### How it works

The device that moves the robot (currently mainly the microcontroller) is treated as replaceable, and the side that moves joints and the base does not read that device's settings directly.
Instead, it reads two pieces of information that the device sends itself and the server gathers and delivers.
What changes before and after this information arrives is in the diagram in [The robot's devices](/architecture/design/routing/#the-robots-devices) (@fig-c43).

![smabo-mcu and other devices send /joint_info and /mobile_robot_info, and the server gathers and delivers them. The joint list is used by the LLM's tools, smabo-web, image processing following and external programs; the driving information by the LLM's tools, odometry, smabo-web and external programs](/images/design/robot-info-flow.drawio.svg)

: Flow of the shared information {#fig-c43}

@tbl-h69 lists what the shared information contains.

| Information | Contents | How the microcontroller makes it |
|---|---|---|
| `/joint_info` | Joint name, type (revolute / prismatic / continuous), whether it is moved by position or speed, range, speed limit, whether it is enabled, whether the real angle can be read. Optionally the arm's shape (`arms`) | From `servos` and `arms` in the settings |
| `/mobile_robot_info` | Whether it can drive, whether it can measure how far it moved, speed limits, whether it can move sideways (`max_lateral`), whether it can turn in place (`min_turning_radius`), wheel spacing and radius, the frame names and covariance of `/odom` | From `dc` and `encoder` in the settings and the base's `LATERAL` |

: What the shared information contains {#tbl-h69}

- A device sends them when it connects and when the content changes.
- The server delivers them when the gathered content changes and when someone newly subscribes. The joint list combines every device's joints into one. The mobile robot information uses the first device that can drive to report it. A disconnected device's part disappears.
- Units are rad, m and seconds, as in `/joint_trajectory` and `/joint_states`. Per-part values such as channels and pulse widths stay in the microcontroller's settings and are seen only on the settings screen.
- Continuous joints (360° servos and so on) have no range and move at the speed in `/joint_command`. They stop if commands stop for 0.5 seconds.
- A base that cannot turn in place puts the radius of the smallest circle it can turn in into `min_turning_radius`. The LLM is not given `turn`.
- For bases that are not two-wheeled, the microcontroller integrates the body velocity and sends `/odom`.
- `arms` is the chain of joints from `base_link` to the tip (the same meaning as URDF joints). On the microcontroller it is `arms` in the settings, and the default is smabo's arm.

@fig-g79 shows how the arm's shape is followed.

![smabo's arm seen from the right side. From base_link, follow ① arm_joint_1 (xyz 0.010 0 0.105, vertical axis) and ② arm_joint_2 (xyz 0 0 0.0365, axis that tilts forward and back). Then follow ③ arm_joint_3 (xyz 0 0 0.0515) and ④ the tip (xyz 0.0125 0.0012 0.06745). Each next step proceeds in the direction after turning](/images/design/robot-arm.drawio.svg)

: How the arm's shape is followed {#fig-g79}

When a program other than the microcontroller becomes a device, the device side keeps the rules: stop if `/cmd_vel` stops for 0.5 seconds, and stop if the connection to the server drops.
For details, see "How to become a robot device" in smabo-protocol's README.

## Range sensors and obstacles (/range, /sensor_info)

The decision to stop before obstacles is made by the server's `obstacles.dart`. It does not know the kinds of sensors; it turns every value into "points above the floor around the robot" before looking at them.
So any sensor can be used just by sending `/range` (@fig-j33).

![obstacles.dart gathers the LiDAR's /scan, /range from sensors you add, /range and /sensor_info from other devices, and smabo-mcu's /sensor_info. obstacles.dart checks whether the way ahead is clear. move slows down when close and stops 10 cm short, and get_distances answers the distances](/images/design/obstacles.drawio.svg)

: Range sensors and obstacles (/range, /sensor_info) {#fig-j33}

@tbl-k66 lists the rules for range sensors and obstacles (/range, /sensor_info).

| Rule | Value |
|---|---|
| Area watched | Within the robot's width (with 2 cm of margin on each side) in the direction of travel |
| Where it stops | 10 cm short of the robot's edge. The result is `aborted` (`obstacle`), returning the remaining distance and the name of the sensor that found it |
| Old values | Values older than 0.6 seconds are not used. If sensor values stop coming while driving, it stops (`distance_sensor_went_silent`) |
| Without sensors | It drives without stopping and says "not watching" in the result |
| Turning in place | It stops if there is a point within 3 cm outside the circle the body's corners pass through (a radius of about 11 cm on smabo). LiDAR points inside the body are treated as its own parts and ignored |
| Size of the robot | `front`, `back`, `left` and `right` in `/mobile_robot_info`. If absent, smabo's size (7 cm front, 7.5 cm back, 8 cm left and right) |
| Sensors pointed down | The distance to the floor is worked out from the height `z` and downward angle `pitch` in `/sensor_info`. Values at or beyond it are the floor and ignored. Distances are converted to lengths along the floor |

: Range sensors and obstacles (/range, /sensor_info) {#tbl-k66}

Only the LLM and MCP tools `move`, `move_sideways` and `turn` stop. It does not act on a person's operation or on outside navigation.

## Camera, values, battery and stopping

So that the server and smabo-web can be used unchanged as more parts are added to the robot, the following topics are set (@tbl-r27).

| Topic | Contents | What the server does | Basis |
|---|---|---|---|
| `/cameras` | Camera name, where it is attached, position, direction, field of view, whether it can measure depth | Gathers them per device and delivers them. Makes them selectable in `look` | So the LLM can also choose cameras other than the phone's (on the arm's tip and so on) |
| `/sensor_values` | The sender's name, and a list of value names, values and units | Keeps the latest per sender and value name, and shows it in `get_status` | So values such as temperature can be sent without setting a topic for each kind |
| `/battery_state` | The battery's voltage, percentage, whether it is charging. Which battery is given by `location` | Keeps the latest per location. The phone's battery is `phone` | To use the same shape as ROS 2's `sensor_msgs/BatteryState` |
| `/diagnostics` | Part name, level, description | Shows warnings and above in `get_status`. Level 0 clears it | To use the same shape as ROS 2's `diagnostic_msgs` |
| `/emergency_stop` | true to stop, false to release | While stopped, `/cmd_vel`, `/joint_trajectory` and `/joint_command` are not delivered. The current value is also passed to those who connect later | The same idea as twist_mux's top-priority stop, so it works on every command sender |

: Camera, values, battery and stopping {#tbl-r27}

- Value names must not overlap within a sender. One sender may send each value in a separate message.
- Stop is a software stop, not a safety function. It does not arrive if Wi-Fi drops, so robots that could endanger people need a hardware emergency stop.
