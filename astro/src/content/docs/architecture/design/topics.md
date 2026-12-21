---
title: "トピックとメッセージ"
description: "サーバーを通るデータの一覧と、1 つずつの項目・単位・JSON の例です。"
---

<div class="points">

**要点**

- トピックは全部で 46 個。用途ごとに 8 つに分けた。
- 先に[一覧](#一覧)、そのあとに 1 つずつの説明（送る側と受け取る側・項目・例）がある。
- 形は ROS 2 の rosbridge と同じ JSON。ROS の標準の型があるものは標準の型、ないものは smabo 専用の型（`smabo_interfaces`）を使う。

</div>

## 表の見方

| 名前 | 意味 |
|---|---|
| web | smabo-web（ブラウザ） |
| app | smabo-app の顔・センサー・画像処理 |
| esp32 | smabo-esp32 |
| 外部 | smabo に足してつなぐプログラム。表は smabo-ros が使うもの |
| server | サーバー自身 |

> 表は、smabo の各プログラムがどれを使うかの一覧で、制限ではありません。どのプログラムも、[サーバー専用のもの](/architecture/design/communication/#自分で作ったプログラム)を除くすべてのトピックと、独自のトピックを使えます。
> 読むには、つないだあとに `subscribe` で申し込みます。申し込んだ相手にだけ届き、自分が送ったものは自分には戻りません。

## 共通の決まり

rosbridge v2.0 互換の JSON です。このページの例は、次の `msg` の中身だけを書いています。

```json
{"op": "publish", "topic": "/cmd_vel", "msg": {"linear": {"x": 0.2}, "angular": {"z": 0.3}}}
```

| 決まり | 内容 |
|---|---|
| 型 | 項目の決まったメッセージは、ROS の標準の型か smabo 専用の型（`smabo_interfaces`。一次情報は smabo-protocol の `messages.json`）で送る |
| 省いた項目 | 型の既定値（0・false・空の文字列・空の一覧）と同じ。違うものは表に書いた |
| 時刻と座標 | すべての `header` は `{"stamp": {"sec": <int>, "nanosec": <int>}, "frame_id": <string>}` 形式 |
| 単位 | m・rad・秒。向きは x が前、y が左、z が上（REP-103） |
| `uint8[]` | 音声や写真のデータ。base64 の文字列で送る |
| `std_msgs/String` | 中に JSON や文字を入れるのは、機器やファームウェアごとに項目が違う設定（`/config`・`/phone/config`・`/vision/config`・`/vision/config/set`）、往復の確認（`/ping`・`/pong`）だけ |
| `id` | 依頼と結果を結び付ける文字列。結果は同じ `id` で返る |

## 一覧

トピックの名前を押すと、くわしい説明に移ります。

**走行と関節**

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/cmd_vel`](#cmd_vel) | 走行指令（速度と角速度） | web, app, 外部 | esp32, 外部 |
| [`/wheel_vels`](#wheel_vels) | 左右の車輪の速度 | esp32 | web, server, 外部 |
| [`/odom`](#odom) | 車輪の速度から積分した自己位置 | server | web, server, 外部 |
| [`/joint_trajectory`](#joint_trajectory) | サーボの軌道 | web, app, 外部 | esp32, 外部 |
| [`/joint_states`](#joint_states) | サーボの角度 | esp32 | app, server, 外部 |

**ロボットの情報**

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/mobile_robot_info`](#mobile_robot_info) | 走行の情報（今走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径・車体の大きさ） | esp32, server | web, server, 外部 |
| [`/joint_info`](#joint_info) | 関節の一覧と、わかるときはアームの形 | esp32, server | web, app, server, 外部 |
| [`/sensor_info`](#sensor_info) | 距離を測るセンサーの取り付け位置 | esp32, server | server, 外部 |

**センサー**

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/scan`](#scan) | LiDAR の距離 | esp32 | web, server, 外部 |
| [`/range`](#range) | 距離センサー 1 つの値 | esp32 | web, server, 外部 |
| [`/imu/data`](#imudata) | スマホの IMU | app | web, server, 外部 |
| [`/gps/fix`](#gpsfix) | スマホの GPS | app | web, server, 外部 |

**顔と声**

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/robot_face/expression`](#robot_faceexpression) | 表情の切り替え | web, 外部 | app, 外部 |
| [`/robot_face/expression/result`](#robot_faceexpressionresult) | /robot_face/expression の結果 | app | web, server, 外部 |
| [`/robot_face/look_at`](#robot_facelook_at) | 目で追う先 | web, 外部 | app, 外部 |
| [`/speech/say`](#speechsay) | 読み上げ | web, 外部 | app, 外部 |
| [`/speech/say/result`](#speechsayresult) | /speech/say の結果 | app | web, server, 外部 |
| [`/speech/audio`](#speechaudio) | 録音した音声（WAV） | app | server, 外部 |
| [`/speech_to_text`](#speech_to_text) | 音声認識の結果 | app, server, 外部 | web, server, 外部 |

**カメラと画像処理**

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/vision/config`](#visionconfig) | 画像処理の設定（JSON） | app | web, server, 外部 |
| [`/vision/config/set`](#visionconfigset) | 画像処理の設定を変える依頼 | web | app |
| [`/vision/detections`](#visiondetections) | 画像処理の検出結果 | app | web, server, 外部 |
| [`/vision/markers`](#visionmarkers) | カメラに写っている AR マーカー番号・QR の内容 | app | web, 外部 |
| [`/camera/snapshot`](#camerasnapshot) | スマホのカメラの写真を 1 枚求める | server | app |
| [`/camera/snapshot/result`](#camerasnapshotresult) | /camera/snapshot の結果 | app | server |
| [`/webrtc/preview`](#webrtcpreview) | プレビュー映像の開始・停止（web → カメラの送り手） | web | app, server |
| [`/webrtc/preview/offer`](#webrtcpreviewoffer) | WebRTC のシグナリング（カメラの送り手 = app → web） | app | web |
| [`/webrtc/preview/answer`](#webrtcpreviewanswer) | WebRTC のシグナリング（web → カメラの送り手） | web | app |
| [`/webrtc/preview/ice_candidate`](#webrtcpreviewice_candidate) | WebRTC のシグナリング（web → カメラの送り手） | web | app |
| [`/webrtc/offer`](#webrtcoffer) | WebRTC のシグナリング（app → 外部のプログラム） | app | 外部 |
| [`/webrtc/answer`](#webrtcanswer) | WebRTC のシグナリング（外部のプログラム → app） | 外部 | app |
| [`/webrtc/ice_candidate`](#webrtcice_candidate) | WebRTC のシグナリング（app → 外部のプログラム） | app | 外部 |

**LLM とツール**

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/llm/prompt`](#llmprompt) | LLM の会話ホストに、声を通さずに文字で話しかける | 外部 | server |
| [`/llm/response`](#llmresponse) | 会話ホストの答え | server | web, 外部 |
| [`/tools/list`](#toolslist) | 外部のプログラムが LLM 用のツールを登録する | 外部 | server |
| [`/tools/status`](#toolsstatus) | /tools/list の結果 | server | 外部 |
| [`/tools/call`](#toolscall) | 登録したツールの呼び出し | server | 外部 |
| [`/tools/result`](#toolsresult) | /tools/call の結果 | 外部 | server |
| [`/tools/cancel`](#toolscancel) | 実行中のツールをやめてほしい | server | 外部 |

**設定**

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/config`](#config) | ESP32 の今の設定（Wi-Fi を除く JSON） | esp32 | web, 外部 |
| [`/phone/config`](#phoneconfig) | スマホの設定の全体（JSON） | app | web, 外部 |

**接続**

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| [`/hello`](#hello) | 自己紹介（名前・版・プロトコル番号・REST の番号） | web, app, esp32, 外部 | server |
| [`/server/info`](#serverinfo) | サーバー（smabo-app）のプロトコル番号と版 | server | web, app, esp32, 外部 |
| [`/server/clients`](#serverclients) | つながっているものの一覧 | server | web, app |
| [`/ping`](#ping) | WebSocket の往復確認（web → ESP32） | web | esp32 |
| [`/pong`](#pong) | /ping の応答（ESP32 → web） | esp32 | web |

## 走行と関節

走らせる・腕や首を動かす指令と、その結果の値です。

### /cmd_vel

**送る**: web, app, 外部 ／ **受け取る**: esp32, 外部<br/>**型**: `geometry_msgs/msg/Twist`

走行指令（速度と角速度）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `linear.x` | `float64` m/s | 前進速度 |
| `angular.z` | `float64` rad/s | 旋回速度（反時計回りが正） |

```json
{
  "linear":  {"x": 0.2,  "y": 0.0, "z": 0.0},
  "angular": {"x": 0.0,  "y": 0.0, "z": 0.3}
}
```

> 動かし続けるには、送り続けます。とぎれると、走らせる機器が止まります（ESP32 では[`dc.cmd_timeout` 秒](/architecture/design/esp32-protocol/#cmd_vel走行制御)）。

### /wheel_vels

**送る**: esp32 ／ **受け取る**: web, server, 外部<br/>**型**: `smabo_interfaces/msg/WheelVels`

左右の車輪の速度。サーバーが /odom の計算に使う。smabo-web は車輪ごとの回転の表示に使う。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前。ESP32 は省く |
| `left` | `float64` m/s | 左ホイールの周速度 |
| `right` | `float64` m/s | 右ホイールの周速度 |
| `dt` | `float64` s | 前回送信からの実測経過時間（サーバー側の積分に使用） |

```json
{"left": 0.182, "right": 0.205, "dt": 0.050}
```

### /odom

**送る**: server ／ **受け取る**: web, server, 外部<br/>**型**: `nav_msgs/msg/Odometry`

車輪の速度から積分した自己位置。走らせる機器が自分で計算した位置を /odom として送れば、サーバーは計算せずに、それを配る。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `odom`） |
| `child_frame_id` | `string` | 本体の座標の名前 |
| `pose.pose` | `geometry_msgs/Pose` m | 位置と向き（向きは四元数） |
| `twist.twist` | `geometry_msgs/Twist` m/s・rad/s | 今の速度と角速度 |
| `pose.covariance`・`twist.covariance` | `float64[36]` | どのくらい確かか（分散） |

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

### /joint_trajectory

**送る**: web, app, 外部 ／ **受け取る**: esp32, 外部<br/>**型**: `trajectory_msgs/msg/JointTrajectory`

サーボの軌道。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `joint_names` | `string[]` | 動かす関節の名前。名前は `/joint_info` で知らせたもの |

`points[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `positions` | `float64[]` rad | 目標の角度。`joint_names` と同じ順 |
| `velocities` | `float64[]` rad/s | 空でよい |
| `time_from_start` | `Duration` s | 軌道の始まりからの時間（[ESP32 での扱い](/architecture/design/limits/)） |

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

> ESP32 での動かし方（知らない関節・速度の制限・複数の点）は[サーボ制御](/architecture/design/esp32-protocol/#joint_trajectoryサーボ制御)にあります。

### /joint_states

**送る**: esp32 ／ **受け取る**: app, server, 外部<br/>**型**: `sensor_msgs/msg/JointState`

サーボの角度。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前 |
| `name` | `string[]` | 関節の名前 |
| `position` | `float64[]` rad | 角度。`name` と同じ順。実際に測った角度か、指令した角度かは `/joint_info` の `reads_position` でわかる |
| `velocity`・`effort` | `float64[]` | ESP32 は 0 を送る |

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

## ロボットの情報

何が動かせて、どこにセンサーがあるかを知らせます。

### /mobile_robot_info

**送る**: esp32, server ／ **受け取る**: web, server, 外部<br/>**型**: `smabo_interfaces/msg/MobileRobotInfo`

走行の情報（今走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径・車体の大きさ）。走らせる機器が、つないだときと変わったときに送る。サーバーは、つながっている機器の分をまとめて配る。走らせる側（LLM のツール・オドメトリの計算・smabo-web・smabo-ros）は、これを読む。front・back・left・right は障害物の手前で止まるために使う（なければ smabo の大きさ）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `enabled` | `bool` | 今 `/cmd_vel` で走れるか |
| `measured` | `bool` | 実際に動いた量を測れるか（`/wheel_vels` か、自分の `/odom` を送る） |
| `max_linear` | `float64` m/s | 前進速度の上限 |
| `max_angular` | `float64` rad/s | 旋回速度の上限 |
| `wheel_separation` | `float64` m | 左右の車輪の間隔 |
| `wheel_radius` | `float64` m | 車輪の半径 |
| `odom_frame` | `string` | `/wheel_vels` から作る `/odom` の座標の名前 |
| `base_frame` | `string` | 本体の座標の名前 |
| `covariance` | `OdomCovariance` | オドメトリのばらつき（分散）。0 は「わからない」で、0.001 を使う |
| `front` | `float64` m | `base_link` からロボットの前の端まで。前後左右は、4 つともあるか、4 つともないか |
| `back` | `float64` m | 後ろの端まで |
| `left` | `float64` m | 左の端まで |
| `right` | `float64` m | 右の端まで |

`covariance` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `pose_xx` | `float64` m² | 前後の位置 |
| `pose_yy` | `float64` m² | 左右の位置 |
| `pose_aa` | `float64` rad² | 向き |
| `twist_vv` | `float64` (m/s)² | 速度 |
| `twist_ww` | `float64` (rad/s)² | 角速度 |

```json
{"enabled": true, "measured": true, "max_linear": 0.3, "max_angular": 1.5,
 "wheel_separation": 0.13, "wheel_radius": 0.03,
 "odom_frame": "odom", "base_frame": "base_footprint"}
```

> 速さの上限・車輪の寸法・本体の大きさの 0（または省略）は「わからない」の意味です。
> 使い方は[関節と移動ロボットの共通の情報](/architecture/design/robot-info/#しくみ)にあります。

### /joint_info

**送る**: esp32, server ／ **受け取る**: web, app, server, 外部<br/>**型**: `smabo_interfaces/msg/JointInfo`

関節の一覧と、わかるときはアームの形。関節を動かす機器が、つないだときと変わったときに送る。サーバーは、つながっている機器の分を 1 つにまとめて配る。関節を動かす側（LLM のツール・smabo-web・smabo-ros など）は、これを読む。arms があると、サーバーが手先の位置を計算し、LLM が手先を動かせる。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `enabled` | `bool` | 今 `/joint_trajectory` で動かせるか。省くと `true` |
| `joints` | `Joint[]` | 関節の一覧 |
| `arms` | `Arm[]` | アームの形。わかるときだけ |

`joints[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | 関節の名前 |
| `type` | `string` | `revolute`（回転）か `prismatic`（直動）。空なら `revolute` |
| `min` | `float64` rad | 動く範囲の下限 |
| `max` | `float64` rad | 動く範囲の上限 |
| `has_home` | `bool` | `home` が入っているか |
| `home` | `float64` rad | 休むときの位置 |
| `has_last` | `bool` | `last` が入っているか |
| `last` | `float64` rad | 最後にいた位置 |
| `max_speed` | `float64` rad/s | 速さの上限。0 は「わからない」 |
| `enabled` | `bool` | 力が入っているか。`false` なら動かない。省くと `true` |
| `reads_position` | `bool` | `/joint_states` が実際の位置か。`false` なら指令した位置 |

`arms[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | アームの名前 |
| `steps` | `ArmStep[]` | `base_link` から手先までの並び（URDF の joint と同じ意味） |
| `gripper_joint` | `string` | グリッパーの関節の名前。空ならグリッパーなし |
| `gripper_open` | `float64` rad | グリッパーを開いた位置 |
| `gripper_closed` | `float64` rad | グリッパーを閉じた位置 |
| `keep_out` | `Box[]` | アームを入れてはいけない箱の一覧 |

`arms[].steps[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `xyz` | `float64[3]` m | 前の段からの位置 |
| `rpy` | `float64[3]` rad | 前の段からの向き |
| `joint` | `string` | ここで動く関節の名前。空なら固定 |
| `axis` | `float64[3]` | 関節が回る軸。すべて 0 なら z |

`arms[].keep_out[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `min` | `float64[3]` m | 箱の角の 1 つ（`base_link` から） |
| `max` | `float64[3]` m | 向かい合う角 |

```json
{"enabled": true, "joints": [{"name": "head_pan", "type": "revolute", "min": -1.57, "max": 1.57,
                              "max_speed": 1.57, "enabled": true, "reads_position": false}]}
```

> 直動の関節では、rad のところが m になります。
> 使い方は[関節と移動ロボットの共通の情報](/architecture/design/robot-info/#しくみ)にあります。

### /sensor_info

**送る**: esp32, server ／ **受け取る**: server, 外部<br/>**型**: `smabo_interfaces/msg/SensorInfo`

距離を測るセンサーの取り付け位置。センサーを持つ機器が、つないだときと変わったときに送る。サーバーは、つながっている機器の分をまとめて配る。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `sensors` | `Sensor[]` | センサーの一覧 |

`sensors[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | センサーの名前。`/range`・`/scan` の `header.frame_id` と同じにする |
| `x` | `float64` m | `base_link` から前への位置 |
| `y` | `float64` m | 左への位置 |
| `yaw` | `float64` rad | 向き（左が正） |

```json
{"sensors": [{"name": "laser", "x": 0.0, "y": 0.0, "yaw": 0.0},
             {"name": "front", "x": 0.07, "y": 0.0, "yaw": 0.0}]}
```

> 障害物の手前で止まるときの使い方は[距離センサーと障害物](/architecture/design/robot-info/#距離センサーと障害物range--sensor_info)にあります。

## センサー

距離・傾き・位置の測定値です。

### /scan

**送る**: esp32 ／ **受け取る**: web, server, 外部<br/>**型**: `sensor_msgs/msg/LaserScan`

LiDAR の距離。反射のない方向は null（ROS 2 では +Inf）。smabo-web は「センサー」タブの点群に、サーバーは障害物の手前で止まるために使う。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 1 周の始まりの時刻（ESP32 の時計）と、センサーの名前 |
| `angle_min`・`angle_max` | `float32` rad | 最初と最後の点の向き。ロボットの向き（反時計回りが正）に直してある |
| `angle_increment` | `float32` rad | 隣の点との角度 |
| `time_increment` | `float32` s | 隣の点との時間 |
| `scan_time` | `float32` s | 1 周にかかった時間 |
| `range_min`・`range_max` | `float32` m | 測れる範囲 |
| `ranges` | `float32[]` m | 距離。測った順。`null` は反射なし |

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

**送る**: esp32 ／ **受け取る**: web, server, 外部<br/>**型**: `sensor_msgs/msg/Range`

距離センサー 1 つの値。header.frame_id はセンサーの名前（/sensor_info の name）、range は m。null か max_range 以上は「何もない」、0 は「当たっている」（バンパーや、床がないことを知らせる段差センサーもこの形で送れる）。種類によらず、サーバーが障害物の手前で止まるために使う。1 秒に 5 回以上送る。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、センサーの名前（`frame_id`） |
| `radiation_type` | `uint8` | センサーの種類。0 は超音波、1 は赤外線 |
| `field_of_view` | `float32` rad | 見える角度の広さ |
| `min_range`・`max_range` | `float32` m | 測れる範囲 |
| `range` | `float32` m | 距離。`null` か `max_range` 以上は「何もない」、0 は「当たっている」 |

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

**送る**: app ／ **受け取る**: web, server, 外部<br/>**型**: `sensor_msgs/msg/Imu`

スマホの IMU。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `imu_link`） |
| `orientation` | `geometry_msgs/Quaternion` | スマホの向き（四元数） |
| `angular_velocity` | `geometry_msgs/Vector3` rad/s | 回る速さ |
| `linear_acceleration` | `geometry_msgs/Vector3` m/s² | 加速度。重力を含む |
| `〇〇_covariance` | `float64[9]` | ばらつき。0 を送る |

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

**送る**: app ／ **受け取る**: web, server, 外部<br/>**型**: `sensor_msgs/msg/NavSatFix`

スマホの GPS。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `gps`） |
| `status` | `sensor_msgs/NavSatStatus` | `status` は 0（FIX）、`service` は 1（GPS） |
| `latitude`・`longitude` | `float64` 度 | 緯度・経度 |
| `altitude` | `float64` m | 高さ |
| `position_covariance` | `float64[9]` m² | 対角は水平精度の二乗（`horizontalAccuracy²`）。例は精度 5 m のとき |
| `position_covariance_type` | `uint8` | 1（APPROXIMATED） |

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

## 顔と声

表情・目線・読み上げ・音声認識です。

### /robot_face/expression

**送る**: web, 外部 ／ **受け取る**: app, 外部<br/>**型**: `smabo_interfaces/msg/ExpressionCommand`

表情の切り替え。結果は /robot_face/expression/result に同じ id で返る。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 重ならない文字列 |
| `name` | `string` | 表情の名前 |

```json
{"id": "web-1", "name": "Angry"}
```

> 名前は大文字小文字と前後の空白を区別せずに照らし合わせます。知らない名前では表示は変わらず、`/robot_face/expression/result` に rejected（unknown_name）が返ります。表情の名前は smabo-app の中で重ならないようになっています。

### /robot_face/expression/result

**送る**: app ／ **受け取る**: web, server, 外部<br/>**型**: `smabo_interfaces/msg/CommandResult`

/robot_face/expression の結果。status は succeeded・rejected（reason: unknown_name・empty）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/robot_face/expression` の `id` |
| `status` | `string` | 結果。上の説明のどれか |
| `reason` | `string` | できなかった理由 |

```json
{"id": "web-1", "status": "rejected", "reason": "unknown_name"}
```

### /robot_face/look_at

**送る**: web, 外部 ／ **受け取る**: app, 外部<br/>**型**: `geometry_msgs/msg/PoseStamped`

目で追う先。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `base_link`） |
| `pose.position` | `geometry_msgs/Point` m | 見る先。x が前、y が左、z が上 |
| `pose.orientation` | `geometry_msgs/Quaternion` | 使わない |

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

**送る**: web, 外部 ／ **受け取る**: app, 外部<br/>**型**: `smabo_interfaces/msg/SayCommand`

読み上げ。結果は /speech/say/result に同じ id で返る。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 重ならない文字列 |
| `text` | `string` | 読み上げる文 |

```json
{"id": "web-2", "text": "こんにちは"}
```

### /speech/say/result

**送る**: app ／ **受け取る**: web, server, 外部<br/>**型**: `smabo_interfaces/msg/CommandResult`

/speech/say の結果。status は accepted（話し始めた）・succeeded（話し終えた）・aborted（別の発話で止まった。reason: preempted）・rejected（話さなかった。reason: tts_off・repeated・empty）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/speech/say` の `id` |
| `status` | `string` | 結果。上の説明のどれか |
| `reason` | `string` | できなかった理由 |

```json
{"id": "web-2", "status": "succeeded"}
```

### /speech/audio

**送る**: app ／ **受け取る**: server, 外部<br/>**型**: `smabo_interfaces/msg/SpeechAudio`

録音した音声（WAV）。スマホで「音声データを外部に送る」を選んだとき、または音声認識をする場所に「機能拡張に送る」を選んだとき。id が付いているものは音声認識の依頼で、受け取ったプログラムは文字にして同じ id で /speech_to_text に返す。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 入っていれば、音声認識の依頼。空なら知らせるだけで、返事は要らない |
| `data` | `uint8[]` | WAV ファイル（16 kHz・モノラル） |
| `language` | `string` | 聞き取る言語（例: `ja_JP`）。空は「わからない」 |

```json
{"data": "<base64 エンコードした 16kHz モノラル WAV>"}
{"id": "stt-1a2b-1", "data": "<同じ>", "language": "ja_JP"}
```

> `data` は `uint8[]`（rosbridge では base64 文字列）。中身は自己記述的な WAV（ヘッダに
> フォーマット / サンプルレート / チャンネルを持つ）、`language` は聞き取る言語です。`id` は、サーバーが文字を待っているときだけ付きます
> （音声認識をする場所に「機能拡張に送る」を選んだとき）。外部のプログラムは同じ `id` で `/speech_to_text` に返します。

### /speech_to_text

**送る**: app, server, 外部 ／ **受け取る**: web, server, 外部<br/>**型**: `smabo_interfaces/msg/SpeechText`

音声認識の結果。LLM のオン・オフに関係なく流れる。LLM がオンなら、サーバーが同じ文字を LLM の会話ホストにも渡す（/llm/prompt に送り直すと 2 回答える）。id が空なら知らせるだけ（スマホの OS の認識など）。/speech/audio の id を付けたものは音声認識の依頼への返事で、60 秒以内の 1 回だけ受け取る。失敗したら error に理由を入れる。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 答える `/speech/audio` の `id`。空なら知らせるだけ |
| `text` | `string` | 聞き取った文字。空なら何も聞こえなかった |
| `error` | `string` | 失敗した理由。空なら失敗していない |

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

カメラ映像は WebRTC で smabo-app から直接送られます。映像メディア本体は
P2P（ローカル Wi-Fi のホスト候補のみ、STUN/TURN なし）で流れ、`/camera/image/compressed`
のような WebSocket トピックは使用しません。シグナリング（SDP / ICE 交換）だけがサーバーの
WebSocket を経由します。

| 相手 | 使うトピック |
|---|---|
| smabo-web のプレビュー | `/webrtc/preview` と、`/webrtc/preview/…` の 3 つ |
| 外部のプログラム（例: smabo-ros） | `/webrtc/offer`・`/webrtc/answer`・`/webrtc/ice_candidate` |

> smabo-web がプレビューを ON にしている間だけ、smabo-app は web へ映像を送ります。検出枠は smabo-web が
> `/vision/detections` から重ねて描きます。smabo-ros へは、ブリッジがつながっていて、スマホの設定（カメラ）の
> 「送信するデータ」で「映像」がオンのときだけ送ります。

### /vision/config

**送る**: app ／ **受け取る**: web, server, 外部<br/>**型**: `std_msgs/msg/String`

画像処理の今の設定（JSON）。カメラの持ち主が、つないだときと変わったときに送る。あとから申し込んだ相手にも、サーバーが最後のものを渡す。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 設定の全体の JSON 文字列 |

```json
{"data": "{\"enabled\": true, \"mode\": \"face\", \"capture_fps\": 30}"}
```

> 項目は[制御メッセージ](/architecture/design/vision/#制御メッセージvisionconfig)にあります。例は一部の項目だけを書いています。

### /vision/config/set

**送る**: web ／ **受け取る**: app<br/>**型**: `std_msgs/msg/String`

画像処理の設定を変えてほしい（変える項目だけの JSON）。カメラの持ち主が受け取って反映し、/vision/config で今の設定を送る。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 変える項目だけの JSON 文字列 |

```json
{"data": "{\"mode\": \"face\"}"}
```

> 項目は[制御メッセージ](/architecture/design/vision/#制御メッセージvisionconfig)にあります。

### /vision/detections

**送る**: app ／ **受け取る**: web, server, 外部<br/>**型**: `vision_msgs/msg/Detection2DArray`

画像処理の検出結果。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `header` | `std_msgs/Header` | 時刻と、座標の名前（`frame_id` は `camera_optical_frame`） |
| `source_img_width`・`source_img_height` | `int` 画素 | 検出に使った画像の大きさ |

`detections[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `bbox.center.position` | `vision_msgs/Point2D` 画素 | 枠の中心（**画素**座標） |
| `bbox.size_x`・`size_y` | `float64` 画素 | 枠の幅と高さ |

`detections[].results[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `hypothesis.class_id` | `string` | AR=マーカー番号、color=色名、face=`"face"`、qr=内容 |
| `hypothesis.score` | `float64` 0〜1 | 確からしさ |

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

**送る**: app ／ **受け取る**: web, 外部<br/>**型**: `smabo_interfaces/msg/Markers`

カメラに写っている AR マーカー番号・QR の内容。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `values` | `string[]` | AR マーカーの番号と、QR の内容 |

```json
{"values": ["3", "7"]}
```

### /camera/snapshot

**送る**: server ／ **受け取る**: app<br/>**型**: `smabo_interfaces/msg/CameraSnapshot`

カメラの写真を 1 枚求める。サーバーの LLM のツール look が使う。サーバーだけが送れる。結果は /camera/snapshot/result に同じ id で返す。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 重ならない文字列 |

```json
{"id": "hub-12"}
```

### /camera/snapshot/result

**送る**: app ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/CameraSnapshotResult`

/camera/snapshot の結果。status は succeeded（data は長い辺が 768 px までの JPEG）・rejected（reason: camera_off）・aborted。サーバーだけが受け取り、ほかには配らない。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/camera/snapshot` の `id` |
| `status` | `string` | 結果。上の説明のどれか |
| `reason` | `string` | できなかった理由 |
| `mime` | `string` | 画像の種類（`image/jpeg`） |
| `data` | `uint8[]` | 画像のファイル |

```json
{"id": "hub-12", "status": "succeeded", "mime": "image/jpeg", "data": "<base64 エンコードした JPEG>"}
{"id": "hub-13", "status": "rejected", "reason": "camera_off"}
```

### /webrtc/preview

**送る**: web ／ **受け取る**: app, server<br/>**型**: `smabo_interfaces/msg/CameraPreview`

プレビュー映像の開始・停止（smabo-web → カメラの送り手）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `enabled` | `bool` | `true` で開始、`false` で停止 |
| `peer` | `string` | smabo-web のタブごとの文字列 |

```json
{"enabled": true, "peer": "web-1a2b"}
```

### /webrtc/preview/offer

**送る**: app ／ **受け取る**: web<br/>**型**: `smabo_interfaces/msg/SessionDescription`

WebRTC のシグナリング（カメラの送り手 = smabo-app → smabo-web）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `type` | `string` | `offer` |
| `sdp` | `string` | WebRTC が作った SDP |
| `peer` | `string` | smabo-web のタブごとの文字列 |

```json
{"type": "offer", "sdp": "v=0…", "peer": "web-1a2b"}
```

### /webrtc/preview/answer

**送る**: web ／ **受け取る**: app<br/>**型**: `smabo_interfaces/msg/SessionDescription`

WebRTC のシグナリング（smabo-web → カメラの送り手）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `type` | `string` | `answer` |
| `sdp` | `string` | WebRTC が作った SDP |
| `peer` | `string` | smabo-web のタブごとの文字列 |

```json
{"type": "answer", "sdp": "v=0…", "peer": "web-1a2b"}
```

### /webrtc/preview/ice_candidate

**送る**: web ／ **受け取る**: app<br/>**型**: `smabo_interfaces/msg/IceCandidate`

WebRTC のシグナリング（smabo-web → カメラの送り手）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `candidate` | `string` | WebRTC が作った、つなぐ先の候補 |
| `sdp_mid` | `string` | どの映像の候補か（名前） |
| `sdp_mline_index` | `int32` | どの映像の候補か（番号） |
| `peer` | `string` | smabo-web のタブごとの文字列 |

```json
{"candidate": "candidate:1 1 udp 2122260223 192.168.1.20 51234 typ host", "sdp_mid": "0", "sdp_mline_index": 0, "peer": "web-1a2b"}
```

### /webrtc/offer

**送る**: app ／ **受け取る**: 外部<br/>**型**: `smabo_interfaces/msg/SessionDescription`

WebRTC のシグナリング（smabo-app → 映像を受け取るプログラム）。これに申し込んだ相手がいると、映像を送る。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `type` | `string` | `offer` |
| `sdp` | `string` | WebRTC が作った SDP |
| `peer` | `string` | 使わない（空） |

```json
{"type": "offer", "sdp": "v=0…"}
```

### /webrtc/answer

**送る**: 外部 ／ **受け取る**: app<br/>**型**: `smabo_interfaces/msg/SessionDescription`

WebRTC のシグナリング（映像を受け取るプログラム → smabo-app）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `type` | `string` | `answer` |
| `sdp` | `string` | WebRTC が作った SDP |
| `peer` | `string` | 使わない（空） |

```json
{"type": "answer", "sdp": "v=0…"}
```

> smabo-ros は、自分の ICE 候補を SDP に同梱します（non-trickle）。

### /webrtc/ice_candidate

**送る**: app ／ **受け取る**: 外部<br/>**型**: `smabo_interfaces/msg/IceCandidate`

WebRTC のシグナリング（smabo-app → 映像を受け取るプログラム）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `candidate` | `string` | WebRTC が作った、つなぐ先の候補 |
| `sdp_mid` | `string` | どの映像の候補か（名前） |
| `sdp_mline_index` | `int32` | どの映像の候補か（番号） |
| `peer` | `string` | 使わない（空） |

```json
{"candidate": "candidate:1 1 udp 2122260223 192.168.1.20 51234 typ host", "sdp_mid": "0", "sdp_mline_index": 0}
```

## LLM とツール

文字での会話と、外部のプログラムのツールです。

ツールの登録から呼び出しまでの流れは、[外部のプログラムのツール](/architecture/design/llm/#外部のプログラムのツール)にあります。

### /llm/prompt

**送る**: 外部 ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/LlmPrompt`

LLM の会話ホストに、声を通さずに文字で話しかける。返事は /llm/response に同じ id で返る。同じプログラムからの同じ id は、返事をしてから 60 秒後まで処理しない（返事が済んでいれば同じ返事をもう一度送る）。もう一度頼むときは新しい id にする（失敗の返事も同じ扱い。id は重ならない文字列（UUID など）にする）。id がなければ毎回処理する。声で話すかは会話ホストの設定どおり（話す）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 重ならない文字列。空なら毎回処理する |
| `text` | `string` | 話しかける文 |

```json
{"id": "6f1c…", "text": "こんにちは"}
```

> `id` は、依頼と返事を結び付け、同じ依頼を 2 回処理しないためのものです。同じプログラムから同じ `id` がもう一度届いたら、処理せずに、
> 前の返事をもう一度送ります（返事から 60 秒まで。処理中なら、終わったときの返事だけ）。もう一度頼むときは新しい `id` にします。
> 断られた依頼（LLM がオフ、多すぎる）は、同じ `id` で送り直せます。`id` は、頼んだプログラムへの返事にだけ付きます。
> `id` を省いてもよく、そのときは毎回処理します。

### /llm/response

**送る**: server ／ **受け取る**: web, 外部<br/>**型**: `smabo_interfaces/msg/LlmResponse`

会話ホストの答え。1 回の話しかけごとに 1 つ。id は /llm/prompt のもので、頼んだプログラムにだけ付けて送る（声のときはサーバーが付け、全員に送る）。text は返事の文（ツールを使ったあとの文も含めてつなげたもの）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/llm/prompt` の `id`。声のときはサーバーが付ける |
| `prompt` | `string` | 答える相手の文 |
| `via` | `string` | `speech`（声）か `text`（文字） |
| `text` | `string` | 返事の文 |
| `ok` | `bool` | 答えられたか |
| `error` | `string` | `ok` が `false` のときの理由 |

```json
{"id": "6f1c…", "prompt": "こんにちは", "via": "text", "text": "こんにちは、元気だよ。", "ok": true}
```

### /tools/list

**送る**: 外部 ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/ToolList`

プログラムが LLM 用のツールを登録する。送るたびに、そのプログラムのツールの一覧を置き換える（空で全部消す）。切れると消える。moves が true のツール（省いたときも true）は体を動かすツールとして扱い、サーバーの設定で体を動かすことを許したときだけ使える。1 度に 1 つだけ動き、止めるときは /tools/cancel が届く。結果は /tools/status。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/tools/status` に同じものが返る。省ける |
| `tools` | `Tool[]` | ツールの一覧 |

`tools[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | 名前。英数字と `_`・`.`・`-` で 1〜64 文字 |
| `description` | `string` | 何をするか、いつ使うか。LLM が読む |
| `input_schema` | `string` | 引数の JSON Schema を文字列にしたもの。空なら引数なし |
| `moves` | `bool` | 体を動かすツールか。省くと `true` |
| `timeout_s` | `float64` s | 結果を待つ時間。0 なら 30 秒 |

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

/tools/list の結果。reason は invalid（書き方が違う）・duplicate（同じ名前がもうある）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/tools/list` の `id` |
| `accepted` | `string[]` | 登録したツールの名前 |
| `rejected` | `ToolRejection[]` | 断ったツール |

`rejected[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | ツールの名前 |
| `reason` | `string` | 断った理由 |

```json
{"id": "1", "accepted": ["get_temperature"], "rejected": []}
{"id": "2", "accepted": [], "rejected": [{"name": "say", "reason": "duplicate"}]}
```

### /tools/call

**送る**: server ／ **受け取る**: 外部<br/>**型**: `smabo_interfaces/msg/ToolCall`

登録したツールの呼び出し。同じ id で /tools/result に返す。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | 呼び出しごとの文字列 |
| `name` | `string` | ツールの名前 |
| `args` | `string` | 引数の JSON を文字列にしたもの。`input_schema` に合う |

```json
{"id": "hub-7", "name": "get_temperature", "args": "{}"}
```

### /tools/result

**送る**: 外部 ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/ToolResult`

/tools/call の結果。content は LLM に返す文。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | `/tools/call` の `id` |
| `status` | `string` | `succeeded`・`aborted`・`rejected` |
| `reason` | `string` | できなかった理由 |
| `content` | `string` | LLM に返す文 |

```json
{"id": "hub-7", "status": "succeeded", "content": "24.5 度"}
```

### /tools/cancel

**送る**: server ／ **受け取る**: 外部<br/>**型**: `smabo_interfaces/msg/ToolCancel`

実行中のツールをやめてほしい。受け取ったら、体を動かしているものをすぐに止める。サーバーはもう結果を待っていない。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `id` | `string` | やめる `/tools/call` の `id` |
| `reason` | `string` | やめる理由。`stopped`（停止）・`timeout`（時間切れ）・`driven_from_browser`（人の操作）など |

```json
{"id": "hub-7", "reason": "stopped"}
```

## 設定

機器の今の設定です。変わったことを、設定画面が知るために使います。

### /config

**送る**: esp32 ／ **受け取る**: web, 外部<br/>**型**: `std_msgs/msg/String`

smabo-esp32 の今の設定（Wi-Fi を除く JSON）。変わったとき。設定画面が読み直すために使う。サーバーは読まない。項目はファームウェアで変わるので、型は付けていない。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 設定の全体の JSON 文字列（Wi-Fi を除く） |

```json
{"data": "{\"modes\": {\"servos\": true, \"lidar\": false}}"}
```

> 例は一部の項目だけを書いています。項目は[ESP32 の設定](/architecture/design/esp32-config/)、変え方は[REST API](/architecture/design/esp32-protocol/#rest-api設定とモード)にあります。

### /phone/config

**送る**: app ／ **受け取る**: web, 外部<br/>**型**: `std_msgs/msg/String`

smabo-app の設定の全体（JSON）。変わったとき。設定画面が読み直すために使う。サーバーは読まない。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 設定の全体の JSON 文字列 |

```json
{"data": "{\"sensors\": {\"imu\": {\"enabled\": true, \"rate_hz\": 100}}}"}
```

> 例は一部の項目だけを書いています。変えるときは、スマホの REST API に送ります（[設定の中継](/architecture/design/communication/#設定の中継)）。

## 接続

つながったときの確認と、往復の確認です。

### /hello

**送る**: web, app, esp32, 外部 ／ **受け取る**: server<br/>**型**: `smabo_interfaces/msg/Hello`

つないだあとに 1 回送る自己紹介（名前・版・プロトコル番号・設定の REST API のポート）。送らなくてもつながり、その場合はアドレスで表示される。名前は表示と、REST の中継のアドレス（/devices/<名前>/…）だけに使い、扱いは変わらない。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `client` | `string` | 名前 |
| `version` | `string` | 版。表示用 |
| `protocol` | `int32` | プロトコル番号 |
| `http_port` | `int32` | 設定の REST API の番号。0 か省略なら、ない |

```json
{"client": "smabo-esp32", "version": "0.3.0", "protocol": 7, "http_port": 80}
```

> 互換性を決めるのは `protocol` だけで、`version` は表示用です。
> 名前の付け方は[名前の決まり](/architecture/design/communication/#名前の決まり)にあります。

### /server/info

**送る**: server ／ **受け取る**: web, app, esp32, 外部<br/>**型**: `smabo_interfaces/msg/ServerInfo`

サーバー（smabo-app）のプロトコル番号と版。つないだときに届く。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `protocol` | `int32` | プロトコル番号 |
| `server` | `string` | サーバーの名前 |
| `version` | `string` | 版。表示用 |
| `in_app` | `bool` | サーバーが smabo-app の中で動いているか（PC で `dart run` したときは false） |

```json
{"protocol": 7, "server": "smabo-hub", "version": "0.4.0", "in_app": true}
```

### /server/clients

**送る**: server ／ **受け取る**: web, app<br/>**型**: `smabo_interfaces/msg/ServerClients`

つながっているものの一覧（名前・版・アドレス・送ったトピック・申し込んだトピック・ロボットの機器として扱っているか）。申し込んだときと、変わったときに届く。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `clients` | `Client[]` | つながっているものの一覧 |

`clients[]` の中身:

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `name` | `string` | `/hello` の名前。名乗っていなければアドレス |
| `version` | `string` | 版 |
| `protocol` | `int32` | プロトコル番号。0 は「言っていない」 |
| `addr` | `string` | つないできたアドレス |
| `http_port` | `int32` | 設定の REST API の番号。0 なら、ない |
| `since` | `float64` s | つないだ時刻（UNIX 時間） |
| `robot` | `bool` | ロボットの機器として扱っているか |
| `publishes` | `string[]` | 送ったトピック |
| `reads` | `string[]` | 申し込んだトピック |

```json
{"clients": [{"name": "smabo-esp32", "version": "0.3.0", "protocol": 7, "addr": "192.168.1.50", "http_port": 80,
              "since": 1797866603, "robot": true, "publishes": ["/wheel_vels"], "reads": ["/cmd_vel"]}]}
```

### /ping

**送る**: web ／ **受け取る**: esp32<br/>**型**: `std_msgs/msg/String`

WebSocket の往復確認（smabo-web → smabo-esp32）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 照らし合わせるための文字列 |

```json
{"data": "<往復照合用トークン>"}
```

### /pong

**送る**: esp32 ／ **受け取る**: web<br/>**型**: `std_msgs/msg/String`

/ping の応答（smabo-esp32 → smabo-web）。

| 項目 | 型と単位 | 意味 |
|---|---|---|
| `data` | `string` | 届いた `/ping` と同じ文字列 |

```json
{"data": "<受け取った /ping のトークン>"}
```

## 一次情報

トピック・型・送り手・受け手は **smabo-protocol の `protocol.json`** が一次情報です（プロトコル 7）。型の中身（項目と説明）は `messages.json` にあります。
`gen.py` が各リポジトリ向けの写し（smabo-sim・smabo-esp32・smabo-ros は Python、smabo-web は TypeScript、smabo-app は Dart）を生成し、
各リポジトリの CI が写しの古さを検出します。「server」はサーバー自身が作って送る、または受け取って使うトピックです。
「外部」はサーバーにつなぐ外部のプログラム（例: smabo-ros）です。受け取ると申し込んだ相手がいないトピックは、捨てられます。
