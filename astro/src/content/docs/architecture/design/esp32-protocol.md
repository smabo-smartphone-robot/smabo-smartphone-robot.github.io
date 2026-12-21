---
title: "ESP32 の通信"
description: "ESP32 が受け取る・送るメッセージと、設定の REST API です。"
---

<div class="points">

**要点**

- 指令は WebSocket で受け、設定とモードは REST で受ける。
- 受け取るのは走行・サーボ・確認用の 4 つ。送るのは角度・車輪の速度・距離・今の設定など。
- 距離の「反射なし」「何もない」は `null`。

</div>

## 接続情報

| 項目 | 値 |
|---|---|
| WebSocket | RFC 6455（テキストフレーム）。ESP32 が **クライアント**としてサーバー（smabo-app）へ接続 |
| 接続先 | `ws://<server-host>:<port>`（`server.host` / `server.port`、既定ポート `9090`） |
| フォーマット | UTF-8 JSON、1 メッセージ = 1 フレーム |
| 認証 | なし（信頼済み LAN 内利用前提） |
| REST API | `http://<ESP32 の IP>:<http.port>/`（既定 80）。設定とモード（[REST API](#rest-api設定とモード)） |

> 以下「サーバー → ESP32」「ESP32 → サーバー」の publish は、smabo-web などとの論理的な送受信を
> サーバーが中継したものです（物理的な接続先は常にサーバー）。
>
> サーバーは、ESP32 が送る `/joint_info`・`/mobile_robot_info`・`/sensor_info` から、ロボットの機器と見分けます。
> トピック名は、送るときも受け取るときも同じです（ESP32 が送る `/wheel_vels` は、smabo-web にも `/wheel_vels` で届く）。

## サーバー → ESP32（受信）

ESP32 が処理するのは `publish` だけで、ほかの op は無視します（設定とモードは REST で受けます）。

### `/cmd_vel`（走行制御）

型: `geometry_msgs/Twist`

```json
{
  "op": "publish",
  "topic": "/cmd_vel",
  "msg": {
    "linear":  {"x": 0.2,  "y": 0.0, "z": 0.0},
    "angular": {"x": 0.0,  "y": 0.0, "z": 0.3}
  }
}
```

| フィールド | 単位 | 説明 |
|---|---|---|
| `linear.x` | m/s | 前進速度 |
| `angular.z` | rad/s | 旋回速度（反時計回りが正） |

> `dc.cmd_timeout` 秒以内に次のメッセージが届かない場合、モータは自動停止します。
> 開ループ（`dc_drive`）では、`max_linear` / `max_angular` から決まる `_full_duty_speed()` が duty 1.0 です。

### `/joint_trajectory`（サーボ制御）

型: `trajectory_msgs/JointTrajectory`

```json
{
  "op": "publish",
  "topic": "/joint_trajectory",
  "msg": {
    "joint_names": ["head_pan", "arm_joint_1"],
    "points": [
      {
        "positions": [0.5, -0.2],
        "velocities": [],
        "time_from_start": {"sec": 1, "nanosec": 0}
      }
    ]
  }
}
```

> - `joint_names` で対象サーボを指定。`servos.joints` に登録されていない名前と、`enabled=false` の関節は無視されます
> - `positions` の単位は **ラジアン**（ROS 標準）
> - 1 点・複数点どちらも `load_trajectory()` で統一処理されます
> - 各点は `time_from_start` を絶対時刻に変換してキューに積み、`run()` ループで到達時刻になったら `_target` を更新します
> - 1 点で `time_from_start=0` の場合は次の `run()` tick（≤20ms）で即時適用されます
> - `max_speed` (deg/s) による速度制限でなめらかに追従します（`0` = 即時移動）
> - `behavior` が `"random"` の場合でも手動コマンドは受け付けます（次のランダム発火で上書きされます）
> - 最後の点の角度を `last_angle` としてすぐ保存し、電源を切っても次の起動でその角度に戻ります

### `/ping`（疎通確認）

型: `std_msgs/String`

```json
{"op": "publish", "topic": "/ping", "msg": {"data": "<トークン>"}}
```

→ ESP32 は同じ `data` を `/pong` で返します。

### `/server/info`（プロトコルの確認）

型: `smabo_interfaces/ServerInfo`

```json
{"op": "publish", "topic": "/server/info", "msg": {"protocol": 7, "server": "smabo-hub", "version": "0.4.0", "in_app": true}}
```

> プロトコル番号が ESP32 の `protocol_gen.PROTOCOL_VERSION` と違うとき、ESP32 は notice で警告します（同じ警告は 1 回だけ）。

## ESP32 → サーバー（送信）

**接続直後**（`ServerLink.handshake`）: 送るトピックを `advertise`、読むトピックを `subscribe` してから、
`/hello`、`/joint_info`・`/mobile_robot_info`・`/sensor_info`、`/config` の順に送ります。

```json
{"op": "advertise", "topic": "/wheel_vels", "type": "smabo_interfaces/msg/WheelVels"}
{"op": "subscribe", "topic": "/cmd_vel", "type": "geometry_msgs/msg/Twist"}
```

### `/joint_states` — `sensor_msgs/JointState`

```json
{
  "op": "publish",
  "topic": "/joint_states",
  "msg": {
    "header": {"stamp": {"sec": 1234, "nanosec": 0}, "frame_id": ""},
    "name":     ["left_hand", "right_hand", "head_pan",
                 "arm_joint_1", "arm_joint_2", "arm_joint_3", "arm_joint_4"],
    "position": [0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0],
    "velocity": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "effort":   [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
  }
}
```

> `position` の単位は **ラジアン**（ROS 標準）。デフォルト **20 Hz** で送信。
> `servos.joint_states_rate` で変更可（`0` で無効）。`modes.servos = true` のときのみ送信。

### `/wheel_vels` — `smabo_interfaces/WheelVels`

```json
{
  "op": "publish",
  "topic": "/wheel_vels",
  "msg": {
    "left":  0.182,
    "right": 0.205,
    "dt":    0.050
  }
}
```

| フィールド | 単位 | 説明 |
|---|---|---|
| `left` | m/s | 左ホイールの周速度 |
| `right` | m/s | 右ホイールの周速度 |
| `dt` | s | 前回送信からの実測経過時間（サーバー側の積分に使用） |

> サーバーが積分して `/odom` を配信し、`/wheel_vels` 自体も smabo-web へ送ります。
> デフォルト **20 Hz** で送信（`encoder.publish_rate`）。`encoder_drive` モードが無効のときは送信しません。
> `nav_msgs/Odometry` 形式・covariance（`encoder.covariance.*` 由来）の生成はサーバー側で行います。

### `/scan` — `sensor_msgs/LaserScan`

```json
{
  "op": "publish",
  "topic": "/scan",
  "msg": {
    "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "laser"},
    "angle_min": 0.0,
    "angle_max": -6.26573,
    "angle_increment": -0.0174533,
    "time_increment": 0.000277778,
    "scan_time": 0.1,
    "range_min": 0.05,
    "range_max": 12.0,
    "ranges": ["…lidar.bins 個の距離 (m)。null は反射なし…"]
  }
}
```

> 1 回転ごとに送ります。`modes.lidar = true` のときのみ。角度はロボットの向き（反時計回りが正）に変換済みで、
> `lidar.clockwise` と `lidar.angle_offset` で LiDAR の向きを合わせます（オフセットは `angle_min` に入る）。
> `ranges` は測った順（1 周の始まり＝生の角度 0 から）で、`header.stamp` は 1 周の始まり（ESP32 の時計）です。
> 時計回りの LiDAR（既定）では `angle_increment` が負になります（上の例）。

### `/range` — `sensor_msgs/Range`

```json
{
  "op": "publish",
  "topic": "/range",
  "msg": {
    "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "front"},
    "radiation_type": 0,
    "field_of_view": 0.0,
    "min_range": 0.0,
    "max_range": 2.0,
    "range": 0.42
  }
}
```

> 設定の `sensors` にあるセンサーごとに、`rate`（既定 10 Hz）で送ります。`header.frame_id` は設定に書いた名前です。
> 範囲内に何もないときは `range` が `null` に、当たっているときは 0 になります。センサーが答えないときは送りません。

### `/joint_info`・`/mobile_robot_info`・`/sensor_info`

型: `smabo_interfaces/JointInfo`・`smabo_interfaces/MobileRobotInfo`・`smabo_interfaces/SensorInfo`

```json
{"op": "publish", "topic": "/mobile_robot_info", "msg": {"enabled": true, "measured": true, "max_linear": 0.3, "wheel_separation": 0.13, …}}
```

> サーバーへの接続のたびと、REST で設定・モードが変わるたびに送ります。設定から共通の形を作るのは `robot_info.py` です。
> 何が入るかは[関節・走行・センサーの共通の情報](/architecture/design/robot-info/)にあります。

### `/config` — `std_msgs/String`

```json
{"op": "publish", "topic": "/config", "msg": {"data": "{…Wi-Fi を除く全設定…}"}}
```

> 上の 3 つと同じときに送ります。smabo-web の設定画面が、変更の知らせとして受け取ります。サーバーは読みません。
> どのプログラムも受け取れるため、Wi-Fi は含めません。

### `/hello` — `smabo_interfaces/Hello` / `/pong` — `std_msgs/String`

```json
{"op": "publish", "topic": "/hello", "msg": {"client": "smabo-esp32", "version": "0.3.0", "protocol": 7, "http_port": 80}}
{"op": "publish", "topic": "/pong", "msg": {"data": "<受け取った /ping のトークン>"}}
```

### `notice` — お知らせ（smabo-web に表示）

```json
{"op": "notice", "message": "Rebooting to apply pin/hw changes: dc.pins"}
```

> 再起動の予告（約 500 ms 後に再起動。再起動にかかる時間は約 3–5 秒）と、プロトコル番号の不一致の警告に使います。

## REST API（設定とモード）

`http_server.py` の `ConfigHTTPServer` です。smabo-web はサーバー（smabo-app）の `/devices/smabo-esp32/…` 経由で呼びます。

| メソッド・パス | 本文 | 応答 | 内容 |
|---|---|---|---|
| `GET /config` | ― | 全設定（JSON） | `wifi.password` は `"****"` |
| `POST /config` | 設定の部分パッチ | `{"ok": true}` | deep-merge して保存。ピン・バス系の変更は[再起動](/architecture/design/esp32-config/#強制再起動machinereset) |
| `POST /mode` | モードの部分指定 | `{"ok": true}` | サブシステムの有効・無効（[モード切り替え](/architecture/design/esp32-flows/#モード切り替え)） |
| `GET /status` | なし | `{"servo_driver", "lidar", "encoders", "sensors", "modes"}` | 部品の接続状態。確かめられないものは `null` |
| `OPTIONS *` | ― | 204 | CORS の事前確認 |

```json
{"servos": {"behavior": "random",
            "random_groups": [{"name": "neck", "joints": ["head_pan"], "interval": [1.0, 3.0]}]}}
```

```json
{"servos": true, "encoder_drive": true, "lidar": true}
```

> - `POST /config` は送った部分だけを deep-merge します（省略したキーは変更なし）。`wifi.password` が `"****"` のときは無視するので、`GET` した内容をそのまま送り返してもパスワードは消えません。
> - `POST /mode` の `modes` は部分指定可。未指定のモードは現在値を維持します。`dc_drive` と `encoder_drive` は同時 `true` にできません（`encoder_drive` が優先）。
> - 本文が JSON でなければ 400、知らないパスは 404。
> - ブラウザからは、LAN の中で開いたページだけが呼べます（その `Origin` を CORS で許可）。ほかのサイトのページには 403 を返します。
