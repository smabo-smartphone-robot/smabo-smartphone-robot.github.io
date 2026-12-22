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

### アプリ（Flutter 側）の中身

![smabo-app の中は 4 つの層。画面（ui/：顔・設定・顔の設定・smabo-web）が状態（state/ の AppState）を使い、AppState がサービス（services/：センサー・音声・読み上げ・画像処理・カメラ・設定 API）を動かす。通信（core/wire/）が 127.0.0.1:9090 のサーバーにつなぐ](/images/design/app_parts.drawio.svg)

| 層 | 中身 | ファイル（`lib/` の下） |
|---|---|---|
| 画面 | 顔、設定、顔の設定、アプリの中の smabo-web。顔の上に接続と声の帯、下にセンサーのオン・オフの帯を重ね、しばらく触らなければ隠す | `ui/face/`・`ui/settings/`・`ui/web/`・`ui/home_pager.dart`・`ui/widgets/` |
| 状態 | サービスと接続をつなぎ、変わったら画面に知らせる。表情の選択と編集、スマホの設定（REST） | `state/app_state.dart`・`app_state_expressions.dart`・`app_state_config.dart` |
| サービス | サーバーを動かす、IMU・GPS、音声認識、読み上げ、画像処理、カメラの映像、設定 API（`:8081`） | `services/hub_service.dart`・`sensor_service.dart`・`speech_service.dart`・`tts_service.dart`・`vision_service.dart`・`webrtc_service.dart`・`config_server.dart` |
| 通信 | サーバーへの WebSocket（切れたらつなぎ直す）、ROS と同じ形の JSON を作る・読む、結果の返る指令 | `core/connection/`・`core/wire/ws_client.dart`・`ros_compat.dart`・`commands.dart` |
| データの形と計算 | アプリの設定、目の形と表情、スマホの設定の JSON、画像処理の設定と判断（OpenCV を使わない部分）、画面の言葉 | `core/models/`・`core/vision/`・`core/i18n/` |

- ROS のメッセージの形を知るのは `ros_compat.dart` だけです。アプリは ROS を動かさず、ROS と同じ形の JSON を送り受けします。
- サービスは画面のことを知りません。`AppState` が、サービスと画面の両方をつなぎます。
- 画面の言葉は英語の文をそのまま鍵にし、日本語は `core/i18n/ja.dart` にあります。`test/i18n_test.dart` が、`lib/` のすべての言葉に日本語があるかを確かめます。

### スマホの IMU の向き

`sensor_service.dart` は、ジャイロの値が来るたびに IMU の値を 1 つ作ります。時刻は、送った時刻ではなく、センサーが測った時刻です。
前の値から `0.8 / rate_hz` 秒たっていないものは捨てます（少しだけ早いものは通し、揺らぎで送る回数が半分にならないようにするため）。

向き（`orientation`）は、相補フィルタで求めます。

1. ロール・ピッチ・ヨーに、ジャイロの値 × 前の値からの時間を足す（1 秒より空いたときは足さない）。
2. 加速度から重力の向きを求める。ロール = atan2(ay, az)、ピッチ = atan2(−ax, √(ay² + az²))。
3. ロールとピッチを、ジャイロから求めた値 0.98、重力の向き 0.02 の割合で混ぜる。

ヨーには混ぜる相手がないので、ジャイロを足すだけです。時間がたつと少しずつずれます。

## smabo-web

ブラウザ上の制御 UI（React / TypeScript）。タブは Face / Sensors / Drive / Servo / Vision /
LLM / Config / Log です。smabo-app が配るので、ブラウザでスマホのアドレスを開くだけで使えます。
サーバーに WebSocket でつなぎ、ESP32・スマホの config / mode はサーバーの `/devices/…` を通して各機器の **REST** へ送ります。
Config タブの ESP32 のサーボ・走行・LiDAR の値は、「保存」を押したときにまとめて送ります。機能のオン・オフと、サーボの有効・無効はすぐに反映します。
Servo タブと画像処理の追従先は、ESP32 の設定ではなく関節の一覧 `/joint_info` を使います。LLM タブでは、文字での会話と、声での会話の記録を扱います。
smabo-web は smabo 本体（smabo-app・smabo-esp32）の画面で、ROS のことは扱いません。「接続」の「つながっているもの」に、
サーバーが `/server/clients` で知らせる一覧（名前・バージョン・アドレス・つながった時刻・トピック）を出します。ほかのプログラムの画面は扱いません。
Bluetooth（Web Bluetooth、Improv）で ESP32 に Wi-Fi の設定を送ることもできます。

### コードの構成

![smabo-web の中は 3 つの層。画面（作業場所・タブ・部品）が状態（store/ の useServer・serverHandlers）を使い、通信（ws/server.ts の WebSocket、ws/esp32.ts ほかの HTTP、rtc/webrtc.ts のカメラの映像）がサーバーに、ble/improv.ts が Bluetooth で ESP32 につなぐ](/images/design/web_parts.drawio.svg)

| 層 | 中身 | ファイル（`src/` の下） |
|---|---|---|
| 画面 | 作業場所（枠を右か下に分ける・入れ替える・大きさを変える。4 つまで。768 px より狭いと縦に並べる）、8 つのタブ、ジョイスティック・LiDAR の図・走った跡などの部品 | `workspace/`・`tabs/`・`tabs/config/`・`components/` |
| 状態 | 接続の状態と、受け取った値（zustand の 1 つのストア）。届いたメッセージは `serverHandlers.ts` が受け、`convert.ts` が画面で使う形（四元数をロール・ピッチ・ヨーの度に、など）に直す | `store/` |
| 通信 | サーバーへの WebSocket（rosbridge のあいさつ、3 秒でつなぎ直す）、設定・LLM・音声認識・ツールの許可の REST、カメラの映像、Bluetooth での Wi-Fi の設定 | `ws/`・`rtc/webrtc.ts`・`ble/improv.ts` |
| そのほか | リロード後も残す状態、テーマ、画面の言葉 | `hooks/`・`theme.ts`・`i18n/` |

Config タブの区画（[W-07 設定](/architecture/design/screens/#w-07-設定)）とファイルの対応は次のとおりです。

| 区画 | ファイル（`src/tabs/config/` の下） |
|---|---|
| ESP32 | `ServoTable.tsx`・`RandomGroupSettings.tsx`（サーボ）、`EspDraft.tsx`・`espForm.ts`（「保存」で送る値と、保存できない理由） |
| ESP32 の接続確認 | `Esp32CommCheck.tsx`。REST は `GET /config`、WebSocket は `/ping` → `/pong` |
| Bluetooth での Wi-Fi の設定 | `ImprovWifiSetup.tsx` |
| スマホ | `PhoneSettings.tsx`、`SpeechRecognition.tsx`（音声認識）、`ExpressionEditor.tsx`（表情。`GET /face/schema` からフォームを作る） |
| LLM | `LlmSettings.tsx`・`llmForm.ts`・`draft.tsx`（「保存」まで送らない入力） |
| LLM・MCP に許可すること | `ToolPermissions.tsx`（`/tools/config`） |

### 走行（Drive タブ）のキー操作

矢印キーを押している間だけ速度指令を送り、**キーを離したら**（またはウィンドウからフォーカスが外れたら）
すぐ停止（速度 0）を送ります。短く押しただけで、ESP32 のデッドマン（`dc.cmd_timeout`）まで進み続けることはありません。

### ジョイスティックの効き方

スティックの倒し具合 s（−1〜1）を、次の式で速さの割合にします（`components/joystickCurve.ts`）。
中心のまわりの 10 % は 0 にし、その外は 2 乗の曲線にします。小さく倒すとゆっくり進み、端まで倒すと上限の速さになります。

```text
|s| ≤ 0.1 のとき  0
それ以外         sign(s) × ((|s| − 0.1) / 0.9)²
```

たとえば 30 % 倒すと上限の約 5 %、50 % で約 20 % です。キー（W/A/S/D と矢印キー）は、押しているキーの向きにスティックを端まで倒したのと同じです。

### リロード後の状態保持

ページを読み込み直しても、利用者が選んだ状態はブラウザの `localStorage` から戻します。
測定値・接続状態・実行中かどうかなどの「その場の状態」は保存しません。

![画面の入力・選択・開閉を usePersistentState で localStorage に保存し、開いたときに型を確かめて戻す。壊れた値は既定値にする](/images/design/web_state.drawio.svg)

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

![smabo-esp32 の dc_motors.py・config.py・wheel_publisher.py の写しが smabo-sim の firmware・config・robot.py。tests/test_firmware_parity.py が両方を読み込んで比べる。smabo-sim は実機と同じトピックと REST でサーバーとつながる](/images/design/sim_copies.drawio.svg)

### シミュレータの中身

![smabo-sim は、サーバーに WebSocket でつなぐ 2 つのかわりを持つ。smabo-esp32 のかわりは robot.py・firmware.py・エンジン（kinematic か mujoco）、smabo-app のかわりは phone/ の顔・声・カメラ・設定。エンジンはワールド（world.py）とモデル（models.py）を使う。HTTP は :80 の REST と :8090 の /view・/phone](/images/design/sim_parts.drawio.svg)

| 中身 | ファイル（`smabo_sim/` の下） | すること |
|---|---|---|
| ESP32 のかわり | `robot.py`・`firmware.py`・`random_motion.py`・`robot_info.py`・`link.py` | smabo-esp32 と同じ接続・トピック・モード・REST。走行の制御とサーボの動きは ESP32 の写し。時刻だけは、ESP32 と違ってホストの時計を使う |
| スマホのかわり | `phone/` | 顔（表情・視線・まばたき・吹き出し）、`/imu/data`・`/gps/fix`、カメラの写真と WebRTC の映像、読み上げ、話しかける（打った文字・合成した声・マイク・WAV）、スマホの `/config` |
| エンジン | `engines/` | 車輪・エンコーダ・LiDAR・サーボで、実際に何が起きるか。下の表 |
| ワールド | `world.py`・`worlds/room.yaml` | 部屋の形と、画像処理の的。下に説明 |
| モデル | `models.py` | ロードマップの段階ごとのロボット（phone・base・hand・neck・mobile・encmobile・arm・nav）。選ぶと、その段階にある部品のモードとサーボだけをオンにする |
| HTTP | `http_api.py`・`view.py` | REST（`:80`）は ESP32 と同じものだけ。シミュレータだけのものは `:8090` に分け、3D の表示 `/view`（モデルの切り替え・的を動かす）と、まねたスマホ `/phone`（画面・カメラ・`POST /phone/speech` で話しかける） |
| 地図の書き出し | `__main__.py`・`world.py` | `smabo-sim export-map <ワールド> -o <名前>` で、ワールドから Nav2 の地図を作る |
| 画像処理の的 | `scripts/make_vision_targets.py` | ArUco・QR コード・顔の画像を作る |

エンジンは 2 つあり、ファームウェアの層（何をするように言われたか）はそのままで、何が起きるかだけを替えます。

| | kinematic（既定。速い） | mujoco（物理。追加のライブラリが要る） |
|---|---|---|
| 車輪 | 目標の速さに一次遅れ（`sim.motor_time_constant`）で近づく | 止まっているときがいちばん強く、全速で 0 になる DC モーターのトルクで回す。タイヤと床の摩擦で進むので、すべる |
| 壁 | 壁に入る動きはしない。車輪は回り続けるので、オドメトリがずれる | 接触で止まる。車輪がすべっても、エンコーダは数え続ける |
| エンコーダ | 車輪の進みに、掛け算のノイズ（`sim.encoder_noise`） | 車輪の関節の実際の回転に、同じノイズ |
| LiDAR | `laser` の位置からワールドに光線を当てる。ノイズ（`sim.lidar_noise`）。当たらなければ 0 | 360 本の光線を `laser` の面で当てる。車体が傾けば、面も傾く |
| サーボ | 指令の角度にそのままいる。何にもぶつからない | トルクの上限（SG90）がある位置サーボ。棚や床で止まる。`/joint_states` は ESP32 と同じく指令の角度 |
| スマホ | なし | 前の持ち手のスマホの画面に顔を出し、前のカメラと IMU を作る |

ワールドは YAML で、`map` の座標（m・度）で形を並べます。形は `room`（4 つの壁）・`box`・`wall`・`cylinder` で、LiDAR は水平な 1 つの面しか見ないので、使うのは形の輪郭だけです。
MuJoCo では、形ごとの高さ（`height`）も使います。`targets` は画像処理の的（柱に貼った ArUco・QR コード・顔の画像と、色の付いた球や箱）で、障害物にはならず、横に揺らして追従を試せます。

## smabo-protocol

トピック表（[トピックとメッセージ](/architecture/design/topics/#一次情報)）の一次情報 `protocol.json`、型の中身を書く `messages.json` と、各リポジトリ向けの写しを作る
`gen.py` を持ちます。トピックを足すときは `protocol.json`（新しい型なら `messages.json` も）を直して `gen.py` を実行し、
生成された写しを各リポジトリに入れます。

![protocol.json と messages.json から、gen.py が smabo-ros・smabo-sim・smabo-esp32・smabo-web・smabo-app の写しを作る。写しが古ければ、各リポジトリの CI が失敗する](/images/design/protocol_gen.drawio.svg)

## ほかの部品

- smabo-esp32: [ESP32 の構成](/architecture/design/esp32/)
- smabo-ros: [smabo-ros](/architecture/design/smabo-ros/)
- smabo-extension-template: [外部のプログラムの作り方](/architecture/design/external-programs/#テンプレート)
