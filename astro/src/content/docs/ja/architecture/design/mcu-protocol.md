---
title: "マイコンの通信"
description: "マイコンが受け取る・送るメッセージと、設定のREST APIです。"
---

<div class="points">

**要旨**

- 指令はWebSocketで受け、設定とモードはRESTで受ける。
- 受け取るのは走行・サーボ・止める・確認用の6つ。送るのは角度・オドメトリー・距離・センサーの値・電池・今の設定など。
- 距離の「反射なし」「何もない」は `null`。
- 項目・単位・JSONの例は[トピックとメッセージ](/ja/architecture/design/topics/)にあり、ここにはマイコンでの動きを書く。

</div>

@fig-p52に、マイコンがサーバーとやり取りするものを示します。

![マイコンはWebSocketで /cmd_vel・/joint_trajectory・/joint_command・/emergency_stop・/ping・/server/infoを受け取り、/joint_states・/odom・/scan・/range・/sensor_values・/battery_state・/diagnostics・/joint_info・/mobile_robot_info・/sensor_info・/config・/hello・/pong・noticeを送る。設定とモードは、サーバーからRESTで受ける（GET・POST /config、POST /mode、GET /status）。smabo-webからの指令と設定も、サーバーが中継する](/images/design/mcu-io.drawio.svg)

: マイコンがやり取りするもの {#fig-p52}

## 接続情報

@tbl-h47に、接続情報をまとめます。

| 項目 | 値 |
|---|---|
| WebSocket | RFC 6455（テキストフレーム）。マイコンが **クライアント**としてサーバー（smabo-app）へ接続 |
| 接続先 | `ws://<server-host>:<port>`（`server.host` / `server.port`、既定ポート `9090`） |
| フォーマット | UTF-8 JSON、1メッセージ = 1フレーム |
| 認証 | なし（信頼できる人だけが使うWi-Fiの中で使う前提） |
| REST API | `http://<マイコンの IP>:<http.port>/`（既定80）。設定とモード（[REST API](#rest-api設定とモード)） |

: 接続情報 {#tbl-h47}

> 以下「サーバー → マイコン」「マイコン → サーバー」の publish は、smabo-web などとの論理的な送受信を
> サーバーが中継したものです（物理的な接続先は常にサーバー）。
>
> マイコンが送る `/joint_info`・`/mobile_robot_info`・`/sensor_info` のサーバーでの扱いは、[ロボットの機器](/ja/architecture/design/routing/#ロボットの機器)にあります。
> トピック名は、送るときも受け取るときも同じです（マイコンが送る `/odom` は、smabo-web にも `/odom` で届く）。

## サーバー → マイコン（受信）

マイコンが処理するのは `publish` だけで、ほかのopは無視します（設定とモードはRESTで受けます）。

### `/cmd_vel`（走行制御）

項目と例： [`/cmd_vel`](/ja/architecture/design/topics/#cmd_vel)

> `dc.cmd_timeout` 秒以内に次のメッセージが届かない場合、モーターは自動停止します。
> 開ループ（`dc_drive`）では、`max_linear` / `max_angular` から決まる `_full_duty_speed()` が duty 1.0 です。

### `/joint_trajectory`（サーボ制御）

項目と例： [`/joint_trajectory`](/ja/architecture/design/topics/#joint_trajectory)

> - `joint_names` で対象サーボを指定。`servos.joints` に登録されていない名前と、`enabled=false` の関節は無視される
> - `positions` の単位は **ラジアン**（ROS 標準）
> - 1 点・複数点どちらも `load_trajectory()` で統一処理される
> - 各点は `time_from_start` を絶対時刻に変換してキューに積み、`run()` ループで到達時刻になったら `_target` を更新する
> - 1 点で `time_from_start=0` の場合は次の `run()` tick（≤20ms）で即時適用される
> - `max_speed` (deg/s) による速度制限でなめらかに追従します（`0` = 即時移動）
> - `behavior` が `"random"` の場合でも手動コマンドは受け付けます（次のランダム発火で上書きされる）
> - 最後の点の角度を `last_angle` としてすぐ保存し、電源を切っても次の起動でその角度に戻る

### `/joint_command`（速さで動かすサーボ）

項目と例： [`/joint_command`](/ja/architecture/design/topics/#joint_command)

> - `"mode": "velocity"` の関節（360°サーボ）だけが受ける。ほかの名前は無視される
> - パルスの範囲の真ん中が停止、両端がどちら向きにも最大の速さ（`max_speed`）
> - 指令が0.5秒届かないと止まる（車輪と同じ決まり）

### `/emergency_stop`（止める）

項目と例： [`/emergency_stop`](/ja/architecture/design/topics/#emergency_stop)

> - `true` で車輪を止め、サーボをその場で止め、速さで動かすサーボも止める
> - `false` が来るまで、`/cmd_vel`・`/joint_trajectory`・`/joint_command` を受けない
> - 止めたときと解除したときは、noticeでsmabo-webに知らせる。ソフトウェアの停止で、安全機能ではない

### `/ping`（疎通確認）

項目と例： [`/ping`](/ja/architecture/design/topics/#ping)

→ マイコンは同じ `data` を `/pong` で返します。

### `/server/info`（プロトコルの確認）

項目と例： [`/server/info`](/ja/architecture/design/topics/#serverinfo)

> プロトコル番号がマイコンの `protocol_gen.PROTOCOL_VERSION` と違うとき、マイコンは notice で警告します（同じ警告は 1 回だけ）。

## マイコン → サーバー（送信）

**接続直後**（`ServerLink.handshake`）: 送るトピックを `advertise`、読むトピックを `subscribe` します。そのあと、
`/hello`、`/joint_info`・`/mobile_robot_info`・`/sensor_info`、`/config` の順に送ります。

```json
{"op": "advertise", "topic": "/odom", "type": "nav_msgs/msg/Odometry"}
{"op": "subscribe", "topic": "/cmd_vel", "type": "geometry_msgs/msg/Twist"}
```

### `/joint_states` — `sensor_msgs/JointState`

項目と例： [`/joint_states`](/ja/architecture/design/topics/#joint_states)

> `position` の単位は **ラジアン**（ROS 標準）。サーボはデフォルト **20 Hz** で送信。
> `servos.joint_states_rate` で変更可（`0` で無効）。`modes.servos = true` のときのみ送信。
> 車輪（`<車輪の名前>_wheel_joint`）は、`/odom` と同じ周期で、角度と速さ（rad/s）を別の `/joint_states` で送ります。

### `/odom` — `nav_msgs/Odometry`

項目と例： [`/odom`](/ja/architecture/design/topics/#odom)

> エンコーダーで測った車輪の速さから台車の速度を出し、マイコンが積分して送ります（`odom.py`）。サーバーはそのまま配ります。
> デフォルト **20 Hz** で送信（`encoder.publish_rate`）。`encoder_drive` モードが無効のときは送信しません。
> covariance と frame 名は、設定の `encoder.covariance.*`・`encoder.odom_frame`・`encoder.base_frame` から付けます。

### `/scan` — `sensor_msgs/LaserScan`

項目と例： [`/scan`](/ja/architecture/design/topics/#scan)

> 1 回転ごとに、`lidar.bins` 個の距離を送ります。`modes.lidar = true` のときのみ。角度はロボットの向き（反時計回りが正）に変換済みで、
> `lidar.clockwise` と `lidar.angle_offset` で LiDAR の向きを合わせます（オフセットは `angle_min` に入る）。
> `ranges` は測った順（1 周の始まり＝生の角度 0 から）で、`header.stamp` は 1 周の始まり（マイコンの時計）です。
> 時計回りの LiDAR（既定）では `angle_increment` が負になります。

### `/range` — `sensor_msgs/Range`

項目と例： [`/range`](/ja/architecture/design/topics/#range)

> 設定の `sensors` にあるセンサーごとに、`rate`（既定 10 Hz）で送ります。`header.frame_id` は設定に書いた名前です。
> 範囲内に何もないときは `range` が `null` に、当たっているときは 0 になります。センサーが答えないときは送りません。

### `/sensor_values` — `smabo_interfaces/SensorValues`

項目と例： [`/sensor_values`](/ja/architecture/design/topics/#sensor_values)

> 距離でない値を返すセンサーのドライバー（`UNITS` を持つもの）の値を、`rate` ごとに送ります。
> 値の名前は `<センサーの名前>/<値の名前>`、`device` はマイコンのホスト名です。

### `/battery_state` — `sensor_msgs/BatteryState`

項目と例： [`/battery_state`](/ja/architecture/design/topics/#battery_state)

> 設定の `batteries` にある電池ごとに、既定0.2 Hzで送ります。`location` は設定に書いた名前です。
> 残り（`percentage`）は `full` と `empty` の電圧から出します。既定は空で、何も送りません。

### `/diagnostics` — `diagnostic_msgs/DiagnosticArray`

項目と例： [`/diagnostics`](/ja/architecture/design/topics/#diagnostics)

> 部品（ドライバー）が読めなくなったときにレベル2で、また読めるようになったときにレベル0で送ります。

### `/joint_info`・`/mobile_robot_info`・`/sensor_info`

項目と例： [`/joint_info`](/ja/architecture/design/topics/#joint_info)・[`/mobile_robot_info`](/ja/architecture/design/topics/#mobile_robot_info)・[`/sensor_info`](/ja/architecture/design/topics/#sensor_info)

> サーバーへの接続のたびと、REST で設定・モードが変わるたびに送ります。設定から共通の形を作るのは `robot_info.py` です。
> 何が入るかは[関節・走行・センサーの共通の情報](/ja/architecture/design/robot-info/)にあります。

### `/config` — `std_msgs/String`

項目と例： [`/config`](/ja/architecture/design/topics/#config)

> 上の 3 つと同じときに送ります。smabo-web の設定画面が、変更の知らせとして受け取ります。サーバーは読みません。
> どのプログラムも受け取れるため、Wi-Fi は含めません。

### `/hello` — `smabo_interfaces/Hello` / `/pong` — `std_msgs/String`

項目と例： [`/hello`](/ja/architecture/design/topics/#hello)・[`/pong`](/ja/architecture/design/topics/#pong)

### `notice` — お知らせ（smabo-webに表示）

```json
{"op": "notice", "message": "Rebooting to apply pin/hw changes: dc.pins"}
```

> 再起動の予告（約 500 ms 後に再起動。再起動にかかる時間は約 3–5 秒）と、プロトコル番号の不一致の警告に使います。

## REST API（設定とモード）

`http_server.py` の `ConfigHTTPServer` です。smabo-webはサーバー（smabo-app）の `/devices/smabo-mcu/…` 経由で呼びます（@tbl-m48）。

| メソッド・パス | 本文 | 応答 | 内容 |
|---|---|---|---|
| `GET /config` | ― | 全設定（JSON） | `wifi.password` は `"****"` |
| `POST /config` | 設定の部分パッチ | `{"ok": true}` | deep-mergeして保存。ピン・バス系の変更は[再起動](/ja/architecture/design/mcu-config/#強制再起動machinereset) |
| `POST /mode` | モードの部分指定 | `{"ok": true}` | サブシステムの有効・無効（[モード切り替え](/ja/architecture/design/mcu-flows/#モード切り替え)） |
| `GET /status` | なし | `{"servo_driver", "lidar", "encoders", "sensors", "modes"}` | 部品の接続状態。確かめられないものは `null` |
| `OPTIONS *` | ― | 204 | CORSの事前確認 |

: REST API（設定とモード）{#tbl-m48}

```json
{"servos": {"behavior": "random",
            "random_groups": [{"name": "neck", "joints": ["head_pan", "head_tilt"], "interval": [1.0, 3.0]}]}}
```

```json
{"servos": true, "encoder_drive": true, "lidar": true}
```

> - `POST /config` は送った部分だけを deep-merge します（省略したキーは変更なし）。`wifi.password` が `"****"` のときは無視するので、`GET` した内容をそのまま送り返してもパスワードは消えません。
> - `POST /mode` の `modes` は部分指定可。未指定のモードは現在値を維持する。`dc_drive` と `encoder_drive` は同時 `true` にできません（`encoder_drive` が優先）。
> - 本文が JSON でなければ 400、知らないパスは 404。
> - ブラウザーからは、LAN の中で開いたページだけが呼べます（その `Origin` を CORS で許可）。ほかのサイトのページには 403 を返す。
