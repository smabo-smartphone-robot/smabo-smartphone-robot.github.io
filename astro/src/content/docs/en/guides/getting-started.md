---
title: "Getting Started"
description: "An overview of how to build smabo: the three stages, and what you need for each."
---

As the roadmap below shows, smabo is built so that you can add features step by step, in three stages:
- Phone only
- Phone + microcontroller
- Phone + microcontroller + PC/SBC

<br>

Pick the guides you need from the roadmap, to suit your own setup.

:::note
smabo's source code and 3D models are published on GitHub at [smabo-smartphone-robot](https://github.com/smabo-smartphone-robot).
:::

## Roadmap

Follow the guides in the order of the roadmap below.
Work from the top down, and start a guide in a lower row only after finishing the guides above it that connect to it.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="app"
       aria-label="Roadmap of the smabo build guides (smabo-app highlighted)"></svg>
</div>

## What you need for each stage

The table below lists what each stage needs.
For product links and other details, see "Required Parts" in each guide.

### 1. Basics (phone only)

| Guide | What you need |
| --- | --- |
| [smabo-app](/en/guides/smabo-app/) | A smartphone |
| [smabo-web](/en/guides/smabo-web/) | Same as above |
| [smabo's Face](/en/guides/smabo_face/) | Same as above |
| [Phone Sensors](/en/guides/smabo_sensors/) | Same as above |
| [Audio Processing](/en/guides/audioproc/) | Same as above |
| [Image Processing](/en/guides/imgproc/) | Same as above |
| [Base Parts](/en/guides/base/) | Same as above + a 3D printer |

### 2. Transform (phone + microcontroller)

| Guide | What you need |
| --- | --- |
| [smabo-mcu](/en/guides/smabo-mcu/) | The parts used in Base Parts, plus<ul><li>ESP32-DevKitC</li><li>Breadboard (SAD101)</li><li>Jump wires</li><li>Battery box (AA ×4, battery-snap compatible)</li><li>Battery snap</li><li>Rechargeable AA batteries × 4</li><li>Battery charger</li><li>Servo motor driver PCA9685</li><li>Mini breadboard</li><li>TB6612FNG dual motor driver</li></ul> |
| [Hand](/en/guides/hand/) | The parts used in smabo-mcu, plus<ul><li>SG90 × 2</li></ul> |
| [Head Rotation](/en/guides/neck/) | The parts used in smabo-mcu, plus<ul><li>MG996R × 2</li></ul> |
| [Mobile Robot](/en/guides/mobile/) | The parts used in smabo-mcu, plus<ul><li>TT motors</li><li>Tires for the toy DC motor</li><li>Universal caster S</li></ul> |
| [Robot Arm](/en/guides/arm/) | The parts used in smabo-mcu, plus<ul><li>SG90 × 4</li></ul> |
| [w/ Encoder](/en/guides/encmobile/) | The parts used in Mobile Robot, plus<ul><li>Hobby metal gear motors with encoders (DG01D-E)</li></ul> |

### 3. Extensions (phone + microcontroller + PC/SBC)

| Guide | What you need |
| --- | --- |
| [smabo-ros](/en/guides/smabo-ros/) | The parts used in smabo-mcu, plus<ul><li>PC or SBC</li></ul> |
| [Navigation](/en/guides/nav/) | The parts used in w/ Encoder and smabo-ros, plus<ul><li>LiDAR (LDROBOT LD19)</li></ul> |
| [Motion Planning](/en/guides/plan/) | The parts used in Robot Arm and smabo-ros |

