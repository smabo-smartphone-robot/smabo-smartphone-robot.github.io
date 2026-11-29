---
title: "smabo-esp32"
description: "アクチュエータの制御とセンサ値の取得を担う smabo-esp32 をセットアップし、必要パーツの印刷・配線・動作確認までを行います。"
---

## ロードマップ

本ページは、以下ロードマップ「smabo-esp32」のガイドページです。

また、本ページは「[ベースパーツの作成](/guides/base/)」のガイドを実施している前提で話を進めます。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1150" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="esp32"
       aria-label="smabo 製作ガイドのロードマップ図（smabo-esp32 をハイライト）"></svg>
</div>

## 概要

本ページでは「smabo-esp32」のセットアップ手順について解説します。

smabo-esp32は
- esp32に繋いだセンサやアクチュエータの制御

の役割を担います。

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"web","to":"esp32","transport":"rest","lines":["esp32設定"]},{"from":"brain","to":"esp32","transport":"ws","lines":["制御値"]},{"from":"esp32","to":"brain","transport":"ws","lines":["センサ値"]}]' data-active="esp32"
       aria-label="smabo システム構成図（smabo-esp32 をハイライト）"></svg>
</div>

## 必要パーツ

本機能の実装に必要なパーツを以下に記載します。

| 部品名 | 商品URL | 備考 |
| --- | --- | --- |
| ESP32-DevKitC | [link](https://www.amazon.co.jp/dp/B0GTY64KDC) | 互換品でも可 |
| ブレッドボード（SAD101）<br> | [link](https://www.amazon.co.jp/dp/B00DSKCS68) | 一般的なブレッドボードは5穴ですが、こちらは6穴になっています。<br>6穴でないとESP32のサイズ的に横幅が足りないので注意してください |
| ジャンプワイヤー | [link](https://www.amazon.co.jp/dp/B06Y48V9DL) | - |
| 電池ボックス（単3×4本、電池スナップ対応） | [link](https://www.amazon.co.jp/dp/B011IJQ4DI) | 電池スナップ対応の方が、取り回しが良いのでお勧めです。 |
| 電池スナップ（電池ボックス用） | [link](https://www.monotaro.com/p/6866/1105/) | コネクタピン付きの方が、ブレッドボードに差しやすくて、抜けにくいのでお勧めです。 |
| 充電式単三電池 × 4 | [link](https://www.amazon.co.jp/dp/B00CWNMV4G) | 充電式の方がおすすめです。 |
| 電池充電器 | [link](https://www.amazon.co.jp/dp/B07FQJJ58Z) | - |
| サーボモータドライバ PCA9685 | [link](https://www.amazon.co.jp/dp/B01D1D0CX2) | 互換品でも可<br><br>「ハンド」「首振り」「ロボットアーム」のページの内容を実装する際に必要です。<br>これらの内容を実施しない場合は不要 |
| ミニブレッドボード | [link](https://www.amazon.co.jp/dp/B01KRAS4NC) | 裏面が粘着テープになっているもの |
| TB6612FNG搭載 デュアルモータードライバ | [link](https://www.amazon.co.jp/dp/B09C5MSYCC) | 互換品でも可（ただし、ピンヘッダ付きでないものは自分ではんだ付けする必要があります）<br><br>「移動ロボット」「エンコーダ付き移動ロボット」のページの内容を実装する際に必要です。<br>これらの内容を実施しない場合は不要 |

## パーツの印刷

今回、新たに追加されるパーツを3Dプリンタで印刷します。

> 3Dプリンタは機種によって「印刷する際に使用するソフト」が異なるため、ここでは具体的な設定手順ではなく、ポイントのみを記載します。

以下のパーツを図の向きに設定して、印刷してください。

:::note[印刷の際の注意点]
- パーツのつけ外しの際に、根本から折れにくくするため、凸部は横向きにして印刷
- サポート材は必ずONにした状態で印刷
:::

- smabo-hardware/stl/base/bread_board_stopper_bottom_l.stl
    ![3Dプリントしたブレッドボード固定パーツbread_board_stopper_bottom_l](/images/esp32_print_bread_board_stopper_bottom_l.png)

<br>

- smabo-hardware/stl/base/bread_board_stopper_bottom_r.stl
    ![3Dプリントしたブレッドボード固定パーツbread_board_stopper_bottom_r](/images/esp32_print_bread_board_stopper_bottom_r.png)

<br>

- smabo-hardware/stl/base/bread_board_stopper.stl
    ![3Dプリントしたブレッドボード固定パーツbread_board_stopper](/images/esp32_print_bread_board_stopper.png)

<br>

- smabo-hardware/stl/base/mini_bread_board_stand.stl
    ![3Dプリントしたミニブレッドボード用スタンド](/images/esp32_print_mini_bread_board_stand.png)

<br>

- smabo-hardware/stl/base/pca9685_stopper_l.stl
    ![3Dプリントしたサーボドライバ固定パーツpca9685_stopper_l](/images/esp32_print_pca9685_stopper_l.png)

<br>

- smabo-hardware/stl/base/pca9685_stopper_r_bottom.stl
    ![3Dプリントしたサーボドライバ固定パーツpca9685_stopper_r_bottom](/images/esp32_print_pca9685_stopper_r_bottom.png)

<br>

- smabo-hardware/stl/base/pca9685_stopper_r_top.stl
    ![3Dプリントしたサーボドライバ固定パーツpca9685_stopper_r_top](/images/esp32_print_pca9685_stopper_r_top.png)

<br>

- 【オプション】smabo-hardware/stl/base/in_base_plate_wire_hole.stl
    ![3Dプリントした仕切りパーツin_base_plate_wire_hole](/images/esp32_print_in_base_plate_wire_hole.png)
    - 本パーツは、「smabo内の仕切り」として使用できます。
    ![smabo内の仕切りとして取り付けたin_base_plate](/images/esp32_in_base_plate_partition.jpg)

## ブレッドボードについて

SAD101は購入時の状態では、＋極の真ん中にジャンプワイヤーが挿さっています。

smaboでは、
- +極の「**右側**」を6V電源（乾電池×4）用
- +極の「**左側**」を3.3V電源（ESP32からの出力）用

として使用します。

※ 左側を3.3Vにするのは、ESP32の信号ピン（3.3V系）に、3.3Vより高い電圧の信号が入らないようにするためです。

![ブレッドボードの電源レーン（左側が3.3V、右側が6V）](/images/esp32_breadboard_power_rails.png)

<br>

そのため、真ん中のジャンプワイヤーは外してください。

![ブレッドボード中央のジャンプワイヤーを外す](/images/esp32_breadboard_remove_jumper.png)

:::note[ブレッドボードの中身について]
ブレッドボードの裏面を見てみると、金属の棒が固定してあることがわかります。

<img src="/images/esp32_breadboard_back.png" width="300">

<br>
<br>

そのため、「同じ棒と繋がっている穴」に、複数のジャンプワイヤーを刺した場合、それらは回路的に繋がることになります。

![ブレッドボード上で回路が繋がる穴の並び](/images/esp32_breadboard_connection.png)

<br>

特に、SAD101の場合
- +極のみ真ん中で途切れていて左右に分かれている

ため、ジャンプワイヤーは、「+極を1直線に繋ぐために付いていた」ということになります。

※ 今回は、先述の通り左右で違う電源を使用するため、外しています
:::

## 組み立て手順

以下動画のように、必要パーツを組み立てます。

※ 動画には、前回までに印刷したパーツも含まれます

<p>
  <iframe src="/assembly_movie/base_bread_board.html" title="smabo-esp32 組み立て手順"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

:::note[組み立ての際のポイント]
各パーツを使って、ブレッドボード、PCA9685、ミニブレッドボードを取り付けてください。

なお、特に以下の点には注意してください。
- ESP32はブレッドボードの左端に差し込んでください
- ミニブレッドボードは、背面の粘着テープを使って貼り付けてください
- バッテリーボックスはsmaboの中に配置し、ジャンプワイヤーのみを外側に出して、ブレッドボードに挿す形で配線してください
  - 配線位置については、「配線」の章にて説明します

![ESP32・ブレッドボード・サーボドライバの組み立て位置](/images/esp32_assembly_points.jpg)
:::

## 配線

:::caution[ブレッドボードの+極について]
SAD101購入時についていた、<strong class="red">+極のジャンプワイヤーは必ず外してください</strong>。
ついたままだと、<strong class="red">ESP32, アクチュエータが破損する</strong>可能性があります。
![ブレッドボード中央のジャンプワイヤーを外す](/images/esp32_breadboard_remove_jumper.png)
:::

<br>

今回は、アクチュエータなどは動かさないため、以降の準備として「乾電池バッテリーの配線」のみを行います。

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

先述したように、+極は右側と左側で扱う電圧が異なるため
- 今後の配線で、<strong class="red">+極の片方に6V, 3.3V電源を混在させると、ESP32やアクチュエータが破損する原因になる</strong>

ため、配線の際は十分に注意してください。

<br>

ESP32-DevKitC（config.esp32-classic.jsonに記載のデフォルト設定の場合）の配線図は、以下になります。

![ESP32-DevKitCと電池ボックスの配線図](/fritzing/png/esp32_battery_box.png)

<!-- ## 完成形

今回作成したロボットの完成形は下図のようになります。

＜ここに完成形の画像を入れる＞ -->

## smabo-esp32のセットアップ

### Thonny（書き込みソフト）のインストール

以下サイトから、PCのOSにあったThonnyのインストーラーのDL、インストールを行います。

https://thonny.org/

<br>

インストールが完了したら、Thonnyを起動してください。

#### ソースコードの書き込み

ESP32とパソコンをUSBケーブルで接続した状態で、右下のボタンをクリックし「MicroPython(ESP32)」を選択します。

![ThonnyでインタプリタにMicroPython(ESP32)を選択](/images/esp32_thonny_select_interpreter.jpg)

<br>

その後、「smabo-esp32」内のpythonファイルを全て選択した状態で右クリックし、「/にアップロード」を選択すると、esp32に書き込まれます。

![Thonnyでソースコードをesp32にアップロード](/images/esp32_thonny_upload_source.jpg)

#### 設定ファイルの書き込み

次に、設定ファイルを書き込みます。

configsディレクトリからお手持ちのesp32の種類にあったjsonファイルを選択し、「config.json」という名前でコピーを作成します。

![設定ファイルをコピーしてconfig.jsonを作成](/images/esp32_config_copy.jpg)

<br>

以下項目を、環境に応じて記載してください。
- `wifi/ssid`：接続ネットワークのSSID
- `wifi/password`：接続ネットワークのpassword

:::note[接続先WiFiの周波数について]

WiFiの周波数には2.4GHzと、5GHzの2種類がありますが、
- esp32は、2.4GHzにしか対応していない

ため注意してください。

<br>

一般に、
- Buffalo-G-ooooのようにSSIDに「G」がついている場合は、2.4GHz
- Buffalo-A-ooooのようにSSIDに「A」がついている場合は、5GHz

となるため、ここで指定するSSIDは「G」がついている方にしてください。
:::

![config.jsonにWi-FiのSSID・パスワード・IPアドレスを設定](/images/esp32_config_wifi_ip.jpg)

<br>

設定の記入が完了したら、ソースコードの時と同様に、config.jsonをesp32へ書き込みます。

![Thonnyでconfig.jsonをesp32へ書き込み](/images/esp32_config_upload.jpg)

## 動作手順

### 起動手順

「<a href="/guides/startup/" data-steps="smabo-brainの起動,smabo-webの起動,smabo-brain---smabo-webの接続,smabo-brain---esp32の接続,smabo-web---esp32の接続">こちらの起動手順</a>」の内容を実行してください。

<br>

各種プログラムの起動、通信が確認できればOKです。

## 次回

次回は、以下ロードマップの

- [ハンド](/guides/hand/)
- [首振り](/guides/neck/)
- [移動ロボット](/guides/mobile/)
- [ロボットアーム](/guides/arm/)
- [smabo-brain-ros](/guides/brainros/)

について解説します。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1150" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="hand,neck,mobile,arm,brainros"
       aria-label="smabo 製作ガイドのロードマップ図（次回：ハンド・首振り・移動ロボット・ロボットアーム・smabo-brain-ros を交互にハイライト）"></svg>
</div>
