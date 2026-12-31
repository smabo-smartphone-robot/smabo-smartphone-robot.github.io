---
title: "System startup"
description: "The order in which each component starts, and the processes running once it has started."
---

<div class="points">

**Summary**

- Start smabo-app first. The server starts inside it.
- The microcontroller and smabo-ros keep reconnecting by themselves until they find the server, so the startup order does not matter.
- smabo-ros is three containers. core runs as soon as it starts, and navigation and motion planning run only when started from the screen.

</div>

What runs on which port of which device is in [Deployment](/architecture/design/deployment/), and the user's steps are in [Startup Procedure](/guides/startup/).

## Overall startup flow

@fig-j40 shows the overall startup flow.

<pre class="mermaid">
sequenceDiagram
    autonumber
    participant app as smabo-app (phone)
    participant esp as smabo-mcu
    participant web as Browser
    participant ros as smabo-ros (PC, optional)
    Note over app: Start the app
    app-&gt;&gt;app: Read settings → start the server (:9090, mDNS) → phone settings API (:8081)
    Note over esp: Power on
    esp-&gt;&gt;esp: Read settings → Wi-Fi → servo driver
    loop Every 3 s until connected
        esp-&gt;&gt;app: Connect over WebSocket
    end
    esp-&gt;&gt;app: Topics to send and read, /hello, joint, driving and sensor information
    web-&gt;&gt;app: Open http://smabo-app.local:9090/ (receive the screens)
    web-&gt;&gt;app: Connect over WebSocket, /hello
    Note over ros: docker compose up
    loop Every 2 s until connected
        ros-&gt;&gt;app: server_bridge connects over WebSocket
    end
    ros-&gt;&gt;app: /hello
</pre>

: Overall startup flow {#fig-j40}

Even if the microcontroller is powered on before the server starts, it tries every 3 seconds until it connects. smabo-ros's `server_bridge` also tries every 2 seconds.

## smabo-app

The app starts in landscape, keeps the screen on, and then prepares in the following order (`AppState.init`) (@tbl-h94).

| Order | What it does |
|---|---|
| 1 | Read the saved settings |
| 2 | Prepare reading aloud (TTS) and image processing |
| 3 | Start the server (`smabo_server`). Serves WebSocket and smabo-web's screens on `:9090` and announces the name `smabo-app.local` |
| 4 | Prepare speech recognition and decide where recognized text goes |
| 5 | The app itself connects to the server |
| 6 | Start the phone settings API (`:8081`) |
| 7 | Prepare the voice, and start sending the sensors that are on by default |

: smabo-app {#tbl-h94}

### What runs inside the app

@fig-d18 shows what runs inside the app.

![Inside smabo-app's single process, the face and settings screens, image processing and voice connect to the server smabo_server (9090) through the app's client. The server has the LLM conversation host and MCP. The phone settings API is on 8081](/images/design/app-process.drawio.svg)

: What runs inside the app {#fig-d18}

When the app is closed or the phone sleeps, the server stops too. The microcontroller then stops the wheels after [`dc.cmd_timeout`](/architecture/design/mcu-config/) and reconnects every 3 seconds.

## smabo-mcu

`main.py` starts things in the following order (@tbl-j4).

| Order | What it does |
|---|---|
| 1 | Read `config.json` |
| 2 | Join Wi-Fi. If it cannot, accept Wi-Fi settings over Bluetooth (Improv) |
| 3 | Start the servo drivers (PCA9685 and others in the settings) |
| 4 | Create the WebSocket client that connects to the server (`server.host`, `server.port`) |
| 5 | Create the robot itself (`Robot`) and start the features enabled in the settings (driving, servos, LiDAR and so on) |
| 6 | Start the settings REST API (`:80`), settings saving, and the Wi-Fi watcher |
| 7 | From then on, keep running in the event loop |

: smabo-mcu {#tbl-j4}

The tasks that run after startup are listed in [The microcontroller's structure](/architecture/design/mcu/). Changing settings such as pins or Wi-Fi makes it restart itself after about 500 ms.

## smabo-web

smabo-web is not a server but screens that run in a browser. smabo-app's server serves the bundled screens on `:9090`.
When opened, it connects to the server, and if the microcontroller and phone are in the list of what is connected (`/server/clients`), it reads each one's settings.

## smabo-ros

`docker compose up` starts three containers (@tbl-f41).

| Container | Image | What it starts | When it starts working |
|---|---|---|---|
| core | `smabo-ros:jazzy-core` | `bringup.launch.py` | At once |
| nav | `smabo-ros:jazzy-nav` | `stack_runner` (`stack:=nav`) | Starts Nav2 when started from the control screen |
| plan | `smabo-ros:jazzy-plan` | `stack_runner` (`stack:=plan`) | Starts MoveIt 2 when started from the control screen |

: smabo-ros's containers {#tbl-f41}

core's `bringup.launch.py` starts the following nodes (@tbl-f14).

| Node | Job |
|---|---|
| `server_bridge` | Translates between smabo-app's server and ROS 2 |
| rosbridge (`:9090`) | Where the control screen connects to ROS 2 |
| `odom_node` | Converts odometry to ROS time |
| robot_state_publisher | The robot model (TF) |
| Camera | Turns the WebRTC video into ROS images |
| `robot_manager`, `robot_model_server` | The robot configuration and model files |
| `llm_tools` | Adds LLM tools to smabo-app |
| `ui_server` (`:9091`) | Serves the control screen |
| `mdns` | Announces the name `smabo-ros` |

: smabo-ros's nodes {#tbl-f14}

`stack_runner` watches the state that core's `robot_manager` reports, and starts and stops Nav2 or MoveIt 2 as child processes. If one ends on its own, it is restarted after 10 seconds.

## Running without a phone or the robot

On a PC, start the server and then the simulator ([Inside each component](/architecture/design/sim/)) (@tbl-k75).

| Order | What to start | Example |
|---|---|---|
| 1 | The server | `dart run smabo_server --port 9090 --web ../../assets/web/smabo-web.zip` (in smabo-app's `packages/smabo_server`) |
| 2 | The simulator | smabo-sim. Connects to the server in place of the microcontroller and phone |
| 3 | smabo-ros if needed | `server_url:=ws://localhost:9090` (`ws://host.docker.internal:9090` in Docker) |

: Running without a phone or the robot {#tbl-k75}
