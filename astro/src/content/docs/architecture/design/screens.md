---
title: "Screen specifications"
description: "The list of screens in smabo-app, smabo-web, smabo-ros and smabo-sim, how you move between them, shared rules, and what each screen contains."
---

<div class="points">

**Summary**

- Screens live in four components: the phone's face (smabo-app), operation and settings (smabo-web), navigation and motion planning (smabo-ros), and the simulator (smabo-sim).
- Settings are gathered in smabo-web. smabo-app's settings screen holds only connections, language and the log.
- Only one browser can drive. Other browsers can only watch.

</div>

The screen specifications are written in this order: list of screens, how you move between them, shared rules, and what each screen contains (see [How to write screen design documents](https://www.issoh.co.jp/column/details/19788/)).
Usage procedures are in each guide.

Each screen is written in this order.

1. **Figure**: The screen with its parts numbered.
2. **Numbered table**: For each number, the part, its kind, what happens when operated, and the topics or APIs used.
3. **States**: What is shown that is not in the figure (when not connected, when unusable and so on).

The labels in the screenshots are in Japanese. The tables give the English labels the screens show when set to English.

## List of screens

@tbl-k54 lists the screens.

| ID | Component | Screen | Contents |
|---|---|---|---|
| A-01 | smabo-app | Face | Shows the eyes full screen. Connection status above, sensor switches and the settings button below |
| A-02 | smabo-app | Settings | Connection status, connections, opening smabo-web, language, log |
| A-03 | smabo-app | Face settings | List of expressions, and editing eye shape and color (landscape) |
| A-04 | smabo-app | smabo-web (in the app) | Opens smabo-web inside the app |
| W-00 | smabo-web | Overall frame | Header (connection, theme, language), workspace of tabs, control banner |
| W-01 | smabo-web | Face | Expressions, speech, gaze, recognized speech |
| W-02 | smabo-web | Sensors | IMU, GPS, LiDAR, range sensors, camera |
| W-03 | smabo-web | Drive | Controller, speed limit, odometry, wheels, trail |
| W-04 | smabo-web | Servo | Angle of each joint, enabled or limp, random motion |
| W-05 | smabo-web | Vision | What to find (mode), behaviors, detections |
| W-06 | smabo-web | LLM | Text conversation, and the record of voice conversations |
| W-07 | smabo-web | Config | Microcontroller and phone settings, LLM and permissions |
| W-08 | smabo-web | Log | Record of what was sent and received, filtering, sending by hand |
| R-01 | smabo-ros | Navigation | Map making (SLAM) and navigation, 3D view |
| R-02 | smabo-ros | Motion Plan | Arm goals, planning, execution, 3D view |
| S-01 | smabo-sim | `/view` | The simulator's 3D view and switching models |
| S-02 | smabo-sim | `/phone` | The simulated phone's screen and camera |

: List of screens {#tbl-k54}

## Moving between screens

@fig-e99 shows how you move between screens.

![smabo-app goes from the face screen to settings and face settings, and from settings to smabo-web. smabo-web shows tabs W-01 to W-08 inside the overall frame. smabo-ros switches between Navigation and Motion Plan with tabs](/images/design/screen-map.drawio.svg)

: Moving between screens {#fig-e99}

smabo-web moves by tabs. It is a single page, with no screen transitions.

## Shared rules

@tbl-h20 lists the shared rules.

| Item | Rule |
|---|---|
| Language | Japanese and English. smabo-app defaults to "Auto (phone language)" and smabo-web to "Auto (browser language)" |
| Theme | smabo-web has auto, light and dark. smabo-app has only a black background |
| Phone orientation | smabo-app is landscape (used as a face). smabo-web opened inside the app is portrait |
| Control | Only one browser can drive or move things. Other browsers show "(name) is driving. Watching only; STOP still works.", and "Take over" moves control |
| Stopping | Driving commands send 0 when a key is released or the window loses focus. Anyone can press STOP |
| Connection display | Bottom right in smabo-web, at the top of the face screen in smabo-app |
| When unusable | When something cannot be operated because a device is not connected, settings have not arrived yet and so on, the reason is shown and the button is disabled |
| Keeping state | What the user chose in smabo-web (tab layout, speed limit and so on) is restored after reloading ([Keeping state after reload](/architecture/design/web/#keeping-the-state-after-a-reload)) |
| Commands that return a result | After sending, "Waiting for the phone…" is shown, then replaced by done, stopped partway, or not run when the reply arrives |

: Shared rules {#tbl-h20}

## smabo-app

The figures show smabo-app running in the iOS Simulator (in Japanese).

### A-01 Face

<div class="annot">
<img src="/images/design/screens/app-face.png" alt="The smabo-app face screen. Status and buttons above the eyes; sensor switches and the talk button below" width="1568" height="721" />
<span class="pin" style="left:7.7%;top:2.8%">1</span>
<span class="pin" style="left:42.7%;top:13.6%">2</span>
<span class="pin" style="left:27.1%;top:23.6%">3</span>
<span class="pin" style="left:42.7%;top:23.6%">4</span>
<span class="pin" style="left:58.4%;top:23.6%">5</span>
<span class="pin" style="left:86.7%;top:13.6%">6</span>
<span class="pin" style="left:40.9%;top:64.8%">7</span>
<span class="pin" style="left:6.7%;top:87.7%">8</span>
<span class="pin" style="left:88.3%;top:87.7%">9</span>
<span class="pin" style="left:15.9%;top:48.5%">10</span>
</div>

@tbl-d97 lists A-01 Face.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Status bar | Display | Shows what is connected to the server (smabo-web, microcontroller, external programs) by name, with a lamp per connection. "Protocol mismatch" if the protocol numbers differ | — |
| 2 | Eye movement | Switch | "Random", which moves randomly, and "Follow", which looks where told. Both blink | `/robot_face/look_at` |
| 3 | Bubble | Switch | Whether to show received sentences as a speech bubble over the face | `/speech/say` |
| 4 | Speak | Switch | Whether to read received sentences aloud | `/speech/say` |
| 5 | LLM | Switch | Turns the LLM conversation on and off. Before turning it on, confirms that what is said is sent to the LLM and that it costs money. If not set up, says to set it up in smabo-web | `POST /llm/config` |
| 6 | Face settings | Button | Opens A-03 | — |
| 7 | Talk | Button | When pressed, listens without the wake word. Shows that it is listening while it listens | `/speech_to_text` |
| 8 | Sensor switches | Switch | Whether to use audio, camera, IMU and GPS, each | `/speech_to_text`, `/imu/data`, `/gps/fix` and so on |
| 9 | Settings | Button | Opens A-02 | — |
| 10 | Eyes | Display | smabo's eyes. Their shape and color change with the expression | `/robot_face/expression` |

: A-01 Face {#tbl-d97}

Depending on the settings, 1–9 hide when not touched for a while. Double-tapping the screen shows them again.

### A-02 Settings

<div class="annot portrait">
<img src="/images/design/screens/app-settings.png" alt="The smabo-app settings screen. Contents, connection status, connections, other settings, language" width="721" height="1568" />
<span class="pin" style="left:3.3%;top:17.2%">1</span>
<span class="pin" style="left:1.9%;top:26.1%">2</span>
<span class="pin" style="left:1.9%;top:48.3%">3</span>
<span class="pin" style="left:2.5%;top:75.1%">4</span>
<span class="pin" style="left:1.9%;top:81.9%">5</span>
<span class="pin" style="left:1.9%;top:98.5%">6</span>
</div>

@tbl-e98 lists A-02 Settings.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Contents | Link | Moves to each item below | — |
| 2 | Connection status | Display | What is connected now, with a lamp per connection (green: connected, red: no response) | — |
| 3 | Connections | Display | The server's state and the address to open smabo-web (hidden in the figure) | — |
| 4 | Open smabo-web | Button | Opens A-04. Sensors, image processing, odometry, voice and other settings are changed in smabo-web | — |
| 5 | Language | Select | Auto (phone language), English, 日本語 | — |
| 6 | Log | Display | The app's log | — |

: A-02 Settings {#tbl-e98}

### A-03 Face settings

<div class="annot">
<img src="/images/design/screens/app-face-settings.png" alt="The smabo-app face settings screen. Preview on the left; list of expressions and editing on the right" width="1568" height="721" />
<span class="pin" style="left:8.6%;top:5.5%">1</span>
<span class="pin" style="left:12.8%;top:37.3%">2</span>
<span class="pin" style="left:51.7%;top:22.5%">3</span>
<span class="pin" style="left:77.5%;top:22.5%">4</span>
<span class="pin" style="left:86.1%;top:22.5%">5</span>
<span class="pin" style="left:51.0%;top:34.4%">6</span>
<span class="pin" style="left:52.3%;top:74.9%">7</span>
<span class="pin" style="left:62.8%;top:74.9%">8</span>
<span class="pin" style="left:78.8%;top:74.9%">9</span>
<span class="pin" style="left:50.7%;top:86.7%">10</span>
</div>

@tbl-g2 lists A-03 Face settings.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Back | Button | Returns to A-01 | — |
| 2 | Preview | Display | The eyes of the selected expression | — |
| 3 | Expressions | Display | Heading of the list of expressions | — |
| 4 | Add | Button | Adds an expression | — |
| 5 | Restore templates | Button | Restores the list of expressions to the templates | — |
| 6 | List of expressions | Button | Selects the pressed expression. ● marks the current expression | — |
| 7 | Duplicate | Button | Copies the selected expression | — |
| 8 | Rename | Button | Renames the selected expression | — |
| 9 | Delete | Button | Deletes the selected expression | — |
| 10 | Editing | Display | The expression being edited. Below it, eye shape (round, arc, heart and so on) and color are changed. The left and right eyes can differ (a wink and so on) | — |

: A-03 Face settings {#tbl-g2}

### A-04 smabo-web (in the app)

Opens smabo-web from smabo-app's server. Its contents are the same as W-00 to W-08.

- Switching to a browser sends the app to the background, and the OS may stop the server. This screen is for using it with the app kept in front.
- It has "Close" and a reload button.

## smabo-web

### W-00 Overall frame

<div class="annot">
<img src="/images/design/screens/web-frame.png" alt="smabo-web's overall frame. Header at the top, tabs and workspace below" width="1280" height="900" />
<span class="pin" style="left:8.6%;top:1.8%">1</span>
<span class="pin" style="left:15.1%;top:1.8%">2</span>
<span class="pin" style="left:28.1%;top:1.8%">3</span>
<span class="pin" style="left:32.9%;top:1.8%">4</span>
<span class="pin" style="left:71.1%;top:1.8%">5</span>
<span class="pin" style="left:83.7%;top:1.8%">6</span>
<span class="pin" style="left:0.9%;top:8.4%">7</span>
<span class="pin" style="left:92.9%;top:7.7%">8</span>
</div>

@tbl-g19 lists W-00 Overall frame.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Connection checks | Button | Opens the list of what is connected ([fields](/architecture/design/topics/#serverclients)) | `/server/clients` |
| 2 | Server address | Input | smabo-app's host:port. Defaults to the address of the opened page | — |
| 3 | Connect / disconnect | Button | Connects to or disconnects from the server | WebSocket |
| 4 | Message count | Display | Messages received per second | — |
| 5 | Theme | Switch | Auto, light, dark | — |
| 6 | Language | Select | Auto (browser language), English, 日本語 | — |
| 7 | Tabs | Switch | Face, Sensors, Drive, Servo, Vision, LLM, Config, Log (W-01 to W-08) | — |
| 8 | Split panes | Button | Adds a pane to the right or below (up to 4). Panes are swapped by their handles and closed with × | — |

: W-00 Overall frame {#tbl-g19}

While connected, the header also shows the following (not in the figure).

- Stop: Pressing it stops the wheels and joints with `/emergency_stop`. While stopped, it shows "Emergency stop on" and a "Release the stop" button. It is a stop in software, not a safety device.
- Batteries: Shows received batteries by location, as remaining (%) or voltage. The phone's battery is shown as the phone. It disappears if nothing arrives for 3 minutes.

What is shown when not on screen in the figure.

- **Disconnected**: A field for the microcontroller's address also appears beside 2.
- **Control banner**: Driving or moving the arm shows a "You are driving" banner with "Release". When someone else is driving, "Take over" is shown.

### W-01 Face

<div class="annot">
<img src="/images/design/screens/web-face.png" alt="smabo-web's Face tab. Boxes for recognized speech, gaze control, expressions and speech" width="1280" height="900" />
<span class="pin" style="left:2.8%;top:15.8%">1</span>
<span class="pin" style="left:2.8%;top:30.1%">2</span>
<span class="pin" style="left:45.6%;top:59.9%">3</span>
<span class="pin" style="left:17.4%;top:70.9%">4</span>
<span class="pin" style="left:29.0%;top:70.9%">5</span>
<span class="pin" style="left:2.8%;top:74.6%">6</span>
<span class="pin" style="left:2.8%;top:85.4%">7</span>
<span class="pin" style="left:91.0%;top:85.4%">8</span>
</div>

@tbl-d16 lists W-01 Face.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Recognized speech | Display | Speech recognition text from the phone. Before anything arrives, "Nothing received yet" | `/speech_to_text` |
| 2 | Gaze control | Pad | Moving the dot moves the gaze (when the phone's eyes are set to Follow) | `/robot_face/look_at` |
| 3 | Recenter | Button | Returns the gaze to the center | `/robot_face/look_at` |
| 4 | Expression name | Input | The expression's name in the app | — |
| 5 | Set | Button | Sends the expression in 4 and shows the result | `/robot_face/expression`, `/robot_face/expression/result` |
| 6 | Expression candidates | Button | Sends the pressed expression. The candidates are the phone's list of expressions | `/robot_face/expression` |
| 7 | Speech text | Input | The sentence to read aloud | — |
| 8 | Say | Button | Sends 7 and shows the result of reading aloud | `/speech/say`, `/speech/say/result` |

: W-01 Face {#tbl-d16}

While image processing is moving the gaze, 2 is disabled and that is shown.

### W-02 Sensors

The dot beside each heading shows whether values are arriving.

<div class="annot">
<img src="/images/design/screens/web-sensors.png" alt="smabo-web's Sensors tab. Boxes for IMU, GPS, camera and LiDAR" width="1280" height="900" />
<span class="pin" style="left:4.3%;top:15.8%">1</span>
<span class="pin" style="left:28.2%;top:15.8%">2</span>
<span class="pin" style="left:26.7%;top:31.9%">3</span>
<span class="pin" style="left:52.0%;top:16.1%">4</span>
<span class="pin" style="left:63.1%;top:16.1%">5</span>
<span class="pin" style="left:75.9%;top:15.8%">6</span>
</div>

@tbl-j61 lists W-02 Sensors.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | IMU | Display | Attitude (roll, pitch, yaw), gyro, acceleration | `/imu/data` |
| 2 | GPS | Display | Latitude, longitude, altitude, accuracy | `/gps/fix` |
| 3 | Open in Google Maps | Button | Opens the current position in Google Maps | — |
| 4 | Camera | Display | WebRTC preview. "Preview is OFF" when stopped | `/webrtc/preview/*` |
| 5 | Preview | Button | Starts or stops the preview | `/webrtc/preview/offer` and so on |
| 6 | LiDAR | Display | Point plot, number of points, farthest, frame | `/scan` |

: W-02 Sensors {#tbl-j61}

When there are range sensors, a box with the `/range` values also appears. When nothing is in reach, it says so.
When `/sensor_values` arrives, the "Sensor values" box shows every value, per sender.

### W-03 Drive

<div class="annot">
<img src="/images/design/screens/web-drive.png" alt="smabo-web's Drive tab. Speed and position on the left, joystick in the middle, trail map on the right" width="1280" height="900" />
<span class="pin" style="left:2.8%;top:18.0%">1</span>
<span class="pin" style="left:2.8%;top:31.4%">2</span>
<span class="pin" style="left:2.8%;top:48.0%">3</span>
<span class="pin" style="left:17.0%;top:48.0%">4</span>
<span class="pin" style="left:2.8%;top:67.8%">5</span>
<span class="pin" style="left:2.8%;top:81.1%">6</span>
<span class="pin" style="left:1.6%;top:93.6%">7</span>
<span class="pin" style="left:33.5%;top:39.8%">8</span>
<span class="pin" style="left:61.8%;top:18.3%">9</span>
<span class="pin" style="left:91.8%;top:18.3%">10</span>
</div>

@tbl-d93 lists W-03 Drive.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Speed | Display | Straight and turning speed | `/odom` |
| 2 | Position | Display | x, y, θ | `/odom` |
| 3 | Wheels | Display | Speed and rotation of the left and right wheels | `/joint_states` |
| 4 | Reset | Button | Clears the display in 3 | — |
| 5 | Sent command | Display | The straight and turning values sent | `/cmd_vel` |
| 6 | Speed Limit | Slider | Limits for straight (m/s) and turning (rad/s). Restored after reloading | — |
| 7 | STOP | Button | Sends 0 to stop. Can be pressed without control | `/cmd_vel` |
| 8 | Controller | Joystick, keys | Drives by the direction and amount pushed. Also moves with W, A, S, D (arrow keys), and Space stops. Sends 0 when released | `/cmd_vel` |
| 9 | Trail Map | Display | The path driven | `/odom` |
| 10 | Clear | Button | Clears 9 | — |

: W-03 Drive {#tbl-d93}

While image processing is driving, that is shown.

- On bases that can move sideways (`max_lateral` in `/mobile_robot_info`), a "Sideways (hold)" button and the sideways speed sent are shown.
- On bases that cannot turn in place (`min_turning_radius`), turning in place is not sent, and the radius of the circle it can turn is shown.

### W-04 Servo

Joints are shown from `/joint_info` (the figure is connected to the simulator with the arm model).

<div class="annot">
<img src="/images/design/screens/web-servo.png" alt="smabo-web's Servo tab. Home button and a box per joint" width="1280" height="900" />
<span class="pin" style="left:1.6%;top:15.2%">1</span>
<span class="pin" style="left:4.3%;top:29.8%">2</span>
<span class="pin" style="left:2.8%;top:33.1%">3</span>
<span class="pin" style="left:2.8%;top:23.9%">4</span>
</div>

@tbl-g35 lists W-04 Servo.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Home | Button | Moves every joint to its initial angle | `/joint_trajectory` |
| 2 | Joint name | Display | The joint's name. Can be reordered by its handle | `/joint_info` |
| 3 | Angle | Slider | Moving it sends that angle. Below are the range and initial angle; to the right, the current angle and a home button for that joint only | `/joint_trajectory` |
| 4 | Unusable joints | Display | Joints that are not enabled (limp) are shown faded, with only the previous angle | `/joint_info` |

: W-04 Servo {#tbl-g35}

- When there are random motion groups, a field to choose whether to move each group randomly appears.
- When not connected to smabo-app or the microcontroller, or when no servos are set up, the reason is shown and it cannot be operated.
- Joints moved by speed (`command` is `velocity` in `/joint_info`; 360° servos and so on) show "↺" and "↻" turn buttons instead of the angle slider. While held, `/joint_command` is sent at half the maximum speed.

### W-05 Vision

Changing settings sends `/vision/config/set`, and the display is updated from the `/vision/config` the phone returns.

<div class="annot">
<img src="/images/design/screens/web-vision.png" alt="smabo-web's Vision tab. Boxes for detection, behaviors and detections" width="1280" height="900" />
<span class="pin" style="left:2.8%;top:15.8%">1</span>
<span class="pin" style="left:2.8%;top:19.8%">2</span>
<span class="pin" style="left:2.8%;top:24.4%">3</span>
<span class="pin" style="left:2.8%;top:29.0%">4</span>
<span class="pin" style="left:2.8%;top:38.4%">5</span>
<span class="pin" style="left:2.8%;top:52.3%">6</span>
<span class="pin" style="left:26.7%;top:15.8%">7</span>
<span class="pin" style="left:26.7%;top:24.9%">8</span>
<span class="pin" style="left:26.7%;top:29.4%">9</span>
<span class="pin" style="left:26.7%;top:33.8%">10</span>
<span class="pin" style="left:2.8%;top:59.7%">11</span>
</div>

@tbl-f99 lists W-05 Vision.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Detection | Box | Conditions for what to find. The camera's horizontal field of view (deg) is also entered here | `/vision/config/set` |
| 2 | Enabled | Check | Whether to detect | `/vision/config/set` |
| 3 | Mode | Select | Face, color, ArUco, QR. Fields for color or marker conditions appear to match the mode | `/vision/config/set` |
| 4 | Speak detected text | Check | Reads aloud the text of QR codes and the like | `/vision/config/set` |
| 5 | Detection rate | Slider | How many to process per second (smabo-app up to 10) | `/vision/config/set` |
| 6 | Min size | Slider | Nothing smaller than this is found | `/vision/config/set` |
| 7 | Behaviors | Box | What to move toward the direction found | — |
| 8 | Gaze | Check | Follow with the eyes | `/robot_face/look_at` |
| 9 | Servo follow | Check | Follow with the neck. When checked, fields for joints, directions and PID appear | `/joint_trajectory` |
| 10 | Drive follow | Check | Follow with the body. When checked, fields for target size, speed limit and PID appear | `/cmd_vel` |
| 11 | Detections | Display | Number found, and markers. "Preview" overlays boxes on the video | `/vision/detections`, `/vision/markers` |

: W-05 Vision {#tbl-f99}

When the phone's settings have not arrived yet, it shows only "Waiting for /vision/config from smabo-app…".

### W-06 LLM

LLM settings are in W-07.

<div class="annot">
<img src="/images/design/screens/web-llm.png" alt="smabo-web's LLM tab. On/off, input field, conversation record" width="1280" height="900" />
<span class="pin" style="left:1.9%;top:18.7%">1</span>
<span class="pin" style="left:1.9%;top:26.7%">2</span>
<span class="pin" style="left:85.7%;top:26.7%">3</span>
<span class="pin" style="left:92.0%;top:26.7%">4</span>
<span class="pin" style="left:1.9%;top:32.6%">5</span>
</div>

@tbl-m99 lists W-06 LLM.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Use the LLM | Check | Turns the conversation host on and off | `POST /llm/config` |
| 2 | Talk in text | Input | Sent with Enter. When off, it shows "Turn on “Use the LLM” first" and cannot be used | `POST /llm/chat` |
| 3 | Read aloud | Check | Whether the phone reads the reply aloud | — |
| 4 | Send | Button | Sends 2 | `POST /llm/chat` |
| 5 | Conversation | Display | Record of text and voice conversations | `/llm/response` |

: W-06 LLM {#tbl-m99}

### W-07 Config

Sections open and close. The figure shows all of them closed.

<div class="annot">
<img src="/images/design/screens/web-config.png" alt="smabo-web's Config tab. The four sections (microcontroller, phone, what the LLM and MCP may do, LLM) closed" width="1280" height="900" />
<span class="pin" style="left:1.7%;top:15.6%">1</span>
<span class="pin" style="left:3.9%;top:21.3%">2</span>
<span class="pin" style="left:1.7%;top:27.0%">3</span>
<span class="pin" style="left:1.7%;top:32.6%">4</span>
</div>

@tbl-k83 lists W-07 Config.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Microcontroller (smabo-mcu) | Section | Modes, servos, driving (dc_drive), LiDAR, advanced (pins, buses, Wi-Fi; saving restarts), whole settings (JSON). Connection checks (REST and WebSocket Ping) are here too | `/devices/smabo-mcu/…`, `/ping` |
| 2 | Phone (smabo-app) | Section | Camera, IMU, GPS, odometry, voice, screen buttons, face settings, expression editing, whole settings (JSON) | `/devices/smabo-app/…` |
| 3 | What the LLM and MCP may do | Section | Permission to move the body, look through the camera, and know the location | `/tools/config` |
| 4 | LLM (conversation and MCP) | Section | Kind, address, model, API key (input only), system prompt, limits. "Try" checks it | `/llm/config`, `/llm/test` |

: W-07 Config {#tbl-k83}

- Servo, driving and LiDAR values are sent together with "Save". Turning features on or off, and enabling or disabling servos, take effect at once.
- When the microcontroller's settings have not arrived yet, the reason and a button to set up Wi-Fi over Bluetooth are shown.
- When the microcontroller announces a battery driver, a "Batteries" section also appears.

### W-08 Log

<div class="annot">
<img src="/images/design/screens/web-log.png" alt="smabo-web's Log tab. Filter, pause, clear, log, and the field for sending by hand" width="1280" height="900" />
<span class="pin" style="left:1.6%;top:15.2%">1</span>
<span class="pin" style="left:80.3%;top:15.2%">2</span>
<span class="pin" style="left:87.0%;top:15.2%">3</span>
<span class="pin" style="left:91.6%;top:15.2%">4</span>
<span class="pin" style="left:1.6%;top:53.9%">5</span>
<span class="pin" style="left:92.1%;top:92.9%">6</span>
</div>

@tbl-j6 lists W-08 Log.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Filter | Input | Shows only entries containing the entered text | — |
| 2 | Pause | Button | Stops or resumes logging | — |
| 3 | Clear | Button | Clears the log | — |
| 4 | Count | Display | Number shown / number kept (up to 500) | — |
| 5 | Log | Display | What arrived and what was sent (`[SENT]`) | All topics |
| 6 | Send by hand | Input, button | Write JSON and send it with "Send" | The topic written |

: W-08 Log {#tbl-j6}

When a part problem (a warning or worse in `/diagnostics`) arrives or changes, it is shown in the log with a caution icon (triangle).

## smabo-ros

smabo-ros's control screen connects directly to rosbridge on the same PC ([smabo-ros](/architecture/design/smabo-ros/)).
The figures show it when not connected to rosbridge.

### R-01 Navigation

<div class="annot">
<img src="/images/design/screens/ros-nav.png" alt="smabo-ros's navigation screen. Controls on the left, map view on the right" width="1280" height="900" />
<span class="pin" style="left:10.4%;top:1.8%">1</span>
<span class="pin" style="left:1.0%;top:8.7%">2</span>
<span class="pin" style="left:1.1%;top:15.9%">3</span>
<span class="pin" style="left:1.0%;top:27.6%">4</span>
<span class="pin" style="left:1.0%;top:36.3%">5</span>
<span class="pin" style="left:70.9%;top:6.3%">6</span>
<span class="pin" style="left:79.2%;top:6.3%">7</span>
<span class="pin" style="left:89.1%;top:6.3%">8</span>
<span class="pin" style="left:96.2%;top:6.3%">9</span>
</div>

@tbl-m85 lists R-01 Navigation.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Screen switch | Tab | Navigation (R-01) and Motion Plan (R-02) | — |
| 2 | Connection status | Display | rosbridge's address and whether it is connected. When it cannot connect, shows the reason | rosbridge |
| 3 | SLAM / Navigation | Tab | Choose between making a map (SLAM) and moving on a made map (Navigation) | — |
| 4 | Map | Select | Saved maps. When there are none, it says to make one with SLAM | `/nav/…` services |
| 5 | Start Navigation | Button | Starts AMCL and navigation with the chosen map | `/nav/…` services |
| 6 | Pose estimate | Button | Press on the map to give the current position and heading | `/initialpose` |
| 7 | Nav2 Goal | Button | Press on the map to set the destination | Nav2 |
| 8 | Cancel goal | Button | Cancels the destination and stops | Nav2 |
| 9 | 3D | Switch | Shows the map in 3D. The robot model, map, costmaps, laser and so on can be shown or hidden per layer | — |

: R-01 Navigation {#tbl-m85}

The "SLAM" tab has "Start SLAM", a map name and "Save". Saving stops SLAM, and the map can then be used in the Navigation tab.

### R-02 Motion Plan

<div class="annot">
<img src="/images/design/screens/ros-plan.png" alt="smabo-ros's motion planning screen. Planning controls on the left, 3D view on the right" width="1280" height="900" />
<span class="pin" style="left:1.0%;top:8.7%">1</span>
<span class="pin" style="left:1.0%;top:24.3%">2</span>
<span class="pin" style="left:1.0%;top:35.2%">3</span>
<span class="pin" style="left:1.0%;top:46.1%">4</span>
<span class="pin" style="left:4.1%;top:72.1%">5</span>
<span class="pin" style="left:8.8%;top:72.1%">6</span>
<span class="pin" style="left:15.4%;top:72.1%">7</span>
<span class="pin" style="left:22.0%;top:72.1%">8</span>
<span class="pin" style="left:1.0%;top:80.1%">9</span>
<span class="pin" style="left:7.0%;top:82.4%">10</span>
<span class="pin" style="left:17.0%;top:81.6%">11</span>
<span class="pin" style="left:1.6%;top:89.3%">12</span>
<span class="pin" style="left:31.6%;top:8.7%">13</span>
</div>

@tbl-g92 lists R-02 Motion Plan.

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Connection status | Display | rosbridge's address and whether it is connected. "Connect" reconnects | rosbridge |
| 2 | Planning group | Select | The group of joints to move (an SRDF group) | MoveIt 2 |
| 3 | Goal pose | Button | Makes a named pose (SRDF) the goal. The goal can also be set by moving the end effector in 3D (position-only IK) | `/compute_ik` |
| 4 | Planning parameters | Input | Speed and acceleration scaling, planning time, number of attempts | MoveIt 2 |
| 5 | Plan | Button | Finds a path to the goal | `/plan_kinematic_path` |
| 6 | Execute | Button | Moves along the found path | `/execute_trajectory` |
| 7 | Plan & Execute | Button | Does 5 and 6 in a row | `/plan_kinematic_path`, `/execute_trajectory` |
| 8 | Stop | Button | Stops the motion | `/trajectory_execution_event` |
| 9 | Direct execute | Button | Sends the found path without going through MoveIt's execution (for rosbridge, which cannot use actions) | `/joint_trajectory` |
| 10 | Show planned path | Check | Whether to show the found path in 3D | — |
| 11 | Send goal directly | Button | Sends the goal angles as they are, without planning (not through MoveIt) | `/joint_trajectory` |
| 12 | Result | Display | Results of planning and execution | — |
| 13 | 3D view | Display | Current pose, goal, planned path | `/joint_states` and so on |

: R-02 Motion Plan {#tbl-g92}

## smabo-sim

These screens exist only in the simulator (port `--view-port`, default 8090).

### S-01 `/view`

A 3D view of the robot and world drawn with MuJoCo (only with `--engine mujoco`) (@tbl-f95).

| Part | Kind | When operated / contents |
|---|---|---|
| 3D view | Display | Drag to rotate, Shift or right-drag to pan, wheel to zoom |
| Model | Button | Switches the robot setup (phone only, base + phone, hand, head rotation, mobile robot, encoder mobile robot, robot arm, navigation) |
| Sway targets | Button | Sways the image processing targets (face, ArUco, QR, red ball) sideways |
| Follow robot, reset view, top view, +, − | Button | Changes the viewpoint |
| LiDAR points | Switch | Shows the LiDAR points |
| Phone screen | Link | Opens S-02 |

: S-01 `/view` {#tbl-f95}

### S-02 `/phone`

<div class="annot">
<img src="/images/design/screens/sim-phone.png" alt="smabo-sim's phone screen. Face, front camera, and the field for what to say" width="1280" height="900" />
<span class="pin" style="left:0.9%;top:3.2%">1</span>
<span class="pin" style="left:0.9%;top:36.1%">2</span>
<span class="pin" style="left:0.9%;top:46.4%">3</span>
<span class="pin" style="left:88.9%;top:42.8%">4</span>
<span class="pin" style="left:95.2%;top:42.8%">5</span>
</div>

@tbl-c14 lists the parts of S-02 (`/phone`).

| No. | Part | Kind | When operated / contents | Uses |
|---|---|---|---|---|
| 1 | Face | Display | The simulated phone's face (corresponding to smabo-app's A-01) | `/robot_face/*` |
| 2 | Front camera | Display | Video from the phone's front camera (only with `--engine mujoco`) | — |
| 3 | What to say | Input | Sent as text the phone heard | `/speech_to_text` |
| 4 | Send | Button | Sends 3 | `POST /phone/speech` |
| 5 | Record | Button | Records with the PC's microphone and sends it as audio data (an external program turns it into text) | `/speech/audio` |

: Parts of S-02 (`/phone`) {#tbl-c14}
