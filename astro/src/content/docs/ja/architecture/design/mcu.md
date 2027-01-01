---
title: "マイコンの構成"
description: "マイコンで動くプログラム（smabo-mcu）の、ファイル・タスク・クラスの作りです。"
---

<div class="points">

**要旨**

- ピンやI2Cをさわるのはドライバーだけ。部品を変えても、ほかは変えなくてよい。
- 機能ごとに別のタスクで動き、1つずつ止めたり作り直したりできる。
- 既定値は `config.py` の `DEFAULTS` の1か所だけ。ボードによる既定のピンだけは `board_<名前>.py` に置く。

</div>

## 役割

役割とつなぎ方は、[コンポーネントの役割](/ja/architecture/design/components/)にあります。このページでは、中の作りを書きます。

- **動かす機器**: サーボ（PCA9685）・DCモーター（TB6612FNG）・エンコーダー・LiDAR（LD06 / LD19）
- **つなぐ先**: `ws://<server-host>:<port>`（既定 `smabo-app.local:9090`）
- **受け取るもの**: 制御指令（smabo-web → サーバー経由）
- **送るもの**: オドメトリー・関節角（サーボと車輪）・LiDAR・距離やほかのセンサーの値・電池・部品の問題
- **設定とモード**: マイコン自身のREST API（`:80`）で受ける

## モジュール

```
smabo-mcu/
├── main.py              # 起動エントリー・asyncio イベントループ
├── config.py            # 永続設定（RAM + config.json）・DEFAULTS
├── config_rules.py      # 設定の決まり（再起動が要る変更か・Wi-Fi のパスワードを返さない）
├── config_schema.py     # 部品ごとに設定できる項目（ドライバーの SETTINGS → GET /config/schema）
├── board.py             # ボードの違いの窓口。sys.platform で board_<名前>.py を選ぶ
├── board_esp32.py       # マイコンの既定のピン（I2C・モーター・エンコーダー・LiDAR）と Wi-Fi の電波の設定
├── board_example.py     # ほかのマイコンのボードのひな形（board_<sys.platform>.py にコピーして使う。今対応しているのはマイコンだけ）
├── compat.py            # MicroPython と PC の Python（テスト）の違い（asyncio・時刻）と共通の小さな関数
├── wifi_manager.py      # Wi-Fi 接続・自動再接続
├── improv.py            # Bluetooth LE での Wi-Fi 設定（Improv Wi-Fi）。Wi-Fi につながらないときだけ
├── ws_client.py         # RFC 6455 WebSocket クライアント（サーバーへ接続・自動再接続・送信キュー）
├── server_link.py       # サーバーとのメッセージ（ハンドシェイク・publish・notice・/server/info の確認）
├── robot_info.py        # 設定 → 関節・走行・距離センサーの共通の情報（/joint_info など）
├── protocol_gen.py      # トピック表とプロトコル番号（smabo-protocol の gen.py が生成。手で編集しない）
├── http_server.py       # 設定とモードの REST API（GET/POST /config、POST /mode、GET /status）
├── origin.py            # 設定を変えてよいページの決まり（smabo-app の origin.dart と同じ）
├── robot.py             # オーケストレーター（サブシステムとモードの管理・受信の振り分け）
├── tasks.py             # 名前付きの asyncio のタスク（起動・名前での停止）
├── servo_controller.py  # JointGroup（全サーボ共通。軌道・速さの上限・角度の範囲）
├── drivers.py           # 設定に書いた名前の部品のドライバーを読み込む
├── servo_bank.py        # 使うサーボのドライバーをまとめる（関節ごとに別のドライバーも使える）
├── servo_pca9685.py     # サーボのドライバー: 角度 → PCA9685 のパルス
├── pca9685.py           # PCA9685 のチップの制御（I2C）
├── random_motion.py     # グループ単位のランダム動作（タイミンググループ管理）
├── dc_motors.py         # 車輪の走行（cmd_vel・車輪の速度制御・タイムアウトによる停止）。車輪の計算は drive_<名前>.py
├── drive_diff.py        # 差動 2 輪の運動学（台車の速度 ↔ 左右の車輪の速度）。今対応している台車はこれだけ。ほかの台車のひな形も兼ねる
├── motor_tb6612.py      # モーターのドライバー: デューティー → TB6612FNG のピン
├── encoder_irq.py       # エンコーダーのドライバー: GPIO 割り込みによるカウント
├── wheel_publisher.py   # エンコーダー → /odom と車輪の /joint_states の送信と速度制御への入力
├── odom.py              # 台車の速度を積分した /odom（どの台車も。smabo-sim に同じ写し）
├── lidar_ld06.py        # LD06 / LD19（LD06 形式・YDLIDAR 形式）→ /scan
├── sensors.py           # 自分で足したセンサー → /range（距離）・/sensor_values（ほかの値）
├── batteries.py         # 設定の batteries の電池 → /battery_state
├── battery_adc.py       # 電池のドライバー: 分圧した電圧を ADC で読む（ほかの電池のひな形も兼ねる）
├── sensor_example.py    # 距離センサーのドライバーのひな形（sensor_<名前>.py にコピーして使う）
├── motor_example.py     # モーターのドライバーのひな形（servo_・encoder_・lidar_example.py も同じ）
├── fastpath.py          # 重いバイト処理の native（viper）版（LiDAR パケット処理・WebSocket のマスク）
├── config.json          # 実機の差分設定（DEFAULTS へ deep-merge。Wi-Fi / サーバーの接続先 等。git 管理外）
└── configs/             # ボード別 config.json テンプレート（「ハードウェア」のページ）
    ├── config.esp32-classic.json     # ESP32（無印）DevKitC
    └── config.esp32s3-devkitc1.json  # ESP32-S3-DevKitC-1 / DevKitM-1 系
```

> `config.json` は `config.py` の `DEFAULTS` に対する**差分のみ**を保持します（起動時に deep-merge）。
> ボードを変えるときは `configs/` の該当ファイルをデバイス直下に `config.json` としてコピーします。
>
> **既定値は `DEFAULTS` の 1 か所だけ**です。`Config` は起動時に必ず `DEFAULTS` をマージするので、各モジュールは
> `cfg.get("dc.max_linear")` のように**既定値（第 2 引数）を書かずに**読みます。

モジュールのつながり（矢印は「呼び出す・使う」）は@fig-m76のとおりです。

![main.pyがwifi_manager・improv・config・ws_client・http_server・servo_bank・robotを使う。wifi_managerとconfigはboardでマイコンごとの値を読む。robotはtasks・config_rules・driversを使い、server_link・servo_controller・random_motion・dc_motors・wheel_publisher・lidar_ld06を動かす。その下に部品ごとのドライバー（dc_motorsの下はmotor_tb6612とdrive_diff）がある](/images/design/mcu-modules.drawio.svg)

: モジュール {#fig-m76}

> `fastpath.py` は MicroPython 専用です。呼び出し側は起動時に native 版と Python 版の結果を一度比べ、
> 一致しなければ Python 版を使います（CPython のテストでは常に Python 版）。

## 分担の決まり

@fig-m27に、分担の決まりを示します。

![制御（dc_motors・servo_controller・wheel_publisher・robot・sensors・configとwifi_manager）は、部品が変わっても同じ。対象はモーター・台車の形・サーボ・エンコーダー・LiDAR・距離センサー・マイコン。その下のドライバー（motor_tb6612・drive_diff・servo_pca9685・encoder_irq・lidar_ld06・sensor_〇〇・board_esp32）だけが部品に合わせて替わり、設定の名前かマイコンの種類で選ばれる](/images/design/mcu-layers.drawio.svg)

: 分担の決まり {#fig-m27}

- **共通化ポイント**: 首・ハンド・アームを含む全サーボを `servo_group`（`JointGroup` の単一インスタンス）で管理する。 ランダム動作のグループ分けは `RandomMotion` が担い、`JointGroup` 自体はグループを意識しない。
- **部品をさわる所の分担**: ピンやI2Cを直接さわるのは、ドライバー（`motor_tb6612.py`・`servo_pca9685.py`・`encoder_irq.py`）だけ。 速度制御・停止・軌道・角度の範囲は `dc_motors.py`・`servo_controller.py` が受け持つので、部品が変わっても同じ。
- **部品を変える**: ドライバーは設定の `dc.driver`・`servos.driver`（関節ごとにも書ける）・`encoder.driver`・`lidar.driver` の名前で選ぶ。`drivers.py` が `motor_<名前>.py` のようなファイルだけを読み込む。ひな形は `*_example.py`。
- **台車を変える**: 台車の速度と車輪の速度の計算（運動学）は、設定の`dc.drive`の名前で`drive_<名前>.py`を選ぶ。今あるのは差動2輪の`drive_diff.py`だけで、ほかの台車はこれを写して足す。横にも動ける台車は`LATERAL = True`と書き、横の速さも受け取る。`LATERAL`のない台車は`/cmd_vel`の横の速さを無視する。左右2輪でない台車も、エンコーダーを車輪ごとに書けば、`body()`で台車の速度を出して`/odom`を送る。車輪は`/joint_states`に`<名前>_wheel_joint`で送る。
- **ドライバーが動かないとき**: 止めるのはその部品だけ。 モーターは片方でも動かなければ両方を止め、速度制御中にエンコーダーが読めなくなったら走るのを止める。
- **角度を読めるサーボ**: ドライバーに `read()` があれば、`/joint_states` に実際の角度を出し、`/joint_info` のその関節に `reads_position: true` を付ける。サーバーは、指令した角度ではなく測った角度として扱う。
- **サーバーとの通信の分担**: `WSClient` はWebSocketの接続・再接続・送信キューだけを持ち、 どのトピックをどの形で送るか（ハンドシェイク、notice）は `ServerLink` が持つ。 トピック表はsmabo-protocolから生成した `protocol_gen.py` を使う。
- **共通の情報**: 関節・走行・距離センサーの情報は、設定から `robot_info.py` が共通の形（rad・m・秒）で作る。サーバーやほかのプログラムは、マイコンの設定の形を知らない。
- **オドメトリーの分担**: マイコンがエンコーダーから台車の速度を出し、x/y/θ に積分して `nav_msgs/Odometry`（`/odom`）を送る（`odom.py`）。Wi-Fiが切れてつなぎ直しても、位置が続く。車輪の角度と速さも `/joint_states` で送る（ROS 2のjoint_state_broadcasterと同じ形）。smabo-webの車輪の表示と、smabo-rosの `odom_source:=ros` が使う。IMUやGPSとの融合は、`/odom` を受け取る側（例：robot_localization）で行う。
- **サーバーの名前を探す**: サーバーの名前（`smabo-app.local`）は別スレッドで探す。 スマホが見つからないときは1回に約12秒かかりますが、その間もREST APIなどほかのタスクは止まらない。

## 動いているタスク

起動後にasyncio上で動作するタスクの一覧です。サブシステムのタスクは `Robot._tasks` で名前管理され、
モード変更や設定変更のときに個別にキャンセル・再生成されます（@fig-f64）。

![servosでservo_follower・servo_persist・random_*・joint_statesのタスクが動く。dc_driveでdrive_wd、encoder_driveでdrive_wdとodom、lidarでscanが動く](/images/design/mcu-tasks.drawio.svg)

: サブシステムごとのタスク {#fig-f64}

@tbl-m93に、動いているタスクをまとめます。

| タスク名 | コルーチン | 役割 | 起動条件 |
|---|---|---|---|
| `servo_follower` | `JointGroup.run()` | サーボ角度の速度制限追従・軌道キュー処理（20 ms周期） | `modes.servos = true` |
| `servo_persist` | `Robot._persist_angles_task()` | 関節角を2秒ごとに `last_angle` として保存（0.5° 以上動いたときだけ） | `modes.servos = true` |
| `random_<name>` | `RandomMotion.run_group(name)` | グループ単位のランダムタイマー（グループ数分起動） | `modes.servos = true` |
| `joint_states` | `Robot._joint_states_task()` | `/joint_states` 送信（MoveIt2連携用） | `modes.servos = true` |
| `drive_wd` | `WheelDrive.watchdog_task()` | cmd_velのタイムアウト監視（100 ms周期） | `dc_drive` or `encoder_drive` |
| `odom` | `WheelPublisher.run()` | エンコーダー読み取り・速度制御への入力・積分した `/odom` と車輪の `/joint_states` の送信 | `modes.encoder_drive = true` |
| `scan` | `Ld06.run()` | LiDARのUART読み取り・1回転ごとの `/scan` 送信 | `modes.lidar = true` |
| `range_<name>` | `RangeSensor.run()` | センサーの読み取りと `/range`（距離）か `/sensor_values`（ほかの値）の送信（センサーの数だけ） | 設定の `sensors` にあり、`enabled` が `false` でない |
| `battery_<name>` | `Battery.run()` | 電池の電圧の読み取りと `/battery_state` 送信（既定0.2 Hz、電池の数だけ） | 設定の `batteries` にあり、`enabled` が `false` でない |

: 動いているタスク {#tbl-m93}

サブシステムとは別に、`main.py` が次のタスクを常時動かします（@tbl-f9）。

| コルーチン | 役割 |
|---|---|
| `WSClient.run()` | サーバーへの接続と再接続（送信用の `_send_loop` も接続ごとに動く） |
| `ConfigHTTPServer.run()` | 設定のREST API（`http.port`、既定80） |
| `Config.autosave_task()` | 変更された設定のデバウンス保存（2秒） |
| `wifi_manager.keepalive_task()` | Wi-Fi再接続監視 |
| `improv`（BLE） | 起動時にWi-Fiにつながらなかったときだけ、BluetoothでWi-Fi設定を受け付ける |

: いつも動くコルーチン {#tbl-f9}

> `random_<name>` のタスク名はグループ名から自動生成されます（例: `random_neck`, `random_hands`）。
> グループを追加・削除すると `servos` サブシステムが再起動され、新しいグループ数に合わせてタスクが再生成されます。

## クラス図

@fig-h15に、クラス図を示します。

<pre class="mermaid">
classDiagram
    direction TB

    class Config {
        +data : dict
        +get(path, default) any
        +update(partial)
        +save_now()
        +mark_dirty()
        +autosave_task() async
    }

    class WSClient {
        +host : str
        +port : int
        +on_message : callable
        +on_connect : callable
        +run() async
        +restart()
        +broadcast(text, key, must)
        -_send_loop() async
        -_read_loop() async
    }

    class ServerLink {
        +ws : WSClient
        +handshake(config)
        +publish(topic, msg, must)
        +notice(message)
        +send_config(config)
        +check_server_info(msg) str
        +parse(text)$ tuple
    }

    class ConfigHTTPServer {
        +robot : Robot
        +run() async
        -_route(method, path, body) async
    }

    class Robot {
        +cfg : Config
        +servos : Servos
        +ws  : WSClient
        +link : ServerLink
        +servo_group   : JointGroup
        +random_motion : RandomMotion
        +drive     : WheelDrive
        +encoders  : tuple
        +wheel_pub : WheelPublisher
        +lidar     : Ld06
        -_drive_mode : str
        +start()
        +on_server_connect()
        +on_message(client, text)
        +config_json() dict
        +status_json() dict
        +set_config(patch)
        +set_mode(partial)
        +apply_modes(modes)
        +publish(topic, msg)
        -_on_set_config(config_dict)
        -_reload_subsystems(changed_keys)
        -_on_publish(topic, msg)
        -_joint_states_task() async
        -_persist_angles_task() async
        -_reboot_after(ms, reasons) async
    }

    class Servos {
        +write(spec, angle)
        +off(spec)
        +alive() bool
    }

    class PCA9685 {
        +set_freq(freq)
        +set_us(channel, us)
        +off(channel)
        +alive() bool
    }

    class JointGroup {
        +joints : dict
        -_traj_queue : list
        +set_angle_deg(name, angle)
        +load_trajectory(names, points)
        +final_angles(names, points) dict
        +inject_current_for_disable(patch)
        +get_state() dict
        +run(dt) async
    }

    class RandomMotion {
        +run_group(group_name) async
    }

    class WheelDrive {
        +closed_loop : bool
        +kin : Kinematics
        +wheels : list~_Motor~
        +set_closed_loop(on)
        +set_cmd_vel(linear_x, angular_z)
        +update_speed(*speeds, dt)
        +stop()
        +watchdog_task() async
        -_full_duty_speed() float
    }

    class Kinematics {
        +WHEELS : tuple
        +wheels(vx, wz) tuple
        +body(speeds) tuple
        +full_speed() float
    }

    class _Motor {
        +drive(value, start_duty, kick_ms, brake)
        +stop(brake)
    }

    class Motors {
        +left
        +right
    }

    class Encoder {
        +moved : bool
        +read_and_reset() int
    }

    class WheelPublisher {
        +run(publish) async
    }

    class Ld06 {
        +protocol : str
        +run(publish) async
        +alive() bool
        +deinit()
    }

    Robot --&gt; Config         : 参照
    Robot --&gt; ServerLink     : 送信
    ServerLink --&gt; WSClient  : フレーム送信
    ConfigHTTPServer --&gt; Robot : set_config / set_mode / status_json
    Robot --&gt; Servos         : 参照
    Robot "1" *-- "0..1" JointGroup   : servo_group
    Robot "1" *-- "0..1" RandomMotion
    Robot "1" *-- "0..1" WheelDrive
    Robot "1" *-- "0..1" WheelPublisher
    Robot "1" *-- "0..1" Ld06
    JointGroup   --&gt; Servos     : 角度を書く
    Servos       --&gt; PCA9685    : PWM出力
    RandomMotion --&gt; JointGroup : 角度指令
    RandomMotion --&gt; Config     : 参照（毎ループ読み直し）
    WheelDrive "1" *-- "1" Kinematics : dc.drive（diff）
    WheelDrive "1" *-- "2" _Motor : WHEELS（left / right）
    _Motor --&gt; Motors : 左右それぞれのdrive(duty) / stop(brake)
    WheelPublisher --&gt; Encoder : カウント読み取り
    WheelPublisher --&gt; WheelDrive   : update_speed（実測速度）
    WheelDrive --&gt; Config        : 参照（毎回読み直し）
</pre>

: クラス図 {#fig-h15}

## 続き

続きのページは、次のとおりです。

- [マイコンの動き](/ja/architecture/design/mcu-flows/): 起動・走行・サーボなどのシーケンス図
- [マイコンの通信](/ja/architecture/design/mcu-protocol/): トピックとREST API
- [マイコンの設定](/ja/architecture/design/mcu-config/): 項目と、変えたときの反映
- [マイコンのハードウェア](/ja/architecture/design/mcu-hardware/): ピンと配線
