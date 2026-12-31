---
title: "Standards"
description: "The standards and specifications smabo follows, and the main ones it does not (safety, security, web)."
---

<div class="points">

**Summary**

- Communication follows published specifications such as rosbridge v2.0, WebSocket, WebRTC and MCP.
- The names of data types, units and coordinates follow the ROS 2 standards (standard message types, REP-103, REP-105).
- smabo does not follow safety or security standards for now, and is not certified.

</div>

For each standard, this page says where smabo follows it and where it does not.

- **Follows**: built as the specification says. Where only part is used, the part used is given.
- **Partly**: only the ideas or names are used.
- **Does not follow**: not supported for now. Where there is no particular reason, it says "no particular reason".
- **Out of scope**: the standard covers a different kind of thing from smabo.

## Standards and specifications followed

### Communication

@tbl-c39 lists communication.

| Standard or specification | Status | Where it is used |
|---|---|---|
| [rosbridge v2.0 protocol](https://github.com/RobotWebTools/rosbridge_suite/blob/ros2/ROSBRIDGE_PROTOCOL.md) | Follows | The messages between the server and all components (`op` values such as `subscribe` and `publish`). [The communication rules](/architecture/design/communication/#the-communication-rules) |
| [WebSocket (RFC 6455)](https://www.rfc-editor.org/rfc/rfc6455) | Follows | The channel between the components and the server |
| [JSON (RFC 8259)](https://www.rfc-editor.org/rfc/rfc8259) | Follows | The form of messages and settings |
| HTTP (REST) | Follows | The devices' settings (`GET/POST /config` and so on) and the server's relay (`/devices/…`). [Config relay](/architecture/design/config-relay/) |
| [mDNS (RFC 6762)](https://www.rfc-editor.org/rfc/rfc6762) | Follows | Finding the phone by the name `smabo-app.local` |
| [WebRTC (W3C)](https://www.w3.org/TR/webrtc/) | Follows | The camera video. Only the signaling goes through the server |
| [Improv Wi-Fi](https://www.improv-wifi.com/) | Follows | Sending the Wi-Fi settings to the microcontroller over Bluetooth |

: Communication {#tbl-c39}

### Robots

@tbl-c77 lists robots.

| Standard or specification | Status | Where it is used |
|---|---|---|
| [ROS 2 standard message types (common_interfaces)](https://github.com/ros2/common_interfaces) | Follows | The `sensor_msgs`, `geometry_msgs`, `nav_msgs` and `trajectory_msgs` types, used as they are in JSON. [Topics and messages](/architecture/design/topics/) |
| [vision_msgs](https://github.com/ros-perception/vision_msgs) | Follows | The results of image processing (compatible with `Detection2DArray`) |
| [REP-103 (units and coordinates)](https://www.ros.org/reps/rep-0103.html) | Follows | m, rad, seconds. x forward, y left, z up |
| [REP-105 (coordinate frame names)](https://www.ros.org/reps/rep-0105.html) | Follows | The names `odom` and `base_link`, and the link `odom → base_link` |
| [ROS 2 action states (GoalStatus)](https://github.com/ros2/rcl_interfaces/blob/rolling/action_msgs/msg/GoalStatus.msg) | Partly | The names of `status` in commands with a result (accepted, succeeded, aborted, rejected). [Commands with a result](/architecture/design/routing/#commands-with-a-result) |

: Robots {#tbl-c77}

### LLM

@tbl-n30 lists the LLM.

| Standard or specification | Status | Where it is used |
|---|---|---|
| [Model Context Protocol (MCP)](https://modelcontextprotocol.io/specification/2025-06-18) | Partly | The MCP server for outside apps (`/mcp`). Versions 2025-06-18, 2025-03-26 and 2024-11-05. The server-to-client stream (`GET`) is not used |
| [JSON-RPC 2.0](https://www.jsonrpc.org/specification) | Follows | The messages inside MCP |
| [JSON Schema](https://json-schema.org/) | Partly | Checking tool arguments. Only `type`, `properties`, `required`, `enum`, `minimum` and `maximum` are used |
| OpenAI-compatible Chat Completions, Anthropic's Messages API | Follows | Calling the LLM. Not public standards but the shapes of each company's API. [LLM and MCP](/architecture/design/llm/) |

: LLM {#tbl-n30}

### This design document

@tbl-e45 lists the design document.

| Standard or guideline | Status | Where it is used |
|---|---|---|
| ISO/IEC/IEEE 42010, IEEE 1016 | Partly | The idea of splitting chapters by reader and concern. [How this document is made](/architecture/design/about-this-doc/) |
| ISO/IEC/IEEE 29119, IEEE 829 | Partly | The items of the testing policy. [Testing policy](/architecture/design/testing/) |
| [IPA Non-Functional Requirements Grade](https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ps6vr700000077he-att/000004622.pdf) | Partly | The order of the non-functional requirements. [Non-functional requirements](/architecture/design/non-functional/) |
| [OWASP list of attacks](https://owasp.org/www-community/attacks/) | Partly | The names of attacks. [Security](/architecture/design/security/) |

: This design document {#tbl-e45}

## Main standards not followed

### Robot and machine safety

@tbl-f55 lists robot and machine safety.

| Standard | What it covers | Status | Reason |
|---|---|---|---|
| ISO 12100 | How to carry out a machine risk assessment | Does not follow | No particular reason |
| ISO 13482 | Personal care robots (mobile robots working near people and so on) | Does not follow | No particular reason |
| ISO 10218-1, -2, ISO/TS 15066 | Industrial robots, collaborative robots | Out of scope | smabo is not an industrial robot |
| IEC 61508, ISO 13849 | Functional safety (how reliable the stopping mechanisms are) | Does not follow | No particular reason. There are stopping mechanisms (the microcontroller's dead man, STOP), but they have not been assessed by the standards' procedures |

: Robot and machine safety {#tbl-f55}

### Security

@tbl-j56 lists security.

| Standard | What it covers | Status | Reason |
|---|---|---|---|
| [ETSI EN 303 645](https://www.etsi.org/deliver/etsi_en/303600_303699/303645/) | Security of consumer IoT devices | Does not follow | It is meant for a trusted Wi-Fi network and has no authentication or encryption ([Security](/architecture/design/security/)) |
| [JC-STAR (IPA)](https://www.ipa.go.jp/security/jc-star/) | Japan's security conformity assessment for IoT products | Does not follow | As above. Not assessed either |
| [NIST IR 8259A](https://csrc.nist.gov/pubs/ir/8259/a/final) | Core security capabilities of IoT devices | Does not follow | As above |
| IEC 62443 | Security of control systems | Does not follow | No particular reason |
| [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) | Security checks for web apps | Does not follow | No particular reason. Only the names of attacks are used |
| TLS (`https`, `wss`) | Encrypting communication | Does not follow | It is meant for a trusted Wi-Fi network. Traffic to an LLM service is encrypted if its address in the settings is `https` |
| SROS 2 | Authentication and encryption for ROS 2 (DDS) | Does not follow | No particular reason |

: Security {#tbl-j56}

### Web

@tbl-f81 lists the web.

| Standard | What it covers | Status | Reason |
|---|---|---|---|
| [WCAG 2.2](https://www.w3.org/TR/WCAG22/) | Web accessibility | Does not follow | No particular reason. Not checked |

: Web {#tbl-f81}
