---
title: "各部品の中身"
description: "smabo-app・smabo-web・smabo-sim・smabo-protocol の役割と中の作りです。"
---

<div class="points">

**要点**

- smabo-app のサーバーは Flutter に頼らない Dart のパッケージで、PC でも動く。
- smabo-web はスマホから配られるので、アドレスを開くだけで使える。
- smabo-sim は実機と同じトピック・同じ API で話すので、相手からは区別がつかない。

</div>

## 部品の一覧

| コンポーネント | 役割 | 実装 | サーバーとの接続 |
|---|---|---|---|
| smabo-app | **サーバー**、smabo の「顔（目）」、スマホセンサ（IMU / GPS / カメラ）、音声認識・発話、画像処理、オドメトリ積分、LLM との会話と MCP サーバー、smabo-web の配信 | Flutter（スマートフォン）。サーバーは純粋な Dart のパッケージ `smabo_hub` | **サーバー**（`ws://<スマホ>:9090`）。アプリ自身もクライアントとしてつなぐ。設定の REST は `:8081` |
| smabo-web | 制御 UI・テレメトリ可視化・設定 | React / TypeScript（ブラウザ） | WS クライアント＋ サーバーの HTTP API（`/devices/…`・`/llm/…`）。つながっているものは、サーバーが知らせる一覧で出す |
| smabo-esp32 | アクチュエータ制御・センサ取得 | MicroPython（ESP32） | WS クライアント＋ 設定の REST（`:80`） |
| smabo-ros | ROS 2 との橋渡し（Nav2 / MoveIt2）。任意 | ROS 2 Jazzy（Docker、PC） | WS クライアント（`smabo_ros_bridge`）。自分の画面（Navigation / Motion Plan、`:9091`）と、その画面用の rosbridge（`:9090`）も開く |
| smabo-sim | 実機なしで ESP32 とスマホの代わりをするシミュレータ | Python | ESP32・スマホと同じ（WS クライアント＋ REST） |
| smabo-protocol | トピック表と、メッセージの型の一次情報 | JSON ＋ 生成スクリプト | ―（各リポジトリに写しを生成） |

## smabo-app

smabo の「顔（目）」を表示し、スマートフォンの IMU / GPS / カメラをセンサとして提供します。
あわせて、全コンポーネントがつなぐ**サーバー**（`smabo_hub`、`:9090`）を動かし、同じポートで smabo-web の画面を配ります。
オドメトリの積分、音声認識（端末の認識）、画像処理（[画像処理](/architecture/design/vision/#全体像)）、LLM との会話とツールの実行（[LLM と MCP](/architecture/design/llm/#しくみ)）もスマホの中で行います。
アプリ自身も `ws://127.0.0.1:9090` にクライアントとしてつなぎ、センサを publish、
`/robot_face/look_at`・`/robot_face/expression`・`/speech/say` を受けて目や発話を制御します。
設定は端末の REST API（`:8081`、`GET/POST /config`、表情は `/face/…`）で読み書きします。

`smabo_hub` は Flutter に依存しない Dart のパッケージ（`packages/smabo_hub`）で、PC でも `dart run smabo_hub` で動かせます（スマホなしで smabo-sim をつなぐときなど）。
同梱する smabo-web は、smabo-web の GitHub Releases の zip を `tools/fetch_web.sh` で取り込んだものです。

### サーバー（smabo_hub）の中身

| 中身 | ファイル |
|---|---|
| 部品の組み立てと HTTP・WebSocket の受け付け | `hub.dart` |
| トピックの振り分け（中身は知らない） | `router.dart` |
| 1 つの接続（`/hello` で名乗った名前など） | `conn.dart` |
| ロボットの機器をまとめる（`/joint_info` など） | `robot.dart` |
| 操縦する画面と操作権 | `operators.dart`・`control.dart` |
| 音声と文字を LLM につなぐ | `conversation.dart` |
| オドメトリ | `odometry.dart` |
| 関節の一覧・移動ロボットの情報・アームの形の読み取りと確認 | `joints.dart`・`mobile_robot.dart`・`arm.dart` |
| 部品の接続状態（`get_status` 用） | `parts.dart` |
| 距離センサーの位置（`/sensor_info`）と、進む先の障害物 | `obstacles.dart` |
| LLM の会話・ツール・MCP サーバー・設定 | `llm/`（[LLM と MCP](/architecture/design/llm/#しくみ)） |
| 設定の中継（`/devices/…`）と smabo-web の配信 | `gateway.dart` |
| mDNS（`smabo-app.local`） | `mdns.dart` |

スマホの IMU（`/imu/data`）は、smabo-ros の `hub_bridge` が時刻を ROS の時刻に直して `/imu/data` に出します。
SLAM での使い道は [スマホ IMU の評価](/architecture/design/smabo-ros-tuning/#スマホ-imu-の評価2026-11-22-の実測) を参照してください。

## smabo-web

ブラウザ上の制御 UI（React / TypeScript）。タブは Face / Sensors / Drive / Servo / Vision /
LLM / Config / Log です。smabo-app が配るので、ブラウザでスマホのアドレスを開くだけで使えます。
サーバーに WebSocket でつなぎ、ESP32・スマホの config / mode はサーバーの `/devices/…` を通して各機器の **REST** へ送ります。
Config タブの ESP32 のサーボ・走行・LiDAR の値は、「保存」を押したときにまとめて送ります。機能のオン・オフと、サーボの有効・無効はすぐに反映します。
Servo タブと画像処理の追従先は、ESP32 の設定ではなく関節の一覧 `/joint_info` を使います。LLM タブでは、文字での会話と、声での会話の記録を扱います。
smabo-web は smabo 本体（smabo-app・smabo-esp32）の画面で、ROS のことは扱いません。「接続」の「つながっているもの」に、
サーバーが `/server/clients` で知らせる一覧（名前・バージョン・アドレス・つながった時刻・トピック）を出します。ほかのプログラムの画面は扱いません。
Bluetooth（Web Bluetooth、Improv）で ESP32 に Wi-Fi の設定を送ることもできます。

### 走行（Drive タブ）のキー操作

矢印キーを押している間だけ速度指令を送り、**キーを離したら**（またはウィンドウからフォーカスが外れたら）
すぐ停止（速度 0）を送ります。短く押しただけで、ESP32 のデッドマン（`dc.cmd_timeout`）まで進み続けることはありません。

### リロード後の状態保持

ページを読み込み直しても、利用者が選んだ状態はブラウザの `localStorage` から戻します。
測定値・接続状態・実行中かどうかなどの「その場の状態」は保存しません。

<pre class="mermaid">
flowchart LR
    ui["利用者の操作&lt;br/&gt;（入力・選択・開閉）"] --&gt;|"usePersistentState"| ls[("localStorage&lt;br/&gt;smabo-ui:*")]
    ls --&gt;|"読み込み時に型を確認して復元&lt;br/&gt;（壊れた値は既定値）"| ui
</pre>

| 保存するもの | キー |
|---|---|
| サーバー（smabo-app）・ESP32 の接続先 | `smabo-server-host`・`smabo-esp32-host` |
| Drive の速度上限 | `smabo-ui:drive.*` |
| Face の表情名・発話の履歴、Log のフィルタ・送信欄、表情エディタの選択 | `smabo-ui:face.*`・`smabo-ui:log.*`・`smabo-ui:expr.*` |
| LLM の返事を読み上げるか | `smabo-ui:llm.*` |
| Config の各セクションの開閉 | `smabo-ui:details.*` |
| 言語・テーマ・タブの配置 | `smabo-web.lang`・`smabo-web.theme`・`smabo-web.workspace` |
| Sensors・Drive・Servo・Config のカードの並び、Servo の関節角 | `smabo-sensors-order`・`smabo-drive-order`・`smabo-arm-order`・`smabo-config-servos-order`・`smabo-arm-angles` |

## smabo-sim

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

## smabo-protocol

トピック表（[トピック一覧](/architecture/design/topics/#一次情報)）の一次情報 `protocol.json`、型の中身を書く `messages.json` と、各リポジトリ向けの写しを作る
`gen.py` を持ちます。トピックを足すときは `protocol.json`（新しい型なら `messages.json` も）を直して `gen.py` を実行し、
生成された写しを各リポジトリに入れます。

<pre class="mermaid">
flowchart LR
    pj[("protocol.json&lt;br/&gt;トピック・型・送り手・受け手")] --&gt; gen["gen.py"]
    mj[("messages.json&lt;br/&gt;型の中身")] --&gt; gen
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

## ほかの部品

- smabo-esp32: [ESP32 の構成](/architecture/design/esp32/)
- smabo-ros: [smabo-ros](/architecture/design/smabo-ros/)
- smabo-extension-template: [外部のプログラムの作り方](/architecture/design/external-programs/#テンプレート)
