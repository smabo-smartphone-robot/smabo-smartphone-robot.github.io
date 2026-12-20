---
title: "動かす場所の構成"
description: "どのプログラムが、どの機器のどのポートで動くかの一覧です。"
---

<div class="points">

**要点**

- 必要なのは、スマホ・ESP32・ブラウザの 3 つ。全部を同じ Wi-Fi につなぐ。
- PC が要るのは、ナビゲーションと動作計画（smabo-ros）か、シミュレータを使うときだけ。
- 覚えるアドレスは `http://smabo-app.local:9090/` の 1 つ。

</div>

## 全体の配置

実線はいつも使うもの、点線は使うときだけ足すものです。

<pre class="mermaid">
flowchart TB
    subgraph lan["同じ Wi-Fi"]
        subgraph phone["スマホ（Android / iOS）"]
            app["smabo-app&lt;br/&gt;サーバー :9090&lt;br/&gt;スマホの設定 :8081"]
        end
        subgraph robot["ロボット"]
            esp["smabo-esp32&lt;br/&gt;設定 :80"]
        end
        subgraph dev["PC・スマホのブラウザ"]
            web["smabo-web"]
        end
        subgraph pc["PC（任意）"]
            ros["smabo-ros&lt;br/&gt;rosbridge :9090&lt;br/&gt;操作画面 :9091"]
        end
    end
    subgraph out["任意"]
        llm["LLM のサービス&lt;br/&gt;（クラウドか PC）"]
    end
    web --&gt;|"HTTP・WebSocket"| app
    esp --&gt;|"WebSocket"| app
    app --&gt;|"設定の HTTP"| esp
    ros -.-&gt;|"WebSocket"| app
    app -.-&gt;|"HTTP"| llm
</pre>

## 使い方ごとに要るもの

| 使い方 | スマホ | ESP32 | PC |
|---|---|---|---|
| 顔・センサー・画像処理・音声 | smabo-app | ― | ― |
| 走行・アーム・首・手 | smabo-app | smabo-esp32 | ― |
| LLM との会話 | smabo-app | ― | ローカルの LLM を使うときだけ |
| ナビゲーション・動作計画 | smabo-app | smabo-esp32 | smabo-ros |
| 実機なしで試す | ― | ― | サーバー（`dart run smabo_hub`）と smabo-sim |

操作と設定には、どの使い方でもブラウザ（smabo-web）を使います。

## ポート

| 動く場所 | ポート | 中身 | つなぐ相手 |
|---|---|---|---|
| スマホ（smabo-app） | 9090 | サーバー。WebSocket、smabo-web の画面、設定の中継（`/devices/…`）、LLM の設定（`/llm/…`）、MCP（`/mcp`） | 全部の部品 |
| スマホ（smabo-app） | 8081 | スマホの設定と表情の REST API | サーバー（smabo-web からは中継で届く） |
| スマホ（smabo-app） | 5353（UDP） | 名前（`smabo-app.local`）の問い合わせに答える mDNS | ESP32・ブラウザ |
| ESP32 | 80 | 設定とモードの REST API | サーバー（smabo-web からは中継で届く） |
| PC（smabo-ros） | 9090 | rosbridge | smabo-ros の操作画面 |
| PC（smabo-ros） | 9091 | smabo-ros の操作画面 | ブラウザ |
| PC（smabo-sim） | 80（使えないときは 8080） | ESP32 の代わりの REST API | サーバー |
| PC（smabo-sim） | 8081 | スマホの代わりの REST API | サーバー |
| PC（smabo-sim） | 8090 | シミュレータの表示 | ブラウザ |

- ESP32 と smabo-ros は、自分からサーバーへつなぎに行きます。サーバーのアドレスだけを設定すれば動きます。
- カメラの映像（WebRTC）は、つなぐたびに空いているポートを使います。
- 1 台の PC でサーバー（`dart run smabo_hub`）と smabo-ros を両方動かすと、`9090` が重なります。サーバーに `--port` で別の番号を付けます。

## 名前

| 名前 | 指すもの | 決める所 |
|---|---|---|
| `smabo-app.local` | スマホ（サーバー） | smabo-app が mDNS で答える |
| `esp32-robot` | ESP32 のホスト名 | ESP32 の設定の `wifi.hostname` |

## PC のコンテナ

smabo-ros は、ROS 2 Jazzy の 3 つのコンテナで動きます（`docker-compose.yml`）。

| コンテナ | 中身 | 要るとき |
|---|---|---|
| `core` | サーバーとの橋渡し、rosbridge、操作画面 | いつも |
| `nav` | Nav2、地図の作成と自己位置推定 | ナビゲーション |
| `plan` | MoveIt2 | 動作計画 |

3 つとも PC のネットワークをそのまま使い（host ネットワーク）、`ROS_DOMAIN_ID` を合わせて ROS 2 で話します。

## データの保存場所

データベースは使わず、動く場所ごとにファイルなどへ保存します。

| データ | 保存場所 |
|---|---|
| スマホの設定・表情 | スマホの smabo-app の中 |
| LLM の API キー | スマホの Keystore（Android）・Keychain（iOS） |
| ESP32 の設定（Wi-Fi・ピン・関節など） | ESP32 の `config.json` |
| 画面の並び・接続先など | ブラウザの localStorage |
| 地図 | PC の `~/smabo-maps` |
| 追加したロボットのモデル | PC の `~/smabo-robot` |

PC でサーバーを動かすときの LLM の設定は、`--llm-config` で指定したファイルに保存します。

## 止まったとき

| 止まったもの | 起きること |
|---|---|
| スマホ（アプリを閉じた・スリープした） | 全部の通信が止まる。ESP32 は `dc.cmd_timeout`（既定 0.5 秒）で車輪を止め、3 秒ごとにつなぎ直す |
| ESP32 | 走行・アーム・LiDAR が使えない。顔・音声・画像処理・LLM との会話は動く |
| smabo-web を閉じた | その画面の操作権がなくなる。ほかは動く |
| smabo-ros | ナビゲーションと動作計画が使えない。ほかは動く |
| LLM のサービス | 会話ができない。音声認識と手動の操作は動く |

どの部品も、相手が戻れば自動でつなぎ直します。

できないことと、まだ確かめていないことは、[制限と残っている課題](/architecture/design/limits/)にあります。
