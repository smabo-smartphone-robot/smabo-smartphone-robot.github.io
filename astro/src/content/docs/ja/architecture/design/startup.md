---
title: "システム起動構成"
description: "各コンポーネントが起動するときの順番と、起動したあとに動いているプロセスの一覧です。"
---

<div class="points">

**要旨**

- 最初にsmabo-appを起動する。サーバーはその中で立ち上がる。
- マイコンとsmabo-rosは、サーバーが見つかるまで自分からつなぎ直すので、起動の順番は問わない。
- smabo-rosは3つのコンテナ。coreは起動してすぐ動き、ナビゲーションと動作計画は画面で始めたときだけ動く。

</div>

どの機器のどのポートで何が動くかは[動かす場所の構成](/ja/architecture/design/deployment/)に、利用者の手順は[起動手順](/ja/guides/startup/)にあります。

## 全体の起動の流れ

@fig-j40に、全体の起動の流れを示します。

<pre class="mermaid">
sequenceDiagram
    autonumber
    participant app as smabo-app（スマホ）
    participant esp as smabo-mcu
    participant web asブラウザー
    participant ros as smabo-ros（PC・任意）
    Note over app: アプリを起動
    app-&gt;&gt;app: 設定を読む → サーバーを起動（:9090、mDNS）→ スマホの設定API（:8081）
    Note over esp: 電源を入れる
    esp-&gt;&gt;esp: 設定を読む → Wi-Fi → サーボのドライバー
    loopつながるまで3秒ごと
        esp-&gt;&gt;app: WebSocketでつなぐ
    end
    esp-&gt;&gt;app: 送るトピックと読むトピック、/hello、関節・走行・センサーの情報
    web-&gt;&gt;app: http://smabo-app.local:9090/ を開く（画面を受け取る）
    web-&gt;&gt;app: WebSocketでつなぐ、/hello
    Note over ros: docker compose up
    loopつながるまで2秒ごと
        ros-&gt;&gt;app: server_bridgeがWebSocketでつなぐ
    end
    ros-&gt;&gt;app: /hello
</pre>

: 全体の起動の流れ {#fig-j40}

マイコンは、サーバーが起動する前に電源を入れても、つながるまで3秒ごとに試します。smabo-rosの `server_bridge` も2秒ごとに試します。

## smabo-app

アプリは横向きで起動し、画面を消さないようにしてから、次の順に準備します（`AppState.init`）（@tbl-h94）。

| 順番 | すること |
|---|---|
| 1 | 保存した設定を読む |
| 2 | 読み上げ（TTS）と画像処理の準備 |
| 3 | サーバー（`smabo_server`）を起動する。WebSocketとsmabo-webの画面を `:9090` で配り、`smabo-app.local` の名前を出す |
| 4 | 音声認識の準備と、認識した文字の送り先を決める |
| 5 | アプリ自身がサーバーにつなぐ |
| 6 | スマホの設定API（`:8081`）を起動する |
| 7 | 声の準備と、既定でオンのセンサーを送り始める |

: smabo-app {#tbl-h94}

### アプリの中で動くもの

@fig-d18に、アプリの中で動くものを示します。

![smabo-appの1つのプロセスの中で、顔の画面・設定の画面と、画像処理・音声が、アプリのクライアントを通してサーバーsmabo_server（9090）につながる。サーバーはLLMの会話ホストとMCPを持つ。スマホの設定APIは8081](/images/design/app-process.drawio.svg)

: アプリの中で動くもの {#fig-d18}

アプリを閉じたり、スマホがスリープしたりすると、サーバーも止まります。そのときマイコンは[`dc.cmd_timeout`](/ja/architecture/design/mcu-config/)で車輪を止め、3秒ごとにつなぎ直します。

## smabo-mcu

`main.py` が次の順に起動します（@tbl-j4）。

| 順番 | すること |
|---|---|
| 1 | `config.json` を読む |
| 2 | Wi-Fiにつなぐ。つながらなければ、Bluetooth（Improv）でWi-Fiの設定を受け付ける |
| 3 | サーボのドライバー（PCA9685など、設定にあるもの）を起動する |
| 4 | サーバーへつなぐWebSocketのクライアントを作る（`server.host`・`server.port`） |
| 5 | ロボットの本体（`Robot`）を作り、設定で有効な機能（走行・サーボ・LiDARなど）を始める |
| 6 | 設定のREST API（`:80`）、設定の保存、Wi-Fiの見張りを始める |
| 7 | 以後はイベントループで動き続ける |

: smabo-mcu {#tbl-j4}

起動したあとに動くタスクの一覧は[マイコンの構成](/ja/architecture/design/mcu/)にあります。ピンやWi-Fiなどの設定を変えると、約500 ms後に自分で再起動します。

## smabo-web

smabo-webはサーバーではなく、ブラウザーで動く画面です。smabo-appのサーバーが、同梱した画面を `:9090` で配ります。
開くと、サーバーにつなぎ、つながっているものの一覧（`/server/clients`）にマイコンとスマホがあれば、それぞれの設定を読みます。

## smabo-ros

`docker compose up` で3つのコンテナが起動します（@tbl-f41）。

| コンテナ | イメージ | 起動するもの | 動き始めるとき |
|---|---|---|---|
| core | `smabo-ros:jazzy-core` | `bringup.launch.py` | すぐ |
| nav | `smabo-ros:jazzy-nav` | `stack_runner`（`stack:=nav`） | 操作画面で始めたとき、Nav2を起動する |
| plan | `smabo-ros:jazzy-plan` | `stack_runner`（`stack:=plan`） | 操作画面で始めたとき、MoveIt2を起動する |

: smabo-rosのコンテナ {#tbl-f41}

coreの `bringup.launch.py` は、次のノードを起動します（@tbl-f14）。

| ノード | 役目 |
|---|---|
| `server_bridge` | smabo-appのサーバーとROS 2の間を通訳する |
| rosbridge（`:9090`） | 操作画面がROS 2につなぐ口 |
| `odom_node` | オドメトリーをROSの時刻に直す |
| robot_state_publisher | ロボットのモデル（TF） |
| カメラ | WebRTCの映像をROSの画像にする |
| `robot_manager`・`robot_model_server` | ロボットの構成とモデルのファイル |
| `llm_tools` | LLMのツールをsmabo-appに足す |
| `ui_server`（`:9091`） | 操作画面を配る |
| `mdns` | `smabo-ros` の名前を出す |

: smabo-rosのノード {#tbl-f14}

`stack_runner` は、coreの `robot_manager` が知らせる状態を見て、Nav2やMoveIt2を子のプロセスとして起動・停止します。自分で終わったときは10秒後に起動し直します。

## スマホと実機なしで動かすとき

PCで、サーバーとシミュレーターを順に起動します（[各コンポーネントの中身](/ja/architecture/design/sim/)）（@tbl-k75）。

| 順番 | 起動するもの | 例 |
|---|---|---|
| 1 | サーバー | `dart run smabo_server --port 9090 --web ../../assets/web/smabo-web.zip`（smabo-appの `packages/smabo_server` で） |
| 2 | シミュレーター | smabo-sim。マイコンとスマホの代わりにサーバーへつなぐ |
| 3 | 必要ならsmabo-ros | `server_url:=ws://localhost:9090`（Dockerでは `ws://host.docker.internal:9090`） |

: スマホと実機なしで動かすとき {#tbl-k75}
