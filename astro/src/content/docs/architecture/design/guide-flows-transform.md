---
title: "Guide flows: Transform"
description: "Sequence diagrams for the guides that use the phone and microcontroller."
---

## smabo-mcu

Guide: [smabo-mcu](/guides/smabo-mcu/)

### From flashing to connecting

For checking the connection, see [the startup procedure](/architecture/design/guide-flows-basic/#startup-procedure); for what happens at startup, see [Startup sequence](/architecture/design/mcu-flows/#startup-sequence) and [Connecting to the server](/architecture/design/mcu-flows/#connecting-to-the-server-handshake) (@fig-m6).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant esp as smabo-mcu
    participant srv as Server (in smabo-app)
    participant web as smabo-web

    user-&gt;&gt;esp: Write the source code and config.json with Thonny (USB)
    Note over esp: Restart and read config.json
    esp-&gt;&gt;esp: Join Wi-Fi (2.4 GHz)
    loop Until connected (every 3 s)
        esp-&gt;&gt;srv: Connect over WebSocket (server.host in config.json; smabo-app.local in the sample)
    end
    esp-&gt;&gt;srv: /hello, /joint_info, /mobile_robot_info, /sensor_info, /config
    srv--&gt;&gt;esp: /server/info
    srv-&gt;&gt;web: /config, /joint_info, /mobile_robot_info
    web-&gt;&gt;srv: GET /devices/smabo-mcu/config
    srv-&gt;&gt;esp: GET /config
    esp--&gt;&gt;web: Settings (via the server)
    Note over web: Shown in the "Config" tab
</pre>

: From flashing to connecting {#fig-m6}

## Hand

Guide: [Hand](/guides/hand/)

@fig-robot-hand is smabo after finishing this guide. The wiring and the servos and battery box hidden inside are not drawn.

![The finished hand robot. A phone showing blue eyes is attached to the front of the white body](/images/design/robots/hand.png)

: The finished hand robot: hands moved by servos on the left and right of the body {#fig-robot-hand}

### Servo setup

@fig-g71 shows the hand's servo setup.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Turn on "inverse" for "right_hand" and "Save". Enable left and right
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config (relayed)
    Note over esp: Save, and rebuild the servos with the new settings
    esp--&gt;&gt;web: {"ok": true} (via the server)
    esp-&gt;&gt;srv: /config (notice of the change)
    srv-&gt;&gt;web: /config, /joint_info
    web-&gt;&gt;srv: Read again with GET /devices/smabo-mcu/config
</pre>

: The hand's servo setup {#fig-g71}

### Controller control

This is the flow after setting "mode" to "manual" and saving (@fig-c38).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Change an angle in the "Servo" tab
    web-&gt;&gt;srv: /joint_trajectory (joint names and angles)
    Note over srv: Check control
    srv-&gt;&gt;esp: /joint_trajectory
    loop Every 20 ms
        Note over esp: Move toward the goal angle within max_speed
    end
    loop 20 times a second (default)
        esp-&gt;&gt;srv: /joint_states (servo angles)
    end
</pre>

: The hand's controller control {#fig-c38}

### Random control

@fig-h92 shows the hand's random control.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Set "mode" to "random", pick a "group" and "Save"
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config (left_hand and right_hand random, group hands)
    srv-&gt;&gt;esp: POST /config (relayed)
    esp--&gt;&gt;web: {"ok": true} (via the server)
    loop At each group's interval (random)
        Note over esp: Move the servos of the same group (left and right hands) at the same time
    end
    Note over web,esp: Only the microcontroller moves them (no /joint_trajectory flows)
</pre>

: The hand's random control {#fig-h92}

For details, see [Random motion](/architecture/design/mcu-flows/#random-motion-independent-timer-per-group).

## Head rotation

Guide: [Head Rotation (Neck)](/guides/neck/)

@fig-robot-neck is smabo after finishing this guide. The wiring and the servos and battery box hidden inside are not drawn.

![The finished head rotation robot. A phone showing blue eyes is attached to the front of the white body](/images/design/robots/neck.png)

: The finished head rotation robot: a servo stand that turns the neck under the body {#fig-robot-neck}

### Servo setup

@fig-m30 shows the head rotation's servo setup.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Enable "head_pan" and "head_tilt"
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config {"servos": {"joints": {"head_pan": {"enabled": true}, "head_tilt": {"enabled": true}}}}
    srv-&gt;&gt;esp: POST /config (relayed)
    Note over esp: Save, and rebuild the servos with the new settings
    esp--&gt;&gt;web: {"ok": true} (via the server)
    esp-&gt;&gt;srv: /config (notice of the change)
    srv-&gt;&gt;web: /config, /joint_info
    web-&gt;&gt;srv: Read again with GET /devices/smabo-mcu/config
</pre>

: The head rotation's servo setup {#fig-m30}

### Controller control

This is the flow after setting "mode" to "manual" and saving (@fig-j45).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Change an angle in the "Servo" tab
    web-&gt;&gt;srv: /joint_trajectory (joint names and angles)
    Note over srv: Check control
    srv-&gt;&gt;esp: /joint_trajectory
    loop Every 20 ms
        Note over esp: Move toward the goal angle within max_speed
    end
    loop 20 times a second (default)
        esp-&gt;&gt;srv: /joint_states (servo angles)
    end
</pre>

: The head rotation's controller control {#fig-j45}

### Random control

@fig-g67 shows the head rotation's random control.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Set "mode" to "random", pick a "group" and "Save"
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config (head_pan and head_tilt random, group neck)
    srv-&gt;&gt;esp: POST /config (relayed)
    esp--&gt;&gt;web: {"ok": true} (via the server)
    loop At each group's interval (random)
        Note over esp: Move head_pan and head_tilt left-right and up-down at random times
    end
    Note over web,esp: Only the microcontroller moves them (no /joint_trajectory flows)
</pre>

: The head rotation's random control {#fig-g67}

### Control by image processing

This is the flow after turning "Camera" ON and setting "head_pan" and "head_tilt" to "manual" (@fig-f69).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Enable "Detection" and "Servo follow", and pick the pan and tilt joints and directions
    web-&gt;&gt;srv: /vision/config/set
    srv-&gt;&gt;app: /vision/config/set
    loop Every detection
        esp-&gt;&gt;srv: /joint_states (current angles)
        srv-&gt;&gt;app: /joint_states
        Note over app: Calculate the angles that bring the largest object to the center of the image
        app-&gt;&gt;srv: /joint_trajectory (head_pan, head_tilt)
        srv-&gt;&gt;esp: /joint_trajectory
        Note over esp: Move the neck
    end
</pre>

: The head rotation's control by image processing {#fig-f69}

## Mobile robot

Guide: [Mobile Robot](/guides/mobile/)

@fig-robot-mobile is smabo after finishing this guide. The wiring and the servos and battery box hidden inside are not drawn.

![The finished mobile robot. A phone showing blue eyes is attached to the front of the white body](/images/design/robots/mobile.png)

: The finished mobile robot: TT motors and wheels under the body {#fig-robot-mobile}

### Enabling the DC motors

@fig-n30 shows enabling the DC motors.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Enable "dc_drive"
    web-&gt;&gt;srv: POST /devices/smabo-mcu/mode {"dc_drive": true, …}
    srv-&gt;&gt;esp: POST /mode (relayed)
    Note over esp: Save, and make the motors usable
    esp--&gt;&gt;web: {"ok": true} (via the server)
    esp-&gt;&gt;srv: /config (notice of the change)
    srv-&gt;&gt;web: /config, /mobile_robot_info
</pre>

: Enabling the DC motors {#fig-n30}

### Controller control

@fig-f67 shows the mobile robot's controller control.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Use the controller in the "Drive" tab
    web-&gt;&gt;srv: /cmd_vel (speed and angular speed)
    Note over srv: Check control (drop it if another browser is driving)
    srv-&gt;&gt;esp: /cmd_vel
    Note over esp: Convert to left and right wheel speeds and turn the motors
    user-&gt;&gt;web: Let go of the controller
    web-&gt;&gt;srv: /cmd_vel (speed 0)
    srv-&gt;&gt;esp: /cmd_vel (speed 0)
    Note over esp: Stop. It also stops by itself when commands stop (cmd_timeout)
</pre>

: The mobile robot's controller control {#fig-f67}

### Control by image processing

This is the flow after turning "Camera" ON (@fig-d71).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Enable "Detection" and "Drive follow"
    web-&gt;&gt;srv: /vision/config/set
    srv-&gt;&gt;app: /vision/config/set
    loop Every detection
        alt The object is visible
            Note over app: Calculate turning from the sideways offset, and forward speed from the difference between its size and Target size
            app-&gt;&gt;srv: /cmd_vel
        else Lost
            app-&gt;&gt;srv: /cmd_vel (speed 0)
        end
        srv-&gt;&gt;esp: /cmd_vel
        Note over esp: Turn the motors
    end
</pre>

: The mobile robot's control by image processing {#fig-d71}

## Robot arm

Guide: [Robot Arm](/guides/arm/)

@fig-robot-arm is smabo after finishing this guide. The wiring and the servos and battery box hidden inside are not drawn.

![The finished robot arm. A phone showing blue eyes is attached to the front of the white body](/images/design/robots/arm.png)

: The finished robot arm: an arm joined by servos on top of the body {#fig-robot-arm}

### Servo setup

@fig-c60 shows the robot arm's servo setup.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Enable "arm_joint_1" to "arm_joint_4"
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config (relayed)
    Note over esp: Save, and rebuild the servos with the new settings
    esp--&gt;&gt;web: {"ok": true} (via the server)
    esp-&gt;&gt;srv: /config (notice of the change)
    srv-&gt;&gt;web: /config, /joint_info
    web-&gt;&gt;srv: Read again with GET /devices/smabo-mcu/config
</pre>

: The robot arm's servo setup {#fig-c60}

### Controller control

This is the flow after setting "mode" to "manual" and saving (@fig-k55).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Change an angle in the "Servo" tab
    web-&gt;&gt;srv: /joint_trajectory (joint names and angles)
    Note over srv: Check control
    srv-&gt;&gt;esp: /joint_trajectory
    loop Every 20 ms
        Note over esp: Move toward the goal angle within max_speed
    end
    loop 20 times a second (default)
        esp-&gt;&gt;srv: /joint_states (servo angles)
    end
</pre>

: The robot arm's controller control {#fig-k55}

## Encoder mobile robot

Guide: [Encoder Mobile Robot](/guides/encmobile/)

@fig-robot-encmobile is smabo after finishing this guide. The wiring and the servos and battery box hidden inside are not drawn.

![The finished encoder mobile robot. A phone showing blue eyes is attached to the front of the white body](/images/design/robots/encmobile.png)

: The finished encoder mobile robot: motors with encoders and wheels under the body {#fig-robot-encmobile}

### Enabling encoder driving

Enabling "encoder" switches the mode from `dc_drive` to `encoder_drive` (@fig-f54).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Enable "encoder" inside "dc_drive"
    web-&gt;&gt;srv: POST /devices/smabo-mcu/mode {"encoder_drive": true, "dc_drive": false, …}
    srv-&gt;&gt;esp: POST /mode (relayed)
    Note over esp: Save, and start the encoders and wheel speed control
    esp--&gt;&gt;web: {"ok": true} (via the server)
    esp-&gt;&gt;srv: /config (notice of the change)
    srv-&gt;&gt;web: /config, /mobile_robot_info
</pre>

: Enabling encoder driving {#fig-f54}

### Driving and showing the position

@fig-m82 shows driving and showing the position.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Use the controller in the "Drive" tab
    web-&gt;&gt;srv: /cmd_vel
    srv-&gt;&gt;esp: /cmd_vel
    loop 20 times a second (default)
        Note over esp: Measure the wheel speeds with the encoders and match the target speed
        Note over esp: Integrate to calculate the position
        esp-&gt;&gt;srv: /odom, /joint_states (position and wheel speeds)
        srv-&gt;&gt;web: /odom, /joint_states
        Note over web: Shown in "Position" and "Driven path"
    end
</pre>

: Driving and showing the position {#fig-m82}
