---
title: "Mobile Robot"
description: "Implement controller and image-processing driven mobile robot control using a TT motor and a universal caster."
---

## Roadmap

This page is the guide for the 'Mobile Robot' node on the roadmap below.

This guide assumes you have completed the [smabo-mcu](/en/guides/smabo-mcu/) setup.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="mobile"
       aria-label="smabo build guide roadmap (Mobile Robot highlighted)"></svg>
</div>

## Overview

This page explains how to implement the "Mobile Robot" feature.

<br />

Specifically, you will implement:

- Controller control of the mobile robot

    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/tt-motor-manual-control.mp4" type="video/mp4"></video>

- Image-processing based control of the mobile robot

    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/tt-motor-img-proc.mp4" type="video/mp4"></video>

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"app","to":"mcu","transport":"ws","lines":["Velocity command"]},{"from":"web","to":"app","transport":"ws","lines":["Velocity command","Image processing settings"]},{"from":"app","to":"web","transport":"webrtc","lines":["Image"]},{"from":"app","to":"web","transport":"ws","lines":["Image processing result"]},{"from":"web","to":"mcu","transport":"rest","lines":["smabo-mcu config"]}]'
       aria-label="smabo system architecture diagram (data flow for the mobile robot highlighted)"></svg>
</div>

## Required Parts

In addition to the parts from [smabo-mcu](/en/guides/smabo-mcu/), you need the following.

:::note[Buying outside Japan]
The links go to shops in Japan and are only examples. These are common parts: search for the name or model number in the first column at a shop near you.
:::

| Part | Example (Japanese shop) | Notes |
| --- | --- | --- |
| Tires for the toy DC motor | [link](https://www.amazon.co.jp/dp/B0GGBJ28H4) | Compatible tires are fine too. |
| TT motor | [link](https://www.amazon.co.jp/dp/B0F87YT715) | The version with connector pins is recommended — easier to plug into a breadboard and less likely to slip out.<br><br>Many compatible motors exist, but if the dimensions differ significantly from a [standard TT motor](https://docs.sunfounder.com/projects/3in1-kit/ja/latest/components/component_tt_motor.html), it may not mount correctly — please check carefully. |
| Universal caster S | [link](https://www.amazon.co.jp/dp/B0091GH8YU) | \- |

## 3D Printing Parts

Print the newly added parts on your 3D printer.

> The software used to drive a 3D printer varies by model, so this section only covers the key points rather than exact settings.

<br />

Print the following parts in the orientation shown.

:::note[Printing notes]
- Print protruding features sideways so they don't snap off at the base when attaching/detaching parts
- Always print with supports turned ON
:::

- smabo-hardware/stl/mobile\_robot/dc\_motor\_caster.stl

    <br />

    ![3D-printed mobile robot part dc_motor_caster](/images/mobile-print-dc-motor-caster.png)

<br />

- smabo-hardware/stl/mobile\_robot/tt\_motor/tt\_motor\_bottom.stl

    <br />

    ![3D-printed mobile robot part tt_motor_bottom](/images/mobile-print-tt-motor-bottom.png)

<br />

- smabo-hardware/stl/mobile\_robot/tt\_motor/tt\_motor\_stopper1.stl × 2
    - Print two — one for each motor (left/right).

        <br />

        ![3D-printed TT motor stopper tt_motor_stopper1](/images/mobile-print-tt-motor-stopper1.png)

<br />

- smabo-hardware/stl/mobile\_robot/tt\_motor/tt\_motor\_stopper2\_LR.stl
    - Print one — the left and right stoppers are joined into a single part.

        <br />

        ![3D-printed TT motor stopper tt_motor_stopper2_LR](/images/mobile-print-tt-motor-stopper2-LR.png)

## Assembly

Assemble the required parts as shown in the video below.

※ The video also includes parts printed in earlier guides.

<p>
  <iframe src="/assembly_movie/smabo_tt_motor.html" title="Mobile Robot Assembly"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

:::note[Assembly tips]
The assembly video doesn't show how to attach the TT motors and the universal caster S, so the steps are described below.

<br />

First, attach the universal caster S to "dc\_motor\_caster.stl" as shown below.<br />
![dc_motor_caster before attaching the caster](/images/dc-motor-caster-before.jpg) ![dc_motor_caster with the caster attached](/images/dc-motor-caster-after.jpg)

<br />

Next, secure the TT motors to "tt\_motor\_bottom.stl" using "tt\_motor\_stopper1.stl" and "tt\_motor\_stopper2\_LR.stl".<br />
![TT motors fixed with tt_motor_stopper parts](/images/tt-motor-assemble.jpg)
:::

## Wiring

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

### TT motor

| Point A | Point B | Notes |
| --- | --- | --- |
| TT motor (left wheel) terminal 1 | TB6612FNG A01 | \- |
| TT motor (left wheel) terminal 2 | TB6612FNG A02 | If the wheel turns the wrong way, swap terminals 1 and 2 |
| TT motor (right wheel) terminal 1 | TB6612FNG B02 | \- |
| TT motor (right wheel) terminal 2 | TB6612FNG B01 | If the wheel turns the wrong way, swap terminals 1 and 2 |

<br />

The wiring diagram for the ESP32-DevKitC (with the defaults in config.esp32-classic.json) is shown below (the breadboard alone doesn't have enough holes, so the TB6612FNG is wired on a mini breadboard).

![Wiring diagram for TT motors with the TB6612FNG driver and ESP32](/fritzing/png/tt-motor.png)

:::note[TB6612FNG wiring tip 1]
The TB6612FNG has each pin's role printed on the back — check it carefully before wiring.

※ Of course, once plugged into the breadboard the pin positions are mirrored left-right compared to viewing the back side — keep that in mind.<br />
![Pin layout on the back of the TB6612FNG motor driver](/images/mobile-tb6612fng-backside.png)<br />
[Reference image: TB6612FNG dual motor driver (max 1.2A continuous) (Switch Science)](https://www.switch-science.com/products/385)
:::

:::note[TB6612FNG wiring tip]
For the TB6612FNG's PWMA–PWMB pins, if you set the corresponding ESP32-side pins to be consecutive, you can

- handle all 7 jumper wires as a single bundle instead of stripping/routing them one by one

which keeps the wiring much tidier.

![TB6612FNG wired on a mini breadboard](/images/TB6612FNG-wiring.jpg)
:::

## Finished Result

The finished robot from this guide looks like this:<br />
![Completed mobile smabo driven by TT motors](/images/smabo-tt-motor.jpg)

## Operation

### Startup Procedure

Follow the steps in <a href="/en/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認,smabo-app---smabo-mcuの接続確認,smabo-web---smabo-mcuの接続確認">this startup procedure</a>.

Then open the "Config" tab in smabo-web.

### Enabling the DC Motor

In the smabo-web "Config" tab, enable:

- "Modes/dc\_drive"

![Enabling Modes/dc_drive in the smabo-web Config tab](/images/mobile-config-dc-drive-enable-en.png)

### Manual Control

This section explains controller-based control.

You can control smabo's mobile robot using the controller on the "Drive" tab.

![Drive controller in the smabo-web Drive tab](/images/mobile-web-drive-tab-en.png)

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/tt-motor-manual-control.mp4" type="video/mp4"></video>

### Image-Processing Control

This section explains image-processing based control.

#### smabo-app Settings

Turn on the **Camera** button at the bottom of smabo-app's screen.

![The Camera button at the bottom of smabo-app's screen](/images/app-camera-button-en.png)

<br>

This time the phone processes the images and passes on the results, so in smabo-web's **Config** tab, under **Phone (smabo-app)** > **Camera**, turn on (this is the default)
- Image processing results (/vision/\*)

![Phone (smabo-app) > Camera > Send outside in smabo-web's Config tab](/images/app-settings-vision-results-en.png)

:::note
If you turn on **Video (WebRTC)**, the video is sent to a program outside the phone (such as one on a PC), which can then process it.
:::

#### smabo-web Settings

In the "Vision" tab's "Detection" section:

- enable "Enabled", and
- set any recognition mode (here, "color" mode is configured to recognize a blue object)

![Setting smabo-web to detect an object of a chosen color](/images/neck-vision-detection-en.png)

<br />

Next, under "Behaviors",

- enable "Drive follow".

![Enabling Drive follow in Behaviors](/images/mobile-vision-drive-follow-enable-en.png)

<br />

In Drive follow mode, the mobile robot moves forward/backward so that the recognized object's apparent size (as seen by the camera) matches the "Target size" (you can check the exact size via the blue box in the preview screen).

![Checking the target size with the blue frame in preview](/images/mobile-vision-target-size-preview.png)

<br />

Once configured, bring the recognition target in front of the smartphone camera and smabo's mobile robot will move to follow it.

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/tt-motor-img-proc.mp4" type="video/mp4"></video>

## Next

Next, we'll cover the following node on the roadmap:

- [Encoder Mobile Robot](/en/guides/encmobile/)

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="encmobile"
       aria-label="smabo build guide roadmap (next: Encoder Mobile Robot highlighted)"></svg>
</div>
