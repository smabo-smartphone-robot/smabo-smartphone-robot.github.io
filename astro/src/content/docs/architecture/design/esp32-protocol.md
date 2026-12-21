---
title: "ESP32 の通信"
description: "ESP32 が受け取る・送るメッセージと、設定の REST API です。"
---

<div class="points">

**要点**

- 指令は WebSocket で受け、設定とモードは REST で受ける。
- 受け取るのは走行・サーボ・確認用の 4 つ。送るのは角度・車輪の速度・距離・今の設定など。
- 距離の「反射なし」「何もない」は `null`。
- 項目・単位・JSON の例は[トピックとメッセージ](/architecture/design/topics/)にあり、ここには ESP32 での動きを書く。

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

項目と例: [`/cmd_vel`](/architecture/design/topics/#cmd_vel)

> `dc.cmd_timeout` 秒以内に次のメッセージが届かない場合、モータは自動停止します。
> 開ループ（`dc_drive`）では、`max_linear` / `max_angular` から決まる `_full_duty_speed()` が duty 1.0 です。

### `/joint_trajectory`（サーボ制御）

項目と例: [`/joint_trajectory`](/architecture/design/topics/#joint_trajectory)

> - `joint_names` で対象サーボを指定。`servos.joints` に登録されていない名前と、`enabled=false` の関節は無視されます
> - `positions` の単位は **ラジアン**（ROS 標準）
> - 1 点・複数点どちらも `load_trajectory()` で統一処理されます
> - 各点は `time_from_start` を絶対時刻に変換してキューに積み、`run()` ループで到達時刻になったら `_target` を更新します
> - 1 点で `time_from_start=0` の場合は次の `run()` tick（≤20ms）で即時適用されます
> - `max_speed` (deg/s) による速度制限でなめらかに追従します（`0` = 即時移動）
> - `behavior` が `"random"` の場合でも手動コマンドは受け付けます（次のランダム発火で上書きされます）
> - 最後の点の角度を `last_angle` としてすぐ保存し、電源を切っても次の起動でその角度に戻ります

### `/ping`（疎通確認）

項目と例: [`/ping`](/architecture/design/topics/#ping)

→ ESP32 は同じ `data` を `/pong` で返します。

### `/server/info`（プロトコルの確認）

項目と例: [`/server/info`](/architecture/design/topics/#serverinfo)

> プロトコル番号が ESP32 の `protocol_gen.PROTOCOL_VERSION` と違うとき、ESP32 は notice で警告します（同じ警告は 1 回だけ）。

## ESP32 → サーバー（送信）

**接続直後**（`ServerLink.handshake`）: 送るトピックを `advertise`、読むトピックを `subscribe` してから、
`/hello`、`/joint_info`・`/mobile_robot_info`・`/sensor_info`、`/config` の順に送ります。

```json
{"op": "advertise", "topic": "/wheel_vels", "type": "smabo_interfaces/msg/WheelVels"}
{"op": "subscribe", "topic": "/cmd_vel", "type": "geometry_msgs/msg/Twist"}
```

### `/joint_states` — `sensor_msgs/JointState`

項目と例: [`/joint_states`](/architecture/design/topics/#joint_states)

> `position` の単位は **ラジアン**（ROS 標準）。デフォルト **20 Hz** で送信。
> `servos.joint_states_rate` で変更可（`0` で無効）。`modes.servos = true` のときのみ送信。

### `/wheel_vels` — `smabo_interfaces/WheelVels`

項目と例: [`/wheel_vels`](/architecture/design/topics/#wheel_vels)

> サーバーが積分して `/odom` を配信し、`/wheel_vels` 自体も smabo-web へ送ります。
> デフォルト **20 Hz** で送信（`encoder.publish_rate`）。`encoder_drive` モードが無効のときは送信しません。
> `nav_msgs/Odometry` 形式・covariance（`encoder.covariance.*` 由来）の生成はサーバー側で行います。

### `/scan` — `sensor_msgs/LaserScan`

項目と例: [`/scan`](/architecture/design/topics/#scan)

> 1 回転ごとに、`lidar.bins` 個の距離を送ります。`modes.lidar = true` のときのみ。角度はロボットの向き（反時計回りが正）に変換済みで、
> `lidar.clockwise` と `lidar.angle_offset` で LiDAR の向きを合わせます（オフセットは `angle_min` に入る）。
> `ranges` は測った順（1 周の始まり＝生の角度 0 から）で、`header.stamp` は 1 周の始まり（ESP32 の時計）です。
> 時計回りの LiDAR（既定）では `angle_increment` が負になります。

### `/range` — `sensor_msgs/Range`

項目と例: [`/range`](/architecture/design/topics/#range)

> 設定の `sensors` にあるセンサーごとに、`rate`（既定 10 Hz）で送ります。`header.frame_id` は設定に書いた名前です。
> 範囲内に何もないときは `range` が `null` に、当たっているときは 0 になります。センサーが答えないときは送りません。

### `/joint_info`・`/mobile_robot_info`・`/sensor_info`

項目と例: [`/joint_info`](/architecture/design/topics/#joint_info)・[`/mobile_robot_info`](/architecture/design/topics/#mobile_robot_info)・[`/sensor_info`](/architecture/design/topics/#sensor_info)

> サーバーへの接続のたびと、REST で設定・モードが変わるたびに送ります。設定から共通の形を作るのは `robot_info.py` です。
> 何が入るかは[関節・走行・センサーの共通の情報](/architecture/design/robot-info/)にあります。

### `/config` — `std_msgs/String`

項目と例: [`/config`](/architecture/design/topics/#config)

> 上の 3 つと同じときに送ります。smabo-web の設定画面が、変更の知らせとして受け取ります。サーバーは読みません。
> どのプログラムも受け取れるため、Wi-Fi は含めません。

### `/hello` — `smabo_interfaces/Hello` / `/pong` — `std_msgs/String`

項目と例: [`/hello`](/architecture/design/topics/#hello)・[`/pong`](/architecture/design/topics/#pong)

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
