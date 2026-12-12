---
title: "smabo-app"
description: "Install smabo-app — smabo's face, its sensors, and the server that connects every component — on your phone, then check that it starts and connects."
---

## Roadmap

This page is the guide for the "smabo-app" node on the roadmap below.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1150" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="app"
       aria-label="smabo build guide roadmap (smabo-app highlighted)"></svg>
</div>

## Overview

This page explains the setup procedure for "smabo-app".

smabo-app serves as:

- smabo's face
- smabo's sensor hub (using the phone's built-in sensors)
- the server that connects every component

smabo-web, smabo-esp32 and smabo-ros all connect to smabo-app on the phone. smabo-app also serves smabo-web, so you do not need to install smabo-web on your PC.

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"app","to":"web","transport":"webrtc","lines":["Camera feed"]},{"from":"app","to":"web","transport":"ws","lines":["Phone sensor values"]},{"from":"web","to":"app","transport":"ws","lines":["Control values"]},{"from":"app","to":"esp32","transport":"ws","lines":["Control values"]},{"from":"esp32","to":"app","transport":"ws","lines":["Sensor values"]}]' data-active="app"
       aria-label="smabo system diagram (smabo-app highlighted)"></svg>
</div>

## Required Parts

Parts required to implement this feature:

| Part | Product URL | Notes |
| --- | --- | --- |
| Smartphone | \- | Your own smartphone |

## 3D Printing Parts

There are no parts to print this time.

## Assembly

There is no assembly this time.

## Wiring

There is no wiring this time.

## Finished Result

The finished robot does not change this time.

## Setting Up smabo-app

### Installing smabo-app

Install smabo-app on your smartphone.

Note: The following steps are for Android only.

> For iOS, Flutter installation and additional steps are required. See the README on the [smabo-app repository](https://github.com/smabo-smartphone-robot/smabo-app) for details.
>
> Note: Installing on iOS requires a macOS PC.

Access the [smabo-app Releases page](https://github.com/smabo-smartphone-robot/smabo-app/releases) from your phone.

Download the latest APK file from the available versions.

Run the downloaded APK to install smabo-app.

## Operation

### Startup Procedure

<a href="/en/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認">Follow the startup procedure here</a>.

<br />

Setup is complete once all programs start and communication is confirmed.

## Next

Next, follow the guides for:

- [smabo-web](/en/guides/smabo-web/)

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1150" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="web"
       aria-label="smabo build guide roadmap (next: smabo-web highlighted)"></svg>
</div>
