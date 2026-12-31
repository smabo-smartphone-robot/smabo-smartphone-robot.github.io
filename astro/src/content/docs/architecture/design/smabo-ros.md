---
title: "smabo-ros"
description: "The component that connects ROS 2's Nav2 and MoveIt 2 to smabo."
---

<div class="points">

**Summary**

- smabo works without it. Run it on a PC only to use navigation and motion planning.
- `server_bridge` translates between smabo's server and ROS 2.
- Navigation and motion planning can be started and stopped separately from its own screen (`:9091`).

</div>

## Overview

Its role and how it connects are in [Component roles](/architecture/design/components/). This page describes how it is built inside.

- **Connecting to the server**: `server_bridge` in `smabo_ros_bridge` connects to smabo-app's server. It converts smabo's topics into ROS 2 topics (the same idea as [Kachaka](https://github.com/pf-robotics/kachaka-api)'s ROS 2 bridge).
- **Topic names**: The same names in ROS 2 too (`/scan` and so on). smabo-ros's control screen also sends to rosbridge with the same names.
- **Control screen**: Navigation and motion planning are operated from the screen smabo-ros serves itself (Navigation / Motion Plan, `web/` in the repository).
  `ui_server` serves the screen on `:9091`, and the screen connects to rosbridge_suite (`:9090`) on the same PC. Open `http://<PC address>:9091/` in a browser to use it.

@fig-k30 shows the overview.

![server_bridge connects to the server over WebSocket, passes /scan and the like to ROS 2, and receives /cmd_vel and /joint_trajectory. The camera video reaches webrtc_camera_node over WebRTC. The control screen connects to ROS 2 through rosbridge 9090](/images/design/ros-overview.drawio.svg)

: Overview {#fig-k30}

## Nodes

@tbl-g96 lists the nodes.

| Node | Role |
|---|---|
| `server_bridge` | Bridges smabo-app's server ⇄ ROS 2 (see "What server_bridge does" below) |
| `odom_node` | `/odom` delivered by the server (integrated by smabo-mcu; `/server/odom` in ROS 2) → `/odom` restamped with ROS time + tf. With `odom_source:=ros` it calculates by itself from the wheel angles in `/joint_states` and `/mobile_robot_info` |
| `ui_server` | Serves smabo-ros's control screen (the build of `web/`, `/opt/smabo_ui`) over HTTP (`:9091`) |
| `robot_state_publisher` / `robot_model_server` | Delivers the URDF, and provides the URDF, SRDF and meshes over rosbridge (`/smabo/get_file`) |
| `robot_manager` | Starts and stops navigation and motion planning separately from the control screen. Passes a URDF combining the models of the running features to robot_state_publisher, and reports the state on `/robot/state` (`RobotState`). Receives instructions as services (`/robot/start_stack`, `/robot/stop_stack`, `/robot/reload_stack`, `/robot/set_model`) and returns the result once done |
| `stack_runner` | Inside the nav and plan containers, starts and stops the started feature (Nav2, MoveIt 2) with that feature's model |
| `nav_manager` | Within Navigation, switches between SLAM (Cartographer) and localization on a map (AMCL), and saves maps. Receives instructions as services (`/nav/start_mapping`, `/nav/save_map`, `/nav/start_navigation`, `/nav/stop`) and returns the result once done |
| `servo_trajectory_bridge` | Passes MoveIt 2's trajectory to the microcontroller as `/joint_trajectory`, and returns the result by watching `/joint_states`. Success if every joint is within ±0.05 rad of its goal within 2 seconds of the trajectory's end; otherwise `GOAL_TOLERANCE_VIOLATED`. Commands for unknown joints give `INVALID_JOINTS` |
| `llm_tools` | Registers Nav2 and MoveIt 2 as LLM tools in smabo-app |
| `webrtc_camera_node` | Terminates smabo-app's WebRTC video and outputs `sensor_msgs/Image` (`/camera/image_raw`) and `sensor_msgs/CameraInfo` (`/camera/camera_info`) (the entry point for handling images in your own nodes). The frame is `camera_optical_frame` |

: Nodes {#tbl-g96}

### What server_bridge does

smabo-app's server ⇄ ROS 2.

- **Server → ROS 2**: Publishes received topics under the same names (`/scan` and so on). The microcontroller's and phone's times are converted to ROS time and restamped (`clock_sync.py`).
- **ROS 2 → server**: Sends topics such as `/cmd_vel`, `/joint_trajectory`, `/robot_face/expression`, `/robot_face/look_at` and `/speech/say`.
- **Commands it reads**: Commands to the robot and app read from the server (whoever sent them) are published on `/observed/cmd_vel`, `/observed/joint_command` and so on. Publishing them under the original names would make ROS 2 nodes follow them again (watching only).
- **Topics passed both ways**: `/emergency_stop` and `/speech_to_text` are published to ROS 2 under the same names, and also sent back from ROS 2. What it published itself is not sent back when it returns (`EchoGuard`).
- **Actions and services**: It has the actions `/smabo/say` and `/smabo/set_expression` (commands with a result). It also has settings services such as `/smabo/mcu/get_config` (going through the server's `/devices/…`).
- **Other devices**: Bases and arms with their own ROS 2 drivers send that robot's information as `/mobile_robot_info` and `/joint_info`, which makes them robot devices (`device_link.py`). `/cmd_vel` and `/joint_trajectory` published in ROS 2 are passed to that driver as well as sent to the server.
- **Tools**: Tools that ROS 2 nodes put on `/tools/list` are also gathered and sent to the server.
- **When it drops**: It reconnects every `retry_s` (2 seconds by default).

@fig-d97 shows what server_bridge does.

![/cmd_vel from smabo-web goes from the server to smabo-mcu and drives it. server_bridge reads it too, but publishing it on ROS 2's /cmd_vel under the original name would make it indistinguishable from Nav2's commands, and a base driver or the like would drive again. Published on /observed/cmd_vel it is watch-only, and no node follows it](/images/design/ros-observed.drawio.svg)

: What server_bridge does {#fig-d97}

## Containers, and starting and stopping features

smabo-ros is split into three containers, **core**, **nav** (Nav2) and **plan** (MoveIt 2), all of which stay running.
Navigation and motion planning are started and stopped separately from each tab of the control screen. Starting one does not stop the other,
so either one or both at once can run.

Each starts with its own model (`smabo_description/robots/<name>.yaml`: by default
`mobile` for navigation and `arm` for motion planning; files you write yourself work too).

- core's `robot_manager` passes a URDF combining the models of the running features (`mobile + arm` for both) to robot_state_publisher.
- `stack_runner` in the nav and plan containers watches `/robot/state` and starts and stops the started feature as a child process.
- MoveIt plans with its own model's URDF and SRDF.

If you make a model with both a base and an arm (a mobile manipulator), you can choose
that model in both features and run both with one model. At startup, the features in the `SMABO_ROBOT` model
start running at once. It also works with only one of the containers (`docker compose up core nav`) (@fig-j49).

![core's robot_manager receives starts and stops from the control screen and tells stack_runner in the nav and plan containers through /robot/state. In nav, Nav2 and nav_manager (Cartographer, or map_server and AMCL) run. In plan, move_group and servo_trajectory_bridge run](/images/design/ros-containers.drawio.svg)

: Containers, and starting and stopping features {#fig-j49}

The containers talk ROS 2 (DDS) on the same host network.
Switching between SLAM and AMCL inside the nav container is done by `nav_manager` with child processes (`start_group` / `stop_group` in
`child_process.py`). It sends SIGINT → SIGTERM → SIGKILL to the whole process group
in stages, and starts the next one after the old nodes are gone.

## Matching speed and size limits

The robot's speeds, size and joint ranges are written in one place, the microcontroller's settings. The server reports them as `/mobile_robot_info` and `/joint_info`.
smabo-ros takes them in when starting a feature (`robot_limits.py`) (@tbl-h23).

| Value | Value used |
|---|---|
| Nav2 speeds | The slower of `nav2_params.yaml` and the robot's limit |
| `robot_radius` | Matches the body if the body is larger |
| Joint ranges in the URDF and MoveIt | The robot's values |
| Joint speeds | The slower one |

: Matching speed and size limits {#tbl-h23}

- What stays in the files is the driving tuning and the values for when no robot is connected.
- If the settings change while running, it does not restart (so as not to stop while driving) and shows a warning instead.
- Uploaded packages are used as they are.

## Robot packages

Some robots are not built from smabo's parts but have their own URDF and MoveIt and Nav2 settings. Such robots are used as a zip gathering the needed files (@fig-d96).
The zip is sent from the control screen's Motion Plan or Navigation tab (`ui_server.py`). `robot_package_check.py` checks it, and `robot_package.py` saves it. `robot_package_launch.py` makes the joint ranges and MoveIt and Nav2 settings from a saved package.

![The control screen sends the zip to ui_server, and robot_package_check.py checks it. If everything is there, robot_package.py saves it to ~/smabo-robot/<name>/ and <name>.yaml, and robot_manager selects it as a model or reloads it. robot_manager and the launch files make the joint ranges and MoveIt and Nav2 settings with robot_package_launch.py. If it does not fit, nothing is saved, and what is missing or does not fit is shown on the screen](/images/design/robot-package.drawio.svg)

: Flow when sending a package {#fig-d96}

@tbl-g82 lists the package API.

| API (`:9091`) | What it does |
|---|---|
| `GET /api/robots` | List of packages sent |
| `POST /api/robots/<name>?kind=plan` or `kind=nav` | Checks the zip and saves it if everything is there. `&connection=driver` is for robots with their own ROS 2 driver |
| `DELETE /api/robots/<name>` | Deletes it |

: Package API {#tbl-g82}

@tbl-n8 lists the files each feature needs.

| Feature | Files needed |
|---|---|
| Motion planning (`plan`) | URDF (`.urdf` or `.xacro`), SRDF, `kinematics.yaml`, `joint_limits.yaml`, `moveit_controllers.yaml`. `ompl_planning.yaml` is optional |
| Navigation (`nav`) | URDF, `nav2_params.yaml`, SLAM settings (Cartographer's `.lua` or slam_toolbox's `.yaml`) |

: Files each feature needs {#tbl-n8}

- **How files are found**: URDF and SRDF by extension, and `.yaml` and `.lua` by content (fields such as `bt_navigator` and `kinematics_solver`), decide which role a file plays. Without a `.urdf`, a `.xacro` not included by other xacros becomes the URDF. If two files play the same role, it cannot decide which to use and refuses. If the zip's content is inside a single folder, that folder is stripped when reading.
- **Refused**:
  - Missing files
  - Joints, links or groups in the SRDF's groups that are not in the URDF or SRDF
  - Groups in `kinematics.yaml` that are not in the SRDF
  - Missing controllers, wrong types, or use of joints that cannot move
  - Meshes the URDF uses that are not in the zip
  - For `nav`, no `base_link` in the URDF (the link smabo's odometry moves)
- **Warnings only**:
  - Joints in `joint_limits.yaml` that are not in the URDF
  - For `nav`, no `laser` in the URDF (the microcontroller's LiDAR sends `/scan` with `laser`)
  - Frames in `nav2_params.yaml` that are not in the URDF
  - `scan_topic` that is not `/scan`
  - `.xml` files with absolute paths read by `nav2_params.yaml`
- **Name**: Up to 40 characters of letters, digits, `_` and `-`. The names of smabo's own models and the name used by the other feature cannot be used.
- **How it moves (`connection`)**: The default `servo` moves the arm with the microcontroller's servos. The only controller is `FollowJointTrajectory`, received by `servo_trajectory_bridge`.
  `driver` moves it with the robot's own ROS 2 driver. For `plan`, the driver offers the `FollowJointTrajectory` and `GripperCommand` actions. For `nav`, the driver receives `/robot/cmd_vel` and publishes `/odom`.
  `robot_manager` announces it on `/robot/driver`, and `server_bridge` connects that robot to the server as a device.
- **Saving**: It is written to a temporary folder and checked, and replaces the previous one once it passes. `~/smabo-robot/<name>.yaml` records which file is used for which role.
- **Using it**: Choose this name as that feature's model (`/robot/set_model`). After sending it again, `/robot/reload_stack` reloads it and restarts it if running.

## The control screen's Navigation tab

The Navigation tab is split into two sub-tabs: **SLAM**, which makes a map, and **Navigation**, which moves on a saved map.
Both use smabo-ros's nav container (Nav2), and the 3D view is shared (@fig-f29).

![The Navigation tab is split into SLAM (start/stop, save the map) and Navigation (choose a map, start/stop), and if the other one is running it asks whether to stop it. The 3D view below is shared](/images/design/nav-tab.drawio.svg)

: The Navigation tab's screen {#fig-f29}

@tbl-n88 lists the Navigation tab's parts and behavior.

| Part | Behavior |
|---|---|
| Start / Stop | One button. Stop if that sub-tab's side (SLAM or map navigation) is running, Start if it is stopped. It cannot be pressed when Nav2 is not running (Nav2 not started, or no nav container) or while nav_manager is busy |
| How it starts | Nav2 runs in the nav container from "Start Nav2" until it is stopped. The services `/nav/start_mapping` (SLAM), `/nav/start_navigation` (map navigation) and `/nav/stop` (stop) switch without stopping Nav2 |
| Confirming a switch | When the other one is running, it asks `Stop it and start …?` before switching (stopping SLAM loses an unsaved map) |
| Save | Calls the service `/nav/save_map`, and stops SLAM (`/nav/stop`) when success (`success`) comes back. If it fails, SLAM continues |
| Arrow tools | Not shown during SLAM (SLAM estimates the position itself). Cancel goal can be pressed only from sending a Nav2 Goal until it arrives, is refused or is canceled |
| Display | Layers (Map, Global / Local costmap, Plan, Footprint, Particles, Scan, Robot). Particles is hidden by default |

: The Navigation tab's parts and behavior {#tbl-n88}

## Starting Navigation, and switching between SLAM and map navigation

The switching flow is as follows.

1. `stack_runner` in the nav container runs Nav2 when "Start Nav2" is pressed. `nav_manager` starts nothing and waits (`off`).
2. When a map name is given in `SMABO_MAP`, AMCL starts with that map only at the first startup (the `map` argument of `nav.launch.py`; SLAM with `slam:=true`).
3. After that, starting, switching and stopping are handled by `nav_manager` (the `/nav/…` services), with Nav2 left running. If there is no map, it stops nothing and returns `no such map`.

@fig-c51 shows Navigation's states.

![It is in exactly one of stopped, mapping and navigation. /nav/start_mapping moves to mapping, /nav/start_navigation to navigation, and /nav/stop back to stopped. From mapping to navigation, the position is carried over if the map is the same](/images/design/nav-state.drawio.svg)

: Navigation's states {#fig-c51}

@fig-e18 shows the flow when saving in the SLAM tab of smabo-ros's control screen.

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-ros's control screen (SLAM tab)
    participant nm as nav_manager

    web-&gt;&gt;nm: Service /nav/save_map (name: room_1)
    Note over nm: Write room_1.yaml / .pgm with map_saver_cli
    alt Saved
        nm--&gt;&gt;web: success: true
        web-&gt;&gt;nm: Service /nav/stop
        Note over web: Choose room_1 in the Navigation tab and Start Navigation
    else Failed
        nm--&gt;&gt;web: success: false, message: "save failed: …"
        Note over web: SLAM continues (the map is not lost)
    end
</pre>

: Flow when saving a map {#fig-e18}

## Camera video

Camera video **bypasses** the WebSocket. Passing the video as `/camera/image/compressed` (base64 JSON) would hurt real-time performance.

- smabo-ros has a **WebRTC termination node** (`webrtc_camera_node`). It terminates the WebRTC video from smabo-app and takes out the frames, then **publishes them to DDS as native ROS `sensor_msgs/Image` (`/camera/image_raw`)**.
- WebRTC signaling (`/webrtc/*`, small messages) goes through the server and `server_bridge`.

## DDS settings

DDS (Fast DDS) inside the containers uses UDP only, not the shared memory transport (`docker/fastdds_udp.xml`).

> With shared memory (SHM), repeated node restarts sometimes left shared memory behind that made a node's
> sending stop (deadlock). A UDP-only profile is made the default with `FASTRTPS_DEFAULT_PROFILES_FILE`,
> and Fast DDS files in `/dev/shm` are deleted when the containers start.

Why the Nav2 values were changed, and the measurement results, are in [Tuning smabo-ros](/architecture/design/smabo-ros-tuning/).
