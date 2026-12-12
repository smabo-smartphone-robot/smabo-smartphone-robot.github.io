---
title: "Startup Procedure"
description: "Startup and connection procedures for each component (smabo-app / smabo-web / esp32 / smabo-ros). Referenced from \"Operation\" sections in individual guides."
---

**All devices (smartphone, PC, ESP32) must be connected to the **same network** before proceeding.**

## Launch smabo-app

First, launch smabo-app on your smartphone.

smabo-app is also the server that every other smabo component connects to. The server starts together with the app.

## Open smabo-web

smabo-app serves smabo-web. Open the following address in a browser on your PC:

```
http://smabo-app.local:9090/
```

:::note[If the page does not open]
The "Connections" section of smabo-app's settings screen shows smabo-web's address using the phone's IP address. Use that address if `smabo-app.local` does not work.
:::

## smabo-app <-> smabo-web Connection

When you open smabo-web, "Connected to smabo-app" should appear in the bottom-right corner.

![Connection status in the bottom-right of smabo-web](/images/web_app_connected_en.png)

## smabo-app <-> esp32 Connection

"ESP32 connected" should appear at the top of the smabo-app screen.

You can also check from smabo-web. In the "Config" tab, click the "Ping" button next to "WS (smabo-app↔ESP32)". If "OK" is displayed, the connection is working.

![WebSocket connectivity check from smabo-web to ESP32 (OK)](/images/esp32_web_ws_ping_en.png)

:::note[If the connection fails]
If the connectivity check above fails, verify the Wi-Fi settings in `config.json`. If any settings are incorrect, fix them and re-upload to the ESP32.
:::

## smabo-web <-> esp32 Connection

In the "Config" tab, click the "Ping" button next to "REST (web↔ESP32)". If "OK" is displayed, the connection is working.

![REST connectivity check from smabo-web to ESP32 (OK)](/images/esp32_web_rest_ping_en.png)

## Launch smabo-ros

Launch smabo-ros on your PC. Set `hub_url` to the address of smabo-app's server.

```bash
cd ~/smabo-ros
```

```bash
docker compose run --rm smabo-ros ros2 launch smabo_bringup bringup.launch.py hub_url:=ws://smabo-app.local:9090/
```

Once it is running, "External program connected" should appear at the top of the smabo-app screen.

## smabo-ros <-> smabo-web Connection

smabo-web's Navigation and Motion Plan tabs connect to smabo-ros directly.

1. In the tab's "ROS host" field, enter the address of the PC running smabo-ros (e.g. `192.168.1.10:9090`).
2. Press "Start SLAM" or "Start Navigation" in the Navigation tab, or "Start Motion Plan" in the Motion Plan tab, and smabo-web connects to smabo-ros automatically.

Once connected, the indicator turns green.

![Green indicator in smabo-web's Navigation tab after connecting to smabo-ros](/images/web_ros_connected_en.png)
