---
title: "LLMとMCP"
description: "LLMと会話し、LLMの判断でロボットを動かすしくみです。"
---

<div class="points">

**要旨**

- LLMが決めるのは「何をするか」だけ。速さの上限や止まる条件は、サーバーとマイコンが守る。
- 体を動かす・カメラを見る・位置を知るツールは、許可するまで使えない。
- 外のLLMアプリも、MCPで同じツールを使える。

</div>

## しくみ

LLMを使うための部品は、サーバー（`smabo_server` の `llm/`）にあります。スマホの中のサーバーでも、PCで `dart run smabo_server` したサーバーでも同じです。
LLMが決めるのは「何をするか」だけで、動かし方・速さの上限・止める条件は、サーバーとマイコンが持ちます（@fig-f41）。

![声と文字は会話ホスト（agent.dart）へ、外のAIアプリはMCPサーバー（mcp.dart）へ届く。どちらもツールの層（tools.dart）を通してsmabo-app・ロボットを動かす機器・外部のプログラムを使う。会話ホストはLLMのサービスとHTTPで話す](/images/design/llm-structure.drawio.svg)

: LLMとMCPのしくみ {#fig-f41}

@tbl-d21に、部品と役割をまとめます。

| 部品 | ファイル | 役割 |
|---|---|---|
| ツールの層 | `tools.dart`・`schema.dart` | すべてのツールの呼び出しが通る。ツールがあるか・引数が形に合うか・許可されているかを確かめて実行し、結果を返す |
| 体を動かすツール | `motion.dart` | 走行・旋回・サーボ・アームの手先・グリッパー |
| センサーを読むツール | `senses.dart` | 画像処理の結果・LiDARの距離・スマホの傾き・GPSの位置 |
| 会話ホスト | `agent.dart` | 話しかけられたことをLLMに渡し、LLMが選んだツールを実行し、返事を読み上げる |
| LLMの呼び出し | `llm_client.dart` | OpenAI互換とClaude（Messages API） |
| `/llm/prompt` の受け口 | `inbox.dart` | `id` を読み、同じ依頼を2回処理しない |
| 音声認識（LLMとは別） | `../speech_input.dart`・`stt.dart` | 音声認識をする場所の設定（`/speech/config`）、外部サービスのAPIの呼び出し、機能拡張への依頼の `id` |
| MCPサーバー | `mcp.dart` | `/mcp`（Streamable HTTP）。外のアプリに同じツールを見せる |
| ツールに許可すること（LLMとは別） | `permissions.dart` | `GET/POST /tools/config`。LLMとMCPサーバーの両方に効く |
| 設定とAPI | `llm_config.dart`・`llm_service.dart` | `GET/POST /llm/config`・`POST /llm/test`・`POST /llm/chat` |

: 部品と役割 {#tbl-d21}

## ツール

MCPサーバーは1つだけです。次のツールは、サーバーが自分で持ちます（@tbl-c58）。

| ツール | 内容 | 使えるとき |
|---|---|---|
| `say`・`set_expression` | 話す・表情を変える | smabo-appの接続中 |
| `get_status` | 接続・部品・サーボの角度・手先の位置・オドメトリー・カメラ・センサーの値・電池・部品の問題・停止中かを読む | いつでも |
| `get_distances` | まわりの8方向の距離と、距離センサーの値を読む | LiDARか距離センサーのデータが来ている |
| `get_posture` | スマホの傾きと、動かされているかを読む | IMUがオン |
| `look` | カメラで写真を撮る。カメラが2台以上なら、どれかを選ぶ | `allow_camera` を許可し、カメラがオン |
| `get_detections` | 画像処理の結果を読む | 同上で、画像処理もオン |
| `get_location` | GPSの位置を読む | `allow_location` を許可し、GPSの位置が来ている |
| `move`・`turn` | まっすぐ走る・その場で回る | `allow_motion` を許可し、走行の機能がオン。`turn` は、その場で回れる台車だけ |
| `move_sideways` | 向きを変えずに横へ動く | 同上で、`/mobile_robot_info` に `max_lateral` がある |
| `move_servo` | サーボを1つ動かす（位置で動かす関節だけ） | `allow_motion` を許可し、サーボの機能がオン |
| `spin_joint` | 速さで動かす関節を、決めた秒数（10秒まで）回して止める | 同上で、そうした関節がある |
| `move_arm`・`move_arm_to`・`set_gripper` | アームの手先を、今の位置から・ロボットから見た位置へ動かす。グリッパーを開閉する | 同上で、アームの形がわかる |
| `stop` | すぐに止める | 動かすツールが使えるとき |

: ツール {#tbl-c58}

`allow_motion`・`allow_camera`・`allow_location` は、どれも既定はオフです（[ツールに許可すること](#ツールに許可すること)）。会話ホストは返事をそのまま読み上げるので、LLMに `say` は見せません。
`/emergency_stop` で止めている間は、動かすツールを断ります。
引数などの詳細はsmabo-appのREADME「LLMとMCP」を参照してください。

> **部品の接続状態**: `get_status` は、LiDAR とエンコーダーの状態を、サーバーに届いているデータ（`/scan`・`/joint_states` の車輪）から判断します。
> そのため、`GET /status` のない機器でも使えます。サーボの基板は、`GET /status`があるときだけわかります。

## 会話の流れ

@fig-k23に、会話の流れを示します。

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app（顔・声）
    participant srv asサーバー（会話ホスト・ツールの層）
    participant llm as LLMのサービス
    participant dev as smabo-mcu

    app-&gt;&gt;srv: /speech_to_text「30センチ前に進んで」
    srv-&gt;&gt;llm: 会話の履歴とツールの一覧
    llm--&gt;&gt;srv: move(distance_m: 0.3)
    Note over srv: 許可・引数・ほかの操作を確かめる
    srv-&gt;&gt;dev: /cmd_vel（50 msごと、/odomで距離を測る）
    srv-&gt;&gt;dev: /cmd_vel（停止）
    srv-&gt;&gt;llm: ツールの結果
    llm--&gt;&gt;srv: 返事の文
    srv-&gt;&gt;app: /speech/say
    Note over srv: /llm/responseをsmabo-webと外部のプログラムへ
</pre>

: 会話の流れ {#fig-k23}

- **音声認識**はLLMとは別の部品で、スマホの設定で場所を選ぶ。どこで認識しても、LLMに渡すのは文字です（[音声](/ja/architecture/design/speech/#音声認識をする場所)）。
- **文字で話しかける**には、smabo-webのLLMタブ（`POST /llm/chat`）か、外部のプログラムの `/llm/prompt` を使う。声と同じ会話の続きになる。
- **呼びすぎの防止**: 答えるのは1分に10回まで、順番待ちは3つまで。1回の話しかけでツールを呼ぶ往復にも上限があります（`max_steps`、既定5）。
- **カメラの画像**は、LLMが `look` を呼んだとき（と、`photo` を付けて手先を動かしたとき）だけ撮る。長い辺を768 pxまで縮めて渡し、保存はしない。

## 体を動かすときの決まり

LLMが何を頼んでも、次の決まりはサーバーが守ります（@tbl-c94）。

| 項目 | 決まり |
|---|---|
| 走行・旋回 | 1回に1 m・360° まで。0.15 m/s・1.0 rad/sまで |
| サーボ | 60°/sと、関節の範囲まで |
| アームの手先 | 1回に前後・左右・上下それぞれ20 cmまで。10 cm/sまで。届かない所と、自分の体に入る動きは断る |
| 同時に動くツール | 1つだけ（外部のプログラムのツールも含む） |
| 距離と角度 | `/odom` で測る。測れない台車では時間から見積もり、結果にもそう書く |
| 途中で止まるとき | 「止まって」など（LLMを通さない）、ブラウザーからの操作、ほかのプログラムからの同じモーターへの指令、許可をオフにしたとき、機器との接続が切れたとき、車輪が回らないとき、時間切れ |
| LLMをオフにしたとき | LLM（会話ホスト）が始めた動きは止める。外のアプリがMCPサーバーから始めた動きは続ける。「止まって」は、LLMがオフでも効く |

: 体を動かすときの決まり {#tbl-c94}

障害物との関係は、ツールによって違います。

- `move` と `move_sideways` は、LiDARか距離センサーがあれば、進む向きの障害物の手前で止まります（[距離センサーと障害物](/ja/architecture/design/robot-info/#距離センサーと障害物range-sensor_info)）。よけて進むことはしません。
- `turn` は、体の角が通る円より3 cm外までに何かが見えると止まる。
- `move_arm`・`move_arm_to` は障害物を見ない。
- サーバー自体が止まったときは、マイコンの指令のタイムアウト（`dc.cmd_timeout`）が走行を止める。

## ツールに許可すること

体を動かす・カメラを見る・位置を知るの3つは、smabo-webのConfigタブの「LLM・MCPに許可すること」で選びます。サーバーは `GET/POST /tools/config`（`allow_motion`・`allow_camera`・`allow_location`）で受けます。
ツールの層で確かめるので、会話ホストのLLMにも、MCPサーバーを使う外のアプリにも同じように効きます。LLMのオン・オフとは別の設定です。

## 外部のプログラムのツール

外部のプログラムは、自分のツールを登録できます。ツールの定義（`smabo_interfaces/Tool`）の中身は、MCPのツールの定義と同じです（@fig-m71）。

<pre class="mermaid">
sequenceDiagram
    participant ext as外部のプログラム（例: smabo-ros）
    participant srv asサーバー（ツールの層）
    participant llm as LLM（会話ホスト・外のアプリ）

    ext-&gt;&gt;srv: /tools/list（id、ツールの定義の一覧）
    srv-&gt;&gt;ext: /tools/status（同じid、受け付けた名前・断った理由）
    llm-&gt;&gt;srv: ツールを呼ぶ
    srv-&gt;&gt;ext: /tools/call（id・name・args）
    alt終わった
        ext-&gt;&gt;srv: /tools/result（同じid）
        srv--&gt;&gt;llm: 結果
    else途中でやめる（停止・時間切れ・人の操作）
        srv-&gt;&gt;ext: /tools/cancel（id・reason）
        Note over ext: 動かしているものをすぐに止める
    end
    Note over ext,srv: 切断すると、そのプログラムのツールは消える
</pre>

: 外部のプログラムのツール {#fig-m71}

一覧の `id` は省けます。そのときは、結果の `id` も空です。

- `moves` が `true` のツール（書かなければ `true`）は、体を動かすツールとして扱い、`allow_motion` がオンの間だけ使える。
- 結果に画像（`image_mime`・`image_data`、base64で2 MBまで）を付けられる。サーバーは、`allow_camera` がオンのときだけLLMとMCPに渡し、オフなら捨てて結果にそう書く。
- 自分で作るときは、[テンプレート](/ja/architecture/design/external-programs/#例2-llmのツールを足す)を使える。
- smabo-rosは、Nav2・MoveIt2の動作中に次を登録する。`where_am_i`・`remember_place`・`go_to_place`・`go_to_position`・`move_arm_to_pose`。

## 設定とAPIキー

設定はsmabo-webのConfigタブの「LLM（会話とMCP）」で変え、サーバーが `GET/POST /llm/config` で受けます。

APIキーの扱いは次のとおりです。

- **保存**: スマホではAndroidのKeystore・iOSのKeychainで暗号化する。PCではファイルで、持ち主だけが読める権限にする。
- **読み出し**: キーそのものは返さず、設定済みかどうかと末尾4文字だけを返す。

> サーバーには認証がないので、同じ Wi-Fi にいる機器は、LLM の設定の変更も MCP サーバーの利用もできます。ほかのサイトのページからはできません。
