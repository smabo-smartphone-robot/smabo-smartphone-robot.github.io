---
title: "smabo-app"
description: "スマホのアプリと、その中で動くサーバー（smabo_hub）の中の作りです。"
---

<div class="points">

**要旨**

- smabo-appのサーバーはFlutterに頼らないDartのパッケージで、PCでも動く。

</div>

役割とつなぎ方は、[コンポーネントの役割](/architecture/design/components/)にあります。このページでは、中の作りを書きます。

アプリ自身も `ws://127.0.0.1:9090` にクライアントとしてつなぎ、センサーをpublishします。
`/robot_face/look_at`・`/robot_face/expression`・`/speech/say` を受けて目や発話を制御します。
設定は端末のREST API（`:8081`、`GET/POST /config`、表情は `/face/…`）で読み書きします。

`smabo_hub` はFlutterに依存しないDartのパッケージ（`packages/smabo_hub`）で、PCでも `dart run smabo_hub` で動かせます。スマホなしでsmabo-simをつなぐときに使います。
同梱するsmabo-webは、smabo-webのGitHub Releasesのzipを `tools/fetch_web.sh` で取り込んだものです。

## サーバー（smabo_hub）の中身

@tbl-n83に、サーバー（smabo_hub）の中身をまとめます。

| 中身 | ファイル |
|---|---|
| 部品の組み立てとHTTP・WebSocketの受け付け | `hub.dart` |
| トピックの振り分け（中身は知らない） | `router.dart` |
| 1つの接続（`/hello` で名乗った名前など） | `conn.dart` |
| ロボットの機器をまとめる（`/joint_info` など） | `robot.dart` |
| 操縦する画面と操作権 | `operators.dart`・`control.dart` |
| 音声と文字をLLMにつなぐ | `conversation.dart` |
| オドメトリー | `odometry.dart` |
| 関節の一覧・移動ロボットの情報・アームの形の読み取りと確認 | `joints.dart`・`mobile_robot.dart`・`arm.dart` |
| 部品の接続状態（`get_status` 用） | `parts.dart` |
| 距離センサーの位置（`/sensor_info`）と、進む先の障害物 | `obstacles.dart` |
| LLMの会話・ツール・MCPサーバー・設定 | `llm/`（[LLMとMCP](/architecture/design/llm/#しくみ)） |
| 設定の中継（`/devices/…`）とsmabo-webの配信 | `gateway.dart` |
| mDNS（`smabo-app.local`） | `mdns.dart` |

: サーバー（smabo_hub）の中身 {#tbl-n83}

スマホのIMU（`/imu/data`）は、smabo-rosの `hub_bridge` が時刻をROSの時刻に直して `/imu/data` に出します。
SLAMでの使い道は [スマホ IMU の評価](/architecture/design/smabo-ros-tuning/#スマホimuの評価2026-11-22の実測) を参照してください。

## アプリ（Flutter側）の中身

@fig-f82に、smabo-appの4つの層を示します。

![smabo-appの中は4つの層。画面（ui/：顔・設定・顔の設定・smabo-web）が状態（state/ のAppState）を使う。AppStateは、サービス（services/：センサー・音声・読み上げ・画像処理・カメラ・設定API）を動かす。通信（core/wire/）が127.0.0.1:9090のサーバーにつなぐ](/images/design/app_parts.drawio.svg)

: smabo-appの4つの層 {#fig-f82}

@tbl-m5に、層ごとの中身とファイルをまとめます。

| 層 | 中身 | ファイル（`lib/` の下） |
|---|---|---|
| 画面 | 顔、設定、顔の設定、アプリの中のsmabo-web。顔の上に接続と声の帯、下にセンサーのオン・オフの帯を重ね、しばらく触らなければ隠す | `ui/face/`・`ui/settings/`・`ui/web/`・`ui/home_pager.dart`・`ui/widgets/` |
| 状態 | サービスと接続をつなぎ、変わったら画面に知らせる。表情の選択と編集、スマホの設定（REST） | `state/app_state.dart`・`app_state_expressions.dart`・`app_state_config.dart` |
| サービス | サーバーを動かす、IMU・GPS、音声認識、読み上げ、画像処理、カメラの映像、設定API（`:8081`） | `services/hub_service.dart`・`sensor_service.dart`・`speech_service.dart`・`tts_service.dart`・`vision_service.dart`・`webrtc_service.dart`・`config_server.dart` |
| 通信 | サーバーへのWebSocket（切れたらつなぎ直す）、ROSと同じ形のJSONを作る・読む、結果の返る指令 | `core/connection/`・`core/wire/ws_client.dart`・`ros_compat.dart`・`commands.dart` |
| データの形と計算 | アプリの設定、目の形と表情、スマホの設定のJSON、画像処理の設定と判断（OpenCVを使わない部分）、画面の言葉 | `core/models/`・`core/vision/`・`core/i18n/` |

: 層ごとの中身とファイル {#tbl-m5}

- ROSのメッセージの形を知るのは `ros_compat.dart` だけ。アプリはROSを動かさず、ROSと同じ形のJSONを送り受けする。
- サービスは画面のことを知らない。`AppState` が、サービスと画面の両方をつなぐ。
- 画面の言葉は英語の文をそのまま鍵にし、日本語は `core/i18n/ja.dart` にある。`test/i18n_test.dart` が、`lib/` のすべての言葉に日本語があるかを確かめる。

## スマホのIMUの向き

`sensor_service.dart` は、ジャイロの値が来るたびにIMUの値を1つ作ります。時刻は、送った時刻ではなく、センサーが測った時刻です。
前の値から `0.8 / rate_hz` 秒たっていないものは捨てます（少しだけ早いものは通し、揺らぎで送る回数が半分へ減らないようにするため）。

向き（`orientation`）は、ジャイロと加速度を混ぜる相補フィルターで求めます（[計算のしかた](/architecture/design/algorithms/#スマホのimuの向き相補フィルター)）。

## 走った量の計算（オドメトリー）

`/mobile_robot_info` で動いた量を測れると知らせた機器の `/wheel_vels`（左右の車輪の速さと、測った時間）を使います。
サーバーの `odometry.dart` が、差動二輪の運動学で位置と向きを足していきます（[計算のしかた](/architecture/design/algorithms/#走った量の計算オドメトリー)）。

- 機器が自分の `/odom` を送っているときは、サーバーは計算しません。
- スマホの設定でオドメトリーを切ると、`/odom` は送らない。LLMのツールが走った距離を知るための計算は続ける。

## アームの手先を動かす計算

LLMのツール `move_arm` が手先を動かすとき、関節の角度はサーバーの `arm.dart` が求めます。
解き方は、減衰最小二乗法による逆運動学です（[計算のしかた](/architecture/design/algorithms/#アームの手先を動かす計算逆運動学)）。
