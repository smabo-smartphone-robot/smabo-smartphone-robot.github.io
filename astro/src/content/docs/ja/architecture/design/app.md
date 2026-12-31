---
title: "smabo-app"
description: "スマホのアプリと、その中で動くサーバー（smabo_server）の中の作りです。"
---

<div class="points">

**要旨**

- smabo-appのサーバーはFlutterに頼らないDartのパッケージで、PCでも動く。
- smabo-appは、顔の画面を前に出したまま使う。バックグラウンドには、今は意図して対応していない。

</div>

役割とつなぎ方は、[コンポーネントの役割](/ja/architecture/design/components/)にあります。このページでは、中の作りを書きます。

アプリ自身も `ws://127.0.0.1:9090` にクライアントとしてつなぎ、センサーをpublishします。
`/robot_face/look_at`・`/robot_face/expression`・`/speech/say` を受けて目や発話を制御します。
設定は端末のREST API（`:8081`、`GET/POST /config`、表情は `/face/…`）で読み書きします。

`smabo_server` はFlutterに依存しないDartのパッケージ（`packages/smabo_server`）で、PCでも `dart run smabo_server` で動かせます。スマホなしでsmabo-simをつなぐときに使います。
同梱するsmabo-webは、smabo-webのGitHub Releasesのzipを `tools/fetch_web.sh` で取り込んだものです。

## サーバー（smabo_server）の中身

@tbl-n83に、サーバー（smabo_server）の中身をまとめます。

| 中身 | ファイル |
|---|---|
| 部品の組み立てとHTTP・WebSocketの受け付け | `server.dart` |
| トピックの振り分け（中身は知らない） | `router.dart` |
| 1つの接続（`/hello` で名乗った名前など） | `conn.dart` |
| ロボットの機器をまとめる（`/joint_info` など） | `robot.dart` |
| 操縦する画面と操作権 | `operators.dart`・`control.dart` |
| 音声と文字をLLMにつなぐ | `conversation.dart` |
| 関節の一覧・移動ロボットの情報・アームの形の読み取りと確認 | `joints.dart`・`mobile_robot.dart`・`arm.dart` |
| 部品の接続状態（`get_status` 用） | `parts.dart` |
| 距離センサーの位置（`/sensor_info`）と、進む先の障害物 | `obstacles.dart` |
| センサーの値・電池・部品の問題の最新（`/sensor_values`・`/battery_state`・`/diagnostics`。`get_status` 用） | `readings.dart` |
| 止める仕組み（`/emergency_stop`。止めている間は動かす指令を配らない） | `emergency_stop.dart` |
| LLMの会話・ツール・MCPサーバー・設定 | `llm/`（[LLMとMCP](/ja/architecture/design/llm/#しくみ)） |
| 設定の中継（`/devices/…`）とsmabo-webの配信 | `gateway.dart` |
| mDNS（`smabo-app.local`） | `mdns.dart` |

: サーバー（smabo_server）の中身 {#tbl-n83}

スマホのIMU（`/imu/data`）は、smabo-rosの `server_bridge` が時刻をROSの時刻に直して `/imu/data` に出します。
SLAMでの使い道は [スマホ IMU の評価](/ja/architecture/design/smabo-ros-tuning/#スマホimuの評価2026-11-22の実測) を参照してください。

## 前に出して使う（バックグラウンドには対応しない）

smabo-appは、顔の画面を前に出したまま使います。
ほかのアプリを前にしたとき（バックグラウンド）の動作には、今は意図して対応していません。
@tbl-b31に、そのためのコードの状態をまとめます。

| 項目 | 今の状態 | 根拠 |
|---|---|---|
| 裏で動き続ける仕組み | 入れていない。Androidのフォアグラウンドサービスも、アプリの状態の変化の処理もない | 独自 |
| 画面を消さない | Androidは`MainActivity.kt`の`FLAG_KEEP_SCREEN_ON`、iOSは`AppDelegate.swift`の`isIdleTimerDisabled` | 独自 |
| 裏に回ったときの通信 | Androidの実機では、ほかの機器からサーバー（`:9090`）と設定のREST API（`:8081`）につながらない。前に戻すとつながる | 独自 |
| iOSの宣言 | `Info.plist`の`UIBackgroundModes`は`audio`だけ。裏でのサーバーの動作は確かめていない | 独自 |

: バックグラウンドに関わるコードの状態 {#tbl-b31}

## アプリ（Flutter側）の中身

@fig-f82に、smabo-appの4つの層を示します。

![smabo-appの中は4つの層。画面（ui/：顔・設定・顔の設定・smabo-web）が状態（state/ のAppState）を使う。AppStateは、サービス（services/：センサー・音声・読み上げ・画像処理・カメラ・設定API）を動かす。通信（core/wire/）が127.0.0.1:9090のサーバーにつなぐ。顔のまわりの表示を隠す・出すのは、顔の画面のChromeViewModelが持つ](/images/design/app-parts.drawio.svg)

: smabo-appの4つの層 {#fig-f82}

@tbl-m5に、層ごとの中身とファイルをまとめます。

| 層 | 中身 | ファイル（`lib/` の下） |
|---|---|---|
| 画面 | 顔、設定、顔の設定、アプリの中のsmabo-web。顔の上に接続と声の帯、下にセンサーのオン・オフの帯を重ね、しばらく触らなければ隠す | `ui/face/`・`ui/settings/`・`ui/web/`・`ui/home_pager.dart`・`ui/widgets/` |
| 状態 | サービスと接続をつなぎ、変わったら画面に知らせる。表情の選択と編集、スマホの設定（REST） | `state/app_state.dart`・`app_state_expressions.dart`・`app_state_config.dart` |
| サービス | サーバーを動かす、IMU・GPS、音声認識、読み上げ、画像処理、カメラの映像、スマホの電池、設定API（`:8081`） | `services/server_service.dart`・`sensor_service.dart`・`speech_service.dart`・`tts_service.dart`・`vision_service.dart`・`webrtc_service.dart`・`battery_service.dart`・`config_server.dart` |
| 通信 | サーバーへのWebSocket（切れたらつなぎ直す）、ROSと同じ形のJSONを作る・読む、結果の返る指令 | `core/connection/`・`core/wire/ws_client.dart`・`ros_compat.dart`・`commands.dart` |
| データの形と計算 | アプリの設定、目の形と表情、スマホの設定のJSON、画像処理の設定と判断（OpenCVを使わない部分）、画面の言葉 | `core/models/`・`core/vision/`・`core/i18n/` |

: 層ごとの中身とファイル {#tbl-m5}

- ROSのメッセージの形を知るのは `ros_compat.dart` だけ。アプリはROSを動かさず、ROSと同じ形のJSONを送り受けする。
- サービスは画面のことを知らない。`AppState` が、サービスと画面の両方をつなぐ。
- スマホの電池は、`/battery_state`（`location` は `phone`）で1分ごとと、充電の状態が変わったときに送る（`battery_plus`）。
- スマホのカメラは、`/cameras` で `phone` として知らせる（画角は画像処理の設定から）。`/camera/snapshot` は、`camera` が空か `phone` のものにだけ答える。
- 画面の言葉は英語の文をそのまま鍵にし、日本語は `core/i18n/ja.dart` にある。`test/i18n_test.dart` が、`lib/` のすべての言葉に日本語があるかを確かめる。

## スマホのIMUの向き

`sensor_service.dart` は、ジャイロの値が来るたびにIMUの値を1つ作ります。時刻は、送った時刻ではなく、センサーが測った時刻です。
前の値から `0.8 / rate_hz` 秒たっていないものは捨てます（少しだけ早いものは通し、揺らぎで送る回数が半分へ減らないようにするため）。

向き（`orientation`）は、ジャイロと加速度を混ぜる相補フィルターで求めます（[計算のしかた](/ja/architecture/design/algorithms/#スマホのimuの向き相補フィルター)）。

## 走った量（オドメトリー）

サーバーはオドメトリーを計算しません。走らせる機器（smabo-mcu）が積分した `/odom` を配り、LLMのツールの走った距離にも使います（[計算のしかた](/ja/architecture/design/algorithms/#走った量の計算オドメトリー)）。

- `/joint_states` の車輪（`/mobile_robot_info` の `wheel_joints`）は配るだけで、`get_status` でどの車輪が回ったかを伝えるのに使う。
- スマホの設定で外部へ送らないことにした `/odom` は、smabo-webにだけ配る。

## アームの手先を動かす計算

LLMのツール `move_arm` が手先を動かすとき、関節の角度はサーバーの `arm.dart` が求めます。
解き方は、減衰最小二乗法による逆運動学です（[計算のしかた](/ja/architecture/design/algorithms/#アームの手先を動かす計算逆運動学)）。
