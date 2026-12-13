---
title: "Startup Procedure"
description: "Startup and connection procedures for each component (smabo-app / smabo-web / esp32 / smabo-ros). Referenced from \"Operation\" sections in individual guides."
---

**Connect the smartphone, PC and ESP32 to the "same network" before following the steps below.**

## Launch smabo-app

Launch smabo-app on your smartphone.


## Open smabo-web

Open the following address in a browser on your PC or another device:

```
http://smabo-app.local:9090/
```

### Open it directly from smabo-app

You can also open smabo-web from the "Open smabo-web" button in smabo-app.

![The "Open smabo-web" button on smabo-app's settings screen](/images/app_open_web.png)

:::note
smabo-app does not run in the background, but when you open smabo-web with the "Open smabo-web" button, smabo-web opens inside smabo-app, so the connection is kept.
:::

## smabo-app <-> smabo-web Connection Check

When you open smabo-web, "Connected to smabo-app" should appear in the bottom-right corner.

![Connection status in the bottom-right of smabo-web](/images/web_app_connected_en.png)

## smabo-app <-> esp32 Connection Check

"ESP32 connected" should appear at the top of the smabo-app screen.

!['ESP32 connected' at the top of the smabo-app screen](/images/app_esp32_connected_en.png)

## smabo-web <-> esp32 Connection Check

In the "Config" tab, under "ESP32 (smabo-esp32)" > "ESP32 connection check", click the "Ping" button next to "REST (web↔ESP32)". If "OK" is displayed, the connection is working.

![REST connectivity check from smabo-web to ESP32 (OK)](/images/esp32_web_rest_ping_en.png)

## Launch smabo-ros

Launch smabo-ros on your PC.

```bash
cd ~/smabo-ros
```

```bash
docker compose run --rm smabo-ros ros2 launch smabo_bringup bringup.launch.py hub_url:=ws://smabo-app.local:9090/
```

## smabo-app <-> Outside device (smabo-ros) Connection Check

Open smabo-web's connection check. If `smabo-ros-bridge` is listed under "Outside programs", the connection is working.

!['smabo-ros-bridge' under 'Outside programs' in smabo-web's connection check](/images/web_ext_connected_en.png)

## Open smabo-ros's Control Screen

To open smabo-ros's control screen (navigation and motion planning), open `http://localhost:9091/` in a browser on the PC running smabo-ros. From another device, open `http://<the PC's address>:9091/`.
