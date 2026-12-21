---
title: "通信のしくみ"
description: "部品がどうつながり、指令とデータがどこを通るかの説明です。"
---

<div class="points">

**要点**

- つなぐ先はスマホのサーバー（`ws://<スマホ>:9090`）の 1 か所だけ。どのプログラムも同じアドレスにつなぎ、同じように扱われる。
- データは WebSocket、設定は REST（HTTP）、カメラの映像は WebRTC で送る。
- 誰に届くかは、受け取る側が申し込んで決める。サーバーは、申し込んだ全員に配る。
- つなぐ相手は選ばないが、名前・トピック・メッセージの形には決まりがある。
- 操縦できるブラウザは 1 つだけ。停止は誰からでも通る。

</div>

## 全体の形

<pre class="mermaid">
graph TB
    app{{"smabo-app（サーバー・顔・センサ）　ws://スマホ:9090"}}
    web["smabo-web（制御UI）"]
    esp32["smabo-esp32（アクチュエータ／センサ）"]
    mcp["MCP に対応した外のアプリ（任意）"]
    ros["外部のプログラム（例: smabo-ros、任意）"]
    llm["LLM のサービス（任意）"]

    web &lt;--&gt; |"WS"| app
    esp32 &lt;--&gt; |"WS"| app
    web -.-&gt; |"HTTP /devices/&lt;名前&gt;/…"| app
    mcp -.-&gt; |"HTTP /mcp"| app
    ros &lt;--&gt; |"WS"| app
    app -.-&gt; |"REST /config /mode（中継）"| esp32
    app -.-&gt; |"HTTP（会話・音声認識）"| llm
</pre>

smabo は、スマホの **smabo-app** がサーバーを兼ね、ほかのコンポーネントが WebSocket クライアントとして
つなぐ**ハブ&スポーク構成**です。各コンポーネントはサーバー（スマホ）の宛先だけを知っていればよく、
相互の直接接続は持ちません（設定系の REST もサーバーが中継します）。

基本機能（走行・アーム・表情・発話・オドメトリ・LiDAR の表示・設定・カメラ映像・音声認識・画像処理）は、
smabo-app と smabo-esp32 だけで動きます。LLM との会話は、これに LLM のサービス（クラウドか、PC のローカル LLM）を足して使います。Nav2・MoveIt2 など ROS 2 が必要な機能を使うときだけ、
PC で **smabo-ros** を動かし、サーバーにつなぎます。

smabo-ros は、サーバーにつなぐ外部のプログラムの 1 つの例です。決まりと安全の仕組みはサーバーとプロトコルにあるので、
ほかのプログラムも同じ方法でつなげます。ESP32 以外の機器も、自分が動かせるものを知らせれば、ロボットを動かす機器になれます
（[関節と移動ロボットの共通の情報](/architecture/design/robot-info/#しくみ)）。

## 通信の決まり

| 項目 | 内容 |
|---|---|
| プロトコル | RFC 6455 WebSocket、UTF-8 JSON（rosbridge v2.0 互換）、1 メッセージ = 1 フレーム |
| 待受 | smabo-app のサーバーが `:9090` の **`/` 1 か所**で待ち受ける。同じポートの HTTP で smabo-web の画面と `/devices/…`、音声認識の設定（`/speech/config`）、ツールに許可すること（`/tools/config`）、LLM の設定と会話（`/llm/…`）、MCP サーバー（`/mcp`）も配る。mDNS で `smabo-app.local` として見つかる |
| 接続手順 | 接続 → 送るトピックを `advertise`、読むトピックを `subscribe` → `/hello` を 1 回送る → `publish`（[つなぐときの流れ](#つなぐときの流れ)） |
| 設定系 | ESP32（`:80`）とスマホ（`:8081`）がそれぞれ REST API を持つ。smabo-web はサーバーの `/devices/smabo-esp32/…`・`/devices/smabo-app/…` へ送り、サーバーが機器へ**中継**する |
| 認証 | なし（信頼済み LAN 内利用前提）。同じ Wi-Fi にいる機器なら、どれでもつながる |
| 接続元の確認 | ブラウザのページは、LAN の中で開いたもの（`Origin` が LAN のアドレスか名前）だけを受け付ける。ほかのサイトのページや、`Host` が LAN の名前でない接続（DNS リバインディング）は 403。WebSocket・REST・MCP のすべてと、ESP32・スマホ・smabo-ros の REST・rosbridge に共通（[セキュリティ](/architecture/design/security/#前提と表の見方)） |

## つなぐときの流れ

どのプログラムも、同じアドレス `ws://<スマホ>:9090` につなぎます。サーバーは、つないできたのが smabo のプログラムか自作のプログラムかを区別しません。
その代わり、どのプログラムも同じ決まりに合わせます（[決まっていることと、自由なこと](#決まっていることと自由なこと)）。

1. 送るトピックを `advertise`、読むトピックを `subscribe` する。申し込んだトピックだけが届く。
2. `/hello` を 1 回 publish する：`{"client": 名前, "version": x.y.z, "protocol": N, "http_port": P}`。`http_port` は設定の REST API の番号で、なければ省く。
3. サーバーは、つながった直後に `/server/info` を送る。プロトコル番号が違えば、サーバーと各クライアントの両方が警告する。
4. ロボットの機器は、自分が動かせるものを `/joint_info`・`/mobile_robot_info`・`/sensor_info` で知らせる（[ロボットの機器](#ロボットの機器)）。
5. 人が操縦する画面は、`{"op":"control","action":"join"}` を送る（[操作権](#操作権同時に操縦できるのは-1-つのブラウザだけ)）。

サーバーは 5 秒ごとに WebSocket の ping を送るので、電源を切った ESP32 もおよそ 10 秒で切断として検知します。

<pre class="mermaid">
sequenceDiagram
    participant c as つなぐプログラム
    participant srv as サーバー（smabo-app）

    c-&gt;&gt;srv: ws://スマホ:9090 に接続
    srv-&gt;&gt;c: /server/info（サーバーのプロトコル番号と版）
    c-&gt;&gt;srv: advertise / subscribe
    c-&gt;&gt;srv: /hello（名前・版・プロトコル番号）
    Note over srv: 番号が違えば警告する
    opt ロボットの機器
        c-&gt;&gt;srv: /joint_info・/mobile_robot_info・/sensor_info
    end
    opt 人が操縦する画面
        c-&gt;&gt;srv: control の join
    end
</pre>

### 例: ESP32 をつなぐとき

両手（サーボ 2 つ）、エンコーダー付きの車輪、LiDAR を付けた smabo を例にします。
スマホ（サーバー）と smabo-web は、もうつながっているものとします。

すべて、最初につないだ 1 本の WebSocket の中を流れます。`/wheel_vels` などは URL のパスではなく、メッセージの中に書く名前です。
1 つのメッセージで 1 つのトピックのことだけを伝え、何をしたいかは `op` に書きます。

| `op` | 意味 | 回数 |
|---|---|---|
| `advertise` | このトピックをこれから送る（予告） | つないだときに、トピックごとに 1 回 |
| `subscribe` | このトピックを受け取りたい（申し込み） | つないだときに、トピックごとに 1 回 |
| `publish` | このトピックでデータを送る | 送るたび |

「送る」「受け取る」は、ESP32 から見た向きです。サーバーは、`subscribe` している相手にだけ配ります。

| トピック | ESP32 の登録 | 流れ |
|---|---|---|
| `/joint_states`（関節の角度） | `advertise` | ESP32 → サーバー → 申し込んだ smabo-app |
| `/scan`（まわりの距離） | `advertise` | ESP32 → サーバー → 申し込んだ smabo-web |
| `/cmd_vel`（走行の指令） | `subscribe` | smabo-web → サーバー → 申し込んだ ESP32 |

#### 全体の流れ

「サーバー」は smabo-app の中で動いているもの、「smabo-app」は顔やセンサーの部分です。どちらも同じスマホの中にあります。

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-esp32
    participant srv as サーバー
    participant app as smabo-app
    participant web as smabo-web

    Note over esp,web: ① 接続する
    esp-&gt;&gt;srv: ws://スマホ:9090 に接続
    srv-&gt;&gt;esp: 接続を受け付ける
    srv-&gt;&gt;esp: /server/info&lt;br/&gt;（プロトコル番号 7）
    Note over esp,web: ② 送るトピックを予告する（advertise、10 通）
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
    Note over esp,web: ③ 受け取るトピックを申し込む（subscribe、4 通）
    esp-&gt;&gt;srv: subscribe /cmd_vel
    esp-&gt;&gt;srv: subscribe /joint_trajectory
    esp-&gt;&gt;srv: subscribe /ping
    esp-&gt;&gt;srv: subscribe /server/info
    Note over esp,web: ④ 名乗って、自分の情報を知らせる（publish、5 通）
    esp-&gt;&gt;srv: /hello&lt;br/&gt;（smabo-esp32、7、80 番）
    Note over srv: 番号が同じか確かめる
    esp-&gt;&gt;srv: /joint_info&lt;br/&gt;（left_hand・right_hand）
    Note over srv: ロボットの機器として扱う
    srv-&gt;&gt;app: /joint_info
    srv-&gt;&gt;web: /joint_info
    esp-&gt;&gt;srv: /mobile_robot_info&lt;br/&gt;（車輪の間隔 0.13 m など）
    srv-&gt;&gt;web: /mobile_robot_info
    esp-&gt;&gt;srv: /sensor_info&lt;br/&gt;（laser の位置と向き）
    Note over srv: 障害物の計算に使う
    esp-&gt;&gt;srv: /config&lt;br/&gt;（設定、Wi-Fi を除く）
    srv-&gt;&gt;web: /config
    srv-&gt;&gt;app: /server/clients&lt;br/&gt;（ESP32 が増えた）
    srv-&gt;&gt;web: /server/clients&lt;br/&gt;（ESP32 が増えた）
    Note over esp,web: ⑤ 測った値を送り続ける
    loop 1 秒に 20 回
    esp-&gt;&gt;srv: /wheel_vels（左 0、右 0）
    Note over srv: 積分して位置にする
    srv-&gt;&gt;web: /odom
    srv-&gt;&gt;web: /wheel_vels
    end
    loop 1 秒に 20 回
    esp-&gt;&gt;srv: /joint_states&lt;br/&gt;（関節の角度）
    srv-&gt;&gt;app: /joint_states
    end
    loop LiDAR が 1 周するたび
    esp-&gt;&gt;srv: /scan&lt;br/&gt;（まわりの距離）
    srv-&gt;&gt;web: /scan
    end
    opt 画面で接続の確認を押したとき
    web-&gt;&gt;srv: /ping
    srv-&gt;&gt;esp: /ping
    esp-&gt;&gt;srv: /pong
    srv-&gt;&gt;web: /pong
    end
    Note over esp,web: ⑥ 走る（ジョイスティックを前へ）
    web-&gt;&gt;srv: /cmd_vel（前へ 0.1 m/s）
    Note over srv: 空いているので操作権を渡す
    srv-&gt;&gt;web: control の notice（あなたが操作中）
    srv-&gt;&gt;esp: /cmd_vel（前へ 0.1 m/s）
    loop 倒している間、0.08 秒ごと
    web-&gt;&gt;srv: /cmd_vel（前へ 0.1 m/s）
    srv-&gt;&gt;esp: /cmd_vel（前へ 0.1 m/s）
    Note over esp: 車輪を回す
    esp-&gt;&gt;srv: /wheel_vels&lt;br/&gt;（左 0.1、右 0.1、0.05 秒）
    srv-&gt;&gt;web: /odom（前へ 0.005 m ずつ進む）
    srv-&gt;&gt;web: /wheel_vels
    end
    Note over esp,web: ⑦ 止まる（ジョイスティックを離す）
    web-&gt;&gt;srv: /cmd_vel（速度 0）
    srv-&gt;&gt;esp: /cmd_vel（速度 0）
    Note over esp: 止まる&lt;br/&gt;（指令が 0.5 秒&lt;br/&gt;途切れても止まる）
    Note over esp,web: ⑧ ESP32 の電源を切る
    Note over srv: 5 秒ごとの ping に&lt;br/&gt;返事がなく、約 10 秒で&lt;br/&gt;切断とみなす
    Note over srv: 予告・申し込み・&lt;br/&gt;機器の情報を忘れる
    srv-&gt;&gt;app: /server/clients&lt;br/&gt;（ESP32 が消えた）
    srv-&gt;&gt;web: /server/clients&lt;br/&gt;（ESP32 が消えた）
</pre>

- ①〜④で ESP32 が送るのは、全部で 19 通です。Wi-Fi が切れてつなぎ直したときは、①から送り直します。
- `/range` は予告だけで、距離センサーを足していなければ値は送りません。
- `/sensor_info` は誰も申し込んでいないので、配りません。サーバーだけが使います。
- サーバーが配るのと ESP32 が送るのは同時に進むので、④の順番は少し前後します。
- 図では省いていますが、`/server/clients` は、機器が新しいトピックを初めて送ったときにも届きます。

#### メッセージの中身

**① サーバーからの `/server/info`**

```json
{"op": "publish", "topic": "/server/info",
 "msg": {"protocol": 7, "server": "smabo-hub",
         "version": "0.4.0", "in_app": true}}
```

`protocol` が自分と同じ 7 なので、そのまま続けます。違えば警告を出します。
サーバーはつながった直後に送りますが、ESP32 は待たずに申し込みを始めるので、届く順番は前後します。

**②③ 予告と申し込み**

中括弧 1 つが 1 通です。14 通のうち、4 通を載せます。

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

全部では、次のとおりです。

| 種類 | トピック |
|---|---|
| 予告（`advertise`、10 通） | `/hello`、`/joint_info`・`/mobile_robot_info`・`/sensor_info`（自分の情報）、`/wheel_vels`・`/joint_states`・`/scan`・`/range`（測った値）、`/config`（設定）、`/pong`（応答の確認） |
| 申し込み（`subscribe`、4 通） | `/cmd_vel`（走行）、`/joint_trajectory`（サーボ）、`/ping`（応答の確認）、`/server/info` |

**④ 名乗る（`/hello`）**

```json
{"op": "publish", "topic": "/hello",
 "msg": {"client": "smabo-esp32", "version": "0.3.0",
         "protocol": 7, "http_port": 80}}
```

`http_port` の 80 は、「設定を変えるときは、私の 80 番の REST API に送ってください」という意味です。
ほかのプログラムの名乗り方は、次のとおりです。

| プログラム | `/hello` の中身 |
|---|---|
| smabo-app | `{"client": "smabo-app", "version": "0.10.0", "protocol": 7, "http_port": 8081}` |
| smabo-web | `{"client": "smabo-web", "version": "0.10.0", "protocol": 7}`（REST API を持たないので `http_port` はない） |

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

角度は rad、長さは m、速度は m/s と rad/s です（見やすいように角度を丸め、`covariance` を省いています）。
続けて、設定（Wi-Fi を除く）を `/config` で送ります。

ここまでで、サーバーは ESP32 をロボットの機器として扱い、つながっているものの一覧（`/server/clients`）に載せます。

```json
{"name": "smabo-esp32", "version": "0.3.0", "protocol": 7,
 "addr": "192.168.1.50", "http_port": 80,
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

トピックごとの送り手と受け手は[トピック一覧](/architecture/design/topics/)、項目の意味は[メッセージの形](/architecture/design/messages/)にあります。

### 決まっていることと、自由なこと

サーバーは、つなぐ相手を制限しません。ただし、**何でもよいわけではありません**。

名前は、送る側と受け取る側の約束です。何という名前かよりも、両方が同じ名前・同じ形を使うことが大事です。
smabo が使っている名前は、すでに決まった約束なので、それに合わせます。

| 項目 | 決まり | 合わせないと |
|---|---|---|
| つなぐ先 | `ws://<スマホ>:9090` | つながらない |
| メッセージの形 | `op`・`topic`・`msg` の JSON | サーバーが捨てる |
| smabo のトピック | 名前・型・単位を[トピック一覧](/architecture/design/topics/)と[メッセージの形](/architecture/design/messages/)に合わせる | 相手が読めない。違う動きをすることもある |
| プロトコル番号 | サーバーと同じ番号 | 警告が出る。動く保証がない |
| 名前 | [名前の決まり](#名前の決まり)に合わせる | 設定が別の機器に届く、設定画面が使えない |

自由に決めてよいのは、自分で作ったプログラムの名前と、自分のプログラムどうしで使う独自のトピックです。どちらも、smabo が使っている名前は避けます。

この決まりは、間違いを防ぐための約束です。サーバーは強制しないので、悪意のある操作は防げません。信頼できる Wi-Fi の中で使います（[セキュリティ](/architecture/design/security/)）。

### 名前の決まり

`/hello` の名前は、**設定の宛先を選ぶ目印**です。登録は要りませんが、次の決まりを守ります。

1. **smabo の名前は、ほかのプログラムでは使わない。** `smabo-app`・`smabo-web`・`smabo-esp32`・`smabo-ros-bridge` の 4 つ。
2. **ESP32 の代わりになる機器は、`smabo-esp32` と名乗る。** smabo-web の設定画面は、この名前の相手を探す。設定の REST API も、ESP32 と同じ形にする。設定画面を使わないなら、ほかの名前でよい。
3. **設定の REST API を持つものどうしで、名前を重ねない。** 重なると、設定は最後につないだほうに届く。smabo-web は REST API を持たないので、いくつ開いてもよい。
4. **名前は変えない。** 起動するたびに変わると、宛先として使えない。
5. **小文字の英数字とハイフンで付ける**（例: `my-robot-arm`）。`/devices/<名前>/…` の URL に入るため。

サーバーは、守られているかを確かめません。守らなくてもつながりますが、設定の宛先が決まらなくなります。

名前を使うのは、次の 3 か所だけです。トピックの送受信、走行やサーボ、ロボットの機器としての扱いは、名前では変わりません。

| 使う所 | 内容 |
|---|---|
| 表示 | smabo-web の「接続」と、サーバーのログに出る。`/hello` を送らなければ、IP アドレスが出る |
| 設定の中継先 | `/devices/<名前>/…` で、その名前のプログラムの REST API に届く（[設定の中継](#設定の中継)） |
| プロトコル番号の警告 | 番号の違うプログラムの名前を出す |

サーバーは、つながっているものの一覧を `/server/clients` で配ります（名前・版・アドレス・つないだ時刻・送ったトピックと受け取っているトピック・ロボットの機器か）。

## 自分で作ったプログラム

smabo のプログラムと同じアドレスにつなぎ、同じトピックを使えます。独自のトピックも通るので、自作のプログラムどうしでもやり取りできます。
作り方とテンプレートは、[外部のプログラムの作り方](/architecture/design/external-programs/)にあります。

どのプログラムにも、次の決まりがあります。

| トピック | 決まり |
|---|---|
| `/server/info`・`/server/clients`・`/tools/call`・`/tools/cancel`・`/tools/status`・`/llm/response`・`/camera/snapshot` | サーバーだけが送る。ほかが送ると捨てる |
| `/hello`・`/tools/list`・`/tools/result`・`/llm/prompt`・`/camera/snapshot/result` | サーバーだけが受け取る。申し込んでも届かない |
| スマホの設定で「外部に送らない」と選んだもの（例: `/speech_to_text`） | control の `join` を送った画面にだけ届く |

## サーバーの振り分け

誰に届くかは、受け取る側が決めます。サーバーは、届いたトピックを、`subscribe` で申し込んだ全員に配ります。送り手自身には戻しません（`smabo_hub` の `router.dart`）。

<pre class="mermaid">
flowchart TD
    p["トピックが届く"] --&gt; a{"サーバーだけが&lt;br/&gt;送るものか"}
    a -- "はい" --&gt; x["捨てる"]
    a -- "いいえ" --&gt; c{"操縦する画面からの&lt;br/&gt;走行・サーボの指令か"}
    c -- "はい" --&gt; o{"操作権があるか"}
    o -- "いいえ" --&gt; x
    o -- "はい" --&gt; d["申し込んだ全員に配る"]
    c -- "いいえ" --&gt; d
</pre>

- `/cmd_vel` などの指令も同じように配るので、どのプログラムも、誰が送った指令でも読める（操作権で止められた指令は届かない）。
- smabo のプログラムが使うトピックは、[トピック一覧](/architecture/design/topics/)にある。ほかのトピックも配る。

この形は、MQTT のブローカーが、申し込んだ相手に配るのと同じ考え方です。

次のものは、配るほかに、サーバーが自分でも使います。

| トピック | サーバーがすること |
|---|---|
| `/hello` | 名前と版を `/server/clients` に載せ、プロトコル番号を確かめる |
| `/joint_info`・`/mobile_robot_info`・`/sensor_info` | 機器ごとの分を 1 つにまとめて配る |
| 機器の `/wheel_vels` | 積分して `/odom` を配る。機器が自分の `/odom` を送っていれば、作らない |
| 機器の `/joint_states`・`/odom`・`/scan`・`/range` | LLM のツールが、動いた量や障害物を知るために使う |
| `/speech/audio` | id を付けて、音声認識をするプログラムに渡す（[音声](/architecture/design/speech/)） |
| `/tools/list`・`/tools/result`・`/llm/prompt` | LLM とツールのために受け取る |

### ロボットの機器

サーバーは、`/joint_info`・`/mobile_robot_info`・`/sensor_info` のどれかを送った接続を、ロボットの機器として扱います（`robot.dart`）。ESP32 も、自作のプログラムも同じです。

この 3 つは、機器が自分のことを知らせる「お知らせ」で、機器の**仕様書**にあたります。指令や測った値を通すかどうかには使いません。
サーバーや画面が、位置を計算したり、動かせる範囲を示したり、障害物の場所を求めたりするために使います。

![お知らせは許可証ではなく仕様書。/cmd_vel で走る、/joint_trajectory で動かす、/scan・/range の値を配ることは、届く前からできる。届くと、/mobile_robot_info で位置の計算と LLM の走行、/joint_info でアームタブのつまみと LLM の関節の操作、/sensor_info で障害物の場所の正しい計算ができるようになる](/images/design_robot_parts.webp)

- 指令で実際に動くのは、機器の側でその機能がオンのときです。
- LLM が体を動かすには、smabo-web の設定の「ロボットを動かす」もオンにします。
- 3 つの中身は、[関節と移動ロボットの共通の情報](/architecture/design/robot-info/#しくみ)にあります。

サーバーが計算に使う `/wheel_vels`・`/odom`・`/joint_states`・`/scan`・`/range` は、機器が送ったものだけです。ほかのプログラムが送ったときは、申し込んだ相手に配るだけです。機器が切れると、その機器の情報は消えます。

<pre class="mermaid">
flowchart LR
    e1["smabo-esp32&lt;br/&gt;/mobile_robot_info を送った"] --&gt;|"/wheel_vels"| b{{"サーバー"}}
    p1["自作のプログラム&lt;br/&gt;（何も知らせていない）"] --&gt;|"/scan"| b
    b --&gt;|"/odom（計算に使う）"| w["申し込んだ全員"]
    b --&gt;|"/scan（配るだけ）"| w
</pre>

### 機器が複数あるとき

走行（`/cmd_vel`）とサーボ（`/joint_trajectory`）の指令は、つながっているすべての機器に届きます。機器は、自分に関係のない指令（持っていない関節など）を無視します。

## 操作権（同時に操縦できるのは 1 つのブラウザだけ）

複数の smabo-web（タブ・人）が同時にロボットを見られますが、走行（`/cmd_vel`）とアーム
（`/joint_trajectory`）を送れるのは、その時点で**操作権を持つ 1 つのブラウザ**だけです
（`smabo_hub` の `control.dart`）。2 つのジョイスティックが互いの指令を打ち消し合うのを防ぎます。

- 対象は、control の `join` を送った画面。smabo-web はつなぐたびに送る。
- 誰も操作権を持っていなければ、最初に走行かアームの指令を送ったブラウザが、そのまま操作権を得る。
- 誰かが持っている間、ほかのブラウザの指令は捨てられる。ほかのブラウザには「〇〇が操作中です」と「操作を引き継ぐ」ボタン（`{"op":"control","action":"claim"}`）が出て、押すとすぐ操作権が移る。
- 停止（速度 0 の `/cmd_vel`）は誰からでも通る（操作権は取らない）。
- 操作権は `{"op":"control","action":"release"}`、タブを閉じる、接続が切れる、のいずれかで手放される。
- 操作権が移るとき（手放されたときも）、サーバーはロボットを止め（速度 0 の `/cmd_vel`）、`join` した全部の画面に今の持ち主を知らせる（`control` の notice）。

操作権は、`join` した画面どうしの決まりです。画面と、`join` していないプログラムの間に、優先順位はありません。同時に送ると、両方の指令が機器に届きます。ナビゲーション中は手動で動かさないなど、使う人が気をつけます。

LLM のツールは、人の操作で止まります。体を動かすツール（[LLM と MCP](/architecture/design/llm/#しくみ)）の実行中に、ブラウザから走行かサーボの指令（停止を含む）が来ると、そのツールを止めます。

<pre class="mermaid">
stateDiagram-v2
    [*] --&gt; 空き
    空き --&gt; Aが操縦中 : A が走行かアームの指令を送る
    Aが操縦中 --&gt; Aが操縦中 : A の指令は通る、B の指令は捨てる（停止は通す）
    Aが操縦中 --&gt; Bが操縦中 : B が操作を引き継ぐ（claim）、ロボットを停止
    Aが操縦中 --&gt; 空き : release・タブを閉じる・切断、ロボットを停止
    Bが操縦中 --&gt; 空き : release・タブを閉じる・切断、ロボットを停止
</pre>

## 設定の中継

**ブラウザが、スマホのアドレスだけを知っていれば済むようにするため**のしくみです。
ESP32 の IP アドレスは、Wi-Fi につなぎ直すと変わることがあります。中継があれば、変わっても何も設定し直さずに使えます。

| 場面 | 中継がないとき | 中継があるとき（今の形） |
|---|---|---|
| 最初の準備 | ブラウザごとに、ESP32 のアドレスを調べて入れる | 要らない |
| ESP32 の IP アドレスが変わった | **調べ直して、入れ直す** | **何もしなくてよい** |
| 別の PC やタブレットで開いた | その端末でも、ESP32 のアドレスを入れる | スマホのアドレスを開くだけ |
| 設定を持つ機器が増えた | 機器の数だけ、アドレスを入れる | 名前で選べる |
| サーバー（smabo-app）が止まっている | ESP32 に直接送れる | 使えない（直接送る形に切り替える） |

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-web
    participant srv as サーバー（smabo-app）
    participant esp as smabo-esp32

    Note over web,esp: 中継がないとき
    web-&gt;&gt;esp: 192.168.1.50 に設定を送る
    Note over esp: つなぎ直して&lt;br/&gt;192.168.1.63 に変わる
    web--xesp: 192.168.1.50 に送っても届かない
    Note over web: 人がアドレスを&lt;br/&gt;調べて入れ直す
    web-&gt;&gt;esp: 192.168.1.63 に設定を送る

    Note over web,esp: 中継があるとき
    web-&gt;&gt;srv: smabo-esp32 あての設定
    srv-&gt;&gt;esp: 192.168.1.50 に渡す
    Note over esp: つなぎ直して&lt;br/&gt;192.168.1.63 に変わる
    esp-&gt;&gt;srv: 自分からつなぎ、/hello で名乗る
    Note over srv: 新しいアドレスを覚える
    web-&gt;&gt;srv: smabo-esp32 あての設定（同じ送り方）
    srv-&gt;&gt;esp: 192.168.1.63 に渡す
</pre>

- 中継がなくても、`〇〇.local` のような名前（mDNS）で探せることがある。ただし、端末やネットワークによっては名前を引けないので、それだけには頼らない。
- 中継で済むのは、ESP32 のアドレスが変わったとき。**スマホのアドレス**は、ブラウザと ESP32 の両方がつなぐ先なので、変わったら合わせ直す。`smabo-app.local` を使えば、名前を引ける環境では合わせ直さなくてよい。

サーバーが機器ごとに覚えるのは、次の 3 つです。設定の中身は知らず、機器の返事をそのまま返します。

| 覚えること | 例 | わかる理由 |
|---|---|---|
| 名前 | `smabo-esp32` | `/hello` の `client` |
| アドレス | `192.168.1.50` | つないできた相手のアドレス |
| 設定の番号 | `80` | `/hello` の `http_port` |

設定にトピックではなく REST を使うのは、「保存できたか」「値が正しいか」の返事が、送るたびに要るからです。

smabo-web は ESP32・スマホの設定（config / mode）をサーバーの
`/devices/smabo-esp32/…`・`/devices/smabo-app/…` へ送り、サーバーがその名前の機器の REST API
（ESP32 `:80`、スマホ `:8081`）へ転送します（`smabo_hub` の `gateway.dart`）。転送先は、その機器が
サーバーにつないでいる WebSocket の相手のアドレスです。

| 項目 | 内容 |
|---|---|
| 機器の場所 | 機器は、REST の番号を `/hello` の `http_port` で知らせる。同じ名前が複数あれば、最後につないだもの |
| 変更の知らせ | 設定が変わると、機器は `/config`（ESP32、Wi-Fi を除く）・`/phone/config`（スマホ）を送る。smabo-web はそれを見て REST で読み直す |
| 機器が未接続 | その名前の機器がサーバーにつながっていないときは `504 device_offline`。中継は 5 秒で打ち切る |
| 例外 | Bluetooth の Wi-Fi 設定（Improv）は、smabo-web が機器へ直接送る |

各機器の REST API は、LAN の中で開いたページからなら、ブラウザから直接呼ぶこともできます。

設定を変えるときの流れ:

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-web
    participant srv as smabo-app（サーバー）
    participant dev as ESP32 / スマホ（REST）

    dev-&gt;&gt;srv: /hello（名前と http_port）
    srv-&gt;&gt;web: /server/clients
    web-&gt;&gt;srv: POST /devices/smabo-esp32/config（部分パッチ）
    srv-&gt;&gt;dev: POST /config（WebSocket の相手のアドレスへ転送）
    dev--&gt;&gt;srv: {"ok": true}
    srv--&gt;&gt;web: {"ok": true}
    dev-&gt;&gt;srv: /config・/phone/config（変更の知らせ）
    srv-&gt;&gt;web: 配信
    web-&gt;&gt;srv: GET /devices/smabo-esp32/config で読み直す
</pre>

## 結果の返る指令

`/speech/say`（発話）と `/robot_face/expression`（表情）は、id を付けて送る指令です（protocol.json の `commands`）。
受け手（smabo-app）は、同じ id で結果のトピックに `CommandResult`（`id`・`status`・`reason`）を返します。status は ROS 2 のアクションに合わせて
accepted・succeeded・aborted・rejected です。id のない指令は受け付けません。

| 指令 | 送る項目 | 結果 | 結果の例 |
|---|---|---|---|
| `/speech/say` | `id`・`text` | `/speech/say/result` | accepted（話し始めた）→ succeeded（話し終えた）。別の発話で止まると aborted（preempted）、TTS がオフなら rejected（tts_off）、同じ文の繰り返しは rejected（repeated）、空なら rejected（empty） |
| `/robot_face/expression` | `id`・`name` | `/robot_face/expression/result` | succeeded。知らない名前は rejected（unknown_name）、空なら rejected（empty） |

結果は、申し込んだ全員に届きます。smabo-ros の `hub_bridge` は、これを ROS 2 のアクション（`/smabo/say`・`/smabo/set_expression`）にします。

## 全体の流れ（シーケンス図）

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app（サーバー）
    participant web as smabo-web
    participant esp32 as smabo-esp32

    Note over app,esp32: ⓪ 接続（各クライアント共通）
    esp32-&gt;&gt;app: ws://スマホ:9090 に接続
    app-&gt;&gt;esp32: /server/info {"protocol":7,…}
    esp32-&gt;&gt;app: advertise / subscribe
    esp32-&gt;&gt;app: publish /hello {"protocol":7,…}
    esp32-&gt;&gt;app: /joint_info・/mobile_robot_info・/sensor_info

    Note over app,esp32: ① スマホセンサ（app → web）
    app-&gt;&gt;web: /imu/data・/gps/fix を配信
    Note over app,web: カメラ映像は WebRTC（app → web、シグナリングは /webrtc/*）

    Note over app,esp32: ② 顔・発話の制御（web → app）
    web-&gt;&gt;app: publish /robot_face/look_at（/robot_face/expression・/speech/say は id 付き）
    Note over app: 顔に反映・読み上げ
    app-&gt;&gt;web: /speech/say/result・/robot_face/expression/result（同じ id）

    Note over app,esp32: ③ 走行・サーボ（web → esp32）
    web-&gt;&gt;app: publish /cmd_vel・/joint_trajectory
    Note over app: 操作権の確認（持ち主以外の指令は捨てる。停止は通す）
    app-&gt;&gt;esp32: /cmd_vel・/joint_trajectory を配信

    Note over app,esp32: ④ ロボット状態（esp32 → web）
    esp32-&gt;&gt;app: publish /wheel_vels・/joint_states・/scan
    app-&gt;&gt;web: /wheel_vels を積分した /odom と、/wheel_vels・/scan を配信
</pre>
