---
title: "環境要件と技術選定"
description: "smabo を動かすのに要る機器と版、作るのに使う道具、選んだ技術の一覧です。"
---

<div class="points">

**要点**

- 動かすのに要るのは、スマホ・ESP32・ブラウザ。PC は smabo-ros とシミュレータのときだけ。
- 言語は部品ごとに違う。Dart（スマホ）、TypeScript（画面）、MicroPython（ESP32）、Python（ROS 2・シミュレータ）。
- 部品の間は、rosbridge v2.0 互換の WebSocket JSON の 1 つの決まりでつなぐ。

</div>

## 動かす環境

| 機器 | 要るもの | 使う部品 |
|---|---|---|
| スマホ | Android 7.0（API 24）以上、または iOS 13 以上。カメラ・マイク・IMU・GPS を使う | smabo-app |
| マイコン | ESP32。MicroPython v1.22 以降 | smabo-esp32 |
| ブラウザ | PC かスマホのブラウザ。Bluetooth での Wi-Fi の設定は Chrome か Edge | smabo-web |
| PC（任意） | Docker。ROS 2 Jazzy のイメージで動かす | smabo-ros |
| PC（任意） | Python 3.10 以上。サーバーを PC で動かすときは Dart | smabo-sim・smabo_hub |
| LLM（任意） | OpenAI 互換の API か Claude の API。クラウドのサービスか、PC のローカルの LLM | smabo-app |
| ネットワーク | 全部が同じ Wi-Fi にいること。mDNS（`smabo-app.local`）が通ると、アドレスを入れずに済む | 全部 |

ハードウェアの部品（モーター・サーボ・LiDAR など）は[ESP32 のハードウェア](/architecture/design/esp32-hardware/)と各ガイドにあります。

## 作る環境

版は、各リポジトリの CI で使っているものです。

| 部品 | 言語・道具 | 版 |
|---|---|---|
| smabo-app | Flutter・Dart | Flutter 3.44.1、Dart SDK 3.10 以上 |
| smabo_hub（サーバー） | Dart（Flutter に依存しない） | Dart SDK 3.2 以上 |
| smabo-web | TypeScript・React・Vite | Node.js 22、TypeScript 5.7、React 18、Vite 6 |
| smabo-esp32 | MicroPython（テストは PC の Python） | テストは Python 3.11 |
| smabo-sim | Python | Python 3.10 以上（CI は 3.11） |
| smabo-ros | ROS 2 Jazzy・Python・Docker | イメージは `ros:jazzy`、操作画面は Node.js 22 |
| smabo-protocol | JSON と Python の生成スクリプト | Python 3.11 |

## 主なライブラリ

| 部品 | ライブラリ | 使い道 |
|---|---|---|
| smabo-app | `provider` | 画面の状態の管理 |
| smabo-app | `web_socket_channel` | サーバーへの接続 |
| smabo-app | `shared_preferences`・`flutter_secure_storage` | 設定の保存、API キーの暗号化 |
| smabo-app | `dartcv4`（OpenCV） | 画像処理（顔・色・ArUco・QR） |
| smabo-app | `speech_to_text`・`flutter_tts`・`record` | 音声認識・読み上げ・録音 |
| smabo-app | `sensors_plus`・`geolocator` | IMU・GPS |
| smabo-app | `flutter_webrtc` | カメラの映像を送る |
| smabo-app | `webview_flutter` | アプリの中で smabo-web を開く |
| smabo_hub | `archive` | smabo-web の zip を開いて配る |
| smabo-web | `zustand` | 画面の状態の管理 |
| smabo-web | Vitest | テスト |
| smabo-sim | `aiohttp`・`numpy`・`pyyaml`・`pillow` | サーバーへの接続・REST API・計算・画像 |
| smabo-sim（任意） | `mujoco`・`aiortc`・`sounddevice` | 物理演算と 3D 表示・映像・音声 |
| smabo-ros | Nav2・MoveIt2・SLAM（Cartographer・slam_toolbox）・rosbridge_suite | ナビゲーション・動作計画・地図・画面との接続 |
| smabo-ros の画面 | `roslib`・`three` | rosbridge への接続・3D 表示 |

## 技術選定

選んだ技術と、それで成り立っていることです。選んだ経緯の記録がないものは、役割だけを書いています。

| 決めたこと | 選んだもの | それで成り立っていること |
|---|---|---|
| サーバーの場所 | スマホの中（smabo-app） | PC がなくても、スマホと ESP32 だけで動く（[設計の考え方](/architecture/design/#設計の考え方)） |
| サーバーの作り | Flutter に依存しない Dart のパッケージ（`smabo_hub`） | スマホの中でも、PC の `dart run smabo_hub` でも同じものが動く |
| 部品の間の通信 | rosbridge v2.0 互換の WebSocket JSON | ROS 2 の型と名前をそのまま使え、smabo-ros は rosbridge の形のまま話せる |
| 設定の読み書き | 各機器の REST API（HTTP） | 設定は機器ごとに持ち、サーバーは中継するだけ |
| 映像 | WebRTC（スマホからブラウザへ直接） | 映像だけはサーバーを通さない |
| スマホのアプリ | Flutter | Android と iOS を 1 つのコードで作る |
| 操作の画面 | React と TypeScript（Vite） | smabo-app が zip を取り込んで配るので、ブラウザでスマホのアドレスを開くだけで使える |
| ESP32 のプログラム | MicroPython | テストでは `machine` をまねて、PC の Python で動かせる |
| ナビゲーションと動作計画 | ROS 2 Jazzy の Nav2・MoveIt2（Docker） | smabo 本体とは別の、外部のプログラムとして足せる |
| シミュレータ | Python（任意で MuJoCo） | 実機の ESP32 と同じトピックと REST API で、ESP32 とスマホの代わりをする |
| トピックと型 | `protocol.json` を 1 つの元にし、各リポジトリの写しを生成 | 部品ごとの食い違いを CI で見つけられる |
| データベース | 使わない | 設定は各機器のファイルとアプリの設定に保存する |
