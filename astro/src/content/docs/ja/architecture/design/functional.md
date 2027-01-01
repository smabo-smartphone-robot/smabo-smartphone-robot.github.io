---
title: "機能要件"
description: "smaboができることを、分野ごとに番号を付けて並べた一覧です。"
---

<div class="points">

**要旨**

- 機能は10の分野、全部で40個。番号（FR-xx）で呼べる。
- どのコンポーネントが受け持つかと、くわしい説明のページを並べている。
- 「任意」の機能は、使うときだけコンポーネントを足す（LLMのサービス・smabo-ros）。

</div>

機能要件は、システムが「何をするか」です。どれだけ速く・安全に動くかは[非機能要件](/ja/architecture/design/non-functional/)に、誰がどう使うかは[ユースケース](/ja/architecture/design/usecases/)にあります。
列の「コンポーネント」は、その機能を主に受け持つものです。

## 接続と中継

@tbl-d18に、接続と中継をまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-01 | スマホの中でサーバーを動かし、全部のコンポーネントをつなぐ（`:9090`、rosbridge v2.0互換） | smabo-app | [通信のしくみ](/ja/architecture/design/communication/) |
| FR-02 | 送られたトピックを、受け取りを申し込んだ相手に届ける | smabo-app | [サーバーの振り分け](/ja/architecture/design/routing/#サーバーの振り分け) |
| FR-03 | `smabo-app.local` の名前で、サーバーを見つけられるようにする（mDNS） | smabo-app | [動かす場所の構成](/ja/architecture/design/deployment/) |
| FR-04 | 操縦できるブラウザーを1つに決め、引き継げるようにする（操作権） | smabo-app | [操作権](/ja/architecture/design/routing/#操作権同時に操縦できるのは1つのブラウザーだけ) |
| FR-05 | 機器の設定（REST）を、サーバーの `/devices/…` から中継する | smabo-app | [設定の中継](/ja/architecture/design/config-relay/#設定の中継) |
| FR-06 | つながっているものの一覧を知らせる | smabo-app | [通信のしくみ](/ja/architecture/design/communication/) |

: 接続と中継 {#tbl-d18}

## 走行

@tbl-j79に、走行をまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-07 | ブラウザーのキーとコントローラーで、台車を走らせる（`/cmd_vel`） | smabo-web・smabo-mcu | [走行のキー操作](/ja/architecture/design/web/#走行driveタブのキー操作) |
| FR-08 | 指令がとぎれたら、機器が自分で車輪を止める（指令のタイムアウト） | smabo-mcu | [マイコンの動き](/ja/architecture/design/mcu-flows/) |
| FR-09 | 車輪の回転からオドメトリーを求める（`/odom`） | smabo-mcu | [関節・走行・センサー](/ja/architecture/design/robot-info/) |
| FR-10 | 走行の種類（エンコーダーの有無・駆動の方式）を、設定で選べるようにする | smabo-mcu | [マイコンの設定](/ja/architecture/design/mcu-config/) |

: 走行 {#tbl-j79}

## 関節

@tbl-g5に、関節をまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-11 | アーム・首・ハンドの関節を、軌道で動かす（`/joint_trajectory`） | smabo-web・smabo-mcu | [マイコンの通信](/ja/architecture/design/mcu-protocol/) |
| FR-12 | 関節の一覧と今の角度を知らせる（`/joint_info`・`/joint_states`） | smabo-app・smabo-mcu | [関節・走行・センサー](/ja/architecture/design/robot-info/) |
| FR-13 | 関節の角度を保存し、次の起動で戻す | smabo-mcu | [マイコンの構成](/ja/architecture/design/mcu/) |
| FR-14 | 決めた関節を、ランダムに動かす | smabo-mcu | [マイコンの設定](/ja/architecture/design/mcu-config/) |

: 関節 {#tbl-g5}

## 顔と声

@tbl-d80に、顔と声をまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-15 | スマホの画面に目を出し、まばたきと視線を動かす | smabo-app | [各コンポーネントの中身](/ja/architecture/design/app/) |
| FR-16 | 表情を変え、結果を同じidで返す | smabo-app | [トピックとメッセージ](/ja/architecture/design/topics/#robot_faceexpression) |
| FR-17 | 表情を作り、編集する | smabo-app・smabo-web | [smaboの顔](/ja/guides/smabo_face/) |
| FR-18 | 文章を読み上げ、結果を同じidで返す | smabo-app | [音声](/ja/architecture/design/speech/) |
| FR-19 | 話した言葉を文字にする（スマホ・LLMのサービス・機能拡張から選ぶ） | smabo-app | [音声](/ja/architecture/design/speech/) |

: 顔と声 {#tbl-d80}

## センサー

@tbl-e28に、センサーをまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-20 | スマホのIMU・GPSを送る | smabo-app | [トピックとメッセージ](/ja/architecture/design/topics/#センサー) |
| FR-21 | スマホのカメラの映像を、WebRTCでブラウザーに送る | smabo-app・smabo-web | [ガイドの流れ: 基礎](/ja/architecture/design/guide-flows-basic/) |
| FR-22 | LiDARの1周分を送る（`/scan`） | smabo-mcu | [マイコンの通信](/ja/architecture/design/mcu-protocol/) |
| FR-23 | 距離センサーの値と位置を送る（`/range`・`/sensor_info`） | smabo-mcu | [関節・走行・センサー](/ja/architecture/design/robot-info/) |
| FR-24 | センサーごとに、送るかどうかを切り替える | smabo-app | [スマホのセンサー](/ja/guides/smabo_sensors/) |

: センサー {#tbl-e28}

## 画像処理

@tbl-k91に、画像処理をまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-25 | カメラの画像から、顔・色・ArUcoマーカー・QRコードを見つける | smabo-app | [画像処理](/ja/architecture/design/vision/) |
| FR-26 | 見つけた物を、目で追う・首を向ける・体を向ける | smabo-app | [画像処理](/ja/architecture/design/vision/) |

: 画像処理 {#tbl-k91}

## LLMとMCP

@tbl-m33に、LLMとMCPをまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-27 | 声か文字で話しかけると、LLMが答えを考えて話す | smabo-app（任意でLLMのサービス） | [LLMとMCP](/ja/architecture/design/llm/) |
| FR-28 | LLMがツールでロボットを動かし、状態を読む | smabo-app | [LLMとMCP](/ja/architecture/design/llm/) |
| FR-29 | MCPに対応したアプリに、同じツールを出す（`/mcp`） | smabo-app | [LLMとMCP](/ja/architecture/design/llm/) |
| FR-30 | LLMとMCPに許可することを、利用者が選ぶ | smabo-web・smabo-app | [LLMとMCP](/ja/architecture/design/llm/) |
| FR-31 | 外部のプログラムが、ツールを足せるようにする | smabo-app | [LLMとMCP](/ja/architecture/design/llm/) |

: LLMとMCP {#tbl-m33}

## 設定

@tbl-d62に、設定をまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-32 | マイコンとスマホの設定を、ブラウザーから読み書きする | smabo-web | [設定の中継](/ja/architecture/design/config-relay/#設定の中継) |
| FR-33 | マイコンのWi-Fiの設定を、Bluetoothで送る | smabo-web・smabo-mcu | [マイコンの設定](/ja/architecture/design/mcu-config/) |
| FR-34 | ブラウザーで選んだ状態を、読み込み直しても戻す | smabo-web | [リロード後の状態保持](/ja/architecture/design/web/#リロード後の状態保持) |
| FR-35 | 画面を日本語と英語で出す | smabo-app・smabo-web | [画面仕様](/ja/architecture/design/screens/) |

: 設定 {#tbl-d62}

## ナビゲーションと動作計画（任意）

@tbl-f38に、ナビゲーションと動作計画（任意）をまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-36 | 地図を作り（SLAM）、保存する | smabo-ros | [smabo-ros](/ja/architecture/design/smabo-ros/) |
| FR-37 | 地図の上で、目的地まで走る（Nav2） | smabo-ros | [smabo-ros](/ja/architecture/design/smabo-ros/) |
| FR-38 | アームの軌道を計画し、実行する（MoveIt2） | smabo-ros | [smabo-ros](/ja/architecture/design/smabo-ros/) |

: ナビゲーションと動作計画（任意）{#tbl-f38}

## 開発の支え

@tbl-m60に、開発の支えをまとめます。

| ID | 機能 | コンポーネント | くわしい説明 |
|---|---|---|---|
| FR-39 | 実機の代わりに、マイコンとスマホの動きをまねる | smabo-sim | [各コンポーネントの中身](/ja/architecture/design/sim/) |
| FR-40 | トピックと型を1か所に書き、各リポジトリーの写しを生成する | smabo-protocol | [各コンポーネントの中身](/ja/architecture/design/components/#smabo-protocol) |

: 開発の支え {#tbl-m60}
