---
title: "ESP32 の設定"
description: "設定の項目・既定値と、変えたときにいつ効くかの一覧です。"
---

<div class="points">

**要点**

- ふつうは smabo-web の Config タブで変える。ここはファイル（`config.json`）や REST で変えるときの一覧。
- 多くの値は、次の動きからすぐ効く。
- ピンとバスの設定だけは、保存のあと自動で再起動する。

</div>

## 変えた設定が効くまで

`POST /config` で送られた内容は、まず `config.json` に**すぐ保存**され（`save_now()`）、次のルールで反映されます。
最後に `/config` をサーバーへ送ります。

<pre class="mermaid">
flowchart TD
    p["POST /config（部分パッチ）"] --&gt; save["config.json にすぐ保存"]
    save --&gt; k{"変わったキー"}
    k --&gt;|"i2c・pca9685・wifi・dc.pins&lt;br/&gt;encoder.left / right&lt;br/&gt;servos・dc・encoder の driver"| reset["notice を送り 500 ms 後に&lt;br/&gt;machine.reset()"]
    k --&gt;|"servos・dc・encoder・lidar&lt;br/&gt;（ピン以外）"| restart["そのサブシステムのタスクを作り直す"]
    k --&gt;|"ループで毎回読む値"| next["次の処理サイクルから効く"]
    k --&gt;|"server・http・improv"| boot["次の起動から"]
    restart --&gt; pub["/config をサーバーへ送る"]
    next --&gt; pub
    boot --&gt; pub
</pre>

### ループ内で毎回読み直す値

次の値は使う処理が毎回 Config から読むため、新しい値は次の処理サイクルから効きます。

| 設定 | 反映タイミング |
|---|---|
| `servos.behavior`・`servos.random_groups[*]` の `interval`・`joints`・チューニング値 | 各ランダムグループの次のループ・次の発火 |
| `servos.joint_states_rate` | 次の `/joint_states` 送信後 |
| `dc.cmd_timeout` | 次の watchdog チェック (100 ms 以内) |
| `dc.max_linear` などの走行パラメータ・速度制御のゲイン | 次の `/cmd_vel`・次の速度制御ステップ |
| `encoder.publish_rate` | 次の `/wheel_vels` 送信後 |
| `encoder.covariance.*`・frame 名 | ESP32 では使わない（サーバーが `/config` から読む） |

### サブシステム再起動

ピン以外の変更は、変更されたトップレベルのキーに応じて、そのサブシステムのタスクをキャンセルし、
新設定でインスタンスを作り直します。サブシステムのモードが無効なら何もしません。

| 変更キー | 再起動されるサブシステム | 具体的なトリガー例 |
|---|---|---|
| `servos.*` | `servo_follower`・`servo_persist`・`random_*` 全タスク・`joint_states` | サーボのチャンネル・角度範囲変更、グループ追加・削除、アーム軸の追加・削除 |
| `dc.*`（`pins` 以外） | `drive_wd`・`odom`（`dc_drive` / `encoder_drive` のとき） | 速度上限・反転設定・速度制御のゲイン変更 |
| `encoder.*`（ピン以外） | `drive_wd`・`odom`（`encoder_drive` のとき） | CPR 値変更 |
| `lidar.*` | `scan`（UART も開き直す。`lidar` のとき） | UART ピン・ボーレート・角度の向き |

> サーボは作り直しても `last_angle` から始めるので、今の角度を保ちます。`enabled` を `false` にする変更では、
> その時点の角度を `last_angle` として一緒に保存します。

### 強制再起動（`machine.reset()`）

ピン割り当て・バスパラメータはペリフェラルの再初期化が必要なため、
設定を保存してから ESP32 をリセットします。

| 変更キー | 理由 |
|---|---|
| `i2c.*` | `machine.I2C` の再生成が必要 |
| `pca9685.*` | I2C バス上のデバイス再初期化 |
| `wifi.*` | `network.WLAN` の再接続 |
| `dc.pins.*` | `machine.PWM` / `machine.Pin` の再生成 |
| `encoder.left.*` | `machine.Pin` + IRQ の再設定 |
| `encoder.right.*` | 同上 |

**再起動フロー:**
1. `config.json` に保存（`save_now()`）
2. `{"op":"notice","message":"Rebooting to apply pin/hw changes: ..."}` を送信
3. 500 ms 後に `machine.reset()`
4. 起動後に新設定が自動的に読み込まれる

### そのほかのキー

`server.*`・`http.*`・`improv.*` は保存だけで、次の起動から使われます。モードは `POST /mode` で変えます。

## 設定の項目

### Wi-Fi

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `wifi.ssid` | string | `"your-ssid"` | 接続先 SSID |
| `wifi.password` | string | `"your-password"` | パスワード（`GET /config` では `"****"`） |
| `wifi.hostname` | string | `"esp32-robot"` | ホスト名 |

> Wi-Fi は、Bluetooth の Improv（smabo-web の Wi-Fi 設定）か、`config.json` の直接編集で設定します。
> REST で変えると再起動後に新しい設定で接続するため、間違えるとネットワークから外れます（そのときは Improv で設定し直せます）。

### Bluetooth の Wi-Fi 設定（Improv）

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `improv.enabled` | bool | `true` | 起動時に Wi-Fi につながらないとき、Bluetooth で Wi-Fi 設定を受け付ける |
| `improv.name` | string | `""` | Bluetooth の表示名（空なら `"smabo-" + wifi.hostname`） |

> Improv は Wi-Fi が切れているときだけ動き、設定が済むとすぐ止まります。ネットワークにつながっているロボットは、無線で新しい資格情報を受け付けません。

### 接続先サーバー（WebSocket）

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `server.host` | string | `"192.168.1.100"` | サーバー（smabo-app を動かすスマホ）のホスト / IP。`configs/` のテンプレートでは `"smabo-app.local"` |
| `server.port` | int | `9090` | サーバーの待ち受けポート |
| `server.path` | string | `""` | WebSocket のパス（空なら `/`） |

### REST API

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `http.port` | int | `80` | REST API のポート |

### I2C / PCA9685

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `i2c.sda` | int | `18` | SDA ピン番号 |
| `i2c.scl` | int | `5` | SCL ピン番号 |
| `i2c.freq` | int | `400000` | クロック周波数 (Hz) |
| `pca9685.address` | int | `0x40` | I2C アドレス |
| `pca9685.freq` | int | `50` | PWM 周波数 (Hz)。サーボ標準は 50 Hz |

### モード

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `modes.servos` | bool | `true` | サーボ制御（首・ハンド・アームを含む全サーボ） |
| `modes.dc_drive` | bool | `false` | DC モータ走行（開ループ） |
| `modes.encoder_drive` | bool | `false` | エンコーダ付き走行（車輪の速度制御と `/wheel_vels`） |
| `modes.lidar` | bool | `false` | LiDAR → `/scan` |

> 複数のモードを同時に有効にできます。ただし `dc_drive` と `encoder_drive` は排他です（`encoder_drive` が優先）。

### サーボ共通スペック

各サーボ設定（`servos.joints.*`）が持つフィールドです。

| フィールド | 型 | 説明 |
|---|---|---|
| `channel` | int | PCA9685 チャンネル番号 (0–15) |
| `min_angle` | float | 最小角度 (deg) |
| `max_angle` | float | 最大角度 (deg) |
| `min_us` | int | 最小パルス幅 (µs)。デフォルト `500` |
| `max_us` | int | 最大パルス幅 (µs)。デフォルト `2500` |
| `init_angle` | float | `last_angle` が無いときの起動時の角度 (deg) |
| `max_speed` | float | 最大角速度 (deg/s)。`0` = 即時移動 |
| `enabled` | bool | `true` で角度を保持、`false` で脱力（PWM 停止）。デフォルト `true` |
| `invert` | bool | 角度を可動域の中央で反転して出力（左右のハンドを対称に動かす）。デフォルト `false` |
| `last_angle` | float | 最後の角度 (deg)。自動で保存され、起動時と `enabled` に戻したときにこの角度から始める |

### サーボ（`servos`）

首・ハンド・アームを含む全サーボを一括管理します。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `servos.driver` | string | `"pca9685"` | サーボのドライバー（`servo_<名前>.py`）。関節ごとに変えるときは `servos.joints.<名前>.driver` |
| `servos.behavior` | string | `"manual"` | `"manual"` / `"random"` |
| `servos.joints` | dict | 下記参照 | 全サーボ定義。`joint名 → servo spec` |
| `servos.random_groups` | list | `[]` | ランダム動作のタイミンググループ定義 |
| `servos.joint_states_rate` | float | `20.0` | `/joint_states` 送信レート (Hz)。`0` で無効 |

**デフォルトの `servos.joints`**

| キー | デフォルト |
|---|---|
| `servos.joints.left_hand` | ch=0, ±90°, max_speed=0（即時） |
| `servos.joints.right_hand` | ch=1, ±90°, max_speed=0（即時） |
| `servos.joints.head_pan` | ch=2, ±90°, max_speed=120 |
| `servos.joints.arm_joint_1` | ch=3, ±90°, max_speed=90 |
| `servos.joints.arm_joint_2` | ch=4, ±90°, max_speed=90 |
| `servos.joints.arm_joint_3` | ch=5, ±90°, max_speed=90 |
| `servos.joints.arm_joint_4` | ch=6, ±90°, max_speed=90 |

> 首はパン（`head_pan`）だけです。首チルトが必要な場合は `servos.joints.head_tilt` を追加してください。
> アームの軸数を変えるには `servos.joints` に `arm_joint_N` エントリを追加・削除します。`POST /config` で変更すると `servos` サブシステムが再起動されます。

**`servos.random_groups` — グループ定義**

| フィールド | 型 | 説明 |
|---|---|---|
| `name` | string | グループ識別名（タスク名 `random_<name>` に使用） |
| `joints` | list of string | このグループに属するサーボ名のリスト |
| `interval` | [float, float] | ランダム発火の待機時間範囲 (s)。`[最小, 最大]` |
| `saccade_prob` | float | 大きく素早い注視（サッカード）の確率 0–1（既定 0.18） |
| `drift` | float | ドリフト幅（可動域に対する割合・ガウス step、既定 0.07） |
| `center_pull` | float | 中立角への引き戻しの強さ 0–1（既定 0.12） |
| `drift_speed` | float | ドリフト速度（`max_speed` に対する割合、既定 0.4） |
| `long_pause_prob` | float | 時々の長い静止（settle）の確率 0–1（既定 0.22） |

> `saccade_prob` 以降は**生物的ランダム動作のチューニング**用です（すべて任意）。
> 省略時は既定値。サッカード時はフル `max_speed`、ドリフト時は `max_speed × drift_speed`。
> 中立角は `init_angle`（可動域外なら中央）です。`max_speed`=0 のサーボはランダム時 120°/s で滑らかに動きます。

**グループ構成の例**

```
neck  グループ: ["head_pan"]                — 1.0〜3.0 秒ごとに発火
hands グループ: ["left_hand","right_hand"] — 2.0〜5.0 秒ごとに同時発火
```

> グループに属さないサーボは手動コマンド（`/joint_trajectory`）でのみ動きます。

### DCモータ

> デフォルトは**ESP32（無印）DevKitC** 向け。左ヘッダの出力可能な連続パッド
> `32,33,25,26,27,14,12` に TB6612FNG 制御 7 本を**基板の印字順**で割り当てており、
> 剥く前の連結ジャンプワイヤを一直線に挿せます。ESP32-S3 は `configs/` のプリセットを使用してください。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `dc.driver` | string | `"tb6612"` | モーターのドライバー（`motor_<名前>.py`） |
| `dc.pins.pwma` | int | `32` | 左モータ PWM |
| `dc.pins.ain2` | int | `33` | 左モータ IN2 |
| `dc.pins.ain1` | int | `25` | 左モータ IN1 |
| `dc.pins.stby` | int | `26` | TB6612 STBY ピン |
| `dc.pins.bin1` | int | `27` | 右モータ IN1 |
| `dc.pins.bin2` | int | `14` | 右モータ IN2 |
| `dc.pins.pwmb` | int | `12` | 右モータ PWM |
| `dc.pwm_freq` | int | `1000` | PWM 周波数 (Hz) |
| `dc.max_linear` | float | `0.30` | duty 1.0 に対応する直進速度 (m/s) |
| `dc.max_angular` | float | `1.50` | duty 1.0 に対応する旋回速度 (rad/s) |
| `dc.wheel_radius` | float | `0.030` | 車輪半径 (m) |
| `dc.wheel_separation` | float | `0.130` | 車輪間距離（タイヤ中心間, m） |
| `dc.trim` | float | `0.0` | 直進の左右差の補正。右に寄るなら正、左に寄るなら負（0.01 = 1 %）。目安 0.13 × 横ずれ (m) ÷ 走った距離 (m)²。[車輪の速度制御](/architecture/design/esp32-flows/#ホイール速度送信ループwheel_velsと車輪の速度制御) |
| `dc.min_duty` | float | `0.0` | 回っている車輪の duty の下限（止まりかけを防ぐ。`0` で無効、開ループのみ） |
| `dc.start_duty` | float | `0.0` | 停止から・逆転時のキック duty（静止摩擦を破る。`0` で無効、開ループのみ） |
| `dc.kick_ms` | int | `150` | キックを続ける時間 (ms) |
| `dc.speed_control` | bool | `true` | `encoder_drive` のとき車輪の速度制御（PI）を使う |
| `dc.speed_kp` | float | `2.0` | 速度誤差 1 m/s あたりの duty |
| `dc.speed_ki` | float | `15.0` | 誤差の積分 1 m あたりの duty |
| `dc.speed_i_max` | float | `0.6` | 積分の上限（エンコーダ故障時に出せる duty の上限） |
| `dc.brake` | bool | `true` | 停止をショートブレーキで行う（`false` で惰性停止） |
| `dc.invert_left` | bool | `false` | 左モータ回転方向反転 |
| `dc.invert_right` | bool | `false` | 右モータ回転方向反転 |
| `dc.cmd_timeout` | float | `0.5` | デッドマンタイムアウト (s) |

### エンコーダ / オドメトリ

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `encoder.driver` | string | `"irq"` | エンコーダのドライバー（`encoder_<名前>.py`） |
| `encoder.left.a` | int | `19` | 左エンコーダ A 相ピン |
| `encoder.left.b` | int | `21` | 左エンコーダ B 相ピン |
| `encoder.right.a` | int | `22` | 右エンコーダ A 相ピン |
| `encoder.right.b` | int | `23` | 右エンコーダ B 相ピン |
| `encoder.cpr` | int | `1440` | 車輪 1 回転あたりのカウント数 |
| `encoder.publish_rate` | float | `20.0` | `/wheel_vels` 送信レート (Hz)。速度制御の周期も同じ |
| `encoder.odom_frame` | string | `"odom"` | odom の frame_id |
| `encoder.base_frame` | string | `"base_link"` | child_frame_id |
| `encoder.covariance.pose_xx` | float | `0.001` | x位置分散 (m²) |
| `encoder.covariance.pose_yy` | float | `0.001` | y位置分散 (m²) |
| `encoder.covariance.pose_aa` | float | `0.001` | yaw分散 (rad²) |
| `encoder.covariance.twist_vv` | float | `0.001` | 線速度分散 ((m/s)²) |
| `encoder.covariance.twist_ww` | float | `0.001` | 角速度分散 ((rad/s)²) |

> `encoder.odom_frame` 以降は ESP32 では使わず、サーバーが `/config` から読んで `/odom` に使います。

### LiDAR

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `lidar.driver` | string | `"ld06"` | LiDAR のドライバー（`lidar_<名前>.py`） |
| `lidar.uart` | int | `2` | UART 番号 |
| `lidar.rx` | int | `4` | ESP32 の RX ピン（LiDAR の TX をつなぐ） |
| `lidar.tx` | int | `0` | ESP32 の TX ピン（配線しない。UART が既定の TX ピンを使わないように指定） |
| `lidar.baud` | int | `230400` | ボーレート |
| `lidar.frame_id` | string | `"laser"` | `/scan` の frame_id（smabo_description の LiDAR の frame と同じ） |
| `lidar.bins` | int | `360` | `ranges` の個数（1 ビン ≈ 1°） |
| `lidar.range_min` | float | `0.05` | 最小距離 (m) |
| `lidar.range_max` | float | `12.0` | 最大距離 (m) |
| `lidar.clockwise` | bool | `true` | LiDAR の角度が時計回り（LD06 / LD19 / YDLIDAR 系） |
| `lidar.angle_offset` | float | `0.0` | ロボットの角度 = (時計回りなら −生の角度) + `angle_offset`（deg、反時計回りが正）。正面の物が左（+90°）に出るなら −90 |
| `lidar.x`・`lidar.y` | float | なし（0） | `base_link` から見た LiDAR の位置 (m)。中心以外に付けたときに書く |
| `sensors.<name>` | object | なし | 自分で足した距離センサー（`driver`・`x`・`y`・`yaw_deg`・`max_range` など）。項目は smabo-esp32 の README |
| `body` | object | なし | 本体の大きさ（`front`・`back`・`left`・`right`、`base_link` から端まで m）。変えたときに書く |
