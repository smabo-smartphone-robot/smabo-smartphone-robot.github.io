---
title: "ESP32 のハードウェア"
description: "サーボとモーターの信号の分け方、ピンの割り当て、配線の注意です。"
---

<div class="points">

**要点**

- サーボは PCA9685（50 Hz）、モーターは ESP32 の PWM（1 kHz）で動かす。
- ボードごとのピンの割り当ては `configs/` のファイルを使う。
- GPIO 34〜39 は入力専用。モーターには使えない。

</div>

## PWM バスの分離

```
PCA9685 (I2C)  ←→  サーボ全軸（首・ハンド・アーム）  @ 50 Hz
ESP32 LEDC PWM ←→  DCモータドライバ（TB6612FNG）    @ 1 kHz
```

> PCA9685 の PWM 周波数は 16ch 共通のため、サーボ(50 Hz)とモータ(1 kHz)を
> 同一デバイスに混在させると両立しません。

<pre class="mermaid">
flowchart LR
    esp["ESP32"] --&gt;|"I2C"| pca["PCA9685（16ch 共通 50 Hz）"]
    pca --&gt; s1["首・ハンド・アームのサーボ"]
    esp --&gt;|"LEDC PWM 1 kHz&lt;br/&gt;+ 方向ピン・STBY"| tb["TB6612FNG"]
    tb --&gt; m1["左モータ"]
    tb --&gt; m2["右モータ"]
    e1["左右のエンコーダ（A/B 相）"] --&gt;|"GPIO 割り込み"| esp
    lidar["LD06 / LD19"] --&gt;|"UART TX → RX"| esp
</pre>

## エンコーダピンの注意

- A/B 相のピンは内部プルアップを有効にするので、オープンコレクタのエンコーダも外付け抵抗なしで使えます
- GPIO **34–39** は入力専用・内部プルアップ無し → このピンにつなぐなら**外部プルアップ抵抗が必須**
- ソフトウェア IRQ カウントのため高速回転では取りこぼしが発生します
- 高精度が必要な場合は ESP32 PCNT バインディング入りカスタムファームウェアを推奨

## LiDAR の配線

- LD06 / LD19 は UART で ESP32 に直接つなぎます。必要なのは LiDAR の TX → ESP32 の RX の 1 本だけです
- LD19 として売られているものには YDLIDAR 形式で話す互換品があります。ドライバはパケットの CRC / チェックサムで形式を自動判別し、見つけた形式をログに出します

## デフォルト PCA9685 チャンネル割り当て

| ch | `servos.joints` のキー名 | デフォルト用途 |
|---|---|---|
| 0 | `left_hand` | 左ハンド |
| 1 | `right_hand` | 右ハンド |
| 2 | `head_pan` | 首 パン |
| 3 | `arm_joint_1` | アーム 第1軸 |
| 4 | `arm_joint_2` | アーム 第2軸 |
| 5 | `arm_joint_3` | アーム 第3軸 |
| 6 | `arm_joint_4` | アーム 第4軸 |

## ボード別ピンプリセット（`configs/`）

TB6612FNG の制御 7 本（`PWMA → AIN2 → AIN1 → STBY → BIN1 → BIN2 → PWMB`）・I2C・エンコーダ・LiDAR を、
**ヘッダ上で隣り合うパッド**に割り当てたボード別テンプレートです。使うボードのファイルを
デバイス直下に `config.json` としてコピーするだけで、起動時に `DEFAULTS` へ deep-merge されます。
走行を使うには `"modes": {"dc_drive": true}`（エンコーダ付きなら `encoder_drive`）を追記して有効化します。

| ボード | ファイル | DC 7本 (PWMA→PWMB) | I2C (SCL / SDA) | エンコーダ（左 A/B・右 A/B） | LiDAR（UART / RX） |
|---|---|---|---|---|---|
| ESP32（無印）DevKitC | `config.esp32-classic.json` | 32, 33, 25, 26, 27, 14, 12 | 5 / 18 | 19/21・22/23 | 2 / 4 |
| ESP32-S3-DevKitC-1 / M-1 系 | `config.esp32s3-devkitc1.json` | 4, 5, 6, 7, 15, 16, 17 | 10 / 11 | 41/42・2/1 | 1 / 18 |

> 無印 ESP32 のデフォルト（`config.py` の `DEFAULTS`）は `config.esp32-classic.json` と同じピン並びです。
> GPIO 34–39 は入力専用のためモータ出力には使いません。互換クローンは印字順が異なる場合があるので、
> 基板のシルク印刷と必ず照合してください。
