---
title: "LLM and MCP"
description: "How smabo talks with an LLM and moves the robot on the LLM's decisions."
---

<div class="points">

**Summary**

- The LLM decides only "what to do". Speed limits and stopping conditions are kept by the server and microcontroller.
- Tools that move the body, look through the camera or know the location cannot be used until allowed.
- Outside LLM apps can use the same tools over MCP.

</div>

## How it works

The parts for using an LLM are in the server (`llm/` in `smabo_server`). It is the same in the server inside the phone and in a server run with `dart run smabo_server` on a PC.
The LLM decides only "what to do"; how to move, speed limits and stopping conditions are held by the server and microcontroller (@fig-f41).

![Voice and text reach the conversation host (agent.dart), and outside AI apps reach the MCP server (mcp.dart). Both use smabo-app, the devices that move the robot and external programs through the tool layer (tools.dart). The conversation host talks to the LLM service over HTTP](/images/design/llm-structure.drawio.svg)

: How the LLM and MCP work {#fig-f41}

@tbl-d21 lists the parts and their roles.

| Part | File | Role |
|---|---|---|
| Tool layer | `tools.dart`, `schema.dart` | Every tool call goes through it. It checks that the tool exists, the arguments fit the shape, and it is allowed, then runs it and returns the result |
| Tools that move the body | `motion.dart` | Driving, turning, servos, the arm's tip, the gripper |
| Tools that read sensors | `senses.dart` | Image processing results, LiDAR distances, the phone's tilt, the GPS position |
| Conversation host | `agent.dart` | Passes what was said to the LLM, runs the tools the LLM chose, and reads the reply aloud |
| Calling the LLM | `llm_client.dart` | OpenAI-compatible and Claude (Messages API) |
| Receiver for `/llm/prompt` | `inbox.dart` | Reads the `id`, and does not handle the same request twice |
| Speech recognition (separate from the LLM) | `../speech_input.dart`, `stt.dart` | The setting for where speech is recognized (`/speech/config`), calling an external service's API, the `id` of requests to extensions |
| MCP server | `mcp.dart` | `/mcp` (Streamable HTTP). Shows the same tools to outside apps |
| What tools are allowed (separate from the LLM) | `permissions.dart` | `GET/POST /tools/config`. Applies to both the LLM and the MCP server |
| Settings and API | `llm_config.dart`, `llm_service.dart` | `GET/POST /llm/config`, `POST /llm/test`, `POST /llm/chat` |

: Parts and roles {#tbl-d21}

## Tools

There is only one MCP server. The server itself holds the following tools (@tbl-c58).

| Tool | What | When it can be used |
|---|---|---|
| `say`, `set_expression` | Speak, change the expression | While smabo-app is connected |
| `get_status` | Read the connections, parts, servo angles, tip position, odometry, cameras, sensor values, battery, part problems, and whether it is stopped | Always |
| `get_distances` | Read the distances in eight directions around it, and the range sensor values | LiDAR or range sensor data is coming in |
| `get_posture` | Read the phone's tilt and whether it is being moved | The IMU is on |
| `look` | Take a photo with the camera. With two or more cameras, pick one | `allow_camera` is allowed and the camera is on |
| `get_detections` | Read the image processing results | As above, and image processing is on too |
| `get_location` | Read the GPS position | `allow_location` is allowed and the GPS position is coming in |
| `move`, `turn` | Drive straight, turn in place | `allow_motion` is allowed and driving is on. `turn` only for bases that can turn in place |
| `move_sideways` | Move sideways without changing heading | As above, and `/mobile_robot_info` has `max_lateral` |
| `move_servo` | Move one servo (position-controlled joints only) | `allow_motion` is allowed and servos are on |
| `spin_joint` | Spin a velocity-controlled joint for a set number of seconds (up to 10) and stop | As above, and there is such a joint |
| `move_arm`, `move_arm_to`, `set_gripper` | Move the arm's tip from its current position, or to a position seen from the robot. Open and close the gripper | As above, and the arm's shape is known |
| `stop` | Stop at once | When the tools that move things can be used |

: Tools {#tbl-c58}

`allow_motion`, `allow_camera` and `allow_location` are all off by default ([What tools are allowed](#what-tools-are-allowed)). The conversation host reads replies aloud as they are, so `say` is not shown to the LLM.
While stopped with `/emergency_stop`, tools that move things are refused.
For details such as arguments, see "LLM and MCP" in smabo-app's README.

> **Connection state of the parts**: `get_status` judges the state of the LiDAR and encoders from the data reaching the server (`/scan` and the wheels in `/joint_states`).
> So it works even with devices that have no `GET /status`. The servo board is known only when there is `GET /status`.

## Conversation flow

@fig-k23 shows the conversation flow.

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app (face, voice)
    participant srv as Server (conversation host, tool layer)
    participant llm as LLM service
    participant dev as smabo-mcu

    app-&gt;&gt;srv: /speech_to_text "Go forward 30 centimeters"
    srv-&gt;&gt;llm: Conversation history and the list of tools
    llm--&gt;&gt;srv: move(distance_m: 0.3)
    Note over srv: Check permission, arguments and other operations
    srv-&gt;&gt;dev: /cmd_vel (every 50 ms, measuring distance with /odom)
    srv-&gt;&gt;dev: /cmd_vel (stop)
    srv-&gt;&gt;llm: Tool result
    llm--&gt;&gt;srv: Reply text
    srv-&gt;&gt;app: /speech/say
    Note over srv: /llm/response to smabo-web and external programs
</pre>

: Conversation flow {#fig-k23}

- **Speech recognition** is a part separate from the LLM, and its place is chosen in the phone's settings. Wherever it is recognized, what goes to the LLM is text ([Speech](/architecture/design/speech/#where-speech-is-recognized)).
- **To talk in text**, use smabo-web's LLM tab (`POST /llm/chat`) or `/llm/prompt` from an external program. It continues the same conversation as voice.
- **Preventing too many calls**: It answers up to 10 times a minute, with up to 3 waiting. The tool round trips per request also have a limit (`max_steps`, 5 by default).
- **Camera images** are taken only when the LLM calls `look` (and when the tip is moved with `photo`). The long side is shrunk to 768 px before passing it on, and nothing is saved.

## Rules for moving the body

Whatever the LLM asks, the server keeps the following rules (@tbl-c94).

| Item | Rule |
|---|---|
| Driving, turning | Up to 1 m and 360° at a time. Up to 0.15 m/s and 1.0 rad/s |
| Servos | Up to 60°/s and within the joint's range |
| The arm's tip | Up to 20 cm each forward/back, left/right and up/down at a time. Up to 10 cm/s. Places it cannot reach and moves into its own body are refused |
| Tools moving at once | Only one (including external programs' tools) |
| Distance and angle | Measured with `/odom`. Bases that cannot measure estimate from time, and the result says so |
| When it stops partway | "Stop" and the like (not through the LLM), operation from a browser, a command to the same motor from another program, turning the permission off, losing the connection to the device, wheels not turning, timeout |
| When the LLM is turned off | Motion started by the LLM (conversation host) is stopped. Motion started by an outside app through the MCP server continues. "Stop" works even with the LLM off |

: Rules for moving the body {#tbl-c94}

How obstacles are handled depends on the tool.

- `move` and `move_sideways` stop before obstacles in the direction of travel if there is a LiDAR or range sensor ([Range sensors and obstacles](/architecture/design/robot-info/#range-sensors-and-obstacles-range-sensor_info)). They do not go around them.
- `turn` stops if something is seen within 3 cm outside the circle the body's corners pass through.
- `move_arm` and `move_arm_to` do not look at obstacles.
- If the server itself stops, the microcontroller's dead man (`dc.cmd_timeout`) stops driving.

## What tools are allowed

The three permissions to move the body, look through the camera and know the location are chosen in "What the LLM and MCP are allowed" in smabo-web's Config tab. The server receives them on `GET/POST /tools/config` (`allow_motion`, `allow_camera`, `allow_location`).
They are checked in the tool layer, so they apply the same way to the conversation host's LLM and to outside apps using the MCP server. This setting is separate from turning the LLM on or off.

## Tools from external programs

External programs can register their own tools. What a tool definition (`smabo_interfaces/Tool`) contains is the same as an MCP tool definition (@fig-m71).

<pre class="mermaid">
sequenceDiagram
    participant ext as External program (e.g. smabo-ros)
    participant srv as Server (tool layer)
    participant llm as LLM (conversation host, outside apps)

    ext-&gt;&gt;srv: /tools/list (id, list of tool definitions)
    srv-&gt;&gt;ext: /tools/status (same id, names accepted, reasons refused)
    llm-&gt;&gt;srv: Call a tool
    srv-&gt;&gt;ext: /tools/call (id, name, args)
    alt Finished
        ext-&gt;&gt;srv: /tools/result (same id)
        srv--&gt;&gt;llm: Result
    else Stopped partway (stop, timeout, a person's operation)
        srv-&gt;&gt;ext: /tools/cancel (id, reason)
        Note over ext: Stop whatever it is moving at once
    end
    Note over ext,srv: On disconnecting, that program's tools disappear
</pre>

: Tools from external programs {#fig-m71}

The list's `id` can be left out. Then the result's `id` is empty too.

- Tools with `moves` set to `true` (`true` if not given) are treated as tools that move the body, usable only while `allow_motion` is on.
- A result can carry an image (`image_mime`, `image_data`, base64 up to 2 MB). The server passes it to the LLM and MCP only when `allow_camera` is on; otherwise it drops it and says so in the result.
- To write your own, you can use [the template](/architecture/design/external-programs/#example-2-adding-an-llm-tool).
- smabo-ros registers the following while Nav2 or MoveIt 2 is running: `where_am_i`, `remember_place`, `go_to_place`, `go_to_position`, `move_arm_to_pose`.

## Settings and API keys

The settings are changed in "LLM (conversation and MCP)" in smabo-web's Config tab, and the server receives them on `GET/POST /llm/config`.

API keys are handled as follows.

- **Saving**: On the phone, encrypted with Android's Keystore or iOS's Keychain. On a PC, in a file with permissions so only the owner can read it.
- **Reading**: The key itself is not returned; only whether it is set and its last 4 characters.

> The server has no authentication, so devices on the same Wi-Fi can change the LLM settings and use the MCP server. Pages from other sites cannot.
