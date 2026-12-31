---
title: "環境要件"
description: "smaboを動かすのに要る機器と版と、作るのに使う道具の一覧です。"
---

<div class="points">

**要旨**

- 動かすのに要るのは、スマホ・マイコン・ブラウザー。PCはsmabo-rosとシミュレーターのときだけ。
- 言語はコンポーネントごとに違う。Dart（スマホ）、TypeScript（画面）、MicroPython（マイコン）、Python（ROS 2・シミュレーター）。
- コンポーネントの間は、rosbridge v2.0互換のWebSocket JSONの1つの決まりでつなぐ。

</div>

## 動かす環境

@tbl-j21に、動かす環境をまとめます。

| 機器 | 要るもの | 使うコンポーネント |
|---|---|---|
| スマホ | Android 7.0（API 24）以上、またはiOS 13以上。カメラ・マイク・IMU・GPSを使う | smabo-app |
| マイコン | マイコン。MicroPython v1.22以降 | smabo-mcu |
| ブラウザー | PCかスマホのブラウザー。BluetoothでのWi-Fiの設定はChromeかEdge | smabo-web |
| PC（任意） | Docker。ROS 2 Jazzyのイメージで動かす | smabo-ros |
| PC（任意） | Python 3.10以上。サーバーをPCで動かすときはDart | smabo-sim・smabo_server |
| LLM（任意） | OpenAI互換のAPIかClaudeのAPI。クラウドのサービスか、PCのローカルのLLM | smabo-app |
| ネットワーク | 全部が同じWi-Fiにいること。mDNS（`smabo-app.local`）が通ると、アドレスを入れずに済む | 全部 |

: 動かす環境 {#tbl-j21}

ハードウェアの部品（モーター・サーボ・LiDARなど）は[マイコンのハードウェア](/ja/architecture/design/mcu-hardware/)と各ガイドにあります。

## 作る環境

版は、各リポジトリーのCIで使っているものです（@tbl-g81）。

| コンポーネント | 言語・道具 | 版 |
|---|---|---|
| smabo-app | Flutter・Dart | Flutter 3.44.1、Dart SDK 3.10以上 |
| smabo_server（サーバー） | Dart（Flutterに依存しない） | Dart SDK 3.2以上 |
| smabo-web | TypeScript・React・Vite | Node.js 22、TypeScript 5.7、React 18、Vite 6 |
| smabo-mcu | MicroPython（テストはPCのPython） | テストはPython 3.11 |
| smabo-sim | Python | Python 3.10以上（CIは3.11） |
| smabo-ros | ROS 2 Jazzy・Python・Docker | イメージは `ros:jazzy`、操作画面はNode.js 22 |
| smabo-protocol | JSONとPythonの生成スクリプト | Python 3.11 |

: 作る環境 {#tbl-g81}

## 主なライブラリー

@tbl-g84に、主なライブラリーをまとめます。

| コンポーネント | ライブラリー | 使い道 |
|---|---|---|
| smabo-app | `provider` | 画面の状態の管理 |
| smabo-app | `web_socket_channel` | サーバーへの接続 |
| smabo-app | `shared_preferences`・`flutter_secure_storage` | 設定の保存、APIキーの暗号化 |
| smabo-app | `dartcv4`（OpenCV） | 画像処理（顔・色・ArUco・QR） |
| smabo-app | `speech_to_text`・`flutter_tts`・`record` | 音声認識・読み上げ・録音 |
| smabo-app | `sensors_plus`・`geolocator` | IMU・GPS |
| smabo-app | `flutter_webrtc` | カメラの映像を送る |
| smabo-app | `webview_flutter` | アプリの中でsmabo-webを開く |
| smabo_server | `archive` | smabo-webのzipを開いて配る |
| smabo-web | `zustand` | 画面の状態の管理 |
| smabo-web | Vitest | テスト |
| smabo-sim | `aiohttp`・`numpy`・`pyyaml`・`pillow` | サーバーへの接続・REST API・計算・画像 |
| smabo-sim（任意） | `mujoco`・`aiortc`・`sounddevice` | 物理演算と3D表示・映像・音声 |
| smabo-ros | Nav2・MoveIt2・SLAM（Cartographer・slam_toolbox）・rosbridge_suite | ナビゲーション・動作計画・地図・画面との接続 |
| smabo-rosの画面 | `roslib`・`three` | rosbridgeへの接続・3D表示 |

: 主なライブラリー {#tbl-g84}

選んだ技術と、その理由は[技術選定](/ja/architecture/design/tech-choices/)にあります。
