---
title: "Use cases"
description: "Who uses smabo for what, and the list of the flows involved."
---

<div class="points">

**Summary**

- There are four kinds of users: people operating it from a browser, people talking to it in front of the phone, programs that connect to it, and makers.
- Everyday operation is from a browser (smabo-web). Voice and the LLM can be used by talking to the phone or by typing.
- Only navigation and motion planning need smabo-ros on a PC.

</div>

A use case describes "who" (the actor) "wants to do what", with its steps and exceptions.
This page gives the actor, preconditions, basic flow, exceptions and the state afterwards (see [Figma: What is a use case](https://www.figma.com/resource-library/what-is-a-use-case/) and [@IT: Use case descriptions](https://atmarkit.itmedia.co.jp/fjava/devs/renew_uml08/renew_uml08.html)).
The details of operating the screens are in [Screens](/architecture/design/screens/), and the data flows are in [Guide flows](/architecture/design/guide-flows/).

## Actors

@tbl-g20 lists the actors.

| Actor | Who | What they use |
|---|---|---|
| Operator | The person who moves and sets up the robot | A browser on a PC or phone (smabo-web), smabo-ros's control screen |
| Speaker | The person in front of the phone (the robot's face) | smabo-app's microphone and screen |
| Connected program | An external program that connects to the server, or an app that supports MCP | WebSocket, MCP (`/mcp`) |
| Maker | The person who builds the robot and changes or adds to the software | smabo-sim, each repository, the microcontroller's settings |

: Actors {#tbl-g20}

## Overall diagram

@fig-f55 shows the overall diagram.

![The operator uses moving and watching, talking, smabo-ros and settings. The speaker uses talking. Connected programs use talking and smabo-ros. The maker uses development](/images/design/usecases.drawio.svg)

: Overall diagram {#fig-f55}

The lines join people to groups of use cases. The actors of each use case are in the list below.

## List

@tbl-g85 gives the list.

| ID | Use case | Actor | Needs | Guide |
|---|---|---|---|---|
| UC-01 | Drive | Operator | Phone, microcontroller, base | [Mobile Robot](/guides/mobile/) |
| UC-02 | Move the arm, neck and hand | Operator | Phone, microcontroller, servos | [Robot Arm](/guides/arm/), [Head Rotation](/guides/neck/), [Hand](/guides/hand/) |
| UC-03 | Change expressions and make it speak | Operator | Phone | [smabo's Face](/guides/smabo_face/) |
| UC-04 | Watch the sensors and video | Operator | Phone (a microcontroller for LiDAR and the like) | [Phone Sensors](/guides/smabo_sensors/) |
| UC-05 | Follow things with image processing | Operator | Phone (a microcontroller to turn the body) | [Image Processing](/guides/imgproc/) |
| UC-06 | Talk to it | Speaker | Phone (an LLM for it to answer) | [Audio Processing](/guides/audioproc/), [LLM](/guides/llm/) |
| UC-07 | Ask the LLM in text | Operator, connected program | Phone, LLM | [LLM](/guides/llm/) |
| UC-08 | Make a map and drive to a goal | Operator | Phone, microcontroller, LiDAR, PC (smabo-ros) | [Navigation](/guides/nav/) |
| UC-09 | Plan the arm's motion | Operator | Phone, microcontroller, PC (smabo-ros) | [Motion Planning](/guides/plan/) |
| UC-10 | Change settings | Operator | Phone (the microcontroller for its own settings) | [smabo-web](/guides/smabo-web/) |
| UC-11 | Try it without the robot | Maker | PC (the server and smabo-sim) | ― |
| UC-12 | Add devices and sensors | Maker | The device to add | ― |

: List {#tbl-g85}

## Each use case

### UC-01 Drive

@tbl-c16 describes UC-01 "Drive".

| Item | Description |
|---|---|
| Preconditions | The phone, microcontroller and browser are on the same Wi-Fi, and the microcontroller is connected to the server |
| Basic flow | 1. Open the "Drive" tab 2. Use the arrow keys or a controller 3. The browser sends `/cmd_vel` and the microcontroller turns the wheels 4. Letting go sends a stop (0) |
| Exceptions | If another browser is driving, this one only watches, and "Take control" moves control over ([Control](/architecture/design/routing/#control-only-one-browser-can-drive-at-a-time)). If commands stop for [`dc.cmd_timeout`](/architecture/design/mcu-config/), the microcontroller stops by itself |
| Afterwards | The wheels are stopped |

: UC-01 "Drive" {#tbl-c16}

### UC-02 Move the arm, neck and hand

@tbl-j69 describes UC-02 "Move the arm, neck and hand".

| Item | Description |
|---|---|
| Preconditions | The servos are enabled in the microcontroller's settings |
| Basic flow | 1. Open the "Servo" tab 2. Change a joint's angle 3. The browser sends `/joint_trajectory` and the microcontroller moves within the speed limit 4. The current angles come back to the screen on `/joint_states` |
| Exceptions | Nothing can be sent unless the microcontroller is connected. Standard servos cannot read their real angle, so the angle that comes back is the commanded one ([Limits](/architecture/design/limits/)) |
| Afterwards | The joints are at the commanded angles. The angles are saved on the microcontroller and restored at the next startup |

: UC-02 "Move the arm, neck and hand" {#tbl-j69}

### UC-03 Change expressions and make it speak

@tbl-j72 describes UC-03 "Change expressions and make it speak".

| Item | Description |
|---|---|
| Preconditions | smabo-app is running |
| Basic flow | 1. Pick an expression or enter text in the "Face" tab 2. `/robot_face/expression` and `/speech/say` reach the phone with an id 3. The phone changes its expression and reads the text aloud 4. The result comes back with the same id |
| Exceptions | An unknown expression name does not change the display, and rejected (`unknown_name`) comes back |
| Afterwards | The phone's face shows the chosen expression |

: UC-03 "Change expressions and make it speak" {#tbl-j72}

### UC-04 Watch the sensors and video

@tbl-k60 describes UC-04 "Watch the sensors and video".

| Item | Description |
|---|---|
| Preconditions | The sensors to use (camera, IMU, GPS) are turned on at the bottom of the phone's screen |
| Basic flow | 1. Open the "Sensors" tab 2. Values from the IMU, GPS, odometry, LiDAR and range sensors arrive 3. The camera video comes straight from the phone over WebRTC |
| Exceptions | No values appear when a sensor is off or the device is missing |
| Afterwards | Nothing changes (watching only) |

: UC-04 "Watch the sensors and video" {#tbl-k60}

### UC-05 Follow things with image processing

@tbl-g98 describes UC-05 "Follow things with image processing".

| Item | Description |
|---|---|
| Preconditions | The phone's camera is on |
| Basic flow | 1. In the "Image processing" tab, pick the mode (face, color, ArUco, QR) and the motion (follow with the eyes, turn the neck, turn the body) 2. The phone finds the target's position in the camera image 3. The phone sends the command for the chosen motion (`/robot_face/look_at`, `/joint_trajectory`, `/cmd_vel`) |
| Exceptions | While following with the eyes, moving the gaze by hand in the "Face" tab cannot be used (so the two do not fight over the same gaze) |
| Afterwards | Stopping the motion stops the following |

: UC-05 "Follow things with image processing" {#tbl-g98}

### UC-06 Talk to it

@tbl-m11 describes UC-06 "Talk to it".

| Item | Description |
|---|---|
| Preconditions | Where speech is recognized is chosen (the phone, an LLM service or an extension). The LLM is on for it to answer |
| Basic flow | 1. Press the microphone on the phone's screen and speak 2. The recognized text flows on `/speech_to_text` 3. If the LLM is on, the conversation host works out an answer and moves the body with tools if needed 4. The answer is read aloud and sent on `/llm/response` |
| Exceptions | If the LLM is not set up, it asks you to set it up. Past 10 times a minute, it does not answer |
| Afterwards | The conversation is kept (only the last exchanges, cleared after a while without talking) |

: UC-06 "Talk to it" {#tbl-m11}

### UC-07 Ask the LLM in text

@tbl-k6 describes UC-07 "Ask the LLM in text".

| Item | Description |
|---|---|
| Preconditions | The LLM is set up and on |
| Basic flow | 1. Type in the "LLM" tab (a program uses `/llm/prompt`, an MCP app calls a tool) 2. The conversation host answers and uses the allowed tools 3. `/llm/response` comes back with the same id |
| Exceptions | Tools that are not allowed cannot be called ([LLM and MCP](/architecture/design/llm/)). A request with the same id is not handled twice |
| Afterwards | The answer comes back and the tool results are recorded |

: UC-07 "Ask the LLM in text" {#tbl-k6}

### UC-08 Make a map and drive to a goal

@tbl-k28 describes UC-08 "Make a map and drive to a goal".

| Item | Description |
|---|---|
| Preconditions | smabo-ros runs on a PC and is connected to the server. `/scan` and the wheel rotation arrive from the microcontroller |
| Basic flow | 1. Start SLAM on "Navigation" in smabo-ros's control screen 2. Drive around to make a map and save it 3. Start navigation on the map and pick a goal 4. Nav2 sends `/cmd_vel` and the robot drives to the goal |
| Exceptions | Moving it from a browser while it drives delivers both commands. Do not move it by hand during navigation |
| Afterwards | The map is saved on the PC |

: UC-08 "Make a map and drive to a goal" {#tbl-k28}

### UC-09 Plan the arm's motion

@tbl-g67 describes UC-09 "Plan the arm's motion".

| Item | Description |
|---|---|
| Preconditions | smabo-ros runs on a PC, with a robot that has the arm |
| Basic flow | 1. Set the goal on "Motion Plan" in smabo-ros's control screen 2. MoveIt 2 makes a trajectory 3. The trajectory reaches the microcontroller on `/joint_trajectory` 4. Whether it got there comes back as the result |
| Exceptions | If it does not reach the goal within 2 seconds of the trajectory's end, failure comes back |
| Afterwards | The arm is in the goal pose |

: UC-09 "Plan the arm's motion" {#tbl-g67}

### UC-10 Change settings

@tbl-d39 describes UC-10 "Change settings".

| Item | Description |
|---|---|
| Preconditions | The device whose settings change is connected to the server |
| Basic flow | 1. Change a value in the "Config" tab 2. "Save" sends it to the device's REST through the server's `/devices/…` 3. The device saves it |
| Exceptions | `504 device_offline` if the device is not connected. Pin and Wi-Fi settings need the microcontroller to restart. A microcontroller that cannot join Wi-Fi gets its Wi-Fi settings over Bluetooth |
| Afterwards | The settings are saved on the device and used at the next startup too |

: UC-10 "Change settings" {#tbl-d39}

### UC-11 Try it without the robot

@tbl-g71 describes UC-11 "Try it without the robot".

| Item | Description |
|---|---|
| Preconditions | The server (`dart run smabo_server`) and smabo-sim are installed on a PC |
| Basic flow | 1. Start the server 2. Start smabo-sim, which connects to the server in place of the microcontroller and phone 3. Connect a browser or smabo-ros to the same server |
| Exceptions | None (it uses the same topics and REST API as the real microcontroller) |
| Afterwards | Stopping the simulator puts things back as they were |

: UC-11 "Try it without the robot" {#tbl-g71}

### UC-12 Add devices and sensors

@tbl-h22 describes UC-12 "Add devices and sensors".

| Item | Description |
|---|---|
| Preconditions | The device to add follows the server's rules (`/hello`, the stopping rules) |
| Basic flow | 1. The device connects to the server 2. It sends its joint, mobile-robot and range-sensor information 3. The parts above (screens, LLM, obstacle checks) use it as it is |
| Exceptions | Sensors other than range sensors can send to external programs on topics of their own. To use them on the screens or with the LLM too, add the topics to smabo-protocol |
| Afterwards | The new device can be used like the other parts ([Joints, driving and sensors](/architecture/design/robot-info/)) |

: UC-12 "Add devices and sensors" {#tbl-h22}
