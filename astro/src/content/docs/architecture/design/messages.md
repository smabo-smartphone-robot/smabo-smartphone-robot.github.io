---
title: "メッセージの形"
description: "トピックで送る JSON の例と、各項目の意味です。"
---

<div class="points">

**要点**

- 形は ROS 2 の rosbridge と同じ JSON。
- ROS の標準の型があるものは標準の型、ないものは smabo 専用の型（`smabo_interfaces`）を使う。
- ESP32 が直接扱うものは[ESP32 の通信](/architecture/design/esp32-protocol/)にある。

</div>

## 使い方

探しているトピックの名前で、ページ内を検索するか、目次から選んでください。誰が送るかは[トピック一覧](/architecture/design/topics/)にあります。

## 共通の決まり

rosbridge v2.0 互換の JSON です（`{"op":"publish","topic":...,"msg": <下記>}` の `msg` 部分）。
項目の決まったメッセージは、ROS の標準の型か smabo 専用の型（`smabo_interfaces`。一次情報は smabo-protocol の `messages.json`）で送ります。省いた項目は、型の既定値と同じです。
`std_msgs/String` の中に JSON や文字を入れるのは、機器やファームウェアごとに項目が違う設定（`/config`・`/phone/config`・`/vision/config`・`/vision/config/set`）、往復の確認（`/ping`・`/pong`）だけです。
すべての `header` は `{"stamp":{"sec":<int>,"nanosec":<int>}, "frame_id":<string>}` 形式です。
smabo-esp32 が扱う `/cmd_vel`・`/joint_trajectory`・`/joint_states`・`/wheel_vels`・`/scan`・`/config` の定義は[ESP32 の通信](/architecture/design/esp32-protocol/)を参照してください。

## 接続

### /hello・/server/info・/server/clients

`/hello` — smabo_interfaces/Hello（各クライアント → サーバー） / `/server/info` — smabo_interfaces/ServerInfo（サーバー → 各クライアント） / `/server/clients` — smabo_interfaces/ServerClients（サーバー → 申し込んだ相手）

```json
{"client": "smabo-esp32", "version": "0.3.0", "protocol": 7, "http_port": 80}
{"protocol": 7, "server": "smabo-hub", "version": "0.4.0", "in_app": true}
{"clients": [{"name": "smabo-esp32", "version": "0.3.0", "protocol": 7, "addr": "192.168.1.50", "http_port": 80,
              "since": 1797866603, "robot": true, "publishes": ["/wheel_vels", …], "reads": ["/cmd_vel", …]}]}
```

> 互換性を決めるのは `protocol` だけで、`version` は表示用です。
> `in_app` は、サーバーが smabo-app の中で動いているか（PC で `dart run` したときは false）を表します。
> `http_port` は設定の REST API の番号（0 か省略なら、ない）、`robot` はロボットの機器として扱っているかを表します。

### /ping・/pong

`/ping` / `/pong` — std_msgs/String（疎通確認。web → esp32 が `/ping`、esp32 → web が `/pong` でエコー）

```json
{"data": "<往復照合用トークン>"}
```

## センサーと位置

### /imu/data

`/imu/data` — sensor_msgs/Imu（smabo-app → smabo-web）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "imu_link"},
  "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0},
  "orientation_covariance": [0,0,0, 0,0,0, 0,0,0],
  "angular_velocity": {"x": 0.0, "y": 0.0, "z": 0.0},
  "angular_velocity_covariance": [0,0,0, 0,0,0, 0,0,0],
  "linear_acceleration": {"x": 0.0, "y": 0.0, "z": 9.81},
  "linear_acceleration_covariance": [0,0,0, 0,0,0, 0,0,0]
}
```

### /gps/fix

`/gps/fix` — sensor_msgs/NavSatFix（smabo-app → smabo-web）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "gps"},
  "status": {"status": 0, "service": 1},
  "latitude": 35.681,
  "longitude": 139.767,
  "altitude": 40.0,
  "position_covariance": [c,0,0, 0,c,0, 0,0,c],
  "position_covariance_type": 1
}
```

> `position_covariance` の対角 `c` は水平精度の二乗（`horizontalAccuracy²`）。
> `status.status`=0（FIX）/ `service`=1（GPS）、`position_covariance_type`=1（APPROXIMATED）。

### /odom

`/odom` — nav_msgs/Odometry（サーバーが `/wheel_vels` を積分して生成 → smabo-web・smabo-ros）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "odom"},
  "child_frame_id": "base_link",
  "pose":  {"pose":  {"position": {"x": 0.0, "y": 0.0, "z": 0.0},
                      "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0}},
            "covariance": ["…6×6 行優先 36 要素…"]},
  "twist": {"twist": {"linear":  {"x": 0.0, "y": 0.0, "z": 0.0},
                      "angular": {"x": 0.0, "y": 0.0, "z": 0.0}},
            "covariance": ["…6×6 行優先 36 要素…"]}
}
```

> `covariance`（各 36 要素）と frame 名は、サーバーが移動ロボットの情報 `/mobile_robot_info` の `odom_frame`・`base_frame`・`covariance`（ESP32 では設定の `encoder.*` から作る）から付与します（`smabo_hub` の `odometry.dart`）。走らせる機器が自分の `/odom` を送るときは、計算せずにそれを配ります。smabo-ros の中では、`odom_node` がこの `/odom` の時刻を ROS の時刻に付け直し、`/odom` と tf を出します。
> 画像処理や音声認識と同じく、スマホの設定（オドメトリ）で「オドメトリを計算する」をオフにしたり、外部に送るものを「オドメトリ (/odom)」から「車輪の速さ (/wheel_vels)」に変えたりできます。そのときは smabo-ros を `odom_source:=ros` で起動すると、`odom_node` が `/wheel_vels` と `/mobile_robot_info`（車輪の間隔など）から同じ計算をします（2 つの計算が同じ結果になることは、smabo-protocol の `odometry_cases.json` で確かめています）。

## ロボットの情報

### /joint_info・/mobile_robot_info

`/joint_info` — smabo_interfaces/JointInfo（機器 → サーバー → 申し込んだ相手、関節の一覧） / `/mobile_robot_info` — smabo_interfaces/MobileRobotInfo（機器 → サーバー → 申し込んだ相手、移動ロボットの情報）

例（中身の意味は[トピック一覧](/architecture/design/topics/#一次情報)、使い方は[関節と移動ロボットの共通の情報](/architecture/design/robot-info/#しくみ)）:

```json
{"enabled": true, "joints": [{"name": "head_pan", "type": "revolute", "min": -1.57, "max": 1.57,
                              "max_speed": 1.57, "enabled": true, "reads_position": false}]}
```

```json
{"enabled": true, "measured": true, "max_linear": 0.3, "max_angular": 1.5,
 "wheel_separation": 0.13, "wheel_radius": 0.03,
 "odom_frame": "odom", "base_frame": "base_footprint"}
```

> 速さの上限・車輪の寸法・本体の大きさの 0（または省略）は「わからない」の意味です。

## 顔と声

### /robot_face/look_at

`/robot_face/look_at` — geometry_msgs/PoseStamped（smabo-web → smabo-app、視線追従の目標）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "base_link"},
  "pose": {
    "position":    {"x": 1.0, "y": -0.3, "z": 0.2},
    "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0}
  }
}
```

> `position` を方向ベクトルとして解釈します（REP-103: x=前 / y=左 / z=上）。
> smabo-app は `gazeX = -y/x`・`gazeY = -z/x` で画面上の視線方向へ変換します（`pose` 無しの bare `Pose` も受理）。

### /robot_face/expression

`/robot_face/expression` — smabo_interfaces/ExpressionCommand（smabo-web・外部のプログラム → smabo-app、表情の切り替え）

```json
{"id": "web-1", "name": "Angry"}
```

> 名前は大文字小文字と前後の空白を区別せずに照らし合わせます。知らない名前では表示は変わらず、`/robot_face/expression/result` に rejected（unknown_name）が返ります。表情の名前は smabo-app の中で重ならないようになっています。

### /speech/say

`/speech/say` — smabo_interfaces/SayCommand（smabo-web・外部のプログラム → smabo-app、読み上げ）

```json
{"id": "web-2", "text": "こんにちは"}
```

### /speech/say/result・/robot_face/expression/result

`/speech/say/result`・`/robot_face/expression/result` — smabo_interfaces/CommandResult（smabo-app → smabo-web・外部のプログラム、指令の結果）

```json
{"id": "web-2", "status": "succeeded"}
{"id": "web-1", "status": "rejected", "reason": "unknown_name"}
```

### /speech_to_text

`/speech_to_text` — smabo_interfaces/SpeechText（smabo-app → smabo-web、認識テキスト）

```json
{"text": "こんにちは"}
{"id": "stt-1a2b-1", "text": "こんにちは"}
{"id": "stt-1a2b-2", "text": "", "error": "no model"}
```

> `id` がなければ（空なら）、認識した文字を知らせるだけです。`/speech/audio` の `id` を付けたものは音声認識の依頼への返事で、
> 失敗したときは `error` に理由を入れます。

### /speech/audio

`/speech/audio` — smabo_interfaces/SpeechAudio（smabo-app → サーバー・外部のプログラム、ウェイクワードのあとに録音した音声）

```json
{"data": "<base64 エンコードした 16kHz モノラル WAV>"}
{"id": "stt-1a2b-1", "data": "<同じ>", "language": "ja_JP"}
```

> `data` は `uint8[]`（rosbridge では base64 文字列）。中身は自己記述的な WAV（ヘッダに
> フォーマット / サンプルレート / チャンネルを持つ）、`language` は聞き取る言語です。`id` は、サーバーが文字を待っているときだけ付きます
> （音声認識をする場所に「機能拡張に送る」を選んだとき）。外部のプログラムは同じ `id` で `/speech_to_text` に返します。

## カメラと画像処理

### カメラの映像（WebRTC）

カメラ映像 — WebRTC（smabo-app → smabo-web・smabo-ros）

カメラ映像は WebRTC で smabo-app から直接送られます。映像メディア本体は
P2P（ローカル Wi-Fi のホスト候補のみ、STUN/TURN なし）で流れ、`/camera/image/compressed`
のような WebSocket トピックは使用しません。シグナリング（SDP / ICE 交換）だけがサーバーの
WebSocket を経由します。

| トピック | 向き | 内容 |
|---|---|---|
| `/webrtc/preview` | web → app | プレビューの開始・停止（`enabled`・`peer`） |
| `/webrtc/preview/offer` | app → web | プレビュー用のオファー SDP |
| `/webrtc/preview/answer`・`/webrtc/preview/ice_candidate` | web → app | プレビューのアンサー SDP と web の ICE 候補 |
| `/webrtc/offer` | app → 外部 | smabo-ros 向けのオファー SDP（`type`・`sdp`） |
| `/webrtc/answer` | 外部 → app | アンサー SDP（smabo-ros の ICE 候補を SDP に同梱、non-trickle） |
| `/webrtc/ice_candidate` | app → 外部 | app の ICE 候補 |

> smabo-web がプレビューを ON にしている間だけ、smabo-app は web へ映像を送ります。検出枠は smabo-web が
> `/vision/detections` から重ねて描きます。smabo-ros へは、ブリッジがつながっていて、スマホの設定（カメラ）の
> 「送信するデータ」で「映像」がオンのときだけ送ります。

### /vision/detections

`/vision/detections` — vision_msgs/Detection2DArray（smabo-app → smabo-web・smabo-ros）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "camera_optical_frame"},
  "source_img_width": 640, "source_img_height": 480,
  "detections": [{
    "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "camera_optical_frame"},
    "bbox": {"center": {"position": {"x": 320.0, "y": 180.0}, "theta": 0.0},
             "size_x": 96.0, "size_y": 96.0},
    "results": [{"hypothesis": {"class_id": "face", "score": 0.92}}]
  }]
}
```

> `class_id` は AR=マーカー番号、color=色名、face=`"face"`、qr=内容。`center.position` は**画素**座標。
> `source_img_width/height` は標準外の補助フィールド（消費側が画素→正規化する手掛かり）。

### /vision/markers

`/vision/markers` — smabo_interfaces/Markers（AR 番号 / QR 内容）

```json
{"values": ["3", "7"]}
```

## LLM

### /llm/prompt・/llm/response

`/llm/prompt` — smabo_interfaces/LlmPrompt（外部のプログラム → サーバー、文字で話しかける） / `/llm/response` — smabo_interfaces/LlmResponse（サーバー → smabo-web・外部のプログラム、LLM の答え）

```json
{"id": "6f1c…", "text": "こんにちは"}
{"id": "6f1c…", "prompt": "こんにちは", "via": "text", "text": "こんにちは、元気だよ。", "ok": true}
```

> `id` は、依頼と返事を結び付け、同じ依頼を 2 回処理しないためのものです。同じプログラムから同じ `id` がもう一度届いたら、処理せずに、
> 前の返事をもう一度送ります（返事から 60 秒まで。処理中なら、終わったときの返事だけ）。もう一度頼むときは新しい `id` にします。
> 断られた依頼（LLM がオフ、多すぎる）は、同じ `id` で送り直せます。`id` は、頼んだプログラムへの返事にだけ付きます。
> `id` を省いてもよく、そのときは毎回処理します。

ツールの登録と呼び出し（`/tools/list`・`/tools/call` など）の流れは、[外部のプログラムのツール](/architecture/design/llm/#外部のプログラムのツール)を参照してください。

## ほかのページにある形

| 内容 | ページ |
|---|---|
| 画像処理の設定 `/vision/config` | [制御メッセージ](/architecture/design/vision/#制御メッセージvisionconfig) |
| 走行・サーボ・LiDAR・距離センサー | [ESP32 の通信](/architecture/design/esp32-protocol/) |
| ツールの登録と呼び出し | [外部のプログラムのツール](/architecture/design/llm/#外部のプログラムのツール) |
