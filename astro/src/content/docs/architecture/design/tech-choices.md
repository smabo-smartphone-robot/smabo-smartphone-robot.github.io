---
title: "Technology choices"
description: "The technologies chosen, and why."
---

<div class="points">

**Summary**

- The server lives in the phone, built as a Dart package that does not depend on Flutter.
- Components connect with WebSocket JSON compatible with rosbridge v2.0.
- Where the reason is not settled yet, it says "undecided".

</div>

These are the technologies chosen, and why.

- Where the reason is not settled yet, it says "undecided".
- The undecided ones are also listed in [Choices without a recorded reason](/architecture/design/decisions/#without-a-recorded-reason).

@tbl-f22 lists the technology choices.

| Decision | Chosen | Reason |
|---|---|---|
| Where the server lives | Inside the phone (smabo-app) | It works with just a phone and a microcontroller, without a PC ([Design principles](/architecture/design/principles/)) |
| How the server is built | A Dart package with no Flutter dependency (`smabo_server`) | The same code runs inside the phone and with `dart run smabo_server` on a PC |
| Communication between components | WebSocket JSON compatible with rosbridge v2.0 | ROS 2 types and names can be used as they are, and smabo-ros can talk in rosbridge's form |
| Reading and writing settings | Each device's REST API (HTTP) | Chosen for reliable delivery, but it is not a strong reason and is being reviewed (it may become WebSocket). For now, each device keeps its own settings and the server only relays |
| Video | WebRTC (straight from the phone to the browser) | Only video does not go through the server |
| Phone app | Flutter | Android and iOS from one codebase |
| Control screens | React and TypeScript (Vite) | Undecided. Note that smabo-app takes in the zip and serves it, so opening the phone's address in a browser is all it takes |
| Microcontroller program | MicroPython | Can be fixed on the spot after flashing, without a build. Tests imitate `machine` and run in Python on a PC |
| Navigation and motion planning | Nav2 and MoveIt 2 on ROS 2 Jazzy (Docker) | Jazzy is a long-term support release. Docker runs the same thing on Mac and Windows. It can be added as an external program, separate from smabo itself |
| Simulator | Python (MuJoCo optional) | Undecided. Note that it stands in for the microcontroller and phone with the same topics and REST API as the real microcontroller |
| Topics and types | `protocol.json` as the single source, with copies generated in each repository | CI can catch mismatches between components |
| Database | None | Settings are saved in each device's files and the app's settings |

: Technology choices {#tbl-f22}
