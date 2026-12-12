---
title: "smabo-ros (Setup & Overview)"
description: "Required setup: smabo-app + smabo-esp32 + smabo-ros"
---

## Roadmap

This page is the guide for the 'smabo-ros' node on the roadmap below.

This guide assumes you have completed the [smabo-esp32](/en/guides/smabo-esp32/) guide.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1150" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="brainros"
       aria-label="smabo build guide roadmap (smabo-ros highlighted)"></svg>
</div>

## Overview

This page explains how to set up smabo-ros.

In smabo, smabo-ros is responsible for:

- Handling smabo's sensor values and control values as ROS 2 messages

Using ROS 2 lets you use the libraries (such as Nav2 and MoveIt2) needed for "Navigation" and "Motion Planning" in the later guides.

smabo-ros runs on a PC and connects to smabo-app's server as a client. It turns the sensor values and camera feed it receives from smabo-app into ROS 2 topics, and sends the control values computed on the ROS 2 side back to smabo-app.

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"app","to":"ros","transport":"ws","lines":["Sensor values"]},{"from":"app","to":"ros","transport":"webrtc","lines":["Camera feed"]},{"from":"ros","to":"app","transport":"ws","lines":["Control values"]},{"from":"app","to":"esp32","transport":"ws","lines":["Control values"]},{"from":"esp32","to":"app","transport":"ws","lines":["Sensor values"]},{"from":"web","to":"ros","transport":"ws","lines":["Nav / planning commands"]},{"from":"ros","to":"web","transport":"ws","lines":["Map / planned motion"]}]' data-active="ros"
       aria-label="smabo system diagram (smabo-ros connects to smabo-app's server, and talks to smabo-web's Navigation / Motion Plan tabs directly)"></svg>
</div>

The inside of smabo-ros looks like this.

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 540" role="img" data-variant="ros-detail"
       aria-label="Inside smabo-ros (smabo_ros_bridge turns WebSocket / WebRTC into ROS 2 topics, used by its ROS 2 nodes and Nav2 / MoveIt2; smabo-web talks to it through rosbridge)"></svg>
</div>

## Required Parts

No parts are needed.

## 3D Printing Parts

No new parts are added this time.

## Assembly

There is no assembly this time.

## Wiring

There is no wiring this time.

## Finished Result

The finished robot does not change this time.

## Setting Up the Environment

The steps to set up the smabo-ros environment are shown below.

### Installing Docker

smabo-ros runs in Docker, so install Docker on your PC.

- Windows
  - Install [Docker Engine (ubuntu)](https://docs.docker.com/engine/install/ubuntu/) in WSL.
  - Once installed, make Docker usable without sudo.
    - [Reference: running Docker commands without sudo (Japanese)](https://qiita.com/DQNEO/items/da5df074c48b012152ee)
- Mac
  - Install [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/).
- Linux (Ubuntu, etc.)
  - Install [Docker Engine](https://docs.docker.com/engine/install/).
    - The installation steps differ depending on your Linux distribution.
  - Once installed, make Docker usable without sudo.
    - [Reference: running Docker commands without sudo (Japanese)](https://qiita.com/DQNEO/items/da5df074c48b012152ee)

<br />

### Cloning smabo-ros

Clone the smabo-ros repository with the commands below.

```bash
# Move to your home directory
cd ~
```

```bash
# Clone the smabo-ros repository
git clone https://github.com/smabo-smartphone-robot/smabo-ros
```

### Building the Docker Image

Build the Docker image with the commands below.  
Note: the first build takes a while (tens of minutes).

```bash
cd ~/smabo-ros
```

```bash
docker compose build
```

<br>

You're done once it finishes without errors.

<br>

:::note[When you update the program]
After updating smabo-ros, run `docker compose build` again.
:::

## Operation

Check that everything works with the steps below.

### Startup Procedure

<a href="/en/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続,smabo-app---esp32の接続,smabo-rosの起動,smabo-ros---smabo-webの接続">Follow the startup procedure here</a>.

<br />

Setup is complete once all programs start and communication is confirmed.

## Next

Next, the following nodes on the roadmap are explained:

- [Navigation](/en/guides/nav/)
- [Motion Planning](/en/guides/plan/)

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1150" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="nav,plan"
       aria-label="smabo build guide roadmap (Navigation and Motion Planning highlighted)"></svg>
</div>
