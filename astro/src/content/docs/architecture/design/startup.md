---
title: "システム起動構成"
description: "各部品が起動するときの順番と、起動したあとに動いているプロセスの一覧です。"
---

<div class="points">

**要点**

- 最初に smabo-app を起動する。サーバーはその中で立ち上がる。
- ESP32 と smabo-ros は、サーバーが見つかるまで自分からつなぎ直すので、起動の順番は問わない。
- smabo-ros は 3 つのコンテナ。core は起動してすぐ動き、ナビゲーションと動作計画は画面で始めたときだけ動く。

</div>

どの機器のどのポートで何が動くかは[動かす場所の構成](/architecture/design/deployment/)に、利用者の手順は[起動手順](/guides/startup/)にあります。

## 全体の起動の流れ

<pre class="mermaid">
sequenceDiagram
    autonumber
    participant app as smabo-app（スマホ）
    participant esp as smabo-esp32
    participant web as ブラウザ
    participant ros as smabo-ros（PC・任意）
    Note over app: アプリを起動
    app-&gt;&gt;app: 設定を読む → サーバーを起動（:9090、mDNS）→ スマホの設定 API（:8081）
    Note over esp: 電源を入れる
    esp-&gt;&gt;esp: 設定を読む → Wi-Fi → サーボのドライバー
    loop つながるまで 3 秒ごと
        esp-&gt;&gt;app: WebSocket でつなぐ（/esp32）
    end
    esp-&gt;&gt;app: /hello、送るトピックと読むトピック
    esp-&gt;&gt;app: /config_url（5 秒ごと）
    web-&gt;&gt;app: http://smabo-app.local:9090/ を開く（画面を受け取る）
    web-&gt;&gt;app: WebSocket でつなぐ（/web）、/hello
    Note over ros: docker compose up
    loop つながるまで 2 秒ごと
        ros-&gt;&gt;app: hub_bridge が WebSocket でつなぐ（/ros）
    end
    ros-&gt;&gt;app: /hello
</pre>

ESP32 は、サーバーが起動する前に電源を入れても、つながるまで 3 秒ごとに試します。smabo-ros の `hub_bridge` も 2 秒ごとに試します。

## smabo-app

アプリは横向きで起動し、画面を消さないようにしてから、次の順に準備します（`AppState.init`）。

| 順番 | すること |
|---|---|
| 1 | 保存した設定を読む |
| 2 | 読み上げ（TTS）と画像処理の準備 |
| 3 | サーバー（`smabo_hub`）を起動する。WebSocket と smabo-web の画面を `:9090` で配り、`smabo-app.local` の名前を出す |
| 4 | 音声認識の準備と、認識した文字の送り先を決める |
| 5 | アプリ自身が `/app` としてサーバーにつなぐ |
| 6 | スマホの設定 API（`:8081`）を起動する |
| 7 | 声の準備と、既定でオンのセンサーを送り始める |

### アプリの中で動くもの

<pre class="mermaid">
flowchart LR
    subgraph app["smabo-app（1 つのプロセス）"]
        ui["顔の画面・設定の画面"]
        client["アプリのクライアント&lt;br/&gt;（/app）"]
        hub["サーバー smabo_hub&lt;br/&gt;:9090"]
        cfg["スマホの設定 API&lt;br/&gt;:8081"]
        llm["LLM の会話ホスト&lt;br/&gt;MCP（/mcp）"]
        vision["画像処理・音声"]
    end
    client --&gt; hub
    ui --- client
    vision --- client
    hub --- llm
</pre>

アプリを閉じたり、スマホがスリープしたりすると、サーバーも止まります。そのとき ESP32 は 0.5 秒で車輪を止め、3 秒ごとにつなぎ直します。

## smabo-esp32

`main.py` が次の順に起動します。

| 順番 | すること |
|---|---|
| 1 | `config.json` を読む |
| 2 | Wi-Fi につなぐ。つながらなければ、Bluetooth（Improv）で Wi-Fi の設定を受け付ける |
| 3 | サーボのドライバー（PCA9685 など、設定にあるもの）を起動する |
| 4 | サーバーへつなぐ WebSocket のクライアントを作る（`server.host`・`server.port`） |
| 5 | ロボットの本体（`Robot`）を作り、設定で有効な機能（走行・サーボ・LiDAR など）を始める |
| 6 | 設定の REST API（`:80`）、`/config_url` の通知、設定の保存、Wi-Fi の見張りを始める |
| 7 | 以後はイベントループで動き続ける |

起動したあとに動くタスクの一覧は[ESP32 の構成](/architecture/design/esp32/)にあります。ピンや Wi-Fi などの設定を変えると、約 500 ms 後に自分で再起動します。

## smabo-web

smabo-web はサーバーではなく、ブラウザで動く画面です。smabo-app のサーバーが、同梱した画面を `:9090` で配ります。
開くと、サーバーに `/web` としてつなぎ、ESP32 とスマホの設定は、それぞれが知らせる `/config_url` を見てから読みます。

## smabo-ros

`docker compose up` で 3 つのコンテナが起動します。

| コンテナ | イメージ | 起動するもの | 動き始めるとき |
|---|---|---|---|
| core | `smabo-ros:jazzy-core` | `bringup.launch.py` | すぐ |
| nav | `smabo-ros:jazzy-nav` | `stack_runner`（`stack:=nav`） | 操作画面で始めたとき、Nav2 を起動する |
| plan | `smabo-ros:jazzy-plan` | `stack_runner`（`stack:=plan`） | 操作画面で始めたとき、MoveIt2 を起動する |

core の `bringup.launch.py` は、次のノードを起動します。

| ノード | 役目 |
|---|---|
| `hub_bridge` | smabo-app のサーバーと ROS 2 の間を通訳する |
| rosbridge（`:9090`） | 操作画面が ROS 2 につなぐ口 |
| `odom_node` | オドメトリを ROS の時刻に直す |
| robot_state_publisher | ロボットのモデル（TF） |
| カメラ | WebRTC の映像を ROS の画像にする |
| `robot_manager`・`robot_model_server` | ロボットの構成とモデルのファイル |
| `llm_tools` | LLM のツールを smabo-app に足す |
| `ui_server`（`:9091`） | 操作画面を配る |
| `mdns` | `smabo-ros` の名前を出す |

`stack_runner` は、core の `robot_manager` が知らせる状態を見て、Nav2 や MoveIt2 を子のプロセスとして起動・停止します。自分で終わったときは 10 秒後に起動し直します。

## スマホと実機なしで動かすとき

PC で、サーバーとシミュレータを順に起動します（[各部品の中身](/architecture/design/components/#smabo-sim)）。

| 順番 | 起動するもの | 例 |
|---|---|---|
| 1 | サーバー | `dart run smabo_hub --port 9090 --web ../../assets/web/smabo-web.zip`（smabo-app の `packages/smabo_hub` で） |
| 2 | シミュレータ | smabo-sim。ESP32 とスマホの代わりにサーバーへつなぐ |
| 3 | 必要なら smabo-ros | `hub_url:=ws://localhost:9090`（Docker では `ws://host.docker.internal:9090`） |
