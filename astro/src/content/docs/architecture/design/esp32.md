---
title: "ESP32 の構成"
description: "ESP32 で動くプログラム（smabo-esp32）の、ファイル・タスク・クラスの作りです。"
---

<div class="points">

**要点**

- ピンや I2C をさわるのはドライバーだけ。部品を変えても、ほかは変えなくてよい。
- 機能ごとに別のタスクで動き、1 つずつ止めたり作り直したりできる。
- 既定値は `config.py` の `DEFAULTS` の 1 か所だけ。

</div>

## 役割

ESP32 上の MicroPython ファームウェア。サーボ（PCA9685）・DC モータ（TB6612FNG）・エンコーダ・
LiDAR（LD06 / LD19）を制御 / 取得します。smabo-app のサーバーに WebSocket でつなぎ（`ws://<スマホ>:9090`）、
設定とモードは自身の REST API（`:80`）で受けます。

ESP32 は smabo-app のサーバーへ WebSocket **クライアント**として接続し
（`ws://<server-host>:<port>`、既定 `smabo-app.local:9090`）、アクチュエータ制御とセンサ取得を担います。
制御指令は smabo-web → サーバー経由で届き、ホイール速度・関節角・LiDAR はサーバーへ送ります。
設定とモードは、ESP32 自身の REST API（`:80`）で受けます。

## モジュール

```
smabo-esp32/
├── main.py              # 起動エントリ・asyncio イベントループ
├── config.py            # 永続設定（RAM + config.json）・DEFAULTS
├── wifi_manager.py      # Wi-Fi 接続・自動再接続
├── improv.py            # Bluetooth LE での Wi-Fi 設定（Improv Wi-Fi）。Wi-Fi につながらないときだけ
├── ws_client.py         # RFC 6455 WebSocket クライアント（サーバーへ接続・自動再接続・送信キュー）
├── server_link.py       # サーバーとのメッセージ（ハンドシェイク・publish・notice・/server/info の確認）
├── robot_info.py        # 設定 → 関節・走行・距離センサーの共通の情報（/joint_info など）
├── protocol_gen.py      # トピック表とプロトコル番号（smabo-protocol の gen.py が生成。手で編集しない）
├── http_server.py       # 設定とモードの REST API（GET/POST /config、POST /mode、GET /status）
├── robot.py             # オーケストレータ（サブシステムとモードの管理・受信の振り分け）
├── servo_controller.py  # JointGroup（全サーボ共通。軌道・速さの上限・角度の範囲）
├── drivers.py           # 設定に書いた名前の部品のドライバーを読み込む
├── servo_bank.py        # 使うサーボのドライバーをまとめる（関節ごとに別のドライバーも使える）
├── servo_pca9685.py     # サーボのドライバー: 角度 → PCA9685 のパルス
├── pca9685.py           # PCA9685 のチップの制御（I2C）
├── random_motion.py     # グループ単位のランダム動作（タイミンググループ管理）
├── dc_motors.py         # 差動駆動（cmd_vel・車輪の速度制御・デッドマン停止）
├── motor_tb6612.py      # モーターのドライバー: デューティ → TB6612FNG のピン
├── encoder_irq.py       # エンコーダのドライバー: GPIO 割り込みによるカウント
├── wheel_publisher.py   # エンコーダ → ホイール速度（/wheel_vels）送信と速度制御への入力
├── lidar_ld06.py        # LD06 / LD19（LD06 形式・YDLIDAR 形式）→ /scan
├── sensors.py           # 自分で足した距離センサー → /range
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

モジュールのつながり（矢印は「呼び出す・使う」）:

<pre class="mermaid">
flowchart TB
    main["main.py"] --&gt; wifi["wifi_manager"]
    main --&gt; improv["improv（BLE）"]
    main --&gt; ws["ws_client"]
    main --&gt; http["http_server"]
    main --&gt; robot["robot"]
    main --&gt; cfg["config"]
    main --&gt; sbank["servo_bank"]
    ws --&gt; bl["server_link"]
    bl --&gt; pg["protocol_gen"]
    bl --&gt; ri["robot_info"]
    http --&gt; robot
    robot --&gt; sv["servo_controller"]
    robot --&gt; rm["random_motion"]
    robot --&gt; dcm["dc_motors"]
    robot --&gt; wp["wheel_publisher"]
    robot --&gt; li["lidar_ld06"]
    sv --&gt; sbank
    sbank --&gt; sdrv["servo_pca9685"]
    sdrv --&gt; pca["pca9685"]
    dcm --&gt; mdrv["motor_tb6612"]
    wp --&gt; enc["encoder_irq"]
    wp --&gt; dcm
    li --&gt; fp["fastpath"]
    ws --&gt; fp
</pre>

> `fastpath.py` は MicroPython 専用です。呼び出し側は起動時に native 版と Python 版の結果を一度比べ、
> 一致しなければ Python 版を使います（CPython のテストでは常に Python 版）。

## 分担の決まり

- **共通化ポイント**: 首・ハンド・アームを含む全サーボを `servo_group`（`JointGroup` の単一インスタンス）で管理します。 ランダム動作のグループ分けは `RandomMotion` が担い、`JointGroup` 自体はグループを意識しません。
- **部品をさわる所の分担**: ピンや I2C を直接さわるのは、ドライバー（`motor_tb6612.py`・`servo_pca9685.py`・`encoder_irq.py`）だけです。 速度制御・停止・軌道・角度の範囲は `dc_motors.py`・`servo_controller.py` が受け持つので、部品が変わっても同じです。
- **部品を変える**: ドライバーは設定の `dc.driver`・`servos.driver`（関節ごとにも書ける）・`encoder.driver`・`lidar.driver` の名前で選び、 `drivers.py` が `motor_<名前>.py` のようなファイルだけを読み込みます。ひな形は `*_example.py` です。動かないドライバーがあっても、止めるのはその部品だけです。 モーターは片方でも動かなければ両方を止め、速度制御中にエンコーダが読めなくなったら走るのを止めます。
- **角度を読めるサーボ**: ドライバーに `read()` があれば、`/joint_states` に実際の角度を出し、`/joint_info` のその関節に `reads_position: true` を付けます。サーバーは、指令した角度ではなく測った角度として扱います。
- **サーバーとの通信の分担**: `WSClient` は WebSocket の接続・再接続・送信キューだけを持ち、 どのトピックをどの形で送るか（ハンドシェイク、notice）は `ServerLink` が持ちます。 トピック表は smabo-protocol から生成した `protocol_gen.py` を使います。
- **共通の情報**: 関節・走行・距離センサーの情報は、設定から `robot_info.py` が共通の形（rad・m・秒）で作ります。サーバーやほかのプログラムは、ESP32 の設定の形を知りません。
- **オドメトリの分担**: ESP32 はエンコーダから算出したホイール速度（`/wheel_vels`）を送るだけで、 x/y/θ への積分と `nav_msgs/Odometry` の生成はサーバー（smabo-app）側で行います（IMU/GPS と融合できるようにするため）。
- **サーバーの名前を探す**: サーバーの名前（`smabo-app.local`）は別スレッドで探します。 スマホが見つからないときは 1 回に約 12 秒かかりますが、その間も REST API などほかのタスクは止まりません。

## 動いているタスク

起動後に asyncio 上で動作するタスクの一覧です。サブシステムのタスクは `Robot._tasks` で名前管理され、
モード変更や設定変更のときに個別にキャンセル・再生成されます。

<pre class="mermaid">
flowchart LR
    subgraph modes["modes（POST /mode）"]
        ms["servos"]
        md["dc_drive"]
        me["encoder_drive"]
        ml["lidar"]
    end
    ms --&gt; t1["servo_follower・servo_persist&lt;br/&gt;random_*・joint_states"]
    md --&gt; t2["drive_wd"]
    me --&gt; t2
    me --&gt; t3["odom（/wheel_vels・速度制御）"]
    ml --&gt; t4["scan（/scan）"]
</pre>

| タスク名 | コルーチン | 役割 | 起動条件 |
|---|---|---|---|
| `servo_follower` | `JointGroup.run()` | サーボ角度の速度制限追従・軌道キュー処理（20 ms 周期） | `modes.servos = true` |
| `servo_persist` | `Robot._persist_angles_task()` | 関節角を 2 秒ごとに `last_angle` として保存（0.5° 以上動いたときだけ） | `modes.servos = true` |
| `random_<name>` | `RandomMotion.run_group(name)` | グループ単位のランダムタイマー（グループ数分起動） | `modes.servos = true` |
| `joint_states` | `Robot._joint_states_task()` | `/joint_states` 送信（MoveIt2 連携用） | `modes.servos = true` |
| `drive_wd` | `DiffDrive.watchdog_task()` | cmd_vel デッドマン監視（100 ms 周期） | `dc_drive` or `encoder_drive` |
| `odom` | `WheelPublisher.run()` | エンコーダ読み取り・速度制御への入力・`/wheel_vels` 送信 | `modes.encoder_drive = true` |
| `scan` | `Ld06.run()` | LiDAR の UART 読み取り・1 回転ごとの `/scan` 送信 | `modes.lidar = true` |
| `range_<name>` | `RangeSensor.run()` | 距離センサーの読み取りと `/range` 送信（センサーの数だけ） | 設定の `sensors` にあり、`enabled` が `false` でない |

サブシステムとは別に、`main.py` が次のタスクを常時動かします。

| コルーチン | 役割 |
|---|---|
| `WSClient.run()` | サーバーへの接続と再接続（送信用の `_send_loop` も接続ごとに動く） |
| `ConfigHTTPServer.run()` | 設定の REST API（`http.port`、既定 80） |
| `Config.autosave_task()` | 変更された設定のデバウンス保存（2 秒） |
| `wifi_manager.keepalive_task()` | Wi-Fi 再接続監視 |
| `improv`（BLE） | 起動時に Wi-Fi につながらなかったときだけ、Bluetooth で Wi-Fi 設定を受け付ける |

> `random_<name>` のタスク名はグループ名から自動生成されます（例: `random_neck`, `random_hands`）。
> グループを追加・削除すると `servos` サブシステムが再起動され、新しいグループ数に合わせてタスクが再生成されます。

## クラス図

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
        +drive     : DiffDrive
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

    class DiffDrive {
        +closed_loop : bool
        +left  : _Motor
        +right : _Motor
        +set_closed_loop(on)
        +set_cmd_vel(linear_x, angular_z)
        +update_speed(meas_l, meas_r, dt)
        +stop()
        +watchdog_task() async
        -_full_duty_speed() float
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
    Robot "1" *-- "0..1" DiffDrive
    Robot "1" *-- "0..1" WheelPublisher
    Robot "1" *-- "0..1" Ld06
    JointGroup   --&gt; Servos     : 角度を書く
    Servos       --&gt; PCA9685    : PWM 出力
    RandomMotion --&gt; JointGroup : 角度指令
    RandomMotion --&gt; Config     : 参照（毎ループ読み直し）
    DiffDrive "1" *-- "2" _Motor : left / right
    _Motor --&gt; Motors : 左右それぞれの drive(duty) / stop(brake)
    WheelPublisher --&gt; Encoder : カウント読み取り
    WheelPublisher --&gt; DiffDrive   : update_speed（実測速度）
    DiffDrive --&gt; Config        : 参照（毎回読み直し）
</pre>

## 続き

- [ESP32 の動き](/architecture/design/esp32-flows/): 起動・走行・サーボなどのシーケンス図
- [ESP32 の通信](/architecture/design/esp32-protocol/): トピックと REST API
- [ESP32 の設定](/architecture/design/esp32-config/): 項目と、変えたときの反映
- [ESP32 のハードウェア](/architecture/design/esp32-hardware/): ピンと配線
