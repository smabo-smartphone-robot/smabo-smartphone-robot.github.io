---
title: "The microcontroller's behavior"
description: "The flows inside the microcontroller for startup, driving, servos and sensors."
---

<div class="points">

**Summary**

- At startup, Wi-Fi → server → each feature start in that order.
- If driving commands stop for [`dc.cmd_timeout`](/architecture/design/mcu-config/), it stops the wheels by itself.
- Only pin changes are saved first and then applied by restarting.

</div>

## Reading the diagrams

How to read the diagrams below.

- `WSClient` is the WebSocket client layer inside the microcontroller (`ws_client.py`), and `HTTP` is the settings REST API (`http_server.py`).
- All WebSocket communication between the microcontroller and the outside (smabo-web, smabo-ros and so on) goes through the server (smabo-app).
  Arrows from outside actors to `WSClient` in the diagrams are actually relayed by the server.
- Arrows from smabo-web to `HTTP` are also relayed through the server's `/devices/smabo-mcu/…`.

**Robot devices**: After connecting, the microcontroller sends `/joint_info`, `/mobile_robot_info` and `/sensor_info` (how the server handles them is in [The robot's devices](/architecture/design/routing/#the-robots-devices)).
Topic names are the same when sending and receiving; `/cmd_vel` sent by smabo-web reaches the microcontroller as `/cmd_vel` too.

## Startup and connection

### Startup sequence

@fig-f15 shows the startup sequence.

<pre class="mermaid">
sequenceDiagram
    participant main
    participant Config
    participant WiFi as wifi_manager
    participant PCA as Servos (I2C / PCA9685)
    participant WSClient
    participant Robot
    participant HTTP as ConfigHTTPServer

    main-&gt;&gt;Config: Config()
    Config-&gt;&gt;Config: _load() — read config.json and merge with DEFAULTS
    main-&gt;&gt;WiFi: connect(cfg)
    WiFi--&gt;&gt;main: WLAN object
    main-&gt;&gt;PCA: Servos(cfg) (no servo feature if not connected)
    main-&gt;&gt;WSClient: WSClient(server.host, server.port, on_message, on_connect)
    main-&gt;&gt;Robot: Robot(cfg, servos, ws)
    main-&gt;&gt;main: improv.start() (accepts settings over BLE only when Wi-Fi is not connected)
    main-&gt;&gt;WSClient: create_task(ws.run())  ← connect to the server (reconnects automatically)
    main-&gt;&gt;HTTP: create_task(ConfigHTTPServer(robot, http.port).run())
    main-&gt;&gt;Robot: robot.start()
    Robot-&gt;&gt;Robot: apply_modes(cfg.modes)
    main-&gt;&gt;main: create_task: autosave / wifi keepalive
    Note over main: Event loop starts (sleep forever)
</pre>

: Startup sequence {#fig-f15}

### Connecting to the server (handshake)

The microcontroller connects to the server (smabo-app) as a client. If the connection drops, it reconnects after 3 seconds (@fig-e20).

<pre class="mermaid">
sequenceDiagram
    participant WSClient as smabo-mcu (WSClient)
    participant BL as ServerLink / Robot
    participant Srv as Server (smabo-app)

    loop run()
        WSClient-&gt;&gt;Srv: TCP connect → HTTP GET / (Upgrade: websocket)
        Srv--&gt;&gt;WSClient: HTTP 101 Switching Protocols
        WSClient-&gt;&gt;BL: on_connect()
        BL-&gt;&gt;Srv: advertise (/odom …), subscribe (/cmd_vel …)
        BL-&gt;&gt;Srv: publish /hello, /joint_info, /mobile_robot_info, /sensor_info, /config
        Srv--&gt;&gt;BL: /server/info (if the protocol number differs, warn smabo-web with a notice)
        Note over WSClient,Srv: From here, two-way RFC 6455 frames (client→server frames must be masked)
    end
</pre>

: Connecting to the server (handshake) {#fig-e20}

> Sending is one queue written out by one send task. When the link is slow, new frames are dropped once the backlog
> exceeds 6144 bytes. However, the notices on connecting (`/hello`, `/joint_info` and so on) and `/config` are sent only once, so they are not dropped. `/scan` is "latest only": an old `/scan` not yet sent is replaced by the new one.

## Driving

### Driving control (cmd_vel)

@fig-h37 shows driving control (cmd_vel).

<pre class="mermaid">
sequenceDiagram
    participant Client
    participant WSClient
    participant Robot
    participant WheelDrive

    Client-&gt;&gt;WSClient: {"op":"publish","topic":"/cmd_vel",&lt;br/&gt;"msg":{"linear":{"x":0.2},"angular":{"z":0.3}}}
    WSClient-&gt;&gt;Robot: on_message(client, text)
    Robot-&gt;&gt;Robot: _on_publish("/cmd_vel", msg)
    Robot-&gt;&gt;WheelDrive: set_cmd_vel(0.2, 0.3)
    WheelDrive-&gt;&gt;WheelDrive: Convert to left and right wheel speeds v_l, v_r with differential-drive kinematics
    alt Speed control (encoder_drive and dc.speed_control)
        WheelDrive-&gt;&gt;WheelDrive: Update the target wheel speeds (wheels that were stopped or reverse start moving at once)
    else Open loop (dc_drive)
        WheelDrive-&gt;&gt;WheelDrive: Convert v_l / v_r to duty (apply min_duty and start_duty)
        WheelDrive-&gt;&gt;WheelDrive: left.drive(duty_l), right.drive(duty_r)
    end
    Note over WheelDrive: Update _last_cmd_ms

    loop Every 100 ms (watchdog_task)
        WheelDrive-&gt;&gt;WheelDrive: cmd_timeout passed since the last cmd_vel?
        alt Timed out
            WheelDrive-&gt;&gt;WheelDrive: stop() (short brake if dc.brake)
        end
    end
</pre>

: Driving control (cmd_vel) {#fig-h37}

> How wheel speeds are turned into duty, and one step of speed control, are in [How things are calculated](/architecture/design/algorithms/#wheel-speeds-and-duty).

### The loop sending wheel state, and wheel speed control

The microcontroller integrates the wheel speeds measured by the encoders into x/y/θ and sends `/odom`, and sends wheel angles and speeds on `/joint_states`.
With the same measurements, it also runs wheel speed control (PI) in `encoder_drive` (@fig-e81).

<pre class="mermaid">
sequenceDiagram
    participant Encoder
    participant WheelPublisher
    participant WheelDrive
    participant Robot
    participant Server as Server

    loop Every 1/publish_rate s (20 Hz by default)
        WheelPublisher-&gt;&gt;Encoder: enc_left.read_and_reset()
        WheelPublisher-&gt;&gt;Encoder: enc_right.read_and_reset()
        WheelPublisher-&gt;&gt;WheelPublisher: count → distance → speed (m/s), measure the real dt
        WheelPublisher-&gt;&gt;WheelDrive: update_speed(v_l, v_r, dt)
        WheelDrive-&gt;&gt;WheelDrive: Decide duty per wheel with PI control
        WheelPublisher-&gt;&gt;WheelPublisher: Integrate body velocity → x, y, θ (odom.py)
        WheelPublisher-&gt;&gt;Robot: publish("/odom", {...}), publish("/joint_states", {name, position, velocity})
        Robot-&gt;&gt;Server: {"op":"publish","topic":"/odom","msg":{...}} and /joint_states
        Server-&gt;&gt;Server: Deliver both as they are
    end
</pre>

: The loop sending wheel state {#fig-e81}

Wheel speed control (`encoder_drive` and `dc.speed_control`) is PI control with feedforward ([How things are calculated](/architecture/design/algorithms/#wheel-speed-control-pi-control)).

@fig-j55 shows wheel speed control.

![Target wheel speeds come from /cmd_vel, and PI control turns the motors. The speed measured by the encoders is multiplied by trim and fed back to PI control, and the measured speed is also integrated and sent to the server as /odom](/images/design/wheel-control.drawio.svg)

: Wheel speed control {#fig-j55}

### Working with navigation (Nav2 + cmd_vel / odom)

The microcontroller's odometry (`/odom`) and LiDAR (`/scan`) reach smabo-ros in this order.

1. The microcontroller sends `nav_msgs/Odometry` (`/odom`), integrated by itself, and `/scan`. The covariance and frame names come from the `encoder` settings.
2. The server (smabo-app) delivers them as they are.
3. `server_bridge` passes them to smabo-ros.
4. smabo-ros's `odom_node` restamps `/odom` with ROS time and publishes `/odom` and the `odom → base_link` tf.

@fig-c62 shows working with navigation (Nav2 + cmd_vel / odom).

<pre class="mermaid">
sequenceDiagram
    participant Web as smabo-ros's control screen (Navigation tab)
    participant ROS as smabo-ros (server_bridge, rosbridge + Nav2)
    participant mcu as smabo-mcu

    Web-&gt;&gt;ROS: Goal position (directly to rosbridge)
    Note over ROS: Nav2 plans the path and calculates speeds

    loop Nav2 control loop
        mcu-&gt;&gt;ROS: publish /odom (integrated by the microcontroller), /scan (via the server)
        ROS-&gt;&gt;ROS: odom_node restamps /odom with ROS time → /odom, tf (odom → base_link)
        Note over ROS: Update the position with /odom and /scan (AMCL / SLAM)
        ROS-&gt;&gt;mcu: /cmd_vel (Nav2's speed commands)
        Note over mcu: WheelDrive.set_cmd_vel() → turn the wheels with speed control
    end
</pre>

: Working with navigation (Nav2 + cmd_vel / odom) {#fig-c62}

## Moving servos

### Manual servo control — a single point (JointTrajectory with 1 point)

@fig-h0 shows moving servos with a one-point trajectory.

<pre class="mermaid">
sequenceDiagram
    participant Client
    participant WSClient
    participant Robot
    participant JointGroup as servo_group

    Client-&gt;&gt;WSClient: {"op":"publish","topic":"/joint_trajectory",&lt;br/&gt;"msg":{"joint_names":["head_pan","arm_joint_1"],&lt;br/&gt;"points":[{"positions":[0.5,-0.2],"time_from_start":{"sec":0}}]}}
    WSClient-&gt;&gt;Robot: on_message()
    Robot-&gt;&gt;Robot: _on_publish("/joint_trajectory", msg)
    Robot-&gt;&gt;JointGroup: load_trajectory(names, points)
    JointGroup-&gt;&gt;JointGroup: deadline = ticks_ms() + 0ms
    JointGroup-&gt;&gt;JointGroup: _traj_queue = [(deadline, {head_pan:28.6°, arm_joint_1:-11.5°})]
    Robot-&gt;&gt;Robot: Save the final angles as last_angle (in case of power loss)

    loop Every 20 ms (servo_follower task)
        JointGroup-&gt;&gt;JointGroup: deadline reached → update _target
        JointGroup-&gt;&gt;JointGroup: Move _current toward _target within max_speed
        JointGroup-&gt;&gt;Servos: write(spec, angle)
    end
</pre>

: Moving servos with a one-point trajectory {#fig-h0}

### Servo trajectory control — multiple points (MoveIt 2 / time-parameterised)

@fig-m41 shows moving servos with a multi-point trajectory (MoveIt 2).

<pre class="mermaid">
sequenceDiagram
    participant ROS as smabo-ros (MoveIt 2, via the server)
    participant WSClient
    participant Robot
    participant JointGroup as servo_group

    ROS-&gt;&gt;WSClient: {"op":"publish","topic":"/joint_trajectory",&lt;br/&gt;"msg":{"joint_names":["arm_joint_1","arm_joint_2"],&lt;br/&gt;"points":[&lt;br/&gt;{"positions":[0.0,0.0],"time_from_start":{"sec":0}},&lt;br/&gt;{"positions":[0.5,0.3],"time_from_start":{"sec":1}},&lt;br/&gt;{"positions":[1.0,0.6],"time_from_start":{"sec":2}}&lt;br/&gt;]}}
    WSClient-&gt;&gt;Robot: on_message()
    Robot-&gt;&gt;Robot: _on_publish("/joint_trajectory", msg)
    Note over Robot: Several points → load_trajectory (time series)
    Robot-&gt;&gt;JointGroup: load_trajectory(names, points)
    JointGroup-&gt;&gt;JointGroup: start_ms = ticks_ms()
    JointGroup-&gt;&gt;JointGroup: _traj_queue = [(0ms,…),(1000ms,…),(2000ms,…)]

    loop Every 20 ms (servo_follower task)
        JointGroup-&gt;&gt;JointGroup: ticks_diff(now, deadline) &gt;= 0 ?
        alt The next point's time is reached
            JointGroup-&gt;&gt;JointGroup: Update _target to that point's angles
        end
        JointGroup-&gt;&gt;JointGroup: _current follows _target within max_speed
        JointGroup-&gt;&gt;Servos: write(spec, angle)
    end
</pre>

: Moving servos with a multi-point trajectory (MoveIt 2) {#fig-m41}

> `time_from_start` is relative to when `load_trajectory()` was called.
> Moving to each point follows smoothly within the `max_speed` (deg/s) limit.
> In smabo-ros, `servo_trajectory_bridge` sends MoveIt 2's trajectories in this form, and returns success after confirming on `/joint_states` that the goal was reached.

### Random motion (independent timer per group)

@fig-f58 shows random motion (independent timer per group).

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web settings screen
    participant HTTP
    participant Robot
    participant RM as RandomMotion
    participant JG as servo_group (JointGroup)

    Client-&gt;&gt;HTTP: POST /config {"servos":{"behavior":"random","random_groups":[…]}}
    HTTP-&gt;&gt;Robot: set_config(patch)
    Note over Robot: servos changed → restart the servos subsystem and start a task per group

    par neck group (independent timer)
        loop random interval [1.0, 3.0] s
            RM-&gt;&gt;RM: Read the neck group settings from cfg
            RM-&gt;&gt;JG: set_angle_deg("head_pan",  drift or saccade)
            RM-&gt;&gt;RM: sleep( random(1.0, 3.0) )
        end
    and hands group (independent timer)
        loop random interval [2.0, 5.0] s
            RM-&gt;&gt;RM: Read the hands group settings from cfg
            RM-&gt;&gt;JG: set_angle_deg("left_hand",  drift or saccade)
            RM-&gt;&gt;JG: set_angle_deg("right_hand", drift or saccade)
            RM-&gt;&gt;RM: sleep( random(2.0, 5.0) )
        end
    end
</pre>

: Random motion (independent timer per group) {#fig-f58}

> Servos in a group start moving **at the same moment**, but each target angle is decided independently.
> Timers of different groups are fully independent and drift apart naturally.
> The motion is usually a small wobble pulled back toward the neutral angle (drift), with occasional large, quick glances (saccades).

### The /joint_states sending loop

@fig-h57 shows the /joint_states sending loop.

<pre class="mermaid">
sequenceDiagram
    participant JointGroup as servo_group
    participant Robot
    participant Server as Server

    loop Every 1/joint_states_rate s (20 Hz by default)
        Robot-&gt;&gt;JointGroup: get_state()
        JointGroup--&gt;&gt;Robot: {"left_hand": 0.0, "right_hand": 0.0, "head_pan": 0.5, ...} (rad)
        Robot-&gt;&gt;Server: {"op":"publish","topic":"/joint_states",&lt;br/&gt;"msg":{"name":[...],"position":[...],...}}
        Note over Robot,Server: The server delivers /joint_states
    end
</pre>

: The /joint_states sending loop {#fig-h57}

> It can be turned off with `servos.joint_states_rate = 0`. Nothing is sent when `modes.servos = false`.
> stamp is the time since the microcontroller started. smabo-ros converts it to ROS time and restamps it (`clock_sync.py` in `server_bridge`).

## Sensors

### LiDAR (/scan)

@fig-k20 shows LiDAR (/scan).

<pre class="mermaid">
sequenceDiagram
    participant LiDAR as LD06 / LD19
    participant Ld06
    participant Robot
    participant Server as Server

    loop scan task
        LiDAR-&gt;&gt;Ld06: UART (230400 bps by default, LiDAR TX → microcontroller RX)
        Ld06-&gt;&gt;Ld06: Check packets with CRC / checksum (detects LD06 or YDLIDAR format automatically)
        Ld06-&gt;&gt;Ld06: Sort points into lidar.bins angle bins (mm, 0 = no return)
        alt A full turn collected (the raw angle crossed 0°)
            Ld06-&gt;&gt;Ld06: Order ranges as measured (from raw angle 0°), stamp = start of the turn
            Ld06-&gt;&gt;Robot: publish("/scan", prebuilt JSON)
            Robot-&gt;&gt;Server: {"op":"publish","topic":"/scan",…} (latest only in the send queue)
        end
    end
</pre>

: LiDAR (/scan) {#fig-k20}

> The microcontroller has little memory, so `/scan` is sent by building the JSON string directly without making a dict.
> Packet processing uses the native version in `fastpath.py` (about 4000 points a second).
>
> `ranges[i]` is the distance at raw angle i°, measured in order of i (`stamp + i × time_increment`). For a clockwise LiDAR,
> `angle_increment` is made negative to match the robot's angle (counterclockwise positive). SLAM uses these times to correct
> the distortion of scans taken while turning ([LiDAR scan timing](/architecture/design/smabo-ros-tuning/#lidar-scan-timing-and-correcting-distortion-while-turning)).

@fig-g60 shows LiDAR (/scan).

![ranges index 0 is raw 0 degrees at time stamp, index 1 is 1 degree Δt later, and index 359 is 359Δt later. The angle of index 0 seen from the robot is angle_min, and the next adds angle_increment](/images/design/lidar-scan.drawio.svg)

: LiDAR (/scan) {#fig-g60}

## Settings and modes

### Reading settings

@fig-j79 shows reading settings.

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web settings screen
    participant HTTP
    participant Robot
    participant Config

    Client-&gt;&gt;HTTP: GET /config
    HTTP-&gt;&gt;Robot: config_json()
    Robot-&gt;&gt;Config: cfg.data (dict of all settings)
    Robot-&gt;&gt;Robot: wifi.password to "****"
    HTTP--&gt;&gt;Client: 200 {...all settings...}
</pre>

: Reading settings {#fig-j79}

> smabo-web watches `/config` sent by the microcontroller (when settings change) and reads again with this `GET /config`.

### Changing settings (subsystem restart)

@fig-h44 shows changing settings (subsystem restart).

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web settings screen
    participant HTTP
    participant Robot
    participant Config

    Client-&gt;&gt;HTTP: POST /config {"servos":{"joints":{"head_pan":{"max_angle":80}}}}
    HTTP-&gt;&gt;Robot: set_config(patch)
    Robot-&gt;&gt;Robot: _on_set_config(patch)
    Robot-&gt;&gt;Robot: _reboot_reasons() → [] (no pin change)
    Robot-&gt;&gt;Config: update({"servos":...}) → save_now() (to config.json at once)
    Robot-&gt;&gt;Robot: _reload_subsystems(["servos"])
    Robot-&gt;&gt;Robot: _teardown_servos()  ← cancel tasks, release instances
    Robot-&gt;&gt;Robot: enable_servos(True) ← recreate JointGroup + RandomMotion with the new settings (resume from last_angle)
    Robot-&gt;&gt;Robot: sync_config_to_server() → publish /config
    HTTP--&gt;&gt;Client: 200 {"ok": true}
</pre>

: Changing settings (subsystem restart) {#fig-h44}

### Changing settings (hardware settings — pin change → forced restart)

@fig-h68 shows changing pin settings and restarting.

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web settings screen
    participant HTTP
    participant Robot
    participant Config
    participant MCU as machine.reset()

    Client-&gt;&gt;HTTP: POST /config {"dc":{"pins":{"pwma":18}}}
    HTTP-&gt;&gt;Robot: set_config(patch)
    Robot-&gt;&gt;Robot: _on_set_config(patch)
    Robot-&gt;&gt;Robot: _reboot_reasons() → ["dc.pins"]
    Robot-&gt;&gt;Config: update({"dc":...}) → save_now() (always saved before restarting)
    Robot-&gt;&gt;Robot: create_task(_reboot_after(500ms, reasons))
    HTTP--&gt;&gt;Client: 200 {"ok": true}
    Robot--&gt;&gt;Client: {"op":"notice","message":"Rebooting to apply pin/hw changes: dc.pins"} (via the server)
    Note over Client: Show "Restarting..." in the UI and wait to reconnect
    Robot-&gt;&gt;MCU: (after 500 ms) machine.reset()
    MCU-&gt;&gt;MCU: Start with the new pin settings
</pre>

: Changing pin settings and restarting {#fig-h68}

### Switching modes

@fig-c26 shows switching modes.

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web
    participant HTTP
    participant Robot
    participant Config

    Client-&gt;&gt;HTTP: POST /mode {"encoder_drive":true,"dc_drive":false}
    HTTP-&gt;&gt;Robot: set_mode(partial)
    Robot-&gt;&gt;Robot: apply_modes(merged_modes)
    Note over Robot: encoder_drive and dc_drive are exclusive (encoder_drive wins)
    Robot-&gt;&gt;Robot: enable_servos(true)  ← left as is if running
    Robot-&gt;&gt;Robot: enable_lidar(false)  ← same
    Note over Robot: Rebuild the drive system only when the drive mode (encoder / dc / none) differs from _drive_mode
    alt The drive mode changed
        Robot-&gt;&gt;Robot: disable_drive()  ← cancel existing tasks, stop motors
        Robot-&gt;&gt;Robot: enable_drive(with_encoder=true) (enable speed control)
        Robot-&gt;&gt;Robot: _drive_mode = "encoder"
    else Unchanged (switching only servos or LiDAR)
        Note over Robot: The drive system stays (it does not stop even while driving)
    end
    Robot-&gt;&gt;Config: update({"modes": ...})  ← persisted
    Robot-&gt;&gt;Robot: sync_config_to_server() → publish /config
    HTTP--&gt;&gt;Client: 200 {"ok": true}
</pre>

: Switching modes {#fig-c26}
