---
title: "マイコンの設定"
description: "設定の項目・既定値と、変えたときにいつ効くかの一覧です。"
---

<div class="points">

**要旨**

- ふつうはsmabo-webのConfigタブで変える。ここはファイル（`config.json`）やRESTで変えるときの一覧。
- 多くの値は、次の動きからすぐ効く。
- ピンとバスの設定だけは、保存のあと自動で再起動する。
- ドライバーの設定の欄は、ドライバーが知らせる項目（`SETTINGS`）から作る。

</div>

## 変えた設定が効くまで

`POST /config` で送られた内容は、まず `config.json` に**すぐ保存**され（`save_now()`）、次のルールで反映されます。
最後に `/config` をサーバーへ送ります（@fig-h84）。

<pre class="mermaid">
flowchart TD
    p["POST /config（部分パッチ）"] --&gt; save["config.jsonにすぐ保存"]
    save --&gt; k{"変わったキー"}
    k --&gt;|"i2c・pca9685・wifi・dc.pins&lt;br/&gt;encoder.left / right&lt;br/&gt;servos・dc・encoderのdriver"| reset["noticeを送り500 ms後に&lt;br/&gt;machine.reset()"]
    k --&gt;|"servos・dc・encoder・lidar&lt;br/&gt;（ピン以外）"| restart["そのサブシステムのタスクを作り直す"]
    k --&gt;|"ループで毎回読む値"| next["次の処理サイクルから効く"]
    k --&gt;|"server・http・improv"| boot["次の起動から"]
    restart --&gt; pub["/configをサーバーへ送る"]
    next --&gt; pub
    boot --&gt; pub
</pre>

: 変えた設定が効くまで {#fig-h84}

### ループ内で毎回読み直す値

次の値は使う処理が毎回Configから読むため、新しい値は次の処理サイクルから効きます（@tbl-m4）。

| 設定 | 反映タイミング |
|---|---|
| `servos.behavior`・`servos.random_groups[*]` の `interval`・`joints`・チューニング値 | 各ランダムグループの次のループ・次の発火 |
| `servos.joint_states_rate` | 次の `/joint_states` 送信後 |
| `dc.cmd_timeout` | 次のwatchdogチェック （100 ms以内） |
| `dc.max_linear` などの走行パラメーター・速度制御のゲイン | 次の `/cmd_vel`・次の速度制御ステップ |
| `encoder.publish_rate` | 次の `/odom` 送信後 |
| `encoder.covariance.*`・frame名 | マイコンでは使わない（`/mobile_robot_info` で送り、サーバーが使う） |

: ループ内で毎回読み直す値 {#tbl-m4}

### サブシステム再起動

ピン以外の変更は、変更されたトップレベルのキーに応じて、そのサブシステムのタスクをキャンセルし、
新設定でインスタンスを作り直します。サブシステムのモードが無効なら何もしません（@tbl-k42）。

| 変更キー | 再起動されるサブシステム | 具体的なトリガー例 |
|---|---|---|
| `servos.*` | `servo_follower`・`servo_persist`・`random_*` 全タスク・`joint_states` | サーボのチャンネル・角度範囲変更、グループ追加・削除、アーム軸の追加・削除 |
| `dc.*`（`pins` 以外） | `drive_wd`・`odom`（`dc_drive` / `encoder_drive` のとき） | 速度上限・反転設定・速度制御のゲイン変更 |
| `encoder.*`（ピン以外） | `drive_wd`・`odom`（`encoder_drive` のとき） | CPR値変更 |
| `lidar.*` | `scan`（UARTも開き直す。`lidar` のとき） | UARTピン・ボーレート・角度の向き |

: サブシステム再起動 {#tbl-k42}

> サーボは作り直しても `last_angle` から始めるので、今の角度を保ちます。`enabled` を `false` にする変更では、
> その時点の角度を `last_angle` として一緒に保存します。

### 強制再起動（`machine.reset()`）

ピン割り当て・バスパラメーターはペリフェラルの再初期化が必要なため、
設定を保存してからマイコンをリセットします（@tbl-m14）。

| 変更キー | 理由 |
|---|---|
| `i2c.*` | `machine.I2C` の再生成が必要 |
| `pca9685.*` | I2Cバス上のデバイス再初期化 |
| `wifi.*` | `network.WLAN` の再接続 |
| `dc.pins.*` | `machine.PWM` / `machine.Pin` の再生成 |
| `encoder.left.*` | `machine.Pin` + IRQの再設定 |
| `encoder.right.*` | 同上 |

: 強制再起動（`machine.reset()`）{#tbl-m14}

**再起動フロー:**
1. `config.json` に保存（`save_now()`）
2. `{"op":"notice","message":"Rebooting to apply pin/hw changes: ..."}` を送信
3. 500 ms後に `machine.reset()`
4. 起動後に新設定が自動的に読み込まれる

### そのほかのキー

`server.*`・`http.*`・`improv.*` は保存だけで、次の起動から使われます。モードは `POST /mode` で変えます。

## 設定の項目

### Wi-Fi

@tbl-f79に、Wi-Fiをまとめます。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `wifi.ssid` | string | `"your-ssid"` | 接続先SSID |
| `wifi.password` | string | `"your-password"` | パスワード（`GET /config` では `"****"`） |
| `wifi.hostname` | string | `"smabo-mcu"` | ホスト名 |

: Wi-Fi {#tbl-f79}

> Wi-Fi は、Bluetooth の Improv（smabo-web の Wi-Fi 設定）か、`config.json` の直接編集で設定します。
> REST で変えると再起動後に新しい設定で接続するため、間違えるとネットワークから外れます（そのときは Improv で設定し直せます）。

### BluetoothのWi-Fi設定（Improv）

@tbl-n86に、BluetoothのWi-Fi設定（Improv）をまとめます。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `improv.enabled` | bool | `true` | 起動時にWi-Fiにつながらないとき、BluetoothでWi-Fi設定を受け付ける |
| `improv.name` | string | `""` | Bluetoothの表示名（空なら `"smabo-" + wifi.hostname`） |

: BluetoothのWi-Fi設定（Improv）{#tbl-n86}

> Improv は Wi-Fi が切れているときだけ動き、設定が済むとすぐ止まります。ネットワークにつながっているロボットは、無線で新しい資格情報を受け付けません。

### 接続先サーバー（WebSocket）

@tbl-m52に、接続先サーバー（WebSocket）をまとめます。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `server.host` | string | `"192.168.1.100"` | サーバー（smabo-appを動かすスマホ）のホスト / IP。`configs/` のテンプレートでは `"smabo-app.local"` |
| `server.port` | int | `9090` | サーバーの待ち受けポート |

: 接続先サーバー（WebSocket）{#tbl-m52}

### REST API

@tbl-g67に、REST APIをまとめます。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `http.port` | int | `80` | REST APIのポート |

: REST API {#tbl-g67}

### ドライバーの設定の項目（`/config/schema`）

smabo-webのConfigタブは、部品ごとのドライバーの欄を `GET /config/schema` から作ります。
ドライバーのクラスが `SETTINGS` で項目を知らせるので、自分で足したドライバーの設定も画面で変えられます（@tbl-c71）。

| 決まり | 値 | 根拠 |
|---|---|---|
| 返すもの | 部品ごと（`dc`・`encoder`・`lidar`・`servos`・関節ごとのサーボ・`sensors.<名前>`・`batteries.<名前>`）の、今のドライバー・使えるドライバー・項目 | 画面が部品ごとに欄を作る |
| 使えるドライバー | マイコンの中の `<種類>_<名前>.py` の名前。選んでいないドライバーは読み込まない | マイコンのメモリを使わない |
| 項目の形 | `key`・`type`（`int`・`float`・`str`・`bool`・`pin`・`pins`）・`min`・`max`・`unit`・`help`・`reboot` | 画面が型と範囲を確かめる |
| 関節ごとの項目 | `"per": "joint"` の項目は、関節ごとに `servos.joints.<関節>.<key>` に広げる。画面ではサーボの表の列 | チャンネルなどは関節ごとに違う |
| ドライバーを替えたとき | `lidar` 以外は、再起動のあとに新しい項目が出る | 新しいドライバーは再起動で読み込む |
| `/config/schema` がないとき | 画面は、決め打ちの欄（TB6612・PCA9685・LD06）を出す | 古いファームウェアでも設定を変えられる |
| smabo-sim | 同じ内容を返す。ESP32の `SETTINGS` と同じかを、テストで確かめる | シミュレーターで画面を確かめられる |

: ドライバーの設定の項目 {#tbl-c71}

### I2C / PCA9685

@tbl-m94に、sensors[]の項目をまとめます。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `i2c.sda` | int | `18` | SDAピン番号 |
| `i2c.scl` | int | `5` | SCLピン番号 |
| `i2c.freq` | int | `400000` | クロック周波数 (Hz) |
| `pca9685.address` | int | `0x40` | I2Cアドレス |
| `pca9685.freq` | int | `50` | PWM周波数 (Hz)。サーボ標準は50 Hz |

: sensors[]の項目 {#tbl-m94}

### モード

@tbl-m98に、モードをまとめます。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `modes.servos` | bool | `true` | サーボ制御（首・ハンド・アームを含む全サーボ） |
| `modes.dc_drive` | bool | `false` | DCモーター走行（開ループ） |
| `modes.encoder_drive` | bool | `false` | エンコーダー付き走行（車輪の速度制御と `/odom`・車輪の `/joint_states`） |
| `modes.lidar` | bool | `false` | LiDAR → `/scan` |

: モード {#tbl-m98}

> 複数のモードを同時に有効にできます。ただし `dc_drive` と `encoder_drive` は排他です（`encoder_drive` が優先）。

### サーボ共通スペック

各サーボ設定（`servos.joints.*`）が持つフィールドです（@tbl-f83）。

| フィールド | 型 | 説明 |
|---|---|---|
| `channel` | int | PCA9685チャンネル番号 (0–15) |
| `min_angle` | float | 動かせる最小の角度 (deg)。0°がサーボの中央。サーボタブで変える |
| `max_angle` | float | 動かせる最大の角度 (deg) |
| `min_us` | int | サーボの一方の端のパルス幅 (µs)。デフォルト `500` |
| `max_us` | int | サーボのもう一方の端のパルス幅 (µs)。デフォルト `2500` |
| `actuation_range` | float | `min_us` から `max_us` までにサーボが回る角度 (deg)。0°はその中央。デフォルト `180` |
| `init_angle` | float | `last_angle` が無いときの起動時の角度 (deg) |
| `max_speed` | float | 最大角速度 (deg/s)。`0` = 即時移動 |
| `enabled` | bool | `true` で角度を保持、`false` で脱力（PWM停止）。デフォルト `true` |
| `invert` | bool | 角度をサーボの中央（0°）で反転して出力（左右のハンドを対称に動かす）。デフォルト `false` |
| `last_angle` | float | 最後の角度 (deg)。自動で保存され、起動時と `enabled` に戻したときにこの角度から始める |

: サーボ共通スペック {#tbl-f83}

サーボそのもの（`min_us`・`max_us`・`actuation_range`）と、関節を動かせる範囲（`min_angle`・`max_angle`）は別々に設定します。範囲を変えても、角度とパルス幅の対応は変わりません。

サーボそのものは設定タブで、関節を動かせる範囲はサーボタブで変えます。範囲はsmabo-mcuに保存し、どの指令もこの範囲に収めます。

範囲は±`actuation_range`/2を超えられません。超える値を保存すると、smabo-mcuがその端の値に直します。

### サーボ（`servos`）

首・ハンド・アームを含む全サーボを一括管理します（@tbl-k31）。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `servos.driver` | string | `"pca9685"` | サーボのドライバー（`servo_<名前>.py`）。関節ごとに変えるときは `servos.joints.<名前>.driver` |
| `servos.behavior` | string | `"random"` | `"manual"` / `"random"` |
| `servos.joints` | dict | @tbl-f71 | 全サーボ定義。`joint名 → servo spec` |
| `servos.random_groups` | list | @tbl-g59 | ランダム動作のタイミンググループ定義 |
| `servos.joint_states_rate` | float | `20.0` | `/joint_states` 送信レート (Hz)。`0` で無効 |
| `servos.joints.<名前>.mode` | string | なし | `"velocity"` で360°サーボ。`/joint_command` の速さで回り、パルスの範囲の真ん中が停止。`max_speed` は端での速さ（deg/s） |

: サーボ（`servos`）{#tbl-k31}

@tbl-f71に、デフォルトの `servos.joints`をまとめます。

| キー | デフォルト |
|---|---|
| `servos.joints.left_hand` | ch=0, ±90°, max_speed=0（即時） |
| `servos.joints.right_hand` | ch=1, ±90°, max_speed=0（即時） |
| `servos.joints.head_pan` | ch=2, ±90°, max_speed=120 |
| `servos.joints.head_tilt` | ch=3, ±10°, max_speed=120 |
| `servos.joints.arm_joint_1` | ch=4, ±90°, max_speed=90 |
| `servos.joints.arm_joint_2` | ch=5, ±90°, max_speed=90 |
| `servos.joints.arm_joint_3` | ch=6, ±90°, max_speed=90 |
| `servos.joints.arm_joint_4` | ch=7, ±90°, max_speed=90 |

: デフォルトの `servos.joints` {#tbl-f71}

> 首はパン（`head_pan`）とチルト（`head_tilt`）です。チルトは±10°を超えると首の部品どうしが当たるので、範囲を±10°にしています。
> アームの軸数を変えるには `servos.joints` に `arm_joint_N` エントリーを追加・削除します。`POST /config` で変更すると `servos` サブシステムが再起動されます。

@tbl-g58に、`servos.random_groups`（グループの定義）をまとめます。

| フィールド | 型 | 説明 |
|---|---|---|
| `name` | string | グループ識別名（タスク名 `random_<name>` に使用） |
| `joints` | list of string | このグループに属するサーボ名のリスト |
| `interval` | [float, float] | ランダム発火の待機時間範囲 (s)。`[最小, 最大]` |
| `saccade_prob` | float | 大きく素早い注視（サッカード）の確率0–1（既定0.18） |
| `drift` | float | ドリフト幅（可動域に対する割合・ガウスstep、既定0.07） |
| `center_pull` | float | 中立位置への引き戻しの強さ0–1（既定0.12） |
| `drift_speed` | float | ドリフト速度（`max_speed` に対する割合、既定0.4） |
| `long_pause_prob` | float | 時々の長い静止（settle）の確率0–1（既定0.22） |
| `saccade_spread` | float | サッカードで見る範囲（可動域に対する割合0–1、中立位置が中心、既定0.76） |
| `step` | {関節名: [float, float]} | 1回に動く角度の `[最小, 最大]` (deg)。関節ごと。省略した関節は決めない |
| `main_sequence` | [float, float] | `[a, b]` で、一番速いところの速さを a + b × 角度 (deg/s) にする。加速して減速する。省略時は一定の速さ |
| `pause_on_command` | float | 外から指令（`/joint_trajectory`）を受けた関節を、最後の指令から休ませる時間 (s)。既定3.0 |

: `servos.random_groups`（グループの定義）{#tbl-g58}

@tbl-g59に、デフォルトの `servos.random_groups` をまとめます。

| フィールド | 値 |
|---|---|
| `name` | `neck` |
| `joints` | `head_pan`・`head_tilt` |
| `interval` | `[1.0, 5.0]` |
| `step` | `head_pan`：`[3.0, 30.0]`、`head_tilt`：`[2.0, 6.0]` |
| `saccade_spread` | `0.4` |
| `drift` | `0.04` |
| `center_pull` | `0.15` |
| `main_sequence` | `[13.2, 1.27]` |

: デフォルトの `servos.random_groups` {#tbl-g59}

首のパンとチルトは、同じグループで一緒に動きます。

画像処理の追従やサーボタブで首を動かしている間は、ランダム動作はその関節を動かしません。最後の指令から `pause_on_command` 秒たつと、その位置からまた動き出します。

人は、頭を上下より左右に大きく回します。そのため、1回の動きはパンを3〜30°、チルトを2〜6°にしています。チルトは±10°しか回らず、2°より小さい動きは見えにくいためです。

大きく見回すのは中立位置のまわり4割の範囲です。小さな動きは中立位置に引き戻します。こうして、パンはたいてい±30°の内に収まります。

速さは、頭が同じ角度を回るときの速さに合わせます（13.2 + 1.27 × 角度、deg/s）。動き始めと止まる前はゆっくり動きます。次に動くまでは1〜5秒です。

> `saccade_prob` 以降は**生き物らしいランダム動作のチューニング**用です（すべて任意）。
> 省略時は既定値。サッカード時はフル `max_speed`、ドリフト時は `max_speed × drift_speed`。
> `main_sequence` があるときは、その速さ（ドリフト時は `drift_speed` 倍）で、`max_speed` を超えません。
> 中立位置は `init_angle`（可動域外なら中央）です。`max_speed`=0 のサーボはランダム時 120°/s で滑らかに動きます。

**グループ構成の例**

```
neck  グループ: ["head_pan","head_tilt"]    — 1.0〜5.0 秒ごとに発火
hands グループ: ["left_hand","right_hand"] — 2.0〜5.0 秒ごとに同時発火
```

> グループに属さないサーボは手動コマンド（`/joint_trajectory`）でのみ動きます。

### DCモーター

> デフォルトは**ESP32（無印）DevKitC** 向け。左ヘッダーの出力可能な連続パッド
> `32,33,25,26,27,14,12` に TB6612FNG 制御 7 本を**基板に印刷されたピンの並び順**で割り当てており、
> 剥く前の連結ジャンプワイヤーを一直線に挿せます。ESP32-S3 は `configs/` のプリセットを使用してください。

@tbl-h12に、DCモーターをまとめます。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `dc.driver` | string | `"tb6612"` | モーターのドライバー（`motor_<名前>.py`） |
| `dc.pins.pwma` | int | `32` | 左モーターPWM |
| `dc.pins.ain2` | int | `33` | 左モーターIN2 |
| `dc.pins.ain1` | int | `25` | 左モーターIN1 |
| `dc.pins.stby` | int | `26` | TB6612 STBYピン |
| `dc.pins.bin1` | int | `27` | 右モーターIN1 |
| `dc.pins.bin2` | int | `14` | 右モーターIN2 |
| `dc.pins.pwmb` | int | `12` | 右モーターPWM |
| `dc.pwm_freq` | int | `1000` | PWM周波数 (Hz) |
| `dc.drive` | str | `"diff"` | 台車の種類（`drive_<名前>.py`）。今あるのは `diff`（左右 2 輪）だけ。変えると再起動 |
| `dc.max_linear` | float | `0.30` | duty 1.0に対応する直進速度 (m/s) |
| `dc.max_angular` | float | `1.50` | duty 1.0に対応する旋回速度 (rad/s) |
| `dc.max_lateral` | float | `0.0` | 横の速さの上限 (m/s)。横に動ける台車（`LATERAL`）だけ。`0` なら横に動かない |
| `dc.min_turning_radius` | float | `0.0` | 曲がれるいちばん小さい円の半径 (m)。その場で回れない台車だけ。`0` ならその場で回れる |
| `dc.wheel_radius` | float | `0.030` | 車輪半径 (m) |
| `dc.wheel_separation` | float | `0.130` | 車輪間距離（タイヤ中心間, m） |
| `dc.trim` | float | `0.0` | 直進の左右差の補正。右に寄るなら正、左に寄るなら負（0.01 = 1 %）。目安0.13 × 横ずれ (m) ÷ 走った距離 (m)²。[車輪の速度制御](/ja/architecture/design/mcu-flows/#車輪の状態を送るループと車輪の速度制御) |
| `dc.min_duty` | float | `0.0` | 回っている車輪のdutyの下限（止まりかけを防ぐ。`0` で無効、開ループのみ） |
| `dc.start_duty` | float | `0.0` | 停止から・逆転時のキックduty（静止摩擦を破る。`0` で無効、開ループのみ） |
| `dc.kick_ms` | int | `150` | キックを続ける時間 (ms) |
| `dc.speed_control` | bool | `true` | `encoder_drive` のとき車輪の速度制御（PI）を使う |
| `dc.speed_kp` | float | `2.0` | 速度誤差1 m/sあたりのduty |
| `dc.speed_ki` | float | `15.0` | 誤差の積分1 mあたりのduty |
| `dc.speed_i_max` | float | `0.6` | 積分の上限（エンコーダー故障時に出せるdutyの上限） |
| `dc.brake` | bool | `true` | 停止をショートブレーキで行う（`false` で惰性停止） |
| `dc.invert_left` | bool | `false` | 左モーター回転方向反転 |
| `dc.invert_right` | bool | `false` | 右モーター回転方向反転 |
| `dc.cmd_timeout` | float | `0.5` | 指令のタイムアウト (s) |

: DCモーター {#tbl-h12}

### エンコーダー / オドメトリー

@tbl-e12に、エンコーダー / オドメトリーをまとめます。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `encoder.driver` | string | `"irq"` | エンコーダーのドライバー（`encoder_<名前>.py`） |
| `encoder.left.a` | int | `19` | 左エンコーダーA相ピン |
| `encoder.left.b` | int | `21` | 左エンコーダーB相ピン |
| `encoder.right.a` | int | `22` | 右エンコーダーA相ピン |
| `encoder.right.b` | int | `23` | 右エンコーダーB相ピン |
| `encoder.<車輪の名前>` | object | なし | 左右2輪でない台車の、車輪ごとのエンコーダー（`a`・`b`）。名前は台車の `WHEELS`。マイコンが `/odom` を送る |
| `encoder.cpr` | int | `1440` | 車輪1回転あたりのカウント数 |
| `encoder.publish_rate` | float | `20.0` | `/odom`・車輪の `/joint_states` 送信レート (Hz)。速度制御の周期も同じ |
| `encoder.odom_frame` | string | `"odom"` | odomのframe_id |
| `encoder.base_frame` | string | `"base_link"` | child_frame_id |
| `encoder.covariance.pose_xx` | float | `0.001` | x位置分散 (m²) |
| `encoder.covariance.pose_yy` | float | `0.001` | y位置分散 (m²) |
| `encoder.covariance.pose_aa` | float | `0.001` | yaw分散 (rad²) |
| `encoder.covariance.twist_vv` | float | `0.001` | 線速度分散 ((m/s)²) |
| `encoder.covariance.twist_ww` | float | `0.001` | 角速度分散 ((rad/s)²) |

: エンコーダー / オドメトリー {#tbl-e12}

> `encoder.odom_frame` 以降は、マイコンが送る `/odom` に使います（`odom.py`）。`/mobile_robot_info` でも送り、smabo-rosの `odom_source:=ros` が使います。

### LiDAR

@tbl-m69に、LiDARをまとめます。

| キー | 型 | デフォルト | 説明 |
|---|---|---|---|
| `lidar.driver` | string | `"ld06"` | LiDARのドライバー（`lidar_<名前>.py`） |
| `lidar.uart` | int | `2` | UART番号 |
| `lidar.rx` | int | `4` | マイコンのRXピン（LiDARのTXをつなぐ） |
| `lidar.tx` | int | `0` | マイコンのTXピン（配線しない。UARTが既定のTXピンを使わないように指定） |
| `lidar.baud` | int | `230400` | ボーレート |
| `lidar.frame_id` | string | `"laser"` | `/scan` のframe_id（smabo_descriptionのLiDARのframeと同じ） |
| `lidar.bins` | int | `360` | `ranges` の個数（1ビン ≈ 1°） |
| `lidar.range_min` | float | `0.05` | 最小距離 (m) |
| `lidar.range_max` | float | `12.0` | 最大距離 (m) |
| `lidar.clockwise` | bool | `true` | LiDARの角度が時計回り（LD06 / LD19 / YDLIDAR系） |
| `lidar.angle_offset` | float | `0.0` | ロボットの角度 = （時計回りなら −生の角度） + `angle_offset`（deg、反時計回りが正）。正面の物が左（+90°）に出るなら −90 |
| `lidar.x`・`lidar.y` | float | なし（0） | `base_link` から見たLiDARの位置 (m)。中心以外に付けたときに書く |
| `lidar.z` | float | なし（0） | 床からのLiDARの高さ (m) |
| `sensors.<name>` | object | なし | 自分で足したセンサー（`driver`・`x`・`y`・`z`・`yaw_deg`・`pitch_deg`・`max_range` など）。項目はsmabo-mcuのREADME |
| `batteries.<name>` | object | なし | 電池（`driver`・`pin`・`divider`・`full`・`empty`・`rate`）。名前が `/battery_state` の `location` になる |
| `body` | object | なし | 本体の大きさ（`front`・`back`・`left`・`right`、`base_link` から端までm）。変えたときに書く |

: LiDAR {#tbl-m69}
