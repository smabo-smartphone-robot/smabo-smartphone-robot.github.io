---
title: "通信のしくみ"
description: "部品がどうつながり、指令とデータがどこを通るかの説明です。"
---

<div class="points">

**要点**

- つなぐ先はスマホのサーバー（`ws://<スマホ>:9090`）の 1 か所だけ。パス（`/web`・`/app`・`/esp32`・`/ext`）が、つなぐ側の役割になる。
- データは WebSocket、設定は REST（HTTP）、カメラの映像は WebRTC で送る。
- サーバーは「誰が送ったか」を見て、決まった相手にだけ届ける。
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

    web &lt;--&gt; |"WS（/web）"| app
    esp32 &lt;--&gt; |"WS（/esp32）"| app
    web -.-&gt; |"HTTP /devices/esp32/… /devices/app/…"| app
    mcp -.-&gt; |"HTTP /mcp"| app
    ros &lt;--&gt; |"WS（/ext）"| app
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
ほかのプログラムも同じ方法でつなげます。ESP32 以外の機器も、`/esp32` の役割でつなげばロボットを動かす機器になれます
（[関節と移動ロボットの共通の情報](/architecture/design/robot-info/#しくみ)）。

## 通信の決まり

| 項目 | 内容 |
|---|---|
| プロトコル | RFC 6455 WebSocket、UTF-8 JSON（rosbridge v2.0 互換）、1 メッセージ = 1 フレーム |
| 待受 | smabo-app のサーバーが `:9090` の **`/` 1 か所**で待ち受ける。同じポートの HTTP で smabo-web の画面と `/devices/…`、音声認識の設定（`/speech/config`）、ツールに許可すること（`/tools/config`）、LLM の設定と会話（`/llm/…`）、MCP サーバー（`/mcp`）も配る。mDNS で `smabo-app.local` として見つかる |
| 接続手順 | 役割のパス（`/web`・`/app`・`/esp32`・`/ext`）に接続 → 送るトピックを `advertise`、読むトピックを `subscribe` → `/hello` を 1 回送る → `publish`（[接続と役割の判別](#つなぐときの流れ)） |
| 設定系 | ESP32（`:80`）とスマホ（`:8081`）がそれぞれ REST API を持つ。smabo-web はサーバーの `/devices/esp32/…`・`/devices/app/…` へ送り、サーバーが機器へ**中継**する |
| 認証 | なし（信頼済み LAN 内利用前提）。同じ Wi-Fi にいる機器なら、どれでもつながる |
| 接続元の確認 | ブラウザのページは、LAN の中で開いたもの（`Origin` が LAN のアドレスか名前）だけを受け付ける。ほかのサイトのページや、`Host` が LAN の名前でない接続（DNS リバインディング）は 403。WebSocket・REST・MCP のすべてと、ESP32・スマホ・smabo-ros の REST・rosbridge に共通（[セキュリティ](/architecture/design/security/#前提と表の見方)） |

## つなぐときの流れ

各クライアントは、自分の役割のパスでサーバーにつなぎます。サーバーは、つないだパスで役割を決め、つながっている間は変えません。

| 役割 | つなぐ先 | 例 |
|---|---|---|
| web | `ws://<スマホ>:9090/web` | smabo-web |
| app | `ws://<スマホ>:9090/app` | smabo-app の顔・センサー・画像処理（同じスマホの中から） |
| esp32 | `ws://<スマホ>:9090/esp32` | smabo-esp32、smabo-sim、ロボットを動かすほかのプログラム |
| ext | `ws://<スマホ>:9090/ext` | smabo-ros などの外部のプログラム |

ほかのパスへの接続は 404 で断ります。

接続直後の流れは次のとおりです。

1. 送るトピックを `advertise`、読むトピックを `subscribe` する（トピックと型は smabo-protocol の表どおり）。サーバーは、申し込んだトピックだけを送ります。その役割が読めないトピックは、申し込んでも届きません。
2. `/hello` を 1 回 publish する：`{"protocol": N, "client": 名前, "version": x.y.z}`。1 つの外部のプログラムが ext と esp32 の 2 つの接続を使うときは、両方に同じ `program`（重ならない文字列）を付ける。機器として送ったデータは、自分の ext の接続には戻らない。
3. サーバーは `/server/info` を返す。外部のプログラム（ext）がつながった・切れたときにも送る。プロトコル番号が違えば、サーバーと各クライアントの両方が警告する（smabo-web には `hello` の notice で表示）。

esp32 の役割は「ロボットを動かす機器」で、複数つなげます（例: 台車は ESP32、アームは別のプログラム）。

サーバーは 5 秒ごとに WebSocket の ping を送るので、電源を切った ESP32 もおよそ 10 秒で切断として検知します。

<pre class="mermaid">
flowchart TD
    c["クライアントが ws://スマホ:9090/&lt;役割&gt; に接続"] --&gt; f{"パス"}
    f -- "/web" --&gt; w["web"]
    f -- "/app" --&gt; ap["app"]
    f -- "/esp32" --&gt; e["esp32"]
    f -- "/ext" --&gt; x["ext"]
    f -- "それ以外" --&gt; n["404 で断る"]
    w --&gt; h["/hello を受けて /server/info を返す&lt;br/&gt;（プロトコル番号を照合）"]
    ap --&gt; h
    e --&gt; h
    x --&gt; h
</pre>

## 接続先のパス

サーバーは、送り手を「どのパスでつないだ接続から届いたか」で見分けます。トピック名は、送るときも受け取るときも同じです
（例: smabo-web が `/cmd_vel` を送ると、ESP32 は `/cmd_vel` を受け取る）。

役割は接続のときに一度だけ決まるので、つないだあとに、送るトピックの名前で別の役割になりすますことはできません
（例: web の接続から `/wheel_vels` を送っても、ESP32 のデータとしては扱わない）。

<pre class="mermaid">
flowchart LR
    subgraph send["送り手（つなぐパス）"]
        w1["smabo-web（/web）&lt;br/&gt;/cmd_vel"]
        e1["smabo-esp32（/esp32）&lt;br/&gt;/wheel_vels"]
        a1["smabo-app（/app）&lt;br/&gt;/imu/data"]
    end
    b{{"サーバー（smabo-app）&lt;br/&gt;送り手の役割で確かめ、&lt;br/&gt;申し込んだ相手に配る"}}
    subgraph recv["受け手"]
        e2["smabo-esp32&lt;br/&gt;/cmd_vel"]
        w2["smabo-web&lt;br/&gt;/wheel_vels・/odom・/imu/data"]
    end
    w1 --&gt; b
    e1 --&gt; b
    a1 --&gt; b
    b --&gt; e2
    b --&gt; w2
</pre>

## サーバーの振り分け

サーバーは、送ることと受け取ることを分けて扱います（`smabo_hub` の `hub.dart`）。

- **送る**: 受け取った publish を、送り手の役割の表で確かめます。表にないトピックは捨てます。走行の指令などは、操作権・人の操作の優先・障害物の手前で止まる決まりを通してから、次の表の行き先の役割へ渡します。
- **受け取る**: 行き先の役割の接続のうち、そのトピックを `subscribe` で申し込んだ接続だけに届けます。送り手自身には戻しません。

この形は、MQTT のブローカーが利用者ごとの許可の表（ACL）で読み書きを決め、申し込んだ相手に配るのと同じ考え方です。

### smabo-web から

| トピック | 行き先 |
|---|---|
| `/cmd_vel`・`/joint_trajectory` | 操作権の確認を通って **esp32 へ** |
| `/robot_face/expression`・`/robot_face/look_at`・`/speech/say` | **app へ** |
| `/webrtc/preview`・`/webrtc/preview/answer`・`/webrtc/preview/ice_candidate`（カメラのプレビューのシグナリング） | **app へ** |
| `/vision/config` | **app へ** |
| `/ping` | **esp32 へ** |
| web の表にないトピック | 捨てる（ナビゲーションの指令は smabo-ros の rosbridge に直接送るため） |

体を動かすツールの実行中に走行・サーボの指令が来たら、そのツールを止めます。

### smabo-app から

| トピック | 行き先 |
|---|---|
| `/cmd_vel`・`/joint_trajectory`（画像処理の追従） | **esp32 へ** |
| `/webrtc/offer`・`/webrtc/ice_candidate`・`/speech/audio` | **ext へ** |
| `/camera/snapshot/result` | **サーバーの中だけ**で使い、どこにも渡さない |
| それ以外 | **web へ**（ext が読むトピックは ext へも） |

### ESP32 から

| トピック | 行き先 |
|---|---|
| すべて | **web へ**（ext が読むトピックは ext へも） |
| `/wheel_vels` | 積分して `/odom` も配信 |
| `/config`・`/joint_states` | **app へも**（追従に関節角度を使う） |
| `/config` | `/joint_info`（**web・app・ext へ**）と `/mobile_robot_info`・`/sensor_info`（**web・ext へ**）も作る |
| `/scan`・`/range` | 障害物の手前で止まるために、サーバーも使う |

機器が自分の `/joint_info`・`/mobile_robot_info`・`/sensor_info`・`/odom` を送れば、サーバーが作る代わりにそれを配ります。

機器が複数つながっているときは、`/cmd_vel` は移動ロボットの情報を送った機器だけに、`/joint_trajectory` はその関節を持つ機器だけに送ります。どの機器のものかわからないときは、すべての機器に送ります。

### 外部のプログラム（ext）から

| トピック | 行き先 |
|---|---|
| `/cmd_vel`・`/joint_trajectory` | **esp32 へ**（人が同じ指令を送っている間とその後の 1 秒は捨てる） |
| `/tools/list`・`/tools/result`・`/llm/prompt` | **サーバー**が受け取る |
| `/robot_face/expression`・`/robot_face/look_at`・`/speech/say`・`/webrtc/answer` | **app へ** |
| ext の表にないトピック | 捨てる |

### サーバーから

サーバー自身も、LLM のツールのために次のトピックを送ります。

| トピック | 行き先 |
|---|---|
| `/cmd_vel`・`/joint_trajectory` | **esp32 へ** |
| `/speech/say`・`/robot_face/expression`・`/camera/snapshot` | **app へ** |
| `/tools/call`・`/tools/cancel`・`/tools/status` | **ext へ** |
| `/llm/response` | **web と ext へ** |

### ext が読む指令

ロボットと app への指令（`/cmd_vel`・`/joint_trajectory`・`/robot_face/expression`・`/robot_face/look_at`・`/speech/say`）は、ext も同じトピック名で申し込んで読めます。誰が送ったものでも、ロボットや app に届けたものを届けます（操作権で止められた指令は届けません）。ext が自分で送った指令は、自分には戻りません。

スマホの設定で「外部に送らない」と選んだもの（例: `/speech_to_text`）は、ext が読むトピックでも ext には渡しません。

## 操作権（同時に操縦できるのは 1 つのブラウザだけ）

複数の smabo-web（タブ・人）が同時にロボットを見られますが、走行（`/cmd_vel`）とアーム
（`/joint_trajectory`）を送れるのは、その時点で**操作権を持つ 1 つのブラウザ**だけです
（`smabo_hub` の `control.dart`）。2 つのジョイスティックが互いの指令を打ち消し合うのを防ぎます。

- 誰も操作権を持っていなければ、最初に走行かアームの指令を送ったブラウザが、そのまま操作権を得る。
- 誰かが持っている間、ほかのブラウザの指令は捨てられる。ほかのブラウザには「〇〇が操縦中」と「Take over」ボタン（`{"op":"control","action":"claim"}`）が出て、押すとすぐ操作権が移る。
- 停止（速度 0 の `/cmd_vel`）は誰からでも通る（操作権は取らない）。
- 操作権は `{"op":"control","action":"release"}`、タブを閉じる、接続が切れる、のいずれかで手放される。
- 操作権が移るとき（手放されたときも）、サーバーはロボットを止め（速度 0 の `/cmd_vel`）、全ブラウザに今の持ち主を知らせる（`control` の notice）。

操作権はブラウザどうしの決まりです。外部のプログラムと LLM に対しては、人の操作を優先します。

- ブラウザから走行（0 以外の `/cmd_vel`）かサーボ（`/joint_trajectory`）の指令が来ている間とその後の 1 秒は、外部のプログラムの同じ種類の指令を捨てる（走行とサーボは別々に数える）。停止（0 の `/cmd_vel`）はいつでも通す。
- 体を動かすツール（[LLM と MCP](/architecture/design/llm/#しくみ)）の実行中に、ブラウザから走行かサーボの指令（停止を含む）が来ると、そのツールを止める。

<pre class="mermaid">
stateDiagram-v2
    [*] --&gt; 空き
    空き --&gt; Aが操縦中 : A が走行かアームの指令を送る
    Aが操縦中 --&gt; Aが操縦中 : A の指令は通る、B の指令は捨てる（停止は通す）
    Aが操縦中 --&gt; Bが操縦中 : B が Take over（claim）、ロボットを停止
    Aが操縦中 --&gt; 空き : release・タブを閉じる・切断、ロボットを停止
    Bが操縦中 --&gt; 空き : release・タブを閉じる・切断、ロボットを停止
</pre>

## 設定の中継

smabo-web は ESP32・スマホの設定（config / mode）をサーバーの
`/devices/esp32/…`・`/devices/app/…` へ送り、サーバーが各機器の REST API
（ESP32 `:80`、スマホ `:8081`）へ転送します（`smabo_hub` の `gateway.dart`）。転送先は、その機器が
サーバーにつないでいる WebSocket の相手のアドレスです。

| 項目 | 内容 |
|---|---|
| 機器の場所 | 機器は自分の REST の場所を `/config_url`（ESP32）・`/phone/config_url`（スマホ）で 5 秒ごとに知らせる |
| 変更の知らせ | 設定が変わると、機器は `/config`（ESP32、Wi-Fi を除く）・`/phone/config`（スマホ）を送る。smabo-web はそれを見て REST で読み直す |
| 機器が未接続 | 機器がサーバーにつながっていないときは `504 device_offline`。中継は 5 秒で打ち切る |
| 例外 | Bluetooth の Wi-Fi 設定（Improv）は、smabo-web が機器へ直接送る |

各機器の REST API は、LAN の中で開いたページからなら、ブラウザから直接呼ぶこともできます。

設定を変えるときの流れ:

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-web
    participant srv as smabo-app（サーバー）
    participant dev as ESP32 / スマホ（REST）

    dev-&gt;&gt;srv: /config_url・/phone/config_url（5 秒ごと）
    srv-&gt;&gt;web: REST の場所を配信
    web-&gt;&gt;srv: POST /devices/esp32/config（部分パッチ）
    srv-&gt;&gt;dev: POST /config（WebSocket の相手のアドレスへ転送）
    dev--&gt;&gt;srv: {"ok": true}
    srv--&gt;&gt;web: {"ok": true}
    dev-&gt;&gt;srv: /config・/phone/config（変更の知らせ）
    srv-&gt;&gt;web: 配信
    web-&gt;&gt;srv: GET /devices/esp32/config で読み直す
</pre>

## 結果の返る指令

`/speech/say`（発話）と `/robot_face/expression`（表情）は、id を付けて送る指令です（protocol.json の `commands`）。
受け手（smabo-app）は、同じ id で結果のトピックに `CommandResult`（`id`・`status`・`reason`）を返します。status は ROS 2 のアクションに合わせて
accepted・succeeded・aborted・rejected です。id のない指令は受け付けません。

| 指令 | 送る項目 | 結果 | 結果の例 |
|---|---|---|---|
| `/speech/say` | `id`・`text` | `/speech/say/result` | accepted（話し始めた）→ succeeded（話し終えた）。別の発話で止まると aborted（preempted）、TTS がオフなら rejected（tts_off）、同じ文の繰り返しは rejected（repeated）、空なら rejected（empty） |
| `/robot_face/expression` | `id`・`name` | `/robot_face/expression/result` | succeeded。知らない名前は rejected（unknown_name）、空なら rejected（empty） |

結果はサーバーが web と ext に配ります。smabo-ros の `hub_bridge` は、これを ROS 2 のアクション（`/smabo/say`・`/smabo/set_expression`）にします。

## 全体の流れ（シーケンス図）

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app（サーバー）
    participant web as smabo-web
    participant esp32 as smabo-esp32

    Note over app,esp32: ⓪ 接続（各クライアント共通）
    esp32-&gt;&gt;app: advertise / subscribe（protocol の表どおり）
    esp32-&gt;&gt;app: ws://スマホ:9090/esp32 に接続
    esp32-&gt;&gt;app: publish /hello {"protocol":5,…}
    app-&gt;&gt;esp32: /server/info {"protocol":5,…}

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
