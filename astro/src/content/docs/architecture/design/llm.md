---
title: "LLM と MCP"
description: "LLM と会話し、LLM の判断でロボットを動かすしくみです。"
---

<div class="points">

**要点**

- LLM が決めるのは「何をするか」だけ。速さの上限や止まる条件は、サーバーと ESP32 が守る。
- 体を動かす・カメラを見る・位置を知るツールは、許可するまで使えない。
- 外の LLM アプリも、MCP で同じツールを使える。

</div>

## しくみ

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

## ツール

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

## 会話の流れ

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

- **音声認識**は LLM とは別の部品で、スマホの設定で場所を選びます。どこで認識しても、LLM に渡すのは文字です（[音声](/architecture/design/speech/#音声認識をする場所)）。
- **文字で話しかける**には、smabo-web の LLM タブ（`POST /llm/chat`）か、外部のプログラムの `/llm/prompt` を使います。声と同じ会話の続きになります。
- **呼びすぎの防止**: 答えるのは 1 分に 10 回まで、順番待ちは 3 つまでです。1 回の話しかけでツールを呼ぶ往復にも上限があります（`max_steps`、既定 5）。
- **カメラの画像**は、LLM が `look` を呼んだとき（と、`photo` を付けて手先を動かしたとき）だけ撮ります。長い辺を 768 px まで縮めて渡し、保存はしません。

## 体を動かすときの決まり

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

`move` は、LiDAR か距離センサーがあれば障害物の手前で止まります（[距離センサーと障害物](/architecture/design/robot-info/#距離センサーと障害物range--sensor_info)）。よけて進むことはしません。`turn`・`move_arm` は障害物を見ません。サーバー自体が止まったときは、ESP32 のデッドマン（`dc.cmd_timeout`）が走行を止めます。

## ツールに許可すること

体を動かす・カメラを見る・位置を知るの 3 つは、smabo-web の Config タブの「LLM・MCP に許可すること」で選び、サーバーが `GET/POST /tools/config`（`allow_motion`・`allow_camera`・`allow_location`）で受けます。
ツールの層で確かめるので、会話ホストの LLM にも、MCP サーバーを使う外のアプリにも同じように効きます。LLM のオン・オフとは別の設定です。

## 外部のプログラムのツール

外部のプログラム（`/ros` などでつないだもの）は、自分のツールを登録できます。ツールの定義（`smabo_interfaces/Tool`）の中身は、MCP のツールの定義と同じです。

<pre class="mermaid">
sequenceDiagram
    participant ext as 外部のプログラム（例: smabo-ros）
    participant srv as サーバー（ツールの層）
    participant llm as LLM（会話ホスト・外のアプリ）

    ext-&gt;&gt;srv: /tools/list （id、ツールの定義の一覧）
    srv-&gt;&gt;ext: /tools/status（同じ id、受け付けた名前・断った理由）
    llm-&gt;&gt;srv: ツールを呼ぶ
    srv-&gt;&gt;ext: /tools/call（id・name・args）
    alt 終わった
        ext-&gt;&gt;srv: /tools/result（同じ id）
        srv--&gt;&gt;llm: 結果
    else 途中でやめる（停止・時間切れ・人の操作）
        srv-&gt;&gt;ext: /tools/cancel（id・reason）
        Note over ext: 動かしているものをすぐに止める
    end
    Note over ext,srv: 切断すると、そのプログラムのツールは消える
</pre>

一覧の `id` は省けます。そのときは、結果の `id` も空です。

`moves` が `true` のツール（書かなければ `true`）は、体を動かすツールとして扱い、`allow_motion` がオンの間だけ使えます。
自分で作るときは、[テンプレート](/architecture/design/external-programs/#例-2-llm-のツールを足す)を使えます。
smabo-ros は、Nav2・MoveIt2 の動作中に `where_am_i`・`remember_place`・`go_to_place`・`go_to_position`・`move_arm_to_pose` を登録します。

## 設定と API キー

設定は smabo-web の Config タブの「LLM（会話と MCP）」で変え、サーバーが `GET/POST /llm/config` で受けます。
API キーは、スマホでは Android の Keystore・iOS の Keychain で暗号化して保存します（PC ではファイル。持ち主だけが読める権限）。
読み出しでは返さず、設定済みかどうかと末尾 4 文字だけを返します。

> サーバーには認証がないので、同じ Wi-Fi にいる機器は、LLM の設定の変更も MCP サーバーの利用もできます。ほかのサイトのページからはできません。
