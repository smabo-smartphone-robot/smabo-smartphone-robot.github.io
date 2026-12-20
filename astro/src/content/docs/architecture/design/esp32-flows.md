---
title: "ESP32 の動き"
description: "起動・走行・サーボ・センサーの、ESP32 の中での流れです。"
---

<div class="points">

**要点**

- 起動すると、Wi-Fi → サーバー → 各機能の順に始まる。
- 走行の指令が 0.5 秒（`dc.cmd_timeout`）途絶えると、自分で車輪を止める。
- ピンの変更だけは、保存してから再起動する。

</div>

## 図の見方

以降の図で `WSClient` は ESP32 内の WebSocket クライアント層（`ws_client.py`）、
`HTTP` は設定の REST API（`http_server.py`）です。
ESP32 と外部（smabo-web / smabo-ros 等）の WebSocket 通信はすべてサーバー（smabo-app）を経由します。
図中で外部アクターから `WSClient` への矢印は、実際にはサーバーによって中継されたものです。
同じく smabo-web から `HTTP` への矢印は、サーバーの `/devices/esp32/…` が中継したものです。

**送信元 prefix 規約**: ESP32 が物理的に送出するトピックは `/esp32/wheel_vels`・`/esp32/joint_states` などで、
サーバーが prefix を剥がしてから配信します。ESP32 が受信する `/cmd_vel`・`/joint_trajectory` は、
smabo-web が送った `/web/cmd_vel`・`/web/joint_trajectory` からサーバーが prefix を剥がしたものです。
図中の `/cmd_vel` 等は**剥がされた後の canonical 名**で表記しています。

## 起動と接続

### 起動シーケンス

<pre class="mermaid">
sequenceDiagram
    participant main
    participant Config
    participant WiFi as wifi_manager
    participant PCA as Servos（I2C / PCA9685）
    participant WSClient
    participant Robot
    participant HTTP as ConfigHTTPServer

    main-&gt;&gt;Config: Config()
    Config-&gt;&gt;Config: _load() — config.json を読み DEFAULTS とマージ
    main-&gt;&gt;WiFi: connect(cfg)
    WiFi--&gt;&gt;main: WLAN オブジェクト
    main-&gt;&gt;PCA: Servos(cfg)（未接続ならサーボ機能なし）
    main-&gt;&gt;WSClient: WSClient(server.host, server.port, "/", on_message, on_connect)
    main-&gt;&gt;Robot: Robot(cfg, servos, ws)
    main-&gt;&gt;main: improv.start()（Wi-Fi 未接続のときだけ BLE で設定を受け付ける）
    main-&gt;&gt;WSClient: create_task(ws.run())  ← サーバーへ接続（自動再接続）
    main-&gt;&gt;HTTP: create_task(ConfigHTTPServer(robot, http.port).run())
    main-&gt;&gt;Robot: robot.start()
    Robot-&gt;&gt;Robot: apply_modes(cfg.modes)
    main-&gt;&gt;main: create_task: announce_config_url / autosave / wifi keepalive
    Note over main: イベントループ開始 (sleep forever)
</pre>

### サーバーへの接続（ハンドシェイク）

ESP32 はクライアントとしてサーバー（smabo-app）へ接続しに行きます。接続が切れたら 3 秒後に再接続します。

<pre class="mermaid">
sequenceDiagram
    participant WSClient as ESP32 (WSClient)
    participant BL as ServerLink / Robot
    participant Srv as サーバー（smabo-app）

    loop run()
        WSClient-&gt;&gt;Srv: TCP connect → HTTP GET / (Upgrade: websocket)
        Srv--&gt;&gt;WSClient: HTTP 101 Switching Protocols
        WSClient-&gt;&gt;BL: on_connect()
        BL-&gt;&gt;Srv: advertise（/esp32/wheel_vels …）・subscribe（/cmd_vel …）
        BL-&gt;&gt;Srv: publish /esp32/config・/esp32/config_url・/esp32/hello
        Srv--&gt;&gt;BL: /server/info（プロトコル番号が違えば notice で smabo-web に警告）
        Note over WSClient,Srv: 以降 RFC 6455 フレームで双方向通信（client→server フレームはマスク必須）
    end
</pre>

> 送信は 1 本のキューを 1 つの送信タスクが書き出します。回線が遅いときは、待ちが 6144 バイトを超えた
> 新しいフレームを捨てます。`/scan` は「最新だけ」で、まだ送られていない古い `/scan` は新しいものに置き換わります。

## 走る

### 走行制御 (cmd_vel)

<pre class="mermaid">
sequenceDiagram
    participant Client
    participant WSClient
    participant Robot
    participant DiffDrive

    Client-&gt;&gt;WSClient: {"op":"publish","topic":"/cmd_vel",&lt;br/&gt;"msg":{"linear":{"x":0.2},"angular":{"z":0.3}}}
    WSClient-&gt;&gt;Robot: on_message(client, text)
    Robot-&gt;&gt;Robot: _on_publish("/cmd_vel", msg)
    Robot-&gt;&gt;DiffDrive: set_cmd_vel(0.2, 0.3)
    DiffDrive-&gt;&gt;DiffDrive: 差動運動学 v_l = v − ω·sep/2、v_r = v + ω·sep/2
    alt 速度制御（encoder_drive かつ dc.speed_control）
        DiffDrive-&gt;&gt;DiffDrive: 目標の車輪速度を更新（止まっていた車輪・逆転する車輪はすぐ動かし始める）
    else 開ループ（dc_drive）
        DiffDrive-&gt;&gt;DiffDrive: v_l / v_r を _full_duty_speed() で duty に正規化（min_duty・start_duty を適用）
        DiffDrive-&gt;&gt;DiffDrive: left.drive(duty_l)、right.drive(duty_r)
    end
    Note over DiffDrive: _last_cmd_ms を更新

    loop 100 ms ごと (watchdog_task)
        DiffDrive-&gt;&gt;DiffDrive: 最後の cmd_vel から cmd_timeout 経過?
        alt タイムアウト
            DiffDrive-&gt;&gt;DiffDrive: stop()（dc.brake ならショートブレーキ）
        end
    end
</pre>

> `_full_duty_speed()` は duty 1.0 に対応する車輪速度（`max_linear + max_angular × wheel_separation / 2`）です。
> 開ループの duty 変換と、速度制御のフィードフォワードの両方がこの値を使います。
> 速度制御の 1 ステップは[車輪の速度制御](#ホイール速度送信ループwheel_velsと車輪の速度制御)を参照してください。

### ホイール速度送信ループ（/wheel_vels）と車輪の速度制御

ESP32 はエンコーダのホイール速度を送るだけで、x/y/θ への積分はサーバー（smabo-app）が行います。
同じ実測値で、`encoder_drive` のときは車輪の速度制御（PI）も回します。

<pre class="mermaid">
sequenceDiagram
    participant Encoder
    participant WheelPublisher
    participant DiffDrive
    participant Robot
    participant Brain as サーバー

    loop 1/publish_rate 秒ごと (デフォルト 20 Hz)
        WheelPublisher-&gt;&gt;Encoder: enc_left.read_and_reset()
        WheelPublisher-&gt;&gt;Encoder: enc_right.read_and_reset()
        WheelPublisher-&gt;&gt;WheelPublisher: count → 距離 → 速度 (m/s)、実 dt を計測
        WheelPublisher-&gt;&gt;DiffDrive: update_speed(v_l, v_r, dt)
        DiffDrive-&gt;&gt;DiffDrive: 車輪ごとに duty = ff·目標 + kp·誤差 + I（I += ki·誤差·dt）
        WheelPublisher-&gt;&gt;Robot: publish("/wheel_vels", {left, right, dt})
        Robot-&gt;&gt;Brain: {"op":"publish","topic":"/esp32/wheel_vels","msg":{...}}
        Brain-&gt;&gt;Brain: /esp32 を剥がす → 積分 → /odom を生成・配信（/wheel_vels も web へ）
    end
</pre>

**車輪の速度制御（`encoder_drive` かつ `dc.speed_control`）**

| 項目 | 内容 |
|---|---|
| フィードフォワード | `ff = 1 / _full_duty_speed()`（開ループと同じ対応）。積分は摩擦と電池電圧の分だけを補う |
| 積分の上限 | `dc.speed_i_max`。エンコーダが壊れても車輪が全開にならない |
| 積分の下限 | フィードフォワードを打ち消すほどには貯めない（逆向きに貯めて動き出しが遅れるのを防ぐ） |
| 出力の下限 | 目標と逆向きには回さず、0 にもしない（最小 0.01）。ブレーキとキックの繰り返しを防ぐ |
| 動き出し | 止まっていた車輪・逆転する車輪は、次の実測を待たずにフィードフォワード＋前回学んだ摩擦分の duty で回し始める |
| 停止 | 目標がほぼ 0（1e-4 m/s 未満）の車輪はブレーキ。そのときの積分値を摩擦として覚えておく |
| 使わないもの | 速度制御中は `min_duty`・`start_duty`・キックは使わない |
| 左右差の補正（`dc.trim`） | 直進で左右に寄るのを補正する。速度制御中は実測の左右の速度に掛ける（`v_l × (1 + trim)`、`v_r × (1 − trim)`）。左が速く測られると制御は左を遅くするので、右に寄るなら正。開ループでは duty に掛ける（`v_l × (1 − trim)`、`v_r × (1 + trim)`） |

<pre class="mermaid">
flowchart LR
    cmd["/cmd_vel"] --&gt; tgt["目標の車輪速度&lt;br/&gt;v_l*, v_r*"]
    tgt --&gt; pi["PI 制御&lt;br/&gt;duty = ff·目標 + kp·誤差 + I"]
    pi --&gt; mot["TB6612FNG → モータ"]
    mot --&gt; enc["エンコーダ"]
    enc --&gt; meas["実測 v_l, v_r"]
    meas --&gt; trim["trim を掛ける&lt;br/&gt;v_l(1+trim), v_r(1−trim)"]
    trim --&gt;|"誤差 = 目標 − 実測"| pi
    meas --&gt;|"/wheel_vels"| srv["サーバー → /odom"]
</pre>

### ナビゲーション連携（Nav2 + cmd_vel / odom）

ESP32 はホイール速度（`/wheel_vels`）と LiDAR（`/scan`）を送り、サーバー（smabo-app）と `hub_bridge` を通って smabo-ros に届きます。`/wheel_vels` を積分して `nav_msgs/Odometry`（`/odom`）を作るのはサーバーです
（covariance と frame 名も、サーバーが ESP32 の `/config` から付与します）。smabo-ros の `odom_node` は、その `/odom` の時刻を
ROS の時刻に付け直し、`/odom` と `odom → base_link` の tf を出します。

<pre class="mermaid">
sequenceDiagram
    participant Web as smabo-ros の操作画面（Navigation タブ）
    participant ROS as smabo-ros（hub_bridge・rosbridge + Nav2）
    participant ESP32

    Web-&gt;&gt;ROS: 目標位置（rosbridge に直接）
    Note over ROS: Nav2 がパス計画・速度計算

    loop Nav2 制御ループ
        ESP32-&gt;&gt;ROS: publish /esp32/wheel_vels {left,right,dt}・/esp32/scan（サーバー経由。/odom はサーバーが積分）
        ROS-&gt;&gt;ROS: odom_node が /odom の時刻を ROS の時刻に → /odom・tf（odom → base_link）
        Note over ROS: /odom・/scan で自己位置を更新（AMCL / SLAM）
        ROS-&gt;&gt;ESP32: /cmd_vel（Nav2 の速度指令）
        Note over ESP32: DiffDrive.set_cmd_vel() → 速度制御で車輪を回す
    end
</pre>

## サーボを動かす

### サーボ手動制御 — 単一点 (JointTrajectory 1 点)

<pre class="mermaid">
sequenceDiagram
    participant Client
    participant WSClient
    participant Robot
    participant JointGroup as servo_group

    Client-&gt;&gt;WSClient: {"op":"publish","topic":"/joint_trajectory",&lt;br/&gt;"msg":{"joint_names":["head_pan","arm_joint_1"],&lt;br/&gt;"points":[{"positions":[0.5,-0.2],"time_from_start":{"sec":0}}]}}
    WSClient-&gt;&gt;Robot: on_message()
    Robot-&gt;&gt;Robot: _on_publish("/joint_trajectory", msg)
    Robot-&gt;&gt;JointGroup: load_trajectory(names, points)
    JointGroup-&gt;&gt;JointGroup: deadline = ticks_ms() + 0ms
    JointGroup-&gt;&gt;JointGroup: _traj_queue = [(deadline, {head_pan:28.6°, arm_joint_1:-11.5°})]
    Robot-&gt;&gt;Robot: 最終角度を last_angle として保存（電源断に備える）

    loop 20 ms ごと (servo_follower タスク)
        JointGroup-&gt;&gt;JointGroup: deadline 到達 → _target 更新
        JointGroup-&gt;&gt;JointGroup: max_speed 制限で _current を _target に近づける
        JointGroup-&gt;&gt;Servos: write(spec, angle)
    end
</pre>

### サーボ軌道制御 — 複数点 (MoveIt2 / time-parameterised)

<pre class="mermaid">
sequenceDiagram
    participant ROS as smabo-ros（MoveIt2。サーバー経由）
    participant WSClient
    participant Robot
    participant JointGroup as servo_group

    ROS-&gt;&gt;WSClient: {"op":"publish","topic":"/joint_trajectory",&lt;br/&gt;"msg":{"joint_names":["arm_joint_1","arm_joint_2"],&lt;br/&gt;"points":[&lt;br/&gt;{"positions":[0.0,0.0],"time_from_start":{"sec":0}},&lt;br/&gt;{"positions":[0.5,0.3],"time_from_start":{"sec":1}},&lt;br/&gt;{"positions":[1.0,0.6],"time_from_start":{"sec":2}}&lt;br/&gt;]}}
    WSClient-&gt;&gt;Robot: on_message()
    Robot-&gt;&gt;Robot: _on_publish("/joint_trajectory", msg)
    Note over Robot: points が複数 → load_trajectory（時系列）
    Robot-&gt;&gt;JointGroup: load_trajectory(names, points)
    JointGroup-&gt;&gt;JointGroup: start_ms = ticks_ms()
    JointGroup-&gt;&gt;JointGroup: _traj_queue = [(0ms,…),(1000ms,…),(2000ms,…)]

    loop 20 ms ごと (servo_follower タスク)
        JointGroup-&gt;&gt;JointGroup: ticks_diff(now, deadline) &gt;= 0 ?
        alt 次のポイントの時刻に到達
            JointGroup-&gt;&gt;JointGroup: _target を該当ポイントの角度に更新
        end
        JointGroup-&gt;&gt;JointGroup: max_speed 制限で _current を _target に追従
        JointGroup-&gt;&gt;Servos: write(spec, angle)
    end
</pre>

> `time_from_start` は `load_trajectory()` 呼び出し時刻からの相対時間です。
> 各ポイントへの移動は `max_speed` (deg/s) の上限内でなめらかに追従します。
> smabo-ros では `servo_trajectory_bridge` が MoveIt2 の軌道をこの形で送り、`/joint_states` で目標に着いたことを確かめてから成功を返します。

### ランダム動作（グループ独立タイマー）

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web 設定画面
    participant HTTP
    participant Robot
    participant RM as RandomMotion
    participant JG as servo_group (JointGroup)

    Client-&gt;&gt;HTTP: POST /config {"servos":{"behavior":"random","random_groups":[…]}}
    HTTP-&gt;&gt;Robot: set_config(patch)
    Note over Robot: servos の変更 → servos サブシステムを再起動し、グループごとのタスクを起動

    par neck グループ (independent timer)
        loop random interval [1.0, 3.0] s
            RM-&gt;&gt;RM: cfg から neck グループ設定を読む
            RM-&gt;&gt;JG: set_angle_deg("head_pan",  ドリフト or サッカード)
            RM-&gt;&gt;RM: sleep( random(1.0, 3.0) )
        end
    and hands グループ (independent timer)
        loop random interval [2.0, 5.0] s
            RM-&gt;&gt;RM: cfg から hands グループ設定を読む
            RM-&gt;&gt;JG: set_angle_deg("left_hand",  ドリフト or サッカード)
            RM-&gt;&gt;JG: set_angle_deg("right_hand", ドリフト or サッカード)
            RM-&gt;&gt;RM: sleep( random(2.0, 5.0) )
        end
    end
</pre>

> グループ内のサーボは**同じ瞬間**に動き出しますが、目標角度はそれぞれ独立に決まります。
> グループ間のタイマーは完全に独立しており、自然にずれていきます。
> 動きは、ふだんは中立角へ引き戻しながらの小さなゆらぎ（ドリフト）で、ときどき大きく素早い注視（サッカード）が入ります。

### /joint_states 送信ループ

<pre class="mermaid">
sequenceDiagram
    participant JointGroup as servo_group
    participant Robot
    participant Brain as サーバー

    loop 1/joint_states_rate 秒ごと (デフォルト 20 Hz)
        Robot-&gt;&gt;JointGroup: get_state()
        JointGroup--&gt;&gt;Robot: {"left_hand": 0.0, "right_hand": 0.0, "head_pan": 0.5, ...}（rad）
        Robot-&gt;&gt;Brain: {"op":"publish","topic":"/esp32/joint_states",&lt;br/&gt;"msg":{"name":[...],"position":[...],...}}
        Note over Robot,Brain: サーバーが /esp32 を剥がし /joint_states として配信
    end
</pre>

> `servos.joint_states_rate = 0` で無効化できます。`modes.servos = false` のときは送信しません。
> stamp は ESP32 の起動からの時間です。smabo-ros は ROS の時刻に換算して付け直します（`hub_bridge` の `clock_sync.py`）。

## センサー

### LiDAR（/scan）

<pre class="mermaid">
sequenceDiagram
    participant LiDAR as LD06 / LD19
    participant Ld06
    participant Robot
    participant Brain as サーバー

    loop scan タスク
        LiDAR-&gt;&gt;Ld06: UART（既定 230400 bps、LiDAR の TX → ESP32 の RX）
        Ld06-&gt;&gt;Ld06: パケットを CRC / チェックサムで確認（LD06 形式か YDLIDAR 形式かを自動判別）
        Ld06-&gt;&gt;Ld06: 点を lidar.bins 個の角度ビンに振り分け（mm、0 = 反射なし）
        alt 1 回転分そろった（生の角度が 0° を越えた）
            Ld06-&gt;&gt;Ld06: ranges を測った順（生の角度 0° から）に並べ、stamp = 1 周の始まり
            Ld06-&gt;&gt;Robot: publish("/scan", 組み立て済み JSON)
            Robot-&gt;&gt;Brain: {"op":"publish","topic":"/esp32/scan",…}（送信キューでは最新だけ）
        end
    end
</pre>

> ESP32 のメモリは少ないので、`/scan` は dict を作らずに JSON の文字列を直接組み立てて送ります。
> パケット処理は `fastpath.py` の native 版を使います（1 秒あたり約 4000 点）。
>
> `ranges[i]` は生の角度 i° の距離で、i の順に測っています（`stamp + i × time_increment`）。時計回りの LiDAR では
> `angle_increment` を負にしてロボットの角度（反時計回りが正）に合わせます。SLAM はこの時刻で回転中のスキャンの
> ねじれを補正します（[LiDAR スキャンの時刻](/architecture/design/smabo-ros-tuning/#lidar-スキャンの時刻と回転中の歪み補正)）。

<pre class="mermaid">
flowchart LR
    subgraph rev["1 周（scan_time ≈ 0.1 秒）"]
        r0["ranges[0]&lt;br/&gt;生 0°・t = stamp"] --&gt; r1["ranges[1]&lt;br/&gt;生 1°・+Δt"] --&gt; rd["…"] --&gt; r359["ranges[359]&lt;br/&gt;生 359°・+359Δt"]
    end
    r0 -.-&gt; a0["ロボットの角度&lt;br/&gt;angle_min = angle_offset"]
    r1 -.-&gt; a1["angle_min + angle_increment&lt;br/&gt;（時計回りなら −1°）"]
</pre>

## 設定とモード

### 設定の読み出し

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web 設定画面
    participant HTTP
    participant Robot
    participant Config

    Client-&gt;&gt;HTTP: GET /config
    HTTP-&gt;&gt;Robot: config_json()
    Robot-&gt;&gt;Config: cfg.data (全設定 dict)
    Robot-&gt;&gt;Robot: wifi.password を "****" に
    HTTP--&gt;&gt;Client: 200 {...全設定...}
</pre>

> smabo-web は、ESP32 が送る `/config`（設定が変わったとき）を見て、この `GET /config` で読み直します。

### 設定変更（サブシステム再起動）

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web 設定画面
    participant HTTP
    participant Robot
    participant Config

    Client-&gt;&gt;HTTP: POST /config {"servos":{"joints":{"head_pan":{"max_angle":80}}}}
    HTTP-&gt;&gt;Robot: set_config(patch)
    Robot-&gt;&gt;Robot: _on_set_config(patch)
    Robot-&gt;&gt;Robot: _reboot_reasons() → [] (ピン変更なし)
    Robot-&gt;&gt;Config: update({"servos":...}) → save_now()（すぐ config.json へ）
    Robot-&gt;&gt;Robot: _reload_subsystems(["servos"])
    Robot-&gt;&gt;Robot: _teardown_servos()  ← タスクキャンセル・インスタンス解放
    Robot-&gt;&gt;Robot: enable_servos(True) ← 新設定で JointGroup + RandomMotion 再生成（last_angle から復帰）
    Robot-&gt;&gt;Robot: sync_config_to_server() → publish /esp32/config
    HTTP--&gt;&gt;Client: 200 {"ok": true}
</pre>

### 設定変更（ハード設定 — ピン変更 → 強制再起動）

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web 設定画面
    participant HTTP
    participant Robot
    participant Config
    participant MCU as machine.reset()

    Client-&gt;&gt;HTTP: POST /config {"dc":{"pins":{"pwma":18}}}
    HTTP-&gt;&gt;Robot: set_config(patch)
    Robot-&gt;&gt;Robot: _on_set_config(patch)
    Robot-&gt;&gt;Robot: _reboot_reasons() → ["dc.pins"]
    Robot-&gt;&gt;Config: update({"dc":...}) → save_now()（再起動前に必ず保存）
    Robot-&gt;&gt;Robot: create_task(_reboot_after(500ms, reasons))
    HTTP--&gt;&gt;Client: 200 {"ok": true}
    Robot--&gt;&gt;Client: {"op":"notice","message":"Rebooting to apply pin/hw changes: dc.pins"}（サーバー経由）
    Note over Client: UI に「再起動中...」を表示し再接続を待つ
    Robot-&gt;&gt;MCU: (500 ms 後) machine.reset()
    MCU-&gt;&gt;MCU: 新しいピン設定で起動
</pre>

### モード切り替え

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web
    participant HTTP
    participant Robot
    participant Config

    Client-&gt;&gt;HTTP: POST /mode {"encoder_drive":true,"dc_drive":false}
    HTTP-&gt;&gt;Robot: set_mode(partial)
    Robot-&gt;&gt;Robot: apply_modes(merged_modes)
    Note over Robot: encoder_drive と dc_drive の排他チェック（encoder_drive が優先）
    Robot-&gt;&gt;Robot: enable_servos(true)  ← 動いていればそのまま
    Robot-&gt;&gt;Robot: enable_lidar(false)  ← 同上
    Note over Robot: 駆動モード（encoder / dc / なし）が _drive_mode から変わったときだけ駆動系を作り直す
    alt 駆動モードが変わった
        Robot-&gt;&gt;Robot: disable_drive()  ← 既存タスクをキャンセル・モーター停止
        Robot-&gt;&gt;Robot: enable_drive(with_encoder=true)（速度制御を有効化）
        Robot-&gt;&gt;Robot: _drive_mode = "encoder"
    else 変わらない（サーボや LiDAR だけの切り替え）
        Note over Robot: 駆動系はそのまま（走行中でも止まらない）
    end
    Robot-&gt;&gt;Config: update({"modes": ...})  ← 永続化
    Robot-&gt;&gt;Robot: sync_config_to_server() → publish /esp32/config
    HTTP--&gt;&gt;Client: 200 {"ok": true}
</pre>
