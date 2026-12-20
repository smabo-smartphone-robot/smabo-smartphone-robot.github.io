---
title: "smabo システム設計"
description: "smabo（スマホロボット）システム全体の構成と、smabo-esp32 ファームウェアの詳細設計。"
---

- **対象**: smabo（スマホロボット）システム全体（smabo-app / smabo-web / smabo-esp32 / smabo-ros / smabo-sim / smabo-protocol）
- **通信プロトコル**: rosbridge v2.0 互換 WebSocket JSON（プロトコル 4）。スマホの **smabo-app** がサーバーを兼ね、各コンポーネントがつなぐハブ&スポーク構成
- **設定系**: ESP32・スマホの config / mode は各機器の REST API。smabo-web は smabo-app のサーバーの `/devices/…` に送り、サーバーが機器へ中継する
- **LLM**: 会話と MCP サーバー（`/mcp`）は、smabo-app のサーバーの中にある（[LLM と MCP](#llm-と-mcp)）
- **認証**: なし（LAN 内利用前提。ペアリングやパスワードはない）
- **更新日**: 2026-12-20

> 本ドキュメントは、smabo システム全体の構成（[システム全体構成](#システム全体構成) / [コンポーネント概要](#コンポーネント概要) / [画像処理](#画像処理物体検出と追従) / [LLM と MCP](#llm-と-mcp) / [セキュリティ](#セキュリティ) / [ガイド別のシーケンス図](#ガイド別のシーケンス図)）と、
> 各コンポーネントのうち最も実装詳細の多い **smabo-esp32（ファームウェア）の詳細**（§1〜§8）をまとめます。

---

## システム全体構成

smabo は、スマホの **smabo-app** がサーバーを兼ね、ほかのコンポーネントが WebSocket クライアントとして
つなぐ**ハブ&スポーク構成**です。各コンポーネントはサーバー（スマホ）の宛先だけを知っていればよく、
相互の直接接続は持ちません（設定系の REST もサーバーが中継します）。

基本機能（走行・アーム・表情・発話・オドメトリ・LiDAR の表示・設定・カメラ映像・音声認識・画像処理）は、
smabo-app と smabo-esp32 だけで動きます。LLM との会話は、これに LLM のサービス（クラウドか、PC のローカル LLM）を足して使います。Nav2・MoveIt2 など ROS 2 が必要な機能を使うときだけ、
PC で **smabo-ros** を動かし、サーバーにつなぎます。

smabo-ros は、サーバーにつなぐ外部のプログラムの 1 つの例です。決まりと安全の仕組みはサーバーとプロトコルにあるので、
ほかのプログラムも同じ方法でつなげます。ESP32 以外の機器も、`/esp32` の役割でつなげばロボットを動かす機器になれます
（[関節と移動ロボットの共通の情報](#関節と移動ロボットの共通の情報joint_info--mobile_robot_info)）。

### コンポーネント構成

| コンポーネント | 役割 | 実装 | サーバーとの接続 |
|---|---|---|---|
| smabo-app | **サーバー**、smabo の「顔（目）」、スマホセンサ（IMU / GPS / カメラ）、音声認識・発話、画像処理、オドメトリ積分、LLM との会話と MCP サーバー、smabo-web の配信 | Flutter（スマートフォン）。サーバーは純粋な Dart のパッケージ `smabo_hub` | **サーバー**（`ws://<スマホ>:9090/`）。アプリ自身も `/app` prefix のクライアントとしてつなぐ。設定の REST は `:8081` |
| smabo-web | 制御 UI・テレメトリ可視化・設定 | React / TypeScript（ブラウザ） | WS クライアント（`/web` prefix）＋ サーバーの HTTP API（`/devices/…`・`/llm/…`）。外部端末は、サーバーが知らせる一覧だけを扱う |
| smabo-esp32 | アクチュエータ制御・センサ取得 | MicroPython（ESP32） | WS クライアント（`/esp32` prefix）＋ 設定の REST（`:80`） |
| smabo-ros | ROS 2 との橋渡し（Nav2 / MoveIt2）。任意 | ROS 2 Jazzy（Docker、PC） | WS クライアント（`/ext` prefix、`smabo_ros_bridge`）。自分の画面（Navigation / Motion Plan、`:9091`）と、その画面用の rosbridge（`:9090`）も開く |
| smabo-sim | 実機なしで ESP32 とスマホの代わりをするシミュレータ | Python | ESP32・スマホと同じ（WS クライアント＋ REST） |
| smabo-protocol | トピック表（誰が何を送り、何を受け取るか）の一次情報 | JSON ＋ 生成スクリプト | ―（各リポジトリに写しを生成） |

### 通信トポロジ

<pre class="mermaid">
graph TB
    app{{"smabo-app（サーバー・顔・センサ）　ws://スマホ:9090/"}}
    web["smabo-web（制御UI）"]
    esp32["smabo-esp32（アクチュエータ／センサ）"]
    mcp["MCP に対応した外のアプリ（任意）"]
    ros["外部のプログラム（例: smabo-ros、任意）"]
    llm["LLM のサービス（任意）"]

    web &lt;--&gt; |"WS（/web prefix）"| app
    esp32 &lt;--&gt; |"WS（/esp32 prefix）"| app
    web -.-&gt; |"HTTP /devices/esp32/… /devices/app/…"| app
    mcp -.-&gt; |"HTTP /mcp"| app
    ros &lt;--&gt; |"WS（/ext prefix）"| app
    app -.-&gt; |"REST /config /mode（中継）"| esp32
    app -.-&gt; |"HTTP（会話・音声認識）"| llm
</pre>

### 通信モデル

| 項目 | 内容 |
|---|---|
| プロトコル | RFC 6455 WebSocket、UTF-8 JSON（rosbridge v2.0 互換）、1 メッセージ = 1 フレーム |
| 待受 | smabo-app のサーバーが `:9090` の **`/` 1 か所**で待ち受ける。同じポートの HTTP で smabo-web の画面と `/devices/…`、音声認識の設定（`/speech/config`）、ツールに許可すること（`/tools/config`）、LLM の設定と会話（`/llm/…`）、MCP サーバー（`/mcp`）も配る。mDNS で `smabo-app.local` として見つかる |
| 接続手順 | 接続 → 送るトピックを `advertise`、読むトピックを `subscribe` → 送信元 prefix 付きで `publish` → `/hello` を 1 回送る（[接続と役割の判別](#接続と役割の判別)） |
| 設定系 | ESP32（`:80`）とスマホ（`:8081`）がそれぞれ REST API を持つ。smabo-web はサーバーの `/devices/esp32/…`・`/devices/app/…` へ送り、サーバーが機器へ**中継**する |
| 認証 | なし（信頼済み LAN 内利用前提）。同じ Wi-Fi にいる機器なら、どれでもつながる |
| 接続元の確認 | ブラウザのページは、LAN の中で開いたもの（`Origin` が LAN のアドレスか名前）だけを受け付ける。ほかのサイトのページや、`Host` が LAN の名前でない接続（DNS リバインディング）は 403。WebSocket・REST・MCP のすべてと、ESP32・スマホ・smabo-ros の REST・rosbridge に共通（[セキュリティ](#セキュリティ)） |

### 接続と役割の判別

すべてのクライアントが同じ `ws://<スマホ>:9090/` につなぐので、サーバーは最初のフレームから
クライアントの役割（web / app / esp32 / ext）を判別します。送信元 prefix 付きの `publish` / `advertise`
（`/web/…`・`/app/…`・`/esp32/…`・`/ext/…`）か、その役割だけが読むトピックの `subscribe` が手掛かりです。

接続直後の流れは次のとおりです。

1. 送るトピックを `advertise`、読むトピックを `subscribe` する（トピックと型は smabo-protocol の表どおり）。
2. `/hello` を 1 回 publish する：`{"protocol": N, "client": 名前, "version": x.y.z}`。1 つの外部のプログラムが `/ext` と `/esp32` の 2 つの接続を使うときは、両方に同じ `program`（重ならない文字列）を付ける。機器として送ったデータは、自分の `/ext` の接続には戻らない。
3. サーバーは `/server/info` を返す。外部のプログラム（ext）がつながった・切れたときにも送る。プロトコル番号が違えば、サーバーと各クライアントの両方が警告する（smabo-web には `hello` の notice で表示）。

`/esp32` の役割は「ロボットを動かす機器」で、複数つなげます（例: 台車は ESP32、アームは別のプログラム）。

サーバーは 5 秒ごとに WebSocket の ping を送るので、電源を切った ESP32 もおよそ 10 秒で切断として検知します。

<pre class="mermaid">
flowchart TD
    c["クライアントが ws://スマホ:9090/ に接続"] --&gt; f["届いたフレームの送信元 prefix&lt;br/&gt;または その役割だけが読む subscribe"]
    f -- "/web/…" --&gt; w["web"]
    f -- "/app/…" --&gt; ap["app"]
    f -- "/esp32/…" --&gt; e["esp32"]
    f -- "/ext/…" --&gt; x["ext"]
    w --&gt; h["/hello を受けて /server/info を返す&lt;br/&gt;（プロトコル番号を照合）"]
    ap --&gt; h
    e --&gt; h
    x --&gt; h
</pre>

### 設定の中継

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

### 操作権（同時に操縦できるのは 1 つのブラウザだけ）

複数の smabo-web（タブ・人）が同時にロボットを見られますが、走行（`/cmd_vel`）とアーム
（`/joint_trajectory`）を送れるのは、その時点で**操作権を持つ 1 つのブラウザ**だけです
（`smabo_hub` の `control.dart`）。2 つのジョイスティックが互いの指令を打ち消し合うのを防ぎます。

- 誰も操作権を持っていなければ、最初に走行かアームの指令を送ったブラウザが、そのまま操作権を得る。
- 誰かが持っている間、ほかのブラウザの指令は捨てられる。ほかのブラウザには「〇〇が操縦中」と「Take over」ボタン（`{"op":"control","action":"claim"}`）が出て、押すとすぐ操作権が移る。
- 停止（速度 0 の `/cmd_vel`）は誰からでも通る（操作権は取らない）。
- 操作権は `{"op":"control","action":"release"}`、タブを閉じる、接続が切れる、のいずれかで手放される。
- 操作権が移るとき（手放されたときも）、サーバーはロボットを止め（速度 0 の `/cmd_vel`）、全ブラウザに今の持ち主を知らせる（`control` の notice）。

操作権はブラウザどうしの決まりです。外部のプログラムと LLM に対しては、人の操作を優先します。

- ブラウザから 0 以外の `/cmd_vel` が来ている間とその後の 1 秒は、外部のプログラムの 0 以外の `/cmd_vel` を捨てる。停止（0）はいつでも通す。
- 体を動かすツール（[LLM と MCP](#llm-と-mcp)）の実行中に、ブラウザから走行かサーボの指令（停止を含む）が来ると、そのツールを止める。

<pre class="mermaid">
stateDiagram-v2
    [*] --&gt; 空き
    空き --&gt; Aが操縦中 : A が走行かアームの指令を送る
    Aが操縦中 --&gt; Aが操縦中 : A の指令は通る、B の指令は捨てる（停止は通す）
    Aが操縦中 --&gt; Bが操縦中 : B が Take over（claim）、ロボットを停止
    Aが操縦中 --&gt; 空き : release・タブを閉じる・切断、ロボットを停止
    Bが操縦中 --&gt; 空き : release・タブを閉じる・切断、ロボットを停止
</pre>

### 送信元 prefix 規約

各クライアントは publish するトピックに**送信元 prefix** を付けて送ります
（smabo-app → `/app`、smabo-web → `/web`、smabo-esp32 → `/esp32`、smabo-ros などの外部のプログラム → `/ext`）。
サーバーはこの prefix を**剥がしてから** canonical なトピック名で宛先へ配信します
（例: web が送る `/web/cmd_vel` → `/cmd_vel`、esp32 が送る `/esp32/wheel_vels` → `/wheel_vels` と、積分した `/odom`）。
受信側は常に prefix 無しの canonical 名で受け取ります。
`advertise` / `subscribe` / `control` / `notice` など publish 以外の op には prefix は付きません。

<pre class="mermaid">
flowchart LR
    subgraph send["送り手（prefix 付き）"]
        w1["smabo-web&lt;br/&gt;/web/cmd_vel"]
        e1["smabo-esp32&lt;br/&gt;/esp32/wheel_vels"]
        a1["smabo-app&lt;br/&gt;/app/imu/data"]
    end
    b{{"サーバー（smabo-app）&lt;br/&gt;prefix を剥がす"}}
    subgraph recv["受け手（canonical 名）"]
        e2["smabo-esp32&lt;br/&gt;/cmd_vel"]
        w2["smabo-web&lt;br/&gt;/wheel_vels・/odom・/imu/data"]
    end
    w1 --&gt; b
    e1 --&gt; b
    a1 --&gt; b
    b --&gt; e2
    b --&gt; w2
</pre>

### トピック一覧

トピック・型・送り手・受け手は **smabo-protocol の `protocol.json`** が一次情報です（プロトコル 4）。型の中身（項目と説明）は `messages.json` にあります。
`gen.py` が各リポジトリ向けの写し（smabo-sim・smabo-esp32・smabo-ros は Python、smabo-web は TypeScript、smabo-app は Dart）を生成し、
各リポジトリの CI が写しの古さを検出します。「server」はサーバー自身が作って送る、または受け取って使うトピックです。
「ext」はサーバーにつなぐ外部のプログラム（例: smabo-ros）で、つながっていないとき、ext だけが受け取るトピックは捨てられます。

| トピック | 型 | 送る | 受け取る | 説明 |
|---|---|---|---|---|
| `/server/info` | `smabo_interfaces/msg/ServerInfo` | server | web, app, esp32, ext | サーバー（smabo-app）のプロトコル番号と版、つながっている外部のプログラムの有無と一覧。接続時と /hello の後、外部のプログラムがつながった・切れたとき |
| `/mobile_robot_info` | `smabo_interfaces/msg/MobileRobotInfo` | server | web, server, ext | 走行の情報（今走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径・車体の大きさ）。走らせる側（LLM のツール・オドメトリの計算・smabo-web・smabo-ros）は、ESP32 の設定ではなくこれを読む。front・back・left・right は障害物の手前で止まるために使う（なければ smabo の大きさ）。サーバーが ESP32 の /config から作り、変わったときと、相手がつながったときに送る。走らせる機器が自分の情報を /esp32/mobile_robot_info として送れば、そちらを使う |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | web, app, ext | esp32, ext（写し /observed/…） | 走行指令（速度と角速度） |
| `/config` | `std_msgs/msg/String` | esp32 | web, app, server, ext | ESP32 の設定の写し（Wi-Fi を除く JSON）。変わったとき。web は REST で読み直す。項目はファームウェアやロボットで変わるので、型は付けていない |
| `/config_url` | `std_msgs/msg/String` | esp32 | web | ESP32 の設定 REST API の場所（http://ip:port）。5 秒ごと |
| `/robot_face/expression` | `smabo_interfaces/msg/ExpressionCommand` | web, ext | app, ext（写し /observed/…） | 表情の切り替え。結果は /robot_face/expression/result に同じ id で返る |
| `/robot_face/expression/result` | `smabo_interfaces/msg/CommandResult` | app | web, ext | /robot_face/expression の結果。status は succeeded・rejected（reason: unknown_name・empty） |
| `/camera/snapshot` | `smabo_interfaces/msg/CameraSnapshot` | server | app | スマホのカメラの写真を 1 枚求める。サーバーの LLM のツール look が使う。結果は /camera/snapshot/result に同じ id で返る |
| `/camera/snapshot/result` | `smabo_interfaces/msg/CameraSnapshotResult` | app | server | /camera/snapshot の結果。status は succeeded（data は長い辺が 768 px までの JPEG）・rejected（reason: camera_off）・aborted。サーバーが受け取り、web にも外部のプログラムにも渡さない |
| `/gps/fix` | `sensor_msgs/msg/NavSatFix` | app | web, ext | スマホの GPS |
| `/hello` | `smabo_interfaces/msg/Hello` | web, app, esp32, ext | server | クライアントのプロトコル番号と版。接続のたびに 1 回。1 つの外部のプログラムが /ext と /esp32 の 2 つの接続を使うときは、両方に同じ program（重ならない文字列）を付ける。すると、機器として送ったデータは、自分の /ext の接続には戻らない |
| `/imu/data` | `sensor_msgs/msg/Imu` | app | web, ext | スマホの IMU |
| `/joint_states` | `sensor_msgs/msg/JointState` | esp32 | app, server, ext | サーボの角度 |
| `/joint_info` | `smabo_interfaces/msg/JointInfo` | server | web, app, server, ext | 関節の一覧と、わかるときはアームの形。関節を動かす側（LLM のツール・smabo-web・smabo-ros など）は、ESP32 の設定ではなくこれを読む。arms があると、サーバーが手先の位置を計算し、LLM が手先を動かせる。サーバーが ESP32 の /config から作り、変わったときと、相手がつながったときに送る。関節を動かす機器が自分の一覧を /esp32/joint_info として送れば、そちらを使う |
| `/llm/prompt` | `smabo_interfaces/msg/LlmPrompt` | ext | server | LLM の会話ホストに、声を通さずに文字で話しかける。返事は /llm/response に同じ id で返る。同じプログラムからの同じ id は、返事をしてから 60 秒後まで処理しない（返事が済んでいれば同じ返事をもう一度送る）。もう一度頼むときは新しい id にする（失敗の返事も同じ扱い。id は重ならない文字列（UUID など）にする）。id がなければ毎回処理する。声で話すかは会話ホストの設定どおり（話す） |
| `/llm/response` | `smabo_interfaces/msg/LlmResponse` | server | web, ext | 会話ホストの答え。1 回の話しかけごとに 1 つ。id は /llm/prompt のもので、頼んだプログラムにだけ付けて送る（声のときはサーバーが付け、全員に送る）。text は返事の文（ツールを使ったあとの文も含めてつなげたもの） |
| `/robot_face/look_at` | `geometry_msgs/msg/PoseStamped` | web, ext | app, ext（写し /observed/…） | 目で追う先 |
| `/odom` | `nav_msgs/msg/Odometry` | server | web, server, ext | 車輪の速度から積分した自己位置。走らせる機器が自分で計算した位置を /esp32/odom として送れば、サーバーは計算せずに、それを配る |
| `/phone/config` | `std_msgs/msg/String` | app | web, ext | スマホの設定の全体（JSON）。変わったとき |
| `/phone/config_url` | `std_msgs/msg/String` | app | web | スマホの設定 REST API の場所。5 秒ごと |
| `/ping` | `std_msgs/msg/String` | web | esp32 | WebSocket の往復確認（web → ESP32） |
| `/pong` | `std_msgs/msg/String` | esp32 | web | /ping の応答（ESP32 → web） |
| `/range` | `sensor_msgs/msg/Range` | esp32 | web, server, ext | 距離センサー 1 つの値。header.frame_id はセンサーの名前（/sensor_info の name）、range は m。null か max_range 以上は「何もない」、0 は「当たっている」（バンパーや、床がないことを知らせる段差センサーもこの形で送れる）。種類によらず、サーバーが障害物の手前で止まるために使う。1 秒に 5 回以上送る |
| `/scan` | `sensor_msgs/msg/LaserScan` | esp32 | web, server, ext | LiDAR の距離。反射のない方向は null（ROS 2 では +Inf）。サーバーは web にもそのまま送る（Sensors タブの点群表示用）。サーバーは障害物の手前で止まるためにも使う |
| `/sensor_info` | `smabo_interfaces/msg/SensorInfo` | server | web, server, ext | 距離を測るセンサーの取り付け位置。サーバーが ESP32 の /config の sensors と lidar から作り、変わったときと、相手がつながったときに送る。センサーを持つ機器が自分の一覧を /esp32/sensor_info として送れば、そちらを使う |
| `/joint_trajectory` | `trajectory_msgs/msg/JointTrajectory` | web, app, ext | esp32, ext（写し /observed/…） | サーボの軌道 |
| `/speech/audio` | `smabo_interfaces/msg/SpeechAudio` | app | server, ext | 録音した音声（WAV）。スマホで「音声データを外部に送る」を選んだとき、または音声認識をする場所に「機能拡張に送る」を選んだとき。id が付いているものは音声認識の依頼で、外部のプログラムは文字にして同じ id で /speech_to_text に返す |
| `/speech_to_text` | `smabo_interfaces/msg/SpeechText` | app, ext | web, ext | 音声認識の結果。LLM のオン・オフに関係なく流れる。LLM がオンなら、サーバーが同じ文字を LLM の会話ホストにも渡す（/llm/prompt に送り直すと 2 回答える）。id が空なら知らせるだけ（スマホの OS の認識など）。/speech/audio の id を付けたものは音声認識の依頼への返事で、60 秒以内の 1 回だけ受け取る。失敗したら error に理由を入れる |
| `/speech/say` | `smabo_interfaces/msg/SayCommand` | web, ext | app, ext（写し /observed/…） | 読み上げ。結果は /speech/say/result に同じ id で返る |
| `/speech/say/result` | `smabo_interfaces/msg/CommandResult` | app | web, ext | /speech/say の結果。status は accepted（話し始めた）・succeeded（話し終えた）・aborted（別の発話で止まった。reason: preempted）・rejected（話さなかった。reason: tts_off・repeated・empty） |
| `/tools/call` | `smabo_interfaces/msg/ToolCall` | server | ext | 登録したツールの呼び出し。同じ id で /tools/result に返す |
| `/tools/cancel` | `smabo_interfaces/msg/ToolCancel` | server | ext | 実行中のツールをやめてほしい。受け取ったら、体を動かしているものをすぐに止める。サーバーはもう結果を待っていない |
| `/tools/result` | `smabo_interfaces/msg/ToolResult` | ext | server | /tools/call の結果。content は LLM に返す文 |
| `/tools/list` | `smabo_interfaces/msg/ToolList` | ext | server | 外部のプログラムが LLM 用のツールを登録する。送るたびに、そのプログラムのツールの一覧を置き換える（空で全部消す）。切れると消える。moves が true のツール（省いたときも true）は体を動かすツールとして扱い、サーバーの設定で体を動かすことを許したときだけ使える。1 度に 1 つだけ動き、止めるときは /tools/cancel が届く。結果は /tools/status |
| `/tools/status` | `smabo_interfaces/msg/ToolListStatus` | server | ext | /tools/list の結果。reason は invalid（書き方が違う）・duplicate（同じ名前がもうある） |
| `/vision/config` | `std_msgs/msg/String` | web, app | web, app, server, ext | 画像処理の設定（JSON） |
| `/vision/detections` | `vision_msgs/msg/Detection2DArray` | app | web, ext | 画像処理の検出結果 |
| `/vision/markers` | `smabo_interfaces/msg/Markers` | app | web, ext | カメラに写っている AR マーカー番号・QR の内容 |
| `/webrtc/answer` | `smabo_interfaces/msg/SessionDescription` | server, ext | app | WebRTC のシグナリング（外部のプログラム → app） |
| `/webrtc/ice_candidate` | `smabo_interfaces/msg/IceCandidate` | app | server, ext | WebRTC のシグナリング（app → 外部のプログラム） |
| `/webrtc/offer` | `smabo_interfaces/msg/SessionDescription` | app | server, ext | WebRTC のシグナリング（app → 外部のプログラム） |
| `/webrtc/preview` | `smabo_interfaces/msg/CameraPreview` | web | app, server | プレビュー映像の開始・停止（web → カメラの送り手） |
| `/webrtc/preview/answer` | `smabo_interfaces/msg/SessionDescription` | web | app, server | WebRTC のシグナリング（web → カメラの送り手） |
| `/webrtc/preview/ice_candidate` | `smabo_interfaces/msg/IceCandidate` | web | app, server | WebRTC のシグナリング（web → カメラの送り手） |
| `/webrtc/preview/offer` | `smabo_interfaces/msg/SessionDescription` | app | web | WebRTC のシグナリング（カメラの送り手 = app → web） |
| `/wheel_vels` | `smabo_interfaces/msg/WheelVels` | esp32 | web, server, ext | 左右の車輪の速度。サーバーが /odom に積分し、web にもそのまま送る（車輪ごとの回転の確認用） |

> 「ext（写し）」は、web や app が送った指令の写しが、外部のプログラムに `/observed/<送り手><トピック>`（例: `/observed/web/cmd_vel`）として届くものです（見るだけ）。

### 結果の返る指令

`/speech/say`（発話）と `/robot_face/expression`（表情）は、id を付けて送る指令です（protocol.json の `commands`）。
受け手（smabo-app）は、同じ id で結果のトピックに `CommandResult`（`id`・`status`・`reason`）を返します。status は ROS 2 のアクションに合わせて
accepted・succeeded・aborted・rejected です。id のない指令は受け付けません。

| 指令 | 送る項目 | 結果 | 結果の例 |
|---|---|---|---|
| `/speech/say` | `id`・`text` | `/speech/say/result` | accepted（話し始めた）→ succeeded（話し終えた）。別の発話で止まると aborted（preempted）、TTS がオフなら rejected（tts_off）、同じ文の繰り返しは rejected（repeated）、空なら rejected（empty） |
| `/robot_face/expression` | `id`・`name` | `/robot_face/expression/result` | succeeded。知らない名前は rejected（unknown_name）、空なら rejected（empty） |

結果はサーバーが web と ext に配ります。smabo-ros の `hub_bridge` は、これを ROS 2 のアクション（`/smabo/say`・`/smabo/set_expression`）にします。

### サーバーの振り分け

サーバーは受け取った publish の送信元 prefix を外し、役割ごとに次の宛先へ配信します（`smabo_hub` の `hub.dart`）。

| 送り手 | サーバーの処理 |
|---|---|
| web | `/cmd_vel`・`/joint_trajectory` は操作権の確認を通って **esp32 へ**。`/robot_face/expression`・`/robot_face/look_at`・`/speech/say`、カメラのプレビューのシグナリング（`/webrtc/preview`・`web_answer`・`web_ice`）と `/vision/config` は **app へ**。`/ping` は **esp32 へ**。web の表にないトピックは捨てる（ナビゲーションの指令は smabo-ros の rosbridge に直接送るため）。体を動かすツールの実行中に走行・サーボの指令が来たら、そのツールを止める |
| app | `/cmd_vel`・`/joint_trajectory`（画像処理の追従）は **esp32 へ**。`/webrtc/offer`・`/webrtc/ice_candidate`・`/speech/audio` は **ext へ**。`/camera/snapshot/result` は**サーバーの中だけ**で使い、どこにも渡さない。それ以外は **web へ**（ext が読むトピックは ext へも） |
| esp32 | `/wheel_vels` は積分して `/odom` を配信。すべて **web へ**（ext が読むトピックは ext へも）。`/config` と `/joint_states` は **app へも**（追従に関節角度を使う）。`/config` からは `/joint_info`（**web・app・ext へ**）と `/mobile_robot_info`・`/sensor_info`（**web・ext へ**）も作る。`/scan` と `/range` は、障害物の手前で止まるためにサーバーも使う。機器が自分の `/joint_info`・`/mobile_robot_info`・`/sensor_info`・`/odom` を送れば、サーバーが作る代わりにそれを配る |
| ext | `/cmd_vel`・`/joint_trajectory` は **esp32 へ**（人が走らせている間の `/cmd_vel` は捨てる）。`/tools/list`・`/tools/result`・`/llm/prompt` は**サーバー**が受け取る。`/robot_face/expression`・`/robot_face/look_at`・`/speech/say`・`/webrtc/answer` は **app へ**。それ以外は **web へ** |

機器が複数つながっているときは、`/cmd_vel` は移動ロボットの情報を送った機器だけに、`/joint_trajectory` はその関節を持つ機器だけに送ります。どの機器のものかわからないときは、すべての機器に送ります。

サーバー自身も、LLM のツールのために `/cmd_vel`・`/joint_trajectory` を esp32 へ、`/speech/say`・`/robot_face/expression`・`/camera/snapshot` を app へ、`/tools/call`・`/tools/cancel`・`/tools/status` を ext へ、`/llm/response` を web と ext へ送ります。

web と app が送った指令（`/cmd_vel`・`/joint_trajectory`・`/robot_face/expression`・`/robot_face/look_at`・`/speech/say`）は、ext がつながっていれば写しを `/observed/web/…`・`/observed/app/…` として ext にも送ります（操作権で止められた指令は送りません）。

スマホの設定で「外部に送らない」と選んだもの（例: `/speech_to_text`）は、ext が読むトピックでも ext には渡しません。

### WebSocket 通信シーケンス（全経路）

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app（サーバー）
    participant web as smabo-web
    participant esp32 as smabo-esp32

    Note over app,esp32: ⓪ 接続（各クライアント共通）
    esp32-&gt;&gt;app: advertise / subscribe（protocol の表どおり）
    esp32-&gt;&gt;app: publish /esp32/hello {"protocol":4,…}
    app-&gt;&gt;esp32: /server/info {"protocol":4,…}

    Note over app,esp32: ① スマホセンサ（app → web）
    app-&gt;&gt;web: /imu/data・/gps/fix を配信
    Note over app,web: カメラ映像は WebRTC（app → web、シグナリングは /webrtc/*）

    Note over app,esp32: ② 顔・発話の制御（web → app）
    web-&gt;&gt;app: publish /web/robot_face/look_at（/robot_face/expression・/speech/say は id 付き）
    Note over app: 顔に反映・読み上げ
    app-&gt;&gt;web: /speech/say/result・/robot_face/expression/result（同じ id）

    Note over app,esp32: ③ 走行・サーボ（web → esp32）
    web-&gt;&gt;app: publish /web/cmd_vel・/web/joint_trajectory
    Note over app: 操作権の確認（持ち主以外の指令は捨てる。停止は通す）
    app-&gt;&gt;esp32: /web を剥がし /cmd_vel・/joint_trajectory を配信

    Note over app,esp32: ④ ロボット状態（esp32 → web）
    esp32-&gt;&gt;app: publish /esp32/wheel_vels・/esp32/joint_states・/esp32/scan
    app-&gt;&gt;web: /wheel_vels を積分した /odom と、/wheel_vels・/scan を配信
</pre>

### メッセージ定義（app / web）

rosbridge v2.0 互換の JSON です（`{"op":"publish","topic":...,"msg": <下記>}` の `msg` 部分）。
項目の決まったメッセージは、ROS の標準の型か smabo 専用の型（`smabo_interfaces`。一次情報は smabo-protocol の `messages.json`）で送ります。省いた項目は、型の既定値と同じです。
`std_msgs/String` の中に JSON や文字を入れるのは、機器やファームウェアごとに項目が違う設定の写し（`/config`・`/phone/config`・`/vision/config`）、アドレス（`/config_url`・`/phone/config_url`）、往復の確認（`/ping`・`/pong`）だけです。
すべての `header` は `{"stamp":{"sec":<int>,"nanosec":<int>}, "frame_id":<string>}` 形式です。
smabo-esp32 が扱う `/cmd_vel`・`/joint_trajectory`・`/joint_states`・`/wheel_vels`・`/scan`・`/config` の定義は §5 を参照してください。

**`/hello` — smabo_interfaces/Hello**（各クライアント → サーバー） / **`/server/info` — smabo_interfaces/ServerInfo**（サーバー → 各クライアント）

```json
{"protocol": 4, "client": "smabo-web", "version": "0.5.0"}
{"protocol": 4, "server": "smabo-hub", "version": "0.3.0", "ext": false, "exts": [], "in_app": true}
```

> 互換性を決めるのは `protocol` だけで、`version` は表示用です。
> `ext` は外部のプログラム（例: smabo-ros）がつながっているか、`exts` はその一覧、`in_app` はサーバーが smabo-app の中で動いているか（PC で `dart run` したときは false）を表します。

**`/imu/data` — sensor_msgs/Imu**（smabo-app → smabo-web）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "imu_link"},
  "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0},
  "orientation_covariance": [0,0,0, 0,0,0, 0,0,0],
  "angular_velocity": {"x": 0.0, "y": 0.0, "z": 0.0},
  "angular_velocity_covariance": [0,0,0, 0,0,0, 0,0,0],
  "linear_acceleration": {"x": 0.0, "y": 0.0, "z": 9.81},
  "linear_acceleration_covariance": [0,0,0, 0,0,0, 0,0,0]
}
```

**`/gps/fix` — sensor_msgs/NavSatFix**（smabo-app → smabo-web）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "gps"},
  "status": {"status": 0, "service": 1},
  "latitude": 35.681,
  "longitude": 139.767,
  "altitude": 40.0,
  "position_covariance": [c,0,0, 0,c,0, 0,0,c],
  "position_covariance_type": 1
}
```

> `position_covariance` の対角 `c` は水平精度の二乗（`horizontalAccuracy²`）。
> `status.status`=0（FIX）/ `service`=1（GPS）、`position_covariance_type`=1（APPROXIMATED）。

**カメラ映像 — WebRTC**（smabo-app → smabo-web・smabo-ros）

カメラ映像は WebRTC で smabo-app から直接送られます。映像メディア本体は
P2P（ローカル Wi-Fi のホスト候補のみ、STUN/TURN なし）で流れ、`/camera/image/compressed`
のような WebSocket トピックは使用しません。シグナリング（SDP / ICE 交換）だけがサーバーの
WebSocket を経由します。

| トピック | 向き | 内容 |
|---|---|---|
| `/webrtc/preview` | web → app | プレビューの開始・停止（`enabled`・`peer`） |
| `/webrtc/preview/offer` | app → web | プレビュー用のオファー SDP |
| `/webrtc/preview/answer`・`/webrtc/preview/ice_candidate` | web → app | プレビューのアンサー SDP と web の ICE 候補 |
| `/webrtc/offer` | app → ext | smabo-ros 向けのオファー SDP（`type`・`sdp`） |
| `/webrtc/answer` | ext → app | アンサー SDP（smabo-ros の ICE 候補を SDP に同梱、non-trickle） |
| `/webrtc/ice_candidate` | app → ext | app の ICE 候補 |

> smabo-web がプレビューを ON にしている間だけ、smabo-app は web へ映像を送ります。検出枠は smabo-web が
> `/vision/detections` から重ねて描きます。smabo-ros へは、ブリッジがつながっていて、スマホの設定（カメラ）の
> 「送信するデータ」で「映像」がオンのときだけ送ります。

**`/robot_face/look_at` — geometry_msgs/PoseStamped**（smabo-web → smabo-app、視線追従の目標）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "base_link"},
  "pose": {
    "position":    {"x": 1.0, "y": -0.3, "z": 0.2},
    "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0}
  }
}
```

> `position` を方向ベクトルとして解釈します（REP-103: x=前 / y=左 / z=上）。
> smabo-app は `gazeX = -y/x`・`gazeY = -z/x` で画面上の視線方向へ変換します（`pose` 無しの bare `Pose` も受理）。

**`/robot_face/expression` — smabo_interfaces/ExpressionCommand**（smabo-web・外部のプログラム → smabo-app、表情の切り替え）

```json
{"id": "web-1", "name": "Angry"}
```

> 名前は大文字小文字と前後の空白を区別せずに照らし合わせます。知らない名前では表示は変わらず、`/robot_face/expression/result` に rejected（unknown_name）が返ります。表情の名前は smabo-app の中で重ならないようになっています。

**`/speech/say` — smabo_interfaces/SayCommand**（smabo-web・外部のプログラム → smabo-app、読み上げ）

```json
{"id": "web-2", "text": "こんにちは"}
```

**`/speech/say/result`・`/robot_face/expression/result` — smabo_interfaces/CommandResult**（smabo-app → smabo-web・外部のプログラム、指令の結果）

```json
{"id": "web-2", "status": "succeeded"}
{"id": "web-1", "status": "rejected", "reason": "unknown_name"}
```

**`/speech_to_text` — smabo_interfaces/SpeechText**（smabo-app → smabo-web、認識テキスト）

```json
{"text": "こんにちは"}
{"id": "stt-1a2b-1", "text": "こんにちは"}
{"id": "stt-1a2b-2", "text": "", "error": "no model"}
```

> `id` がなければ（空なら）、認識した文字を知らせるだけです。`/speech/audio` の `id` を付けたものは音声認識の依頼への返事で、
> 失敗したときは `error` に理由を入れます。

**`/speech/audio` — smabo_interfaces/SpeechAudio**（smabo-app → smabo-ros、wake 後に録音した発話音声。任意）

```json
{"data": "<base64 エンコードした 16kHz モノラル WAV>"}
{"id": "stt-1a2b-1", "data": "<同じ>"}
```

> `data` は `uint8[]`（rosbridge では base64 文字列）。中身は自己記述的な WAV（ヘッダに
> フォーマット / サンプルレート / チャンネルを持つ）です。`id` は、サーバーが文字を待っているときだけ付きます
> （音声認識をする場所に「機能拡張に送る」を選んだとき）。外部のプログラムは同じ `id` で `/speech_to_text` に返します。

> **音声認識の流れ**：smabo-app が端末内の音声認識（speech_to_text）でウェイクワード（カタカナ表記などの揺れも含めて照合）を見つけ、
> 続けて話した言葉も同じ認識で文字にして `/speech_to_text` で送ります（smabo-web で確認できます）。
> 顔の画面の「話しかける」ボタンでも認識を始められます。
>
> **音声認識をする場所**は、スマホの設定（音声）で、スマホ（既定）・外部サービス・機能拡張から選びます（サーバーの `GET/POST /speech/config`）。
> スマホ以外では、発話を録音し（16kHz モノラル、無音が 1.5 秒続いたら停止）、WAV を base64 化して `/speech/audio` で送ります。
> 外部サービスにはサーバーが送り、機能拡張は同じ `id` で `/speech_to_text` に返します。言語は、どの場所でも `voice.stt_locale` です。
>
> **文字になったあと**は、サーバーが 2 つに分けます。1 つは `/speech_to_text`（smabo-web と外部のプログラムへのお知らせ）、もう 1 つは LLM の会話ホストです
> （LLM がオンで、選んだ場所で認識した文字のときだけ）。音声認識は、LLM のオン・オフに関係なく動きます。
>
> 「送信するデータ」の「音声データ」は、スマホで認識するときにも録音を外部へ送るためのものです。マイクは同時に 1 つの用途にしか使えないので、
> 録音を送ったあと、同じ録音をスマホで文字にします（Android 13 以上）。できない機種では文字を優先し、音声は送りません。

**`/odom` — nav_msgs/Odometry**（サーバーが `/wheel_vels` を積分して生成 → smabo-web・smabo-ros）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "odom"},
  "child_frame_id": "base_link",
  "pose":  {"pose":  {"position": {"x": 0.0, "y": 0.0, "z": 0.0},
                      "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0}},
            "covariance": ["…6×6 行優先 36 要素…"]},
  "twist": {"twist": {"linear":  {"x": 0.0, "y": 0.0, "z": 0.0},
                      "angular": {"x": 0.0, "y": 0.0, "z": 0.0}},
            "covariance": ["…6×6 行優先 36 要素…"]}
}
```

> `covariance`（各 36 要素）と frame 名は、サーバーが移動ロボットの情報 `/mobile_robot_info` の `odom_frame`・`base_frame`・`covariance`（ESP32 では `/config` の `encoder.*` から作る）から付与します（`smabo_hub` の `odometry.dart`）。走らせる機器が自分の `/odom` を送るときは、計算せずにそれを配ります。smabo-ros の中では、`odom_node` がこの `/odom` の時刻を ROS の時刻に付け直し、`/odom` と tf を出します。
> 画像処理や音声認識と同じく、スマホの設定（オドメトリ）で「オドメトリを計算する」をオフにしたり、外部に送るものを「オドメトリ (/odom)」から「車輪の速さ (/wheel_vels)」に変えたりできます。そのときは smabo-ros を `odom_source:=ros` で起動すると、`odom_node` が `/wheel_vels` と `/mobile_robot_info`（車輪の間隔など）から同じ計算をします（2 つの計算が同じ結果になることは、smabo-protocol の `odometry_cases.json` で確かめています）。

**`/joint_info` — smabo_interfaces/JointInfo**（サーバー → smabo-web・smabo-app・外部のプログラム、関節の一覧） / **`/mobile_robot_info` — smabo_interfaces/MobileRobotInfo**（サーバー → smabo-web・外部のプログラム、移動ロボットの情報）

例（中身の意味は[トピック一覧](#トピック一覧)、使い方は[関節と移動ロボットの共通の情報](#関節と移動ロボットの共通の情報joint_info--mobile_robot_info)）:

```json
{"enabled": true, "joints": [{"name": "head_pan", "type": "revolute", "min": -1.57, "max": 1.57,
                              "max_speed": 1.57, "enabled": true, "reads_position": false}]}
```

```json
{"enabled": true, "measured": true, "max_linear": 0.3, "max_angular": 1.5,
 "wheel_separation": 0.13, "wheel_radius": 0.03,
 "odom_frame": "odom", "base_frame": "base_footprint"}
```

> 速さの上限・車輪の寸法・本体の大きさの 0（または省略）は「わからない」の意味です。

**`/llm/prompt` — smabo_interfaces/LlmPrompt**（外部のプログラム → サーバー、文字で話しかける） / **`/llm/response` — smabo_interfaces/LlmResponse**（サーバー → smabo-web・外部のプログラム、LLM の答え）

```json
{"id": "6f1c…", "text": "こんにちは"}
{"id": "6f1c…", "prompt": "こんにちは", "via": "text", "text": "こんにちは、元気だよ。", "ok": true}
```

> `id` は、依頼と返事を結び付け、同じ依頼を 2 回処理しないためのものです。同じプログラムから同じ `id` がもう一度届いたら、処理せずに、
> 前の返事をもう一度送ります（返事から 60 秒まで。処理中なら、終わったときの返事だけ）。もう一度頼むときは新しい `id` にします。
> 断られた依頼（LLM がオフ、多すぎる）は、同じ `id` で送り直せます。`id` は、頼んだプログラムへの返事にだけ付きます。
> `id` を省いてもよく、そのときは毎回処理します。

ツールの登録と呼び出し（`/tools/list`・`/tools/call` など）の流れは、[外部のプログラムのツール](#外部のプログラムのツール)を参照してください。

**`/ping` / `/pong` — std_msgs/String**（疎通確認。web → esp32 が `/ping`、esp32 → web が `/pong` でエコー）

```json
{"data": "<往復照合用トークン>"}
```

---

## コンポーネント概要

### smabo-app

smabo の「顔（目）」を表示し、スマートフォンの IMU / GPS / カメラをセンサとして提供します。
あわせて、全コンポーネントがつなぐ**サーバー**（`smabo_hub`、`:9090`）を動かし、同じポートで smabo-web の画面を配ります。
オドメトリの積分、音声認識（端末の認識）、画像処理（[画像処理](#画像処理物体検出と追従)）、LLM との会話とツールの実行（[LLM と MCP](#llm-と-mcp)）もスマホの中で行います。
アプリ自身も `localhost:9090` に `/app` prefix のクライアントとしてつなぎ、センサを publish、
`/robot_face/look_at`・`/robot_face/expression`・`/speech/say` を受けて目や発話を制御します。
設定は端末の REST API（`:8081`、`GET/POST /config`、表情は `/face/…`）で読み書きします。

`smabo_hub` は Flutter に依存しない Dart のパッケージ（`packages/smabo_hub`）で、PC でも `dart run smabo_hub` で動かせます（スマホなしで smabo-sim をつなぐときなど）。
同梱する smabo-web は、smabo-web の GitHub Releases の zip を `tools/fetch_web.sh` で取り込んだものです。

| 中身 | ファイル |
|---|---|
| 中継と役割の判別・振り分け | `hub.dart` |
| `/hello` と `/server/info` | `hello.dart` |
| 操作権 | `control.dart` |
| オドメトリ | `odometry.dart` |
| 関節の一覧（`/joint_info`）・移動ロボットの情報（`/mobile_robot_info`）・アームの形 | `joints.dart`・`mobile_robot.dart`・`arm.dart` |
| 部品の接続状態（`get_status` 用） | `parts.dart` |
| 距離センサーの位置（`/sensor_info`）と、進む先の障害物 | `obstacles.dart` |
| LLM の会話・ツール・MCP サーバー・設定 | `llm/`（[LLM と MCP](#llm-と-mcp)） |
| 設定の中継（`/devices/…`）と smabo-web の配信 | `gateway.dart` |
| mDNS（`smabo-app.local`） | `mdns.dart` |

スマホの IMU（`/imu/data`）は、smabo-ros の `hub_bridge` が時刻を ROS の時刻に直して `/imu/data` に出します。
SLAM での使い道は [スマホ IMU の評価](#スマホ-imu-の評価2026-11-22-の実測) を参照してください。

### smabo-web

ブラウザ上の制御 UI（React / TypeScript）。タブは Face / Sensors / Drive / Servo / Vision /
LLM / Config / Log です。smabo-app が配るので、ブラウザでスマホのアドレスを開くだけで使えます。
サーバーに WebSocket でつなぎ（`/web` prefix）、ESP32・スマホの config / mode はサーバーの `/devices/…` を通して各機器の **REST** へ送ります。
Config タブの ESP32 のサーボ・走行・LiDAR の値は、「保存」を押したときにまとめて送ります。機能のオン・オフと、サーボの有効・無効はすぐに反映します。
Servo タブと画像処理の追従先は、ESP32 の設定ではなく関節の一覧 `/joint_info` を使います。LLM タブでは、文字での会話と、声での会話の記録を扱います。
smabo-web は smabo 本体（smabo-app・smabo-esp32）の画面で、ROS のことは扱いません。接続の確認の「外部端末」に、
サーバーが `/server/info` の `exts` で知らせる外部端末の一覧（アドレス・名前・バージョン・つながった時刻）を出します。外部端末の画面は扱いません。
Bluetooth（Web Bluetooth、Improv）で ESP32 に Wi-Fi の設定を送ることもできます。

#### 走行（Drive タブ）のキー操作

矢印キーを押している間だけ速度指令を送り、**キーを離したら**（またはウィンドウからフォーカスが外れたら）
すぐ停止（速度 0）を送ります。短く押しただけで、ESP32 のデッドマン（`dc.cmd_timeout`）まで進み続けることはありません。

#### リロード後の状態保持

ページを読み込み直しても、利用者が選んだ状態はブラウザの `localStorage` から戻します。
測定値・接続状態・実行中かどうかなどの「その場の状態」は保存しません。

<pre class="mermaid">
flowchart LR
    ui["利用者の操作&lt;br/&gt;（入力・選択・開閉）"] --&gt;|"usePersistentState"| ls[("localStorage&lt;br/&gt;smabo-ui:*")]
    ls --&gt;|"読み込み時に型を確認して復元&lt;br/&gt;（壊れた値は既定値）"| ui
</pre>

| 保存するもの | キー |
|---|---|
| サーバー（smabo-app）・ESP32・スマホの接続先 | `smabo-server-host`・`smabo-esp32-host`・`smabo-phone-host` |
| Drive の速度上限 | `smabo-ui:drive.*` |
| Face の表情名・発話の履歴、Log のフィルタ・送信欄、表情エディタの選択 | `smabo-ui:face.*`・`smabo-ui:log.*`・`smabo-ui:expr.*` |
| LLM の返事を読み上げるか | `smabo-ui:llm.*` |
| Config の各セクションの開閉 | `smabo-ui:details.*` |
| 言語・テーマ・タブの配置 | `smabo-web.lang`・`smabo-web.theme`・`smabo-web.workspace` |
| Sensors・Drive・Servo・Config のカードの並び、Servo の関節角 | `smabo-sensors-order`・`smabo-drive-order`・`smabo-arm-order`・`smabo-config-servos-order`・`smabo-arm-angles` |

### smabo-ros

ROS 2 が必要な機能（Nav2・MoveIt2）のための、任意のコンポーネントです（ROS 2 Jazzy、Docker、PC）。
`smabo_ros_bridge` の `hub_bridge` が smabo-app のサーバーに `/ext` のクライアントとしてつなぎ、
smabo のトピックを ROS 2 のトピックに変換します（[カチャカ](https://github.com/pf-robotics/kachaka-api)の ROS 2 ブリッジと同じ考え方）。
ナビゲーションと動作計画は、smabo-ros が自分で配る画面（Navigation / Motion Plan、リポジトリの `web/`）で操作します。
`ui_server` が画面を `:9091` で配り、画面は同じ PC の rosbridge_suite（`:9090`）につなぎます。
ブラウザで `http://<PC のアドレス>:9091/` を開いて使います。
トピックは ROS 2 でもそのままの名前（`/scan` など）で、smabo-ros の操作画面も rosbridge にそのままの名前で送ります。

<pre class="mermaid">
flowchart LR
    app{{"smabo-app のサーバー"}} &lt;--&gt;|"WS（/ext）"| hb["hub_bridge&lt;br/&gt;（smabo_ros_bridge）"]
    hb --&gt;|"/scan などを publish&lt;br/&gt;（時刻を ROS の時刻に直す）"| g["ROS 2 グラフ&lt;br/&gt;odom_node・Nav2・MoveIt2 …"]
    g --&gt;|"/cmd_vel・/joint_trajectory など"| hb
    app -. "WebRTC 映像" .-&gt; cam["webrtc_camera_node&lt;br/&gt;/camera/image_raw"]
    ui["smabo-ros の操作画面&lt;br/&gt;Navigation / Motion Plan（ui_server :9091）"] &lt;--&gt;|"rosbridge :9090"| g
</pre>

| ノード | 役割 |
|---|---|
| `hub_bridge` | smabo-app のサーバー ⇄ ROS 2。サーバーから受けたトピックをそのままの名前（`/scan` など）で publish し（ESP32 とスマホの時刻は ROS の時刻に換算して付け直す。`clock_sync.py`）、ROS 2 の `/cmd_vel`・`/joint_trajectory`・`/robot_face/expression`・`/robot_face/look_at`・`/speech/say` などをサーバーへ送る。smabo-web と smabo-app の指令の写しは `/observed/web/…`・`/observed/app/…` に出す。アクション `/smabo/say`・`/smabo/set_expression`（結果の返る指令）と、設定のサービス `/smabo/esp32/get_config` など（サーバーの `/devices/…` を通る）も持つ。自分の ROS 2 ドライバーを持つ台車・アームは、2 つ目の接続で機器としてつなぐ（`device_link.py`）。ROS 2 のノードが `/tools/list` に出したツールも、まとめてサーバーへ送る。切れたら `retry_s`（既定 2 秒）ごとにつなぎ直す |
| `odom_node` | サーバーの `/odom`（ROS 2 では `/server/odom`）→ ROS の時刻に付け直した `/odom` ＋ tf。`odom_source:=ros` では `/wheel_vels` と `/mobile_robot_info` から自分で計算 |
| `ui_server` | smabo-ros の操作画面（`web/` をビルドしたもの、`/opt/smabo_ui`）を HTTP（`:9091`）で配る |
| `robot_state_publisher` / `robot_model_server` | URDF の配信と、rosbridge 越しの URDF・SRDF・メッシュの提供（`/smabo/get_file`） |
| `robot_manager` | ナビゲーション・動作計画を、操作画面からそれぞれ別々に開始・停止する。動いている機能のモデルを合わせた URDF を robot_state_publisher に渡し、状態を `/robot/state`（`RobotState`）で知らせる。指令はサービス（`/robot/start_stack`・`/robot/stop_stack`・`/robot/reload_stack`・`/robot/set_model`）で受け、終わってから結果を返す |
| `stack_runner` | nav・plan のコンテナの中で、開始された機能（Nav2・MoveIt2）を、その機能のモデルで起動・停止する |
| `nav_manager` | Navigation の中で、SLAM（Cartographer）と地図上の自己位置推定（AMCL）を切り替え、地図を保存。指令はサービス（`/nav/start_mapping`・`/nav/save_map`・`/nav/start_navigation`・`/nav/stop`）で受け、終わってから結果を返す |
| `servo_trajectory_bridge` | MoveIt2 の軌道を `/joint_trajectory` として ESP32 へ渡し、`/joint_states` を見て結果を返す。軌道の終わりから 2 秒以内に、全部の関節が目標の ±0.05 rad に入れば成功、入らなければ `GOAL_TOLERANCE_VIOLATED`。知らない関節の指令は `INVALID_JOINTS` |
| `llm_tools` | Nav2・MoveIt2 を、smabo-app の LLM のツールとして登録する |
| `webrtc_camera_node` | smabo-app の WebRTC 映像を終端し、`sensor_msgs/Image`（`/camera/image_raw`）と `sensor_msgs/CameraInfo`（`/camera/camera_info`）を出す（自分のノードで画像を扱うための入口）。frame は `camera_optical_frame` |

smabo-ros は **core**・**nav**（Nav2）・**plan**（MoveIt2）の 3 つのコンテナに分かれ、どれも起動したままです。
ナビゲーションと動作計画は、操作画面の各タブで別々に開始・停止します。片方を開始しても、もう片方は止まらないので、
片方だけでも両方同時にでも動かせます。それぞれ自分で使うモデル（`smabo_description/robots/<名前>.yaml`：既定は
ナビゲーションが `mobile`、動作計画が `arm`。自分で書いたファイルも可）で起動します。core の `robot_manager` は、
動いている機能のモデルを合わせた URDF（両方なら `mobile + arm`）を robot_state_publisher に渡し、nav・plan の
コンテナの `stack_runner` は `/robot/state` を見て、開始された機能を子プロセスで起動・停止します。MoveIt は自分の
モデルの URDF・SRDF で計画します。台車とアームを両方持つモデル（モバイルマニピュレータ）を作れば、両方の機能で
そのモデルを選んで、1 つのモデルで両方を動かせます。起動したときは `SMABO_ROBOT` のモデルで、そのモデルにある機能が
すぐ動きます。どちらか一方のコンテナだけ（`docker compose up core nav`）でも動きます。

ロボットの速さ・大きさ・関節の範囲は、ESP32 の設定の 1 か所に書きます。サーバーがそれを `/mobile_robot_info`・`/joint_info` にして知らせ、
smabo-ros は機能を開始するときに取り込みます（`robot_limits.py`）。Nav2 の速さは `nav2_params.yaml` とロボットの上限の遅いほう、
`robot_radius` は本体のほうが大きければ本体に合わせ、URDF と MoveIt の関節の範囲はロボットの値、関節の速さは遅いほうです。
ファイルに残すのは、走り方の調整と、ロボットがつながっていないときの値です。動いている間に設定が変わっても、走行中に止めないように
起動し直さず、警告を出します。アップロードしたパッケージはそのまま使います。
コンテナは同じホストネットワークで ROS 2（DDS）を話します。
nav コンテナの中の SLAM と AMCL の切り替えは `nav_manager` が子プロセス（`child_process.py` の
`start_group` / `stop_group`）で行います。プロセスグループ全体に SIGINT → SIGTERM → SIGKILL を
段階的に送り、古いノードが消えてから次を起動します。

<pre class="mermaid">
flowchart TB
    cfg["操作画面&lt;br/&gt;（開始・停止のサービス）"]
    subgraph bringup["core コンテナ（bringup.launch.py・いつも）"]
        hb2["hub_bridge"]
        rb["rosbridge :9090"]
        uis["ui_server :9091"]
        od["odom_node"]
        rsp["robot_state_publisher&lt;br/&gt;robot_model_server"]
        cam2["webrtc_camera_node"]
        sm["robot_manager"]
    end
    subgraph navc["nav コンテナ（いつも）"]
        nr["stack_runner"]
        nav["nav.launch.py"]
    end
    subgraph planc["plan コンテナ（いつも）"]
        pr["stack_runner"]
        plan["plan.launch.py"]
    end
    cfg -.-&gt; sm
    sm -.-&gt;|"URDF"| rsp
    sm -.-&gt;|"/robot/state"| nr
    sm -.-&gt;|"/robot/state"| pr
    nr --&gt;|"開始されたら（子プロセス）"| nav
    pr --&gt;|"開始されたら（子プロセス）"| plan
    nav --&gt; nav2["Nav2&lt;br/&gt;planner・controller・bt_navigator"]
    nav --&gt; nm["nav_manager"]
    nm --&gt;|"mapping（子プロセス）"| carto["Cartographer"]
    nm --&gt;|"navigation（子プロセス）"| amcl["map_server + AMCL"]
    plan --&gt; mg["move_group（MoveIt2）"]
    plan --&gt; stb["servo_trajectory_bridge"]
</pre>

#### smabo-ros の操作画面の Navigation タブ

Navigation タブは、地図を作る **SLAM** と、保存した地図の上で動く **Navigation** の 2 つのサブタブに分かれます。
どちらも smabo-ros の nav コンテナ（Nav2）を使い、3D ビューは共通です。

<pre class="mermaid">
flowchart TB
    subgraph nav["Navigation タブ"]
        direction TB
        sub{"サブタブ"}
        subgraph slam["SLAM"]
            s1["Start SLAM ⇄ Stop（1 つのボタン）"]
            s2["マップ名 + Save&lt;br/&gt;保存できたら SLAM を止める"]
        end
        subgraph navi["Navigation"]
            n1["保存済みの地図を選ぶ"]
            n2["Start Navigation ⇄ Stop"]
        end
        subgraph view["3D ビュー（共通）"]
            v1["Pose Estimate・Nav2 Goal・Cancel goal&lt;br/&gt;（Navigation で地図ナビ中だけ）"]
            v2["Display（レイヤーの表示切り替え、右上）"]
            v3["ポインタの座標（map / odom / base_link）"]
        end
        sub --&gt; slam
        sub --&gt; navi
    end
    slam -. "もう片方が動いていれば&lt;br/&gt;止めてよいか確認" .- navi
</pre>

| 部分 | 動き |
|---|---|
| Start / Stop | 1 つのボタン。そのサブタブの側（SLAM か地図ナビ）が動いていれば Stop、止まっていれば Start。Nav2 が動いていないとき（Nav2 を開始していない・nav コンテナがない）と、nav_manager の処理中は押せない |
| 起動の仕方 | Nav2 は、「Nav2 を開始」してから止めるまで、nav コンテナで動いている。サービス `/nav/start_mapping`（SLAM）・`/nav/start_navigation`（地図ナビ）・`/nav/stop`（止める）で、Nav2 を止めずに切り替える |
| 切り替えの確認 | もう片方が動いているときは「Stop it and start …?」と確認してから切り替える（SLAM を止めると保存していない地図は消える） |
| Save | サービス `/nav/save_map` を呼び、成功（`success`）が返ったら SLAM を止める（`/nav/stop`）。失敗したら SLAM を続ける |
| 矢印ツール | SLAM 中は出さない（SLAM が自分で位置を推定する）。Cancel goal は Nav2 Goal を送ってから、着く・断られる・取り消すまでの間だけ押せる |
| Display | レイヤー（Map・Global / Local costmap・Plan・Footprint・Particles・Scan・Robot）。Particles は既定で非表示 |

コンテナ内の DDS（Fast DDS）は UDP だけを使い、共有メモリのトランスポートは使いません（`docker/fastdds_udp.xml`）。

> 共有メモリ（SHM）を使うと、ノードの再起動を繰り返したときに残った共有メモリのせいで、ノードの
> 送信が止まる（デッドロックする）ことがありました。`FASTRTPS_DEFAULT_PROFILES_FILE` で UDP だけのプロファイルを
> 既定にし、コンテナの起動時に `/dev/shm` の Fast DDS のファイルを消します。

#### Navigation の起動と、SLAM / 地図ナビの切り替え

nav コンテナの `stack_runner` は、「Nav2 を開始」されると Nav2 を動かし、`nav_manager` は何も始めずに待ちます（`off`）。
`SMABO_MAP` に地図の名前を渡すと、最初に起動したときだけ、その地図で AMCL を始めます（`nav.launch.py` の `map` 引数。`slam:=true` なら SLAM）。
その後の開始・切り替え・停止は `nav_manager`（サービス `/nav/…`）が担い、Nav2 は動かしたままです。
地図が無ければ何も止めずに `no such map` を返します。

<pre class="mermaid">
stateDiagram-v2
    direction LR
    [*] --&gt; 停止 : nav コンテナの起動
    停止 --&gt; mapping : /nav/start_mapping
    停止 --&gt; navigation : /nav/start_navigation
    mapping --&gt; navigation : /nav/start_navigation（同じ地図なら位置を引き継ぐ）
    navigation --&gt; mapping : /nav/start_mapping
    mapping --&gt; mapping : /nav/save_map（地図を保存）
    mapping --&gt; 停止 : /nav/stop
    navigation --&gt; 停止 : /nav/stop
    state mapping {
        [*] --&gt; Cartographer
    }
    state navigation {
        [*] --&gt; map_server_AMCL
    }
</pre>

smabo-ros の操作画面の SLAM タブで保存したときの流れ:

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-ros の操作画面（SLAM タブ）
    participant nm as nav_manager

    web-&gt;&gt;nm: サービス /nav/save_map（name: room_1）
    Note over nm: map_saver_cli で room_1.yaml / .pgm を書く
    alt 保存できた
        nm--&gt;&gt;web: success: true
        web-&gt;&gt;nm: サービス /nav/stop
        Note over web: Navigation タブで room_1 を選んで Start Navigation
    else 失敗
        nm--&gt;&gt;web: success: false、message: "save failed: …"
        Note over web: SLAM は続ける（地図を失わない）
    end
</pre>

#### Nav2 の調整（smabo 向け）

`smabo_navigation/config/nav2_params.yaml` のうち、smabo の重さとモータに合わせて変えた値です。

| 項目 | 値 | 理由 |
|---|---|---|
| `FollowPath.rotate_to_goal_heading` | `true` | ゴールに着いたあとの向き合わせを RotationShim がその場回転で行う（DWB に任せると止まりかけの低速で時間がかかった） |
| `FollowPath.max_angular_accel` | `10.0` | RotationShim は「今の速度＋加速度÷周波数」までしか出さないので、2.0 では止まった状態から 0.2 rad/s しか出ず回らなかった |
| `acc_lim_theta` / `decel_lim_theta` | `8.0` / `-8.0` | DWB の探索範囲が最低回転速度に届くように |
| `min_speed_xy` / `min_speed_theta` | `0.05` / `0.75` | 遅すぎる指令ではモータが鳴るだけで動かない。どちらかを超える軌道だけを候補にする（OR） |
| `always_send_full_costmap` | `true`（global / local） | 差分（`costmap_updates`）を使わない表示でも、コストマップがずれて見えないように |
| velocity_smoother `feedback` | `OPEN_LOOP` | 実測の速度に引きずられず、指令を素直に滑らかにする |

> **カメラ映像は WebSocket をバイパス**します。映像を
> `/camera/image/compressed`（base64 JSON）として通すとリアルタイム性が落ちます。そこで
> smabo-ros は **WebRTC 終端ノード**（`webrtc_camera_node`）を持ち、smabo-app からの WebRTC 映像を
> 終端してフレームを取り出し、**ネイティブ ROS の `sensor_msgs/Image`（`/camera/image_raw`）として DDS に publish** します。
> WebRTC のシグナリング（`/webrtc/*`、小さいメッセージ）は、サーバーと `hub_bridge` を通ります。

#### LiDAR スキャンの時刻と回転中の歪み補正

LiDAR は 1 周を約 0.1 秒かけて測ります。ロボットがその場で 1 rad/s で回ると、1 周の間に約 6° 向きが変わるので、
1 枚のスキャンが「ねじれ」ます。Cartographer は、i 番目の光線を `stamp + i × time_increment` に測ったとして、
オドメトリ（と IMU）からその瞬間の姿勢で光線を置き直し、このねじれを取り除きます。そのために次の 2 つをそろえています。

| どこで | 何を |
|---|---|
| smabo-esp32（`lidar_ld06.py`） | 光線を**測った順**（1 周の始まり＝LiDAR の生の角度 0 から）に並べる。時計回りの LiDAR では `angle_increment` が負。`stamp` は 1 周の始まり、`time_increment = scan_time / bins` |
| smabo-ros（`hub_bridge` の `clock_sync.py`） | ESP32 の時計（起動からの ms）を ROS の時刻に換算する。受信した時刻をそのまま使わない |

<pre class="mermaid">
sequenceDiagram
    participant L as LiDAR（時計回り）
    participant E as smabo-esp32
    participant R as hub_bridge（smabo-app 経由）
    participant C as Cartographer

    Note over L,E: 1 周（約 0.1 秒）：生の角度 0° → 359° の順に測る
    L-&gt;&gt;E: 点（UART）
    E-&gt;&gt;E: ranges[i] = 生の角度 i° の距離（測った順）
    E-&gt;&gt;R: /scan（stamp = 1 周の始まり[ESP32 の時計]、time_increment、scan_time）
    Note over E,R: Wi-Fi の遅れ：ふつう数 ms、まれに 1 秒近く
    R-&gt;&gt;R: 時計のずれ = 直近 30 秒の min(受信時刻 − (stamp + scan_time))
    R-&gt;&gt;C: /scan（stamp = ESP32 の stamp + 時計のずれ）
    C-&gt;&gt;C: 光線 i の時刻 = stamp + i × time_increment で姿勢を補間して置き直す
</pre>

- **受信時刻を使わない理由**: 実測では、スキャンの遅れは中央値で数 ms ですが、まとめて届くことがあり、90% 点で 50 ms、最大 1 秒でした。受信時刻を付けると、そのスキャンを「別の向きで測った」ことになります。
- **時計のずれの求め方**（`ClockSync`）: 直近 30 秒でいちばん速く届いたメッセージの「受信時刻 − 送信時刻」を時計のずれとします。ESP32 の時計の進み方のずれ（数十 ppm）は 30 秒の窓で追従し、ESP32 が再起動して時計が 0 に戻ったら（5 秒以上の飛び）推定し直します。実測では、換算後の stamp は前のスキャンの終わりと 0.2 ms 以内でつながりました。
- **シミュレータ**: smabo-sim の LiDAR は全方向を一瞬で測るので、`time_increment = 0`（補正しない）。

#### スマホ IMU の評価（2026-11-22 の実測）

smabo-app の `/imu/data`（加速度・角速度）を、SLAM の回転推定に使えるかを実機で確かめました。
基準は LiDAR のスキャン照合（回転の前後で止まった状態のスキャンを比べ、一致誤差 4〜5 mm）です。

| 項目 | 結果 |
|---|---|
| 頻度・遅れ | 約 20 Hz。スマホの時計はホストより約 0.13 秒進んでいた（受信側で付け直す必要がある） |
| 静止時 | ジャイロの平均はほぼ 0、ばらつき 0.0005〜0.0015 rad/s（OS が補正済み） |
| 付け方 | 横向き・画面が前。スマホの x 軸が真上（加速度 +9.76 m/s²）。重力の向きでどちら向きに付けたかを判別できる |
| 回転量（実際 +370° / −365°） | ジャイロ +383° / −385°（**+4%**）、オドメトリ +353° / −351°（**−4%**） |
| 回転の速さの一致 | ジャイロとオドメトリの相関 0.99、時間のずれ 0.02 秒 |

<pre class="mermaid">
xychart-beta
    title "その場回転 1 回あたりの回転量（LiDAR = 基準）"
    x-axis ["左回り", "右回り"]
    y-axis "回転量 (deg, 絶対値)" 330 --&gt; 400
    bar [383, 385]
    bar [370, 365]
    bar [353, 351]
</pre>

> 棒は左から順にジャイロ・LiDAR（実際）・オドメトリ。ジャイロは多め、オドメトリは少なめで、どちらも一定の倍率（約 0.96 と約 1.045）で直せる。

結論: スマホ IMU は雑音が少なく使えますが、倍率の補正が要ります。1 スキャンの間（約 0.1 秒）の誤差は 0.3° 程度で
スキャン照合が直せるため、回転で地図がずれる主な原因ではありませんでした。主な原因は上の「スキャンのねじれ」と回転の速さで、
SLAM 中は回転を遅く（例えば 0.5 rad/s 程度に）すると改善が見込めます（未検証）。

### smabo-esp32（概要）

ESP32 上の MicroPython ファームウェア。サーボ（PCA9685）・DC モータ（TB6612FNG）・エンコーダ・
LiDAR（LD06 / LD19）を制御 / 取得します。smabo-app のサーバーに WebSocket でつなぎ（`/esp32` prefix）、
設定とモードは自身の REST API（`:80`）で受けます。**詳細は §1 以降**を参照してください。

### smabo-sim

実機なしで ESP32 とスマホの代わりをするシミュレータです。サーバーへの接続、トピック、REST API
（`GET/POST /config`、`POST /mode`、`GET /status`。ポート 80 が使えないときは 8080）は実機と同じなので、
smabo-web とサーバーはシミュレータと実機を区別しません。スマホなしで試すときは、PC で `dart run smabo_hub` を動かしてつなぎます。走行の制御部（`firmware.DriveFirmware`）と設定の既定値
（`config.DEFAULTS`）は smabo-esp32 の `dc_motors.py`・`config.py` の写しで、
`tests/test_firmware_parity.py` が隣にある smabo-esp32 のファイルを読み込み、既定値と駆動の出力（duty）が
一致することを確認します（smabo-esp32 が無いときは skip）。

<pre class="mermaid">
flowchart LR
    subgraph esp["smabo-esp32（実機）"]
        dc["dc_motors.py"]
        cf["config.py DEFAULTS"]
        wp["wheel_publisher.py（trim）"]
    end
    subgraph sim["smabo-sim"]
        fw["firmware.DriveFirmware"]
        sc["config.DEFAULTS"]
        rb["robot.py（/wheel_vels・/scan）"]
    end
    t{{"tests/test_firmware_parity.py"}}
    dc -. "写し" .-&gt; fw
    cf -. "写し" .-&gt; sc
    wp -. "写し" .-&gt; rb
    t --&gt;|"両方を読み込んで比べる"| esp
    t --&gt; sim
    sim --&gt;|"同じトピック・同じ REST"| srv["サーバー（smabo-app / dart run smabo_hub）"]
</pre>

### smabo-protocol

トピック表（[トピック一覧](#トピック一覧)）の一次情報 `protocol.json` と、各リポジトリ向けの写しを作る
`gen.py` を持ちます。トピックを足すときは `protocol.json` を直して `gen.py` を実行し、
生成された写しを各リポジトリに入れます。

<pre class="mermaid">
flowchart LR
    pj[("protocol.json&lt;br/&gt;トピック・型・送り手・受け手")] --&gt; gen["gen.py"]
    gen --&gt; b["smabo-ros&lt;br/&gt;smabo_ros_bridge/protocol_gen.py"]
    gen --&gt; s["smabo-sim&lt;br/&gt;（Python）"]
    gen --&gt; e["smabo-esp32&lt;br/&gt;protocol_gen.py"]
    gen --&gt; w["smabo-web&lt;br/&gt;（TypeScript）"]
    gen --&gt; a["smabo-app&lt;br/&gt;protocol.g.dart"]
    b --&gt; ci{{"各リポジトリの CI&lt;br/&gt;写しが古ければ失敗"}}
    s --&gt; ci
    e --&gt; ci
    w --&gt; ci
    a --&gt; ci
</pre>

---

## 画像処理（物体検出と追従）

smabo-app が、自分のカメラの静止画を `capture_fps`（`/vision/config`、スマホでは最大 10 fps）の頻度で取り出して物体の**画像内位置**を算出し、
`vision_msgs/Detection2DArray` 互換で配信します。
その検出結果から、<strong>目（`/robot_face/look_at`）・首サーボ（`/joint_trajectory`）・走行（`/cmd_vel`）</strong>の
各 behavior が「対象を向く／追従する」動きを生成します。検出（知覚）と振る舞い（behavior）を
分離し、同じ検出結果を複数アクチュエータで再利用できる構成です。

> 検出は OpenCV（dartcv4）を使い（`lib/core/vision/detectors.dart`）、設定・幾何変換・各 policy は
> `vision_logic.dart` にまとめています。
> 検出はバックグラウンドの isolate で動かし、顔や画面の描画を止めません。

### データフロー

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app
    participant web as smabo-web
    participant esp32 as smabo-esp32

    web-&gt;&gt;app: /vision/config（mode/color/speak/behaviors/capture_fps …）
    Note over app: カメラの静止画を取り出し、isolate で検出（aruco/color/face/qr）
    app-&gt;&gt;web: /vision/detections（Detection2DArray）・/vision/markers（String）
    Note over app: 最大面積の検出 → 方向に変換 → 各 policy
    Note over app: 目を向ける（アプリの中で /robot_face/look_at）
    app-&gt;&gt;esp32: /joint_trajectory（首を向ける）
    app-&gt;&gt;esp32: /cmd_vel（台車で追従）
    Note over app: AR/QR 文字列の発話（任意）
    app-&gt;&gt;web: カメラ映像（WebRTC、プレビュー ON 時のみ）
</pre>

### 処理モード

| モード | 内容 | 文字列配信 |
|---|---|---|
| `off` | 無効 | — |
| `aruco` | AR マーカー検出（位置＋ID）。辞書は `aruco_dict`（`"ALL"` で全辞書走査） | マーカー番号 → `/vision/markers` |
| `color` | 指定色の物体の中心（HSV しきい値）。色はカラーパレットの任意 RGB（`color_rgb`）または名前付きプリセット | — |
| `face` | 顔検出（OpenCV Haar） | — |
| `qr` | QR コード（位置＋内容） | 内容 → `/vision/markers` |

> `speak=true` のとき、`aruco` の番号 / `qr` の内容を smabo-app が自分で読み上げます（`/speech/say` は通らず、結果も出ません）。
> 同じ文字列の連投は smabo-app 側で抑制（変化時のみ発話）します。

### 処理の置き場所

| 役割 | smabo-app |
|---|---|
| 検出 | カメラの静止画 → `detectors.dart`（isolate） → `/vision/detections`・`/vision/markers` を配信 |
| gaze policy | detections → 顔の視線（アプリの中） |
| neck policy | detections → `/joint_trajectory`（関節角度はサーバーが届ける `/joint_states`、どの関節があるかは関節の一覧 `/joint_info` を使う） |
| drive policy | detections → `/cmd_vel`（台車で追従） |
| 制御 | `/vision/config` をサーバーが smabo-app へ届ける |

> 検出の前に、幅 640 px を超えるフレームは縮小します。検出中に次の静止画の時刻が来たら、その回は飛ばします。

### 制御メッセージ（/vision/config）

smabo-web → smabo-app。`std_msgs/String` の `data` に設定 JSON（文字列）を入れます。**部分指定**でよく、smabo-app は現在値に **deep-merge**（`target_joints` / `behaviors` / `drive` はキー単位でマージ、スカラは置換）して保持します。更新後は smabo-app が**正規化済みスナップショットを全 UI に配信**し、サーバーは最後の値を控えて、新しく接続した UI に接続直後に送ります。

```json
{
  "enabled": true,
  "mode": "color",
  "color": "red",
  "color_rgb": "#1e90ff",
  "color_hue_tol": 12,
  "color_s_min": 70,
  "color_v_min": 60,
  "min_area_frac": 0.0008,
  "capture_fps": 30,
  "aruco_dict": "DICT_4X4_50",
  "speak": false,
  "hfov_deg": 60.0,
  "target_marker_id": null,
  "target_joints": {"pan": "head_pan", "tilt": "", "pan_sign": 1.0, "tilt_sign": 1.0,
                    "kp": 0.5, "ki": 0.0, "kd": 0.03, "lost_tolerance": 0},
  "behaviors": {"look_at": true, "servo": false, "drive": false},
  "drive": {"target_area_frac": 0.10,
            "kp_ang": 1.5, "ki_ang": 0.0, "kd_ang": 0.15,
            "kp_lin": 2.0, "ki_lin": 0.0, "kd_lin": 0.0,
            "max_ang": 1.0, "max_lin": 0.20, "deadzone": 0.02, "lost_tolerance": 0}
}
```

| キー | 説明 |
|---|---|
| `enabled` / `mode` | 有効無効 / 検出モード（off / aruco / color / face / qr） |
| `color` | 色モードの**名前付きプリセット**（red / orange / … / purple）。`color_rgb` が未設定のときに使う |
| `color_rgb` | 色モードの**任意の対象色**（カラーパレットから取得した `#RRGGBB` または `[r,g,b]`）。設定時は `color` より優先 |
| `color_hue_tol` | `color_rgb` の色相許容幅（OpenCV H 0–179 の±半幅。大きいほど広く拾う） |
| `color_s_min` / `color_v_min` | 色モードの彩度・明度の下限（0–255）。下げるほど淡い/暗い色も拾う（誤検出増） |
| `min_area_frac` | 検出の最小サイズ（フレーム面積に対する割合）。これ未満の検出を全モードで除外（微小ノイズ・ALL の誤検出抑制） |
| `capture_fps` | 検出に回すフレームの頻度（1〜30 fps）。高いほど追従の反応が速く、CPU と帯域を使う |
| `aruco_dict` | AR モードの辞書（例 `DICT_4X4_50`）。印刷したマーカーと一致が必要。`"ALL"` で代表的な全辞書を走査（少し重く・誤検出増）。検出器はキャッシュ |
| `speak` | 検出文字列を読み上げるか |
| `hfov_deg` | カメラ水平画角（pixel → 角度の変換に使用） |
| `target_marker_id` | 追従を優先する AR ID（null＝最大面積） |
| `target_joints` | 首 policy が動かす関節（`pan`、`tilt` は空なら動かさない）・符号・PID ゲイン・見失いを許すフレーム数 |
| `behaviors` | look_at / servo / drive の個別有効化 |
| `drive` | 追従の目標サイズ率・旋回と前後の PID ゲイン・上限速度・不感帯・見失いを許すフレーム数 |

### 起動時初期値とメッセージ型の選定

**起動時初期値と保存**：smabo-app は画像処理の設定を端末に保存します（`shared_preferences` の `smabo_vision_config`）。

- 起動時に読み込み、`/vision/config` で変わるたびに保存します。保存が無ければ組み込み既定（`mode=off`・検出無効・`behaviors.look_at=true`・首は `head_pan` のみ・tilt なし）で起動します。

**型の選定（なぜ設定は String + JSON か）**：検出結果のような**データプレーンは標準型**（`vision_msgs/Detection2DArray`・`geometry_msgs/PoseStamped`）で相互運用性を確保する一方、**設定だけは `std_msgs/String`＋JSON** にしています（項目の決まった指令や結果は専用の型です）。設定は mode/color/target_joints/behaviors/drive と異種・入れ子・追加が多く、これに合う標準 ROS メッセージ型が無いこと、1 トピックに集約でき型変更なしでフィールド追加できること、rosbridge/Web から扱いやすいことが理由です。

### メッセージ定義（vision）

**`/vision/detections` — vision_msgs/Detection2DArray**（smabo-app → smabo-web・smabo-ros）

```json
{
  "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "camera_optical_frame"},
  "source_img_width": 640, "source_img_height": 480,
  "detections": [{
    "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "camera_optical_frame"},
    "bbox": {"center": {"position": {"x": 320.0, "y": 180.0}, "theta": 0.0},
             "size_x": 96.0, "size_y": 96.0},
    "results": [{"hypothesis": {"class_id": "face", "score": 0.92}}]
  }]
}
```

> `class_id` は AR=マーカー番号、color=色名、face=`"face"`、qr=内容。`center.position` は**画素**座標。
> `source_img_width/height` は標準外の補助フィールド（消費側が画素→正規化する手掛かり）。

**`/vision/markers` — smabo_interfaces/Markers**（AR 番号 / QR 内容）

```json
{"values": ["3", "7"]}
```

### policy（pixel→方向→各指令）

最大面積（または指定 AR ID）の検出を対象に、画素位置と画角から**ロボット座標系の方向ベクトル**
`(x=前, y=左, z=上)` を求め（`bbox_to_direction`）、各 behavior に変換します。

<pre class="mermaid">
flowchart LR
    det["/vision/detections"] --&gt; pick["対象を選ぶ&lt;br/&gt;target_marker_id か 最大面積"]
    pick --&gt; dir["bbox_to_direction&lt;br/&gt;画素 + hfov → (x 前, y 左, z 上)"]
    dir --&gt;|"behaviors.look_at"| g["gaze&lt;br/&gt;/robot_face/look_at"]
    dir --&gt;|"behaviors.servo"| n["neck PID&lt;br/&gt;/joint_trajectory"]
    dir --&gt;|"behaviors.drive"| d["drive PID&lt;br/&gt;/cmd_vel"]
    pick --&gt;|"見失った"| stop["lost_tolerance を超えたら&lt;br/&gt;PID リセット・停止"]
</pre>

- **gaze → 視線**：方向ベクトルを `/robot_face/look_at`（PoseStamped の `position`）と同じ形で顔に渡す
- **neck → `/joint_trajectory`**：誤差 `pan = atan2(y, x)`、`tilt = atan2(z, hypot(x, y))`（符号は `pan_sign` / `tilt_sign`）を PID に通し、今の関節角に足した角度を送る
- **drive → `/cmd_vel`**：
  - 旋回：画像中心からの横ずれ `u_n`（−1〜1）を 0 にする PID で `angular.z` を決める。
  - 前後：見かけの大きさ `sqrt(面積率)`（距離にほぼ反比例）を `sqrt(target_area_frac)` に近づける PID で `linear.x` を決める。不感帯 `deadzone` の中では止まる。
  - 対象が正面から大きく外れている（`|u_n| > 0.5`）間は前進しない。対象を見失ったら停止する。

PID の積分と微分はフレームをまたいで保持し、`lost_tolerance` フレームを超えて見失うとリセットします。

> 手動操作との競合：vision 有効時のみ各 policy が出力します。gaze は smabo-web の Face タブの手動 GazePad と同じ `/robot_face/look_at` を共有するため、**vision の gaze が有効な間は Face タブの GazePad を無効化**して排他にします（「Vision is controlling gaze」と表示）。neck / drive も vision 有効時はその出力が優先されます。

---

## 関節と移動ロボットの共通の情報（/joint_info ・ /mobile_robot_info）

ロボットを動かす機器（今は主に ESP32）は変わりうるものとし、関節や台車を動かす側は、その機器の設定を直接読みません。
代わりに、サーバーが配る 2 つの情報を読みます。

<pre class="mermaid">
flowchart LR
    esp["smabo-esp32&lt;br/&gt;/config"] --&gt;|"サーバーが作る"| hub{{"サーバー&lt;br/&gt;joints.dart・mobile_robot.dart"}}
    own["ほかの機器&lt;br/&gt;/esp32/joint_info・/esp32/mobile_robot_info"] --&gt;|"そのまま使う"| hub
    hub --&gt; j["/joint_info&lt;br/&gt;関節の一覧"]
    hub --&gt; b["/mobile_robot_info&lt;br/&gt;移動ロボットの情報"]
    j --&gt; u["LLM のツール・smabo-web・画像処理の追従・外部のプログラム"]
    b --&gt; v["LLM のツール・オドメトリ・smabo-web・外部のプログラム"]
</pre>

| 情報 | 中身 | 作り方 |
|---|---|---|
| `/joint_info` | 関節の名前・種類（回転 / 直動）・範囲・速さの上限・有効か・実際の角度を読めるか。任意でアームの形（`arms`） | ESP32 の `/config` の `servos` から。機器が `/esp32/joint_info` を送れば、それを使う |
| `/mobile_robot_info` | 走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径・`/odom` の frame 名と共分散 | ESP32 の `/config` の `dc`・`encoder` から。機器が `/esp32/mobile_robot_info` を送れば、それを使う |

- サーバーは、内容が変わったときと、相手がつながったときに送ります。機器が複数あるときは、関節の一覧を 1 つにまとめます。切れた機器の分は消えます。
- 単位は `/joint_trajectory`・`/joint_states` と同じ rad・m・秒です。チャンネルやパルス幅のような部品ごとの値は ESP32 の設定に残り、見るのは設定画面だけです。
- `arms` は、`base_link` から手先までの関節の並び（URDF の joint と同じ意味）です。ESP32 は送らないので、アームの関節が `arm_joint_1`〜`arm_joint_4` だけのときは、サーバーが smabo のアームの形を使います。

ESP32 以外のプログラムが機器になるときは、`/cmd_vel` が 0.5 秒とぎれたら止まる、サーバーとの接続が切れたら止まる、という決まりを機器の側で守ります。
詳しくは smabo-protocol の README「外部のプログラムが機器にもなる方法」を参照してください。

### 距離センサーと障害物（/range ・ /sensor_info）

障害物の手前で止まる判断は、サーバーの `obstacles.dart` が行います。センサーの種類は知らず、どの値も「ロボットのまわりの床の上の点」に直してから見ます。
そのため、`/range` を送るだけで、どのセンサーも使えます。

<pre class="mermaid">
flowchart LR
    li["LiDAR"] --&gt;|"/scan"| ob{{"obstacles.dart&lt;br/&gt;進む先の空き"}}
    us["自分で足したセンサー&lt;br/&gt;sensor_〇〇.py"] --&gt;|"/range"| ob
    pc["ほかの機器&lt;br/&gt;（Raspberry Pi など）"] --&gt;|"/esp32/range・/esp32/sensor_info"| ob
    cfg["ESP32 の /config&lt;br/&gt;sensors・lidar"] --&gt;|"取り付け位置"| ob
    ob --&gt; mv["move&lt;br/&gt;近づくと遅くし、10 cm 手前で止まる"]
    ob --&gt; gd["get_distances"]
</pre>

| 決まり | 値 |
|---|---|
| 見る範囲 | 進む向きの、ロボットの幅（両側に 2 cm の余裕）の中 |
| 止まる位置 | ロボットの端から 10 cm 手前。結果は `aborted`（`obstacle`）で、残りの距離と、見つけたセンサーの名前を返す |
| 古い値 | 0.6 秒より古い値は使わない。走行中にセンサーの値が来なくなったら止まる（`distance_sensor_went_silent`） |
| センサーがないとき | 止まらずに走り、結果で「見ていない」と伝える |
| ロボットの大きさ | `/mobile_robot_info` の `size`。なければ smabo の大きさ（前 7 cm・後ろ 7.5 cm・左右 8 cm） |

止まるのは LLM と MCP のツール `move` だけです。人の操作や、外部のナビゲーションには働きません。

---

## LLM と MCP

LLM を使うための部品は、サーバー（`smabo_hub` の `llm/`）にあります。スマホの中のサーバーでも、PC で `dart run smabo_hub` したサーバーでも同じです。
LLM が決めるのは「何をするか」だけで、動かし方・速さの上限・止める条件は、サーバーと ESP32 が持ちます。

<pre class="mermaid">
flowchart LR
    voice["声&lt;br/&gt;（音声認識の結果）"] --&gt; agent
    text["文字&lt;br/&gt;/llm/chat・/llm/prompt"] --&gt; agent
    subgraph hub["サーバー（smabo_hub の llm/）"]
        agent["会話ホスト&lt;br/&gt;agent.dart"]
        mcp["MCP サーバー&lt;br/&gt;mcp.dart（/mcp）"]
        tools["ツールの層&lt;br/&gt;tools.dart"]
        agent --&gt; tools
        mcp --&gt; tools
    end
    agent &lt;--&gt;|"HTTP"| llm["LLM のサービス"]
    host["MCP に対応した外のアプリ"] --&gt; mcp
    tools --&gt; app["smabo-app&lt;br/&gt;発話・表情・写真"]
    tools --&gt; dev["ロボットを動かす機器&lt;br/&gt;走行・サーボ"]
    tools --&gt; ext["外部のプログラム&lt;br/&gt;（登録したツール）"]
</pre>

| 部品 | ファイル | 役割 |
|---|---|---|
| ツールの層 | `tools.dart`・`schema.dart` | すべてのツールの呼び出しが通る。ツールがあるか・引数が形に合うか・許可されているかを確かめて実行し、結果を返す |
| 体を動かすツール | `motion.dart` | 走行・旋回・サーボ・アームの手先・グリッパー |
| センサーを読むツール | `senses.dart` | 画像処理の結果・LiDAR の距離・スマホの傾き・GPS の位置 |
| 会話ホスト | `agent.dart` | 話しかけられたことを LLM に渡し、LLM が選んだツールを実行し、返事を読み上げる |
| LLM の呼び出し | `llm_client.dart` | OpenAI 互換と Claude（Messages API） |
| `/llm/prompt` の受け口 | `inbox.dart` | `id` を読み、同じ依頼を 2 回処理しない |
| 音声認識（LLM とは別） | `../speech_input.dart`・`stt.dart` | 音声認識をする場所の設定（`/speech/config`）、外部サービスの API の呼び出し、機能拡張への依頼の `id` |
| MCP サーバー | `mcp.dart` | `/mcp`（Streamable HTTP）。外のアプリに同じツールを見せる |
| ツールに許可すること（LLM とは別） | `permissions.dart` | `GET/POST /tools/config`。LLM と MCP サーバーの両方に効く |
| 設定と API | `llm_config.dart`・`llm_service.dart` | `GET/POST /llm/config`・`POST /llm/test`・`POST /llm/chat` |

### ツール

MCP サーバーは 1 つだけです。次のツールは、サーバーが自分で持ちます。

| ツール | 内容 | 使えるとき |
|---|---|---|
| `say`・`set_expression` | 話す・表情を変える | smabo-app の接続中 |
| `get_status` | 接続・部品・サーボの角度・手先の位置・オドメトリを読む | いつでも |
| `get_distances` | まわりの 8 方向の距離と、距離センサーの値を読む | LiDAR か距離センサーのデータが来ている |
| `get_posture` | スマホの傾きと、動かされているかを読む | IMU がオン |
| `look` | カメラで写真を撮る | `allow_camera` を許可し、カメラがオン |
| `get_detections` | 画像処理の結果を読む | 同上で、画像処理もオン |
| `get_location` | GPS の位置を読む | `allow_location` を許可し、GPS の位置が来ている |
| `move`・`turn` | まっすぐ走る・その場で回る | `allow_motion` を許可し、走行の機能がオン |
| `move_servo` | サーボを 1 つ動かす | `allow_motion` を許可し、サーボの機能がオン |
| `move_arm`・`set_gripper` | アームの手先を動かす・グリッパーを開閉する | 同上で、アームの形がわかる |
| `stop` | すぐに止める | 動かすツールが使えるとき |

`allow_motion`・`allow_camera`・`allow_location` は、どれも既定はオフです（[ツールに許可すること](#ツールに許可すること)）。会話ホストは返事をそのまま読み上げるので、LLM に `say` は見せません。
引数などの詳細は smabo-app の README「LLM と MCP」を参照してください。

> **部品の接続状態**: `get_status` は、LiDAR とエンコーダーの状態を、サーバーに届いているデータ（`/scan`・`/wheel_vels`）から判断します。
> そのため、`GET /status` のない機器でも使えます。サーボの基板は、`GET /status`（§5-3）があるときだけわかります。

### 会話の流れ

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app（顔・声）
    participant srv as サーバー（会話ホスト・ツールの層）
    participant llm as LLM のサービス
    participant dev as ESP32

    app-&gt;&gt;srv: /speech_to_text「30 センチ前に進んで」
    srv-&gt;&gt;llm: 会話の履歴とツールの一覧
    llm--&gt;&gt;srv: move(distance_m: 0.3)
    Note over srv: 許可・引数・ほかの操作を確かめる
    srv-&gt;&gt;dev: /cmd_vel（50 ms ごと、/odom で距離を測る）
    srv-&gt;&gt;dev: /cmd_vel（停止）
    srv-&gt;&gt;llm: ツールの結果
    llm--&gt;&gt;srv: 返事の文
    srv-&gt;&gt;app: /speech/say
    Note over srv: /llm/response を smabo-web と外部のプログラムへ
</pre>

- **音声認識**は LLM とは別の部品で、スマホの設定で場所を選びます。どこで認識しても、LLM に渡すのは文字です（「音声認識をする場所」を参照）。
- **文字で話しかける**には、smabo-web の LLM タブ（`POST /llm/chat`）か、外部のプログラムの `/llm/prompt` を使います。声と同じ会話の続きになります。
- **呼びすぎの防止**: 答えるのは 1 分に 10 回まで、順番待ちは 3 つまでです。1 回の話しかけでツールを呼ぶ往復にも上限があります（`max_steps`、既定 5）。
- **カメラの画像**は、LLM が `look` を呼んだとき（と、`photo` を付けて手先を動かしたとき）だけ撮ります。長い辺を 768 px まで縮めて渡し、保存はしません。

### 体を動かすときの決まり

LLM が何を頼んでも、次の決まりはサーバーが守ります。

| 項目 | 決まり |
|---|---|
| 走行・旋回 | 1 回に 1 m・360° まで。0.15 m/s・1.0 rad/s まで |
| サーボ | 60°/s と、関節の範囲まで |
| アームの手先 | 1 回に前後・左右・上下それぞれ 20 cm まで。10 cm/s まで。届かない所と、自分の体に入る動きは断る |
| 同時に動くツール | 1 つだけ（外部のプログラムのツールも含む） |
| 距離と角度 | `/odom` で測る。測れない台車では時間から見積もり、結果にもそう書く |
| 途中で止まるとき | 「止まって」など（LLM を通さない）、ブラウザからの操作、ほかのプログラムからの同じモーターへの指令、許可をオフにしたとき、機器との接続が切れたとき、車輪が回らないとき、時間切れ |
| LLM をオフにしたとき | LLM（会話ホスト）が始めた動きは止める。外のアプリが MCP サーバーから始めた動きは続ける。「止まって」は、LLM がオフでも効く |

`move` は、LiDAR か距離センサーがあれば障害物の手前で止まります（[距離センサーと障害物](#距離センサーと障害物range--sensor_info)）。よけて進むことはしません。`turn`・`move_arm` は障害物を見ません。サーバー自体が止まったときは、ESP32 のデッドマン（`dc.cmd_timeout`）が走行を止めます。

### 外部のプログラムのツール

`/ext` でつないだプログラムは、自分のツールを登録できます。ツールの定義（`smabo_interfaces/Tool`）の中身は、MCP のツールの定義と同じです。

<pre class="mermaid">
sequenceDiagram
    participant ext as 外部のプログラム（例: smabo-ros）
    participant srv as サーバー（ツールの層）
    participant llm as LLM（会話ホスト・外のアプリ）

    ext-&gt;&gt;srv: /ext/tools/list （id、ツールの定義の一覧）
    srv-&gt;&gt;ext: /tools/status（同じ id、受け付けた名前・断った理由）
    llm-&gt;&gt;srv: ツールを呼ぶ
    srv-&gt;&gt;ext: /tools/call（id・name・args）
    alt 終わった
        ext-&gt;&gt;srv: /ext/tools/result（同じ id）
        srv--&gt;&gt;llm: 結果
    else 途中でやめる（停止・時間切れ・人の操作）
        srv-&gt;&gt;ext: /tools/cancel（id・reason）
        Note over ext: 動かしているものをすぐに止める
    end
    Note over ext,srv: 切断すると、そのプログラムのツールは消える
</pre>

一覧の `id` は省けます。そのときは、結果の `id` も空です。

`moves` が `true` のツール（書かなければ `true`）は、体を動かすツールとして扱い、`allow_motion` がオンの間だけ使えます。
smabo-ros は、Nav2・MoveIt2 の動作中に `where_am_i`・`remember_place`・`go_to_place`・`go_to_position`・`move_arm_to_pose` を登録します。

### ツールに許可すること

体を動かす・カメラを見る・位置を知るの 3 つは、smabo-web の Config タブの「LLM・MCP に許可すること」で選び、サーバーが `GET/POST /tools/config`（`allow_motion`・`allow_camera`・`allow_location`）で受けます。
ツールの層で確かめるので、会話ホストの LLM にも、MCP サーバーを使う外のアプリにも同じように効きます。LLM のオン・オフとは別の設定です。

### 設定と API キー

設定は smabo-web の Config タブの「LLM（会話と MCP）」で変え、サーバーが `GET/POST /llm/config` で受けます。
API キーは、スマホでは Android の Keystore・iOS の Keychain で暗号化して保存します（PC ではファイル。持ち主だけが読める権限）。
読み出しでは返さず、設定済みかどうかと末尾 4 文字だけを返します。

> サーバーには認証がないので、同じ Wi-Fi にいる機器は、LLM の設定の変更も MCP サーバーの利用もできます。ほかのサイトのページからはできません。

## セキュリティ

smabo は、**信頼できる人だけが使う Wi-Fi** の中で動かす前提です。
守るのは、ロボットの操作（走行・サーボ）、カメラ・マイク・位置、Wi-Fi のパスワード、API キーです。

攻撃の名前は、[OWASP の攻撃の一覧](https://owasp.org/www-community/attacks/)・[OWASP IoT](https://owasp.org/www-project-internet-of-things/)・[ROS 2 の脅威モデル](https://design.ros2.org/articles/ros2_threat_model.html) などで使われるものです。決まった名前がないものは、内容で書いています。

| 状態 | 意味 |
|---|---|
| 対応済み | 防ぐ処理がある |
| 一部対応 | 防げない場合が残っている |
| 未対応 | 防ぐ処理がない。前提（信頼できる Wi-Fi）で避ける |
| 対応不要 | 攻撃の対象になるものが smabo にないか、smabo の外で守るもの |

<div class="attacks">

### Web と API

| 攻撃 | 状態 | 内容 |
|---|---|---|
| CSRF（クロスサイトリクエストフォージェリ） | 対応済み | ほかのサイトのページからの REST・MCP は、`Origin` を確かめて 403 |
| CSWSH（クロスサイト WebSocket ハイジャック） | 対応済み | サーバーと smabo-ros の rosbridge は、WebSocket でも `Origin` を確かめて 403 |
| DNS リバインディング | 対応済み | `Host` が IP アドレスか LAN の中の名前でなければ 403 |
| パストラバーサル | 対応済み | 画面のファイル・地図・ロボットのモデルは、決まったフォルダーの外を読み書きしない |
| Zip Slip・Zip 爆弾 | 対応済み | ロボットのパッケージの zip は、中のパス・ファイル数（2000 まで）・展開後の大きさ（64 MB まで）を確かめる |
| XXE（XML 外部エンティティ参照）・Billion Laughs | 対応済み | URDF・SRDF を読む XML パーサー（expat）が拒否する |
| OS コマンドインジェクション | 対応済み | 外のプログラムは、シェルを通さず引数の配列で起動する |
| 安全でないデシリアライゼーション | 対応済み | 受け取るのは JSON と、`yaml.safe_load` で読む YAML だけ |
| XSS（クロスサイトスクリプティング） | 対応済み | smabo-web と smabo-ros の画面は React で文字として表示し、HTML として差し込まない |
| クリックジャッキング | 一部対応 | サーバーが配る画面は `X-Frame-Options: SAMEORIGIN`。smabo-ros の画面（`:9091`）にはない |
| SSRF（サーバーサイドリクエストフォージェリ） | 一部対応 | 中継の行き先は ESP32 とスマホだけ。LLM と音声認識のアドレスは、同じ Wi-Fi の機器が自由に変えられる |
| SQL インジェクション | 対応不要 | データベースを使っていない |
| ブルートフォース・パスワードリスト攻撃 | 対応不要 | ログインもパスワードもない（下の「不正アクセス」を参照） |
| セッションハイジャック・セッション固定 | 対応不要 | ログインの状態も Cookie も持たない |

### ネットワーク

| 攻撃 | 状態 | 内容 |
|---|---|---|
| 不正アクセス（認証なし） | 未対応 | 同じ Wi-Fi の機器は、どれでも操作・設定の変更・LLM の利用ができる |
| なりすまし（スプーフィング） | 未対応 | `/hello` の役割と mDNS の名前は、本物かを確かめていない |
| 盗聴（スニッフィング） | 未対応 | `http`・`ws` で暗号化していない。画面で入力した API キーも、Wi-Fi の中をそのまま流れる。サーバーからクラウドの LLM へは、設定のアドレスが `https` なら暗号化される |
| 中間者攻撃（MITM）・リプレイ攻撃 | 未対応 | 通信が途中で書き換えられたり、送り直されたりしたことを見分けられない |
| DoS（サービス拒否）・DDoS | 未対応 | サーバーと ESP32 に、接続数・大きさ・回数の上限がない。指令が途絶えたときは、ウォッチドッグが車輪を止める |
| DDS への割り込み（ROS 2） | 未対応 | smabo-ros は SROS 2（DDS の認証と暗号化）を使っていない |
| インターネットからの直接の侵入 | 対応不要 | 外に公開しない。ルーターでポートを開けないこと |
| Wi-Fi への攻撃（偽アクセスポイント・認証解除・電波妨害） | 対応不要 | ルーターと OS の側で守るもの。WPA2 / WPA3 と、推測されにくいパスワードを使う |

### LLM と MCP

| 攻撃 | 状態 | 内容 |
|---|---|---|
| プロンプトインジェクション | 一部対応 | 体を動かす・カメラ・位置は、最初は許可しない。許可したあとは、カメラに写った文字などの指示に LLM が従うことを防ぎきれない |
| 過剰な権限（Excessive Agency） | 対応済み | 許可はツールの層で確かめる。LLM の指示でも、走行とサーボには上限が、走行には障害物の手前での停止が効く |
| 際限のない消費（Unbounded Consumption） | 一部対応 | 1 回の発話でのツールの往復に上限（`max_steps`）がある。会話の回数や料金には上限がない |
| ツールポイズニング | 未対応 | 同じ Wi-Fi の機器は、どれでもツールを登録できる。説明文は LLM にそのまま渡る |
| API キーの盗み出し | 一部対応 | 読み出しでは末尾 4 文字だけを返し、接続先を変えるとキーを消す。画面で入力するときの盗聴は防げない |
| 学習データの汚染・モデルの盗用 | 対応不要 | smabo はモデルの学習も配布もしない |

### 端末と配布物

| 攻撃 | 状態 | 内容 |
|---|---|---|
| 偽のアプリでの上書き | 一部対応 | 配布用の鍵で APK に署名できる。鍵がないときはデバッグ用の鍵で署名し、警告を出す |
| サプライチェーン攻撃 | 一部対応 | 画面の依存は `package-lock.json` で固定し、`npm ci` で入れる。弱点の自動の検査はない |
| 悪意のあるロボットのパッケージ | 一部対応 | zip の形と URDF を確かめる。xacro や設定の中身が安全かは見分けられないので、信頼できる人のものだけを使う |
| Bluetooth からの設定の書き換え | 一部対応 | 受け付けるのは、起動時に Wi-Fi につながらない間だけ。その間は、近くの誰でも設定できる。`improv.enabled: false` で止められる |
| 物理的な攻撃（本体からの読み出し） | 未対応 | ESP32 の `config.json` の Wi-Fi のパスワードは暗号化していない。手放すときは消す |
| OTA（無線での更新）の乗っ取り | 対応不要 | ESP32 に OTA の機能がない。書き込みは USB だけ |

</div>

---

> **以下 §1〜§8 は smabo-esp32（ファームウェア）の詳細**です。
> ESP32 は smabo-app のサーバーへ WebSocket **クライアント**として接続し
> （`ws://<server-host>:<port>/`、既定 `smabo-app.local:9090`）、アクチュエータ制御とセンサ取得を担います。
> 制御指令は smabo-web → サーバー経由で届き、ホイール速度・関節角・LiDAR はサーバーへ送ります。
> 設定とモードは、ESP32 自身の REST API（`:80`）で受けます。

## ガイド別のシーケンス図

[製作ガイド](/guides/smabo-app/)で紹介している処理ごとの流れです。ガイドの手順の順に並べています。

- 「サーバー」は smabo-app の中で動くサーバー（`:9090`）、「smabo-app」は同じスマホの顔・センサー・画像処理の部分です。
- 送信元 prefix（`/web`・`/app`・`/esp32`・`/ext`）は省き、外したあとのトピック名で書いています（[送信元 prefix 規約](#送信元-prefix-規約)）。
- smabo-esp32 の中の動きは [§4](#4-シーケンス図) にあります。

| ガイド | シーケンス図 |
|---|---|
| [共通の起動手順](/guides/startup/) | [4 個](#ガイド-共通の起動手順): smabo-app の起動と smabo-web の接続・smabo-app と ESP32 の接続確認・smabo-web と ESP32 の接続確認（Ping）・smabo-ros の起動と接続確認 |
| [smaboの顔](/guides/smabo_face/) | [3 個](#ガイド-smaboの顔): 顔のカスタマイズ・表情の変更・目をコントローラーで動かす |
| [スマホセンサ](/guides/smabo_sensors/) | [2 個](#ガイド-スマホセンサ): IMU・GPS の可視化・カメラの映像（プレビュー） |
| [音声処理](/guides/audioproc/) | [4 個](#ガイド-音声処理): 音声認識（スマホで認識する、既定）・音声認識（外部サービスで認識する）・音声認識（機能拡張で認識する）・音声発話 |
| [画像処理](/guides/imgproc/) | [2 個](#ガイド-画像処理): 画像認識・認識結果で目を動かす |
| [ベースパーツの作成](/guides/base/) | なし（組み立てだけ） |
| [smabo-esp32](/guides/smabo-esp32/) | [1 個](#ガイド-smabo-esp32): 書き込みから接続まで |
| [ハンド](/guides/hand/) | [3 個](#ガイド-ハンド): サーボ設定・コントローラー制御・ランダム制御 |
| [首振り](/guides/neck/) | [4 個](#ガイド-首振り): サーボ設定・コントローラー制御・ランダム制御・画像処理による制御 |
| [移動ロボット](/guides/mobile/) | [3 個](#ガイド-移動ロボット): DC モータの有効化・コントローラー制御・画像処理による制御 |
| [ロボットアーム](/guides/arm/) | [2 個](#ガイド-ロボットアーム): サーボ設定・コントローラー制御 |
| [エンコーダ付](/guides/encmobile/) | [2 個](#ガイド-エンコーダ付): エンコーダ走行の有効化・走行と自己位置の表示 |
| [smabo-ros](/guides/smabo-ros/) | [1 個](#ガイド-smabo-ros): 起動とデータの変換 |
| [ナビゲーション](/guides/nav/) | [4 個](#ガイド-ナビゲーション): エンコーダ走行と LiDAR の有効化・Nav2 の開始・地図作成（SLAM）・ナビゲーション |
| [動作計画](/guides/plan/) | [4 個](#ガイド-動作計画): サーボ設定・MoveIt の開始・目標姿勢の指定と計画・実行 |
| [LLM](/guides/llm/) | [8 個](#ガイド-llm): LLM の設定と「試す」・声で話しかける・文字で話しかける（smabo-web）・文字で話しかける（機能拡張）・カメラを見せる・ロボットを動かす・外部のツールを追加する・外部の LLM アプリから使う（MCP） |

### ガイド: 共通の起動手順

対象のガイド: [共通の起動手順](/guides/startup/)

#### smabo-app の起動と smabo-web の接続

smabo-app・smabo-web のガイドで行う処理はこれだけです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;app: smabo-app を起動
    app-&gt;&gt;srv: サーバーを :9090 で開始（mDNS で smabo-app.local を知らせる）
    app-&gt;&gt;srv: WebSocket で接続、/hello
    user-&gt;&gt;web: ブラウザで http://smabo-app.local:9090/ を開く
    web-&gt;&gt;srv: GET /（HTTP）
    srv--&gt;&gt;web: smabo-web の画面
    web-&gt;&gt;srv: WebSocket で接続、/hello
    srv--&gt;&gt;web: /server/info（プロトコル番号・つながっている外部端末）
    Note over web: 「smabo-app に接続中」と表示
</pre>

#### smabo-app と ESP32 の接続確認

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-esp32
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）
    participant web as smabo-web

    esp-&gt;&gt;srv: WebSocket で接続、/config・/config_url・/hello
    srv--&gt;&gt;esp: /server/info
    srv-&gt;&gt;web: 機器がつながったことを知らせる
    Note over app: 画面の上部に「ESP32 接続中」と表示
</pre>

#### smabo-web と ESP32 の接続確認（Ping）

「REST (web↔ESP32)」の Ping は、設定を読めるかどうかで確かめます。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「Ping」をクリック
    web-&gt;&gt;srv: GET /devices/esp32/config
    srv-&gt;&gt;esp: GET /config（中継）
    esp--&gt;&gt;srv: 200 設定
    srv--&gt;&gt;web: 200 設定
    Note over web: OK と往復時間を表示
</pre>

「WS (smabo-app↔ESP32)」の Ping は、`/ping` に付けたトークンが `/pong` で返るまでを測ります（2 秒で打ち切り）。

#### smabo-ros の起動と接続確認

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant ros as smabo-ros
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;ros: docker compose up
    ros-&gt;&gt;srv: hub_bridge が WebSocket で接続、/hello
    srv--&gt;&gt;ros: /server/info・/mobile_robot_info・/joint_info
    srv-&gt;&gt;web: /server/info（外部端末の一覧に smabo-ros-bridge）
    Note over web: 「接続の確認」の「外部端末」に表示
    user-&gt;&gt;ui: ブラウザで http://localhost:9091/ を開く
    ui-&gt;&gt;ros: 画面を読み込み（ui_server :9091）
    ui-&gt;&gt;ros: rosbridge（:9090）に WebSocket で接続
</pre>

### ガイド: smaboの顔

対象のガイド: [smaboの顔](/guides/smabo_face/)

#### 顔のカスタマイズ

「顔の設定」の変更は、スマホの設定の REST API に送ります。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    web-&gt;&gt;srv: GET /devices/app/face/schema・/face/expressions
    srv-&gt;&gt;app: 中継
    app--&gt;&gt;web: 設定できる項目と、表情の一覧（サーバー経由）
    user-&gt;&gt;web: 目の大きさ・種類・背景色などを変更
    web-&gt;&gt;srv: POST /devices/app/face/expressions/〈id〉（変えた項目だけ）
    srv-&gt;&gt;app: 中継
    Note over app: 保存して、顔に反映
    app--&gt;&gt;web: {"ok": true, "ignored": […]}（サーバー経由）
</pre>

#### 表情の変更

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;web: 表情名を入力して「設定」、または表情名のボタン
    web-&gt;&gt;srv: /robot_face/expression（id・name）
    srv-&gt;&gt;app: /robot_face/expression
    alt 名前の表情がある
        Note over app: 表情を切り替える
        app-&gt;&gt;srv: /robot_face/expression/result（同じ id、succeeded）
    else ない
        app-&gt;&gt;srv: /robot_face/expression/result（同じ id、rejected、unknown_name）
    end
    srv-&gt;&gt;web: /robot_face/expression/result（同じ id）
</pre>

#### 目をコントローラーで動かす

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: モードを「追従」に変更
    loop コントローラーを操作している間（最短 50 ms ごと）
        user-&gt;&gt;web: 「視線の操作」を動かす
        web-&gt;&gt;srv: /robot_face/look_at（見る方向）
        srv-&gt;&gt;app: /robot_face/look_at
        Note over app: 目をその方向へ向ける
    end
    Note over app: モードが「ランダム」のときは /robot_face/look_at を使わない
</pre>

### ガイド: スマホセンサ

対象のガイド: [スマホセンサ](/guides/smabo_sensors/)

#### IMU・GPS の可視化

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;app: センサのボタンを ON
    loop センサの値が出るたび
        app-&gt;&gt;srv: /imu/data・/gps/fix
        srv-&gt;&gt;web: 配信
        Note over web: 「センサー」タブに表示
    end
    user-&gt;&gt;app: OFF にすると送信を止める
</pre>

#### カメラの映像（プレビュー）

映像はサーバーを通らず、WebRTC でスマホからブラウザへ直接届きます。サーバーは接続の準備（シグナリング）だけを中継します。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: 「カメラ」を ON
    user-&gt;&gt;web: 「プレビュー」をクリック
    web-&gt;&gt;srv: /webrtc/preview（enabled: true・peer）
    srv-&gt;&gt;app: /webrtc/preview
    app-&gt;&gt;srv: /webrtc/preview/offer（同じ peer）
    srv-&gt;&gt;web: /webrtc/preview/offer
    web-&gt;&gt;srv: /webrtc/preview/answer・/webrtc/preview/ice_candidate
    srv-&gt;&gt;app: /webrtc/preview/answer・/webrtc/preview/ice_candidate
    app--&gt;&gt;web: カメラの映像（WebRTC）
    Note over web: 10 秒待っても offer が来なければ、もう一度頼む
</pre>

### ガイド: 音声処理

対象のガイド: [音声処理](/guides/audioproc/)

#### 音声認識（スマホで認識する、既定）

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;app: 「smabo」と話しかける
    Note over app: ウェイクワードを見つけ、目を虹色にする
    user-&gt;&gt;app: 続けて話す
    Note over app: スマホの音声認識で文字にする
    app-&gt;&gt;srv: /speech_to_text（text）
    srv-&gt;&gt;web: /speech_to_text
    Note over web: 「顔」タブの「認識した音声」に表示
    opt 機能拡張がつながり、文字の送信が ON
        Note over srv: 機能拡張にも /speech_to_text を送る
    end
</pre>

LLM がオンのときは、サーバーが同じ文字を LLM にも渡します（[LLM のガイド](#ガイド-llm)の図）。

#### 音声認識（外部サービスで認識する）

「音声認識をする場所」が「外部サービス」のときの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant stt as 音声認識のサービス
    participant web as smabo-web

    user-&gt;&gt;app: 「smabo」と話しかけ、続けて話す
    Note over app: 録音する（無音が 1.5 秒続いたら終わり）
    app-&gt;&gt;srv: /speech/audio（WAV）
    srv-&gt;&gt;stt: POST /audio/transcriptions（録音・モデル・言語）
    alt 文字になった
        stt--&gt;&gt;srv: 文字
        srv-&gt;&gt;web: /speech_to_text（text）
    else 失敗した
        stt--&gt;&gt;srv: エラー
        srv-&gt;&gt;web: 失敗の通知（notice）
    end
</pre>

#### 音声認識（機能拡張で認識する）

「音声認識をする場所」が「機能拡張に送る」のときの流れです。機能拡張がつながっていない間は、スマホで認識します。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant ext as 機能拡張
    participant web as smabo-web

    user-&gt;&gt;app: 「smabo」と話しかけ、続けて話す
    Note over app: 録音する
    app-&gt;&gt;srv: /speech/audio（WAV）
    srv-&gt;&gt;ext: /speech/audio（id・data。id はサーバーが付ける）
    Note over ext: 音声を文字にする
    ext-&gt;&gt;srv: /speech_to_text（同じ id・text。失敗なら error）
    Note over srv: 60 秒以内の 1 回だけ受け取る
    srv-&gt;&gt;web: /speech_to_text
</pre>

#### 音声発話

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;web: 文章を入力して「話す」をクリック
    web-&gt;&gt;srv: /speech/say（id・text）
    srv-&gt;&gt;app: /speech/say
    alt 「読み上げ」が ON
        app-&gt;&gt;srv: /speech/say/result accepted
        srv-&gt;&gt;web: accepted（同じ id）
        Note over app: 読み上げる（「吹き出し」が ON なら文も表示）
        app-&gt;&gt;srv: /speech/say/result succeeded
        srv-&gt;&gt;web: succeeded（同じ id）
    else OFF
        app-&gt;&gt;srv: /speech/say/result rejected（tts_off）
        srv-&gt;&gt;web: rejected（同じ id）
    end
</pre>

### ガイド: 画像処理

対象のガイド: [画像処理](/guides/imgproc/)

#### 画像認識

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: 「カメラ」を ON
    user-&gt;&gt;web: 「検出」を有効化し、モードと Min size を選ぶ
    web-&gt;&gt;srv: /vision/config（変えた項目だけ）
    srv-&gt;&gt;app: /vision/config
    app-&gt;&gt;srv: /vision/config（反映したあとの設定）
    srv-&gt;&gt;web: /vision/config
    loop capture_fps ごと（最大 10 回/秒）
        Note over app: カメラの画像から、マーカー・色・顔・QR を探す
        app-&gt;&gt;srv: /vision/detections（位置と大きさ）
        srv-&gt;&gt;web: /vision/detections
        opt マーカーか QR を見つけた
            app-&gt;&gt;srv: /vision/markers（番号・内容）
            srv-&gt;&gt;web: /vision/markers
        end
    end
</pre>

#### 認識結果で目を動かす

首と走行の制御は、[首振り](#ガイド-首振り)と[移動ロボット](#ガイド-移動ロボット)の図を参照してください。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: 顔のモードを「追従」に変更
    user-&gt;&gt;web: 「動作」で目の制御を有効化
    web-&gt;&gt;srv: /vision/config
    srv-&gt;&gt;app: /vision/config
    loop 検出のたび
        Note over app: 一番大きい物体の位置を、見る方向に直す
        Note over app: 目をその方向へ向ける（アプリの中で完結。/robot_face/look_at は送らない）
    end
</pre>

### ガイド: ベースパーツの作成

対象のガイド: [ベースパーツの作成](/guides/base/)。部品の作成と組み立てだけなので、通信の処理はありません。

### ガイド: smabo-esp32

対象のガイド: [smabo-esp32](/guides/smabo-esp32/)

#### 書き込みから接続まで

接続の確認は[共通の起動手順](#ガイド-共通の起動手順)、起動の中身は [4-1](#4-1-起動シーケンス)・[4-2](#4-2-サーバーへの接続ハンドシェイク) を参照してください。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant esp as smabo-esp32
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;esp: Thonny でソースコードと config.json を書き込む（USB）
    Note over esp: 再起動し、config.json を読む
    esp-&gt;&gt;esp: Wi-Fi に接続（2.4 GHz）
    loop つながるまで（3 秒ごと）
        esp-&gt;&gt;srv: WebSocket で接続（config.json の server.host。見本では smabo-app.local）
    end
    esp-&gt;&gt;srv: /config・/config_url・/hello
    srv--&gt;&gt;esp: /server/info
    srv-&gt;&gt;web: /config・/joint_info・/mobile_robot_info
    web-&gt;&gt;srv: GET /devices/esp32/config
    srv-&gt;&gt;esp: GET /config
    esp--&gt;&gt;web: 設定（サーバー経由）
    Note over web: 「設定」タブに表示
</pre>

### ガイド: ハンド

対象のガイド: [ハンド](/guides/hand/)

#### サーボ設定

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「right_hand」の「inverse」を有効にして「保存」。左右を有効化
    web-&gt;&gt;srv: POST /devices/esp32/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/esp32/config で読み直す
</pre>

#### コントローラー制御

「mode」を「manual」にして保存したあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「サーボ」タブで角度を変更
    web-&gt;&gt;srv: /joint_trajectory（関節名と角度）
    Note over srv: 操作権を確かめる
    srv-&gt;&gt;esp: /joint_trajectory
    loop 20 ms ごと
        Note over esp: max_speed の範囲で、目標の角度に近づける
    end
    loop 1 秒に 20 回（既定）
        esp-&gt;&gt;srv: /joint_states（サーボの角度）
    end
</pre>

#### ランダム制御

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「mode」を「random」、「group」を選んで「保存」
    web-&gt;&gt;srv: POST /devices/esp32/config （left_hand・right_hand を random、group は hands）
    srv-&gt;&gt;esp: POST /config（中継）
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    loop グループごとの間隔（ランダム）
        Note over esp: 同じグループのサーボ（左右の手）を、同じタイミングで動かす
    end
    Note over web,esp: 動かすのは ESP32 だけ（/joint_trajectory は流れない）
</pre>

詳しくは [4-7](#4-7-ランダム動作グループ独立タイマー) を参照してください。

### ガイド: 首振り

対象のガイド: [首振り](/guides/neck/)

#### サーボ設定

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「head_pan」を有効化
    web-&gt;&gt;srv: POST /devices/esp32/config {"servos": {"joints": {"head_pan": {"enabled": true}}}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/esp32/config で読み直す
</pre>

#### コントローラー制御

「mode」を「manual」にして保存したあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「サーボ」タブで角度を変更
    web-&gt;&gt;srv: /joint_trajectory（関節名と角度）
    Note over srv: 操作権を確かめる
    srv-&gt;&gt;esp: /joint_trajectory
    loop 20 ms ごと
        Note over esp: max_speed の範囲で、目標の角度に近づける
    end
    loop 1 秒に 20 回（既定）
        esp-&gt;&gt;srv: /joint_states（サーボの角度）
    end
</pre>

#### ランダム制御

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「mode」を「random」、「group」を選んで「保存」
    web-&gt;&gt;srv: POST /devices/esp32/config （head_pan を random、group は neck）
    srv-&gt;&gt;esp: POST /config（中継）
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    loop グループごとの間隔（ランダム）
        Note over esp: head_pan を、ランダムなタイミングで左右に動かす
    end
    Note over web,esp: 動かすのは ESP32 だけ（/joint_trajectory は流れない）
</pre>

#### 画像処理による制御

「カメラ」を ON、「head_pan」を「manual」にしたあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「検出」と「Servo follow」を有効化し、パンの関節と向きを選ぶ
    web-&gt;&gt;srv: /vision/config
    srv-&gt;&gt;app: /vision/config
    loop 検出のたび
        esp-&gt;&gt;srv: /joint_states（今の角度）
        srv-&gt;&gt;app: /joint_states
        Note over app: 一番大きい物体が画面の中央に来る角度を計算
        app-&gt;&gt;srv: /joint_trajectory（head_pan）
        srv-&gt;&gt;esp: /joint_trajectory
        Note over esp: 首を動かす
    end
</pre>

### ガイド: 移動ロボット

対象のガイド: [移動ロボット](/guides/mobile/)

#### DC モータの有効化

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「dc_drive」を有効化
    web-&gt;&gt;srv: POST /devices/esp32/mode {"dc_drive": true, …}
    srv-&gt;&gt;esp: POST /mode（中継）
    Note over esp: 保存し、モーターを使えるようにする
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/mobile_robot_info
</pre>

#### コントローラー制御

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「走行」タブのコントローラーを操作
    web-&gt;&gt;srv: /cmd_vel（速度と角速度）
    Note over srv: 操作権を確かめる（ほかのブラウザが操縦中なら捨てる）
    srv-&gt;&gt;esp: /cmd_vel
    Note over esp: 左右の車輪の速さに直して、モーターを回す
    user-&gt;&gt;web: コントローラーを離す
    web-&gt;&gt;srv: /cmd_vel（速度 0）
    srv-&gt;&gt;esp: /cmd_vel（速度 0）
    Note over esp: 止まる。指令が途切れたとき（cmd_timeout）も、自分で止まる
</pre>

#### 画像処理による制御

「カメラ」を ON にしたあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「検出」と「Drive follow」を有効化
    web-&gt;&gt;srv: /vision/config
    srv-&gt;&gt;app: /vision/config
    loop 検出のたび
        alt 物体が見えている
            Note over app: 左右のずれから旋回、大きさと Target size の差から前後の速さを計算
            app-&gt;&gt;srv: /cmd_vel
        else 見失った
            app-&gt;&gt;srv: /cmd_vel（速度 0）
        end
        srv-&gt;&gt;esp: /cmd_vel
        Note over esp: モーターを回す
    end
</pre>

### ガイド: ロボットアーム

対象のガイド: [ロボットアーム](/guides/arm/)

#### サーボ設定

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「arm_joint_1」〜「arm_joint_4」を有効化
    web-&gt;&gt;srv: POST /devices/esp32/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/esp32/config で読み直す
</pre>

#### コントローラー制御

「mode」を「manual」にして保存したあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「サーボ」タブで角度を変更
    web-&gt;&gt;srv: /joint_trajectory（関節名と角度）
    Note over srv: 操作権を確かめる
    srv-&gt;&gt;esp: /joint_trajectory
    loop 20 ms ごと
        Note over esp: max_speed の範囲で、目標の角度に近づける
    end
    loop 1 秒に 20 回（既定）
        esp-&gt;&gt;srv: /joint_states（サーボの角度）
    end
</pre>

### ガイド: エンコーダ付

対象のガイド: [エンコーダ付](/guides/encmobile/)

#### エンコーダ走行の有効化

「encoder」を有効にすると、モードは `dc_drive` から `encoder_drive` に替わります。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「dc_drive」の中の「encoder」を有効化
    web-&gt;&gt;srv: POST /devices/esp32/mode {"encoder_drive": true, "dc_drive": false, …}
    srv-&gt;&gt;esp: POST /mode（中継）
    Note over esp: 保存し、エンコーダーと車輪の速度制御を始める
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/mobile_robot_info
</pre>

#### 走行と自己位置の表示

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「走行」タブのコントローラーを操作
    web-&gt;&gt;srv: /cmd_vel
    srv-&gt;&gt;esp: /cmd_vel
    loop 1 秒に 20 回（既定）
        Note over esp: エンコーダーで車輪の速さを測り、目標の速さに合わせる
        esp-&gt;&gt;srv: /wheel_vels（左右の車輪の速さ）
        Note over srv: 積分して自己位置を計算
        srv-&gt;&gt;web: /odom・/wheel_vels
        Note over web: 「位置」と「走行の軌跡」に表示
    end
</pre>

### ガイド: smabo-ros

対象のガイド: [smabo-ros](/guides/smabo-ros/)。図の「smabo-ros」は、Nav2・MoveIt2・自分で作ったノードなど、`hub_bridge` 以外のノードです

#### 起動とデータの変換

接続までは[共通の起動手順](#ガイド-共通の起動手順)を参照してください。つながったあとは、`hub_bridge` が両方向に変換します。

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-esp32
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant hb as hub_bridge
    participant ros as smabo-ros

    par センサーの値
        esp-&gt;&gt;srv: /wheel_vels・/scan・/joint_states
        app-&gt;&gt;srv: /imu/data・/gps/fix など
        srv-&gt;&gt;hb: 配信（/odom はサーバーが計算）
        Note over hb: 時刻を ROS の時刻に直す
        hb-&gt;&gt;ros: ROS 2 の同じ名前のトピックに publish
    and 指令
        ros-&gt;&gt;hb: /cmd_vel・/joint_trajectory・/robot_face/look_at など
        hb-&gt;&gt;srv: /ext を付けて送る
        srv-&gt;&gt;esp: /cmd_vel・/joint_trajectory
        srv-&gt;&gt;app: /robot_face/look_at など
    end
</pre>

### ガイド: ナビゲーション

対象のガイド: [ナビゲーション](/guides/nav/)

#### エンコーダ走行と LiDAR の有効化

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「dc_drive」と「encoder」、「lidar」を有効化
    web-&gt;&gt;srv: POST /devices/esp32/mode {"encoder_drive": true, "lidar": true, …}
    srv-&gt;&gt;esp: POST /mode（中継）
    Note over esp: 保存し、エンコーダーと LiDAR の読み取りを始める
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/mobile_robot_info
    loop 動いている間
        esp-&gt;&gt;srv: /scan・/wheel_vels
    end
</pre>

#### Nav2 の開始

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant rm as robot_manager
    participant sr as stack_runner
    participant nav as Nav2

    user-&gt;&gt;ui: 「Nav2 を開始」をクリック
    ui-&gt;&gt;rm: サービス /robot/start_stack（stack: nav）
    rm-&gt;&gt;sr: /robot/state（nav を開始・ロボットの速さと大きさの上限）
    sr-&gt;&gt;nav: 起動（子プロセス）
    rm-&gt;&gt;ui: /robot/state（nav.running: true）
    Note over ui: 「Nav2 実行中、地図なし」と表示
</pre>

#### 地図作成（SLAM）

保存に失敗したときの流れは、[Navigation の起動と、SLAM / 地図ナビの切り替え](#navigation-の起動とslam--地図ナビの切り替え)の図を参照してください。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant nm as nav_manager
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;ui: 「SLAM を開始」をクリック
    ui-&gt;&gt;nm: サービス /nav/start_mapping
    Note over nm: Cartographer を起動
    loop 地図ができるまで
        user-&gt;&gt;web: コントローラーで走らせる
        web-&gt;&gt;srv: /cmd_vel
        srv-&gt;&gt;esp: /cmd_vel
        esp-&gt;&gt;srv: /scan・/wheel_vels
        srv-&gt;&gt;nm: /scan・/odom（hub_bridge 経由で Cartographer へ）
        nm-&gt;&gt;ui: /map（Cartographer が作る地図）
    end
    user-&gt;&gt;ui: 地図名を入力して「保存」
    ui-&gt;&gt;nm: サービス /nav/save_map（name）
    Note over nm: 地図をファイルに保存
    nm--&gt;&gt;ui: success: true
    ui-&gt;&gt;nm: サービス /nav/stop
</pre>

#### ナビゲーション

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant nm as nav_manager
    participant nav as Nav2
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;ui: 地図を選んで「ナビゲーションを開始」
    ui-&gt;&gt;nm: サービス /nav/start_navigation（name）
    Note over nm: map_server と AMCL を起動
    alt 同じ地図の SLAM から続けて切り替えた
        nm-&gt;&gt;nm: SLAM での位置を AMCL に渡す（/initialpose）
    else それ以外、または位置がずれた
        user-&gt;&gt;ui: 「位置の推定」で今の位置を指定
        ui-&gt;&gt;nm: /initialpose（AMCL へ）
    end
    user-&gt;&gt;ui: 「Nav2 のゴール」で位置と向きを指定
    ui-&gt;&gt;nav: アクション /navigate_to_pose
    loop 着くまで
        esp-&gt;&gt;srv: /scan・/wheel_vels
        srv-&gt;&gt;nav: /scan・/odom（hub_bridge 経由）
        Note over nav: 自己位置をもとに経路を計算し、障害物をよける
        nav-&gt;&gt;srv: /cmd_vel（hub_bridge 経由）
        srv-&gt;&gt;esp: /cmd_vel
    end
    nav--&gt;&gt;ui: アクションの結果
</pre>

人が smabo-web で走らせている間とその後の 1 秒は、サーバーが Nav2 の `/cmd_vel` を捨てます（[操作権](#操作権同時に操縦できるのは-1-つのブラウザだけ)）。

### ガイド: 動作計画

対象のガイド: [動作計画](/guides/plan/)

#### サーボ設定

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「arm_joint_1」〜「arm_joint_4」を有効化し、「manual」で「保存」
    web-&gt;&gt;srv: POST /devices/esp32/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/esp32/config で読み直す
</pre>

#### MoveIt の開始

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant rm as robot_manager
    participant sr as stack_runner
    participant mg as MoveIt2（move_group）

    user-&gt;&gt;ui: 「MoveIt を開始」をクリック
    ui-&gt;&gt;rm: サービス /robot/start_stack（stack: plan）
    rm-&gt;&gt;sr: /robot/state（plan を開始・関節の範囲と速さ）
    sr-&gt;&gt;mg: 起動（子プロセス）
    rm-&gt;&gt;ui: /robot/state（plan.running: true）
    Note over ui: 「動作計画: 実行中」と表示
</pre>

#### 目標姿勢の指定と計画

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant mg as MoveIt2（move_group）

    user-&gt;&gt;ui: 計画グループ「arm」と、各関節の目標の角度を指定
    user-&gt;&gt;ui: 「計画」をクリック
    ui-&gt;&gt;mg: サービス /plan_kinematic_path（目標の角度）
    Note over mg: 今の姿勢から目標までの、ぶつからない軌道を計算
    mg--&gt;&gt;ui: 軌道（または失敗の理由）
    Note over ui: 軌道を 3D で表示
</pre>

#### 実行

「計画して実行」は、計画が成功したら続けてこの流れになります。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant mg as MoveIt2（move_group）
    participant tb as servo_trajectory_bridge
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;ui: 「実行」をクリック
    ui-&gt;&gt;mg: アクション /execute_trajectory（軌道）
    mg-&gt;&gt;tb: アクション FollowJointTrajectory
    tb-&gt;&gt;srv: /joint_trajectory（軌道の全部の点。hub_bridge 経由）
    srv-&gt;&gt;esp: /joint_trajectory
    Note over esp: 各点の時刻に合わせてアームを動かす
    esp-&gt;&gt;srv: /joint_states（関節の今の角度）
    srv-&gt;&gt;tb: /joint_states（hub_bridge 経由）
    alt 軌道の終わりから 2 秒以内に、全部の関節が目標に着いた
        tb--&gt;&gt;mg: 成功
    else 着かない
        tb--&gt;&gt;mg: 失敗（GOAL_TOLERANCE_VIOLATED と、ずれた関節）
    end
    mg--&gt;&gt;ui: 結果
</pre>

SG90 などのサーボは実際の角度を返さず、ESP32 の `/joint_states` はサーボに出している角度です。そのため、成功は「ESP32 が目標の角度まで動かした」という意味で、アームが物に引っかかったことまではわかりません。

### ガイド: LLM

対象のガイド: [LLM](/guides/llm/)

#### LLM の設定と「試す」

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス

    user-&gt;&gt;web: 種類・アドレス・モデル・API キーを入力して「保存」
    web-&gt;&gt;srv: POST /llm/config
    srv--&gt;&gt;web: 保存した設定（API キーは返さず、末尾 4 文字だけ）
    user-&gt;&gt;web: 「試す」をクリック
    web-&gt;&gt;srv: POST /llm/test
    srv-&gt;&gt;llm: 短い会話（get_status のツール付き）
    llm--&gt;&gt;srv: 返事・ツールの呼び出し
    srv--&gt;&gt;web: 結果（話せたか、ツールを使えたか）
    user-&gt;&gt;web: 「LLM を使用する」を ON
    web-&gt;&gt;srv: POST /llm/config {"enabled": true}
</pre>

#### 声で話しかける

どの場所で音声認識をしても、文字になったあとは同じです（認識までの流れは[音声処理](#ガイド-音声処理)の図）。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web
    participant llm as LLM のサービス

    user-&gt;&gt;app: 「smabo」と話しかけ、続けて話す
    Note over app,srv: 音声認識（スマホ・外部サービス・機能拡張のどれか）
    par お知らせ
        srv-&gt;&gt;web: /speech_to_text
    and LLM の会話（LLM が ON のときだけ）
        srv-&gt;&gt;llm: 会話の履歴と、使えるツールの一覧
        opt LLM がツールを選んだ（max_steps 回まで）
            llm--&gt;&gt;srv: ツールの呼び出し
            Note over srv: 許可と引数を確かめて実行
            srv-&gt;&gt;llm: ツールの結果
        end
        llm--&gt;&gt;srv: 返事の文
        srv-&gt;&gt;app: /speech/say（読み上げ）
        srv-&gt;&gt;web: /llm/response
    end
</pre>

#### 文字で話しかける（smabo-web）

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス

    user-&gt;&gt;web: 「LLM」タブで文章を入力して「送信」
    web-&gt;&gt;srv: POST /llm/chat {"text", "speak"}
    srv-&gt;&gt;llm: 会話の履歴と、使えるツールの一覧
    llm--&gt;&gt;srv: 返事の文
    Note over srv: speak が true なら、smabo-app に /speech/say を送る
    srv-&gt;&gt;web: /llm/response
    srv--&gt;&gt;web: 200 {"prompt", "via", "text", "ok"}
</pre>

#### 文字で話しかける（機能拡張）

<pre class="mermaid">
sequenceDiagram
    participant ext as 機能拡張
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス

    ext-&gt;&gt;srv: /llm/prompt（id・text）
    srv-&gt;&gt;llm: 会話の履歴と、使えるツールの一覧
    llm--&gt;&gt;srv: 返事の文
    srv-&gt;&gt;ext: /llm/response（同じ id）
    opt 返事から 60 秒以内に、同じ id がもう一度届いた
        ext-&gt;&gt;srv: /llm/prompt（同じ id）
        Note over srv: LLM には送らない
        srv-&gt;&gt;ext: /llm/response（前と同じ返事）
    end
</pre>

#### カメラを見せる

「カメラを見る」を許可し、smabo-app のカメラが ON のときの流れです。

<pre class="mermaid">
sequenceDiagram
    participant llm as LLM のサービス
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    llm--&gt;&gt;srv: ツール look
    srv-&gt;&gt;app: /camera/snapshot（id）
    Note over app: 写真を 1 枚撮り、768 px までに縮める
    app-&gt;&gt;srv: /camera/snapshot/result（同じ id、JPEG）
    srv-&gt;&gt;llm: 写真
    llm--&gt;&gt;srv: 写真を見た返事
    Note over srv: 写真は保存しない
</pre>

#### ロボットを動かす

「ロボットを動かす」を許可したときの、`move` の流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス
    participant esp as smabo-esp32

    llm--&gt;&gt;srv: ツール move {"distance_m": 0.3}
    Note over srv: 許可・範囲・ほかに動いているツールがないかを確かめる
    loop 50 ms ごと、目標の距離まで
        srv-&gt;&gt;esp: /cmd_vel（0.15 m/s まで）
        esp-&gt;&gt;srv: /wheel_vels・/scan
        Note over srv: 進んだ距離と、前の障害物を見る
    end
    opt 途中で「止まって」と話すか、smabo-web で操作した
        user-&gt;&gt;web: 操作
        web-&gt;&gt;srv: /cmd_vel
        Note over srv: ツールを止める
    end
    srv-&gt;&gt;esp: /cmd_vel（速度 0）
    srv-&gt;&gt;llm: 結果（進んだ距離・止まった理由）
</pre>

#### 外部のツールを追加する

途中でやめるときの流れは、[外部のプログラムのツール](#外部のプログラムのツール)の図を参照してください。

<pre class="mermaid">
sequenceDiagram
    participant ext as 機能拡張
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス

    ext-&gt;&gt;srv: /tools/list （id、ツールの定義の一覧）
    srv-&gt;&gt;ext: /tools/status（同じ id、受け付けた名前・断った理由）
    llm--&gt;&gt;srv: 追加したツールの呼び出し
    srv-&gt;&gt;ext: /tools/call（id・name・args）
    Note over ext: 実行する
    ext-&gt;&gt;srv: /tools/result（同じ id）
    srv-&gt;&gt;llm: 結果
</pre>

#### 外部の LLM アプリから使う（MCP）

会話は外のアプリの中で行い、smabo はツールだけを提供します。「LLM を使用する」が OFF でも使えます。

<pre class="mermaid">
sequenceDiagram
    participant host as 外の LLM アプリ
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    host-&gt;&gt;srv: POST /mcp initialize
    srv--&gt;&gt;host: サーバーの情報
    host-&gt;&gt;srv: POST /mcp tools/list
    srv--&gt;&gt;host: 使えるツールの一覧
    host-&gt;&gt;srv: POST /mcp tools/call（例: say）
    Note over srv: 許可と引数を確かめる
    srv-&gt;&gt;app: /speech/say
    app-&gt;&gt;srv: /speech/say/result
    srv--&gt;&gt;host: ツールの結果
</pre>

---

## 1. モジュール構成

```
smabo-esp32/
├── main.py              # 起動エントリ・asyncio イベントループ
├── config.py            # 永続設定（RAM + config.json）・DEFAULTS
├── wifi_manager.py      # Wi-Fi 接続・自動再接続
├── improv.py            # Bluetooth LE での Wi-Fi 設定（Improv Wi-Fi）。Wi-Fi につながらないときだけ
├── ws_client.py         # RFC 6455 WebSocket クライアント（サーバーへ接続・自動再接続・送信キュー）
├── server_link.py       # サーバーとのメッセージ（ハンドシェイク・publish・notice・/server/info の確認）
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
└── configs/             # ボード別 config.json テンプレート（後述 §8）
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
>
> `fastpath.py` は MicroPython 専用です。呼び出し側は起動時に native 版と Python 版の結果を一度比べ、
> 一致しなければ Python 版を使います（CPython のテストでは常に Python 版）。

---

## 2. クラス図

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
        +path : str
        +on_message : callable
        +on_connect : callable
        +run() async
        +restart()
        +broadcast(text, key)
        -_send_loop() async
        -_read_loop() async
    }

    class ServerLink {
        +ws : WSClient
        +handshake(config, config_url)
        +publish(topic, msg)
        +notice(message)
        +send_config(config)
        +send_config_url(url)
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

> **共通化ポイント**: 首・ハンド・アームを含む全サーボを `servo_group`（`JointGroup` の単一インスタンス）で管理します。
> ランダム動作のグループ分けは `RandomMotion` が担い、`JointGroup` 自体はグループを意識しません。
>
> **部品をさわる所の分担**: ピンや I2C を直接さわるのは、ドライバー（`motor_tb6612.py`・`servo_pca9685.py`・`encoder_irq.py`）だけです。
> 速度制御・停止・軌道・角度の範囲は `dc_motors.py`・`servo_controller.py` が受け持つので、部品が変わっても同じです。
>
> **部品を変える**: ドライバーは設定の `dc.driver`・`servos.driver`（関節ごとにも書ける）・`encoder.driver`・`lidar.driver` の名前で選び、
> `drivers.py` が `motor_<名前>.py` のようなファイルだけを読み込みます。ひな形は `*_example.py` です。動かないドライバーがあっても、止めるのはその部品だけです。
> モーターは片方でも動かなければ両方を止め、速度制御中にエンコーダが読めなくなったら走るのを止めます。
>
> **角度を読めるサーボ**: ドライバーに `read()` があれば、`/joint_states` に実際の角度を出し、サーバーへ送る `/config` のその関節に
> `reads_position: true` を付けます。サーバーはこれを `/joint_info` の `reads_position` にして、指令した角度ではなく測った角度として扱います。
>
> **サーバーとの通信の分担**: `WSClient` は WebSocket の接続・再接続・送信キューだけを持ち、
> どのトピックをどの形で送るか（ハンドシェイク、prefix、notice）は `ServerLink` が持ちます。
> トピック表は smabo-protocol から生成した `protocol_gen.py` を使います。
>
> **オドメトリの分担**: ESP32 はエンコーダから算出したホイール速度（`/wheel_vels`）を送るだけで、
> x/y/θ への積分と `nav_msgs/Odometry` の生成はサーバー（smabo-app）側で行います（IMU/GPS と融合できるようにするため）。
>
> サーバーの名前（`smabo-app.local`）は別スレッドで探します。
> スマホが見つからないときは 1 回に約 12 秒かかりますが、その間も REST API などほかのタスクは止まりません。

---

## 3. 非同期タスク構成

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
| `Robot.announce_config_url_task()` | `/config_url` を 5 秒ごとに送信 |
| `Config.autosave_task()` | 変更された設定のデバウンス保存（2 秒） |
| `wifi_manager.keepalive_task()` | Wi-Fi 再接続監視 |
| `improv`（BLE） | 起動時に Wi-Fi につながらなかったときだけ、Bluetooth で Wi-Fi 設定を受け付ける |

> `random_<name>` のタスク名はグループ名から自動生成されます（例: `random_neck`, `random_hands`）。
> グループを追加・削除すると `servos` サブシステムが再起動され、新しいグループ数に合わせてタスクが再生成されます。

---

## 4. シーケンス図

> 以降の図で `WSClient` は ESP32 内の WebSocket クライアント層（`ws_client.py`）、
> `HTTP` は設定の REST API（`http_server.py`）です。
> ESP32 と外部（smabo-web / smabo-ros 等）の WebSocket 通信はすべてサーバー（smabo-app）を経由します。
> 図中で外部アクターから `WSClient` への矢印は、実際にはサーバーによって中継されたものです。
> 同じく smabo-web から `HTTP` への矢印は、サーバーの `/devices/esp32/…` が中継したものです。
>
> **送信元 prefix 規約**: ESP32 が物理的に送出するトピックは `/esp32/wheel_vels`・`/esp32/joint_states` などで、
> サーバーが prefix を剥がしてから配信します。ESP32 が受信する `/cmd_vel`・`/joint_trajectory` は、
> smabo-web が送った `/web/cmd_vel`・`/web/joint_trajectory` からサーバーが prefix を剥がしたものです。
> 図中の `/cmd_vel` 等は**剥がされた後の canonical 名**で表記しています。

### 4-1. 起動シーケンス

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

---

### 4-2. サーバーへの接続（ハンドシェイク）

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

---

### 4-3. 走行制御 (cmd_vel)

<pre class="mermaid">
sequenceDiagram
    participant Client
    participant WSClient
    participant Robot
    participant DiffDrive

    Client-&gt;&gt;WSClient: {"op":"publish","topic":"/cmd_vel",\n"msg":{"linear":{"x":0.2},"angular":{"z":0.3}}}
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
> 速度制御の 1 ステップは 4-12 を参照してください。

---

### 4-4. サーボ手動制御 — 単一点 (JointTrajectory 1 点)

<pre class="mermaid">
sequenceDiagram
    participant Client
    participant WSClient
    participant Robot
    participant JointGroup as servo_group

    Client-&gt;&gt;WSClient: {"op":"publish","topic":"/joint_trajectory",\n"msg":{"joint_names":["head_pan","arm_joint_1"],\n"points":[{"positions":[0.5,-0.2],"time_from_start":{"sec":0}}]}}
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

---

### 4-5. サーボ軌道制御 — 複数点 (MoveIt2 / time-parameterised)

<pre class="mermaid">
sequenceDiagram
    participant ROS as smabo-ros（MoveIt2。サーバー経由）
    participant WSClient
    participant Robot
    participant JointGroup as servo_group

    ROS-&gt;&gt;WSClient: {"op":"publish","topic":"/joint_trajectory",\n"msg":{"joint_names":["arm_joint_1","arm_joint_2"],\n"points":[\n  {"positions":[0.0,0.0],"time_from_start":{"sec":0}},\n  {"positions":[0.5,0.3],"time_from_start":{"sec":1}},\n  {"positions":[1.0,0.6],"time_from_start":{"sec":2}}\n]}}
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

---

### 4-6. ナビゲーション連携（Nav2 + cmd_vel / odom）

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

---

### 4-7. ランダム動作（グループ独立タイマー）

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

---

### 4-8. 設定変更（サブシステム再起動）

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

---

### 4-9. 設定変更（ハード設定 — ピン変更 → 強制再起動）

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

---

### 4-10. モード切り替え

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

---

### 4-11. /joint_states 送信ループ

<pre class="mermaid">
sequenceDiagram
    participant JointGroup as servo_group
    participant Robot
    participant Brain as サーバー

    loop 1/joint_states_rate 秒ごと (デフォルト 20 Hz)
        Robot-&gt;&gt;JointGroup: get_state()
        JointGroup--&gt;&gt;Robot: {"left_hand": 0.0, "right_hand": 0.0, "head_pan": 0.5, ...}（rad）
        Robot-&gt;&gt;Brain: {"op":"publish","topic":"/esp32/joint_states",\n"msg":{"name":[...],"position":[...],...}}
        Note over Robot,Brain: サーバーが /esp32 を剥がし /joint_states として配信
    end
</pre>

> `servos.joint_states_rate = 0` で無効化できます。`modes.servos = false` のときは送信しません。
> stamp は ESP32 の起動からの時間です。smabo-ros は ROS の時刻に換算して付け直します（`hub_bridge` の `clock_sync.py`）。

---

### 4-12. ホイール速度送信ループ（/wheel_vels）と車輪の速度制御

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

---

### 4-13. 設定の読み出し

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

---

### 4-14. LiDAR（/scan）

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
> ねじれを補正します（[LiDAR スキャンの時刻](#lidar-スキャンの時刻と回転中の歪み補正)）。

<pre class="mermaid">
flowchart LR
    subgraph rev["1 周（scan_time ≈ 0.1 秒）"]
        r0["ranges[0]&lt;br/&gt;生 0°・t = stamp"] --&gt; r1["ranges[1]&lt;br/&gt;生 1°・+Δt"] --&gt; rd["…"] --&gt; r359["ranges[359]&lt;br/&gt;生 359°・+359Δt"]
    end
    r0 -.-&gt; a0["ロボットの角度&lt;br/&gt;angle_min = angle_offset"]
    r1 -.-&gt; a1["angle_min + angle_increment&lt;br/&gt;（時計回りなら −1°）"]
</pre>

---

## 5. 通信仕様

### 接続情報

| 項目 | 値 |
|---|---|
| WebSocket | RFC 6455（テキストフレーム）。ESP32 が **クライアント**としてサーバー（smabo-app）へ接続 |
| 接続先 | `ws://<server-host>:<port>/`（`server.host` / `server.port`、既定ポート `9090`、`server.path` 既定 `/`） |
| フォーマット | UTF-8 JSON、1 メッセージ = 1 フレーム |
| 認証 | なし（信頼済み LAN 内利用前提） |
| REST API | `http://<ESP32 の IP>:<http.port>/`（既定 80）。設定とモード（5-3） |

> 以下「サーバー → ESP32」「ESP32 → サーバー」の publish は、smabo-web などとの論理的な送受信を
> サーバーが中継したものです（物理的な接続先は常にサーバー）。
>
> **送信元 prefix**: ESP32 が送出する publish は `ServerLink.publish()` で `/esp32` prefix が付きます
> （物理フレームは `/esp32/wheel_vels` 等）。サーバーがこの prefix を剥がし、canonical 名で配信します。
> ESP32 が受信する `/cmd_vel`・`/joint_trajectory` は、smabo-web 等が `/web` prefix 付きで送ったものを
> サーバーが剥がした後の canonical 名です。

---

### 5-1. サーバー → ESP32（受信）

ESP32 が処理するのは `publish` だけで、ほかの op は無視します（設定とモードは REST で受けます）。

**走行制御** `/cmd_vel` — `geometry_msgs/Twist`

```json
{
  "op": "publish",
  "topic": "/cmd_vel",
  "msg": {
    "linear":  {"x": 0.2,  "y": 0.0, "z": 0.0},
    "angular": {"x": 0.0,  "y": 0.0, "z": 0.3}
  }
}
```

| フィールド | 単位 | 説明 |
|---|---|---|
| `linear.x` | m/s | 前進速度 |
| `angular.z` | rad/s | 旋回速度（反時計回りが正） |

> `dc.cmd_timeout` 秒以内に次のメッセージが届かない場合、モータは自動停止します。
> 開ループ（`dc_drive`）では、`max_linear` / `max_angular` から決まる `_full_duty_speed()` が duty 1.0 です。

**サーボ制御** `/joint_trajectory` — `trajectory_msgs/JointTrajectory`

```json
{
  "op": "publish",
  "topic": "/joint_trajectory",
  "msg": {
    "joint_names": ["head_pan", "arm_joint_1"],
    "points": [
      {
        "positions": [0.5, -0.2],
        "velocities": [],
        "time_from_start": {"sec": 1, "nanosec": 0}
      }
    ]
  }
}
```

> - `joint_names` で対象サーボを指定。`servos.joints` に登録されていない名前と、`enabled=false` の関節は無視されます
> - `positions` の単位は **ラジアン**（ROS 標準）
> - 1 点・複数点どちらも `load_trajectory()` で統一処理されます
> - 各点は `time_from_start` を絶対時刻に変換してキューに積み、`run()` ループで到達時刻になったら `_target` を更新します
> - 1 点で `time_from_start=0` の場合は次の `run()` tick（≤20ms）で即時適用されます
> - `max_speed` (deg/s) による速度制限でなめらかに追従します（`0` = 即時移動）
> - `behavior` が `"random"` の場合でも手動コマンドは受け付けます（次のランダム発火で上書きされます）
> - 最後の点の角度を `last_angle` としてすぐ保存し、電源を切っても次の起動でその角度に戻ります

**疎通確認** `/ping` — `std_msgs/String`

```json
{"op": "publish", "topic": "/ping", "msg": {"data": "<トークン>"}}
```

→ ESP32 は同じ `data` を `/pong` で返します。

**プロトコルの確認** `/server/info` — `smabo_interfaces/ServerInfo`

```json
{"op": "publish", "topic": "/server/info", "msg": {"protocol": 4, "server": "smabo-hub", "version": "0.3.0", …}}
```

> プロトコル番号が ESP32 の `protocol_gen.PROTOCOL_VERSION` と違うとき、ESP32 は notice で警告します（同じ警告は 1 回だけ）。

---

### 5-2. ESP32 → サーバー（送信）

**接続直後**（`BrainLink.handshake`）: 送るトピックを `advertise`、読むトピックを `subscribe` してから、
`/config`・`/config_url`・`/hello` を送ります。

```json
{"op": "advertise", "topic": "/esp32/wheel_vels", "type": "smabo_interfaces/msg/WheelVels"}
{"op": "subscribe", "topic": "/cmd_vel", "type": "geometry_msgs/msg/Twist"}
```

#### `/joint_states` — `sensor_msgs/JointState`

```json
{
  "op": "publish",
  "topic": "/esp32/joint_states",
  "msg": {
    "header": {"stamp": {"sec": 1234, "nanosec": 0}, "frame_id": ""},
    "name":     ["left_hand", "right_hand", "head_pan",
                 "arm_joint_1", "arm_joint_2", "arm_joint_3", "arm_joint_4"],
    "position": [0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.0],
    "velocity": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    "effort":   [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
  }
}
```

> `position` の単位は **ラジアン**（ROS 標準）。デフォルト **20 Hz** で送信。
> `servos.joint_states_rate` で変更可（`0` で無効）。`modes.servos = true` のときのみ送信。

#### `/wheel_vels` — `smabo_interfaces/WheelVels`

```json
{
  "op": "publish",
  "topic": "/esp32/wheel_vels",
  "msg": {
    "left":  0.182,
    "right": 0.205,
    "dt":    0.050
  }
}
```

| フィールド | 単位 | 説明 |
|---|---|---|
| `left` | m/s | 左ホイールの周速度 |
| `right` | m/s | 右ホイールの周速度 |
| `dt` | s | 前回送信からの実測経過時間（サーバー側の積分に使用） |

> サーバーが積分して `/odom` を配信し、`/wheel_vels` 自体も smabo-web へ送ります。
> デフォルト **20 Hz** で送信（`encoder.publish_rate`）。`encoder_drive` モードが無効のときは送信しません。
> `nav_msgs/Odometry` 形式・covariance（`encoder.covariance.*` 由来）の生成はサーバー側で行います。

#### `/scan` — `sensor_msgs/LaserScan`

```json
{
  "op": "publish",
  "topic": "/esp32/scan",
  "msg": {
    "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "laser"},
    "angle_min": 0.0,
    "angle_max": -6.26573,
    "angle_increment": -0.0174533,
    "time_increment": 0.000277778,
    "scan_time": 0.1,
    "range_min": 0.05,
    "range_max": 12.0,
    "ranges": ["…lidar.bins 個の距離 (m)。null は反射なし…"]
  }
}
```

> 1 回転ごとに送ります。`modes.lidar = true` のときのみ。角度はロボットの向き（反時計回りが正）に変換済みで、
> `lidar.clockwise` と `lidar.angle_offset` で LiDAR の向きを合わせます（オフセットは `angle_min` に入る）。
> `ranges` は測った順（1 周の始まり＝生の角度 0 から）で、`header.stamp` は 1 周の始まり（ESP32 の時計）です。
> 時計回りの LiDAR（既定）では `angle_increment` が負になります（上の例）。

#### `/range` — `sensor_msgs/Range`

```json
{
  "op": "publish",
  "topic": "/esp32/range",
  "msg": {
    "header": {"stamp": {"sec": 0, "nanosec": 0}, "frame_id": "front"},
    "radiation_type": 0,
    "field_of_view": 0.0,
    "min_range": 0.0,
    "max_range": 2.0,
    "range": 0.42
  }
}
```

> 設定の `sensors` にあるセンサーごとに、`rate`（既定 10 Hz）で送ります。`header.frame_id` は設定に書いた名前です。
> 範囲内に何もないときは `range` が `null` に、当たっているときは 0 になります。センサーが答えないときは送りません。

#### `/config` — `std_msgs/String`

```json
{"op": "publish", "topic": "/esp32/config", "msg": {"data": "{…Wi-Fi を除く全設定…}"}}
```

> サーバーへの接続のたびと、REST で設定・モードが変わるたびに送ります。サーバーはオドメトリ（車輪寸法・共分散・frame 名）に使い、
> smabo-web は変更の知らせとして受け取ります。外部のプログラム（smabo-ros）も受け取るため、Wi-Fi は含めません。

#### `/config_url` — `std_msgs/String`

```json
{"op": "publish", "topic": "/esp32/config_url", "msg": {"data": "http://192.168.1.50"}}
```

> 接続直後と 5 秒ごと。ポートが 80 以外のときは `http://ip:port`。Wi-Fi 未接続のときは送りません。

#### `/hello` — `smabo_interfaces/Hello` / `/pong` — `std_msgs/String`

```json
{"op": "publish", "topic": "/esp32/hello", "msg": {"protocol": 4, "client": "smabo-esp32", "version": "0.2.0"}}
{"op": "publish", "topic": "/esp32/pong", "msg": {"data": "<受け取った /ping のトークン>"}}
```

#### `notice` — お知らせ（smabo-web に表示）

```json
{"op": "notice", "message": "Rebooting to apply pin/hw changes: dc.pins"}
```

> 再起動の予告（約 500 ms 後に再起動。再起動にかかる時間は約 3–5 秒）と、プロトコル番号の不一致の警告に使います。

---

### 5-3. REST API（設定とモード）

`http_server.py` の `ConfigHTTPServer` です。smabo-web はサーバー（smabo-app）の `/devices/esp32/…` 経由で呼びます。

| メソッド・パス | 本文 | 応答 | 内容 |
|---|---|---|---|
| `GET /config` | ― | 全設定（JSON） | `wifi.password` は `"****"` |
| `POST /config` | 設定の部分パッチ | `{"ok": true}` | deep-merge して保存。ピン・バス系の変更は再起動（§7） |
| `POST /mode` | モードの部分指定 | `{"ok": true}` | サブシステムの有効・無効（§4-10） |
| `GET /status` | なし | `{"servo_driver", "lidar", "encoders", "sensors", "modes"}` | 部品の接続状態。確かめられないものは `null` |
| `OPTIONS *` | ― | 204 | CORS の事前確認 |

```json
{"servos": {"behavior": "random",
            "random_groups": [{"name": "neck", "joints": ["head_pan"], "interval": [1.0, 3.0]}]}}
```

```json
{"servos": true, "encoder_drive": true, "lidar": true}
```

> - `POST /config` は送った部分だけを deep-merge します（省略したキーは変更なし）。`wifi.password` が `"****"` のときは無視するので、`GET` した内容をそのまま送り返してもパスワードは消えません。
> - `POST /mode` の `modes` は部分指定可。未指定のモードは現在値を維持します。`dc_drive` と `encoder_drive` は同時 `true` にできません（`encoder_drive` が優先）。
> - 本文が JSON でなければ 400、知らないパスは 404。
> - ブラウザからは、LAN の中で開いたページだけが呼べます（その `Origin` を CORS で許可）。ほかのサイトのページには 403 を返します。

---

## 6. 設定項目一覧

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
| `dc.trim` | float | `0.0` | 直進の左右差の補正。右に寄るなら正、左に寄るなら負（0.01 = 1 %）。目安 0.13 × 横ずれ (m) ÷ 走った距離 (m)²。§4-12 |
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

---

## 7. 設定変更の反映ルール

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

---

## 8. ハードウェア構成メモ

### PWM バスの分離

```
PCA9685 (I2C)  ←→  サーボ全軸（首・ハンド・アーム）  @ 50 Hz
ESP32 LEDC PWM ←→  DCモータドライバ（TB6612FNG）    @ 1 kHz
```

> PCA9685 の PWM 周波数は 16ch 共通のため、サーボ(50 Hz)とモータ(1 kHz)を
> 同一デバイスに混在させると両立しません。

<pre class="mermaid">
flowchart LR
    esp["ESP32"] --&gt;|"I2C"| pca["PCA9685（16ch 共通 50 Hz）"]
    pca --&gt; s1["首・ハンド・アームのサーボ"]
    esp --&gt;|"LEDC PWM 1 kHz&lt;br/&gt;+ 方向ピン・STBY"| tb["TB6612FNG"]
    tb --&gt; m1["左モータ"]
    tb --&gt; m2["右モータ"]
    e1["左右のエンコーダ（A/B 相）"] --&gt;|"GPIO 割り込み"| esp
    lidar["LD06 / LD19"] --&gt;|"UART TX → RX"| esp
</pre>

### エンコーダピンの注意

- A/B 相のピンは内部プルアップを有効にするので、オープンコレクタのエンコーダも外付け抵抗なしで使えます
- GPIO **34–39** は入力専用・内部プルアップ無し → このピンにつなぐなら**外部プルアップ抵抗が必須**
- ソフトウェア IRQ カウントのため高速回転では取りこぼしが発生します
- 高精度が必要な場合は ESP32 PCNT バインディング入りカスタムファームウェアを推奨

### LiDAR の配線

- LD06 / LD19 は UART で ESP32 に直接つなぎます。必要なのは LiDAR の TX → ESP32 の RX の 1 本だけです
- LD19 として売られているものには YDLIDAR 形式で話す互換品があります。ドライバはパケットの CRC / チェックサムで形式を自動判別し、見つけた形式をログに出します

### デフォルト PCA9685 チャンネル割り当て

| ch | `servos.joints` のキー名 | デフォルト用途 |
|---|---|---|
| 0 | `left_hand` | 左ハンド |
| 1 | `right_hand` | 右ハンド |
| 2 | `head_pan` | 首 パン |
| 3 | `arm_joint_1` | アーム 第1軸 |
| 4 | `arm_joint_2` | アーム 第2軸 |
| 5 | `arm_joint_3` | アーム 第3軸 |
| 6 | `arm_joint_4` | アーム 第4軸 |

### ボード別ピンプリセット（`configs/`）

TB6612FNG の制御 7 本（`PWMA → AIN2 → AIN1 → STBY → BIN1 → BIN2 → PWMB`）・I2C・エンコーダ・LiDAR を、
**ヘッダ上で隣り合うパッド**に割り当てたボード別テンプレートです。使うボードのファイルを
デバイス直下に `config.json` としてコピーするだけで、起動時に `DEFAULTS` へ deep-merge されます。
走行を使うには `"modes": {"dc_drive": true}`（エンコーダ付きなら `encoder_drive`）を追記して有効化します。

| ボード | ファイル | DC 7本 (PWMA→PWMB) | I2C (SCL / SDA) | エンコーダ（左 A/B・右 A/B） | LiDAR（UART / RX） |
|---|---|---|---|---|---|
| ESP32（無印）DevKitC | `config.esp32-classic.json` | 32, 33, 25, 26, 27, 14, 12 | 5 / 18 | 19/21・22/23 | 2 / 4 |
| ESP32-S3-DevKitC-1 / M-1 系 | `config.esp32s3-devkitc1.json` | 4, 5, 6, 7, 15, 16, 17 | 10 / 11 | 41/42・2/1 | 1 / 18 |

> 無印 ESP32 のデフォルト（`config.py` の `DEFAULTS`）は `config.esp32-classic.json` と同じピン並びです。
> GPIO 34–39 は入力専用のためモータ出力には使いません。互換クローンは印字順が異なる場合があるので、
> 基板のシルク印刷と必ず照合してください。
