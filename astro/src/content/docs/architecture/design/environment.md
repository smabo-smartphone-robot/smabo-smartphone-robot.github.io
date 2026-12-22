---
title: "環境要件と技術選定"
description: "smaboを動かすのに要る機器と版、作るのに使う道具、選んだ技術の一覧です。"
---

<div class="points">

**要旨**

- 動かすのに要るのは、スマホ・ESP32・ブラウザー。PCはsmabo-rosとシミュレーターのときだけ。
- 言語は部品ごとに違う。Dart（スマホ）、TypeScript（画面）、MicroPython（ESP32）、Python（ROS 2・シミュレーター）。
- 部品の間は、rosbridge v2.0互換のWebSocket JSONの1つの決まりでつなぐ。

</div>

## 動かす環境

@tbl-j21に、動かす環境をまとめます。

| 機器 | 要るもの | 使う部品 |
|---|---|---|
| スマホ | Android 7.0（API 24）以上、またはiOS 13以上。カメラ・マイク・IMU・GPSを使う | smabo-app |
| マイコン | ESP32。MicroPython v1.22以降 | smabo-esp32 |
| ブラウザー | PCかスマホのブラウザー。BluetoothでのWi-Fiの設定はChromeかEdge | smabo-web |
| PC（任意） | Docker。ROS 2 Jazzyのイメージで動かす | smabo-ros |
| PC（任意） | Python 3.10以上。サーバーをPCで動かすときはDart | smabo-sim・smabo_hub |
| LLM（任意） | OpenAI互換のAPIかClaudeのAPI。クラウドのサービスか、PCのローカルのLLM | smabo-app |
| ネットワーク | 全部が同じWi-Fiにいること。mDNS（`smabo-app.local`）が通ると、アドレスを入れずに済む | 全部 |

: 動かす環境 {#tbl-j21}

ハードウェアの部品（モーター・サーボ・LiDARなど）は[ESP32 のハードウェア](/architecture/design/esp32-hardware/)と各ガイドにあります。

## 作る環境

版は、各リポジトリーのCIで使っているものです（@tbl-g81）。

| 部品 | 言語・道具 | 版 |
|---|---|---|
| smabo-app | Flutter・Dart | Flutter 3.44.1、Dart SDK 3.10以上 |
| smabo_hub（サーバー） | Dart（Flutterに依存しない） | Dart SDK 3.2以上 |
| smabo-web | TypeScript・React・Vite | Node.js 22、TypeScript 5.7、React 18、Vite 6 |
| smabo-esp32 | MicroPython（テストはPCのPython） | テストはPython 3.11 |
| smabo-sim | Python | Python 3.10以上（CIは3.11） |
| smabo-ros | ROS 2 Jazzy・Python・Docker | イメージは `ros:jazzy`、操作画面はNode.js 22 |
| smabo-protocol | JSONとPythonの生成スクリプト | Python 3.11 |

: 作る環境 {#tbl-g81}

## 主なライブラリー

@tbl-g84に、主なライブラリーをまとめます。

| 部品 | ライブラリー | 使い道 |
|---|---|---|
| smabo-app | `provider` | 画面の状態の管理 |
| smabo-app | `web_socket_channel` | サーバーへの接続 |
| smabo-app | `shared_preferences`・`flutter_secure_storage` | 設定の保存、APIキーの暗号化 |
| smabo-app | `dartcv4`（OpenCV） | 画像処理（顔・色・ArUco・QR） |
| smabo-app | `speech_to_text`・`flutter_tts`・`record` | 音声認識・読み上げ・録音 |
| smabo-app | `sensors_plus`・`geolocator` | IMU・GPS |
| smabo-app | `flutter_webrtc` | カメラの映像を送る |
| smabo-app | `webview_flutter` | アプリの中でsmabo-webを開く |
| smabo_hub | `archive` | smabo-webのzipを開いて配る |
| smabo-web | `zustand` | 画面の状態の管理 |
| smabo-web | Vitest | テスト |
| smabo-sim | `aiohttp`・`numpy`・`pyyaml`・`pillow` | サーバーへの接続・REST API・計算・画像 |
| smabo-sim（任意） | `mujoco`・`aiortc`・`sounddevice` | 物理演算と3D表示・映像・音声 |
| smabo-ros | Nav2・MoveIt2・SLAM（Cartographer・slam_toolbox）・rosbridge_suite | ナビゲーション・動作計画・地図・画面との接続 |
| smabo-rosの画面 | `roslib`・`three` | rosbridgeへの接続・3D表示 |

: 主なライブラリー {#tbl-g84}

## 技術選定

選んだ技術と、その理由です。

- 理由がまだ決まっていないものは「未定」と書いている。
- 未定のものは、[理由の記録がないもの](/architecture/design/decisions/#理由の記録がないもの)にも並べている。

@tbl-f22に、技術選定をまとめます。

| 決めたこと | 選んだもの | 理由 |
|---|---|---|
| サーバーの場所 | スマホの中（smabo-app） | PCがなくても、スマホとESP32だけで動く（[設計の考え方](/architecture/design/#設計の考え方)） |
| サーバーの作り | Flutterに依存しないDartのパッケージ（`smabo_hub`） | スマホの中でも、PCの `dart run smabo_hub` でも同じものが動く |
| 部品の間の通信 | rosbridge v2.0互換のWebSocket JSON | ROS 2の型と名前をそのまま使え、smabo-rosはrosbridgeの形のまま話せる |
| 設定の読み書き | 各機器のREST API（HTTP） | 確実に届くことを考えて選んだが、強い理由ではなく見直し中（WebSocketにすることもある）。今は、設定を機器ごとに持ち、サーバーは中継するだけ |
| 映像 | WebRTC（スマホからブラウザーへ直接） | 映像だけはサーバーを通さない |
| スマホのアプリ | Flutter | AndroidとiOSを1つのコードで作る |
| 操作の画面 | ReactとTypeScript（Vite） | 未定。なお、smabo-appがzipを取り込んで配るので、ブラウザーでスマホのアドレスを開くだけで使える |
| ESP32のプログラム | MicroPython | 書き込んだあと、ビルドなしでその場で直せる。テストでは `machine` をまねて、PCのPythonで動かせる |
| ナビゲーションと動作計画 | ROS 2 JazzyのNav2・MoveIt2（Docker） | Jazzyは長期サポート版。DockerならMacやWindowsでも同じものが動く。smabo本体とは別の、外部のプログラムとして足せる |
| シミュレーター | Python（任意でMuJoCo） | 未定。なお、実機のESP32と同じトピックとREST APIで、ESP32とスマホの代わりをする |
| トピックと型 | `protocol.json` を1つの元にし、各リポジトリーの写しを生成 | 部品ごとの食い違いをCIで見つけられる |
| データベース | 使わない | 設定は各機器のファイルとアプリの設定に保存する |

: 技術選定 {#tbl-f22}
