---
title: "smabo-web"
description: "Open smabo-web — the browser-based tool for configuration, manual control, and sensor visualization — from smabo-app."
---

## Roadmap

This page is the guide for the "smabo-web" node on the roadmap below.

This guide assumes you have completed the [smabo-app](/en/guides/smabo-app/) setup.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="web"
       aria-label="smabo build guide roadmap (smabo-web highlighted)"></svg>
</div>

## Overview

This page explains how to use "smabo-web".

smabo-web serves as:

- An auxiliary tool for smabo configuration, manual operation, and sensor visualization

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"web","to":"app","transport":"ws","lines":["Control values"]},{"from":"app","to":"web","transport":"ws","lines":["Sensor values"]},{"from":"app","to":"web","transport":"webrtc","lines":["Camera feed"]},{"from":"web","to":"mcu","transport":"rest","lines":["smabo-mcu config"]}]' data-active="web"
       aria-label="smabo system diagram (smabo-web highlighted)"></svg>
</div>

## Required Parts

No parts are needed this time.

## 3D Printing Parts

There are no parts to print this time.

## Assembly

There is no assembly this time.

## Wiring

There is no wiring this time.

## Finished Result

The finished robot does not change this time.

## Setting Up smabo-web

smabo-app serves smabo-web. You only open the phone's address in a browser on your PC, so there is nothing to install.

## Operation

### Startup Procedure

<a href="/en/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認">Follow the startup procedure here</a>.

<br />

Setup is complete once all programs start and communication is confirmed.

## Next

Next, follow the guides for:

- [smabo's face](/en/guides/smabo_face/)
- [Phone sensors](/en/guides/smabo_sensors/)
- [Audio processing](/en/guides/audioproc/)
- [Image processing](/en/guides/imgproc/)
- [Base parts assembly](/en/guides/base/)

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="face,sensors,voice,imgproc,baseparts"
       aria-label="smabo build guide roadmap (next: face, phone sensors, audio processing, image processing, base parts highlighted)"></svg>
</div>