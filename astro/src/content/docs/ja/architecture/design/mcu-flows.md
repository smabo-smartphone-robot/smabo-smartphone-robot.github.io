---
title: "マイコンの動き"
description: "起動・走行・サーボ・センサーの、マイコンの中での流れです。"
---

<div class="points">

**要旨**

- 起動すると、Wi-Fi → サーバー → 各機能の順に始まる。
- 走行の指令が[`dc.cmd_timeout`](/ja/architecture/design/mcu-config/)の間途絶えると、自分で車輪を止める。
- ピンの変更だけは、保存してから再起動する。

</div>

## 図の見方

以降の図の読み方です。

- `WSClient` はマイコン内のWebSocketクライアント層（`ws_client.py`）、`HTTP` は設定のREST API（`http_server.py`）。
- マイコンと外部（smabo-web / smabo-ros等）のWebSocket通信は、すべてサーバー（smabo-app）を経由する。
  図中で外部アクターから `WSClient` への矢印は、実際にはサーバーが中継したもの。
- smabo-webから `HTTP` への矢印も、サーバーの `/devices/smabo-mcu/…` が中継したもの。

**ロボットの機器**: マイコンは、つないだあとに `/joint_info`・`/mobile_robot_info`・`/sensor_info` を送ります（サーバーでの扱いは[ロボットの機器](/ja/architecture/design/routing/#ロボットの機器)）。
トピック名は送るときと受け取るときで同じで、smabo-webが送った `/cmd_vel` は、マイコンにも `/cmd_vel` で届きます。

## 起動と接続

### 起動シーケンス

@fig-f15に、起動シーケンスを示します。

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
    Config-&gt;&gt;Config: _load() — config.jsonを読みDEFAULTSとマージ
    main-&gt;&gt;WiFi: connect(cfg)
    WiFi--&gt;&gt;main: WLANオブジェクト
    main-&gt;&gt;PCA: Servos(cfg)（未接続ならサーボ機能なし）
    main-&gt;&gt;WSClient: WSClient(server.host, server.port, on_message, on_connect)
    main-&gt;&gt;Robot: Robot(cfg, servos, ws)
    main-&gt;&gt;main: improv.start()（Wi-Fi未接続のときだけBLEで設定を受け付ける）
    main-&gt;&gt;WSClient: create_task(ws.run())  ← サーバーへ接続（自動再接続）
    main-&gt;&gt;HTTP: create_task(ConfigHTTPServer(robot, http.port).run())
    main-&gt;&gt;Robot: robot.start()
    Robot-&gt;&gt;Robot: apply_modes(cfg.modes)
    main-&gt;&gt;main: create_task: autosave / wifi keepalive
    Note over main: イベントループ開始 (sleep forever)
</pre>

: 起動シーケンス {#fig-f15}

### サーバーへの接続（ハンドシェイク）

マイコンはクライアントとしてサーバー（smabo-app）へ接続しに行きます。接続が切れたら3秒後に再接続します（@fig-e20）。

<pre class="mermaid">
sequenceDiagram
    participant WSClient as smabo-mcu (WSClient)
    participant BL as ServerLink / Robot
    participant Srv asサーバー（smabo-app）

    loop run()
        WSClient-&gt;&gt;Srv: TCP connect → HTTP GET / (Upgrade: websocket)
        Srv--&gt;&gt;WSClient: HTTP 101 Switching Protocols
        WSClient-&gt;&gt;BL: on_connect()
        BL-&gt;&gt;Srv: advertise（/odom …）・subscribe（/cmd_vel …）
        BL-&gt;&gt;Srv: publish /hello・/joint_info・/mobile_robot_info・/sensor_info・/config
        Srv--&gt;&gt;BL: /server/info（プロトコル番号が違えばnoticeでsmabo-webに警告）
        Note over WSClient,Srv: 以降RFC 6455フレームで双方向通信（client→serverフレームはマスク必須）
    end
</pre>

: サーバーへの接続（ハンドシェイク）{#fig-e20}

> 送信は 1 本のキューを 1 つの送信タスクが書き出します。回線が遅いときは、待ちが 6144 バイトを超えた
> 新しいフレームを捨てます。ただし、つないだときの知らせ（`/hello`・`/joint_info` など）と `/config` は 1 回しか送らないので、捨てません。`/scan` は「最新だけ」で、まだ送られていない古い `/scan` は新しいものに置き換わります。

## 走る

### 走行制御 (cmd_vel)

@fig-h37に、走行制御 (cmd_vel)を示します。

<pre class="mermaid">
sequenceDiagram
    participant Client
    participant WSClient
    participant Robot
    participant WheelDrive

    Client-&gt;&gt;WSClient: {"op":"publish","topic":"/cmd_vel",&lt;br/&gt;"msg":{"linear":{"x":0.2},"angular":{"z":0.3}}}
    WSClient-&gt;&gt;Robot: on_message(client, text)
    Robot-&gt;&gt;Robot: _on_publish("/cmd_vel", msg)
    Robot-&gt;&gt;WheelDrive: set_cmd_vel(0.2, 0.3)
    WheelDrive-&gt;&gt;WheelDrive: 差動二輪の運動学で、左右の車輪の速さv_l・v_rにする
    alt速度制御（encoder_driveかつdc.speed_control）
        WheelDrive-&gt;&gt;WheelDrive: 目標の車輪速度を更新（止まっていた車輪・逆転する車輪はすぐ動かし始める）
    else開ループ（dc_drive）
        WheelDrive-&gt;&gt;WheelDrive: v_l / v_rをdutyに直す（min_duty・start_dutyを適用）
        WheelDrive-&gt;&gt;WheelDrive: left.drive(duty_l)、right.drive(duty_r)
    end
    Note over WheelDrive: _last_cmd_msを更新

    loop 100 msごと (watchdog_task)
        WheelDrive-&gt;&gt;WheelDrive: 最後のcmd_velからcmd_timeout経過?
        altタイムアウト
            WheelDrive-&gt;&gt;WheelDrive: stop()（dc.brakeならショートブレーキ）
        end
    end
</pre>

: 走行制御 (cmd_vel) {#fig-h37}

> 車輪の速さからdutyへの直し方と、速度制御の1ステップは、[計算のしかた](/ja/architecture/design/algorithms/#車輪の速さとduty)にあります。

### 車輪の状態を送るループと車輪の速度制御

マイコンは、エンコーダーで測った車輪の速さをx/y/θに積分して `/odom` を送り、車輪の角度と速さを `/joint_states` で送ります。
同じ実測値で、`encoder_drive` のときは車輪の速度制御（PI）も回します（@fig-e81）。

<pre class="mermaid">
sequenceDiagram
    participant Encoder
    participant WheelPublisher
    participant WheelDrive
    participant Robot
    participant Server asサーバー

    loop 1/publish_rate秒ごと（デフォルト20 Hz）
        WheelPublisher-&gt;&gt;Encoder: enc_left.read_and_reset()
        WheelPublisher-&gt;&gt;Encoder: enc_right.read_and_reset()
        WheelPublisher-&gt;&gt;WheelPublisher: count → 距離 → 速度 (m/s)、実dtを計測
        WheelPublisher-&gt;&gt;WheelDrive: update_speed(v_l, v_r, dt)
        WheelDrive-&gt;&gt;WheelDrive: 車輪ごとにPI制御でdutyを決める
        WheelPublisher-&gt;&gt;WheelPublisher: 台車の速度を積分 → x・y・θ（odom.py）
        WheelPublisher-&gt;&gt;Robot: publish("/odom", {...})・publish("/joint_states", {name, position, velocity})
        Robot-&gt;&gt;Server: {"op":"publish","topic":"/odom","msg":{...}} と /joint_states
        Server-&gt;&gt;Server: どちらもそのまま配信
    end
</pre>

: 車輪の状態を送るループ {#fig-e81}

車輪の速度制御（`encoder_drive` かつ `dc.speed_control`）は、フィードフォワード付きのPI制御です（[計算のしかた](/ja/architecture/design/algorithms/#車輪の速度制御pi制御)）。

@fig-j55に、車輪の速度制御を示します。

![/cmd_velから目標の車輪速度を求め、PI制御でモーターを回す。エンコーダーで測った速度にtrimを掛けてPI制御に戻し、測った速度は積分して /odomとしてサーバーへも送る](/images/design/wheel-control.drawio.svg)

: 車輪の速度制御 {#fig-j55}

### ナビゲーション連携（Nav2 + cmd_vel / odom）

マイコンのオドメトリー（`/odom`）とLiDAR（`/scan`）は、次の順でsmabo-rosに届きます。

1. マイコンが、自分で積分した `nav_msgs/Odometry`（`/odom`）と `/scan` を送る。covarianceとframe名は、設定の `encoder` から付ける。
2. サーバー（smabo-app）は、それをそのまま配る。
3. `server_bridge` がsmabo-rosに渡す。
4. smabo-rosの `odom_node` が `/odom` の時刻をROSの時刻に付け直し、`/odom` と `odom → base_link` のtfを出す。

@fig-c62に、ナビゲーション連携（Nav2 + cmd_vel / odom）を示します。

<pre class="mermaid">
sequenceDiagram
    participant Web as smabo-rosの操作画面（Navigationタブ）
    participant ROS as smabo-ros（server_bridge・rosbridge + Nav2）
    participant smabo-mcu

    Web-&gt;&gt;ROS: 目標位置（rosbridgeに直接）
    Note over ROS: Nav2がパス計画・速度計算

    loop Nav2制御ループ
        マイコン-&gt;&gt;ROS: publish /odom（マイコンが積分）・/scan（サーバー経由）
        ROS-&gt;&gt;ROS: odom_nodeが /odomの時刻をROSの時刻に → /odom・tf（odom → base_link）
        Note over ROS: /odom・/scanで自己位置を更新（AMCL / SLAM）
        ROS-&gt;&gt;マイコン: /cmd_vel（Nav2の速度指令）
        Note over マイコン: WheelDrive.set_cmd_vel() → 速度制御で車輪を回す
    end
</pre>

: ナビゲーション連携（Nav2 + cmd_vel / odom）{#fig-c62}

## サーボを動かす

### サーボ手動制御 — 単一点 （JointTrajectory 1点）

@fig-h0に、サーボを1点の軌道で動かすときを示します。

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
    Robot-&gt;&gt;Robot: 最終角度をlast_angleとして保存（電源断に備える）

    loop 20 msごと（servo_followerタスク）
        JointGroup-&gt;&gt;JointGroup: deadline到達 → _target更新
        JointGroup-&gt;&gt;JointGroup: max_speed制限で _currentを _targetに近づける
        JointGroup-&gt;&gt;Servos: write(spec, angle)
    end
</pre>

: サーボを1点の軌道で動かすとき {#fig-h0}

### サーボ軌道制御 — 複数点 (MoveIt2 / time-parameterised)

@fig-m41に、サーボを複数点の軌道で動かすとき（MoveIt2）を示します。

<pre class="mermaid">
sequenceDiagram
    participant ROS as smabo-ros（MoveIt2。サーバー経由）
    participant WSClient
    participant Robot
    participant JointGroup as servo_group

    ROS-&gt;&gt;WSClient: {"op":"publish","topic":"/joint_trajectory",&lt;br/&gt;"msg":{"joint_names":["arm_joint_1","arm_joint_2"],&lt;br/&gt;"points":[&lt;br/&gt;{"positions":[0.0,0.0],"time_from_start":{"sec":0}},&lt;br/&gt;{"positions":[0.5,0.3],"time_from_start":{"sec":1}},&lt;br/&gt;{"positions":[1.0,0.6],"time_from_start":{"sec":2}}&lt;br/&gt;]}}
    WSClient-&gt;&gt;Robot: on_message()
    Robot-&gt;&gt;Robot: _on_publish("/joint_trajectory", msg)
    Note over Robot: pointsが複数 → load_trajectory（時系列）
    Robot-&gt;&gt;JointGroup: load_trajectory(names, points)
    JointGroup-&gt;&gt;JointGroup: start_ms = ticks_ms()
    JointGroup-&gt;&gt;JointGroup: _traj_queue = [(0ms,…),(1000ms,…),(2000ms,…)]

    loop 20 msごと（servo_followerタスク）
        JointGroup-&gt;&gt;JointGroup: ticks_diff(now, deadline) &gt;= 0 ?
        alt次のポイントの時刻に到達
            JointGroup-&gt;&gt;JointGroup: _targetを該当ポイントの角度に更新
        end
        JointGroup-&gt;&gt;JointGroup: max_speed制限で _currentを _targetに追従
        JointGroup-&gt;&gt;Servos: write(spec, angle)
    end
</pre>

: サーボを複数点の軌道で動かすとき（MoveIt2）{#fig-m41}

> `time_from_start` は `load_trajectory()` 呼び出し時刻からの相対時間です。
> 各ポイントへの移動は `max_speed` (deg/s) の上限内でなめらかに追従します。
> smabo-ros では `servo_trajectory_bridge` が MoveIt2 の軌道をこの形で送り、`/joint_states` で目標に着いたことを確かめてから成功を返します。

### ランダム動作（グループ独立タイマー）

@fig-f58に、ランダム動作（グループ独立タイマー）を示します。

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web設定画面
    participant HTTP
    participant Robot
    participant RM as RandomMotion
    participant JG as servo_group (JointGroup)

    Client-&gt;&gt;HTTP: POST /config {"servos":{"behavior":"random","random_groups":[…]}}
    HTTP-&gt;&gt;Robot: set_config(patch)
    Note over Robot: servosの変更 → servosサブシステムを再起動し、グループごとのタスクを起動

    par neckグループ (independent timer)
        loop random interval [1.0, 3.0] s
            RM-&gt;&gt;RM: cfgからneckグループ設定を読む
            RM-&gt;&gt;JG: set_angle_deg("head_pan",  ドリフトorサッカード)
            RM-&gt;&gt;RM: sleep( random(1.0, 3.0) )
        end
    and handsグループ (independent timer)
        loop random interval [2.0, 5.0] s
            RM-&gt;&gt;RM: cfgからhandsグループ設定を読む
            RM-&gt;&gt;JG: set_angle_deg("left_hand",  ドリフトorサッカード)
            RM-&gt;&gt;JG: set_angle_deg("right_hand", ドリフトorサッカード)
            RM-&gt;&gt;RM: sleep( random(2.0, 5.0) )
        end
    end
</pre>

: ランダム動作（グループ独立タイマー）{#fig-f58}

> グループ内のサーボは**同じ瞬間**に動き出しますが、目標角度はそれぞれ独立に決まります。
> グループ間のタイマーは完全に独立しており、自然にずれていきます。
> 動きは、ふだんは中立位置へ引き戻しながらの小さなゆらぎ（ドリフト）で、ときどき大きく素早い注視（サッカード）が入ります。

### /joint_states送信ループ

@fig-h57に、/joint_states送信ループを示します。

<pre class="mermaid">
sequenceDiagram
    participant JointGroup as servo_group
    participant Robot
    participant Server asサーバー

    loop 1/joint_states_rate秒ごと（デフォルト20 Hz）
        Robot-&gt;&gt;JointGroup: get_state()
        JointGroup--&gt;&gt;Robot: {"left_hand": 0.0, "right_hand": 0.0, "head_pan": 0.5, ...}（rad）
        Robot-&gt;&gt;Server: {"op":"publish","topic":"/joint_states",&lt;br/&gt;"msg":{"name":[...],"position":[...],...}}
        Note over Robot,Server: サーバーが /joint_statesを配信
    end
</pre>

: /joint_states送信ループ {#fig-h57}

> `servos.joint_states_rate = 0` で無効化できます。`modes.servos = false` のときは送信しません。
> stamp はマイコンの起動からの時間です。smabo-ros は ROS の時刻に換算して付け直します（`server_bridge` の `clock_sync.py`）。

## センサー

### LiDAR（/scan）

@fig-k20に、LiDAR（/scan）を示します。

<pre class="mermaid">
sequenceDiagram
    participant LiDAR as LD06 / LD19
    participant Ld06
    participant Robot
    participant Server asサーバー

    loop scanタスク
        LiDAR-&gt;&gt;Ld06: UART（既定230400 bps、LiDARのTX → マイコンのRX）
        Ld06-&gt;&gt;Ld06: パケットをCRC / チェックサムで確認（LD06形式かYDLIDAR形式かを自動判別）
        Ld06-&gt;&gt;Ld06: 点をlidar.bins個の角度ビンに振り分け（mm、0 = 反射なし）
        alt 1回転分そろった（生の角度が0° を越えた）
            Ld06-&gt;&gt;Ld06: rangesを測った順（生の角度0° から）に並べ、stamp = 1周の始まり
            Ld06-&gt;&gt;Robot: publish("/scan", 組み立て済みJSON)
            Robot-&gt;&gt;Server: {"op":"publish","topic":"/scan",…}（送信キューでは最新だけ）
        end
    end
</pre>

: LiDAR（/scan）{#fig-k20}

> マイコンのメモリーは少ないので、`/scan` は dict を作らずに JSON の文字列を直接組み立てて送ります。
> パケット処理は `fastpath.py` の native 版を使います（1 秒あたり約 4000 点）。
>
> `ranges[i]` は生の角度 i° の距離で、i の順に測っています（`stamp + i × time_increment`）。時計回りの LiDAR では
> `angle_increment` を負にしてロボットの角度（反時計回りが正）に合わせます。SLAM はこの時刻で回転中のスキャンの
> ねじれを補正します（[LiDAR スキャンの時刻](/ja/architecture/design/smabo-ros-tuning/#lidarスキャンの時刻と回転中の歪み補正)）。

@fig-g60に、LiDAR（/scan）を示します。

![rangesの0番目は生の0度で時刻はstamp、1番目は1度で Δt後、359番目は359Δt後。0番目のロボットから見た角度はangle_min、次はangle_incrementを足した角度](/images/design/lidar-scan.drawio.svg)

: LiDAR（/scan）{#fig-g60}

## 設定とモード

### 設定の読み出し

@fig-j79に、設定の読み出しを示します。

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web設定画面
    participant HTTP
    participant Robot
    participant Config

    Client-&gt;&gt;HTTP: GET /config
    HTTP-&gt;&gt;Robot: config_json()
    Robot-&gt;&gt;Config: cfg.data（全設定dict）
    Robot-&gt;&gt;Robot: wifi.passwordを "****" に
    HTTP--&gt;&gt;Client: 200 {...全設定...}
</pre>

: 設定の読み出し {#fig-j79}

> smabo-web は、マイコンが送る `/config`（設定が変わったとき）を見て、この `GET /config` で読み直します。

### 設定変更（サブシステム再起動）

@fig-h44に、設定変更（サブシステム再起動）を示します。

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web設定画面
    participant HTTP
    participant Robot
    participant Config

    Client-&gt;&gt;HTTP: POST /config {"servos":{"joints":{"head_pan":{"max_angle":80}}}}
    HTTP-&gt;&gt;Robot: set_config(patch)
    Robot-&gt;&gt;Robot: _on_set_config(patch)
    Robot-&gt;&gt;Robot: _reboot_reasons() → []（ピン変更なし）
    Robot-&gt;&gt;Config: update({"servos":...}) → save_now()（すぐconfig.jsonへ）
    Robot-&gt;&gt;Robot: _reload_subsystems(["servos"])
    Robot-&gt;&gt;Robot: _teardown_servos()  ← タスクキャンセル・インスタンス解放
    Robot-&gt;&gt;Robot: enable_servos(True) ← 新設定でJointGroup + RandomMotion再生成（last_angleから復帰）
    Robot-&gt;&gt;Robot: sync_config_to_server() → publish /config
    HTTP--&gt;&gt;Client: 200 {"ok": true}
</pre>

: 設定変更（サブシステム再起動）{#fig-h44}

### 設定変更（ハード設定 — ピン変更 → 強制再起動）

@fig-h68に、ピンの設定を変えて再起動するときを示します。

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web設定画面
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
    Note over Client: UIに「再起動中...」を表示し再接続を待つ
    Robot-&gt;&gt;MCU:（500 ms後） machine.reset()
    MCU-&gt;&gt;MCU: 新しいピン設定で起動
</pre>

: ピンの設定を変えて再起動するとき {#fig-h68}

### モード切り替え

@fig-c26に、モード切り替えを示します。

<pre class="mermaid">
sequenceDiagram
    participant Client as smabo-web
    participant HTTP
    participant Robot
    participant Config

    Client-&gt;&gt;HTTP: POST /mode {"encoder_drive":true,"dc_drive":false}
    HTTP-&gt;&gt;Robot: set_mode(partial)
    Robot-&gt;&gt;Robot: apply_modes(merged_modes)
    Note over Robot: encoder_driveとdc_driveの排他チェック（encoder_driveが優先）
    Robot-&gt;&gt;Robot: enable_servos(true)  ← 動いていればそのまま
    Robot-&gt;&gt;Robot: enable_lidar(false)  ← 同上
    Note over Robot: 駆動モード（encoder / dc / なし）が _drive_modeから変わったときだけ駆動系を作り直す
    alt駆動モードが変わった
        Robot-&gt;&gt;Robot: disable_drive()  ← 既存タスクをキャンセル・モーター停止
        Robot-&gt;&gt;Robot: enable_drive(with_encoder=true)（速度制御を有効化）
        Robot-&gt;&gt;Robot: _drive_mode = "encoder"
    else変わらない（サーボやLiDARだけの切り替え）
        Note over Robot: 駆動系はそのまま（走行中でも止まらない）
    end
    Robot-&gt;&gt;Config: update({"modes": ...})  ← 永続化
    Robot-&gt;&gt;Robot: sync_config_to_server() → publish /config
    HTTP--&gt;&gt;Client: 200 {"ok": true}
</pre>

: モード切り替え {#fig-c26}
