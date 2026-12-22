---
title: "つなぐときの流れ"
description: "コンポーネントがサーバーにつないでから、データが流れ始めるまでの流れと、名前の決まりです。"
---

<div class="points">

**要旨**

- つなぐ相手は選ばないが、名前・トピック・メッセージの形には決まりがある。

</div>

## つなぐときの流れ

どのプログラムも、同じアドレス `ws://<スマホ>:9090` につなぎます。サーバーは、つないできたのがsmaboのプログラムか自作のプログラムかを区別しません。
その代わり、どのプログラムも同じ決まりに合わせます（[決まっていることと、自由なこと](#決まっていることと自由なこと)）。

1. 送るトピックを `advertise`、読むトピックを `subscribe` する。申し込んだトピックだけが届く。
2. `/hello` を1回publishする：`{"client": 名前, "version": x.y.z, "protocol": N, "http_port": P}`。`http_port` は設定のREST APIの番号で、なければ省く。
3. サーバーは、つながった直後に `/server/info` を送る。プロトコル番号が違えば、サーバーと各クライアントの両方が警告する。
4. ロボットの機器は、自分が動かせるものを `/joint_info`・`/mobile_robot_info`・`/sensor_info` で知らせる（[ロボットの機器](/architecture/design/routing/#ロボットの機器)）。
5. 人が操縦する画面は、`{"op":"control","action":"join"}` を送る（[操作権](/architecture/design/routing/#操作権同時に操縦できるのは1つのブラウザーだけ)）。

サーバーは5秒ごとにWebSocketのpingを送るので、電源を切ったESP32もおよそ10秒で切断として検知します（@fig-j17）。

<pre class="mermaid">
sequenceDiagram
    participant c asつなぐプログラム
    participant srv asサーバー（smabo-app）

    c-&gt;&gt;srv: ws://スマホ:9090に接続
    srv-&gt;&gt;c: /server/info（サーバーのプロトコル番号と版）
    c-&gt;&gt;srv: advertise / subscribe
    c-&gt;&gt;srv: /hello（名前・版・プロトコル番号）
    Note over srv: 番号が違えば警告する
    optロボットの機器
        c-&gt;&gt;srv: /joint_info・/mobile_robot_info・/sensor_info
    end
    opt人が操縦する画面
        c-&gt;&gt;srv: controlのjoin
    end
</pre>

: つなぐときの流れ {#fig-j17}

### 例: ESP32をつなぐとき

両手（サーボ2つ）、エンコーダー付きの車輪、LiDARを付けたsmaboを例にします。
スマホ（サーバー）とsmabo-webは、もうつながっているものとします。

すべて、最初につないだ1本のWebSocketの中を流れます。`/wheel_vels` などはURLのパスではなく、メッセージの中に書く名前です。
1つのメッセージで1つのトピックのことだけを伝え、何をしたいかは `op` に書きます（@tbl-n81）。

| `op` | 意味 | 回数 |
|---|---|---|
| `advertise` | このトピックをこれから送る（予告） | つないだときに、トピックごとに1回 |
| `subscribe` | このトピックを受け取りたい（申し込み） | つないだときに、トピックごとに1回 |
| `publish` | このトピックでデータを送る | 送るたび |

: opの種類 {#tbl-n81}

「送る」「受け取る」は、ESP32から見た向きです。サーバーは、`subscribe` している相手にだけ配ります（@tbl-m66）。

| トピック | ESP32の登録 | 流れ |
|---|---|---|
| `/joint_states`（関節の角度） | `advertise` | ESP32 → サーバー → 申し込んだsmabo-app |
| `/scan`（まわりの距離） | `advertise` | ESP32 → サーバー → 申し込んだsmabo-web |
| `/cmd_vel`（走行の指令） | `subscribe` | smabo-web → サーバー → 申し込んだESP32 |

: ESP32が登録するトピック {#tbl-m66}

#### 全体の流れ

「サーバー」はsmabo-appの中で動いているもの、「smabo-app」は顔やセンサーの部分です。どちらも同じスマホの中にあります（@fig-k89）。

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-esp32
    participant srv asサーバー
    participant app as smabo-app
    participant web as smabo-web

    Note over esp,web: ① 接続する
    esp-&gt;&gt;srv: ws://スマホ:9090に接続
    srv-&gt;&gt;esp: 接続を受け付ける
    srv-&gt;&gt;esp: /server/info&lt;br/&gt;（プロトコル番号7）
    Note over esp,web: ② 送るトピックを予告する（advertise、10通）
    esp-&gt;&gt;srv: advertise /config
    esp-&gt;&gt;srv: advertise /joint_info
    esp-&gt;&gt;srv: advertise /mobile_robot_info
    esp-&gt;&gt;srv: advertise /sensor_info
    esp-&gt;&gt;srv: advertise /wheel_vels
    esp-&gt;&gt;srv: advertise /joint_states
    esp-&gt;&gt;srv: advertise /scan
    esp-&gt;&gt;srv: advertise /range
    esp-&gt;&gt;srv: advertise /pong
    esp-&gt;&gt;srv: advertise /hello
    Note over esp,web: ③ 受け取るトピックを申し込む（subscribe、4通）
    esp-&gt;&gt;srv: subscribe /cmd_vel
    esp-&gt;&gt;srv: subscribe /joint_trajectory
    esp-&gt;&gt;srv: subscribe /ping
    esp-&gt;&gt;srv: subscribe /server/info
    Note over esp,web: ④ 名乗って、自分の情報を知らせる（publish、5通）
    esp-&gt;&gt;srv: /hello&lt;br/&gt;（smabo-esp32、7、80番）
    Note over srv: 番号が同じか確かめる
    esp-&gt;&gt;srv: /joint_info&lt;br/&gt;（left_hand・right_hand）
    Note over srv: ロボットの機器として扱う
    srv-&gt;&gt;app: /joint_info
    srv-&gt;&gt;web: /joint_info
    esp-&gt;&gt;srv: /mobile_robot_info&lt;br/&gt;（車輪の間隔0.13 mなど）
    srv-&gt;&gt;web: /mobile_robot_info
    esp-&gt;&gt;srv: /sensor_info&lt;br/&gt;（laserの位置と向き）
    Note over srv: 障害物の計算に使う
    esp-&gt;&gt;srv: /config&lt;br/&gt;（設定、Wi-Fiを除く）
    srv-&gt;&gt;web: /config
    srv-&gt;&gt;app: /server/clients&lt;br/&gt;（ESP32が増えた）
    srv-&gt;&gt;web: /server/clients&lt;br/&gt;（ESP32が増えた）
    Note over esp,web: ⑤ 測った値を送り続ける
    loop 1秒に20回
    esp-&gt;&gt;srv: /wheel_vels（左0、右0）
    Note over srv: 積分して位置にする
    srv-&gt;&gt;web: /odom
    srv-&gt;&gt;web: /wheel_vels
    end
    loop 1秒に20回
    esp-&gt;&gt;srv: /joint_states&lt;br/&gt;（関節の角度）
    srv-&gt;&gt;app: /joint_states
    end
    loop LiDARが1周するたび
    esp-&gt;&gt;srv: /scan&lt;br/&gt;（まわりの距離）
    srv-&gt;&gt;web: /scan
    end
    opt画面で接続の確認を押したとき
    web-&gt;&gt;srv: /ping
    srv-&gt;&gt;esp: /ping
    esp-&gt;&gt;srv: /pong
    srv-&gt;&gt;web: /pong
    end
    Note over esp,web: ⑥ 走る（ジョイスティックを前へ）
    web-&gt;&gt;srv: /cmd_vel（前へ0.1 m/s）
    Note over srv: 空いているので操作権を渡す
    srv-&gt;&gt;web: controlのnotice（あなたが操作中）
    srv-&gt;&gt;esp: /cmd_vel（前へ0.1 m/s）
    loop倒している間、0.08秒ごと
    web-&gt;&gt;srv: /cmd_vel（前へ0.1 m/s）
    srv-&gt;&gt;esp: /cmd_vel（前へ0.1 m/s）
    Note over esp: 車輪を回す
    esp-&gt;&gt;srv: /wheel_vels&lt;br/&gt;（左0.1、右0.1、0.05秒）
    srv-&gt;&gt;web: /odom（前へ0.005 mずつ進む）
    srv-&gt;&gt;web: /wheel_vels
    end
    Note over esp,web: ⑦ 止まる（ジョイスティックを離す）
    web-&gt;&gt;srv: /cmd_vel（速度0）
    srv-&gt;&gt;esp: /cmd_vel（速度0）
    Note over esp: 止まる&lt;br/&gt;（指令が&lt;br/&gt;dc.cmd_timeoutの間&lt;br/&gt;途切れても止まる）
    Note over esp,web: ⑧ ESP32の電源を切る
    Note over srv: 5秒ごとのpingに&lt;br/&gt;返事がなく、約10秒で&lt;br/&gt;切断とみなす
    Note over srv: 予告・申し込み・&lt;br/&gt;機器の情報を忘れる
    srv-&gt;&gt;app: /server/clients&lt;br/&gt;（ESP32が消えた）
    srv-&gt;&gt;web: /server/clients&lt;br/&gt;（ESP32が消えた）
</pre>

: 全体の流れ {#fig-k89}

- ①〜④でESP32が送るのは、全部で19通。Wi-Fiが切れてつなぎ直したときは、①から送り直す。
- `/range` は予告だけで、距離センサーを足していなければ値は送りません。
- `/sensor_info` は誰も申し込んでいないので、配らない。サーバーだけが使う。
- サーバーが配るのとESP32が送るのは同時に進むので、④の順番は少し前後する。
- 図では省いていますが、`/server/clients` は、機器が新しいトピックを初めて送ったときにも届く。

#### メッセージの中身

**① サーバーからの `/server/info`**

```json
{"op": "publish", "topic": "/server/info",
 "msg": {"protocol": 7, "server": "smabo-hub",
         "version": "0.4.0", "in_app": true}}
```

`protocol` が自分と同じ7なので、そのまま続けます。違えば警告を出します。
サーバーはつながった直後に送りますが、ESP32は待たずに申し込みを始めるので、届く順番は前後します。

**②③ 予告と申し込み**

中括弧1つが1通です。14通のうち、4通を載せます。

```json
{"op": "advertise", "topic": "/wheel_vels",
 "type": "smabo_interfaces/msg/WheelVels"}
{"op": "advertise", "topic": "/joint_states",
 "type": "sensor_msgs/msg/JointState"}
{"op": "subscribe", "topic": "/cmd_vel",
 "type": "geometry_msgs/msg/Twist"}
{"op": "subscribe", "topic": "/joint_trajectory",
 "type": "trajectory_msgs/msg/JointTrajectory"}
```

全部では、次のとおりです（@tbl-g78）。

| 種類 | トピック |
|---|---|
| 予告（`advertise`、10通） | `/hello`、`/joint_info`・`/mobile_robot_info`・`/sensor_info`（自分の情報）、`/wheel_vels`・`/joint_states`・`/scan`・`/range`（測った値）、`/config`（設定）、`/pong`（応答の確認） |
| 申し込み（`subscribe`、4通） | `/cmd_vel`（走行）、`/joint_trajectory`（サーボ）、`/ping`（応答の確認）、`/server/info` |

: つないだときに送るメッセージ {#tbl-g78}

**④ 名乗る（`/hello`）**

```json
{"op": "publish", "topic": "/hello",
 "msg": {"client": "smabo-esp32", "version": "0.3.0",
         "protocol": 7, "http_port": 80}}
```

`http_port` の80は、「設定を変えるときは、私の80番のREST APIに送ってください」という意味です。
ほかのプログラムの名乗り方は、次のとおりです（@tbl-n62）。

| プログラム | `/hello` の中身 |
|---|---|
| smabo-app | `{"client": "smabo-app", "version": "0.10.0", "protocol": 7, "http_port": 8081}` |
| smabo-web | `{"client": "smabo-web", "version": "0.10.0", "protocol": 7}`（REST APIを持たないので `http_port` はない） |

: プログラムごとの/helloの中身 {#tbl-n62}

**④ 自分が動かせるものを知らせる**

```json
{"op": "publish", "topic": "/joint_info",
 "msg": {"enabled": true, "joints": [
   {"name": "left_hand", "type": "revolute", "min": -1.5708, "max": 1.5708,
    "enabled": true, "reads_position": false, "has_home": true, "home": 0.0},
   {"name": "right_hand", "type": "revolute", "min": -1.5708, "max": 1.5708,
    "enabled": true, "reads_position": false, "has_home": true, "home": 0.0}]}}
{"op": "publish", "topic": "/mobile_robot_info",
 "msg": {"enabled": true, "measured": true,
         "max_linear": 0.3, "max_angular": 1.5,
         "wheel_separation": 0.13, "wheel_radius": 0.03,
         "odom_frame": "odom", "base_frame": "base_link"}}
{"op": "publish", "topic": "/sensor_info",
 "msg": {"sensors": [{"name": "laser", "x": 0.0, "y": 0.0, "yaw": 0.0}]}}
```

角度はrad、長さはm、速度はm/sとrad/sです（見やすいように角度を丸め、`covariance` を省いています）。
続けて、設定（Wi-Fiを除く）を `/config` で送ります。

ここまでで、サーバーはESP32をロボットの機器として扱い、つながっているものの一覧（`/server/clients`）に載せます。

```json
{"name": "smabo-esp32", "version": "0.3.0", "protocol": 7,
 "addr": "192.0.2.10", "http_port": 80,
 "since": 1797873675, "robot": true,
 "publishes": ["/config", "/hello", "/joint_info",
               "/mobile_robot_info", "/sensor_info"],
 "reads": ["/cmd_vel", "/joint_trajectory", "/ping", "/server/info"]}
```

`publishes` は、予告したものではなく、実際に送ったトピックです。

**⑥ 指令と測った値**

```json
{"op": "publish", "topic": "/cmd_vel",
 "msg": {"linear": {"x": 0.1, "y": 0, "z": 0},
         "angular": {"x": 0, "y": 0, "z": 0}}}
{"op": "publish", "topic": "/wheel_vels",
 "msg": {"left": 0.1, "right": 0.1, "dt": 0.05}}
```

トピックごとの送り手と受け手、項目の意味は、[トピックとメッセージ](/architecture/design/topics/)にあります。

### 決まっていることと、自由なこと

サーバーは、つなぐ相手を制限しません。ただし、**何でもよいわけではありません**。

名前は、送る側と受け取る側の約束です。何という名前かよりも、両方が同じ名前・同じ形を使うことが大事です。
smaboが使っている名前は、すでに決まった約束なので、それに合わせます（@tbl-j80）。

| 項目 | 決まり | 合わせないと |
|---|---|---|
| つなぐ先 | `ws://<スマホ>:9090` | つながらない |
| メッセージの形 | `op`・`topic`・`msg` のJSON | サーバーが捨てる |
| smaboのトピック | 名前・型・単位を[トピックとメッセージ](/architecture/design/topics/)に合わせる | 相手が読めない。違う動きをすることもある |
| プロトコル番号 | サーバーと同じ番号 | 警告が出る。動く保証がない |
| 名前 | [名前の決まり](#名前の決まり)に合わせる | 設定が別の機器に届く、設定画面が使えない |

: 決まっていることと、自由なこと {#tbl-j80}

自由に決めてよいのは、自分で作ったプログラムの名前と、自分のプログラムどうしで使う独自のトピックです。どちらも、smaboが使っている名前は避けます。

この決まりは、間違いを防ぐための約束です。サーバーは強制しないので、悪意のある操作は防げません。信頼できるWi-Fiの中で使います（[セキュリティー](/architecture/design/security/)）。

### 名前の決まり

`/hello` の名前は、**設定の宛先を選ぶ目印**です。登録は要りませんが、次の決まりを守ります。

1. **smabo の名前は、ほかのプログラムでは使わない。** `smabo-app`・`smabo-web`・`smabo-esp32`・`smabo-ros-bridge` の4つ。
2. **ESP32 の代わりになる機器は、`smabo-esp32` と名乗る。** smabo-webの設定画面は、この名前の相手を探す。設定のREST APIも、ESP32と同じ形にする。設定画面を使わないなら、ほかの名前でよい。
3. **設定の REST API を持つものどうしで、名前を重ねない。** 重なると、設定は最後につないだほうへ届く。smabo-webはREST APIを持たないので、いくつ開いてもよい。
4. **名前は変えない。** 起動するたびに変わると、宛先として使えない。
5. **小文字の英数字とハイフンで付ける**（例： `my-robot-arm`）。`/devices/<名前>/…` のURLに入るため。

サーバーは、守られているかを確かめません。守らなくてもつながりますが、設定の宛先が決まらなくなります。

名前を使うのは、次の3か所だけです。トピックの送受信、走行やサーボ、ロボットの機器としての扱いは、名前では変わりません（@tbl-h28）。

| 使う所 | 内容 |
|---|---|
| 表示 | smabo-webの「接続」と、サーバーのログに出る。`/hello` を送らなければ、IPアドレスが出る |
| 設定の中継先 | `/devices/<名前>/…` で、その名前のプログラムのREST APIに届く（[設定の中継](/architecture/design/config-relay/#設定の中継)） |
| プロトコル番号の警告 | 番号の違うプログラムの名前を出す |

: 名前の決まり {#tbl-h28}

サーバーは、つながっているものの一覧を `/server/clients` で配ります（項目は[/server/clients](/architecture/design/topics/#serverclients)）。
