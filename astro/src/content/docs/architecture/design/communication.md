---
title: "How communication works"
description: "How the components connect, and where commands and data travel."
---

<div class="points">

**Summary**

- There is only one place to connect to: the server in the phone (`ws://<phone>:9090`). Every program connects to the same address and is treated the same way.
- Data goes over WebSocket, settings over REST (HTTP), and the camera video over WebRTC.

</div>

## Overall shape

@fig-c84 shows the overall shape.

![smabo-app on the phone is the server, and everyone connects to it. smabo-web and external programs (optional) use WebSocket, outside AI apps (optional) use HTTP /mcp, and smabo-mcu uses WebSocket. Settings from smabo-web go over HTTP and the server passes them to smabo-mcu. The LLM service (optional) is reached over HTTP](/images/design/overall.drawio.svg)

: Overall shape {#fig-c84}

smabo is **built around a server**: **smabo-app** on the phone doubles as the server, and the other components connect to it
as WebSocket clients. Each component only needs to know the server's (the phone's) address,
and they do not connect to each other directly (the server relays the settings REST too).

Which components each feature needs is in [Introduction](/architecture/design/#overall-structure).

smabo-ros is one example of an external program that connects to the server. The rules and safety mechanisms live in the server and the protocol,
so other programs connect the same way.

Devices other than the microcontroller can also become devices that move the robot, once they tell what they can move
([Shared information for joints and mobile robots](/architecture/design/robot-info/#how-it-works)).

## The communication rules

@tbl-n79 lists the communication rules.

| Item | Description |
|---|---|
| Protocol | RFC 6455 WebSocket, UTF-8 JSON (compatible with rosbridge v2.0), 1 message = 1 frame |
| Listening | smabo-app's server listens at **the single path `/`** on `:9090`. HTTP on the same port also serves smabo-web's screens and `/devices/…`, the speech recognition settings (`/speech/config`), what tools are allowed (`/tools/config`), LLM settings and conversation (`/llm/…`) and the MCP server (`/mcp`). It can be found as `smabo-app.local` over mDNS |
| Connecting | Connect → `advertise` the topics to send and `subscribe` to the topics to read → send `/hello` once → `publish` ([The connection flow](/architecture/design/connect/#the-connection-flow)) |
| Settings | The microcontroller (`:80`) and phone (`:8081`) each have a REST API. smabo-web sends to the server's `/devices/smabo-mcu/…` and `/devices/smabo-app/…`, and the server **relays** to the device |
| Authentication | None (meant for use on a trusted LAN). Any device on the same Wi-Fi can connect |
| Checking where connections come from | Browser pages are accepted only when opened inside the LAN (`Origin` is a LAN address or name). Pages from other sites, and connections whose `Host` is not a LAN name (DNS rebinding), get 403. This applies to all of WebSocket, REST and MCP, and to the REST and rosbridge of the microcontroller, phone and smabo-ros ([Security](/architecture/design/security/#assumptions-and-how-to-read-the-tables)) |

: The communication rules {#tbl-n79}

## Overall flow (sequence diagram)

@fig-n77 shows the overall flow (sequence diagram).

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app (server)
    participant web as smabo-web
    participant mcu as smabo-mcu

    Note over app,mcu: ⓪ Connecting (same for every client)
    mcu-&gt;&gt;app: Connect to ws://phone:9090
    app-&gt;&gt;mcu: /server/info {"protocol":8,…}
    mcu-&gt;&gt;app: advertise / subscribe
    mcu-&gt;&gt;app: publish /hello {"protocol":8,…}
    mcu-&gt;&gt;app: /joint_info, /mobile_robot_info, /sensor_info

    Note over app,mcu: ① Phone sensors (app → web)
    app-&gt;&gt;web: Deliver /imu/data, /gps/fix
    Note over app,web: Camera video over WebRTC (app → web, signaling on /webrtc/*)

    Note over app,mcu: ② Face and speech control (web → app)
    web-&gt;&gt;app: publish /robot_face/look_at (/robot_face/expression and /speech/say carry an id)
    Note over app: Shown on the face, read aloud
    app-&gt;&gt;web: /speech/say/result, /robot_face/expression/result (same id)

    Note over app,mcu: ③ Driving and servos (web → mcu)
    web-&gt;&gt;app: publish /cmd_vel, /joint_trajectory
    Note over app: Control check (commands from anyone but the holder are dropped; stops pass)
    app-&gt;&gt;mcu: Deliver /cmd_vel, /joint_trajectory

    Note over app,mcu: ④ Robot state (mcu → web)
    mcu-&gt;&gt;app: publish /odom, /joint_states, /scan
    app-&gt;&gt;web: Deliver /odom, /joint_states, /scan
</pre>

: Overall flow (sequence diagram) {#fig-n77}
