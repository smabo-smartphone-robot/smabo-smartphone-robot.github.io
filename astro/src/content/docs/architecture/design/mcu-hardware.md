---
title: "The microcontroller's hardware"
description: "How the servo and motor signals are split, the pin assignments, and wiring notes."
---

<div class="points">

**Summary**

- Servos are driven by a PCA9685 (50 Hz), motors by the microcontroller's PWM (1 kHz).
- The pin assignments for each board come from the files in `configs/`.
- GPIO 34–39 are input-only and cannot be used for motors.

</div>

## Separate PWM buses

```
PCA9685 (I2C)  ←→  all servo axes (neck, hand, arm)  @ 50 Hz
MCU LEDC PWM   ←→  DC motor driver (TB6612FNG)       @ 1 kHz
```

> The PCA9685's PWM frequency is shared by all 16 channels, so servos (50 Hz) and motors (1 kHz)
> cannot both be driven from the same device.

@fig-j58 shows the separate PWM buses.

![The microcontroller connects to the PCA9685 over I2C and drives the neck, hand and arm servos. The motors connect to the TB6612FNG with LEDC PWM and direction pins. The encoders are read with GPIO interrupts and the LiDAR over UART](/images/design/mcu-parts.drawio.svg)

: Separate PWM buses {#fig-j58}

## Notes on encoder pins

- The A/B phase pins enable the internal pull-up, so open-collector encoders work without external resistors
- GPIO **34–39** are input-only with no internal pull-up → **external pull-up resistors are required** on these pins
- Counting is done in software IRQs, so pulses are missed at high speed
- If high precision is needed, custom firmware with the microcontroller's PCNT binding is recommended

## LiDAR wiring

- The LD06 / LD19 connects directly to the microcontroller over UART. Only one wire is needed: the LiDAR's TX → the microcontroller's RX
- Some units sold as LD19 are compatibles that speak the YDLIDAR format. The driver tells the format apart automatically by the packet CRC / checksum and logs the format it found

## Default PCA9685 channel assignment

@tbl-j94 lists the default PCA9685 channel assignment.

| ch | Key in `servos.joints` | Default use |
|---|---|---|
| 0 | `left_hand` | Left hand |
| 1 | `right_hand` | Right hand |
| 2 | `head_pan` | Neck pan |
| 3 | `head_tilt` | Neck tilt |
| 4 | `arm_joint_1` | Arm joint 1 |
| 5 | `arm_joint_2` | Arm joint 2 |
| 6 | `arm_joint_3` | Arm joint 3 |
| 7 | `arm_joint_4` | Arm joint 4 |

: Default PCA9685 channel assignment {#tbl-j94}

## Pin presets per board (`configs/`)

The seven TB6612FNG control lines (`PWMA → AIN2 → AIN1 → STBY → BIN1 → BIN2 → PWMB`), I2C, the encoders and the LiDAR
are put on **pads next to each other on the header**. These are the per-board templates. Copy the file for your board
to the device root as `config.json`, and it is deep-merged into `DEFAULTS` at startup.
To use driving, add `"modes": {"dc_drive": true}` (`encoder_drive` with encoders) to enable it (@tbl-j49).

| Board | File | DC 7 lines (PWMA→PWMB) | I2C (SCL / SDA) | Encoders (left A/B, right A/B) | LiDAR (UART / RX) |
|---|---|---|---|---|---|
| ESP32 (classic) DevKitC | `config.esp32-classic.json` | 32, 33, 25, 26, 27, 14, 12 | 5 / 18 | 19/21, 22/23 | 2 / 4 |
| ESP32-S3-DevKitC-1 / M-1 series | `config.esp32s3-devkitc1.json` | 4, 5, 6, 7, 15, 16, 17 | 10 / 11 | 41/42, 2/1 | 1 / 18 |

: Pin presets per board (`configs/`) {#tbl-j49}

> The ESP32 (classic) defaults (`DEFAULTS` in `config.py`) use the same pin order as `config.esp32-classic.json`.
> GPIO 34–39 are input-only, so they are not used for motor outputs. Compatible clones may print the labels in a different order,
> so always check against the board's silkscreen.
