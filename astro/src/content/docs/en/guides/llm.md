---
title: "LLM"
description: "Send what you say or type to smabo to an LLM, and smabo reads the reply aloud. Programs outside can add tools."
---

## Roadmap

This page is the guide for the "LLM" node on the roadmap below.

This guide assumes you have completed the [Audio Processing](/en/guides/audioproc/) guide.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="llm"
       aria-label="smabo build guide roadmap (LLM highlighted)"></svg>
</div>

## Overview

This page explains how to talk with an **LLM** through smabo.

Specifically, you will:

- Send what you say to smabo to an LLM, and have smabo read the reply aloud
- Talk to the LLM in text from smabo-web

    ![Talking in text in smabo-web's LLM tab](/images/web_llm_chat.png)

- Let the LLM use tools of programs outside

## Required Parts

| Part | Product URL | Notes |
| --- | --- | --- |
| Smartphone | - | A phone with smabo-app installed |

You also need one LLM.

| LLM | Cost | What you need |
| --- | --- | --- |
| An outside service such as OpenAI, Gemini or Claude | See the service's price list | An API key |
| Ollama, LM Studio, etc. running on a PC | Free | A PC on the same Wi-Fi as the phone |

:::caution
With a paid service, you are charged each time you talk to smabo. Setting a spending limit on the service's site keeps you safe.
:::

## Printing Parts

There are no parts to print this time.

## Assembly

There is no assembly this time.

## Wiring

There is no wiring this time.

## Finished Form

The finished form does not change this time.

## Operation

### Startup

<a href="/en/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認">Follow the startup procedure here</a>.

### Set the LLM

Open **LLM (conversation and MCP)** in smabo-web's **Config** tab, fill in the **LLM** section and click **Save**.

| Field | What to enter |
| --- | --- |
| Kind | **Claude (Messages API)** for Claude, **OpenAI-compatible** for the others |
| Address | e.g. `https://api.openai.com/v1` for OpenAI, `http://<PC's address>:11434/v1` for Ollama on a PC |
| Model | The name of the model to use |
| API key | The outside service's API key (not needed for Ollama etc.) |

![The LLM settings in smabo-web (Japanese)](/images/web_llm_settings.png)

Then click **Test**. The setup is complete when **OK, and it called a tool** appears.

### Turn the LLM on

Turn the LLM on in either place:

- **Use the LLM** in smabo-web
- The **LLM** button on smabo-app's face screen

![The LLM and Talk buttons on smabo-app's face screen (Japanese)](/images/app_llm_button.png)

### Talk by voice

Turn on the **Voice** button in smabo-app, then say "smabo" or press the **Talk** button on the face screen.

What you say next is sent to the LLM. With **Speak** on, smabo reads the reply aloud.

:::note
When the buttons are hidden, double-tap the screen to show them.
:::

Choose where speech is recognized under **Config** → **Phone (smabo-app)** → **Voice**.

| Where | What happens |
| --- | --- |
| The phone (free) | Speech is recognized inside the phone |
| An outside service | The audio is sent to the service, and the recognized text goes to the LLM. A paid service charges each time you talk, even while the LLM is off |
| Send to an extension | The audio is sent on `/speech/audio`, and the text that comes back on `/speech/recognized` with the same id goes to the LLM |

### Talk in text

Type in smabo-web's **LLM** tab and click **Send**. What you said by voice and the replies appear here too.

## Adding tools (MCP)

With tools, the LLM can do more than talk. Tools are functions an LLM can call. smabo has these from the start:

| Tool | What it does |
| --- | --- |
| `say` | Speak |
| `set_expression` | Change the expression |
| `get_status` | Read smabo's state (which devices are connected, etc.) |
| `look` | Take a photo with the phone's camera for the LLM to see |
| `get_detections` | Read what the image processing finds (AR markers, QR codes, etc.; with image processing on) |
| `get_distances` | Read the distances to things around (with a LiDAR or a distance sensor connected) |
| `get_posture` | Read how the phone is held and whether it is being moved (with the IMU on) |
| `get_location` | Read the phone's GPS position |
| `move`, `turn` | Drive, turn on the spot |
| `move_servo` | Move a servo |
| `move_arm` | Move the tip of the robot arm forward, back, sideways, up or down |
| `set_gripper` | Open and close the gripper |
| `stop` | Stop |

### Show the camera, move the robot

`look`, `get_detections`, `get_location` and the tools that move the robot are off at first. To use them, turn them on under **Config** → **What the LLM and MCP may do**.

| Setting | What it does |
| --- | --- |
| See the camera | The LLM takes a photo only when it needs one, while the camera is on in smabo-app. It needs a model that can read images |
| Know the position | The LLM reads the GPS position, while the GPS is on in smabo-app |
| Move the robot | The robot moves slowly, up to 1 m or one turn at a time |

Say "stop", or move the robot from smabo-web, to stop it while it moves.

:::caution
- A small LLM (e.g. `qwen2.5:7b` on Ollama) may answer with a made-up distance or place without using a tool, or pick the wrong tool.
- With a LiDAR or a distance sensor connected, `move` stops about 10 cm before an obstacle. Things outside a sensor's height and direction are not seen. Without a sensor it does not stop. You can add distance sensors yourself ([smabo-esp32's README](https://github.com/smabo-smartphone-robot/smabo-esp32/blob/main/README_en.md#adding-a-sensor)).
- `move`, `turn` and `move_arm` do not go around obstacles. Use them on the floor in an open space, where you can see the robot.
- Saying "stop" works only after the speech is recognized. To stop it at once, turn the power off.
- The photo and the position are sent to the LLM's service you use.
:::

### Add tools from outside

A program connected to smabo can add any tools. For example, smabo-ros adds these while autonomous navigation (Nav2) and motion planning (MoveIt2) run:

| Tool | What it does |
| --- | --- |
| `where_am_i` | Read the position on the map |
| `remember_place` | Remember where the robot is now under a name |
| `go_to_place`, `go_to_position` | Go to a remembered place, or a position on the map, around obstacles |
| `move_arm_to_pose` | Move the arm to a named pose |

<div style="max-width:560px;margin-inline:auto">
  <svg viewBox="0 0 560 130" role="img" style="width:100%;height:auto" font-size="16" fill="currentColor"
       aria-label="The outside program's tools can be used only while it is connected to smabo">
    <g fill="none" stroke="currentColor" stroke-width="1.5">
      <rect x="10" y="20" width="170" height="60" rx="8" />
      <rect x="380" y="20" width="170" height="60" rx="8" />
      <path d="M 190 50 H 370 M 200 44 L 190 50 L 200 56 M 360 44 L 370 50 L 360 56" />
    </g>
    <g text-anchor="middle">
      <text x="95" y="56">smabo</text>
      <text x="465" y="56">Outside program</text>
      <text x="280" y="38" font-size="13">connected</text>
      <text x="280" y="115" font-size="14">Its tools can be used only while it is connected</text>
    </g>
  </svg>
</div>

A tool is defined in the same shape as an MCP (Model Context Protocol) tool. See [smabo-protocol's README](https://github.com/smabo-smartphone-robot/smabo-protocol) for how to add one.

:::note
Tools from outside that move the robot can also be used only while **Move the robot** is on.
:::

### Use smabo from LLM apps outside

The other way around, apps that support MCP (such as Claude Code) can use smabo's tools. The address is shown under **MCP server** in the **Config** tab.

:::caution
Anyone on the same Wi-Fi can also use the LLM and change its settings. Use it on a Wi-Fi you trust, such as at home.
:::

## Next

Next, the following node on the roadmap is explained:

- [Base Parts](/en/guides/base/)

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="baseparts"
       aria-label="smabo build guide roadmap (next: Base Parts highlighted)"></svg>
</div>
