---
title: "Routing and control"
description: "The rules for whom the server delivers each topic to, and which commands it lets through."
---

<div class="points">

**Summary**

- Who receives what is decided by the receiving side subscribing. The server delivers to everyone who subscribed.
- Only one browser can drive. Stops get through from anyone.

</div>

## The server's routing

Who receives a topic is decided by the receiver. The server delivers each topic it gets to everyone who asked for it with `subscribe`. It does not send it back to the sender itself (`router.dart` in `smabo_server`) (@fig-j84).

<pre class="mermaid">
flowchart TD
    p["A topic arrives"] --&gt; a{"Is it one only&lt;br/&gt;the server sends?"}
    a -- "Yes" --&gt; x["Drop it"]
    a -- "No" --&gt; c{"A driving or servo command&lt;br/&gt;from a screen that drives?"}
    c -- "Yes" --&gt; o{"Does it have control?"}
    o -- "No" --&gt; x
    o -- "Yes" --&gt; d["Deliver to everyone who subscribed"]
    c -- "No" --&gt; d
</pre>

: Flow of the server's routing {#fig-j84}

- Commands such as `/cmd_vel` are delivered the same way, so any program can read commands sent by anyone (commands stopped by control do not arrive).
- The topics smabo's programs use are in [Topics and messages](/architecture/design/topics/#list). Other topics are delivered too.

This is the same idea as an MQTT broker delivering to those who subscribed.

The following are also used by the server itself besides being delivered (@tbl-c29).

| Topic | What the server does |
|---|---|
| `/hello` | Puts the name and version in `/server/clients` and checks the protocol number |
| `/joint_info`, `/mobile_robot_info`, `/sensor_info` | Combines each device's part into one and delivers it |
| A device's `/joint_states`, `/odom`, `/scan`, `/range` | Used by the LLM's tools to know how far things moved and where obstacles are. The wheels in `/joint_states` are also used in `get_status` to tell which wheels turned |
| `/speech/audio` | Adds an id and passes it to the program that does speech recognition ([Speech](/architecture/design/speech/)) |
| `/tools/list`, `/tools/result`, `/llm/prompt` | Received for the LLM and tools |

: What the server does with each topic {#tbl-c29}

### The robot's devices

The server treats a connection that sent any of `/joint_info`, `/mobile_robot_info` or `/sensor_info` as a robot device (`robot.dart`). The microcontroller and your own programs are treated the same.

These three are "announcements" in which a device tells about itself; they are the device's **specification sheet**. They are not used to decide whether commands or measured values get through.
The server and screens use them to calculate position, show the range things can move in, and work out where obstacles are (@fig-f37).

![Announcements are a specification sheet, not a permit. Driving with /cmd_vel, moving with /joint_trajectory and delivering /scan and /range values all work before they arrive. Once they arrive, each enables the following: /mobile_robot_info enables position calculation and LLM driving, /joint_info the Arm tab's sliders and LLM joint control, /sensor_info correct calculation of obstacle positions](/images/design/robot-parts.drawio.svg)

: What announcements enable {#fig-f37}

- Commands actually move things only when the feature is on on the device's side.
- For the LLM to move the body, "Move the robot" in smabo-web's settings must also be on.
- What the three contain is in [Shared information for joints and mobile robots](/architecture/design/robot-info/#how-it-works).

- The `/odom`, `/joint_states`, `/scan` and `/range` the server uses for calculations are only those sent by devices.
- When other programs send them, they are only delivered to those who subscribed.
- When a device disconnects, its information disappears.

@fig-n9 shows the difference announcements make.

![The driving device sent /mobile_robot_info, so the server also uses its /odom for the LLM's tools as it delivers it. /scan from your own program that announced nothing is only delivered as it is](/images/design/robot-data.drawio.svg)

: The difference announcements make {#fig-n9}

### With more than one device

Driving (`/cmd_vel`) and servo (`/joint_trajectory`) commands reach every connected device. Each device ignores commands that do not concern it (joints it does not have and so on).

## Your own programs

They can connect to the same address as smabo's programs and use the same topics. Topics of their own get through too, so your own programs can also talk to each other.
How to write them, and the template, are in [Writing external programs](/architecture/design/external-programs/).

Every program has the following rules (@tbl-m90).

| Topic | Rule |
|---|---|
| `/server/info`, `/server/clients`, `/tools/call`, `/tools/cancel`, `/tools/status`, `/llm/response`, `/camera/snapshot` | Only the server sends them. Dropped if anyone else sends them |
| `/hello`, `/tools/list`, `/tools/result`, `/llm/prompt`, `/camera/snapshot/result` | Only the server receives them. Subscribing does not deliver them |
| Those chosen as "do not send out" in the phone's settings (for example `/speech_to_text`) | Reach only the screens that sent control `join` |

: Your own programs {#tbl-m90}

## Control (only one browser can drive at a time)

Several smabo-web instances (tabs, people) can watch the robot at once. But driving (`/cmd_vel`) and the arm
(`/joint_trajectory`) can be sent only by **the one browser that has control** at that moment.
This rule is in `control.dart` in `smabo_server`. It keeps two joysticks from canceling out each other's commands.

- It applies to screens that sent control `join`. smabo-web sends it each time it connects.
- If nobody has control, the first browser to send a driving or arm command gets control right away.
- While someone has it, other browsers' commands are dropped. Other browsers show "(name) is driving" and a "Take control" button (`{"op":"control","action":"claim"}`), and pressing it moves control at once.
- A stop (`/cmd_vel` with speed 0) gets through from anyone (it does not take control).
- Control is given up by `{"op":"control","action":"release"}`, closing the tab, or the connection dropping.
- When control moves (including when it is given up), the server stops the robot (`/cmd_vel` with speed 0) and tells every screen that sent `join` who has it now (a `control` notice).

Control is a rule among the screens that sent `join`. There is no priority between screens and programs that did not send `join`.

If both send at once, both commands reach the device. Users have to take care, for example by not moving it by hand during navigation.

The LLM's tools stop on a person's operation. If a driving or servo command (including a stop) comes from a browser while a tool that moves the body ([LLM and MCP](/architecture/design/llm/#how-it-works)) is running, that tool is stopped (@fig-g93).

![The screen that sends a driving or arm command while nobody has control becomes the driver. When another screen takes control or it is given up, the robot is stopped before control moves. Commands from screens that are not driving are dropped, but stops get through](/images/design/control-right.drawio.svg)

: Control (only one browser can drive at a time) {#fig-g93}

## Commands with a result

`/speech/say` (speaking) and `/robot_face/expression` (expression) are commands sent with an id (`commands` in protocol.json).

- The receiver (smabo-app) returns a `CommandResult` (`id`, `status`, `reason`) on the result topic with the same id.
- status follows ROS 2 actions: accepted, succeeded, aborted, rejected.
- Commands without an id are not accepted.

@tbl-f89 lists the commands with a result.

| Command | Fields sent | Result | Example results |
|---|---|---|---|
| `/speech/say` | `id`, `text` | `/speech/say/result` | accepted (started speaking) → succeeded (finished speaking). aborted (preempted) if stopped by another utterance, rejected (tts_off) if TTS is off, rejected (repeated) for repeating the same sentence, rejected (empty) if empty |
| `/robot_face/expression` | `id`, `name` | `/robot_face/expression/result` | succeeded. rejected (unknown_name) for an unknown name, rejected (empty) if empty |

: Commands with a result {#tbl-f89}

Results reach everyone who subscribed. smabo-ros's `server_bridge` turns them into ROS 2 actions (`/smabo/say`, `/smabo/set_expression`).
