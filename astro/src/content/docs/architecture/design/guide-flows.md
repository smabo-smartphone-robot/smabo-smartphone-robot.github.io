---
title: "Guide flows"
description: "Sequence diagrams of what happens behind each step of the build guides."
---

<div class="points">

**Summary**

- There are 47 diagrams, split into the same three groups as the guides.
- In the table, guide names link to the guide pages and "N diagrams" links to the diagrams.

</div>

## List of diagrams

These are the flows of each process introduced in the [build guides](/guides/smabo-app/), in the order of the guides' steps.

- "Server" is the server running inside smabo-app (`:9090`), and "smabo-app" is the face, sensor and image processing part on the same phone.
- What happens inside smabo-mcu is in [The microcontroller's behavior](/architecture/design/mcu-flows/#reading-the-diagrams).

@tbl-d69 lists the diagrams.

| Guide | Sequence diagrams |
|---|---|
| [Startup Procedure](/guides/startup/) | [4](/architecture/design/guide-flows-basic/#startup-procedure): Starting smabo-app and connecting smabo-web, checking the connection between smabo-app and the microcontroller, checking the connection between smabo-web and the microcontroller (Ping), starting smabo-ros and checking its connection |
| [smabo's Face](/guides/smabo_face/) | [3](/architecture/design/guide-flows-basic/#smabos-face): Customizing the face, changing expressions, moving the eyes with a controller |
| [Smartphone Sensors](/guides/smabo_sensors/) | [2](/architecture/design/guide-flows-basic/#smartphone-sensors): Showing the IMU and GPS, the camera video (preview) |
| [Audio Processing](/guides/audioproc/) | [4](/architecture/design/guide-flows-basic/#audio-processing): Speech recognition (on the phone, default), speech recognition (by an external service), speech recognition (by an extension), speaking |
| [Image Processing](/guides/imgproc/) | [2](/architecture/design/guide-flows-basic/#image-processing): Image recognition, moving the eyes from the results |
| [Base Parts](/guides/base/) | None (assembly only) |
| [smabo-mcu](/guides/smabo-mcu/) | [1](/architecture/design/guide-flows-transform/#smabo-mcu): From flashing to connecting |
| [Hand](/guides/hand/) | [3](/architecture/design/guide-flows-transform/#hand): Servo setup, controller control, random control |
| [Head Rotation (Neck)](/guides/neck/) | [4](/architecture/design/guide-flows-transform/#head-rotation): Servo setup, controller control, random control, control by image processing |
| [Mobile Robot](/guides/mobile/) | [3](/architecture/design/guide-flows-transform/#mobile-robot): Enabling the DC motors, controller control, control by image processing |
| [Robot Arm](/guides/arm/) | [2](/architecture/design/guide-flows-transform/#robot-arm): Servo setup, controller control |
| [Encoder Mobile Robot](/guides/encmobile/) | [2](/architecture/design/guide-flows-transform/#encoder-mobile-robot): Enabling encoder driving, driving and showing the position |
| [smabo-ros](/guides/smabo-ros/) | [1](/architecture/design/guide-flows-extension/#smabo-ros): Starting and converting data |
| [Navigation](/guides/nav/) | [4](/architecture/design/guide-flows-extension/#navigation): Enabling encoder driving and the LiDAR, starting Nav2, making a map (SLAM), navigation |
| [Motion Planning](/guides/plan/) | [4](/architecture/design/guide-flows-extension/#motion-planning): Servo setup, starting MoveIt, setting the goal pose and planning, running |
| [LLM](/guides/llm/) | [8](/architecture/design/guide-flows-basic/#llm): LLM setup and "Try it", talking by voice, talking in text (smabo-web), talking in text (extension), showing the camera, moving the robot, adding outside tools, using it from an outside LLM app (MCP) |

: List of diagrams {#tbl-d69}

## Pages

- [Basics (phone only)](/architecture/design/guide-flows-basic/)
- [Transform (phone + microcontroller)](/architecture/design/guide-flows-transform/)
- [Extensions (phone + microcontroller + PC/SBC)](/architecture/design/guide-flows-extension/)
