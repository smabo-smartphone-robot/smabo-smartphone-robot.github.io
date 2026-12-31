---
title: "Design decisions"
description: "A record of why smabo's design chose each approach from among several options."
---

<div class="points">

**Summary**

- Every component connects to the phone's server, and the receiving side decides what reaches it.
- The device that moves the robot (now the microcontroller) is treated as replaceable, and shared processing lives in the server.
- Safety limits and stop conditions are held by the server and microcontroller, not by the LLM.
- Implementations with no recorded reason are listed in the last section, "Without a recorded reason".

</div>

This page records the decisions in smabo's design where there were two or more options.
Each decision lists, in the same order, what was decided, the other options, why it was chosen, and the evidence (see [Michael Nygard: Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)).
Evidence is listed in this order: standards, examples in several products or robots, references with only one source, and original. How it is written is in [About this document](/architecture/design/about-this-doc/#how-evidence-is-written).
Detailed explanations of the mechanisms are on each decision's "Details" page.

## How things connect

### Every component connects to the phone's server

This decision is as follows.

- **Decided**: Run the server inside the phone app (smabo-app), and connect the microcontroller, browsers and external programs all to it.
- **Other options**: Components connect directly to each other. Run the server on a PC.
- **Why**:
  - It works with only a phone and a microcontroller, without a PC.
  - Every component only needs to know the phone's address.
- **Evidence**:
  - Example: robots that use a smartphone as their brain include OpenBot and Romo ([IEEE Spectrum](https://spectrum.ieee.org/intel-openbot-robots-smartphones)).
  - Standard: everyone connecting to one relay is the same as an MQTT broker ([ISO/IEC 20922](https://www.iso.org/standard/69466.html)).
  - Original: running the relay server inside the phone app.
- **Details**: [How communication works](/architecture/design/communication/).

@fig-d31 compares the chosen shape with the other options.

![In the chosen shape, the microcontroller, browsers and external programs (optional) connect to the server in smabo-app (phone). In the option where components connect directly, the phone, microcontroller and browsers connect to each other, so each must know all the others' addresses. In the option with the server on a PC, the phone, microcontroller and browsers connect to the PC, so nothing works without the PC](/images/design/connect-options.drawio.svg)

: Three options for connecting {#fig-d31}

### The receiving side decides what reaches it

This decision is as follows.

- **Decided**: The server delivers each topic it receives to everyone who signed up with `subscribe`. It does not sort by component role, path, or a marker in front of names.
- **Other options**: The server decides the destination (sorting by role or marker). Configure, per connection, which topics may be sent and received (ACL).
- **Why**:
  - Per-connection settings were hard to understand.
  - It is the same widely used shape as MQTT brokers and rosbridge.
  - Connecting a new program needs no change to smabo-app's settings and no rebuild.
- **Evidence**: Standard: publish-subscribe delivering to everyone subscribed is the same as MQTT ([ISO/IEC 20922](https://www.iso.org/standard/69466.html)) and DDS ([OMG DDS](https://www.omg.org/spec/DDS/)).
- **Details**: [Routing and control](/architecture/design/routing/).

### No priority between programs

This decision is as follows.

- **Decided**: If commands are sent at the same time, both reach the device. "Control", which lets only one drive at a time, remains only between browsers.
- **Other options**: The server picks commands by per-program priority.
- **Why**:
  - It was made the user's responsibility to take care. TurtleBot3 also leaves this to the user (reference).
  - Control was kept between browsers to stop two joysticks canceling each other's commands.
- **Evidence**: Reference: TurtleBot3 tells users to stop keyboard teleoperation before navigation ([TurtleBot3 e-Manual](https://emanual.robotis.com/docs/en/platform/turtlebot3/navigation/)). No other robot doing the same was found, so there is only one source. Some robots do use priorities.
- **Details**: [Control](/architecture/design/routing/#control-only-one-browser-can-drive-at-a-time).

### Settings use each device's REST API, relayed by the server

This decision is as follows.

- **Decided**: Each device holds its settings, and the browser sends to the server's `/devices/<name>/…`. The server forwards to the device with that name.
- **Other options**: The browser sends directly to each device's address.
- **Why**:
  - The browser only needs to know the phone's address.
  - The server knows device addresses as its WebSocket peers.
- **Evidence**:
  - Standard: reading and writing device settings over HTTP is the same as RESTCONF, the standard for network device configuration ([RFC 8040](https://www.rfc-editor.org/rfc/rfc8040)).
  - Original: the server choosing a device by name and relaying.
- **Details**: [Config relay](/architecture/design/config-relay/).

## Robot devices

### Devices announce what they can move

This decision is as follows.

- **Decided**: Devices announce how they are built with `/mobile_robot_info`, `/joint_info` and `/sensor_info`, and whoever moves them reads that.
- **Other options**: Whoever moves them reads the microcontroller's settings directly.
- **Why**:
  - The lower side (the microcontroller) may change, so things are made common on the upper side.
  - Devices other than the microcontroller can become devices that move the robot by sending the same information.
- **Evidence**:
  - Standard: a device describing how it is built and handing that to others is the same as UPnP device descriptions ([ISO/IEC 29341](https://www.iso.org/standard/57195.html)).
  - Original: the contents of `/joint_info`, `/mobile_robot_info` and `/sensor_info`.
- **Details**: [Joints, driving and sensors](/architecture/design/robot-info/).

### Distance traveled is calculated on the device, obstacle decisions on the server

This decision is as follows.

- **Decided**: For odometry, the device that reads the encoders (smabo-mcu) integrates and sends `/odom`. The server does not calculate it. The server decides to stop before obstacles, without looking at the kind of sensor.
- **Other options**: Calculate odometry on the server too (this was the shape until 2026-12-23). Write processing for each kind of sensor.
- **Why**:
  - The device and server are connected over Wi-Fi, and wheel data does not arrive while it drops and reconnects. Integrating on the device keeps the position continuous after reconnecting.
  - The device also integrates for bases that are not two-wheeled, so there is one place for the calculation.
  - Users can add sensors just by sending `/range`.
- **Evidence**:
  - Example: calculating odometry in the microcontroller firmware and sending it, with IMU fusion done by robot_localization on the PC, is the same as linorobot2 ([description](https://linorobot.github.io/linorobot2/odometry)).
  - Example: calculating on the PC side from the wheel values (ros2_control's `diff_drive_controller`, [description](https://control.ros.org/jazzy/doc/ros2_controllers/diff_drive_controller/doc/userdoc.html)) is the shape for when the PC and wheels are joined by an uninterrupted wire such as USB.
  - Original: not looking at the kind of sensor in obstacle decisions.
- **Details**: [Calculating distance traveled](/architecture/design/algorithms/#calculating-distance-traveled-odometry), [Range sensors and obstacles](/architecture/design/robot-info/#range-sensors-and-obstacles-range-sensor_info).

## Messages

### Types are ROS 2 standard types

This decision is as follows.

- **Decided**: Topic names and types follow those commonly used in ROS 2 (`/cmd_vel`, `sensor_msgs/Imu` and so on). JSON inside `std_msgs/String` is used only for settings whose items differ per device and for round-trip checks.
- **Other options**: smabo's own names and JSON inside `std_msgs/String`.
- **Why**:
  - Follow commonly used shapes.
  - It can talk directly with ROS 2 tools and programs.
- **Evidence**: Standard: ROS 2 standard message types ([common_interfaces](https://github.com/ros2/common_interfaces)), [REP-103](https://www.ros.org/reps/rep-0103.html) for units and coordinates, and [REP-105](https://www.ros.org/reps/rep-0105.html) for coordinate frame names.
- **Details**: [Topics and messages](/architecture/design/topics/), [Relation to standards](/architecture/design/standards/).

### Commands that return a result carry an id

This decision is as follows.

- **Decided**: Speech and expression commands carry an id, and the receiver returns the result with the same id. State names follow ROS 2 actions.
- **Other options**: No id. Besides the id, a marker for how many times the same command is accepted.
- **Why**:
  - Sent commands and results can be matched without mix-ups.
  - No marker for how many times it is accepted; the id alone.
- **Evidence**:
  - Standard: matching requests and replies by id is the same as [JSON-RPC 2.0](https://www.jsonrpc.org/specification).
  - Example: the state names are those of ROS 2 actions' [GoalStatus](https://github.com/ros2/rcl_interfaces/blob/rolling/action_msgs/msg/GoalStatus.msg).
- **Details**: [Commands that return a result](/architecture/design/routing/#commands-with-a-result).

### Only camera video bypasses the server

This decision is as follows.

- **Decided**: Video is sent directly from the phone over WebRTC. Only small messages for connecting go through the server.
- **Other options**: Pass the video through the server as `/camera/image/compressed` (base64 JSON).
- **Why**: Sending it as base64 JSON adds a lot of delay.
- **Evidence**:
  - Standard: [WebRTC (W3C)](https://www.w3.org/TR/webrtc/).
  - Standard: base64 turns 3 bytes into 4 characters, so the size grows about 4/3 times ([RFC 4648](https://www.rfc-editor.org/rfc/rfc4648)).
- **Details**: [Camera video](/architecture/design/topics/#camera-video-webrtc).

### No database

This decision is as follows.

- **Decided**: Settings are saved in each device's files and in the app's settings.
- **Other options**: Put a database in the server.
- **Why**: Only small settings are saved, and keeping them per device is enough.
- **Evidence**: Original. Not a decision based on standards or many examples.
- **Details**: [Technology choices](/architecture/design/tech-choices/).

## Voice and LLM

### Where speech is recognized can be chosen, and the result is passed as text

This decision is as follows.

- **Decided**: Speech recognition is chosen from the phone (default), an external service, or an extension. Whichever recognizes it, the result flows as text on `/speech_to_text`. A separate way to talk in text without voice (`/llm/prompt`) also exists.
- **Other options**: Send the recording directly to the LLM.
- **Why**:
  - Recognizing on the phone costs nothing.
  - As text, the LLM and other programs can use it in the same shape.
- **Evidence**: Example: separating speech recognition, conversation and speech output, with text passed between them, is the same as Home Assistant's Assist ([description](https://developers.home-assistant.io/docs/voice/pipelines/)), Rhasspy ([description](https://github.com/rhasspy/rhasspy3)) and OpenAI's chained voice agents ([description](https://developers.openai.com/api/docs/guides/voice-agents)).
- **Details**: [Speech](/architecture/design/speech/).

### Separate the conversation host and the tool layer, with limits held by the server and microcontroller

This decision is as follows.

- **Decided**: The LLM decides only "what to do". Tool checks, speed limits and stop conditions are held by the server and microcontroller. The MCP server for outside apps is a thin entrance in front of the tool layer. Tools that move the body are off by default.
- **Other options**: The LLM decides joint angles and speeds directly.
- **Why**:
  - Even if the LLM's answer is off, nothing moves outside the set range.
  - The same checks apply whether the conversation is inside the phone or from an outside app (MCP).
- **Evidence**: Guidance: OWASP recommends not leaving the decision of whether an operation is allowed to the LLM; the decision is made in the systems beyond it ([OWASP Top 10 for LLM: LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)).
- **Details**: [LLM and MCP](/architecture/design/llm/).

## External programs

### smabo-ros is treated as one example of an external program

This decision is as follows.

- **Decided**: No entrance or rules just for smabo-ros. smabo-ros connects the same way as your own programs.
- **Other options**: Build smabo-ros in as part of smabo.
- **Why**: Navigation and motion planning are not necessarily done by smabo-ros.
- **Evidence**: Original.
- **Details**: [Writing external programs](/architecture/design/external-programs/).

## Without a recorded reason

These are parts of the current implementation with no record of why they were chosen.
Once a reason is decided, it is written on the page listed, and removed from here.
The "Evidence" column lists standards or examples in several products that make the same choice. With only one source it says "Reference", and with none, "Original".

### Technology

@tbl-f15 lists technology without a recorded reason.

| Item | Current choice | Page | Evidence |
|---|---|---|---|
| Control screen build | React, TypeScript, Vite. State with `zustand` (to be considered later) | [Technology choices](/architecture/design/tech-choices/), [Coding conventions](/architecture/design/coding/) | Original |
| SLAM | Cartographer (slam_toolbox settings can also be read) | [smabo-ros](/architecture/design/smabo-ros/) | Original |
| Simulator | Python, optionally MuJoCo (to be considered later) | [smabo-sim](/architecture/design/sim/) | Original |
| Reading and writing settings | Each device's REST API rather than topics (reliable delivery was considered, but not a strong reason; under review, and may move to WebSocket) | [Config relay](/architecture/design/config-relay/) | Standard: reading and writing device settings over HTTP is the same as RESTCONF ([RFC 8040](https://www.rfc-editor.org/rfc/rfc8040)) |
| How settings are saved | `config.json` on the microcontroller, the app's settings on the phone | [The microcontroller's settings](/architecture/design/mcu-config/) | Original |

: Technology without a recorded reason {#tbl-f15}

### Parts

@tbl-k25 lists parts without a recorded reason.

| Item | Current choice | Page | Evidence |
|---|---|---|---|
| Microcontroller | ESP32 | [The microcontroller's hardware](/architecture/design/mcu-hardware/) | Example: the ESP32 is officially supported by [micro-ROS](https://micro.ros.org/docs/overview/hardware/), ROS 2 for microcontrollers, and can also be used with the mobile robot [linorobot2](https://github.com/linorobot/linorobot2_hardware) |
| Servo driver | PCA9685 | Same as above | Original |
| DC motor driver | TB6612FNG | Same as above | Original |
| LiDAR | LD06, LD19 | Same as above | Original |
| Servos | SG90 and the like | [smabo-sim](/architecture/design/sim/) | Original |

: Parts without a recorded reason {#tbl-k25}

### Fixed values

@tbl-g74 lists fixed values without a recorded reason.

| Item | Current value | Page | Evidence |
|---|---|---|---|
| Microcontroller dead-man (until it stops when no commands come) | 0.5 seconds (`dc.cmd_timeout`) | [The microcontroller's settings](/architecture/design/mcu-config/) | Reference: ros2_control's `diff_drive_controller` also treats commands as stale after 0.5 seconds (the default of `cmd_vel_timeout`; [description](https://control.ros.org/jazzy/doc/ros2_controllers/diff_drive_controller/doc/userdoc.html)). Only one source |
| Preventing too many LLM calls | 10 a minute, 3 waiting, 5 tool round trips (`max_steps`) | [LLM and MCP](/architecture/design/llm/) | Original |
| Size of photos passed to the LLM | Long side 768 px | [LLM and MCP](/architecture/design/llm/) | Original |
| Time during which talks with the same id are not processed | 60 seconds from the reply | [Topics and messages](/architecture/design/topics/#llmprompt) | Original |
| Recording format | 16 kHz mono, stops after 1.5 seconds of silence | [Speech](/architecture/design/speech/) | Example: 16 kHz mono is the format recommended by Google's ([Best practices](https://docs.cloud.google.com/speech-to-text/docs/best-practices)) and Microsoft Azure's ([audio format](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-use-audio-input-streams)) speech recognition, and the format Whisper ([audio.py](https://github.com/openai/whisper/blob/main/whisper/audio.py)) uses. 1.5 seconds of silence is original |
| Number of entries kept in smabo-web's log | 500 | [Screen specifications](/architecture/design/screens/#w-08-log) | Original |
| Port numbers | Phone server 9090, phone settings 8081, microcontroller settings 80, smabo-ros control screen 9091 | [Deployment](/architecture/design/deployment/) | Standard: 80 is HTTP's default port ([RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)). 9090 is the default port of rosbridge, whose specification it follows ([rosbridge_suite](https://wiki.ros.org/rosbridge_suite/Tutorials/RunningRosbridge)). 8081 and 9091 are original |
| How the joystick responds | 0 within the center 10 %, a squared curve outside it | [smabo-web](/architecture/design/web/#how-the-joystick-responds) | Example: a dead zone in the center also exists in XInput ([XINPUT_GAMEPAD](https://learn.microsoft.com/en-us/windows/win32/api/xinput/ns-xinput-xinput_gamepad)), Unity ([Input System](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.7/manual/Gamepad.html)) and ROS 2's `joy` ([joy](https://docs.ros.org/en/jazzy/p/joy/)). 10 % and the squared curve are original |
| Image processing rate limit | 10 fps on the phone | [Image processing](/architecture/design/vision/) | Original |
| LLM conversation history | The last 10 exchanges. Cleared after 5 minutes without being spoken to | Not in the design document (`llm_config.dart` in `smabo_server`) | Original |

: Fixed values without a recorded reason {#tbl-g74}
