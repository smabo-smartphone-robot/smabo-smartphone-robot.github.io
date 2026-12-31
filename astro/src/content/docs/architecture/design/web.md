---
title: "smabo-web"
description: "How the control and settings screens (browser) are built inside."
---

<div class="points">

**Summary**

- smabo-web is served from the phone, so opening the address is all it takes.

</div>

Its role and how it connects are in [Component roles](/architecture/design/components/). This page describes how it is built inside.
The tabs are Face / Sensors / Drive / Servo / Vision / LLM / Config / Log.

- **How settings are sent**: In the Config tab, the microcontroller's servo, driving and LiDAR values are sent together when "Save" is pressed. Turning features on or off and enabling or disabling servos take effect at once.
- **Joints**: The Servo tab and the image processing follow targets use the joint list `/joint_info`, not the microcontroller's settings.
- **LLM tab**: Handles text conversation and the record of voice conversation.
- **Scope**: These are the screens for smabo itself (smabo-app, smabo-mcu). ROS matters and other programs' screens are not handled.
- **What is connected**: "What is connected" under "Connection" shows the list the server sends on `/server/clients` ([fields](/architecture/design/topics/#serverclients)).
- **Wi-Fi setup**: Wi-Fi settings can also be sent to the microcontroller over Bluetooth (Web Bluetooth, Improv).

## Code structure

@fig-k92 shows smabo-web's three layers.

![smabo-web has three layers inside. The screens (workspace, tabs, components) use the state (useServer and serverHandlers in store/). The communication layer (WebSocket in ws/server.ts, HTTP in ws/mcu.ts and others, camera video in rtc/webrtc.ts) connects to the server, and ble/improv.ts connects to the microcontroller over Bluetooth](/images/design/web-parts.drawio.svg)

: smabo-web's three layers {#fig-k92}

@tbl-e13 lists what each layer contains and its files.

| Layer | What | Files (under `src/`) |
|---|---|---|
| Screens | The workspace (split a pane right or down, swap, resize; up to four; stacked vertically below 768 px), the eight tabs, and components such as the joystick, the LiDAR view and the driven path | `workspace/`, `tabs/`, `tabs/config/`, `components/` |
| State | The connection state and the values received (one zustand store). Incoming messages are received by `serverHandlers.ts`, and `convert.ts` turns them into the form the screens use (quaternions into roll, pitch and yaw in degrees, and so on) | `store/` |
| Communication | WebSocket to the server (rosbridge greeting, reconnecting every 3 seconds), REST for settings, the LLM, speech recognition and tool permissions, the camera video, Wi-Fi setup over Bluetooth | `ws/`, `rtc/webrtc.ts`, `ble/improv.ts` |
| Other | State kept across reloads, the theme, the screen text | `hooks/`, `theme.ts`, `i18n/` |

: What each layer contains, and its files {#tbl-e13}

The Config tab's sections ([W-07 Config](/architecture/design/screens/#w-07-config)) map to files as follows (@tbl-h78).

| Section | Files (under `src/tabs/config/`) |
|---|---|
| Microcontroller | `ServoTable.tsx`, `RandomGroupSettings.tsx` (servos), `McuDraft.tsx`, `mcuForm.ts` (the values sent by "Save", and why they cannot be saved) |
| Microcontroller connection check | `McuCommCheck.tsx`. REST is `GET /config`, WebSocket is `/ping` → `/pong` |
| Wi-Fi setup over Bluetooth | `ImprovWifiSetup.tsx` |
| Phone | `PhoneSettings.tsx`, `SpeechRecognition.tsx` (speech recognition), `ExpressionEditor.tsx` (expressions; builds the form from `GET /face/schema`) |
| LLM | `LlmSettings.tsx`, `llmForm.ts`, `draft.tsx` (input not sent until "Save") |
| What the LLM and MCP are allowed | `ToolPermissions.tsx` (`/tools/config`) |

: The Config tab's sections and files {#tbl-h78}

## Driving keys (Drive tab)

Speed commands are sent only while an arrow key is held, and a stop (speed 0) is sent at once **when the key is released** (or the window loses focus).
A short press never keeps it going until the microcontroller's dead man (`dc.cmd_timeout`).

## How the joystick responds

How far the stick is pushed becomes a fraction of the speed (`components/joystickCurve.ts`).
The 10 % around the center is 0, and outside that it follows a squared curve. A small push moves slowly, and pushing to the edge gives the top speed.

The keys (W/A/S/D and the arrow keys) are the same as pushing the stick all the way in the direction of the keys held.
The formula is in [Calculations](/architecture/design/algorithms/#how-the-joystick-responds).

## Keeping the state after a reload

Even after the page is reloaded, what the user chose is restored from the browser's `localStorage`.
"Momentary state" such as measurements, the connection state and whether something is running is not saved (@fig-j16).

![Screen input, selections and open/closed states are saved to localStorage with usePersistentState, and restored after checking their types when opened. Broken values become the defaults](/images/design/web-state.drawio.svg)

: How state is kept {#fig-j16}

@tbl-c42 lists what is saved and its keys.

| What is saved | Key |
|---|---|
| Where the server (smabo-app) and microcontroller are | `smabo-server-host`, `smabo-mcu-host` |
| Drive speed limits | `smabo-ui:drive.*` |
| Face expression name and speech history, Log filter and send box, expression editor selection | `smabo-ui:face.*`, `smabo-ui:log.*`, `smabo-ui:expr.*` |
| Whether LLM replies are read aloud | `smabo-ui:llm.*` |
| Open/closed state of each Config section | `smabo-ui:details.*` |
| Language, theme, tab layout | `smabo-web.lang`, `smabo-web.theme`, `smabo-web.workspace` |
| Card order in Sensors, Drive, Servo and Config, Servo joint angles | `smabo-sensors-order`, `smabo-drive-order`, `smabo-arm-order`, `smabo-config-servos-order`, `smabo-arm-angles` |

: What is saved, and its keys {#tbl-c42}
