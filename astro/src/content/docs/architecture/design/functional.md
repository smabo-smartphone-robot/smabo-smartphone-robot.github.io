---
title: "機能要件"
description: "smabo ができることを、分野ごとに番号を付けて並べた一覧です。"
---

<div class="points">

**要点**

- 機能は 10 の分野、全部で 40 個。番号（FR-xx）で呼べる。
- どの部品が受け持つかと、くわしい説明のページを並べている。
- 「任意」の機能は、使うときだけ部品を足す（LLM のサービス・smabo-ros）。

</div>

機能要件は、システムが「何をするか」です。どれだけ速く・安全に動くかは[非機能要件](/architecture/design/non-functional/)に、誰がどう使うかは[ユースケース](/architecture/design/usecases/)にあります。
列の「部品」は、その機能を主に受け持つものです。

## 接続と中継

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-01 | スマホの中でサーバーを動かし、全部の部品をつなぐ（`:9090`、rosbridge v2.0 互換） | smabo-app | [通信のしくみ](/architecture/design/communication/) |
| FR-02 | つないだパス（`/web`・`/app`・`/esp32`・`/ext`）で誰が送ったかを見分け、決まった相手にだけ届ける | smabo-app | [接続先のパス](/architecture/design/communication/#接続先のパス) |
| FR-03 | `smabo-app.local` の名前で、サーバーを見つけられるようにする（mDNS） | smabo-app | [動かす場所の構成](/architecture/design/deployment/) |
| FR-04 | 操縦できるブラウザを 1 つに決め、引き継げるようにする（操作権） | smabo-app | [操作権](/architecture/design/communication/#操作権同時に操縦できるのは-1-つのブラウザだけ) |
| FR-05 | 機器の設定（REST）を、サーバーの `/devices/…` から中継する | smabo-app | [設定の中継](/architecture/design/communication/#設定の中継) |
| FR-06 | 接続している部品と外部端末の一覧を知らせる | smabo-app | [通信のしくみ](/architecture/design/communication/) |

## 走行

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-07 | ブラウザのキーとコントローラーで、台車を走らせる（`/cmd_vel`） | smabo-web・smabo-esp32 | [走行のキー操作](/architecture/design/components/#走行drive-タブのキー操作) |
| FR-08 | 指令がとぎれたら、機器が自分で車輪を止める（デッドマン） | smabo-esp32 | [ESP32 の動き](/architecture/design/esp32-flows/) |
| FR-09 | 車輪の回転からオドメトリを求める（`/odom`） | smabo-app | [関節・走行・センサー](/architecture/design/robot-info/) |
| FR-10 | 走行の種類（エンコーダの有無・駆動の方式）を、設定で選べるようにする | smabo-esp32 | [ESP32 の設定](/architecture/design/esp32-config/) |

## 関節

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-11 | アーム・首・ハンドの関節を、軌道で動かす（`/joint_trajectory`） | smabo-web・smabo-esp32 | [ESP32 の通信](/architecture/design/esp32-protocol/) |
| FR-12 | 関節の一覧と今の角度を知らせる（`/joint_info`・`/joint_states`） | smabo-app・smabo-esp32 | [関節・走行・センサー](/architecture/design/robot-info/) |
| FR-13 | 関節の角度を保存し、次の起動で戻す | smabo-esp32 | [ESP32 の構成](/architecture/design/esp32/) |
| FR-14 | 決めた関節を、ランダムに動かす | smabo-esp32 | [ESP32 の設定](/architecture/design/esp32-config/) |

## 顔と声

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-15 | スマホの画面に目を出し、まばたきと視線を動かす | smabo-app | [各部品の中身](/architecture/design/components/#smabo-app) |
| FR-16 | 表情を変え、結果を同じ id で返す | smabo-app | [メッセージの形](/architecture/design/messages/) |
| FR-17 | 表情を作り、編集する | smabo-app・smabo-web | [smabo の顔](/guides/smabo_face/) |
| FR-18 | 文章を読み上げ、結果を同じ id で返す | smabo-app | [音声](/architecture/design/speech/) |
| FR-19 | 話した言葉を文字にする（スマホ・LLM のサービス・機能拡張から選ぶ） | smabo-app | [音声](/architecture/design/speech/) |

## センサー

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-20 | スマホの IMU・GPS を送る | smabo-app | [トピック一覧](/architecture/design/topics/) |
| FR-21 | スマホのカメラの映像を、WebRTC でブラウザに送る | smabo-app・smabo-web | [ガイドの流れ: 基礎](/architecture/design/guide-flows-basic/) |
| FR-22 | LiDAR の 1 周分を送る（`/scan`） | smabo-esp32 | [ESP32 の通信](/architecture/design/esp32-protocol/) |
| FR-23 | 距離センサーの値と位置を送る（`/range`・`/sensor_info`） | smabo-esp32 | [関節・走行・センサー](/architecture/design/robot-info/) |
| FR-24 | センサーごとに、送るかどうかを切り替える | smabo-app | [スマホのセンサー](/guides/smabo_sensors/) |

## 画像処理

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-25 | カメラの画像から、顔・色・ArUco マーカー・QR コードを見つける | smabo-app | [画像処理](/architecture/design/vision/) |
| FR-26 | 見つけた物を、目で追う・首を向ける・体を向ける | smabo-app | [画像処理](/architecture/design/vision/) |

## LLM と MCP

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-27 | 声か文字で話しかけると、LLM が答えを考えて話す | smabo-app（任意で LLM のサービス） | [LLM と MCP](/architecture/design/llm/) |
| FR-28 | LLM がツールでロボットを動かし、状態を読む | smabo-app | [LLM と MCP](/architecture/design/llm/) |
| FR-29 | MCP に対応したアプリに、同じツールを出す（`/mcp`） | smabo-app | [LLM と MCP](/architecture/design/llm/) |
| FR-30 | LLM と MCP に許可することを、利用者が選ぶ | smabo-web・smabo-app | [LLM と MCP](/architecture/design/llm/) |
| FR-31 | 外部のプログラムが、ツールを足せるようにする | smabo-app | [LLM と MCP](/architecture/design/llm/) |

## 設定

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-32 | ESP32 とスマホの設定を、ブラウザから読み書きする | smabo-web | [設定の中継](/architecture/design/communication/#設定の中継) |
| FR-33 | ESP32 の Wi-Fi の設定を、Bluetooth で送る | smabo-web・smabo-esp32 | [ESP32 の設定](/architecture/design/esp32-config/) |
| FR-34 | ブラウザで選んだ状態を、読み込み直しても戻す | smabo-web | [リロード後の状態保持](/architecture/design/components/#リロード後の状態保持) |
| FR-35 | 画面を日本語と英語で出す | smabo-app・smabo-web | [画面仕様](/architecture/design/screens/) |

## ナビゲーションと動作計画（任意）

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-36 | 地図を作り（SLAM）、保存する | smabo-ros | [smabo-ros](/architecture/design/smabo-ros/) |
| FR-37 | 地図の上で、目的地まで走る（Nav2） | smabo-ros | [smabo-ros](/architecture/design/smabo-ros/) |
| FR-38 | アームの軌道を計画し、実行する（MoveIt2） | smabo-ros | [smabo-ros](/architecture/design/smabo-ros/) |

## 開発の支え

| ID | 機能 | 部品 | くわしい説明 |
|---|---|---|---|
| FR-39 | 実機の代わりに、ESP32 とスマホの動きをまねる | smabo-sim | [各部品の中身](/architecture/design/components/#smabo-sim) |
| FR-40 | トピックと型を 1 か所に書き、各リポジトリの写しを生成する | smabo-protocol | [各部品の中身](/architecture/design/components/#smabo-protocol) |
