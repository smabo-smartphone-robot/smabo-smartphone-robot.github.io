---
title: "Startup Procedure"
description: "Startup and connection procedures for each component (smabo-app / smabo-web / mcu / smabo-ros). Referenced from \"Operation\" sections in individual guides."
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

## smabo-app <-> smabo-mcu Connection Check

In the "smabo-mcu" box at the top of the smabo-app screen, the "WebSocket" lamp should turn green.

![The 'WebSocket' lamp turned green in the 'smabo-mcu' box at the top of the smabo-app screen](/images/app_mcu_connected_en.png)

## smabo-web <-> smabo-mcu Connection Check

In the "Config" tab, under "Microcontroller (smabo-mcu)" > "smabo-mcu connection check", click the "Ping" button next to "REST (web↔smabo-mcu)". If "OK" is displayed, the connection is working.

![REST connectivity check from smabo-web to smabo-mcu (OK)](/images/mcu_web_rest_ping_en.png)

## Launch smabo-ros

Launch smabo-ros on your PC.

```bash
cd ~/smabo-ros
```

```bash
SMABO_SERVER_URL=ws://smabo-app.local:9090 docker compose up
```

## Open smabo-ros's Control Screen

Open the following URL in a browser on the PC running smabo-ros.

```
http://localhost:9091/
```

*From another device, open `http://<the PC's address>:9091/`.

## smabo-app <-> Outside device (smabo-ros) Connection Check

Open smabo-web's connection check. If `smabo-ros-bridge` is listed under "Everyone connected", the connection is working.

!['smabo-ros-bridge' under 'Everyone connected' in smabo-web's connection check](/images/web_ext_connected_en.png)
