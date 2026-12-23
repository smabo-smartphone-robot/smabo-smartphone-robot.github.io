---
title: "エンコーダ付移動ロボット"
description: "必要な構成：smabo-app + smabo-mcu"
---

## ロードマップ

本ページは、以下ロードマップ「エンコーダ付移動ロボット」のガイドページです。

また、本ページは「[移動ロボット](/guides/mobile/)」のガイドを実施している前提で話を進めます。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="encmobile"
       aria-label="smabo 製作ガイドのロードマップ図（エンコーダ付移動ロボット をハイライト）"></svg>
</div>

## 概要

本ページでは「エンコーダ付移動ロボット」機能の実装について解説します。

<br>

具体的には、以下の内容を実施します。

- エンコーダ付きDCモータによる移動量推定
    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/encmobile_drive_real.mp4" type="video/mp4"></video>

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"web","to":"app","transport":"ws","lines":["速度指令"]},{"from":"app","to":"mcu","transport":"ws","lines":["速度指令"]},{"from":"mcu","to":"app","transport":"ws","lines":["オドメトリ","ホイール速度"]},{"from":"app","to":"web","transport":"ws","lines":["オドメトリ"]},{"from":"web","to":"mcu","transport":"rest","lines":["マイコンの設定変更"]}]' data-active="web,app,mcu"
       aria-label="smabo システム構成図（smabo-web・smabo-app・smabo-mcu をハイライト）"></svg>
</div>


## 必要パーツ

「[移動ロボット](/guides/mobile/)」のパーツに加えて、以下のパーツが必要です。

| 部品名 | 商品URL | 備考 |
| --- | --- | --- |
| エンコーダ付きホビーメタルギアドモーター（DG01D-E） | [link](https://www.switch-science.com/products/6374) | 「移動ロボット」のTTモータの代わりに使います（2個） |

## パーツの印刷

今回、新たに追加されるパーツを3Dプリンタで印刷します。

> 3Dプリンタは機種によって「印刷する際に使用するソフト」が異なるため、ここでは具体的な設定手順ではなく、ポイントのみを記載します。

<br>

以下のパーツを図の向きに設定して、印刷してください。

:::note[印刷の際の注意点]
- パーツのつけ外しの際に、根本から折れにくくするため、凸部は横向きにして印刷
- サポート材は必ずONにした状態で印刷
:::

- smabo-hardware/stl/mobile_robot/DG01D-E/DG1D-E_bottom.stl
    ![3Dプリントしたエンコーダ付移動ロボット用パーツDG1D-E_bottom](/images/encmobile_print_DG1D-E_bottom.png)

<br>

- smabo-hardware/stl/mobile_robot/DG01D-E/DG01D-E_stopper1_L.stl
    ![3Dプリントした左モーター固定パーツDG01D-E_stopper1_L](/images/encmobile_print_DG01D-E_stopper1_L.png)

<br>

- smabo-hardware/stl/mobile_robot/DG01D-E/DG01D-E_stopper1_R.stl
    ![3Dプリントした右モーター固定パーツDG01D-E_stopper1_R](/images/encmobile_print_DG01D-E_stopper1_R.png)

<br>

- smabo-hardware/stl/mobile_robot/DG01D-E/DG01D-E_stopper2_LR.stl
    ![3Dプリントしたモーター固定パーツDG01D-E_stopper2_LR](/images/encmobile_print_DG01D-E_stopper2_LR.png)

## 組み立て手順

以下動画のように、必要パーツを組み立てます。

※ 動画には、前回までに印刷したパーツも含まれます

<p>
  <iframe src="/assembly_movie/smabo_DG01D-E.html" title="エンコーダ付移動ロボット 組み立て手順"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

:::note[組み立ての際のポイント]
組み立て動画では、DG01D-E、及びどこでもキャスターSの取り付け手順は分からないため、以下に記載します。

最初に、下図のように「dc_motor_caster.stl」にどこでもキャスターSを貼り付けます。
![どこでもキャスターSを貼り付ける前のdc_motor_caster](/images/dc_motor_caster_before.jpg)
![どこでもキャスターSを貼り付けたdc_motor_caster](/images/dc_motor_caster_after.jpg)

<br>

次に、「DG1D-E_bottom.stl」に対して「DG01D-E_stopper1_L.stl」「DG01D-E_stopper1_R.stl」「DG01D-E_stopper2_LR.stl」を使って、DG01D-Eを固定します。

![DG01D-E_stopper1_L・stopper1_R・stopper2_LRでDG01D-Eを固定したDG1D-E_bottom](/images/encmobile_dg01de_fixed.jpg)

:::

## 配線

:::caution[ブレッドボードの+極について]
SAD101購入時についていた、<strong class="red">+極のジャンプワイヤーは必ず外してください</strong>。
ついたままだと、<strong class="red">ESP32, アクチュエータが破損する</strong>可能性があります。
![ブレッドボード中央のジャンプワイヤーを外す](/images/mcu_breadboard_remove_jumper.png)
:::

<br>

下記表の内容に従って、配線します。

※ 下記表において、「接続先1」と「接続先2」は、両者が回路的に直接繋がっていることを指します。

### 乾電池

| 接続先1 | 接続先2 | 補足 |
| --- | --- | --- |
| 乾電池バッテリーボックスの+極 | ブレッドボードの+極の<strong class="red">右側</strong> | 以降、右側を6V電圧として扱うため注意 |
| 乾電池バッテリーボックスの-極 | ブレッドボードの-極 | - |

### ESP32

| 接続先1 | 接続先2 | 補足 |
| --- | --- | --- |
| ESP32の3.3V | ブレッドボードの+極の<strong class="red">左側</strong> | 以降、左側を3.3V電圧として扱うため注意 |
| ESP32のGND | ブレッドボードの-極 | - |

### TB6612FNG

| 接続先1 | 接続先2 | 補足 |
| --- | --- | --- |
| TB6612FNGのPWMA | config.jsonの`dc/pins/pwma`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 32<br>- config.esp32s3-devkitc1.json：GPIO 4 |
| TB6612FNGのAIN2 | config.jsonの`dc/pins/ain2`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 33<br>- config.esp32s3-devkitc1.json：GPIO 5 |
| TB6612FNGのAIN1 | config.jsonの`dc/pins/ain1`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 25<br>- config.esp32s3-devkitc1.json：GPIO 6 |
| TB6612FNGのSTBY | config.jsonの`dc/pins/stby`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 26<br>- config.esp32s3-devkitc1.json：GPIO 7 |
| TB6612FNGのBIN1 | config.jsonの`dc/pins/bin1`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 27<br>- config.esp32s3-devkitc1.json：GPIO 15 |
| TB6612FNGのBIN2 | config.jsonの`dc/pins/bin2`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 14<br>- config.esp32s3-devkitc1.json：GPIO 16 |
| TB6612FNGのPWMB | config.jsonの`dc/pins/pwmb`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 12<br>- config.esp32s3-devkitc1.json：GPIO 17 |
| TB6612FNGのVM | ブレッドボードの+極の<strong class="red">右側</strong> | モーターの電源（6V） |
| TB6612FNGのVCC | ブレッドボードの+極の<strong class="red">左側</strong> | ロジックの電源（3.3V） |
| TB6612FNGのGND | ブレッドボードの-極 | TB6612FNGには3つGNDピンがありますが、全てブレッドボードの-極に挿してください |

### DG01D-E

| 接続先1 | 接続先2 | 補足 |
| --- | --- | --- |
| DG01D-E（左車輪）のG | ブレッドボードの-極 | - |
| DG01D-E（左車輪）のH1 | config.jsonの`encoder/left/b`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 21<br>- config.esp32s3-devkitc1.json：GPIO 42 |
| DG01D-E（左車輪）のH2 | config.jsonの`encoder/left/a`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 19<br>- config.esp32s3-devkitc1.json：GPIO 41 |
| DG01D-E（左車輪）のV | ブレッドボードの+極の<strong class="red">左側</strong> | エンコーダの電源（3.3V）。H1・H2の信号もこの電圧になる |
| DG01D-E（左車輪）のM+ | TB6612FNGのA02 | - |
| DG01D-E（左車輪）のM- | TB6612FNGのA01 | - |
| DG01D-E（右車輪）のG | ブレッドボードの-極 | - |
| DG01D-E（右車輪）のH1 | config.jsonの`encoder/right/a`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 22<br>- config.esp32s3-devkitc1.json：GPIO 2 |
| DG01D-E（右車輪）のH2 | config.jsonの`encoder/right/b`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 23<br>- config.esp32s3-devkitc1.json：GPIO 1 |
| DG01D-E（右車輪）のV | ブレッドボードの+極の<strong class="red">左側</strong> | エンコーダの電源（3.3V）。H1・H2の信号もこの電圧になる |
| DG01D-E（右車輪）のM+ | TB6612FNGのB02 | - |
| DG01D-E（右車輪）のM- | TB6612FNGのB01 | - |

<br>

ESP32-DevKitC（config.esp32-classic.jsonに記載のデフォルト設定の場合）の配線図は、以下になります。

![エンコーダ付きモーターDG01D-EとESP32の配線図](/fritzing/png/encmobile.png)

:::note[配線の際のポイント]
DG01D-Eのケーブルは、上から
- G（GND）
- H1（エンコーダ）
- H2（エンコーダ）
- V（エンコーダの電源）
- M+（モーター）
- M-（モーター）

の順番になっています。

<br>

ただし、付属のケーブルは「色の順番が個体によって異なる」ことがあるようなので
- <strong class="red">ケーブルの色は信用せず</strong>、下図の向きから見たときの順番を確認してください

※ 逆順に接続すると、DG01D-Eが破損する可能性があります。


![ケーブルを挿したDG01D-E。ケーブルの色の順番を確認する向き](/images/encmobile_dg01de_cable.jpg)



:::

## 完成形

今回作成したロボットの完成形は下図のようになります。

![エンコーダ付移動ロボットの完成形](/images/encmobile_complete.jpg)

## 動作手順

以下手順で、動作の確認を行います。

### 起動手順

「<a href="/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認,smabo-app---smabo-mcuの接続確認,smabo-web---smabo-mcuの接続確認">こちらの起動手順</a>」の内容を実行してください。

その後、smabo-webの「設定（Config）」タブを開いてください。

### エンコーダ走行の有効化

smabo-webの「設定（Config）」タブにて

- 「dc_drive」を有効化し、
- 「dc_drive」の中の「encoder」を有効化

します。

![smabo-webのConfigでdc_driveとその中のencoderを有効化](/images/encmobile_config_encoder_enable.png)

### 動作確認

「走行（Drive）」タブにて、コントローラでsmaboを動作させた時に、
- 「位置（Position）」の値や「走行の軌跡（Trail Map）」での軌道が実際のsmaboの位置に合わせて変化

していればOKです。

![smabo-webのDriveタブのPositionとTrail Map](/images/encmobile_drive_odom.png)


<br>

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/encmobile_drive_real.mp4" type="video/mp4"></video>

## 次回

次回は、以下ロードマップの

- [ナビゲーション](/guides/nav/)

について解説します。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="nav"
       aria-label="smabo 製作ガイドのロードマップ図（次回：ナビゲーション をハイライト）"></svg>
</div>
