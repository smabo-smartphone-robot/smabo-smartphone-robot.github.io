---
title: "Head Rotation (Neck)"
description: "Head rotation with an MG996R servo. Implement head rotation driven by a controller, by random motion, and by image processing."
---

## Roadmap

This page is the guide for the 'Head Rotation (Neck)' node on the roadmap below.

This guide assumes you have completed the [smabo-mcu](/en/guides/smabo-mcu/) setup.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="neck"
       aria-label="smabo build guide roadmap (Head Rotation highlighted)"></svg>
</div>

## Overview

This page explains the Head Rotation (Neck) feature.

<br />

Specifically, you will implement:

- Manual controller control

    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/smabo-neck-manual.mp4" type="video/mp4"></video>

- Random motion control

    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/smabo-neck-random.mp4" type="video/mp4"></video>

- Image-recognition-based head tracking

    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/smabo-neck-img-proc.mp4" type="video/mp4"></video>

<br />

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"web","to":"app","transport":"ws","lines":["Servo control values","Image processing settings"]},{"from":"app","to":"mcu","transport":"ws","lines":["Servo control values"]},{"from":"web","to":"mcu","transport":"rest","lines":["smabo-mcu config"]},{"from":"app","to":"web","transport":"webrtc","lines":["Camera feed"]},{"from":"app","to":"web","transport":"ws","lines":["Image processing result"]}]' data-active="web,app,mcu"
       aria-label="smabo system diagram (Head Rotation highlighted)"></svg>
</div>

## Required Parts

In addition to the parts from [smabo-mcu](/en/guides/smabo-mcu/), you need the following.

:::note[Buying outside Japan]
The links go to shops in Japan and are only examples. These are common parts: search for the name or model number in the first column at a shop near you.
:::

| Part | Example (Japanese shop) | Notes |
| --- | --- | --- |
| MG996R × 2 | [link](https://akizukidenshi.com/catalog/g/g112534/) | Compatible alternatives OK, but if the horn size differs from the genuine part, the printed parts will not fit well.<br>In that case, you may need to trim the horn or modify the 3D model. |


## 3D Printing Parts

Print the newly added parts on your 3D printer.

> Because slicer software varies by printer model, only key points are noted here rather than step-by-step slicer instructions.

<br />

Print the following parts oriented as shown in the images.

:::note[Printing tips]
- Orient convex protrusions sideways to prevent fractures at the base when attaching/detaching.
- Always enable support material.
:::

<br />

- smabo-hardware/stl/neck/mg996r/pan\_stand\_left.stl

    ![pan_stand_left](/images/neck-print-pan-stand-left.png)

<br />

- smabo-hardware/stl/neck/mg996r/pan\_stand\_right.stl

    ![pan_stand_right](/images/neck-print-pan-stand-right.png)

<br />

- smabo-hardware/stl/neck/mg996r/pan\_plate\_top.stl

    ![pan_plate_top](/images/neck-print-pan-plate-top.png)

<br />

- smabo-hardware/stl/neck/mg996r/tilt\_post.stl

    ![tilt_post](/images/neck-print-tilt-post.png)

<br />

- smabo-hardware/stl/neck/mg996r/tilt\_holder\_bottom.stl

    ![tilt_holder_bottom](/images/neck-print-tilt-holder-bottom.png)

<br />

- smabo-hardware/stl/neck/mg996r/tilt\_holder\_top.stl

    ![tilt_holder_top](/images/neck-print-tilt-holder-top.png)

<br />

- smabo-hardware/stl/neck/mg996r/tilt\_horn\_lid.stl

    ![tilt_horn_lid](/images/neck-print-tilt-horn-lid.png)

<br />

- smabo-hardware/stl/neck/mg996r/tilt\_holder\_side.stl

    ![tilt_holder_side](/images/neck-print-tilt-holder-side.png)

## Assembly

Assemble the required parts as shown in the video below.

Note: the video also includes parts printed in previous steps.

<p>
  <iframe src="/assembly_movie/neck.html" title="Neck Assembly"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

:::note[Assembly tips]
The assembly video does not show how to attach the MG996R servo, so the steps are described here.

The range of motion of the neck is shown below; use it as a reference while assembling.
The neck turns left and right (head_pan) from -90° to +90°, and up and down (head_tilt) from -10° to +10°.
<p>
  <iframe src="/assembly_movie/neck_joint_range.html" title="Neck Range of Motion"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

<br />

First, fix the MG996R between pan\_stand\_left and pan\_stand\_right as shown below.

![The MG996R fixed between pan_stand_left and pan_stand_right](/images/neck-create-1.png)

<br />

Then put pan\_plate\_top over it from the top and fit the horn in (no tools are needed, but you may also fix the horn to the servo with the screws included with the MG996R).

![pan_plate_top put on, with the servo horn fitted in](/images/neck-create-2.png)

<br />

Next, attach a servo horn to tilt\_post and a servo to tilt\_holder\_bottom, and fix them with tilt\_holder\_top and tilt\_horn\_lid.

![The tilt MG996R assembled with tilt_post, tilt_holder_bottom, tilt_holder_top and tilt_horn_lid](/images/neck-create-3.png)

<br />

The assembled parts do not fit into the base as they are, so take off part of the base first, then attach them.

![Attaching the neck parts with part of the base taken off](/images/neck-create-4.png)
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

### PCA9685

| Point A | Point B | Notes |
| --- | --- | --- |
| PCA9685 V+ | Breadboard + rail (<strong class="red">right</strong> side) | Servo power (6 V) |
| PCA9685 VCC | Breadboard + rail (<strong class="red">left</strong> side) | Logic power (3.3 V); SDA and SCL also use this voltage |
| PCA9685 SDA | ESP32 pin set in config.json `i2c/sda` | Default pins:<br>- config.esp32-classic.json: GPIO 18<br>- config.esp32s3-devkitc1.json: GPIO 11 |
| PCA9685 SCL | ESP32 pin set in config.json `i2c/scl` | Default pins:<br>- config.esp32-classic.json: GPIO 5<br>- config.esp32s3-devkitc1.json: GPIO 10 |
| PCA9685 GND | Breadboard - rail | \- |

### MG996R

| Point A | Point B | Notes |
| --- | --- | --- |
| MG996R (neck pan) connector | PCA9685 channel 2 | Insert so the brown wire (GND) is on the PCA9685's GND side |
| MG996R (neck tilt) connector | PCA9685 channel 3 | Insert so the brown wire (GND) is on the PCA9685's GND side |

<br />

The wiring diagram for the ESP32-DevKitC (with the defaults in config.esp32-classic.json) is shown below.

Note: with the default settings, connect the neck's pan servo to channel=2 and its tilt servo to channel=3.

![Neck wiring diagram](/fritzing/png/neck.png)

## Finished Result

The completed robot looks like this.

![smabo with neck servo](/images/smabo-neck.png)

## Operation

### Startup Procedure

<a href="/en/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認,smabo-app---smabo-mcuの接続確認,smabo-web---smabo-mcuの接続確認">Follow the startup procedure here</a>.

Then open the 'Config' tab in smabo-web.

### Servo Settings

Servo settings can be changed in the 'Modes/servos' section of the 'Config' tab in smabo-web.

Here, enable:

- 'head\_pan' and 'head\_tilt'

![Enable head_pan](/images/neck-config-head-pan-enable-en.png)

### Manual Control

Steps for manual controller control.

In the 'Config' tab → 'Modes/servos', for head\_pan and head\_tilt, set:

- 'mode' to 'manual'

Then click 'Save'.

![Mode set to manual](/images/neck-config-mode-manual-en.png)

<br />

Adjust the servo angles in the 'Servo' tab to turn smabo left and right (head\_pan) and up and down (head\_tilt).

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/smabo-neck-manual.mp4" type="video/mp4"></video>

### Random Control

Steps for random motion control.

In the 'Config' tab → 'Modes/servos', for head\_pan and head\_tilt, set:

- 'mode' to 'random'
- 'group' to 'neck'

Then click 'Save'.

![Mode set to random](/images/neck-config-mode-random-en.png)

:::note[random_group]
Servos assigned to the same random\_group will move at the same random time.

<br />

New random\_groups can be added by clicking the "+ Add Random group" button.

![Add random group](/images/hand-add-random-group-en.png)
:::

<br />

After a moment, smabo will turn left/right and up/down at random intervals.

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/smabo-neck-random.mp4" type="video/mp4"></video>

### Image-Processing Control

Steps for image-recognition-based control.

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

In the 'Config' tab → 'Modes/servos', set head\_pan's and head\_tilt's:

- 'mode' to 'manual'

Then click 'Save'.

![Mode set to manual for image control](/images/neck-config-mode-manual-en.png)

<br />

In the 'Vision' tab → 'Detection':

- Enable 'Enabled', and
- Select your detection mode (e.g., color mode to track a blue object)

![Vision detection settings](/images/neck-vision-detection-en.png)

<br />

In 'Behaviors':

- Enable 'Servo follow', and set
- 'Pan joint (horizontal)' to 'head\_pan'
- 'Pan direction' to 'Reverse'
- 'Tilt joint (vertical)' to 'head\_tilt' (this is the default)
- 'Tilt direction' to 'Reverse'

![Servo follow settings](/images/neck-vision-servo-follow-en.png)

<br />

After configuring, place the target object in front of the phone camera. smabo will rotate its head to track the object.

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/smabo-neck-img-proc.mp4" type="video/mp4"></video>

## Next

This is a terminal node on the roadmap.

To explore other features, pick another page from the roadmap.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="neck"
       aria-label="smabo build guide roadmap (Head Rotation highlighted)"></svg>
</div>
