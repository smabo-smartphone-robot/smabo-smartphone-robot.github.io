---
title: "コンポーネントの役割"
description: "smaboを作るコンポーネントと、それぞれの役割・実装・サーバーとのつなぎ方です。"
---

## コンポーネントの一覧

@tbl-h40に、コンポーネントの一覧をまとめます。

| コンポーネント | 役割 | 実装 | サーバーとの接続 |
|---|---|---|---|
| smabo-app | **サーバー**、smaboの「顔（目）」、スマホセンサー（IMU / GPS / カメラ）、音声認識・発話、画像処理、オドメトリー積分、LLMとの会話とMCPサーバー、smabo-webの配信 | Flutter（スマートフォン）。サーバーは純粋なDartのパッケージ `smabo_server` | **サーバー**（`ws://<スマホ>:9090`）。アプリ自身もクライアントとしてつなぐ。設定のRESTは `:8081` |
| smabo-web | 制御UI・テレメトリー可視化・設定 | React / TypeScript（ブラウザー） | WSクライアント＋ サーバーのHTTP API（`/devices/…`・`/llm/…`）。つながっているものは、サーバーが知らせる一覧で出す |
| smabo-mcu | アクチュエーター制御・センサー取得 | MicroPython（マイコン） | WSクライアント＋ 設定のREST（`:80`） |
| smabo-ros | ROS 2との橋渡し（Nav2 / MoveIt2）。任意 | ROS 2 Jazzy（Docker、PC） | WSクライアント（`smabo_ros_bridge`）。自分の画面（Navigation / Motion Plan、`:9091`）と、その画面用のrosbridge（`:9090`）も開く |
| smabo-sim | 実機なしでマイコンとスマホの代わりをするシミュレーター | Python | マイコン・スマホと同じ（WSクライアント＋REST） |
| smabo-protocol | トピック表と、メッセージの型の一次情報 | JSON＋ 生成スクリプト | ―（各リポジトリーに写しを生成） |

: コンポーネントの一覧 {#tbl-h40}

## smabo-protocol

smabo-protocolは、次の3つを持ちます。

- `protocol.json`: トピック表（[トピックとメッセージ](/ja/architecture/design/topics/#一次情報)）の一次情報
- `messages.json`: 型の中身
- `gen.py`: 各リポジトリー向けの写しを作る

トピックを足すときは、次の順に進めます。

1. `protocol.json`（新しい型なら `messages.json` も）を直す。
2. `gen.py` を実行する。
3. 生成された写しを各リポジトリーに入れる。

@fig-c87に、smabo-protocolを示します。

![protocol.jsonとmessages.jsonから、gen.pyがsmabo-ros・smabo-sim・smabo-mcu・smabo-web・smabo-appの写しを作る。写しが古ければ、各リポジトリーのCIが失敗する](/images/design/protocol-gen.drawio.svg)

: smabo-protocol {#fig-c87}

## コンポーネントごとのページ

コンポーネントごとのページは、次のとおりです。

- smabo-app: [smabo-app](/ja/architecture/design/app/)
- smabo-web: [smabo-web](/ja/architecture/design/web/)
- smabo-sim: [smabo-sim](/ja/architecture/design/sim/)
- smabo-mcu: [マイコンの構成](/ja/architecture/design/mcu/)
- smabo-ros: [smabo-ros](/ja/architecture/design/smabo-ros/)
- smabo-extension-template: [外部のプログラムの作り方](/ja/architecture/design/external-programs/#テンプレート)
