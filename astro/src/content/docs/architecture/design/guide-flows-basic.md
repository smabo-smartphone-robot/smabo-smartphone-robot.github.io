---
title: "Guide flows: Basics"
description: "Sequence diagrams for the guides that use only the phone, and for the LLM guide."
---

## Startup procedure

Guide: [Startup Procedure](/guides/startup/)

### Starting smabo-app and connecting smabo-web

This is all the processing in the smabo-app and smabo-web guides (@fig-n34).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant app as smabo-app (face, sensors)
    participant srv as Server (in smabo-app)
    participant web as smabo-web

    user-&gt;&gt;app: Start smabo-app
    app-&gt;&gt;srv: Start the server on :9090 (announce smabo-app.local with mDNS)
    app-&gt;&gt;srv: Connect over WebSocket, /hello
    user-&gt;&gt;web: Open http://smabo-app.local:9090/ in a browser
    web-&gt;&gt;srv: GET / (HTTP)
    srv--&gt;&gt;web: smabo-web's screen
    web-&gt;&gt;srv: Connect over WebSocket, /hello
    srv--&gt;&gt;web: /server/info (protocol number), /server/clients (what is connected)
    Note over web: Show "Connected to smabo-app"
</pre>

: Starting smabo-app and connecting smabo-web {#fig-n34}

### Checking the connection between smabo-app and the microcontroller

@fig-k56 shows checking the connection between smabo-app and the microcontroller.

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-mcu
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)
    participant web as smabo-web

    esp-&gt;&gt;srv: Connect over WebSocket, /hello, /joint_info, /mobile_robot_info, /sensor_info, /config
    srv--&gt;&gt;esp: /server/info
    srv-&gt;&gt;web: /server/clients (smabo-mcu is added)
    Note over app: Show "Microcontroller connected" at the top of the screen
</pre>

: Checking the connection between smabo-app and the microcontroller {#fig-k56}

### Checking the connection between smabo-web and the microcontroller (Ping)

The "REST (web↔smabo-mcu)" Ping checks whether the settings can be read (@fig-m67).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Click "Ping"
    web-&gt;&gt;srv: GET /devices/smabo-mcu/config
    srv-&gt;&gt;esp: GET /config (relayed)
    esp--&gt;&gt;srv: 200 settings
    srv--&gt;&gt;web: 200 settings
    Note over web: Show OK and the round-trip time
</pre>

: Checking the connection between smabo-web and the microcontroller (Ping) {#fig-m67}

The "WS (smabo-app↔smabo-mcu)" Ping measures the time until the token attached to `/ping` comes back on `/pong` (giving up after 2 seconds).

### Starting smabo-ros and checking the connection

@fig-d8 shows starting smabo-ros and checking the connection.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant ui as smabo-ros's control screen
    participant ros as smabo-ros
    participant srv as Server (in smabo-app)
    participant web as smabo-web

    user-&gt;&gt;ros: docker compose up
    ros-&gt;&gt;srv: server_bridge connects over WebSocket, /hello
    srv--&gt;&gt;ros: /server/info, /mobile_robot_info, /joint_info
    srv-&gt;&gt;web: /server/clients (smabo-ros-bridge is added)
    Note over web: Shown in "Connected" under "Connection check"
    user-&gt;&gt;ui: Open http://localhost:9091/ in a browser
    ui-&gt;&gt;ros: Load the screen (ui_server :9091)
    ui-&gt;&gt;ros: Connect to rosbridge (:9090) over WebSocket
</pre>

: Starting smabo-ros and checking the connection {#fig-d8}

## smabo's face

Guide: [smabo's Face](/guides/smabo_face/)

### Customizing the face

Changes in "Face settings" are sent to the phone's settings REST API (@fig-j67).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)

    web-&gt;&gt;srv: GET /devices/smabo-app/face/schema, /face/expressions
    srv-&gt;&gt;app: Relay
    app--&gt;&gt;web: Settable items and the list of expressions (via the server)
    user-&gt;&gt;web: Change eye size, type, background color and so on
    web-&gt;&gt;srv: POST /devices/smabo-app/face/expressions/〈id〉 (only the changed items)
    srv-&gt;&gt;app: Relay
    Note over app: Save and apply to the face
    app--&gt;&gt;web: {"ok": true, "ignored": […]} (via the server)
</pre>

: Customizing the face {#fig-j67}

### Changing the expression

@fig-m98 shows changing the expression.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)

    user-&gt;&gt;web: Enter an expression name and "Set", or press an expression button
    web-&gt;&gt;srv: /robot_face/expression (id, name)
    srv-&gt;&gt;app: /robot_face/expression
    alt An expression with that name exists
        Note over app: Switch the expression
        app-&gt;&gt;srv: /robot_face/expression/result (same id, succeeded)
    else It does not
        app-&gt;&gt;srv: /robot_face/expression/result (same id, rejected, unknown_name)
    end
    srv-&gt;&gt;web: /robot_face/expression/result (same id)
</pre>

: Changing the expression {#fig-m98}

### Moving the eyes with the controller

@fig-m34 shows moving the eyes with the controller.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)

    user-&gt;&gt;app: Change the mode to "Follow"
    loop While using the controller (every 50 ms at the shortest)
        user-&gt;&gt;web: Move "Gaze control"
        web-&gt;&gt;srv: /robot_face/look_at (direction to look)
        srv-&gt;&gt;app: /robot_face/look_at
        Note over app: Turn the eyes that way
    end
    Note over app: In "Random" mode, /robot_face/look_at is not used
</pre>

: Moving the eyes with the controller {#fig-m34}

## Smartphone sensors

Guide: [Smartphone Sensors](/guides/smabo_sensors/)

### Visualizing the IMU and GPS

@fig-h75 shows visualizing the IMU and GPS.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant app as smabo-app (face, sensors)
    participant srv as Server (in smabo-app)
    participant web as smabo-web

    user-&gt;&gt;app: Turn the sensor button ON
    loop Each time a sensor value comes out
        app-&gt;&gt;srv: /imu/data, /gps/fix
        srv-&gt;&gt;web: Deliver
        Note over web: Shown in the "Sensors" tab
    end
    user-&gt;&gt;app: Turning it OFF stops sending
</pre>

: Visualizing the IMU and GPS {#fig-h75}

### Camera video (preview)

Video does not go through the server; it reaches the browser directly from the phone over WebRTC. The server relays only the connection setup (signaling) (@fig-g80).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)

    user-&gt;&gt;app: Turn "Camera" ON
    user-&gt;&gt;web: Click "Preview"
    web-&gt;&gt;srv: /webrtc/preview (enabled: true, peer)
    srv-&gt;&gt;app: /webrtc/preview
    app-&gt;&gt;srv: /webrtc/preview/offer (same peer)
    srv-&gt;&gt;web: /webrtc/preview/offer
    web-&gt;&gt;srv: /webrtc/preview/answer, /webrtc/preview/ice_candidate
    srv-&gt;&gt;app: /webrtc/preview/answer, /webrtc/preview/ice_candidate
    app--&gt;&gt;web: Camera video (WebRTC)
    Note over web: If no offer comes within 10 seconds, ask again
</pre>

: Camera video (preview) {#fig-g80}

## Audio processing

Guide: [Audio Processing](/guides/audioproc/)

### Speech recognition (on the phone, default)

@fig-k47 shows speech recognition (on the phone, default).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant app as smabo-app (face, sensors)
    participant srv as Server (in smabo-app)
    participant web as smabo-web

    user-&gt;&gt;app: Say "smabo"
    Note over app: Detect the wake word and make the eyes rainbow-colored
    user-&gt;&gt;app: Keep talking
    Note over app: Turn it into text with the phone's speech recognition
    app-&gt;&gt;srv: /speech_to_text (text)
    srv-&gt;&gt;web: /speech_to_text
    Note over web: Shown in "Recognized speech" in the "Face" tab
    opt An extension is connected and sending text is ON
        Note over srv: Also send /speech_to_text to the extension
    end
</pre>

: Speech recognition (on the phone, default) {#fig-k47}

When the LLM is on, the server also passes the same text to the LLM (see the diagrams in [the LLM guide](#llm)).

### Speech recognition (by an external service)

This is the flow when "Where speech is recognized" is "External service" (@fig-j32).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant app as smabo-app (face, sensors)
    participant srv as Server (in smabo-app)
    participant stt as Speech recognition service
    participant web as smabo-web

    user-&gt;&gt;app: Say "smabo" and keep talking
    Note over app: Record (ends after 1.5 seconds of silence)
    app-&gt;&gt;srv: /speech/audio (WAV)
    srv-&gt;&gt;stt: POST /audio/transcriptions (recording, model, language)
    alt Turned into text
        stt--&gt;&gt;srv: Text
        srv-&gt;&gt;web: /speech_to_text (text)
    else Failed
        stt--&gt;&gt;srv: Error
        srv-&gt;&gt;web: Failure notice (notice)
    end
</pre>

: Speech recognition (by an external service) {#fig-j32}

### Speech recognition (by an extension)

This is the flow when "Where speech is recognized" is "Send to an extension". While no extension is connected, the phone recognizes it (@fig-h8).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant app as smabo-app (face, sensors)
    participant srv as Server (in smabo-app)
    participant ext as Extension
    participant web as smabo-web

    user-&gt;&gt;app: Say "smabo" and keep talking
    Note over app: Record
    app-&gt;&gt;srv: /speech/audio (WAV)
    srv-&gt;&gt;ext: /speech/audio (id, data; the server adds the id)
    Note over ext: Turn the audio into text
    ext-&gt;&gt;srv: /speech_to_text (same id, text; error if it failed)
    Note over srv: Accept only one within 60 seconds
    srv-&gt;&gt;web: /speech_to_text
</pre>

: Speech recognition (by an extension) {#fig-h8}

### Speaking

@fig-m93 shows speaking.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)

    user-&gt;&gt;web: Enter a sentence and click "Speak"
    web-&gt;&gt;srv: /speech/say (id, text)
    srv-&gt;&gt;app: /speech/say
    alt "Read aloud" is ON
        app-&gt;&gt;srv: /speech/say/result accepted
        srv-&gt;&gt;web: accepted (same id)
        Note over app: Read it aloud (also show the sentence if "Speech bubble" is ON)
        app-&gt;&gt;srv: /speech/say/result succeeded
        srv-&gt;&gt;web: succeeded (same id)
    else OFF
        app-&gt;&gt;srv: /speech/say/result rejected (tts_off)
        srv-&gt;&gt;web: rejected (same id)
    end
</pre>

: Speaking {#fig-m93}

## Image processing

Guide: [Image Processing](/guides/imgproc/)

### Image recognition

@fig-g3 shows image recognition.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)

    user-&gt;&gt;app: Turn "Camera" ON
    user-&gt;&gt;web: Enable "Detection" and choose the mode and Min size
    web-&gt;&gt;srv: /vision/config/set (only the changed items)
    srv-&gt;&gt;app: /vision/config/set
    app-&gt;&gt;srv: /vision/config (settings after applying)
    srv-&gt;&gt;web: /vision/config
    loop Every capture_fps (at most 10 times a second)
        Note over app: Look for markers, colors, faces and QR codes in the camera image
        app-&gt;&gt;srv: /vision/detections (position and size)
        srv-&gt;&gt;web: /vision/detections
        opt Found a marker or QR code
            app-&gt;&gt;srv: /vision/markers (number, content)
            srv-&gt;&gt;web: /vision/markers
        end
    end
</pre>

: Image recognition {#fig-g3}

### Moving the eyes with recognition results

For neck and driving control, see the diagrams for [Head rotation](/architecture/design/guide-flows-transform/#head-rotation) and [Mobile robot](/architecture/design/guide-flows-transform/#mobile-robot) (@fig-f21).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)

    user-&gt;&gt;app: Change the face mode to "Follow"
    user-&gt;&gt;web: Enable eye control in "Action"
    web-&gt;&gt;srv: /vision/config/set
    srv-&gt;&gt;app: /vision/config/set
    loop Every detection
        Note over app: Convert the position of the largest object into a direction to look
        Note over app: Turn the eyes that way (all inside the app; /robot_face/look_at is not sent)
    end
</pre>

: Moving the eyes with recognition results {#fig-f21}

## Making the base parts

Guide: [Base Parts](/guides/base/). It is only making and assembling parts, so there is no communication.

@fig-robot-base is smabo after finishing this guide.

![The finished base parts. A phone showing blue eyes is attached to the front of the white body](/images/design/robots/base.png)

: The finished base parts: the phone attached to the front of the body box {#fig-robot-base}

## LLM

Guide: [LLM](/guides/llm/)

### LLM settings and "Try"

@fig-g33 shows LLM settings and "Try".

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant llm as LLM service

    user-&gt;&gt;web: Enter the kind, address, model and API key and "Save"
    web-&gt;&gt;srv: POST /llm/config
    srv--&gt;&gt;web: Saved settings (the API key is not returned, only its last 4 characters)
    user-&gt;&gt;web: Click "Try"
    web-&gt;&gt;srv: POST /llm/test
    srv-&gt;&gt;llm: A short conversation (with the get_status tool)
    llm--&gt;&gt;srv: Reply, tool calls
    srv--&gt;&gt;web: Result (whether it could talk and use tools)
    user-&gt;&gt;web: Turn "Use the LLM" ON
    web-&gt;&gt;srv: POST /llm/config {"enabled": true}
</pre>

: LLM settings and "Try" {#fig-g33}

### Talking by voice

Wherever speech is recognized, it is the same once it is text (the flow up to recognition is in the [Audio processing](#audio-processing) diagrams) (@fig-d49).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant app as smabo-app (face, sensors)
    participant srv as Server (in smabo-app)
    participant web as smabo-web
    participant llm as LLM service

    user-&gt;&gt;app: Say "smabo" and keep talking
    Note over app,srv: Speech recognition (phone, external service or extension)
    par Notice
        srv-&gt;&gt;web: /speech_to_text
    and LLM conversation (only when the LLM is ON)
        srv-&gt;&gt;llm: Conversation history and the list of usable tools
        opt The LLM chose a tool (up to max_steps times)
            llm--&gt;&gt;srv: Tool call
            Note over srv: Check permission and arguments, then run it
            srv-&gt;&gt;llm: Tool result
        end
        llm--&gt;&gt;srv: Reply text
        srv-&gt;&gt;app: /speech/say (read aloud)
        srv-&gt;&gt;web: /llm/response
    end
</pre>

: Talking by voice {#fig-d49}

### Talking in text (smabo-web)

@fig-d15 shows talking in text (smabo-web).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant llm as LLM service

    user-&gt;&gt;web: Enter a sentence in the "LLM" tab and "Send"
    web-&gt;&gt;srv: POST /llm/chat {"text", "speak"}
    srv-&gt;&gt;llm: Conversation history and the list of usable tools
    llm--&gt;&gt;srv: Reply text
    Note over srv: If speak is true, send /speech/say to smabo-app
    srv-&gt;&gt;web: /llm/response
    srv--&gt;&gt;web: 200 {"prompt", "via", "text", "ok"}
</pre>

: Talking in text (smabo-web) {#fig-d15}

### Talking in text (extension)

@fig-c75 shows talking in text (extension).

<pre class="mermaid">
sequenceDiagram
    participant ext as Extension
    participant srv as Server (in smabo-app)
    participant llm as LLM service

    ext-&gt;&gt;srv: /llm/prompt (id, text)
    srv-&gt;&gt;llm: Conversation history and the list of usable tools
    llm--&gt;&gt;srv: Reply text
    srv-&gt;&gt;ext: /llm/response (same id)
    opt The same id arrived again within 60 seconds of the reply
        ext-&gt;&gt;srv: /llm/prompt (same id)
        Note over srv: Not sent to the LLM
        srv-&gt;&gt;ext: /llm/response (the same reply as before)
    end
</pre>

: Talking in text (extension) {#fig-c75}

### Showing the camera

This is the flow when "Look through the camera" is allowed and smabo-app's camera is ON (@fig-h74).

<pre class="mermaid">
sequenceDiagram
    participant llm as LLM service
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)

    llm--&gt;&gt;srv: Tool look
    srv-&gt;&gt;app: /camera/snapshot (id)
    Note over app: Take one photo and shrink it to 768 px
    app-&gt;&gt;srv: /camera/snapshot/result (same id, JPEG)
    srv-&gt;&gt;llm: Photo
    llm--&gt;&gt;srv: Reply after seeing the photo
    Note over srv: The photo is not saved
</pre>

: Showing the camera {#fig-h74}

### Moving the robot

This is the flow of `move` when "Move the robot" is allowed (@fig-c59).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant llm as LLM service
    participant esp as smabo-mcu

    llm--&gt;&gt;srv: Tool move {"distance_m": 0.3}
    Note over srv: Check permission, range, and that no other tool is moving
    loop Every 50 ms, until the target distance
        srv-&gt;&gt;esp: /cmd_vel (up to 0.15 m/s)
        esp-&gt;&gt;srv: /odom, /joint_states, /scan
        Note over srv: Watch the distance traveled and obstacles ahead
    end
    opt Someone said "stop" partway, or operated smabo-web
        user-&gt;&gt;web: Operate
        web-&gt;&gt;srv: /cmd_vel
        Note over srv: Stop the tool
    end
    srv-&gt;&gt;esp: /cmd_vel (speed 0)
    srv-&gt;&gt;llm: Result (distance traveled, why it stopped)
</pre>

: Moving the robot {#fig-c59}

### Adding external tools

For the flow when canceling partway, see the diagram in [Tools from external programs](/architecture/design/llm/#tools-from-external-programs) (@fig-k49).

<pre class="mermaid">
sequenceDiagram
    participant ext as Extension
    participant srv as Server (in smabo-app)
    participant llm as LLM service

    ext-&gt;&gt;srv: /tools/list (id, list of tool definitions)
    srv-&gt;&gt;ext: /tools/status (same id, accepted names, reasons for refusal)
    llm--&gt;&gt;srv: Call to an added tool
    srv-&gt;&gt;ext: /tools/call (id, name, args)
    Note over ext: Run it
    ext-&gt;&gt;srv: /tools/result (same id)
    srv-&gt;&gt;llm: Result
</pre>

: Adding external tools {#fig-k49}

### Using it from outside LLM apps (MCP)

The conversation happens inside the outside app, and smabo provides only tools. It works even when "Use the LLM" is OFF (@fig-g37).

<pre class="mermaid">
sequenceDiagram
    participant host as Outside LLM app
    participant srv as Server (in smabo-app)
    participant app as smabo-app (face, sensors)

    host-&gt;&gt;srv: POST /mcp initialize
    srv--&gt;&gt;host: Server information
    host-&gt;&gt;srv: POST /mcp tools/list
    srv--&gt;&gt;host: List of usable tools
    host-&gt;&gt;srv: POST /mcp tools/call (e.g. say)
    Note over srv: Check permission and arguments
    srv-&gt;&gt;app: /speech/say
    app-&gt;&gt;srv: /speech/say/result
    srv--&gt;&gt;host: Tool result
</pre>

: Using it from outside LLM apps (MCP) {#fig-g37}
