---
title: "Encoder Mobile Robot"
description: "Required setup: smabo-app + smabo-mcu"
---

## Roadmap

This page is the guide for the 'Encoder Mobile Robot' node on the roadmap below.

This guide assumes you have completed the [Mobile Robot](/en/guides/mobile/) guide.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="encmobile"
       aria-label="smabo build guide roadmap (Encoder Mobile Robot highlighted)"></svg>
</div>

## Overview

This page explains how to implement the "Encoder Mobile Robot" feature.

<br />

Specifically, you will:

- Estimate the distance traveled with encoder DC motors (odometry)
    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/encmobile-drive-real.mp4" type="video/mp4"></video>

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"web","to":"app","transport":"ws","lines":["Velocity command"]},{"from":"app","to":"mcu","transport":"ws","lines":["Velocity command"]},{"from":"mcu","to":"app","transport":"ws","lines":["Odometry","Wheel speed"]},{"from":"app","to":"web","transport":"ws","lines":["Odometry"]},{"from":"web","to":"mcu","transport":"rest","lines":["smabo-mcu config"]}]' data-active="web,app,mcu"
       aria-label="smabo system diagram (smabo-web, smabo-app and smabo-mcu highlighted)"></svg>
</div>


## Required Parts

In addition to the parts from [Mobile Robot](/en/guides/mobile/), you need the following.

:::note[Buying outside Japan]
The links go to shops in Japan and are only examples. These are common parts: search for the name or model number in the first column at a shop near you.
:::

| Part | Example (Japanese shop) | Notes |
| --- | --- | --- |
| Hobby metal gearmotor with encoder (DG01D-E) | [link](https://www.switch-science.com/products/6374) | Used instead of the TT motors from "Mobile Robot" (2 pcs) |

## 3D Printing Parts

Print the newly added parts on your 3D printer.

> Because slicer software varies by printer model, only key points are noted here rather than step-by-step slicer instructions.

<br />

Print the following parts oriented as shown in the images.

:::note[Printing tips]
- Orient convex protrusions sideways to prevent fractures at the base when attaching/detaching.
- Always enable support material.
:::

- smabo-hardware/stl/mobile\_robot/DG01D-E/DG1D-E\_bottom.stl
    ![3D-printed encoder mobile robot part DG1D-E_bottom](/images/encmobile-print-DG1D-E-bottom.png)

<br />

- smabo-hardware/stl/mobile\_robot/DG01D-E/DG01D-E\_stopper1\_L.stl
    ![3D-printed left motor stopper DG01D-E_stopper1_L](/images/encmobile-print-DG01D-E-stopper1-L.png)

<br />

- smabo-hardware/stl/mobile\_robot/DG01D-E/DG01D-E\_stopper1\_R.stl
    ![3D-printed right motor stopper DG01D-E_stopper1_R](/images/encmobile-print-DG01D-E-stopper1-R.png)

<br />

- smabo-hardware/stl/mobile\_robot/DG01D-E/DG01D-E\_stopper2\_LR.stl
    ![3D-printed motor stopper DG01D-E_stopper2_LR](/images/encmobile-print-DG01D-E-stopper2-LR.png)

## Assembly

Assemble the required parts as shown in the video below.

Note: the video also includes parts printed in previous steps.

<p>
  <iframe src="/assembly_movie/smabo_DG01D-E.html" title="Encoder Mobile Robot Assembly"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

:::note[Assembly tips]
The assembly video does not show how to attach the DG01D-E motors and the universal caster S, so the steps are described here.

First, attach the universal caster S to "dc\_motor\_caster.stl" as shown below.
![dc_motor_caster before attaching the caster](/images/dc-motor-caster-before.jpg)
![dc_motor_caster with the caster attached](/images/dc-motor-caster-after.jpg)

Next, fix the DG01D-E motors to "DG1D-E\_bottom.stl" using "DG01D-E\_stopper1\_L.stl", "DG01D-E\_stopper1\_R.stl" and "DG01D-E\_stopper2\_LR.stl".

![DG1D-E_bottom with the DG01D-E motors fixed by DG01D-E_stopper1_L, stopper1_R and stopper2_LR](/images/encmobile-dg01de-fixed.jpg)

:::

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

<br />

The wiring diagram for the ESP32-DevKitC (with the defaults in config.esp32-classic.json) is shown below.

![Wiring diagram for the DG01D-E encoder motors and the ESP32](/fritzing/png/encmobile.png)

:::note[Wiring tips]
From the top, the DG01D-E cable is in this order:
- G (GND)
- H1 (encoder)
- H2 (encoder)
- V (encoder power)
- M+ (motor)
- M- (motor)

<br />

However, the colors of the included cable seem to differ between units, so
- <strong class="red">do not trust the cable colors</strong>; check the order as seen from the direction in the image below

Note: connecting it in reverse order may damage the DG01D-E.

![DG01D-E with the cable plugged in, seen from the direction to check the cable order](/images/encmobile-dg01de-cable.jpg)
:::

## Finished Result

The completed robot looks like this.

![The finished encoder mobile robot](/images/encmobile-complete.jpg)

## Operation

Check that everything works with the steps below.

### Startup Procedure

<a href="/en/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認,smabo-app---smabo-mcuの接続確認,smabo-web---smabo-mcuの接続確認">Follow the startup procedure here</a>.

Then open the 'Config' tab in smabo-web.

### Enabling Encoder Drive

In the 'Config' tab of smabo-web, enable:

- 'dc\_drive', and
- 'encoder' inside 'dc\_drive'

![Enabling dc_drive and the encoder inside it in the smabo-web Config tab](/images/encmobile-config-encoder-enable-en.png)

### Checking It Works

In the 'Drive' tab, drive smabo with the controller. It works if:
- the 'Position' values and the track in the 'Trail Map' change to follow smabo's actual position

![Position and Trail Map in the smabo-web Drive tab](/images/encmobile-drive-odom-en.png)

<br />

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/encmobile-drive-real.mp4" type="video/mp4"></video>

## Next

Next, the following node on the roadmap is explained:

- [Navigation](/en/guides/nav/)

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="nav"
       aria-label="smabo build guide roadmap (next: Navigation highlighted)"></svg>
</div>
