---
title: "The connection flow"
description: "The flow from a component connecting to the server until data starts flowing, and the naming rules."
---

<div class="points">

**Summary**

- The server does not choose who connects, but there are rules for names, topics and the shape of messages.

</div>

## The connection flow

Every program connects to the same address, `ws://<phone>:9090`. The server does not tell whether what connected is one of smabo's programs or your own.
Instead, every program follows the same rules ([What is fixed and what is free](#what-is-fixed-and-what-is-free)).

1. `advertise` the topics to send and `subscribe` to the topics to read. Only subscribed topics arrive.
2. Publish `/hello` once: `{"client": name, "version": x.y.z, "protocol": N, "http_port": P}`. `http_port` is the port of the settings REST API; leave it out if there is none.
3. The server sends `/server/info` right after connecting. If the protocol numbers differ, both the server and the client warn.
4. Robot devices tell what they can move with `/joint_info`, `/mobile_robot_info` and `/sensor_info` ([The robot's devices](/architecture/design/routing/#the-robots-devices)).
5. Screens a person drives from send `{"op":"control","action":"join"}` ([Control](/architecture/design/routing/#control-only-one-browser-can-drive-at-a-time)).

The server sends a WebSocket ping every 5 seconds, so even a microcontroller whose power was cut is detected as disconnected in about 10 seconds (@fig-j17).

<pre class="mermaid">
sequenceDiagram
    participant c as Connecting program
    participant srv as Server (smabo-app)

    c-&gt;&gt;srv: Connect to ws://phone:9090
    srv-&gt;&gt;c: /server/info (the server's protocol number and version)
    c-&gt;&gt;srv: advertise / subscribe
    c-&gt;&gt;srv: /hello (name, version, protocol number)
    Note over srv: Warn if the number differs
    opt Robot devices
        c-&gt;&gt;srv: /joint_info, /mobile_robot_info, /sensor_info
    end
    opt Screens a person drives from
        c-&gt;&gt;srv: control join
    end
</pre>

: The connection flow {#fig-j17}

### Example: connecting the microcontroller

The example is smabo with both hands (two servos), wheels with encoders, and a LiDAR.
The phone (server) and smabo-web are assumed to be connected already.

Everything flows through the one WebSocket opened at first. Names like `/odom` are not URL paths but names written inside the messages.
Each message tells about only one topic, and what it wants is written in `op` (@tbl-n81).

| `op` | Meaning | How often |
|---|---|---|
| `advertise` | It will send this topic from now on (an announcement) | Once per topic on connecting |
| `subscribe` | It wants to receive this topic (a subscription) | Once per topic on connecting |
| `publish` | Send data on this topic | Each time it sends |

: Kinds of op {#tbl-n81}

"Send" and "receive" are seen from the microcontroller. The server delivers only to those who `subscribe` (@tbl-m66).

| Topic | Microcontroller registers | Flow |
|---|---|---|
| `/joint_states` (joint angles) | `advertise` | Microcontroller → server → smabo-app, which subscribed |
| `/scan` (distances around it) | `advertise` | Microcontroller → server → smabo-web, which subscribed |
| `/cmd_vel` (driving commands) | `subscribe` | smabo-web → server → the microcontroller, which subscribed |

: Topics the microcontroller registers {#tbl-m66}

#### Overall flow

"Server" is what runs inside smabo-app, and "smabo-app" is the face and sensor part. Both are inside the same phone (@fig-k89).

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-mcu
    participant srv as Server
    participant app as smabo-app
    participant web as smabo-web

    Note over esp,web: ① Connect
    esp-&gt;&gt;srv: Connect to ws://phone:9090
    srv-&gt;&gt;esp: Accept the connection
    srv-&gt;&gt;esp: /server/info&lt;br/&gt;(protocol number 8)
    Note over esp,web: ② Announce the topics to send (advertise, 13 messages)
    esp-&gt;&gt;srv: advertise /config
    esp-&gt;&gt;srv: advertise /joint_info
    esp-&gt;&gt;srv: advertise /mobile_robot_info
    esp-&gt;&gt;srv: advertise /sensor_info
    esp-&gt;&gt;srv: advertise /odom
    esp-&gt;&gt;srv: advertise /joint_states
    esp-&gt;&gt;srv: advertise /scan
    esp-&gt;&gt;srv: advertise /range
    esp-&gt;&gt;srv: advertise /sensor_values
    esp-&gt;&gt;srv: advertise /battery_state
    esp-&gt;&gt;srv: advertise /diagnostics
    esp-&gt;&gt;srv: advertise /pong
    esp-&gt;&gt;srv: advertise /hello
    Note over esp,web: ③ Subscribe to the topics to receive (subscribe, 6 messages)
    esp-&gt;&gt;srv: subscribe /cmd_vel
    esp-&gt;&gt;srv: subscribe /joint_trajectory
    esp-&gt;&gt;srv: subscribe /ping
    esp-&gt;&gt;srv: subscribe /server/info
    esp-&gt;&gt;srv: subscribe /emergency_stop
    esp-&gt;&gt;srv: subscribe /joint_command
    Note over esp,web: ④ Introduce itself and tell about itself (publish, 5 messages)
    esp-&gt;&gt;srv: /hello&lt;br/&gt;(smabo-mcu, 8, port 80)
    Note over srv: Check the number matches
    esp-&gt;&gt;srv: /joint_info&lt;br/&gt;(left_hand, right_hand)
    Note over srv: Treat it as a robot device
    srv-&gt;&gt;app: /joint_info
    srv-&gt;&gt;web: /joint_info
    esp-&gt;&gt;srv: /mobile_robot_info&lt;br/&gt;(wheel spacing 0.13 m and so on)
    srv-&gt;&gt;web: /mobile_robot_info
    esp-&gt;&gt;srv: /sensor_info&lt;br/&gt;(laser position and direction)
    Note over srv: Used for obstacle calculations
    esp-&gt;&gt;srv: /config&lt;br/&gt;(settings, without Wi-Fi)
    srv-&gt;&gt;web: /config
    srv-&gt;&gt;app: /server/clients&lt;br/&gt;(a microcontroller was added)
    srv-&gt;&gt;web: /server/clients&lt;br/&gt;(a microcontroller was added)
    Note over esp,web: ⑤ Keep sending measured values
    loop 20 times a second
    Note over esp: Integrate the wheel rotation into a position
    esp-&gt;&gt;srv: /odom (position and heading)
    srv-&gt;&gt;web: /odom
    esp-&gt;&gt;srv: /joint_states&lt;br/&gt;(wheel angles and speeds)
    srv-&gt;&gt;web: /joint_states
    end
    loop 20 times a second
    esp-&gt;&gt;srv: /joint_states&lt;br/&gt;(joint angles)
    srv-&gt;&gt;app: /joint_states
    end
    loop Each LiDAR turn
    esp-&gt;&gt;srv: /scan&lt;br/&gt;(distances around it)
    srv-&gt;&gt;web: /scan
    end
    opt When the connection check is pressed on the screen
    web-&gt;&gt;srv: /ping
    srv-&gt;&gt;esp: /ping
    esp-&gt;&gt;srv: /pong
    srv-&gt;&gt;web: /pong
    end
    Note over esp,web: ⑥ Drive (push the joystick forward)
    web-&gt;&gt;srv: /cmd_vel (forward 0.1 m/s)
    Note over srv: Nobody has control, so give it
    srv-&gt;&gt;web: control notice (you are driving)
    srv-&gt;&gt;esp: /cmd_vel (forward 0.1 m/s)
    loop Every 0.08 s while pushed
    web-&gt;&gt;srv: /cmd_vel (forward 0.1 m/s)
    srv-&gt;&gt;esp: /cmd_vel (forward 0.1 m/s)
    Note over esp: Turn the wheels
    esp-&gt;&gt;srv: /odom&lt;br/&gt;(moving forward 0.005 m at a time)
    srv-&gt;&gt;web: /odom
    esp-&gt;&gt;srv: /joint_states&lt;br/&gt;(wheel speed 3.3 rad/s)
    srv-&gt;&gt;web: /joint_states
    end
    Note over esp,web: ⑦ Stop (let go of the joystick)
    web-&gt;&gt;srv: /cmd_vel (speed 0)
    srv-&gt;&gt;esp: /cmd_vel (speed 0)
    Note over esp: Stop&lt;br/&gt;(it also stops if commands&lt;br/&gt;stop for&lt;br/&gt;dc.cmd_timeout)
    Note over esp,web: ⑧ Cut the microcontroller's power
    Note over srv: No reply to the ping&lt;br/&gt;every 5 s; treated as&lt;br/&gt;disconnected in about 10 s
    Note over srv: Forget its announcements,&lt;br/&gt;subscriptions and&lt;br/&gt;device information
    srv-&gt;&gt;app: /server/clients&lt;br/&gt;(the microcontroller is gone)
    srv-&gt;&gt;web: /server/clients&lt;br/&gt;(the microcontroller is gone)
</pre>

: Overall flow {#fig-k89}

- In ① to ④ the microcontroller sends 24 messages in all. When Wi-Fi drops and it reconnects, it sends again from ①.
- `/range` is only announced; no values are sent unless a range sensor is added.
- Nobody subscribes to `/sensor_info`, so it is not delivered. Only the server uses it.
- The server delivering and the microcontroller sending happen at the same time, so the order in ④ shifts a little.
- Though left out of the diagram, `/server/clients` also arrives when a device sends a new topic for the first time.

#### What the messages contain

**① `/server/info` from the server**

```json
{"op": "publish", "topic": "/server/info",
 "msg": {"protocol": 8, "server": "smabo-server",
         "version": "0.4.0", "in_app": true}}
```

`protocol` is the same as its own (8), so it carries on. If it differs, it warns.
The server sends this right after connecting, but the microcontroller starts subscribing without waiting, so the order of arrival shifts.

**②③ Announcements and subscriptions**

Each pair of braces is one message. Four of the 19 are shown.

```json
{"op": "advertise", "topic": "/odom",
 "type": "nav_msgs/msg/Odometry"}
{"op": "advertise", "topic": "/joint_states",
 "type": "sensor_msgs/msg/JointState"}
{"op": "subscribe", "topic": "/cmd_vel",
 "type": "geometry_msgs/msg/Twist"}
{"op": "subscribe", "topic": "/joint_trajectory",
 "type": "trajectory_msgs/msg/JointTrajectory"}
```

All of them are as follows (@tbl-g78).

| Kind | Topics |
|---|---|
| Announcements (`advertise`, 13 messages) | `/hello`, `/joint_info`, `/mobile_robot_info`, `/sensor_info` (about itself), `/odom`, `/joint_states`, `/scan`, `/range`, `/sensor_values` (measured values), `/battery_state`, `/diagnostics` (battery and part status), `/config` (settings), `/pong` (response check) |
| Subscriptions (`subscribe`, 6 messages) | `/cmd_vel` (driving), `/joint_trajectory` (servos), `/joint_command` (velocity-controlled servos), `/emergency_stop` (stopping), `/ping` (response check), `/server/info` |

: Messages sent on connecting {#tbl-g78}

**④ Introducing itself (`/hello`)**

```json
{"op": "publish", "topic": "/hello",
 "msg": {"client": "smabo-mcu", "version": "0.3.0",
         "protocol": 8, "http_port": 80}}
```

`http_port` 80 means "to change my settings, send them to my REST API on port 80".
Other programs introduce themselves as follows (@tbl-n62).

| Program | What `/hello` contains |
|---|---|
| smabo-app | `{"client": "smabo-app", "version": "0.10.0", "protocol": 8, "http_port": 8081}` |
| smabo-web | `{"client": "smabo-web", "version": "0.10.0", "protocol": 8}` (it has no REST API, so no `http_port`) |

: What /hello contains for each program {#tbl-n62}

**④ Telling what it can move**

```json
{"op": "publish", "topic": "/joint_info",
 "msg": {"enabled": true, "joints": [
   {"name": "left_hand", "type": "revolute", "min": -1.5708, "max": 1.5708,
    "enabled": true, "reads_position": false, "has_home": true, "home": 0.0},
   {"name": "right_hand", "type": "revolute", "min": -1.5708, "max": 1.5708,
    "enabled": true, "reads_position": false, "has_home": true, "home": 0.0}]}}
{"op": "publish", "topic": "/mobile_robot_info",
 "msg": {"enabled": true, "measured": true,
         "max_linear": 0.3, "max_angular": 1.5,
         "wheel_separation": 0.13, "wheel_radius": 0.03,
         "wheel_joints": ["left_wheel_joint", "right_wheel_joint"],
         "odom_frame": "odom", "base_frame": "base_link"}}
{"op": "publish", "topic": "/sensor_info",
 "msg": {"sensors": [{"name": "laser", "x": 0.0, "y": 0.0, "yaw": 0.0}]}}
```

Angles are in rad, lengths in m, and speeds in m/s and rad/s (angles are rounded for readability, and `covariance` is left out).
Next, it sends its settings (without Wi-Fi) on `/config`.

By now, the server treats the microcontroller as a robot device and puts it in the list of what is connected (`/server/clients`).

```json
{"name": "smabo-mcu", "version": "0.3.0", "protocol": 8,
 "addr": "192.0.2.10", "http_port": 80,
 "since": 1797873675, "robot": true,
 "publishes": ["/config", "/hello", "/joint_info",
               "/mobile_robot_info", "/sensor_info"],
 "reads": ["/cmd_vel", "/joint_trajectory", "/ping", "/server/info",
           "/emergency_stop", "/joint_command"]}
```

`publishes` are the topics actually sent, not those announced.

**⑥ Commands and measured values**

```json
{"op": "publish", "topic": "/cmd_vel",
 "msg": {"linear": {"x": 0.1, "y": 0, "z": 0},
         "angular": {"x": 0, "y": 0, "z": 0}}}
{"op": "publish", "topic": "/joint_states",
 "msg": {"header": {"stamp": {"sec": 1234, "nanosec": 50000000}, "frame_id": ""},
         "name": ["left_wheel_joint", "right_wheel_joint"],
         "position": [12.6, 13.1], "velocity": [3.3, 3.3]}}
```

The senders and receivers of each topic, and what the fields mean, are in [Topics and messages](/architecture/design/topics/).

### What is fixed and what is free

The server does not restrict who connects. But **not just anything goes**.

Names are a promise between sender and receiver. What matters is not which name is used but that both sides use the same name and the same shape.
The names smabo uses are already agreed promises, so follow them (@tbl-j80).

| Item | Rule | If not followed |
|---|---|---|
| Where to connect | `ws://<phone>:9090` | It does not connect |
| Shape of messages | JSON with `op`, `topic`, `msg` | The server drops it |
| smabo's topics | Match the names, types and units in [Topics and messages](/architecture/design/topics/) | The other side cannot read it. It may also behave differently |
| Protocol number | The same number as the server | A warning appears. There is no guarantee it works |
| Names | Follow [the naming rules](#naming-rules) | Settings reach another device, or the settings screen cannot be used |

: What is fixed and what is free {#tbl-j80}

What you may decide freely are the names of your own programs and topics of your own used between your programs. For both, avoid the names smabo uses.

These rules are promises to prevent mistakes. The server does not enforce them, so malicious operation cannot be prevented. Use it within a trusted Wi-Fi network ([Security](/architecture/design/security/)).

### Naming rules

The name in `/hello` is **a marker for choosing where settings go**. No registration is needed, but keep the following rules.

1. **Do not use smabo's names in other programs.** These are the four `smabo-app`, `smabo-web`, `smabo-mcu` and `smabo-ros-bridge`.
2. **A device that stands in for the microcontroller calls itself `smabo-mcu`.** smabo-web's settings screen looks for a peer with this name. Make the settings REST API the same shape as the microcontroller's too. If you do not use the settings screen, another name is fine.
3. **Do not share a name among things that have a settings REST API.** If they share one, settings go to the last one to connect. smabo-web has no REST API, so any number can be open.
4. **Do not change the name.** If it changes at every startup, it cannot be used as a destination.
5. **Use lowercase letters, digits and hyphens** (for example `my-robot-arm`), because it goes into the URL `/devices/<name>/…`.

The server does not check whether these are kept. It connects even if they are not, but the destination of settings becomes undecided.

Names are used in only three places. Sending and receiving topics, driving and servos, and being treated as a robot device do not change with the name (@tbl-h28).

| Where it is used | Description |
|---|---|
| Display | Shown under "Connection" in smabo-web and in the server's log. Without `/hello`, the IP address is shown |
| Config relay destination | `/devices/<name>/…` reaches the REST API of the program with that name ([Config relay](/architecture/design/config-relay/#config-relay)) |
| Protocol number warning | Shows the name of the program whose number differs |

: Naming rules {#tbl-h28}

The server delivers the list of what is connected on `/server/clients` (fields in [/server/clients](/architecture/design/topics/#serverclients)).
