---
title: "Deployment"
description: "Which program runs on which device and port."
---

<div class="points">

**Summary**

- You need three things: a phone, a microcontroller and a browser, all on the same Wi-Fi.
- A PC is needed only for navigation and motion planning (smabo-ros) or the simulator.
- The one address to remember is `http://smabo-app.local:9090/`.

</div>

## Overall layout

Dashed boxes are added only when used (@fig-e61).

![On the same Wi-Fi: smabo-app on the phone (server 9090, phone settings 8081) and smabo-mcu on the robot (settings 80). smabo-web in a browser and smabo-ros on a PC (optional; rosbridge 9090, control screen 9091). The LLM service (optional) is in the cloud or on a PC](/images/design/deployment.drawio.svg)

: Overall layout {#fig-e61}

## What each use needs

@tbl-j2 lists what each use needs.

| Use | Phone | Microcontroller | PC |
|---|---|---|---|
| Face, sensors, image processing, voice | smabo-app | ― | ― |
| Driving, arm, neck, hand | smabo-app | smabo-mcu | ― |
| Talking with the LLM | smabo-app | ― | Only for a local LLM |
| Navigation, motion planning | smabo-app | smabo-mcu | smabo-ros |
| Trying it without the robot | ― | ― | The server (`dart run smabo_server`) and smabo-sim |

: What each use needs {#tbl-j2}

For operation and settings, every use goes through a browser (smabo-web).

## Ports

@tbl-k81 lists the ports.

| Runs on | Port | What | Connected from |
|---|---|---|---|
| Phone (smabo-app) | 9090 | The server. WebSocket, smabo-web's screens, config relay (`/devices/…`), LLM settings (`/llm/…`), MCP (`/mcp`) | All components |
| Phone (smabo-app) | 8081 | REST API for the phone's settings and expressions | The server (smabo-web reaches it through the relay) |
| Phone (smabo-app) | 5353 (UDP) | mDNS answering queries for the name (`smabo-app.local`) | Microcontroller, browser |
| Microcontroller | 80 | REST API for settings and modes | The server (smabo-web reaches it through the relay) |
| PC (smabo-ros) | 9090 | rosbridge | smabo-ros's control screen |
| PC (smabo-ros) | 9091 | smabo-ros's control screen | Browser |
| PC (smabo-sim) | 80 (8080 when 80 is not available) | REST API standing in for the microcontroller | The server |
| PC (smabo-sim) | 8081 | REST API standing in for the phone | The server |
| PC (smabo-sim) | 8090 | The simulator's view | Browser |

: Ports {#tbl-k81}

- The microcontroller and smabo-ros connect to the server themselves. Setting just the server's address is enough.
- The camera video (WebRTC) uses a free port each time it connects.
- Running both the server (`dart run smabo_server`) and smabo-ros on one PC makes `9090` clash. Give the server another number with `--port`.

## Names

@tbl-h44 lists the names.

| Name | Points to | Set by |
|---|---|---|
| `smabo-app.local` | The phone (server) | smabo-app answers over mDNS |
| `smabo-mcu` | The microcontroller's host name | `wifi.hostname` in the microcontroller's settings |

: Names {#tbl-h44}

## Containers on the PC

smabo-ros runs in three ROS 2 Jazzy containers (`docker-compose.yml`) (@tbl-d34).

| Container | What | Needed for |
|---|---|---|
| `core` | Bridge to the server, rosbridge, control screen | Always |
| `nav` | Nav2, map making and localization | Navigation |
| `plan` | MoveIt 2 | Motion planning |

: Containers on the PC {#tbl-d34}

All three use the PC's network directly (host network) and talk over ROS 2 with the same `ROS_DOMAIN_ID`.

## Where data is kept

There is no database; each place keeps its data in files and the like (@tbl-c47).

| Data | Kept in |
|---|---|
| Phone settings, expressions | Inside smabo-app on the phone |
| LLM API keys | The phone's Keystore (Android) or Keychain (iOS) |
| Microcontroller settings (Wi-Fi, pins, joints and so on) | The microcontroller's `config.json` |
| Screen layout, connection target and so on | The browser's localStorage |
| Maps | `~/smabo-maps` on the PC |
| Added robot models | `~/smabo-robot` on the PC |

: Where data is kept {#tbl-c47}

When the server runs on a PC, the LLM settings are saved in the file given with `--llm-config`.

## When something stops

@tbl-e21 lists what happens when something stops.

| What stopped | What happens |
|---|---|
| The phone (app closed or asleep) | All communication stops. The microcontroller stops the wheels after [`dc.cmd_timeout`](/architecture/design/mcu-config/) and reconnects every 3 seconds |
| The microcontroller | Driving, the arm and LiDAR cannot be used. Face, voice, image processing and talking with the LLM still work |
| smabo-web closed | That screen loses control. The rest keeps working |
| smabo-ros | Navigation and motion planning cannot be used. The rest keeps working |
| The LLM service | No conversation. Speech recognition and manual operation still work |

: When something stops {#tbl-e21}

Every component reconnects automatically when the other side comes back.

What it cannot do, and what has not been checked yet, is in [Limits and open issues](/architecture/design/limits/).
