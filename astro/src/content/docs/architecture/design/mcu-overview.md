---
title: "Inside the microcontroller: overview"
description: "What the inside-the-microcontroller chapter covers, and its pages."
---

<div class="points">

**Summary**

- The files, tasks and classes of the program on the microcontroller, and how things flow inside it.
- The messages it receives and sends, its settings, and the wiring.
- The default microcontroller is the ESP32. Others can be added with one board file (only the ESP32 has been tested).

</div>

## What this chapter covers

How smabo-mcu (the program on the microcontroller) is built inside, and the hardware.
The default microcontroller is the ESP32. What differs between microcontrollers (the default pins and how Wi-Fi starts) is gathered in `board_<name>.py`; the other files are shared.

## Pages

Read Structure for the whole picture, then Behavior, Communication and Configuration. The pin assignments and wiring are in Hardware.
