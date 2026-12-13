---
title: "ナビゲーション"
description: "必要な構成：smabo-app + smabo-esp32 + smabo-ros"
---


## ロードマップ

本ページは、以下ロードマップ「ナビゲーション」のガイドページです。

また、本ページは「[エンコーダ付移動ロボット](/guides/encmobile/)」「[smabo-ros](/guides/smabo-ros/)」のガイドを実施している前提で話を進めます。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="nav"
       aria-label="smabo 製作ガイドのロードマップ図（ナビゲーション をハイライト）"></svg>
</div>

## 概要

本ページでは「ナビゲーション」機能の実装について解説します。

<br>

具体的には、以下の内容を実施します。

- SLAMの実施
    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav_slam_real.mp4" type="video/mp4"></video>
- ナビゲーションの実施
    <video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav_goal_real.mp4" type="video/mp4"></video>

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"web","to":"app","transport":"ws","lines":["手動の速度指令"]},{"from":"ros","to":"app","transport":"ws","lines":["速度指令"]},{"from":"app","to":"esp32","transport":"ws","lines":["速度指令"]},{"from":"esp32","to":"app","transport":"ws","lines":["LiDAR値","車輪の速度"]},{"from":"app","to":"ros","transport":"ws","lines":["LiDAR値","車輪の速度"]}]' data-active="ros,app,esp32"
       aria-label="smabo システム構成図（smabo-ros・smabo-app・smabo-esp32 をハイライト）"></svg>
</div>


## 必要パーツ

「[エンコーダ付移動ロボット](/guides/encmobile/)」のパーツに加えて、以下のパーツが必要です。

| 部品名 | 商品URL | 備考 |
| --- | --- | --- |
| LiDAR（LDROBOT LD19） | - | - |
| ブレッドボード-JST-ZHRケーブル(4ピン×1.5mmピッチ シングルコネクタ) | [link](https://www.marutsu.co.jp/GoodsDetail.jsp?salesGoodsCode=2238003) | LD19をESP32に接続するために使用（LD19の付属品としてついてくる場合は不要） | 

## パーツの印刷

今回、新たに追加されるパーツを3Dプリンタで印刷します。

> 3Dプリンタは機種によって「印刷する際に使用するソフト」が異なるため、ここでは具体的な設定手順ではなく、ポイントのみを記載します。

<br>

以下のパーツを図の向きに設定して、印刷してください。

:::note[印刷の際の注意点]
- パーツのつけ外しの際に、根本から折れにくくするため、凸部は横向きにして印刷
- サポート材は必ずONにした状態で印刷
:::

- smabo-hardware/stl/lidar/ld19/ld19_base.stl
    ![3DプリントしたLD19の土台パーツld19_base](/images/nav_print_ld19_base.png)

<br>

- smabo-hardware/stl/lidar/ld19/ld19_stopper1.stl
    ![3DプリントしたLD19固定パーツld19_stopper1](/images/nav_print_ld19_stopper1.png)

<br>

- smabo-hardware/stl/lidar/ld19/ld19_stopper2.stl
    ![3DプリントしたLD19固定パーツld19_stopper2](/images/nav_print_ld19_stopper2.png)

## 組み立て手順

以下動画のように、必要パーツを組み立てます。

※ 動画には、前回までに印刷したパーツも含まれます

<p>
  <iframe src="/assembly_movie/smabo_DG01D-E_ld19.html" title="ナビゲーション 組み立て手順"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

## 配線

:::caution[ブレッドボードの+極について]
SAD101購入時についていた、<strong class="red">+極のジャンプワイヤーは必ず外してください</strong>。
ついたままだと、<strong class="red">ESP32, アクチュエータが破損する</strong>可能性があります。
![ブレッドボード中央のジャンプワイヤーを外す](/images/esp32_breadboard_remove_jumper.png)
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

### LD19

| 接続先1 | 接続先2 | 補足 |
| --- | --- | --- |
| LD19のTx | config.jsonの`lidar/rx`に設定したESP32のピン | それぞれのデフォルトピンは以下<br>- config.esp32-classic.json：GPIO 4<br>- config.esp32s3-devkitc1.json：GPIO 18 |
| LD19のPWM | ブレッドボードの-極 | 回転速度の制御入力。外部から速度制御しないため、GNDにつないで内蔵の速度制御（10Hz）で回す |
| LD19のP5V | ESP32の5V | LiDARの電源（5V）。<strong class="red">3.3Vでは動かないため、+極の左側ではなくESP32の5Vピンに直接つなぐ</strong> |
| LD19のGND | ブレッドボードの-極 | - |

<br>

ESP32-DevKitC（config.esp32-classic.jsonに記載のデフォルト設定の場合）の配線図は、以下になります。

![LiDAR LD19・エンコーダ付きモーターDG01D-EとESP32の配線図](/fritzing/png/nav.png)

## 完成形

今回作成したロボットの完成形は下図のようになります。

![LiDAR LD19を載せたナビゲーションロボットの完成形](/images/nav_complete.jpg)

## 動作手順

以下手順で、動作の確認を行います。

### 起動手順

「<a href="/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認,smabo-app---esp32の接続確認,smabo-web---esp32の接続確認,smabo-rosの起動,smabo-rosの操作画面を開く,smabo-app---外部端末smabo-rosの接続確認">こちらの起動手順</a>」の内容を実行してください。

<br>

次に、smabo-webの「設定（Config）」タブにて

- 「dc_drive」と、その中の「encoder」
- 「lidar」

を有効化します。

### 地図作成

SLAMの手順を説明します。

smabo-rosの操作画面の「ナビゲーション（Navigation）」タブで、「Nav2 を開始（Start Nav2）」をクリックし、「Nav2 実行中、地図なし（Nav2 running, no map）」と表示されるまで待ちます。

smabo-rosの操作画面の「ナビゲーション（Navigation）」タブの「SLAM」にて、「SLAM を開始（Start SLAM）」をクリックします。

![smabo-rosの操作画面のNavigation/SLAMタブ。「Start SLAM」ボタンを赤枠で囲んだ画面](/images/nav_slam_start.png)

<br>

smabo-webの「走行（Drive）」タブにて、コントローラーでsmaboを操作して、地図を作成します。
  - smabo-web（「走行（Drive）」タブ）とsmabo-rosの操作画面（「ナビゲーション（Navigation）」タブ）をブラウザで左右に並べると、smaboを操作しながら、地図の作成状況を確認できます。

![左側にsmabo-webの「Drive」タブ、右側にsmabo-rosの操作画面の「Navigation」タブを並べ、Viewに作成途中の地図が表示されている画面](/images/nav_slam_drive_split.png)


<br>


地図が完成したら、任意の地図名を入力して「保存（Save）」をクリックします。

![smabo-rosの操作画面のNavigation/SLAMタブ。地図名の入力欄と「Save」ボタンを赤枠で囲んだ画面](/images/nav_slam_save.png)




<br>
<br>

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav_slam_real.mp4" type="video/mp4"></video>

### ナビゲーション

smabo-rosの操作画面の「ナビゲーション（Navigation）」タブの「ナビゲーション（Navigation）」にて、先ほど作成したマップを選択し、「ナビゲーションを開始（Start Navigation）」をクリックします。

![smabo-rosの操作画面のNavigation/Navigationタブ。マップ名の選択欄と「Start Navigation」ボタンを赤枠で囲んだ画面](/images/nav_nav_start.png)

<br>


「表示（View）」の「Nav2 のゴール（Nav2 Goal）」ボタンをクリックします。

![smabo-rosの操作画面のNavigationタブ。Viewの「Nav2 Goal」ボタンを赤枠で囲んだ画面](/images/nav_goal_button.png)

<br>


地図上の任意の位置を指定すると、そこに向かってsmaboが走行を開始します。
  - 矢印の位置：ゴール位置
  - 矢印の向き：ゴールした後にsmaboのむく方向

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav_goal_web.mp4" type="video/mp4"></video>

:::note
地図上のsmaboの自己位置がずれた場合は「位置の推定（Pose Estimate）」にて、自己位置を補正できます。

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav_pose_estimate_web.mp4" type="video/mp4"></video>
:::

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/nav_goal_real.mp4" type="video/mp4"></video>


## 次回

本ページは、ロードマップ上の終着点のひとつです。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="nav"
       aria-label="smabo 製作ガイドのロードマップ図（ナビゲーション をハイライト）"></svg>
</div>
