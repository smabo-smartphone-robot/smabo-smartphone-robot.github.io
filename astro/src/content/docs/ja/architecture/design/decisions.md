---
title: "設計の判断"
description: "smaboの作りで、いくつかの案の中からなぜその方式を選んだかの記録です。"
---

<div class="points">

**要旨**

- コンポーネントは全部スマホのサーバーにつなぎ、誰に届くかは受け取る側が決める。
- ロボットを動かす機器（今はマイコン）は変わりうるものとし、共通の処理はサーバーに置く。
- 安全に関わる上限と止める条件は、LLMではなく、サーバーとマイコンが持つ。
- 理由の記録がない実装は、最後の「理由の記録がないもの」に並べている。

</div>

このページは、smaboの作りで、案が2つ以上あった判断の記録です。
判断ごとに、決めたこと・ほかの案・選んだ理由・根拠を、同じ順番で書きます（参考： [Michael Nygard: Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)）。
根拠は、規格、複数の製品やロボットでの例、出典が1つだけの参考、独自の順に書きます。書き方は[この設計書の作り方](/ja/architecture/design/about-this-doc/#根拠の書き方)にあります。
しくみの詳しい説明は、各判断の「詳しく」のページにあります。

## つなぎ方

### コンポーネントは全部スマホのサーバーにつなぐ

この判断の中身は、次のとおりです。

- **決めたこと**: スマホのアプリ（smabo-app）の中でサーバーを動かし、マイコン・ブラウザー・外部のプログラムは全部そこにつなぐ。
- **ほかの案**: コンポーネントどうしが直接つなぐ。PCでサーバーを動かす。
- **理由**:
  - PCがなくても、スマホとマイコンだけで動く。
  - どのコンポーネントも、スマホのアドレスだけを知っていればよい。
- **根拠**:
  - 例：スマホを頭脳にするロボットは、OpenBotやRomoなどがある（[IEEE Spectrum](https://spectrum.ieee.org/intel-openbot-robots-smartphones)）。
  - 規格：全員が1つの中継役につなぐ形は、MQTTのブローカー（[ISO/IEC 20922](https://www.iso.org/standard/69466.html)）と同じ。
  - 独自：中継役のサーバーを、スマホのアプリの中で動かすこと。
- **詳しく**: [通信のしくみ](/ja/architecture/design/communication/)。

@fig-d31に、選んだ形とほかの案を比べて示します。

![選んだ形では、マイコン・ブラウザー・外部のプログラム（任意）がsmabo-app（スマホ）のサーバーにつなぐ。コンポーネントどうしが直接つなぐ案では、スマホ・マイコン・ブラウザーがおたがいにつなぐので、相手のアドレスを全部知る必要がある。PCがサーバーの案では、スマホ・マイコン・ブラウザーがPCにつなぐので、PCがないと動かない](/images/design/connect-options.drawio.svg)

: つなぎ方の3つの案 {#fig-d31}

### 誰に届くかは、受け取る側が決める

この判断の中身は、次のとおりです。

- **決めたこと**: サーバーは、届いたトピックを、`subscribe` で申し込んだ全員に配る。コンポーネントの役割・パス・名前の前に付ける印で振り分けない。
- **ほかの案**: サーバーが宛先を決める（役割や印で振り分ける）。つなぎ先ごとに、送ってよいトピック・受け取ってよいトピックを設定する（ACL）。
- **理由**:
  - つなぎ先ごとの設定は、わかりにくかった。
  - MQTTのブローカーやrosbridgeと同じ形で、よく使われている。
  - 新しいプログラムをつなぐときに、smabo-appの設定とビルドのし直しは要らない。
- **根拠**: 規格：申し込んだ全員に配る出版・購読の形は、MQTT（[ISO/IEC 20922](https://www.iso.org/standard/69466.html)）やDDS（[OMG DDS](https://www.omg.org/spec/DDS/)）と同じ。
- **詳しく**: [振り分けと操作権](/ja/architecture/design/routing/)。

### プログラムの間に優先順位を付けない

この判断の中身は、次のとおりです。

- **決めたこと**: 同時に指令を送ると、両方が機器に届く。同時に操縦できるのを1つにする「操作権」は、ブラウザーどうしにだけ残す。
- **ほかの案**: サーバーが、プログラムごとの優先順位で指令を選ぶ。
- **理由**:
  - 使う人が気をつける形にした。TurtleBot3も、同じように使う人に任せている（参考）。
  - ブラウザーどうしは、2つのジョイスティックが互いの指令を打ち消し合うのを防ぐために、操作権を残した。
- **根拠**: 参考：TurtleBot3は、ナビゲーションの前にキーボードの操作を止めるよう案内している（[TurtleBot3 e-Manual](https://emanual.robotis.com/docs/en/platform/turtlebot3/navigation/)）。同じ形のほかのロボットは見つからず、出典は1つだけ。優先順位を付けるロボットもある。
- **詳しく**: [操作権](/ja/architecture/design/routing/#操作権同時に操縦できるのは1つのブラウザーだけ)。

### 設定は各機器のREST APIで、サーバーが中継する

この判断の中身は、次のとおりです。

- **決めたこと**: 設定は各機器が持ち、ブラウザーはサーバーの `/devices/<名前>/…` に送る。サーバーが、その名前の機器へ転送する。
- **ほかの案**: ブラウザーが、各機器のアドレスに直接送る。
- **理由**:
  - ブラウザーは、スマホのアドレスだけを知っていればよい。
  - 機器のアドレスは、サーバーがWebSocketの相手として知っている。
- **根拠**:
  - 規格：機器の設定をHTTPで読み書きする形は、ネットワーク機器の設定の規格RESTCONF（[RFC 8040](https://www.rfc-editor.org/rfc/rfc8040)）と同じ。
  - 独自：サーバーが、名前で機器を選んで中継すること。
- **詳しく**: [設定の中継](/ja/architecture/design/config-relay/)。

## ロボットの機器

### 機器が、自分で動かせるものを知らせる

この判断の中身は、次のとおりです。

- **決めたこと**: 機器は `/mobile_robot_info`・`/joint_info`・`/sensor_info` で自分の作りを知らせ、動かす側はそれを読む。
- **ほかの案**: 動かす側が、マイコンの設定を直接読む。
- **理由**:
  - 下側（マイコン）は変わる可能性があるので、上側で共通にする。
  - マイコン以外の機器も、同じ情報を送れば、ロボットを動かす機器になれる。
- **根拠**:
  - 規格：機器が自分の作りを記述して相手に渡す形は、UPnPの機器の記述（[ISO/IEC 29341](https://www.iso.org/standard/57195.html)）と同じ。
  - 独自：`/joint_info`・`/mobile_robot_info`・`/sensor_info` の中身。
- **詳しく**: [関節・走行・センサー](/ja/architecture/design/robot-info/)。

### 走った量は機器で計算し、障害物の判断はサーバーで行う

この判断の中身は、次のとおりです。

- **決めたこと**: オドメトリーは、エンコーダーを読む機器（smabo-mcu）が積分して `/odom` を送る。サーバーは計算しない。障害物の手前で止める判断はサーバーが行い、センサーの種類を見ない。
- **ほかの案**: オドメトリーもサーバーで計算する（2026-12-23まではこの形）。センサーの種類ごとに処理を書く。
- **理由**:
  - 機器とサーバーの間はWi-Fiで、切れてつなぎ直す間の車輪のデータは届かない。機器で積分すれば、つなぎ直したあとも位置が続く。
  - 左右2輪でない台車も機器が積分するので、計算の場所が1つになる。
  - 使う人が、`/range` を送るだけで、センサーを足せる。
- **根拠**:
  - 例：マイコンのファームウェアでオドメトリーを計算して送り、IMUとの融合はPCのrobot_localizationで行う形は、linorobot2（[説明](https://linorobot.github.io/linorobot2/odometry)）と同じ。
  - 例：車輪の値からPCの側で計算する形（ros2_controlの `diff_drive_controller`、[説明](https://control.ros.org/jazzy/doc/ros2_controllers/diff_drive_controller/doc/userdoc.html)）は、PCと車輪の間がUSBなどの途切れない線のときの形。
  - 独自：障害物の判断で、センサーの種類を見ないこと。
- **詳しく**: [走った量の計算](/ja/architecture/design/algorithms/#走った量の計算オドメトリー)・[距離センサーと障害物](/ja/architecture/design/robot-info/#距離センサーと障害物range-sensor_info)。

## メッセージ

### 型はROS 2の標準型にする

この判断の中身は、次のとおりです。

- **決めたこと**: トピックの名前と型は、ROS 2でよく使われるもの（`/cmd_vel`・`sensor_msgs/Imu` など）に合わせる。`std_msgs/String` にJSONを入れるのは、機器ごとに項目が違う設定と、往復の確認だけにする。
- **ほかの案**: smabo独自の名前と、`std_msgs/String` の中のJSON。
- **理由**:
  - よく使われている形に合わせる。
  - ROS 2の道具やプログラムと、そのまま話せる。
- **根拠**: 規格：ROS 2の標準メッセージ型（[common_interfaces](https://github.com/ros2/common_interfaces)）、単位と座標の[REP-103](https://www.ros.org/reps/rep-0103.html)、座標系の名前の[REP-105](https://www.ros.org/reps/rep-0105.html)。
- **詳しく**: [トピックとメッセージ](/ja/architecture/design/topics/)・[規格との関係](/ja/architecture/design/standards/)。

### 結果の返る指令にはidを付ける

この判断の中身は、次のとおりです。

- **決めたこと**: 発話と表情の指令にidを付け、受け手は同じidで結果を返す。状態の名前はROS 2のアクションに合わせる。
- **ほかの案**: idを付けない。idのほかに、同じ指令を何度受け付けるかの印を付ける。
- **理由**:
  - 送った指令と結果を、取り違えずに対応させられる。
  - 何度受け付けるかの印は付けず、idだけにした。
- **根拠**:
  - 規格：要求と返事をidで対応させる形は、[JSON-RPC 2.0](https://www.jsonrpc.org/specification) と同じ。
  - 例：状態の名前は、ROS 2のアクションの[GoalStatus](https://github.com/ros2/rcl_interfaces/blob/rolling/action_msgs/msg/GoalStatus.msg)。
- **詳しく**: [結果の返る指令](/ja/architecture/design/routing/#結果の返る指令)。

### カメラの映像だけは、サーバーを通さない

この判断の中身は、次のとおりです。

- **決めたこと**: 映像はWebRTCでスマホから直接送る。サーバーを通るのは、つなぐための小さなメッセージだけ。
- **ほかの案**: 映像を `/camera/image/compressed`（base64のJSON）としてサーバーに通す。
- **理由**: base64のJSONで送ると、遅れが大きくなる。
- **根拠**:
  - 規格：[WebRTC（W3C）](https://www.w3.org/TR/webrtc/)。
  - 規格：base64は3バイトを4文字にするので、大きさが約4/3倍になる（[RFC 4648](https://www.rfc-editor.org/rfc/rfc4648)）。
- **詳しく**: [カメラ映像](/ja/architecture/design/topics/#カメラの映像webrtc)。

### データベースを使わない

この判断の中身は、次のとおりです。

- **決めたこと**: 設定は、各機器のファイルと、アプリの設定に保存する。
- **ほかの案**: サーバーにデータベースを置く。
- **理由**: 保存するのは小さな設定だけで、機器ごとに持てば足りる。
- **根拠**: 独自。規格や多くの例をもとにした判断ではない。
- **詳しく**: [技術選定](/ja/architecture/design/tech-choices/)。

## 声とLLM

### 音声認識の場所を選べ、結果は文字で渡す

この判断の中身は、次のとおりです。

- **決めたこと**: 音声認識は、スマホ（既定）・外部サービス・機能拡張から選ぶ。どれで認識しても、結果は文字で `/speech_to_text` に流す。声を通さずに文字で話しかける口（`/llm/prompt`）も別に持つ。
- **ほかの案**: 録音をそのままLLMに送る。
- **理由**:
  - スマホで認識すれば、お金がかからない。
  - 文字にしておけば、LLMもほかのプログラムも同じ形で使える。
- **根拠**: 例：音声認識・会話・読み上げを分け、その間を文字で渡す形は、次と同じ。Home AssistantのAssist（[説明](https://developers.home-assistant.io/docs/voice/pipelines/)）・Rhasspy（[説明](https://github.com/rhasspy/rhasspy3)）・OpenAIの音声エージェントのchained（[説明](https://developers.openai.com/api/docs/guides/voice-agents)）。
- **詳しく**: [音声](/ja/architecture/design/speech/)。

### 会話ホストとツールの層を分け、上限はサーバーとマイコンが持つ

この判断の中身は、次のとおりです。

- **決めたこと**: LLMが決めるのは「何をするか」だけ。ツールの確かめ・速さの上限・止める条件は、サーバーとマイコンが持つ。外のアプリ向けのMCPサーバーは、ツールの層の手前の薄い口にする。体を動かすツールは、既定で使えない。
- **ほかの案**: LLMが、関節の角度や速さを直接決める。
- **理由**:
  - LLMの答えが外れても、決まった範囲の外には動かない。
  - スマホの中の会話でも、外のアプリ（MCP）からでも、同じ確かめが効く。
- **根拠**: 手引き：OWASPは、操作してよいかの判断をLLMに任せないよう勧めている。判断は、その先のシステムで行う（[OWASP Top 10 for LLM: LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)）。
- **詳しく**: [LLM と MCP](/ja/architecture/design/llm/)。

## 外部のプログラム

### smabo-rosは、外部のプログラムの1つの例として扱う

この判断の中身は、次のとおりです。

- **決めたこと**: smabo-ros専用の口や決まりは作らない。smabo-rosも、自作のプログラムと同じ方法でつなぐ。
- **ほかの案**: smabo-rosを、smaboの一部として組み込む。
- **理由**: ナビゲーションや動作計画を、smabo-rosで行うとは限らない。
- **根拠**: 独自。
- **詳しく**: [外部のプログラムの作り方](/ja/architecture/design/external-programs/)。

## 理由の記録がないもの

今の実装のうち、なぜそれを選んだかの記録がないものです。
理由が決まったら、載っているページに書き、ここからは消します。
表の「根拠」には、同じ選択をしている規格や、複数の製品での例を書きます。出典が1つだけなら「参考」、なければ「独自」と書きます。

### 技術

@tbl-f15に、理由の記録がない技術をまとめます。

| もの | 今の選択 | 載っているページ | 根拠 |
|---|---|---|---|
| 操作の画面の作り | React・TypeScript・Vite。状態は `zustand`（後で考える） | [技術選定](/ja/architecture/design/tech-choices/)・[コーディング規約](/ja/architecture/design/coding/) | 独自 |
| SLAM | Cartographer（slam_toolboxの設定も読める） | [smabo-ros](/ja/architecture/design/smabo-ros/) | 独自 |
| シミュレーター | Python、任意でMuJoCo（後で考える） | [smabo-sim](/ja/architecture/design/sim/) | 独自 |
| 設定の読み書き | トピックではなく、各機器のREST API（確実に届くことを考えたが強い理由ではなく、見直し中。WebSocketにすることもある） | [設定の中継](/ja/architecture/design/config-relay/) | 規格：機器の設定をHTTPで読み書きする形は、RESTCONF（[RFC 8040](https://www.rfc-editor.org/rfc/rfc8040)）と同じ |
| 設定の保存の形 | マイコンは `config.json`、スマホはアプリの設定 | [マイコンの設定](/ja/architecture/design/mcu-config/) | 独自 |

: 理由の記録がない技術 {#tbl-f15}

### 部品

@tbl-k25に、理由の記録がない部品をまとめます。

| もの | 今の選択 | 載っているページ | 根拠 |
|---|---|---|---|
| マイコン | マイコン | [マイコンの部品と配線](/ja/architecture/design/mcu-hardware/) | 例：マイコンは、マイコン向けのROS 2の[micro-ROS](https://micro.ros.org/docs/overview/hardware/)が公式に対応し、移動ロボットの[linorobot2](https://github.com/linorobot/linorobot2_hardware)も使える |
| サーボの駆動 | PCA9685 | 同上 | 独自 |
| DCモーターの駆動 | TB6612FNG | 同上 | 独自 |
| LiDAR | LD06・LD19 | 同上 | 独自 |
| サーボ | SG90など | [smabo-sim](/ja/architecture/design/sim/) | 独自 |

: 理由の記録がない部品 {#tbl-k25}

### 決まった値

@tbl-g74に、理由の記録がない決まった値をまとめます。

| もの | 今の値 | 載っているページ | 根拠 |
|---|---|---|---|
| マイコンの指令のタイムアウト（指令が来ないと止まるまで） | 0.5秒（`dc.cmd_timeout`） | [マイコンの設定](/ja/architecture/design/mcu-config/) | 参考：ros2_controlの `diff_drive_controller` も、指令が0.5秒来なければ古いとみなす（`cmd_vel_timeout` の既定値。[説明](https://control.ros.org/jazzy/doc/ros2_controllers/diff_drive_controller/doc/userdoc.html)）。出典は1つだけ |
| LLMの呼びすぎの防止 | 1分に10回、順番待ち3つ、ツールの往復5回（`max_steps`） | [LLMとMCP](/ja/architecture/design/llm/) | 独自 |
| LLMに渡す写真の大きさ | 長い辺768 px | [LLMとMCP](/ja/architecture/design/llm/) | 独自 |
| 同じidの話しかけを処理しない時間 | 返事から60秒 | [トピックとメッセージ](/ja/architecture/design/topics/#llmprompt) | 独自 |
| 録音の形 | 16kHzモノラル、無音1.5秒で止める | [音声](/ja/architecture/design/speech/) | 例：16kHz・モノラルは、Google（[Best practices](https://docs.cloud.google.com/speech-to-text/docs/best-practices)）・Microsoft Azure（[音声の形](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-use-audio-input-streams)）の音声認識が勧める形、Whisper（[audio.py](https://github.com/openai/whisper/blob/main/whisper/audio.py)）が使う形と同じ。無音1.5秒は独自 |
| smabo-webのログに残す数 | 500件 | [画面仕様](/ja/architecture/design/screens/#w-08ログ) | 独自 |
| ポート番号 | スマホのサーバー9090、スマホの設定8081、マイコンの設定80、smabo-rosの操作画面9091 | [動かす場所の構成](/ja/architecture/design/deployment/) | 規格：80はHTTPの既定のポート（[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)）。9090は、合わせている仕様のrosbridgeの既定のポート（[rosbridge_suite](https://wiki.ros.org/rosbridge_suite/Tutorials/RunningRosbridge)）。8081・9091は独自 |
| ジョイスティックの効き方 | 中心の10 % は0、その外は2乗の曲線 | [smabo-web](/ja/architecture/design/web/#ジョイスティックの効き方) | 例：中心の動かない範囲は、XInput（[XINPUT_GAMEPAD](https://learn.microsoft.com/en-us/windows/win32/api/xinput/ns-xinput-xinput_gamepad)）・Unity（[Input System](https://docs.unity3d.com/Packages/com.unity.inputsystem@1.7/manual/Gamepad.html)）・ROS 2の `joy`（[joy](https://docs.ros.org/en/jazzy/p/joy/)）にもある。10 % と2乗の曲線は独自 |
| 画像処理の頻度の上限 | スマホでは10 fps | [画像処理](/ja/architecture/design/vision/) | 独自 |
| LLMの会話の履歴 | 直近10往復。5分話しかけがなければ消す | 設計書には記載なし（`smabo_server` の `llm_config.dart`） | 独自 |

: 理由の記録がない決まった値 {#tbl-g74}
