---
title: "Functional requirements"
description: "What smabo can do, numbered and listed by area."
---

<div class="points">

**Summary**

- 40 features in 10 areas, each with a number (FR-xx) to refer to it by.
- Each lists the component in charge and the page with the details.
- "Optional" features add a component only when used (an LLM service, smabo-ros).

</div>

Functional requirements are "what the system does". How fast and safely it works is in [Non-functional requirements](/architecture/design/non-functional/), and who uses it how is in [Use cases](/architecture/design/usecases/).
The "Component" column is the one mainly in charge of the feature.

## Connection and relay

@tbl-d18 lists connection and relay.

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-01 | Run the server inside the phone and connect every component (`:9090`, compatible with rosbridge v2.0) | smabo-app | [How communication works](/architecture/design/communication/) |
| FR-02 | Deliver each topic sent to those who subscribed to it | smabo-app | [The server's routing](/architecture/design/routing/#the-servers-routing) |
| FR-03 | Make the server findable by the name `smabo-app.local` (mDNS) | smabo-app | [Deployment](/architecture/design/deployment/) |
| FR-04 | Decide the one browser that can drive, and let it be handed over (control) | smabo-app | [Control](/architecture/design/routing/#control-only-one-browser-can-drive-at-a-time) |
| FR-05 | Relay the devices' settings (REST) from the server's `/devices/…` | smabo-app | [Config relay](/architecture/design/config-relay/#config-relay) |
| FR-06 | Tell the list of what is connected | smabo-app | [How communication works](/architecture/design/communication/) |

: Connection and relay {#tbl-d18}

## Driving

@tbl-j79 lists driving.

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-07 | Drive the base with the browser's keys and a controller (`/cmd_vel`) | smabo-web, smabo-mcu | [Driving keys](/architecture/design/web/#driving-keys-drive-tab) |
| FR-08 | When commands stop, the device stops the wheels by itself (dead man) | smabo-mcu | [The microcontroller's behavior](/architecture/design/mcu-flows/) |
| FR-09 | Work out odometry from the wheel rotation (`/odom`) | smabo-mcu | [Joints, driving and sensors](/architecture/design/robot-info/) |
| FR-10 | Let the kind of driving (with or without encoders, the drive type) be chosen in the settings | smabo-mcu | [The microcontroller's settings](/architecture/design/mcu-config/) |

: Driving {#tbl-j79}

## Joints

@tbl-g5 lists joints.

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-11 | Move the arm, neck and hand joints along a trajectory (`/joint_trajectory`) | smabo-web, smabo-mcu | [The microcontroller's communication](/architecture/design/mcu-protocol/) |
| FR-12 | Tell the list of joints and their current angles (`/joint_info`, `/joint_states`) | smabo-app, smabo-mcu | [Joints, driving and sensors](/architecture/design/robot-info/) |
| FR-13 | Save the joint angles and restore them at the next startup | smabo-mcu | [The microcontroller's structure](/architecture/design/mcu/) |
| FR-14 | Move chosen joints at random | smabo-mcu | [The microcontroller's settings](/architecture/design/mcu-config/) |

: Joints {#tbl-g5}

## Face and voice

@tbl-d80 lists face and voice.

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-15 | Show eyes on the phone's screen, and move the blinking and gaze | smabo-app | [Inside each component](/architecture/design/app/) |
| FR-16 | Change the expression and return the result with the same id | smabo-app | [Topics and messages](/architecture/design/topics/#robot_faceexpression) |
| FR-17 | Make and edit expressions | smabo-app, smabo-web | [smabo's Face](/guides/smabo_face/) |
| FR-18 | Read text aloud and return the result with the same id | smabo-app | [Speech](/architecture/design/speech/) |
| FR-19 | Turn spoken words into text (chosen from the phone, an LLM service or an extension) | smabo-app | [Speech](/architecture/design/speech/) |

: Face and voice {#tbl-d80}

## Sensors

@tbl-e28 lists sensors.

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-20 | Send the phone's IMU and GPS | smabo-app | [Topics and messages](/architecture/design/topics/#sensors) |
| FR-21 | Send the phone camera's video to the browser over WebRTC | smabo-app, smabo-web | [Guide flows: Basics](/architecture/design/guide-flows-basic/) |
| FR-22 | Send one turn of the LiDAR (`/scan`) | smabo-mcu | [The microcontroller's communication](/architecture/design/mcu-protocol/) |
| FR-23 | Send the range sensors' values and positions (`/range`, `/sensor_info`) | smabo-mcu | [Joints, driving and sensors](/architecture/design/robot-info/) |
| FR-24 | Switch sending on or off for each sensor | smabo-app | [Phone Sensors](/guides/smabo_sensors/) |

: Sensors {#tbl-e28}

## Image processing

@tbl-k91 lists image processing.

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-25 | Find faces, colors, ArUco markers and QR codes in the camera image | smabo-app | [Image processing](/architecture/design/vision/) |
| FR-26 | Follow what was found with the eyes, or turn the neck or body to it | smabo-app | [Image processing](/architecture/design/vision/) |

: Image processing {#tbl-k91}

## LLM and MCP

@tbl-m33 lists LLM and MCP.

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-27 | When spoken to by voice or text, the LLM works out an answer and says it | smabo-app (an LLM service, optional) | [LLM and MCP](/architecture/design/llm/) |
| FR-28 | The LLM moves the robot and reads its state with tools | smabo-app | [LLM and MCP](/architecture/design/llm/) |
| FR-29 | Offer the same tools to apps that support MCP (`/mcp`) | smabo-app | [LLM and MCP](/architecture/design/llm/) |
| FR-30 | The user chooses what the LLM and MCP are allowed to do | smabo-web, smabo-app | [LLM and MCP](/architecture/design/llm/) |
| FR-31 | Let external programs add tools | smabo-app | [LLM and MCP](/architecture/design/llm/) |

: LLM and MCP {#tbl-m33}

## Settings

@tbl-d62 lists settings.

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-32 | Read and write the microcontroller's and phone's settings from a browser | smabo-web | [Config relay](/architecture/design/config-relay/#config-relay) |
| FR-33 | Send the microcontroller's Wi-Fi settings over Bluetooth | smabo-web, smabo-mcu | [The microcontroller's settings](/architecture/design/mcu-config/) |
| FR-34 | Restore what was chosen in the browser after a reload | smabo-web | [Keeping the state after a reload](/architecture/design/web/#keeping-the-state-after-a-reload) |
| FR-35 | Show the screens in Japanese and English | smabo-app, smabo-web | [Screens](/architecture/design/screens/) |

: Settings {#tbl-d62}

## Navigation and motion planning (optional)

@tbl-f38 lists navigation and motion planning (optional).

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-36 | Make a map (SLAM) and save it | smabo-ros | [smabo-ros](/architecture/design/smabo-ros/) |
| FR-37 | Drive to a goal on the map (Nav2) | smabo-ros | [smabo-ros](/architecture/design/smabo-ros/) |
| FR-38 | Plan and run the arm's trajectory (MoveIt 2) | smabo-ros | [smabo-ros](/architecture/design/smabo-ros/) |

: Navigation and motion planning (optional) {#tbl-f38}

## Development support

@tbl-m60 lists development support.

| ID | Feature | Component | Details |
|---|---|---|---|
| FR-39 | Imitate the microcontroller and phone in place of the real robot | smabo-sim | [Inside each component](/architecture/design/sim/) |
| FR-40 | Write topics and types in one place, and generate the copies in each repository | smabo-protocol | [Inside each component](/architecture/design/components/#smabo-protocol) |

: Development support {#tbl-m60}
