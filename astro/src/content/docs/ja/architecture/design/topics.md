---
title: "トピックとメッセージ"
description: "サーバーを通るデータの一覧と、1つずつの項目・単位・JSONの例です。"
---

<div class="points">

**要旨**

- トピックは全部で46個。8つの用途に分けた。
- 先に[一覧](#一覧)、そのあとに1つずつの説明（送る側と受け取る側・項目・例）がある。
- 形はROS 2のrosbridgeと同じJSON。ROSの標準の型があるものは標準の型、ないものはsmabo専用の型（`smabo_interfaces`）を使う。

</div>

## 表の見方

@tbl-c73に、表の見方をまとめます。

| 名前 | 意味 |
|---|---|
| web | smabo-web（ブラウザー） |
| app | smabo-appの顔・センサー・画像処理 |
| mcu | smabo-mcu |
| 外部 | smaboに足してつなぐプログラム。表はsmabo-rosが使うもの |
| server | サーバー自身 |

: 表の見方 {#tbl-c73}

> 表は、smabo の各プログラムがどれを使うかの一覧で、制限ではありません。どのプログラムも、[サーバー専用のもの](/ja/architecture/design/routing/#自分で作ったプログラム)を除くすべてのトピックと、独自のトピックを使えます。
> 読むには、つないだあとに `subscribe` で申し込みます。申し込んだ相手にだけ届き、自分が送ったものは自分には戻りません。

## 共通の決まり

rosbridge v2.0互換のJSONです。このページの例は、次の `msg` の中身だけを書いています。

```json
{"op": "publish", "topic": "/cmd_vel", "msg": {"linear": {"x": 0.2}, "angular": {"z": 0.3}}}
```

@tbl-n84に、共通の決まりをまとめます。

| 決まり | 内容 |
|---|---|
| 型 | 項目の決まったメッセージは、ROSの標準の型かsmabo専用の型（`smabo_interfaces`。一次情報はsmabo-protocolの `messages.json`）で送る |
| 省いた項目 | 型の既定値（0・false・空の文字列・空の一覧）と同じ。違うものは表に書いた |
| 時刻と座標 | すべての `header` は `{"stamp": {"sec": <int>, "nanosec": <int>}, "frame_id": <string>}` 形式 |
| 単位 | m・rad・秒。向きはxが前、yが左、zが上（REP-103） |
| `uint8[]` | 音声や写真のデータ。base64の文字列で送る |
| `std_msgs/String` | 中にJSONや文字を入れるのは、機器やファームウェアごとに項目が違う設定（`/config`・`/phone/config`・`/vision/config`・`/vision/config/set`）、往復の確認（`/ping`・`/pong`）だけ |
| `id` | 依頼と結果を結び付ける文字列。結果は同じ `id` で返る |

: 共通の決まり {#tbl-n84}

## 一覧

トピックの名前を押すと、くわしい説明に移ります。

@tbl-c22に、走行と関節をまとめます。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/cmd_vel`](#cmd_vel) | 走行指令（速度と角速度） | web, app, 外部 | mcu, 外部 |
| [`/odom`](#odom) | 車輪の速度から積分した自己位置 | mcu | web, server, 外部 |
| [`/joint_trajectory`](#joint_trajectory) | サーボの軌道 | web, app, 外部 | mcu, 外部 |
| [`/joint_states`](#joint_states) | 関節の角度と速さ（サーボと車輪） | mcu | web, app, server, 外部 |
| [`/joint_command`](#joint_command) | 速さで動かす関節の指令 | web, 外部 | mcu, 外部 |
| [`/emergency_stop`](#emergency_stop) | 止める・止めるのをやめる | web, server, 外部 | web, mcu, server, 外部 |

: 走行と関節 {#tbl-c22}

@tbl-f69に、ロボットの情報をまとめます。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/mobile_robot_info`](#mobile_robot_info) | 走行の情報（今走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径・車体の大きさ） | mcu, server | web, server, 外部 |
| [`/joint_info`](#joint_info) | 関節の一覧と、わかるときはアームの形 | mcu, server | web, app, server, 外部 |
| [`/sensor_info`](#sensor_info) | 距離を測るセンサーの取り付け位置 | mcu, server | server, 外部 |
| [`/cameras`](#cameras) | カメラの一覧と取り付け位置 | app, server | web, server, 外部 |

: ロボットの情報 {#tbl-f69}

@tbl-c62に、センサーをまとめます。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/scan`](#scan) | LiDARの距離 | mcu | web, server, 外部 |
| [`/range`](#range) | 距離センサー1つの値 | mcu | web, server, 外部 |
| [`/imu/data`](#imudata) | スマホのIMU | app | web, server, 外部 |
| [`/gps/fix`](#gpsfix) | スマホのGPS | app | web, server, 外部 |
| [`/sensor_values`](#sensor_values) | どの種類のセンサーの値でも（名前・値・単位） | mcu | web, server, 外部 |
| [`/battery_state`](#battery_state) | 電池の状態 | app, mcu | web, server, 外部 |
| [`/diagnostics`](#diagnostics) | 部品の状態と問題 | mcu | web, server, 外部 |

: センサー {#tbl-c62}

@tbl-f21に、顔と声をまとめます。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/robot_face/expression`](#robot_faceexpression) | 表情の切り替え | web, 外部 | app, 外部 |
| [`/robot_face/expression/result`](#robot_faceexpressionresult) | /robot_face/expressionの結果 | app | web, server, 外部 |
| [`/robot_face/look_at`](#robot_facelook_at) | 目で追う先 | web, 外部 | app, 外部 |
| [`/speech/say`](#speechsay) | 読み上げ | web, 外部 | app, 外部 |
| [`/speech/say/result`](#speechsayresult) | /speech/sayの結果 | app | web, server, 外部 |
| [`/speech/audio`](#speechaudio) | 録音した音声（WAV） | app | server, 外部 |
| [`/speech_to_text`](#speech_to_text) | 音声認識の結果 | app, server, 外部 | web, server, 外部 |

: 顔と声 {#tbl-f21}

@tbl-k47に、カメラと画像処理をまとめます。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/vision/config`](#visionconfig) | 画像処理の設定（JSON） | app | web, server, 外部 |
| [`/vision/config/set`](#visionconfigset) | 画像処理の設定を変える依頼 | web | app |
| [`/vision/detections`](#visiondetections) | 画像処理の検出結果 | app | web, server, 外部 |
| [`/vision/markers`](#visionmarkers) | カメラに写っているARマーカー番号・QRの内容 | app | web, 外部 |
| [`/camera/snapshot`](#camerasnapshot) | カメラの写真を1枚求める | server | app |
| [`/camera/snapshot/result`](#camerasnapshotresult) | /camera/snapshotの結果 | app | server |
| [`/webrtc/preview`](#webrtcpreview) | プレビュー映像の開始・停止（web → カメラの送り手） | web | app, server |
| [`/webrtc/preview/offer`](#webrtcpreviewoffer) | WebRTCのシグナリング（カメラの送り手 = app → web） | app | web |
| [`/webrtc/preview/answer`](#webrtcpreviewanswer) | WebRTCのシグナリング（web → カメラの送り手） | web | app |
| [`/webrtc/preview/ice_candidate`](#webrtcpreviewice_candidate) | WebRTCのシグナリング（web → カメラの送り手） | web | app |
| [`/webrtc/offer`](#webrtcoffer) | WebRTCのシグナリング（app → 外部のプログラム） | app | 外部 |
| [`/webrtc/answer`](#webrtcanswer) | WebRTCのシグナリング（外部のプログラム → app） | 外部 | app |
| [`/webrtc/ice_candidate`](#webrtcice_candidate) | WebRTCのシグナリング（app → 外部のプログラム） | app | 外部 |

: カメラと画像処理 {#tbl-k47}

@tbl-e14に、LLMとツールをまとめます。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/llm/prompt`](#llmprompt) | LLMの会話ホストに、声を通さずに文字で話しかける | 外部 | server |
| [`/llm/response`](#llmresponse) | 会話ホストの答え | server | web, 外部 |
| [`/tools/list`](#toolslist) | 外部のプログラムがLLM用のツールを登録する | 外部 | server |
| [`/tools/status`](#toolsstatus) | /tools/listの結果 | server | 外部 |
| [`/tools/call`](#toolscall) | 登録したツールの呼び出し | server | 外部 |
| [`/tools/result`](#toolsresult) | /tools/callの結果 | 外部 | server |
| [`/tools/cancel`](#toolscancel) | 実行中のツールをやめてほしい | server | 外部 |

: LLMとツール {#tbl-e14}

@tbl-k92に、設定をまとめます。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/config`](#config) | マイコンの今の設定（Wi-Fiを除くJSON） | mcu | web, 外部 |
| [`/phone/config`](#phoneconfig) | スマホの設定の全体（JSON） | app | web, 外部 |

: 設定 {#tbl-k92}

@tbl-h65に、接続をまとめます。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/hello`](#hello) | 自己紹介（名前・版・プロトコル番号・RESTの番号） | web, app, mcu, 外部 | server |
| [`/server/info`](#serverinfo) | サーバー（smabo-app）のプロトコル番号と版 | server | web, app, mcu, 外部 |
| [`/server/clients`](#serverclients) | つながっているものの一覧 | server | web, app |
| [`/ping`](#ping) | WebSocketの往復確認（web → マイコン） | web | mcu |
| [`/pong`](#pong) | /pingの応答（マイコン → web） | mcu | web |

: 接続 {#tbl-h65}

## 走行と関節

走らせる・腕や首を動かす指令と、その結果の値です。

### /cmd_vel

**送る**: web・app・外部 ／ **受け取る**: mcu・外部<br/>**型**: `geometry_msgs/msg/Twist`

走行指令（速度と角速度）（@tbl-j19）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `linear.x` | `float64` m/s | 前進速度 |
| `angular.z` | `float64` rad/s | 旋回速度（反時計回りが正） |

: /cmd_vel {#tbl-j19}

```json
{
  "linear":  {"x": 0.2,  "y": 0.0, "z": 0.0},
  "angular": {"x": 0.0,  "y": 0.0, "z": 0.3}
}
```

> 動かし続けるには、送り続けます。とぎれると、走らせる機器が止まります（マイコンでは[`dc.cmd_timeout` 秒](/ja/architecture/design/mcu-protocol/#cmd_vel走行制御)）。

### /odom

**送る**: mcu ／ **受け取る**: web・server・外部<br/>**型**: `nav_msgs/msg/Odometry`

車輪の速度から積分した自己位置。動いた量を測れる機器（smabo-mcu）が自分で積分して送り、サーバーはそれを配る（@tbl-f71）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `odom`） |
| `child_frame_id` | `string` | 本体の座標の名前 |
| `pose.pose` | `geometry_msgs/Pose` m | 位置と向き（向きは四元数） |
| `twist.twist` | `geometry_msgs/Twist` m/s・rad/s | 今の速度と角速度 |
| `pose.covariance`・`twist.covariance` | `float64[36]` | どのくらい確かか（分散） |

: /odom {#tbl-f71}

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

> `covariance`（各 36 要素）と frame 名は、smabo-mcu では設定の `encoder.*` から付けます（`odom.py`）。smabo-ros の中では、`odom_node` がこの `/odom` の時刻を ROS の時刻に付け直し、`/odom` と tf を出します。
> スマホの設定で「オドメトリー (/odom)」を外部に送らないときは、smabo-ros を `odom_source:=ros` で起動すると、`odom_node` が `/joint_states` の車輪の角度と `/mobile_robot_info`（車輪の関節の名前・半径・間隔など）から同じ計算をします（smabo-mcu と smabo-ros の計算が同じ結果になることは、smabo-protocol の `odometry_cases.json` で確かめています）。

### /joint_trajectory

**送る**: web・app・外部 ／ **受け取る**: mcu・外部<br/>**型**: `trajectory_msgs/msg/JointTrajectory`

サーボの軌道（@tbl-e47）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `joint_names` | `string[]` | 動かす関節の名前。名前は `/joint_info` で知らせたもの |

: /joint_trajectoryの項目 {#tbl-e47}

`points[]` の中身は@tbl-k44のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `positions` | `float64[]` rad | 目標の角度。`joint_names` と同じ順 |
| `velocities` | `float64[]` rad/s | 空でよい |
| `time_from_start` | `Duration` s | 軌道の始まりからの時間（[マイコンでの扱い](/ja/architecture/design/limits/)） |

: points[]の項目 {#tbl-k44}

```json
{
  "joint_names": ["head_pan", "arm_joint_1"],
  "points": [
    {
      "positions": [0.5, -0.2],
      "velocities": [],
      "time_from_start": {"sec": 1, "nanosec": 0}
    }
  ]
}
```

> マイコンでの動かし方（知らない関節・速度の制限・複数の点）は[サーボ制御](/ja/architecture/design/mcu-protocol/#joint_trajectoryサーボ制御)にあります。

### /joint_states

**送る**: mcu ／ **受け取る**: web・app・server・外部<br/>**型**: `sensor_msgs/msg/JointState`

サーボと車輪の角度（@tbl-k62）。車輪は、エンコーダーがあるときに `/odom` と同じ周期で送る。名前は `/mobile_robot_info` の `wheel_joints`（`left_wheel_joint` など）で、ROS 2のjoint_state_broadcasterと同じ形にする。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前 |
| `name` | `string[]` | 関節の名前 |
| `position` | `float64[]` rad | 角度。`name` と同じ順。サーボを実際に測った角度か、指令した角度かは `/joint_info` の `reads_position` でわかる。車輪は起動してから回った角度 |
| `velocity` | `float64[]` rad/s | 車輪の速さ。サーボは0を送る |
| `effort` | `float64[]` | マイコンは0を送るか、省く |

: /joint_states {#tbl-k62}

```json
{
  "header": {"stamp": {"sec": 1234, "nanosec": 0}, "frame_id": ""},
  "name":     ["left_hand", "right_hand", "head_pan",
               "arm_joint_1", "arm_joint_2", "arm_joint_3", "arm_joint_4"],
  "position": [0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0],
  "velocity": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
  "effort":   [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
}
```

車輪の例です。

```json
{
  "header": {"stamp": {"sec": 1234, "nanosec": 50000000}, "frame_id": ""},
  "name":     ["left_wheel_joint", "right_wheel_joint"],
  "position": [12.6, 13.1],
  "velocity": [6.1, 6.8]
}
```

### /joint_command

**送る**: web・外部 ／ **受け取る**: mcu・外部<br/>**型**: `sensor_msgs/msg/JointState`

速さで動かす関節（`/joint_info` の `command` が `velocity`。360°サーボなど）の指令（@tbl-q31）。0.5秒届かないと止まる。`/cmd_vel` と同じく、動かし続けるには送り続ける。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string[]` | 関節の名前 |
| `velocity` | `float64[]` rad/s | 速さ。直動の関節はm/s。`name` と同じ順 |

: /joint_command {#tbl-q31}

```json
{"name": ["turntable"], "velocity": [1.5]}
```

> サーバーのLLMは、ツール `spin_joint` で、決めた秒数だけ回して止めます（[LLMとMCP](/ja/architecture/design/llm/)）。

### /emergency_stop

**送る**: web・server・外部 ／ **受け取る**: web・mcu・server・外部<br/>**型**: `std_msgs/msg/Bool`

ロボットを止める（@tbl-q32）。`true` で止め、`false` が来るまで止めたままにする。だれでも送れる。サーバーは止めている間、`/cmd_vel`・`/joint_trajectory`・`/joint_command` を配らず、LLMの動くツールを断る。サーバーは今の値を配り直し、あとからつないだ相手にも渡す。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `bool` | `true` で止める。`false` で止めるのをやめる |

: /emergency_stop {#tbl-q32}

```json
{"data": true}
```

> ソフトウェアの停止で、安全機能ではありません。Wi-Fiが切れると届かないので、ハードウェアの非常停止と組み合わせます（[制約](/ja/architecture/design/limits/)）。

## ロボットの情報

何が動かせて、どこにセンサーがあるかを知らせます。

### /mobile_robot_info

**送る**: mcu・server ／ **受け取る**: web・server・外部<br/>**型**: `smabo_interfaces/msg/MobileRobotInfo`

走行の情報（今走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径と関節・車体の大きさ）。走らせる機器が、つないだときと変わったときに送る。サーバーは、つながっている機器の分をまとめて配る。走らせる側（LLMのツール・オドメトリーの計算・smabo-web・smabo-ros）は、これを読む。front・back・left・rightは障害物の手前で止まるために使う（なければsmaboの大きさ）（@tbl-h19）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `enabled` | `bool` | 今 `/cmd_vel` で走れるか |
| `measured` | `bool` | 実際に動いた量を測れるか（自分の `/odom` を送る） |
| `max_linear` | `float64` m/s | 前進速度の上限 |
| `max_angular` | `float64` rad/s | 旋回速度の上限 |
| `max_lateral` | `float64` m/s | 横に動く速さの上限（`/cmd_vel` の `linear.y`）。0なら横に動けず、`linear.y` を無視する |
| `min_turning_radius` | `float64` m | 曲がれるいちばん小さい円の半径。0ならその場で回れる（車の形の台車は回れない） |
| `wheel_separation` | `float64` m | 左右の車輪の間隔 |
| `wheel_radius` | `float64` m | 車輪の半径 |
| `wheel_joints` | `string[]` | `/joint_states` で送る車輪の関節の名前。走らせ方の順で、2輪は左・右。空なら送らない |
| `odom_frame` | `string` | `/odom` の座標の名前（smabo-rosが車輪の `/joint_states` から作るときも使う） |
| `base_frame` | `string` | 本体の座標の名前 |
| `covariance` | `OdomCovariance` | オドメトリーのばらつき（分散）。0は「わからない」で、0.001を使う |
| `front` | `float64` m | `base_link` からロボットの前の端まで。前後左右は、4つともあるか、4つともないか |
| `back` | `float64` m | 後ろの端まで |
| `left` | `float64` m | 左の端まで |
| `right` | `float64` m | 右の端まで |

: /mobile_robot_infoの項目 {#tbl-h19}

`covariance` の中身は@tbl-h97のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `pose_xx` | `float64` m² | 前後の位置 |
| `pose_yy` | `float64` m² | 左右の位置 |
| `pose_aa` | `float64` rad² | 向き |
| `twist_vv` | `float64` (m/s)² | 速度 |
| `twist_ww` | `float64` (rad/s)² | 角速度 |

: covarianceの項目 {#tbl-h97}

```json
{"enabled": true, "measured": true, "max_linear": 0.3, "max_angular": 1.5,
 "wheel_separation": 0.13, "wheel_radius": 0.03,
 "odom_frame": "odom", "base_frame": "base_footprint"}
```

> 速さの上限・車輪の寸法・本体の大きさの 0（または省略）は「わからない」の意味です。
> 使い方は[関節と移動ロボットの共通の情報](/ja/architecture/design/robot-info/#しくみ)にあります。

### /joint_info

**送る**: mcu・server ／ **受け取る**: web・app・server・外部<br/>**型**: `smabo_interfaces/msg/JointInfo`

関節の一覧と、わかるときはアームの形。関節を動かす機器が、つないだときと変わったときに送る。サーバーは、つながっている機器の分を1つにまとめて配る。関節を動かす側（LLMのツール・smabo-web・smabo-rosなど）は、これを読む。armsがあると、サーバーが手先の位置を計算し、LLMが手先を動かせる（@tbl-m24）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `enabled` | `bool` | 今 `/joint_trajectory` で動かせるか。省くと `true` |
| `joints` | `Joint[]` | 関節の一覧 |
| `arms` | `Arm[]` | アームの形。わかるときだけ |

: /joint_infoの項目 {#tbl-m24}

`joints[]` の中身は@tbl-k88のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | 関節の名前 |
| `type` | `string` | `revolute`（回転）・`prismatic`（直動）・`continuous`（回り続ける。範囲なし）。空なら `revolute` |
| `command` | `string` | `position`（`/joint_trajectory` で位置を指令）か `velocity`（`/joint_command` で速さを指令）。空なら `position` |
| `min` | `float64` rad | 動く範囲の下限 |
| `max` | `float64` rad | 動く範囲の上限 |
| `has_home` | `bool` | `home` が入っているか |
| `home` | `float64` rad | 休むときの位置 |
| `has_last` | `bool` | `last` が入っているか |
| `last` | `float64` rad | 最後にいた位置 |
| `max_speed` | `float64` rad/s | 速さの上限。0は「わからない」 |
| `enabled` | `bool` | 力が入っているか。`false` なら動かない。省くと `true` |
| `reads_position` | `bool` | `/joint_states` が実際の位置か。`false` なら指令した位置 |

: joints[]の項目 {#tbl-k88}

`arms[]` の中身は@tbl-g87のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | アームの名前 |
| `steps` | `ArmStep[]` | `base_link` から手先までの並び（URDFのjointと同じ意味） |
| `gripper_joint` | `string` | グリッパーの関節の名前。空ならグリッパーなし |
| `gripper_open` | `float64` rad | グリッパーを開いた位置 |
| `gripper_closed` | `float64` rad | グリッパーを閉じた位置 |
| `keep_out` | `Box[]` | アームを入れてはいけない箱の一覧 |

: arms[]の項目 {#tbl-g87}

`arms[].steps[]` の中身は@tbl-h8のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `xyz` | `float64[3]` m | 前の段からの位置 |
| `rpy` | `float64[3]` rad | 前の段からの向き |
| `joint` | `string` | ここで動く関節の名前。空なら固定 |
| `axis` | `float64[3]` | 関節が回る軸。すべて0ならz |

: arms[].steps[]の項目 {#tbl-h8}

`arms[].keep_out[]` の中身は@tbl-d61のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `min` | `float64[3]` m | 箱の角の1つ（`base_link` から） |
| `max` | `float64[3]` m | 向かい合う角 |

: arms[].keep_out[]の項目 {#tbl-d61}

```json
{"enabled": true, "joints": [{"name": "head_pan", "type": "revolute", "min": -1.57, "max": 1.57,
                              "max_speed": 1.57, "enabled": true, "reads_position": false}]}
```

> 直動の関節では、rad のところが m になります。
> 使い方は[関節と移動ロボットの共通の情報](/ja/architecture/design/robot-info/#しくみ)にあります。

### /sensor_info

**送る**: mcu・server ／ **受け取る**: server・外部<br/>**型**: `smabo_interfaces/msg/SensorInfo`

距離を測るセンサーの取り付け位置。センサーを持つ機器が、つないだときと変わったときに送る。サーバーは、つながっている機器の分をまとめて配る（@tbl-m76）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `sensors` | `Sensor[]` | センサーの一覧 |

: /sensor_infoの項目 {#tbl-m76}

`sensors[]` の中身は@tbl-m94のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | センサーの名前。`/range`・`/scan` の `header.frame_id` と同じにする |
| `x` | `float64` m | `base_link` から前への位置 |
| `y` | `float64` m | 左への位置 |
| `z` | `float64` m | 上への位置。0は「わからない」 |
| `yaw` | `float64` rad | 向き（左が正） |
| `pitch` | `float64` rad | 下向きの傾き（下が正、REP 103のとおり）。0は水平 |

: sensors[]の項目 {#tbl-m94}

```json
{"sensors": [{"name": "laser", "x": 0.0, "y": 0.0, "z": 0.12, "yaw": 0.0, "pitch": 0.0},
             {"name": "front", "x": 0.07, "y": 0.0, "z": 0.03, "yaw": 0.0, "pitch": 0.2}]}
```

> 障害物の手前で止まるときの使い方は[距離センサーと障害物](/ja/architecture/design/robot-info/#距離センサーと障害物range-sensor_info)にあります。

### /cameras

**送る**: app・server ／ **受け取る**: web・server・外部<br/>**型**: `smabo_interfaces/msg/Cameras`

カメラの一覧（@tbl-q33）。カメラを持つ機器（スマホは `phone`）が、つないだときと変わったときに送る。サーバーは、機器の分をまとめて配る。LLMのツール `look` は、ここの名前でカメラを選ぶ。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `cameras` | `Camera[]` | カメラの一覧 |

: /camerasの項目 {#tbl-q33}

`cameras[]` の中身は@tbl-q34のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | `/camera/snapshot` で求める名前。スマホは `phone` |
| `parent` | `string` | 付いている所。`base_link` か、アームの名前（手先といっしょに動く） |
| `xyz` | `float64[3]` m | `parent` からの位置 |
| `rpy` | `float64[3]` rad | `parent` からの向き。すべて0なら前（`base_link` のx軸）を見る |
| `hfov` | `float64` rad | 横の画角。0は「わからない」 |
| `width`・`height` | `uint32` px | 写真の画素数。0は「わからない」 |
| `depth` | `string` | `rgbd` なら画素ごとの距離も測る。空なら測らない |

: cameras[]の項目 {#tbl-q34}

```json
{"cameras": [{"name": "phone", "parent": "base_link", "hfov": 1.047}]}
```

> スマホは、画角を画像処理の設定（既定60°）から付け、位置と向きは送りません。

## センサー

距離・傾き・位置の測定値です。

### /scan

**送る**: mcu ／ **受け取る**: web・server・外部<br/>**型**: `sensor_msgs/msg/LaserScan`

LiDARの距離。反射のない方向はnull（ROS 2では +Inf）。smabo-webは「センサー」タブの点群に、サーバーは障害物の手前で止まるために使う（@tbl-j47）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 1周の始まりの時刻（マイコンの時計）と、センサーの名前 |
| `angle_min`・`angle_max` | `float32` rad | 最初と最後の点の向き。ロボットの向き（反時計回りが正）に直してある |
| `angle_increment` | `float32` rad | 隣の点との角度 |
| `time_increment` | `float32` s | 隣の点との時間 |
| `scan_time` | `float32` s | 1周にかかった時間 |
| `range_min`・`range_max` | `float32` m | 測れる範囲 |
| `ranges` | `float32[]` m | 距離。測った順。`null` は反射なし |

: /scan {#tbl-j47}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "laser"},
  "angle_min": 0.0,
  "angle_max": -6.26573,
  "angle_increment": -0.0174533,
  "time_increment": 0.000277778,
  "scan_time": 0.1,
  "range_min": 0.05,
  "range_max": 12.0,
  "ranges": [1.52, 1.53, null, 0.84]
}
```

> 例の `ranges` は、はじめの 4 個だけを書いています。
> 時計回りの LiDAR（既定）では、`angle_increment` が負になります（上の例）。

### /range

**送る**: mcu ／ **受け取る**: web・server・外部<br/>**型**: `sensor_msgs/msg/Range`

距離センサー 1つの値。header.frame_idはセンサーの名前（/sensor_infoのname）、rangeはm。nullかmax_range以上は「何もない」、0は「当たっている」（バンパーや、床がないことを知らせる段差センサーもこの形で送れる）。種類によらず、サーバーが障害物の手前で止まるために使う。1秒に5回以上送る（@tbl-n31）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、センサーの名前（`frame_id`） |
| `radiation_type` | `uint8` | センサーの種類。0は超音波、1は赤外線 |
| `field_of_view` | `float32` rad | 見える角度の広さ |
| `min_range`・`max_range` | `float32` m | 測れる範囲 |
| `range` | `float32` m | 距離。`null` か `max_range` 以上は「何もない」、0は「当たっている」 |

: /range {#tbl-n31}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "front"},
  "radiation_type": 0,
  "field_of_view": 0.0,
  "min_range": 0.0,
  "max_range": 2.0,
  "range": 0.42
}
```

### /imu/data

**送る**: app ／ **受け取る**: web・server・外部<br/>**型**: `sensor_msgs/msg/Imu`

スマホのIMU（@tbl-d85）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `imu_link`） |
| `orientation` | `geometry_msgs/Quaternion` | スマホの向き（四元数） |
| `angular_velocity` | `geometry_msgs/Vector3` rad/s | 回る速さ |
| `linear_acceleration` | `geometry_msgs/Vector3` m/s² | 加速度。重力を含む |
| `〇〇_covariance` | `float64[9]` | ばらつき。0を送る |

: /imu/data {#tbl-d85}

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

**送る**: app ／ **受け取る**: web・server・外部<br/>**型**: `sensor_msgs/msg/NavSatFix`

スマホのGPS（@tbl-m82）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `gps`） |
| `status` | `sensor_msgs/NavSatStatus` | `status` は0（FIX）、`service` は1（GPS） |
| `latitude`・`longitude` | `float64` 度 | 緯度・経度 |
| `altitude` | `float64` m | 高さ |
| `position_covariance` | `float64[9]` m² | 対角は水平精度の二乗（`horizontalAccuracy²`）。例は精度5 mのとき |
| `position_covariance_type` | `uint8` | 1（APPROXIMATED） |

: /gps/fix {#tbl-m82}

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "gps"},
  "status": {"status": 0, "service": 1},
  "latitude": 35.681,
  "longitude": 139.767,
  "altitude": 40.0,
  "position_covariance": [25.0,0,0, 0,25.0,0, 0,0,25.0],
  "position_covariance_type": 1
}
```

### /sensor_values

**送る**: mcu ／ **受け取る**: web・server・外部<br/>**型**: `smabo_interfaces/msg/SensorValues`

どの種類のセンサーの値でも送れる（@tbl-q35）。温度や明るさなども、種類ごとにトピックの表へ足さずに送れる。smabo-webは送り元ごとに一覧で出し、サーバーはLLMの `get_status` に最新の値を出す。機能拡張も送れる。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `device` | `string` | 送り元（例：`smabo-mcu`、機能拡張の名前） |
| `values` | `SensorValue[]` | 値の並び。各値は `name`（例：`temperature`）・`value`（`float64`）・`unit`（例：`C`・`%`・`lx`。空なら単位なし） |

: /sensor_values {#tbl-q35}

```json
{"device": "smabo-mcu", "values": [{"name": "temperature", "value": 24.5, "unit": "C"}]}
```

> サーバーは、送り元と値の名前ごとに最新の値を持ち、2分より古い値は出しません。

### /battery_state

**送る**: app・mcu ／ **受け取る**: web・server・外部<br/>**型**: `sensor_msgs/msg/BatteryState`

電池の状態（@tbl-q36）。どの電池かは `location` で見分ける。スマホは `phone`、ほかの機器は自分で決めた名前（例：`base`）にする。smabo-webのヘッダーとLLMの `get_status` が、場所ごとに出す。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `voltage` | `float32` V | 電圧。わからなければNaN |
| `percentage` | `float32` | 残り（0〜1）。わからなければNaN |
| `power_supply_status` | `uint8` | 充電中か（0 わからない・1 充電中・2 放電中・3 充電していない・4 満充電） |
| `present` | `bool` | 電池があるか |
| `location` | `string` | どの電池か |

: /battery_stateのおもな項目 {#tbl-q36}

```json
{"voltage": 7.9, "percentage": 0.79, "power_supply_status": 2, "present": true, "location": "base"}
```

> smabo-mcuは、設定の `batteries` にある電池の電圧を読んで送ります（[マイコンの設定](/ja/architecture/design/mcu-config/)）。既定は空で、何も送りません。

### /diagnostics

**送る**: mcu ／ **受け取る**: web・server・外部<br/>**型**: `diagnostic_msgs/msg/DiagnosticArray`

部品の状態と問題（@tbl-q37）。smabo-webのログとLLMの `get_status` が、警告以上を出す。レベル0が来ると消す。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `status[].level` | `byte` | 0 OK・1 警告・2 エラー・3 古い |
| `status[].name` | `string` | 部品の名前 |
| `status[].message` | `string` | 説明 |
| `status[].hardware_id` | `string` | 送った機器 |

: /diagnosticsのおもな項目 {#tbl-q37}

```json
{"status": [{"level": 2, "name": "smabo-mcu: encoder driver", "message": "OSError: ...",
             "hardware_id": "smabo-mcu", "values": []}]}
```

smabo-mcuは、ランダムのグループの関節を誰が動かしているかも、レベル0の `<ホスト名>: random motion` で送る。変わったときだけ送る（@tbl-q38）。smabo-webのサーボタブとヘッダーが、これで表示を変える。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `status[].values[].key` | `string` | 関節の名前 |
| `status[].values[].value` | `string` | `random`（ランダムが動かす）か `paused <秒>`（指令が来たので待っている。あと何秒でランダムに戻るか。切り上げ） |

: /diagnosticsのrandom motion {#tbl-q38}

```json
{"status": [{"level": 0, "name": "smabo-mcu: random motion", "message": "OK", "hardware_id": "smabo-mcu",
             "values": [{"key": "head_pan", "value": "paused 2"}, {"key": "head_tilt", "value": "random"}]}]}
```

## 顔と声

表情・目線・読み上げ・音声認識です。

### /robot_face/expression

**送る**: web・外部 ／ **受け取る**: app・外部<br/>**型**: `smabo_interfaces/msg/ExpressionCommand`

表情の切り替え。結果は /robot_face/expression/resultに同じidで返る（@tbl-g29）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 重ならない文字列 |
| `name` | `string` | 表情の名前 |

: /robot_face/expression {#tbl-g29}

```json
{"id": "web-1", "name": "Angry"}
```

> 名前は大文字小文字と前後の空白を区別せずに照らし合わせます。知らない名前では表示は変わらず、`/robot_face/expression/result` に rejected（unknown_name）が返ります。表情の名前は smabo-app の中で重ならないようになっています。

### /robot_face/expression/result

**送る**: app ／ **受け取る**: web・server・外部<br/>**型**: `smabo_interfaces/msg/CommandResult`

/robot_face/expressionの結果。statusはsucceeded・rejected（reason: unknown_name・empty）（@tbl-k20）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/robot_face/expression` の `id` |
| `status` | `string` | 結果。上の説明のどれか |
| `reason` | `string` | できなかった理由 |

: /robot_face/expression/result {#tbl-k20}

```json
{"id": "web-1", "status": "rejected", "reason": "unknown_name"}
```

### /robot_face/look_at

**送る**: web・外部 ／ **受け取る**: app・外部<br/>**型**: `geometry_msgs/msg/PoseStamped`

目で追う先（@tbl-f17）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `base_link`） |
| `pose.position` | `geometry_msgs/Point` m | 見る先。xが前、yが左、zが上 |
| `pose.orientation` | `geometry_msgs/Quaternion` | 使わない |

: /robot_face/look_at {#tbl-f17}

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

### /speech/say

**送る**: web・外部 ／ **受け取る**: app・外部<br/>**型**: `smabo_interfaces/msg/SayCommand`

読み上げ。結果は /speech/say/resultに同じidで返る（@tbl-f40）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 重ならない文字列 |
| `text` | `string` | 読み上げる文 |

: /speech/say {#tbl-f40}

```json
{"id": "web-2", "text": "こんにちは"}
```

### /speech/say/result

**送る**: app ／ **受け取る**: web・server・外部<br/>**型**: `smabo_interfaces/msg/CommandResult`

/speech/sayの結果（@tbl-f24）。statusは4つ。accepted（話し始めた）・succeeded（話し終えた）。aborted（別の発話で止まった。reason: preempted）。rejected（話さなかった。reason: tts_off・repeated・empty）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/speech/say` の `id` |
| `status` | `string` | 結果。上の説明のどれか |
| `reason` | `string` | できなかった理由 |

: /speech/say/result {#tbl-f24}

```json
{"id": "web-2", "status": "succeeded"}
```

### /speech/audio

**送る**: app ／ **受け取る**: server・外部<br/>**型**: `smabo_interfaces/msg/SpeechAudio`

録音した音声（WAV）。スマホで「音声データを外部に送る」を選んだとき、または音声認識をする場所に「機能拡張に送る」を選んだとき。idが付いているものは音声認識の依頼で、受け取ったプログラムは文字にして同じidで /speech_to_textに返す（@tbl-h66）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 入っていれば、音声認識の依頼。空なら知らせるだけで、返事は要らない |
| `data` | `uint8[]` | WAVファイル（16 kHz・モノラル） |
| `language` | `string` | 聞き取る言語（例: `ja_JP`）。空は「わからない」 |

: /speech/audio {#tbl-h66}

```json
{"data": "<base64 エンコードした 16kHz モノラル WAV>"}
{"id": "stt-1a2b-1", "data": "<同じ>", "language": "ja_JP"}
```

> `data` は `uint8[]`（rosbridge では base64 文字列）。中身は自己記述的な WAV（ヘッダーに
> フォーマット / サンプルレート / チャンネルを持つ）、`language` は聞き取る言語です。`id` は、サーバーが文字を待っているときだけ付きます
> （音声認識をする場所に「機能拡張に送る」を選んだとき）。外部のプログラムは同じ `id` で `/speech_to_text` に返します。

### /speech_to_text

**送る**: app・server・外部 ／ **受け取る**: web・server・外部<br/>**型**: `smabo_interfaces/msg/SpeechText`

音声認識の結果。LLMのオン・オフに関係なく流れる。LLMがオンなら、サーバーが同じ文字をLLMの会話ホストにも渡す（/llm/promptに送り直すと2回答える）。idが空なら知らせるだけ（スマホのOSの認識など）。/speech/audioのidを付けたものは音声認識の依頼への返事で、60秒以内の1回だけ受け取る。失敗したらerrorに理由を入れる（@tbl-f12）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 答える `/speech/audio` の `id`。空なら知らせるだけ |
| `text` | `string` | 聞き取った文字。空なら何も聞こえなかった |
| `error` | `string` | 失敗した理由。空なら失敗していない |

: /speech_to_text {#tbl-f12}

```json
{"text": "こんにちは"}
{"id": "stt-1a2b-1", "text": "こんにちは"}
{"id": "stt-1a2b-2", "text": "", "error": "no model"}
```

> `id` がなければ（空なら）、認識した文字を知らせるだけです。`/speech/audio` の `id` を付けたものは音声認識の依頼への返事で、
> 失敗したときは `error` に理由を入れます。

## カメラと画像処理

画像処理の設定と結果、写真、映像をつなぐためのやりとりです。

### カメラの映像（WebRTC）

カメラ映像はWebRTCでsmabo-appから直接送られます。映像メディア本体は
P2P（ローカルWi-Fiのホスト候補のみ、STUN/TURNなし）で流れ、`/camera/image/compressed`
のようなWebSocketトピックは使用しません。シグナリング（SDP / ICE交換）だけがサーバーの
WebSocketを経由します（@tbl-k65）。

| 相手 | 使うトピック |
|---|---|
| smabo-webのプレビュー | `/webrtc/preview` と、`/webrtc/preview/…` の3つ |
| 外部のプログラム（例: smabo-ros） | `/webrtc/offer`・`/webrtc/answer`・`/webrtc/ice_candidate` |

: カメラの映像（WebRTC）{#tbl-k65}

> smabo-web がプレビューを ON にしている間だけ、smabo-app は web へ映像を送ります。検出枠は smabo-web が
> `/vision/detections` から重ねて描きます。smabo-ros へは、ブリッジがつながっていて、スマホの設定（カメラ）の
> 「送信するデータ」で「映像」がオンのときだけ送ります。

### /vision/config

**送る**: app ／ **受け取る**: web・server・外部<br/>**型**: `std_msgs/msg/String`

画像処理の今の設定（JSON）。カメラの持ち主が、つないだときと変わったときに送る。あとから申し込んだ相手にも、サーバーが最後のものを渡す（@tbl-n48）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 設定の全体のJSON文字列 |

: /vision/config {#tbl-n48}

```json
{"data": "{\"enabled\": true, \"mode\": \"face\", \"capture_fps\": 30}"}
```

> 項目は[制御メッセージ](/ja/architecture/design/vision/#制御メッセージvisionconfig)にあります。例は一部の項目だけを書いています。

### /vision/config/set

**送る**: web ／ **受け取る**: app<br/>**型**: `std_msgs/msg/String`

画像処理の設定を変えてほしい（変える項目だけのJSON）。カメラの持ち主が受け取って反映し、/vision/configで今の設定を送る（@tbl-j97）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 変える項目だけのJSON文字列 |

: /vision/config/set {#tbl-j97}

```json
{"data": "{\"mode\": \"face\"}"}
```

> 項目は[制御メッセージ](/ja/architecture/design/vision/#制御メッセージvisionconfig)にあります。

### /vision/detections

**送る**: app ／ **受け取る**: web・server・外部<br/>**型**: `vision_msgs/msg/Detection2DArray`

画像処理の検出結果（@tbl-g75）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `camera_optical_frame`） |
| `source_img_width`・`source_img_height` | `int` 画素 | 検出に使った画像の大きさ |

: /vision/detectionsの項目 {#tbl-g75}

`detections[]` の中身は@tbl-h57のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `bbox.center.position` | `vision_msgs/Point2D` 画素 | 枠の中心（**画素**座標） |
| `bbox.size_x`・`size_y` | `float64` 画素 | 枠の幅と高さ |

: detections[]の項目 {#tbl-h57}

`detections[].results[]` の中身は@tbl-g54のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `hypothesis.class_id` | `string` | AR=マーカー番号、color=色名、face=`"face"`、qr=内容 |
| `hypothesis.score` | `float64` 0〜1 | 確からしさ |

: detections[].results[]の項目 {#tbl-g54}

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

> `source_img_width/height` は標準外の補助フィールド（消費側が画素→正規化する手掛かり）。

### /vision/markers

**送る**: app ／ **受け取る**: web・外部<br/>**型**: `smabo_interfaces/msg/Markers`

カメラに写っているARマーカー番号・QRの内容（@tbl-f19）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `values` | `string[]` | ARマーカーの番号と、QRの内容 |

: /vision/markers {#tbl-f19}

```json
{"values": ["3", "7"]}
```

### /camera/snapshot

**送る**: server ／ **受け取る**: app<br/>**型**: `smabo_interfaces/msg/CameraSnapshot`

カメラの写真を1枚求める。サーバーのLLMのツールlookが使う。サーバーだけが送れる。結果は /camera/snapshot/resultに同じidで返す（@tbl-g58）。そのカメラを `/cameras` で知らせた機器が答える。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 重ならない文字列 |
| `camera` | `string` | `/cameras` の名前。空ならスマホのカメラ |

: /camera/snapshot {#tbl-g58}

```json
{"id": "server-12", "camera": "phone"}
```

### /camera/snapshot/result

**送る**: app ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/CameraSnapshotResult`

/camera/snapshotの結果。statusはsucceeded（dataは長い辺が768 pxまでのJPEG）・rejected（reason: camera_off）・aborted。サーバーだけが受け取り、ほかには配らない（@tbl-f60）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/camera/snapshot` の `id` |
| `status` | `string` | 結果。上の説明のどれか |
| `reason` | `string` | できなかった理由 |
| `mime` | `string` | 画像の種類（`image/jpeg`） |
| `data` | `uint8[]` | 画像のファイル |

: /camera/snapshot/result {#tbl-f60}

```json
{"id": "server-12", "status": "succeeded", "mime": "image/jpeg", "data": "<base64 エンコードした JPEG>"}
{"id": "server-13", "status": "rejected", "reason": "camera_off"}
```

### /webrtc/preview

**送る**: web ／ **受け取る**: app・server<br/>**型**: `smabo_interfaces/msg/CameraPreview`

プレビュー映像の開始・停止（smabo-web → カメラの送り手）（@tbl-j78）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `enabled` | `bool` | `true` で開始、`false` で停止 |
| `peer` | `string` | smabo-webのタブごとの文字列 |

: /webrtc/preview {#tbl-j78}

```json
{"enabled": true, "peer": "web-1a2b"}
```

### /webrtc/preview/offer

**送る**: app ／ **受け取る**: web<br/>**型**: `smabo_interfaces/msg/SessionDescription`

WebRTCのシグナリング（カメラの送り手 = smabo-app → smabo-web）（@tbl-g94）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `type` | `string` | `offer` |
| `sdp` | `string` | WebRTCが作ったSDP |
| `peer` | `string` | smabo-webのタブごとの文字列 |

: /webrtc/preview/offer {#tbl-g94}

```json
{"type": "offer", "sdp": "v=0…", "peer": "web-1a2b"}
```

### /webrtc/preview/answer

**送る**: web ／ **受け取る**: app<br/>**型**: `smabo_interfaces/msg/SessionDescription`

WebRTCのシグナリング（smabo-web → カメラの送り手）（@tbl-g41）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `type` | `string` | `answer` |
| `sdp` | `string` | WebRTCが作ったSDP |
| `peer` | `string` | smabo-webのタブごとの文字列 |

: /webrtc/preview/answer {#tbl-g41}

```json
{"type": "answer", "sdp": "v=0…", "peer": "web-1a2b"}
```

### /webrtc/preview/ice_candidate

**送る**: web ／ **受け取る**: app<br/>**型**: `smabo_interfaces/msg/IceCandidate`

WebRTCのシグナリング（smabo-web → カメラの送り手）（@tbl-g60）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `candidate` | `string` | WebRTCが作った、つなぐ先の候補 |
| `sdp_mid` | `string` | どの映像の候補か（名前） |
| `sdp_mline_index` | `int32` | どの映像の候補か（番号） |
| `peer` | `string` | smabo-webのタブごとの文字列 |

: /webrtc/preview/ice_candidate {#tbl-g60}

```json
{"candidate": "candidate:1 1 udp 2122260223 192.168.1.20 51234 typ host", "sdp_mid": "0", "sdp_mline_index": 0, "peer": "web-1a2b"}
```

### /webrtc/offer

**送る**: app ／ **受け取る**: 外部<br/>**型**: `smabo_interfaces/msg/SessionDescription`

WebRTCのシグナリング（smabo-app → 映像を受け取るプログラム）。これに申し込んだ相手がいると、映像を送る（@tbl-j93）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `type` | `string` | `offer` |
| `sdp` | `string` | WebRTCが作ったSDP |
| `peer` | `string` | 使わない（空） |

: /webrtc/offer {#tbl-j93}

```json
{"type": "offer", "sdp": "v=0…"}
```

### /webrtc/answer

**送る**: 外部 ／ **受け取る**: app<br/>**型**: `smabo_interfaces/msg/SessionDescription`

WebRTCのシグナリング（映像を受け取るプログラム → smabo-app）（@tbl-c53）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `type` | `string` | `answer` |
| `sdp` | `string` | WebRTCが作ったSDP |
| `peer` | `string` | 使わない（空） |

: /webrtc/answer {#tbl-c53}

```json
{"type": "answer", "sdp": "v=0…"}
```

> smabo-ros は、自分の ICE 候補を SDP に同梱します（non-trickle）。

### /webrtc/ice_candidate

**送る**: app ／ **受け取る**: 外部<br/>**型**: `smabo_interfaces/msg/IceCandidate`

WebRTCのシグナリング（smabo-app → 映像を受け取るプログラム）（@tbl-e65）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `candidate` | `string` | WebRTCが作った、つなぐ先の候補 |
| `sdp_mid` | `string` | どの映像の候補か（名前） |
| `sdp_mline_index` | `int32` | どの映像の候補か（番号） |
| `peer` | `string` | 使わない（空） |

: /webrtc/ice_candidate {#tbl-e65}

```json
{"candidate": "candidate:1 1 udp 2122260223 192.168.1.20 51234 typ host", "sdp_mid": "0", "sdp_mline_index": 0}
```

## LLMとツール

文字での会話と、外部のプログラムのツールです。

ツールの登録から呼び出しまでの流れは、[外部のプログラムのツール](/ja/architecture/design/llm/#外部のプログラムのツール)にあります。

### /llm/prompt

**送る**: 外部 ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/LlmPrompt`

LLMの会話ホストに、声を通さずに文字で話しかける。返事は /llm/responseに同じidで返る。同じプログラムからの同じidは、返事をしてから60秒後まで処理しない（返事が済んでいれば同じ返事をもう一度送る）。もう一度頼むときは新しいidにする（失敗の返事も同じ扱い。idは重ならない文字列（UUIDなど）にする）。idがなければ毎回処理する。声で話すかは会話ホストの設定どおり（話す）（@tbl-e70）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 重ならない文字列。空なら毎回処理する |
| `text` | `string` | 話しかける文 |

: /llm/prompt {#tbl-e70}

```json
{"id": "6f1c…", "text": "こんにちは"}
```

> `id` は、依頼と返事を結び付け、同じ依頼を 2 回処理しないためのものです。同じプログラムから同じ `id` がもう一度届いたら、処理せずに、
> 前の返事をもう一度送ります（返事から 60 秒まで。処理中なら、終わったときの返事だけ）。もう一度頼むときは新しい `id` にします。
> 断られた依頼（LLM がオフ、多すぎる）は、同じ `id` で送り直せます。`id` は、頼んだプログラムへの返事にだけ付きます。
> `id` を省いてもよく、そのときは毎回処理します。

### /llm/response

**送る**: server ／ **受け取る**: web・外部<br/>**型**: `smabo_interfaces/msg/LlmResponse`

会話ホストの答え。1回の話しかけごとに1つ。idは /llm/promptのもので、頼んだプログラムにだけ付けて送る（声のときはサーバーが付け、全員に送る）。textは返事の文（ツールを使ったあとの文も含めてつなげたもの）（@tbl-j98）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/llm/prompt` の `id`。声のときはサーバーが付ける |
| `prompt` | `string` | 答える相手の文 |
| `via` | `string` | `speech`（声）か `text`（文字） |
| `text` | `string` | 返事の文 |
| `ok` | `bool` | 答えられたか |
| `error` | `string` | `ok` が `false` のときの理由 |

: /llm/response {#tbl-j98}

```json
{"id": "6f1c…", "prompt": "こんにちは", "via": "text", "text": "こんにちは、元気だよ。", "ok": true}
```

### /tools/list

**送る**: 外部 ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/ToolList`

プログラムがLLM用のツールを登録する。送るたびに、そのプログラムのツールの一覧を置き換える（空で全部消す）。切れると消える。movesがtrueのツール（省いたときもtrue）は体を動かすツールとして扱い、サーバーの設定で体を動かすことを許したときだけ使える。1度に1つだけ動き、止めるときは /tools/cancelが届く。結果は /tools/status（@tbl-m17）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/tools/status` に同じものが返る。省ける |
| `tools` | `Tool[]` | ツールの一覧 |

: /tools/listの項目 {#tbl-m17}

`tools[]` の中身は@tbl-h45のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | 名前。英数字と `_`・`.`・`-` で1〜64文字 |
| `description` | `string` | 何をするか、いつ使うか。LLMが読む |
| `input_schema` | `string` | 引数のJSON Schemaを文字列にしたもの。空なら引数なし |
| `moves` | `bool` | 体を動かすツールか。省くと `true` |
| `timeout_s` | `float64` s | 結果を待つ時間。0なら30秒 |

: tools[]の項目 {#tbl-h45}

```json
{
  "id": "1",
  "tools": [{
    "name": "get_temperature",
    "description": "部屋の温度を返す。",
    "input_schema": "{\"type\": \"object\", \"properties\": {}}",
    "moves": false,
    "timeout_s": 5.0
  }]
}
```

### /tools/status

**送る**: server ／ **受け取る**: 外部<br/>**型**: `smabo_interfaces/msg/ToolListStatus`

/tools/listの結果。reasonはinvalid（書き方が違う）・duplicate（同じ名前がもうある）（@tbl-m56）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/tools/list` の `id` |
| `accepted` | `string[]` | 登録したツールの名前 |
| `rejected` | `ToolRejection[]` | 断ったツール |

: /tools/statusの項目 {#tbl-m56}

`rejected[]` の中身は@tbl-j29のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | ツールの名前 |
| `reason` | `string` | 断った理由 |

: rejected[]の項目 {#tbl-j29}

```json
{"id": "1", "accepted": ["get_temperature"], "rejected": []}
{"id": "2", "accepted": [], "rejected": [{"name": "say", "reason": "duplicate"}]}
```

### /tools/call

**送る**: server ／ **受け取る**: 外部<br/>**型**: `smabo_interfaces/msg/ToolCall`

登録したツールの呼び出し。同じidで /tools/resultに返す（@tbl-m31）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 呼び出しごとの文字列 |
| `name` | `string` | ツールの名前 |
| `args` | `string` | 引数のJSONを文字列にしたもの。`input_schema` に合う |

: /tools/call {#tbl-m31}

```json
{"id": "server-7", "name": "get_temperature", "args": "{}"}
```

### /tools/result

**送る**: 外部 ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/ToolResult`

/tools/callの結果。contentはLLMに返す文（@tbl-j88）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/tools/call` の `id` |
| `status` | `string` | `succeeded`・`aborted`・`rejected` |
| `reason` | `string` | できなかった理由 |
| `content` | `string` | LLMに返す文 |

: /tools/result {#tbl-j88}

```json
{"id": "server-7", "status": "succeeded", "content": "24.5 度"}
```

### /tools/cancel

**送る**: server ／ **受け取る**: 外部<br/>**型**: `smabo_interfaces/msg/ToolCancel`

実行中のツールをやめてほしい。受け取ったら、体を動かしているものをすぐに止める。サーバーはもう結果を待っていない（@tbl-e46）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | やめる `/tools/call` の `id` |
| `reason` | `string` | やめる理由。`stopped`（停止）・`timeout`（時間切れ）・`driven_from_browser`（人の操作）など |

: /tools/cancel {#tbl-e46}

```json
{"id": "server-7", "reason": "stopped"}
```

## 設定

機器の今の設定です。変わったことを、設定画面が知るために使います。

### /config

**送る**: mcu ／ **受け取る**: web・外部<br/>**型**: `std_msgs/msg/String`

smabo-mcuの今の設定（Wi-Fiを除くJSON）。変わったとき。設定画面が読み直すために使う。サーバーは読まない。項目はファームウェアで変わるので、型は付けていない（@tbl-j54）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 設定の全体のJSON文字列（Wi-Fiを除く） |

: /config {#tbl-j54}

```json
{"data": "{\"modes\": {\"servos\": true, \"lidar\": false}}"}
```

> 例は一部の項目だけを書いています。項目は[マイコンの設定](/ja/architecture/design/mcu-config/)、変え方は[REST API](/ja/architecture/design/mcu-protocol/#rest-api設定とモード)にあります。

### /phone/config

**送る**: app ／ **受け取る**: web・外部<br/>**型**: `std_msgs/msg/String`

smabo-appの設定の全体（JSON）。変わったとき。設定画面が読み直すために使う。サーバーは読まない（@tbl-k22）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 設定の全体のJSON文字列 |

: /phone/config {#tbl-k22}

```json
{"data": "{\"sensors\": {\"imu\": {\"enabled\": true, \"rate_hz\": 100}}}"}
```

> 例は一部の項目だけを書いています。変えるときは、スマホの REST API に送ります（[設定の中継](/ja/architecture/design/config-relay/#設定の中継)）。

## 接続

つながったときの確認と、往復の確認です。

### /hello

**送る**: web・app・mcu・外部 ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/Hello`

つないだあとに1回送る自己紹介（名前・版・プロトコル番号・設定のREST APIのポート）。送らなくてもつながり、その場合はアドレスで表示される。名前は表示と、RESTの中継のアドレス（/devices/<名前>/…）だけに使い、扱いは変わらない（@tbl-g43）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `client` | `string` | 名前 |
| `version` | `string` | 版。表示用 |
| `protocol` | `int32` | プロトコル番号 |
| `http_port` | `int32` | 設定のREST APIの番号。0か省略なら、ない |

: /hello {#tbl-g43}

```json
{"client": "smabo-mcu", "version": "0.3.0", "protocol": 8, "http_port": 80}
```

> 互換性を決めるのは `protocol` だけで、`version` は表示用です。
> 名前の付け方は[名前の決まり](/ja/architecture/design/connect/#名前の決まり)にあります。

### /server/info

**送る**: server ／ **受け取る**: web・app・mcu・外部<br/>**型**: `smabo_interfaces/msg/ServerInfo`

サーバー（smabo-app）のプロトコル番号と版。つないだときに届く（@tbl-d47）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `protocol` | `int32` | プロトコル番号 |
| `server` | `string` | サーバーの名前 |
| `version` | `string` | 版。表示用 |
| `in_app` | `bool` | サーバーがsmabo-appの中で動いているか（PCで `dart run` したときはfalse） |

: /server/info {#tbl-d47}

```json
{"protocol": 8, "server": "smabo-server", "version": "0.4.0", "in_app": true}
```

### /server/clients

**送る**: server ／ **受け取る**: web・app<br/>**型**: `smabo_interfaces/msg/ServerClients`

つながっているものの一覧（名前・版・プロトコル番号・アドレス・REST APIのポート・つないだ時刻・ロボットの機器として扱っているか・送ったトピック・申し込んだトピック）。申し込んだときと、変わったときに届く（@tbl-k76）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `clients` | `Client[]` | つながっているものの一覧 |

: /server/clientsの項目 {#tbl-k76}

`clients[]` の中身は@tbl-k12のとおりです。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | `/hello` の名前。名乗っていなければアドレス |
| `version` | `string` | 版 |
| `protocol` | `int32` | プロトコル番号。0は「言っていない」 |
| `addr` | `string` | つないできたアドレス |
| `http_port` | `int32` | 設定のREST APIの番号。0なら、ない |
| `since` | `float64` s | つないだ時刻（UNIX時間） |
| `robot` | `bool` | ロボットの機器として扱っているか |
| `publishes` | `string[]` | 送ったトピック |
| `reads` | `string[]` | 申し込んだトピック |

: clients[]の項目 {#tbl-k12}

```json
{"clients": [{"name": "smabo-mcu", "version": "0.3.0", "protocol": 8, "addr": "192.0.2.10", "http_port": 80,
              "since": 1797866603, "robot": true, "publishes": ["/odom"], "reads": ["/cmd_vel"]}]}
```

### /ping

**送る**: web ／ **受け取る**: mcu<br/>**型**: `std_msgs/msg/String`

WebSocketの往復確認（smabo-web → smabo-mcu）（@tbl-m25）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 照らし合わせるための文字列 |

: /ping {#tbl-m25}

```json
{"data": "<往復照合用トークン>"}
```

### /pong

**送る**: mcu ／ **受け取る**: web<br/>**型**: `std_msgs/msg/String`

/pingの応答（smabo-mcu → smabo-web）（@tbl-g22）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 届いた `/ping` と同じ文字列 |

: /pong {#tbl-g22}

```json
{"data": "<受け取った /ping のトークン>"}
```

## 一次情報

トピック・型・送り手・受け手は **smabo-protocol の `protocol.json`** が一次情報です（プロトコル8）。型の中身（項目と説明）は `messages.json` にあります。

- `gen.py` が各リポジトリー向けの写しを作る。smabo-sim・smabo-mcu・smabo-rosはPython、smabo-webはTypeScript、smabo-appはDart。各リポジトリーのCIが写しの古さを検出する。
- 「server」は、サーバー自身が作って送る、または受け取って使うトピック。
- 「外部」は、サーバーにつなぐ外部のプログラム（例： smabo-ros）。
- 受け取ると申し込んだ相手がいないトピックは、捨てられる。
