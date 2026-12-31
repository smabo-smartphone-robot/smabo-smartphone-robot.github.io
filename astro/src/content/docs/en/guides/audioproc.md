---
title: "Audio Processing"
description: "Wake smabo with a wake word and talk to it — the phone (smabo-app) recognizes your speech, and smabo-web makes smabo say any text."
---

## Roadmap

This page is the guide for the "Audio Processing" node on the roadmap below.

This guide assumes you have completed the [smabo-web](/en/guides/smabo-web/) guide.

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="voice"
       aria-label="smabo build guide roadmap (Audio Processing highlighted)"></svg>
</div>

## Overview

This page explains the **Audio Processing feature** of smabo.

Specifically, you will:

- Recognize speech captured by the phone

    - Display the recognition result in smabo-web

    ![Speech recognition result from smabo-app shown in smabo-web](/images/app-recognized-speech-en.png)

- Make smabo speak a text string entered in smabo-web

    ![smabo speaking text entered in smabo-web](/images/app-speech-say-en.png)

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"app","to":"web","transport":"ws","lines":["Speech recognition result"]},{"from":"web","to":"app","transport":"ws","lines":["Text to speak"]}]'
       aria-label="smabo system diagram (Audio Processing highlighted)"></svg>
</div>

## Required Parts

The following parts are required to implement this feature.

| Part | Product URL | Notes |
| --- | --- | --- |
| Smartphone | \- | A smartphone with smabo-app installed |

## 3D Printing Parts

There are no parts to print this time.

## Assembly

There is no assembly this time.

## Wiring

There is no wiring this time.

## Finished Result

The finished robot does not change this time.

## Operation

### Startup Procedure

Follow <a href="/en/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認">the startup procedure here</a>.

Then open the **Face** tab in smabo-web.

### smabo-app Settings

Turn on the **Voice** button at the bottom of smabo-app's screen.

![The Voice button at the bottom of smabo-app's screen](/images/app-voice-button-en.png)

This time the phone recognizes speech and passes on the result, so in smabo-web's **Config** tab, under **Phone (smabo-app)** > **Voice**, turn on **Text recognised by smabo-app (/speech_to_text)** (this is the default).

![Phone (smabo-app) > Voice > Send outside in smabo-web's Config tab](/images/app-settings-speech-text-en.png)

:::note
If you turn on **Audio (/speech/audio)**, the audio is passed to a program outside the phone (such as one on a PC), which can then process it.
:::

### Speech Recognition

Say **"smabo"** to smabo and its eyes light up in rainbow colors (the wake word can be changed in **Phone (smabo-app)** in smabo-web's **Config** tab).

While the eyes are rainbow-colored, say something and speech recognition starts (the recognition language can be changed in **Phone (smabo-app)** in smabo-web's **Config** tab).

![smabo-app listening for voice input](/images/app-voice-listening.png)

<br />

After the eye color returns to normal, check **Recognized speech (from app)** in the **Face** tab of smabo-web — it shows what you just said.

![Speech recognition result from smabo-app shown in smabo-web](/images/app-recognized-speech-en.png)

### Speech Output

In **Speech / Say** in the **Face** tab of smabo-web, enter any text and click the **Say** button — the phone speaks the text (the speech language can be changed in **Phone (smabo-app)** in smabo-web's **Config** tab).

![smabo speaking text entered in smabo-web](/images/app-speech-say-en.png)

<br />

The **Bubble ON** and **Speak ON** buttons turn the speech output and the speech bubble on or off.

![smabo-app toggles for speech output and speech bubble](/images/app-speech-toggle.png)

## Next

Next, the following node on the roadmap is explained:

- [Base Parts](/en/guides/base/)

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/en/guides/" data-design-dir="/architecture/" data-active="baseparts"
       aria-label="smabo build guide roadmap (next: Base Parts highlighted)"></svg>
</div>
