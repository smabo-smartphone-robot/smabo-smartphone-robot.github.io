---
title: "Navigation"
description: "Required setup: smabo-app + smabo-mcu + smabo-ros"
---

## Roadmap

This page is the guide for the 'Navigation' node on the roadmap below.

This guide assumes you have completed the [Encoder Mobile Robot](/en/guides/encmobile/) and [smabo-ros](/en/guides/smabo-ros/) guides.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="nav"
       aria-label="smabo build guide roadmap (Navigation highlighted)"></svg>
</div>

## Overview

This page explains how to implement the "Navigation" feature.

<br />

Specifically, you will:

- Run SLAM
    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav-slam-real.mp4" type="video/mp4"></video>
- Run navigation
    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav-goal-real.mp4" type="video/mp4"></video>

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"web","to":"app","transport":"ws","lines":["Manual speed"]},{"from":"ros","to":"app","transport":"ws","lines":["Speed commands"]},{"from":"app","to":"mcu","transport":"ws","lines":["Speed commands"]},{"from":"mcu","to":"app","transport":"ws","lines":["LiDAR scan","Odometry"]},{"from":"app","to":"ros","transport":"ws","lines":["LiDAR scan","Odometry"]}]' data-active="ros,app,mcu"
       aria-label="smabo system diagram (smabo-ros, smabo-app and smabo-mcu highlighted)"></svg>
</div>


## Required Parts

In addition to the parts from [Encoder Mobile Robot](/en/guides/encmobile/), you need the following.

:::note[Buying outside Japan]
The links go to shops in Japan and are only examples. These are common parts: search for the name or model number in the first column at a shop near you.
:::

| Part | Example (Japanese shop) | Notes |
| --- | --- | --- |
| LiDAR (LDROBOT LD19) | \- | \- |
| Breadboard-to-JST ZHR cable (4-pin, 1.5 mm pitch, single connector) | [link](https://www.marutsu.co.jp/GoodsDetail.jsp?salesGoodsCode=2238003) | Connects the LD19 to the ESP32 (not needed if it comes with your LD19) |

## 3D Printing Parts

Print the newly added parts on your 3D printer.

> Because slicer software varies by printer model, only key points are noted here rather than step-by-step slicer instructions.

<br />

Print the following parts oriented as shown in the images.

:::note[Printing tips]
- Orient convex protrusions sideways to prevent fractures at the base when attaching/detaching.
- Always enable support material.
:::

- smabo-hardware/stl/lidar/ld19/ld19\_base.stl
    ![3D-printed LD19 base ld19_base](/images/nav-print-ld19-base.png)

<br />

- smabo-hardware/stl/lidar/ld19/ld19\_stopper1.stl
    ![3D-printed LD19 stopper ld19_stopper1](/images/nav-print-ld19-stopper1.png)

<br />

- smabo-hardware/stl/lidar/ld19/ld19\_stopper2.stl
    ![3D-printed LD19 stopper ld19_stopper2](/images/nav-print-ld19-stopper2.png)

## Assembly

Assemble the required parts as shown in the video below.

Note: the video also includes parts printed in previous steps.

<p>
  <iframe src="/assembly_movie/smabo_DG01D-E_ld19.html" title="Navigation Assembly"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

## Wiring

:::caution[About the breadboard + rail]
Always <strong class="red">remove the + rail jumper wire that came with the SAD101</strong>.
Leaving it in may <strong class="red">damage the ESP32 and actuators</strong>.
![Remove the jumper wire from the middle of the breadboard](/images/mcu-breadboard-remove-jumper.png)
:::

<br />

Wire according to the tables below.

In the tables below, "Point A" and "Point B" are directly connected in the circuit.

### Battery

| Point A | Point B | Notes |
| --- | --- | --- |
| Battery box (+) | Breadboard + rail (<strong class="red">right</strong> side) | From here on, the right side is the 6 V rail |
| Battery box (-) | Breadboard - rail | \- |

### ESP32

| Point A | Point B | Notes |
| --- | --- | --- |
| ESP32 3.3V | Breadboard + rail (<strong class="red">left</strong> side) | From here on, the left side is the 3.3 V rail |
| ESP32 GND | Breadboard - rail | \- |

### TB6612FNG

| Point A | Point B | Notes |
| --- | --- | --- |
| TB6612FNG PWMA | ESP32 pin set in config.json `dc/pins/pwma` | Default pins:<br>- config.esp32-classic.json: GPIO 32<br>- config.esp32s3-devkitc1.json: GPIO 4 |
| TB6612FNG AIN2 | ESP32 pin set in config.json `dc/pins/ain2` | Default pins:<br>- config.esp32-classic.json: GPIO 33<br>- config.esp32s3-devkitc1.json: GPIO 5 |
| TB6612FNG AIN1 | ESP32 pin set in config.json `dc/pins/ain1` | Default pins:<br>- config.esp32-classic.json: GPIO 25<br>- config.esp32s3-devkitc1.json: GPIO 6 |
| TB6612FNG STBY | ESP32 pin set in config.json `dc/pins/stby` | Default pins:<br>- config.esp32-classic.json: GPIO 26<br>- config.esp32s3-devkitc1.json: GPIO 7 |
| TB6612FNG BIN1 | ESP32 pin set in config.json `dc/pins/bin1` | Default pins:<br>- config.esp32-classic.json: GPIO 27<br>- config.esp32s3-devkitc1.json: GPIO 15 |
| TB6612FNG BIN2 | ESP32 pin set in config.json `dc/pins/bin2` | Default pins:<br>- config.esp32-classic.json: GPIO 14<br>- config.esp32s3-devkitc1.json: GPIO 16 |
| TB6612FNG PWMB | ESP32 pin set in config.json `dc/pins/pwmb` | Default pins:<br>- config.esp32-classic.json: GPIO 12<br>- config.esp32s3-devkitc1.json: GPIO 17 |
| TB6612FNG VM | Breadboard + rail (<strong class="red">right</strong> side) | Motor power (6 V) |
| TB6612FNG VCC | Breadboard + rail (<strong class="red">left</strong> side) | Logic power (3.3 V) |
| TB6612FNG GND | Breadboard - rail | The TB6612FNG has three GND pins; connect all of them to the breadboard's - rail |

### DG01D-E

| Point A | Point B | Notes |
| --- | --- | --- |
| DG01D-E (left wheel) G | Breadboard - rail | \- |
| DG01D-E (left wheel) H1 | ESP32 pin set in config.json `encoder/left/b` | Default pins:<br>- config.esp32-classic.json: GPIO 21<br>- config.esp32s3-devkitc1.json: GPIO 42 |
| DG01D-E (left wheel) H2 | ESP32 pin set in config.json `encoder/left/a` | Default pins:<br>- config.esp32-classic.json: GPIO 19<br>- config.esp32s3-devkitc1.json: GPIO 41 |
| DG01D-E (left wheel) V | Breadboard + rail (<strong class="red">left</strong> side) | Encoder power (3.3 V); H1 and H2 also use this voltage |
| DG01D-E (left wheel) M+ | TB6612FNG A02 | \- |
| DG01D-E (left wheel) M- | TB6612FNG A01 | \- |
| DG01D-E (right wheel) G | Breadboard - rail | \- |
| DG01D-E (right wheel) H1 | ESP32 pin set in config.json `encoder/right/a` | Default pins:<br>- config.esp32-classic.json: GPIO 22<br>- config.esp32s3-devkitc1.json: GPIO 2 |
| DG01D-E (right wheel) H2 | ESP32 pin set in config.json `encoder/right/b` | Default pins:<br>- config.esp32-classic.json: GPIO 23<br>- config.esp32s3-devkitc1.json: GPIO 1 |
| DG01D-E (right wheel) V | Breadboard + rail (<strong class="red">left</strong> side) | Encoder power (3.3 V); H1 and H2 also use this voltage |
| DG01D-E (right wheel) M+ | TB6612FNG B02 | \- |
| DG01D-E (right wheel) M- | TB6612FNG B01 | \- |

### LD19

| Point A | Point B | Notes |
| --- | --- | --- |
| LD19 Tx | ESP32 pin set in config.json `lidar/rx` | Default pins:<br>- config.esp32-classic.json: GPIO 4<br>- config.esp32s3-devkitc1.json: GPIO 18 |
| LD19 PWM | Breadboard - rail | Rotation speed control input. Speed is not controlled externally, so tie it to GND to spin at the built-in speed control (10 Hz) |
| LD19 P5V | ESP32 5V | LiDAR power (5 V). <strong class="red">It does not run on 3.3 V, so connect it directly to the ESP32's 5V pin, not to the left side of the + rail</strong> |
| LD19 GND | Breadboard - rail | \- |

<br />

The wiring diagram for the ESP32-DevKitC (with the defaults in config.esp32-classic.json) is shown below.

![Wiring diagram for the LD19 LiDAR, the DG01D-E encoder motors and the ESP32](/fritzing/png/nav.png)

## Finished Result

The completed robot looks like this.

![The finished navigation robot with the LD19 LiDAR](/images/nav-complete.jpg)

## Operation

Check that everything works with the steps below.

### Startup Procedure

<a href="/en/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認,smabo-app---smabo-mcuの接続確認,smabo-web---smabo-mcuの接続確認,smabo-rosの起動,smabo-rosの操作画面を開く,smabo-app---外部端末smabo-rosの接続確認">Follow the startup procedure here</a>.

<br>

Then, in the 'Config' tab of smabo-web, enable:

- 'dc\_drive' and 'encoder' inside it
- 'lidar'

### Building a Map

This section explains how to run SLAM.

In the Navigation tab of smabo-ros's control screen, click 'Start Nav2' and wait until it shows 'Nav2 running, no map'.

In the 'Navigation/SLAM' tab of smabo-ros's control screen, click 'Start SLAM'.

![The Navigation/SLAM tab of smabo-ros's control screen, with the 'Start SLAM' button boxed in red](/images/nav-slam-start-en.png)



In smabo-web's 'Drive' tab, drive smabo with the controller to build the map.
  - If you place smabo-web ('Drive' tab) and smabo-ros's control screen ('Navigation' tab) side by side in the browser, you can check how the map is coming along while you drive smabo.

![smabo-web's 'Drive' tab on the left and the 'Navigation' tab of smabo-ros's control screen on the right, with the map being built shown in View](/images/nav-slam-drive-split-en.png)


When the map is finished, enter any map name and click 'Save'.

![The Navigation/SLAM tab of smabo-ros's control screen, with the map name field and the 'Save' button boxed in red](/images/nav-slam-save-en.png)


<br>

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav-slam-real.mp4" type="video/mp4"></video>

### Navigation

In the 'Navigation/Navigation' tab of smabo-ros's control screen, select the map you just built and click 'Start Navigation'.

![The Navigation/Navigation tab of smabo-ros's control screen, with the map name selector and the 'Start Navigation' button boxed in red](/images/nav-nav-start-en.png)


Click the 'Nav2 Goal' button in 'View'.

![The Navigation tab of smabo-ros's control screen, with the 'Nav2 Goal' button in View boxed in red](/images/nav-goal-button-en.png)

When you specify any position on the map, smabo starts driving toward it.
  - Arrow position: the goal position
  - Arrow direction: the direction smabo faces after reaching the goal

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav-goal-web.mp4" type="video/mp4"></video>

:::note
If smabo's position on the map drifts, you can correct it with 'Pose Estimate'.

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav-pose-estimate-web.mp4" type="video/mp4"></video>
:::

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav-goal-real.mp4" type="video/mp4"></video>

## Next

This page is one of the end points of the roadmap.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="nav"
       aria-label="smabo build guide roadmap (Navigation highlighted)"></svg>
</div>
