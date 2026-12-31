---
title: "Base Parts"
description: "Customize and 3D-print the base parts to fit your smartphone, then assemble smabo's body."
---

## Roadmap

This page is the guide for the 'Base Parts' node on the roadmap below.

This guide assumes you have completed the [smabo-web](/en/guides/smabo-web/) guide.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="baseparts"
       aria-label="smabo build guide roadmap (Base Parts highlighted)"></svg>
</div>

## Overview

This page explains how to create the base parts.

<br />

Specifically, you will:

- Modify the 3D model to fit your smartphone

    ![Adjusting inner extrude](/images/base-long-inner-extrude.jpg)

- Print base parts with a 3D printer

    ![Printed base](/images/base-print-base.jpg)

## Required Parts

The following parts are required to implement this feature.

| Part | Product URL | Notes |
| --- | --- | --- |
| Smartphone | \- | Your own smartphone |

## Downloading the smabo-hardware Repository

First, download the smabo-hardware repository, which contains:

- STL and STEP files for 3D parts used in smabo

[https://github.com/smabo-smartphone-robot/smabo-hardware](https://github.com/smabo-smartphone-robot/smabo-hardware)

> The smabo-hardware repository contains all parts. Download it to a convenient location — you'll use it throughout the build.

## Adjusting Smartphone Mounting Parts

smabo can hold your smartphone, but phone sizes vary from person to person. This section explains how to adjust the mounting parts to fit your phone.

### Measuring Your Smartphone

First, measure your smartphone's:

- Long side
- Short side
- Thickness (measure the thickest point if the camera protrudes)

Measure in millimeters. If you use a case, measure with the case on.

:::note[Caliper]
You can check the manufacturer's spec sheet, use a ruler, or — recommended — use a caliper.<br />
A caliper is a precision measuring tool that gives more accurate readings than a ruler. It is commonly used in robot building. If you don't have one, consider purchasing one.
:::

### Adjusting Part Dimensions

Next, follow these steps to resize each part to match your phone.

:::note[CAD software]
Any CAD software works. Fusion 360 steps are shown as an example in the notes below.
:::

#### Left/Right Mounting Parts

Import "smabo-hardware/step/smart\_phone/smartphone\_long\_width\_75\_height\_11.step" and adjust so the distance from part tip to inner face equals:

- (phone long side / 2) + 1 mm

:::note[Fusion 360 step-by-step]
Click "Upload" in the left panel.<br />
![Fusion upload](/images/base-fusion-upload.jpg)

Click "Select Files".<br />
![Fusion select files](/images/base-fusion-select-files.jpg)

Select "smartphone\_long\_width\_75\_height\_11.step".<br />
![Fusion select long step](/images/base-fusion-select-long-step.jpg)

After the import completes, open smartphone\_long\_width\_75\_height\_11.

Select the outer face and click "Extrude".<br />
![Long outer extrude](/images/base-long-outer-extrude.jpg)

Set the length to (phone long side / 2) + 3 + 1.<br />
![Long outer length](/images/base-long-outer-length.jpg)

Select the inner face and click "Extrude".<br />
![Long inner extrude](/images/base-long-inner-extrude.jpg)

Set the length to (phone long side / 2) + 1.<br />
![Long inner length](/images/base-long-inner-length.jpg)
:::

<br />

Also adjust the distance from the top to the bottom face of the clamp section to:

- phone thickness + 1 mm

:::note[Fusion 360 step-by-step]
Select the top face and click "Extrude".<br />
![Long top extrude](/images/base-long-top-extrude.jpg)

Set the length to phone thickness + 1 + 3.<br />
![Long top length](/images/base-long-top-length.jpg)

Select the bottom face and click "Extrude".<br />
![Long bottom extrude](/images/base-long-bottom-extrude.jpg)

Set the length to phone thickness + 1.<br />
![Long bottom length](/images/base-long-bottom-length.jpg)
:::

#### Top/Bottom Mounting Parts

Import "smabo-hardware/step/smart\_phone/smartphone\_short\_width\_37\_height\_11.step" and adjust so the distance from part tip to inner face equals:

- (phone short side / 2) + 1 mm

:::note[Fusion 360 step-by-step]
Follow the same steps as for the Left/Right Mounting Parts, using the phone's short side as the reference dimension.
:::

<br />

Also adjust the clamp height:

- phone thickness + 1 mm

:::note[Fusion 360 step-by-step]
Follow the same steps as for the Left/Right Mounting Parts.
:::

### Exporting the Parts

Once you have finished resizing, export the parts as STL files.

:::note[Fusion 360 step-by-step]
From the top menu, choose File → Export.<br />
![Fusion export menu](/images/base-fusion-export-menu.jpg)

Set the following options and click "Export" to save the file:

- Name: any name you like
- Type: STL
- Location: any folder you like

![Fusion export settings](/images/base-fusion-export-settings.jpg)
:::

## 3D Printing Parts

Print the newly added parts on your 3D printer.

> Because slicer software varies by printer model, only key points are noted here rather than step-by-step slicer instructions.

<br />

<br />

Print the following parts oriented as shown in the images.

:::note[Printing tips]
- Orient convex protrusions sideways to prevent fractures at the base when attaching/detaching.
- Always enable support material.
:::

- smabo-hardware/stl/base/base.stl × 4

    <br />

    ![base.stl](/images/base-print-base.jpg)

<br />

- smabo-hardware/stl/base/cover\_back\_bread\_board.stl

    <br />

    ![cover_back_bread_board.stl](/images/base-print-cover-back-bread-board.jpg)

<br />

- smabo-hardware/stl/smart\_phone/cover\_smartphone\_base.stl

    <br />

    ![cover_smartphone_base.stl](/images/base-print-cover-smartphone-base.jpg)

<br />

- smabo-hardware/stl/smart\_phone/smartphone\_long\_width\_75\_height\_11.stl (adjusted from original size for your phone) × 2
    - Print 2 copies — same part used on the left and right.

        <br />

        ![smartphone_long part](/images/base-print-smartphone-long.jpg)

<br />

- smabo-hardware/stl/smart\_phone/smartphone\_short\_width\_37\_height\_11.stl (adjusted from original size for your phone) × 2
    - Print 2 copies — same part used on the top and bottom.

        <br />

        ![smartphone_short part](/images/base-print-smartphone-short.jpg)

<br />

- smabo-hardware/stl/base/half\_wall\_plate.stl × 6
    - Each hole is closed with two of them, so print six
    ![3D-printed half_wall_plate](/images/base-print-half-wall-plate.jpg)

## Assembly

Assemble the required parts as shown in the video below.

Note: the video also includes parts printed in previous steps.

<p>
  <iframe src="/assembly_movie/base.html" title="Base Parts Assembly"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

:::note[Assembly tip]
If you plan to remove your phone frequently, you can leave only the bottom part installed and slide the phone in and out from the top. Note that if the robot is inverted the phone will fall out in this configuration.
:::

### Attaching Your Smartphone

Verify that your smartphone fits securely.

## Wiring

There is no wiring this time.

## Finished Result

The completed base looks like this:<br />
![Completed base](/images/base-complete.jpg)

## Operation

There is no operation this time.

## Next

Next, follow the guide for:

- [smabo-mcu](/en/guides/smabo-mcu/)

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="mcu"
       aria-label="smabo build guide roadmap (next: smabo-mcu highlighted)"></svg>
</div>
