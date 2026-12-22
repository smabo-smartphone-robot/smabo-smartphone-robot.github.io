---
title: "通信のしくみ"
description: "部品がどうつながり、指令とデータがどこを通るかの説明です。"
---

<div class="points">

**要旨**

- つなぐ先はスマホのサーバー（`ws://<スマホ>:9090`）の1か所だけ。どのプログラムも同じアドレスにつなぎ、同じように扱われる。
- データはWebSocket、設定はREST（HTTP）、カメラの映像はWebRTCで送る。

</div>

## 全体の形

@fig-c84に、全体の形を示します。

![スマホのsmabo-appがサーバーになり、全員がそこにつながる。smabo-webと外部のプログラム（任意）はWebSocket、外のAIアプリ（任意）はHTTPの /mcp、smabo-esp32はWebSocket。smabo-webからの設定はHTTPで、サーバーがsmabo-esp32に渡す。LLMのサービス（任意）へはHTTP](/images/design/overall.drawio.svg)

: 全体の形 {#fig-c84}

smaboは、スマホの **smabo-app** がサーバーを兼ね、ほかのコンポーネントがWebSocketクライアントとして
つなぐ**ハブ&スポーク構成**です。各コンポーネントはサーバー（スマホ）の宛先だけを知っていればよく、
相互の直接接続は持ちません（設定系のRESTもサーバーが中継します）。

使う機能によって、要る部品が変わります。

- **基本機能**（走行・アーム・表情・発話・オドメトリー・LiDARの表示・設定・カメラ映像・音声認識・画像処理）: smabo-appとsmabo-esp32だけで動く。
- **LLM との会話**: これにLLMのサービス（クラウドか、PCのローカルLLM）を足す。
- **Nav2・MoveIt2 など ROS 2 が必要な機能**: PCで **smabo-ros** を動かし、サーバーにつなぐ。

smabo-rosは、サーバーにつなぐ外部のプログラムの1つの例です。決まりと安全の仕組みはサーバーとプロトコルにあるので、
ほかのプログラムも同じ方法でつなげます。

ESP32以外の機器も、自分が動かせるものを知らせれば、ロボットを動かす機器になれます
（[関節と移動ロボットの共通の情報](/architecture/design/robot-info/#しくみ)）。

## 通信の決まり

@tbl-n79に、通信の決まりをまとめます。

| 項目 | 内容 |
|---|---|
| プロトコル | RFC 6455 WebSocket、UTF-8 JSON（rosbridge v2.0互換）、1メッセージ = 1フレーム |
| 待受 | smabo-appのサーバーが `:9090` の **`/` 1か所**で待ち受ける。同じポートのHTTPでsmabo-webの画面と `/devices/…`、音声認識の設定（`/speech/config`）、ツールに許可すること（`/tools/config`）、LLMの設定と会話（`/llm/…`）、MCPサーバー（`/mcp`）も配る。mDNSで `smabo-app.local` として見つかる |
| 接続手順 | 接続 → 送るトピックを `advertise`、読むトピックを `subscribe` → `/hello` を1回送る → `publish`（[つなぐときの流れ](/architecture/design/connect/#つなぐときの流れ)） |
| 設定系 | ESP32（`:80`）とスマホ（`:8081`）がそれぞれREST APIを持つ。smabo-webはサーバーの `/devices/smabo-esp32/…`・`/devices/smabo-app/…` へ送り、サーバーが機器へ**中継**する |
| 認証 | なし（信頼済みLAN内利用前提）。同じWi-Fiにいる機器なら、どれでもつながる |
| 接続元の確認 | ブラウザーのページは、LANの中で開いたもの（`Origin` がLANのアドレスか名前）だけを受け付ける。ほかのサイトのページや、`Host` がLANの名前でない接続（DNSリバインディング）は403。WebSocket・REST・MCPのすべてと、ESP32・スマホ・smabo-rosのREST・rosbridgeに共通（[セキュリティー](/architecture/design/security/#前提と表の見方)） |

: 通信の決まり {#tbl-n79}

## 全体の流れ（シーケンス図）

@fig-n77に、全体の流れ（シーケンス図）を示します。

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app（サーバー）
    participant web as smabo-web
    participant esp32 as smabo-esp32

    Note over app,esp32: ⓪ 接続（各クライアント共通）
    esp32-&gt;&gt;app: ws://スマホ:9090に接続
    app-&gt;&gt;esp32: /server/info {"protocol":7,…}
    esp32-&gt;&gt;app: advertise / subscribe
    esp32-&gt;&gt;app: publish /hello {"protocol":7,…}
    esp32-&gt;&gt;app: /joint_info・/mobile_robot_info・/sensor_info

    Note over app,esp32: ① スマホセンサー（app → web）
    app-&gt;&gt;web: /imu/data・/gps/fixを配信
    Note over app,web: カメラ映像はWebRTC（app → web、シグナリングは /webrtc/*）

    Note over app,esp32: ② 顔・発話の制御（web → app）
    web-&gt;&gt;app: publish /robot_face/look_at（/robot_face/expression・/speech/sayはid付き）
    Note over app: 顔に反映・読み上げ
    app-&gt;&gt;web: /speech/say/result・/robot_face/expression/result（同じid）

    Note over app,esp32: ③ 走行・サーボ（web → esp32）
    web-&gt;&gt;app: publish /cmd_vel・/joint_trajectory
    Note over app: 操作権の確認（持ち主以外の指令は捨てる。停止は通す）
    app-&gt;&gt;esp32: /cmd_vel・/joint_trajectoryを配信

    Note over app,esp32: ④ ロボット状態（esp32 → web）
    esp32-&gt;&gt;app: publish /wheel_vels・/joint_states・/scan
    app-&gt;&gt;web: /wheel_velsを積分した /odomと、/wheel_vels・/scanを配信
</pre>

: 全体の流れ（シーケンス図）{#fig-n77}
