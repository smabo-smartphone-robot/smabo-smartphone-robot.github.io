---
title: "動かす場所の構成"
description: "どのプログラムが、どの機器のどのポートで動くかの一覧です。"
---

<div class="points">

**要旨**

- 必要なのは、スマホ・ESP32・ブラウザーの3つ。全部を同じWi-Fiにつなぐ。
- PCが要るのは、ナビゲーションと動作計画（smabo-ros）か、シミュレーターを使うときだけ。
- 覚えるアドレスは `http://smabo-app.local:9090/` の1つ。

</div>

## 全体の配置

点線の枠は、使うときだけ足すものです（@fig-e61）。

![同じWi-Fiに、スマホのsmabo-app（サーバー9090、スマホの設定8081）、ロボットのsmabo-esp32（設定80）を置く。ブラウザーのsmabo-webとPCのsmabo-ros（任意。rosbridge 9090、操作画面9091）を置く。LLMのサービス（任意）はクラウドかPC](/images/design/deployment.drawio.svg)

: 全体の配置 {#fig-e61}

## 使い方ごとに要るもの

@tbl-j2に、使い方ごとに要るものをまとめます。

| 使い方 | スマホ | ESP32 | PC |
|---|---|---|---|
| 顔・センサー・画像処理・音声 | smabo-app | ― | ― |
| 走行・アーム・首・手 | smabo-app | smabo-esp32 | ― |
| LLMとの会話 | smabo-app | ― | ローカルのLLMを使うときだけ |
| ナビゲーション・動作計画 | smabo-app | smabo-esp32 | smabo-ros |
| 実機なしで試す | ― | ― | サーバー（`dart run smabo_hub`）とsmabo-sim |

: 使い方ごとに要るもの {#tbl-j2}

操作と設定には、どの使い方でもブラウザー（smabo-web）を使います。

## ポート

@tbl-k81に、ポートをまとめます。

| 動く場所 | ポート | 中身 | つなぐ相手 |
|---|---|---|---|
| スマホ（smabo-app） | 9090 | サーバー。WebSocket、smabo-webの画面、設定の中継（`/devices/…`）、LLMの設定（`/llm/…`）、MCP（`/mcp`） | 全部のコンポーネント |
| スマホ（smabo-app） | 8081 | スマホの設定と表情のREST API | サーバー（smabo-webからは中継で届く） |
| スマホ（smabo-app） | 5353（UDP） | 名前（`smabo-app.local`）の問い合わせに答えるmDNS | ESP32・ブラウザー |
| ESP32 | 80 | 設定とモードのREST API | サーバー（smabo-webからは中継で届く） |
| PC（smabo-ros） | 9090 | rosbridge | smabo-rosの操作画面 |
| PC（smabo-ros） | 9091 | smabo-rosの操作画面 | ブラウザー |
| PC（smabo-sim） | 80（使えないときは8080） | ESP32の代わりのREST API | サーバー |
| PC（smabo-sim） | 8081 | スマホの代わりのREST API | サーバー |
| PC（smabo-sim） | 8090 | シミュレーターの表示 | ブラウザー |

: ポート {#tbl-k81}

- ESP32とsmabo-rosは、自分からサーバーへつなぎに行く。サーバーのアドレスだけを設定すれば動く。
- カメラの映像（WebRTC）は、つなぐたびに空いているポートを使う。
- 1台のPCでサーバー（`dart run smabo_hub`）とsmabo-rosを両方動かすと、`9090` が重なる。サーバーに `--port` で別の番号を付ける。

## 名前

@tbl-h44に、名前をまとめます。

| 名前 | 指すもの | 決める所 |
|---|---|---|
| `smabo-app.local` | スマホ（サーバー） | smabo-appがmDNSで答える |
| `esp32-robot` | ESP32のホスト名 | ESP32の設定の `wifi.hostname` |

: 名前 {#tbl-h44}

## PCのコンテナ

smabo-rosは、ROS 2 Jazzyの3つのコンテナで動きます（`docker-compose.yml`）（@tbl-d34）。

| コンテナ | 中身 | 要るとき |
|---|---|---|
| `core` | サーバーとの橋渡し、rosbridge、操作画面 | いつも |
| `nav` | Nav2、地図の作成と自己位置推定 | ナビゲーション |
| `plan` | MoveIt2 | 動作計画 |

: PCのコンテナ {#tbl-d34}

3つともPCのネットワークをそのまま使い（hostネットワーク）、`ROS_DOMAIN_ID` を合わせてROS 2で話します。

## データの保存場所

データベースは使わず、動く場所ごとにファイルなどへ保存します（@tbl-c47）。

| データ | 保存場所 |
|---|---|
| スマホの設定・表情 | スマホのsmabo-appの中 |
| LLMのAPIキー | スマホのKeystore（Android）・Keychain（iOS） |
| ESP32の設定（Wi-Fi・ピン・関節など） | ESP32の `config.json` |
| 画面の並び・接続先など | ブラウザーのlocalStorage |
| 地図 | PCの `~/smabo-maps` |
| 追加したロボットのモデル | PCの `~/smabo-robot` |

: データの保存場所 {#tbl-c47}

PCでサーバーを動かすときのLLMの設定は、`--llm-config` で指定したファイルに保存します。

## 止まったとき

@tbl-e21に、止まったときをまとめます。

| 止まったもの | 起きること |
|---|---|
| スマホ（アプリを閉じた・スリープした） | 全部の通信が止まる。ESP32は[`dc.cmd_timeout`](/architecture/design/esp32-config/)で車輪を止め、3秒ごとにつなぎ直す |
| ESP32 | 走行・アーム・LiDARが使えない。顔・音声・画像処理・LLMとの会話は動く |
| smabo-webを閉じた | その画面の操作権がなくなる。ほかは動く |
| smabo-ros | ナビゲーションと動作計画が使えない。ほかは動く |
| LLMのサービス | 会話ができない。音声認識と手動の操作は動く |

: 止まったとき {#tbl-e21}

どのコンポーネントも、相手が戻れば自動でつなぎ直します。

できないことと、まだ確かめていないことは、[制限と残っている課題](/architecture/design/limits/)にあります。
