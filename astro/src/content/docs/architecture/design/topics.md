---
title: "トピック一覧"
description: "サーバーを通るデータの名前と、送る側・受け取る側の一覧です。"
---

<div class="points">

**要点**

- トピックは全部で 46 個。用途ごとに 8 つに分けた。
- 型と細かい決まりは、各表の下の「型とくわしい説明」を開くと見られる。
- 中身の例は[メッセージの形](/architecture/design/messages/)にある。

</div>

## 表の見方

| 名前 | 意味 |
|---|---|
| web | smabo-web（ブラウザ） |
| app | smabo-app の顔・センサー・画像処理 |
| esp32 | ESP32 などの機器 |
| ext | サーバーにつなぐ外部のプログラム（例: smabo-ros） |
| server | サーバー自身 |

> 「ext（写し）」は、web や app が送った指令の写しが、外部のプログラムに `/observed/<送り手><トピック>`（例: `/observed/web/cmd_vel`）として届くものです（見るだけ）。

## 走行と関節

走らせる・腕や首を動かす指令と、その結果の値です。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| `/cmd_vel` | 走行指令（速度と角速度） | web, app, ext | esp32, ext（写し /observed/…） |
| `/wheel_vels` | 左右の車輪の速度 | esp32 | web, server, ext |
| `/odom` | 車輪の速度から積分した自己位置 | server | web, server, ext |
| `/joint_trajectory` | サーボの軌道 | web, app, ext | esp32, ext（写し /observed/…） |
| `/joint_states` | サーボの角度 | esp32 | app, server, ext |

<details>
<summary>型とくわしい説明</summary>

| トピック | 型 | 説明 |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | 走行指令（速度と角速度） |
| `/wheel_vels` | `smabo_interfaces/msg/WheelVels` | 左右の車輪の速度。サーバーが /odom に積分し、web にもそのまま送る（車輪ごとの回転の確認用） |
| `/odom` | `nav_msgs/msg/Odometry` | 車輪の速度から積分した自己位置。走らせる機器が自分で計算した位置を /esp32/odom として送れば、サーバーは計算せずに、それを配る |
| `/joint_trajectory` | `trajectory_msgs/msg/JointTrajectory` | サーボの軌道 |
| `/joint_states` | `sensor_msgs/msg/JointState` | サーボの角度 |

</details>

## ロボットの情報

何が動かせて、どこにセンサーがあるかを知らせます。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| `/mobile_robot_info` | 走行の情報（今走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径・車体の大きさ） | server | web, server, ext |
| `/joint_info` | 関節の一覧と、わかるときはアームの形 | server | web, app, server, ext |
| `/sensor_info` | 距離を測るセンサーの取り付け位置 | server | web, server, ext |

<details>
<summary>型とくわしい説明</summary>

| トピック | 型 | 説明 |
|---|---|---|
| `/mobile_robot_info` | `smabo_interfaces/msg/MobileRobotInfo` | 走行の情報（今走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径・車体の大きさ）。走らせる側（LLM のツール・オドメトリの計算・smabo-web・smabo-ros）は、ESP32 の設定ではなくこれを読む。front・back・left・right は障害物の手前で止まるために使う（なければ smabo の大きさ）。サーバーが ESP32 の /config から作り、変わったときと、相手がつながったときに送る。走らせる機器が自分の情報を /esp32/mobile_robot_info として送れば、そちらを使う |
| `/joint_info` | `smabo_interfaces/msg/JointInfo` | 関節の一覧と、わかるときはアームの形。関節を動かす側（LLM のツール・smabo-web・smabo-ros など）は、ESP32 の設定ではなくこれを読む。arms があると、サーバーが手先の位置を計算し、LLM が手先を動かせる。サーバーが ESP32 の /config から作り、変わったときと、相手がつながったときに送る。関節を動かす機器が自分の一覧を /esp32/joint_info として送れば、そちらを使う |
| `/sensor_info` | `smabo_interfaces/msg/SensorInfo` | 距離を測るセンサーの取り付け位置。サーバーが ESP32 の /config の sensors と lidar から作り、変わったときと、相手がつながったときに送る。センサーを持つ機器が自分の一覧を /esp32/sensor_info として送れば、そちらを使う |

</details>

## センサー

距離・傾き・位置の測定値です。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| `/scan` | LiDAR の距離 | esp32 | web, server, ext |
| `/range` | 距離センサー 1 つの値 | esp32 | web, server, ext |
| `/imu/data` | スマホの IMU | app | web, ext |
| `/gps/fix` | スマホの GPS | app | web, ext |

<details>
<summary>型とくわしい説明</summary>

| トピック | 型 | 説明 |
|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | LiDAR の距離。反射のない方向は null（ROS 2 では +Inf）。サーバーは web にもそのまま送る（Sensors タブの点群表示用）。サーバーは障害物の手前で止まるためにも使う |
| `/range` | `sensor_msgs/msg/Range` | 距離センサー 1 つの値。header.frame_id はセンサーの名前（/sensor_info の name）、range は m。null か max_range 以上は「何もない」、0 は「当たっている」（バンパーや、床がないことを知らせる段差センサーもこの形で送れる）。種類によらず、サーバーが障害物の手前で止まるために使う。1 秒に 5 回以上送る |
| `/imu/data` | `sensor_msgs/msg/Imu` | スマホの IMU |
| `/gps/fix` | `sensor_msgs/msg/NavSatFix` | スマホの GPS |

</details>

## 顔と声

表情・目線・読み上げ・音声認識です。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| `/robot_face/expression` | 表情の切り替え | web, ext | app, ext（写し /observed/…） |
| `/robot_face/expression/result` | /robot_face/expression の結果 | app | web, ext |
| `/robot_face/look_at` | 目で追う先 | web, ext | app, ext（写し /observed/…） |
| `/speech/say` | 読み上げ | web, ext | app, ext（写し /observed/…） |
| `/speech/say/result` | /speech/say の結果 | app | web, ext |
| `/speech/audio` | 録音した音声（WAV） | app | server, ext |
| `/speech_to_text` | 音声認識の結果 | app, ext | web, ext |

<details>
<summary>型とくわしい説明</summary>

| トピック | 型 | 説明 |
|---|---|---|
| `/robot_face/expression` | `smabo_interfaces/msg/ExpressionCommand` | 表情の切り替え。結果は /robot_face/expression/result に同じ id で返る |
| `/robot_face/expression/result` | `smabo_interfaces/msg/CommandResult` | /robot_face/expression の結果。status は succeeded・rejected（reason: unknown_name・empty） |
| `/robot_face/look_at` | `geometry_msgs/msg/PoseStamped` | 目で追う先 |
| `/speech/say` | `smabo_interfaces/msg/SayCommand` | 読み上げ。結果は /speech/say/result に同じ id で返る |
| `/speech/say/result` | `smabo_interfaces/msg/CommandResult` | /speech/say の結果。status は accepted（話し始めた）・succeeded（話し終えた）・aborted（別の発話で止まった。reason: preempted）・rejected（話さなかった。reason: tts_off・repeated・empty） |
| `/speech/audio` | `smabo_interfaces/msg/SpeechAudio` | 録音した音声（WAV）。スマホで「音声データを外部に送る」を選んだとき、または音声認識をする場所に「機能拡張に送る」を選んだとき。id が付いているものは音声認識の依頼で、外部のプログラムは文字にして同じ id で /speech_to_text に返す |
| `/speech_to_text` | `smabo_interfaces/msg/SpeechText` | 音声認識の結果。LLM のオン・オフに関係なく流れる。LLM がオンなら、サーバーが同じ文字を LLM の会話ホストにも渡す（/llm/prompt に送り直すと 2 回答える）。id が空なら知らせるだけ（スマホの OS の認識など）。/speech/audio の id を付けたものは音声認識の依頼への返事で、60 秒以内の 1 回だけ受け取る。失敗したら error に理由を入れる |

</details>

## カメラと画像処理

画像処理の設定と結果、写真、映像をつなぐためのやりとりです。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| `/vision/config` | 画像処理の設定（JSON） | web, app | web, app, server, ext |
| `/vision/detections` | 画像処理の検出結果 | app | web, ext |
| `/vision/markers` | カメラに写っている AR マーカー番号・QR の内容 | app | web, ext |
| `/camera/snapshot` | スマホのカメラの写真を 1 枚求める | server | app |
| `/camera/snapshot/result` | /camera/snapshot の結果 | app | server |
| `/webrtc/preview` | プレビュー映像の開始・停止（web → カメラの送り手） | web | app, server |
| `/webrtc/preview/offer` | WebRTC のシグナリング（カメラの送り手 = app → web） | app | web |
| `/webrtc/preview/answer` | WebRTC のシグナリング（web → カメラの送り手） | web | app, server |
| `/webrtc/preview/ice_candidate` | WebRTC のシグナリング（web → カメラの送り手） | web | app, server |
| `/webrtc/offer` | WebRTC のシグナリング（app → 外部のプログラム） | app | server, ext |
| `/webrtc/answer` | WebRTC のシグナリング（外部のプログラム → app） | server, ext | app |
| `/webrtc/ice_candidate` | WebRTC のシグナリング（app → 外部のプログラム） | app | server, ext |

<details>
<summary>型とくわしい説明</summary>

| トピック | 型 | 説明 |
|---|---|---|
| `/vision/config` | `std_msgs/msg/String` | 画像処理の設定（JSON） |
| `/vision/detections` | `vision_msgs/msg/Detection2DArray` | 画像処理の検出結果 |
| `/vision/markers` | `smabo_interfaces/msg/Markers` | カメラに写っている AR マーカー番号・QR の内容 |
| `/camera/snapshot` | `smabo_interfaces/msg/CameraSnapshot` | スマホのカメラの写真を 1 枚求める。サーバーの LLM のツール look が使う。結果は /camera/snapshot/result に同じ id で返る |
| `/camera/snapshot/result` | `smabo_interfaces/msg/CameraSnapshotResult` | /camera/snapshot の結果。status は succeeded（data は長い辺が 768 px までの JPEG）・rejected（reason: camera_off）・aborted。サーバーが受け取り、web にも外部のプログラムにも渡さない |
| `/webrtc/preview` | `smabo_interfaces/msg/CameraPreview` | プレビュー映像の開始・停止（web → カメラの送り手） |
| `/webrtc/preview/offer` | `smabo_interfaces/msg/SessionDescription` | WebRTC のシグナリング（カメラの送り手 = app → web） |
| `/webrtc/preview/answer` | `smabo_interfaces/msg/SessionDescription` | WebRTC のシグナリング（web → カメラの送り手） |
| `/webrtc/preview/ice_candidate` | `smabo_interfaces/msg/IceCandidate` | WebRTC のシグナリング（web → カメラの送り手） |
| `/webrtc/offer` | `smabo_interfaces/msg/SessionDescription` | WebRTC のシグナリング（app → 外部のプログラム） |
| `/webrtc/answer` | `smabo_interfaces/msg/SessionDescription` | WebRTC のシグナリング（外部のプログラム → app） |
| `/webrtc/ice_candidate` | `smabo_interfaces/msg/IceCandidate` | WebRTC のシグナリング（app → 外部のプログラム） |

</details>

## LLM とツール

文字での会話と、外部のプログラムのツールです。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| `/llm/prompt` | LLM の会話ホストに、声を通さずに文字で話しかける | ext | server |
| `/llm/response` | 会話ホストの答え | server | web, ext |
| `/tools/list` | 外部のプログラムが LLM 用のツールを登録する | ext | server |
| `/tools/status` | /tools/list の結果 | server | ext |
| `/tools/call` | 登録したツールの呼び出し | server | ext |
| `/tools/result` | /tools/call の結果 | ext | server |
| `/tools/cancel` | 実行中のツールをやめてほしい | server | ext |

<details>
<summary>型とくわしい説明</summary>

| トピック | 型 | 説明 |
|---|---|---|
| `/llm/prompt` | `smabo_interfaces/msg/LlmPrompt` | LLM の会話ホストに、声を通さずに文字で話しかける。返事は /llm/response に同じ id で返る。同じプログラムからの同じ id は、返事をしてから 60 秒後まで処理しない（返事が済んでいれば同じ返事をもう一度送る）。もう一度頼むときは新しい id にする（失敗の返事も同じ扱い。id は重ならない文字列（UUID など）にする）。id がなければ毎回処理する。声で話すかは会話ホストの設定どおり（話す） |
| `/llm/response` | `smabo_interfaces/msg/LlmResponse` | 会話ホストの答え。1 回の話しかけごとに 1 つ。id は /llm/prompt のもので、頼んだプログラムにだけ付けて送る（声のときはサーバーが付け、全員に送る）。text は返事の文（ツールを使ったあとの文も含めてつなげたもの） |
| `/tools/list` | `smabo_interfaces/msg/ToolList` | 外部のプログラムが LLM 用のツールを登録する。送るたびに、そのプログラムのツールの一覧を置き換える（空で全部消す）。切れると消える。moves が true のツール（省いたときも true）は体を動かすツールとして扱い、サーバーの設定で体を動かすことを許したときだけ使える。1 度に 1 つだけ動き、止めるときは /tools/cancel が届く。結果は /tools/status |
| `/tools/status` | `smabo_interfaces/msg/ToolListStatus` | /tools/list の結果。reason は invalid（書き方が違う）・duplicate（同じ名前がもうある） |
| `/tools/call` | `smabo_interfaces/msg/ToolCall` | 登録したツールの呼び出し。同じ id で /tools/result に返す |
| `/tools/result` | `smabo_interfaces/msg/ToolResult` | /tools/call の結果。content は LLM に返す文 |
| `/tools/cancel` | `smabo_interfaces/msg/ToolCancel` | 実行中のツールをやめてほしい。受け取ったら、体を動かしているものをすぐに止める。サーバーはもう結果を待っていない |

</details>

## 設定

設定の写しと、設定 API の場所です。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| `/config` | ESP32 の設定の写し（Wi-Fi を除く JSON） | esp32 | web, app, server, ext |
| `/config_url` | ESP32 の設定 REST API の場所（http://ip:port） | esp32 | web |
| `/phone/config` | スマホの設定の全体（JSON） | app | web, ext |
| `/phone/config_url` | スマホの設定 REST API の場所 | app | web |

<details>
<summary>型とくわしい説明</summary>

| トピック | 型 | 説明 |
|---|---|---|
| `/config` | `std_msgs/msg/String` | ESP32 の設定の写し（Wi-Fi を除く JSON）。変わったとき。web は REST で読み直す。項目はファームウェアやロボットで変わるので、型は付けていない |
| `/config_url` | `std_msgs/msg/String` | ESP32 の設定 REST API の場所（http://ip:port）。5 秒ごと |
| `/phone/config` | `std_msgs/msg/String` | スマホの設定の全体（JSON）。変わったとき |
| `/phone/config_url` | `std_msgs/msg/String` | スマホの設定 REST API の場所。5 秒ごと |

</details>

## 接続

つながったときの確認と、往復の確認です。

| トピック | 内容 | 送る | 受け取る |
|---|---|---|---|
| `/hello` | クライアントのプロトコル番号と版 | web, app, esp32, ext | server |
| `/server/info` | サーバー（smabo-app）のプロトコル番号と版、つながっている外部のプログラムの有無と一覧 | server | web, app, esp32, ext |
| `/ping` | WebSocket の往復確認（web → ESP32） | web | esp32 |
| `/pong` | /ping の応答（ESP32 → web） | esp32 | web |

<details>
<summary>型とくわしい説明</summary>

| トピック | 型 | 説明 |
|---|---|---|
| `/hello` | `smabo_interfaces/msg/Hello` | クライアントのプロトコル番号と版。接続のたびに 1 回。1 つの外部のプログラムが /ext と /esp32 の 2 つの接続を使うときは、両方に同じ program（重ならない文字列）を付ける。すると、機器として送ったデータは、自分の /ext の接続には戻らない |
| `/server/info` | `smabo_interfaces/msg/ServerInfo` | サーバー（smabo-app）のプロトコル番号と版、つながっている外部のプログラムの有無と一覧。接続時と /hello の後、外部のプログラムがつながった・切れたとき |
| `/ping` | `std_msgs/msg/String` | WebSocket の往復確認（web → ESP32） |
| `/pong` | `std_msgs/msg/String` | /ping の応答（ESP32 → web） |

</details>

## 一次情報

トピック・型・送り手・受け手は **smabo-protocol の `protocol.json`** が一次情報です（プロトコル 4）。型の中身（項目と説明）は `messages.json` にあります。
`gen.py` が各リポジトリ向けの写し（smabo-sim・smabo-esp32・smabo-ros は Python、smabo-web は TypeScript、smabo-app は Dart）を生成し、
各リポジトリの CI が写しの古さを検出します。「server」はサーバー自身が作って送る、または受け取って使うトピックです。
「ext」はサーバーにつなぐ外部のプログラム（例: smabo-ros）で、つながっていないとき、ext だけが受け取るトピックは捨てられます。
