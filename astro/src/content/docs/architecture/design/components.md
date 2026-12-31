---
title: "Component roles"
description: "The components that make up smabo, and the role, implementation and server connection of each."
---

## List of components

@tbl-h40 lists the components.

| Component | Role | Implementation | Connection to the server |
|---|---|---|---|
| smabo-app | The **server**, smabo's "face (eyes)", phone sensors (IMU / GPS / camera), speech recognition and speaking, image processing, odometry integration, LLM conversation and the MCP server, serving smabo-web | Flutter (smartphone). The server is the pure Dart package `smabo_server` | **Server** (`ws://<phone>:9090`). The app itself also connects as a client. Settings REST on `:8081` |
| smabo-web | Control UI, telemetry display, settings | React / TypeScript (browser) | WS client + the server's HTTP API (`/devices/…`, `/llm/…`). What is connected is shown from the list the server sends |
| smabo-mcu | Actuator control, reading sensors | MicroPython (microcontroller) | WS client + settings REST (`:80`) |
| smabo-ros | Bridge to ROS 2 (Nav2 / MoveIt 2). Optional | ROS 2 Jazzy (Docker, PC) | WS client (`smabo_ros_bridge`). Also opens its own screen (Navigation / Motion Plan, `:9091`) and a rosbridge for that screen (`:9090`) |
| smabo-sim | A simulator that stands in for the microcontroller and phone without the robot | Python | Same as the microcontroller and phone (WS client + REST) |
| smabo-protocol | The source of truth for the topic table and message types | JSON + generator script | ― (generates copies in each repository) |

: List of components {#tbl-h40}

## smabo-protocol

smabo-protocol holds three things:

- `protocol.json`: the source of truth for the topic table ([Topics and messages](/architecture/design/topics/#source-of-truth))
- `messages.json`: what the types contain
- `gen.py`: makes the copies for each repository

To add a topic:

1. Edit `protocol.json` (and `messages.json` for a new type).
2. Run `gen.py`.
3. Put the generated copies into each repository.

@fig-c87 shows smabo-protocol.

![From protocol.json and messages.json, gen.py makes the copies for smabo-ros, smabo-sim, smabo-mcu, smabo-web and smabo-app. If a copy is out of date, that repository's CI fails](/images/design/protocol-gen.drawio.svg)

: smabo-protocol {#fig-c87}

## Pages for each component

- smabo-app: [smabo-app](/architecture/design/app/)
- smabo-web: [smabo-web](/architecture/design/web/)
- smabo-sim: [smabo-sim](/architecture/design/sim/)
- smabo-mcu: [The microcontroller's structure](/architecture/design/mcu/)
- smabo-ros: [smabo-ros](/architecture/design/smabo-ros/)
- smabo-extension-template: [Writing external programs](/architecture/design/external-programs/#template)
