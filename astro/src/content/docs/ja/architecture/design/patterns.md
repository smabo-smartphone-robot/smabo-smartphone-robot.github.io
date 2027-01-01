---
title: "構成とデザインパターン"
description: "各リポジトリーのコードの分け方と、使っているデザインパターンです。"
---

<div class="points">

**要旨**

- 全体は、サーバーを真ん中にした出版・購読の形。トピックと型は1か所の定義から生成する。
- 部品・物理エンジン・LLMなど、替わりうるものは差し替え口（抽象クラスやファイル名での読み込み）の後ろに置く。
- 計算は通信から切り離し、PCのテストで確かめられるようにする。
- DRY・KISS・YAGNI・SOLID・関心の分離・デメテルの法則を守る。意図して外しているところと理由は、@tbl-p03に書く。

</div>

保守しやすくするために、各リポジトリーで意識している形をまとめます。
書き方の決まりは[コーディング規約](/ja/architecture/design/coding/)、検査の道具は[静的解析](/ja/architecture/design/static-analysis/)にあります。
表の「根拠」の書き方は、コーディング規約と同じです。

## 全部のリポジトリーで

@tbl-p01に、全部のリポジトリーに共通する形をまとめます。

| 形 | どこで | 根拠 |
|---|---|---|
| 出版・購読（Pub/Sub） | コンポーネントはサーバーとだけつながり、トピックを送る・受け取る。相手の場所を知らない | 例：ROS 2の[トピック](https://docs.ros.org/en/jazzy/Concepts/Basic/About-Topics.html)と同じ形 |
| 1つの定義からの生成 | トピックと型は smabo-protocol に書き、各リポジトリーの写しは `gen.py` が作る | 例：[rosidl](https://docs.ros.org/en/jazzy/Concepts/Advanced/About-Internal-Interfaces.html)・[Protocol Buffers](https://protobuf.dev/overview/)と同じ |
| 共通のテストの値 | オドメトリーの計算は、smabo-protocol の `odometry_cases.json` を各言語のテストが読む | 独自 |
| 差し替え口 | 替わりうるものは、決まった口（抽象クラス・ファイル名）の後ろに置く（Strategy） | 独自 |
| 計算と通信を分ける | 計算は値を返すだけにして、送る・受け取るのは外側に置く。時刻は外から渡す | 独自 |

: 全部のリポジトリーに共通する形 {#tbl-p01}

## リポジトリーごと

@tbl-p02に、リポジトリーごとの分け方と、主なデザインパターンをまとめます。

| リポジトリー | 分け方 | 主なデザインパターン | 根拠 |
|---|---|---|---|
| smabo-app | `core`（通信・モデル）→ `services` → `state` → `ui` の層。`state` は `ui` を読み込まない（顔の画像を描く処理は、`main.dart` が渡す）。サーバー（`smabo_server`）は、Flutterを使わない別のパッケージ | 状態の変化を画面に知らせる（Observer。`ChangeNotifier` とProvider）。画面だけで使う状態は、画面のビューモデルに置く（`ui/chrome_view_model.dart`）。LLM・秘密の保存・道具の置き場などを抽象クラスにし、テストで偽物に替える（依存性の注入） | 参考：Flutterの[アプリの構成の手引き](https://docs.flutter.dev/app-architecture/guide)は、画面の層とデータの層に分け、`ChangeNotifier` を使う |
| smabo-web | `tabs`（画面）・`components`・`hooks`・`store`（状態）・`ws`・`ble`・`rtc`（通信）・`i18n` | 状態を1か所に置き、画面が購読する（zustand）。受け取ったトピックごとの処理を表にする（`serverHandlers.ts`） | 独自 |
| smabo-ros | 役割ごとのパッケージ（`smabo_bringup`・`smabo_description`・`smabo_interfaces`・`smabo_moveit_config`・`smabo_navigation`・`smabo_ros`・`smabo_ros_bridge`）。アップロードされたロボットのパッケージは、確かめる（`robot_package_check.py`）・保存する（`robot_package.py`）・起動に使う（`robot_package_launch.py`）に分ける | ブリッジは、生成した表でトピックを振り分ける。ノードの起動と終わり方は `node_main.run` の1か所 | 規格：パッケージの名前は[REP-144](https://reps.openrobotics.org/rep-0144/)（`_description`・`_bringup`） |
| smabo-sim | `engines`（物理エンジン）・`phone`（スマホの真似）・`worlds`（置く物） | 物理エンジンを抽象クラス `Engine` にし、名前で作り分ける（Strategy・Factory）。マイコンの処理の真似（`firmware.py`）は時刻を外から受け取る。起動は、役割ごとの小さな関数を `run` が組み合わせる | 独自 |
| smabo-mcu | 部品ごとのドライバーのファイル（`<種類>_<名前>.py`）と、それを使う走行・サーボ・通信。ボードによる既定のピンとWi-Fiの作り方は `board_<名前>.py`（`board.py` が `sys.platform` で選ぶ）。MicroPythonとPCのPythonの違いは `compat.py` の1か所 | ドライバーを、設定の名前でファイルから読み込む（プラグイン）。写して使うひな形（`*_example.py`）を置く | 参考：上の処理を部品から切り離す形は、ハードウェア抽象化層（HAL）・BSPと同じ考え（[Apache Mynewt](https://mynewt.apache.org/latest/os/modules/hal/hal.html)） |
| smabo-protocol | 定義（`protocol.json`・`messages.json`）と生成の `gen.py` だけ | 1つの定義から各言語の写しを作る | @tbl-p01と同じ |

: リポジトリーごとの分け方とデザインパターン {#tbl-p02}

## 設計の原則

@tbl-p03に、保守のための主な原則と、それをどう守っているかをまとめます。
「意図して外しているところ」は、外したほうが分かりやすい・速い・安全な場合で、理由を書きます。

| 原則 | 守り方 | 意図して外しているところ（理由） | 根拠 |
|---|---|---|---|
| DRY（同じことを2か所に書かない） | トピックと型は1つの定義から生成する。MicroPythonとPCの違いは `compat.py`、ノードの起動は `node_main.run`、smabo-webの数値の入力欄は1つの部品にまとめる | マイコンの `fastpath.py`（viper）と `lidar_ld06.py` の同じ読み取り：viperはマイコンで速く、Pythonの方はPCのテストで動かすため。LD06とYDLIDARの読み取り：似ているが、パケットの形が違う。smabo-simの `firmware.py`：マイコンの走行・サーボの処理の写しで、`test_firmware_parity.py` がマイコンの処理と同じ答えになるかを確かめる。smabo-rosの画面とsmabo-webの似た部分：smabo-rosの画面はrosbridgeにつなぐ別の拡張で、smabo-webとは共有しない | 参考：[DRY](https://en.wikipedia.org/wiki/Don%27t_repeat_yourself)。3回目で共通にする[Rule of three](https://en.wikipedia.org/wiki/Rule_of_three_(computer_programming)) |
| KISS（簡単に保つ） | 長い関数は、役割ごとの小さな関数に分ける（smabo-simの起動、smabo-rosの起動の設定） | smabo-simの `view.add_view_routes`：aiohttpの書き方に合わせ、道（ルート）ごとの処理を1つの関数の中に並べる | 参考：[KISS](https://en.wikipedia.org/wiki/KISS_principle) |
| YAGNI（今いらないものは作らない） | 使っていないコードを残さない（静的解析で、使っていない変数・読み込みを見つける） | ない | 参考：[YAGNI](https://martinfowler.com/bliki/Yagni.html) |
| 単一責任（SRP） | 1つのファイル・クラスは1つの役割。マイコンの設定の決まり（`config_rules.py`）・非同期の仕事の管理（`tasks.py`）は `robot.py` から分ける | smabo-appの `AppState`：顔・音声・センサー・設定の状態を持つ。サーバーからの指令・設定のREST・画面が同じ状態を書き換えるので、1か所にまとめて食い違いをなくす。画面だけで使う状態は、ビューモデルに分ける | 参考：[SOLID](https://en.wikipedia.org/wiki/SOLID) |
| 開放閉鎖・置換・依存性逆転（OCP・LSP・DIP） | 部品・物理エンジン・LLMは差し替え口の後ろに置き、上の処理は口だけを使う | 走り方（運動学）は2輪に決め打ち：今のsmaboは2輪だけなので | 参考：[SOLID](https://en.wikipedia.org/wiki/SOLID) |
| インターフェース分離（ISP） | 差し替え口は、使う側が要る分だけにする（例：マイコンのドライバーは種類ごとに口が違う） | ない | 参考：[SOLID](https://en.wikipedia.org/wiki/SOLID) |
| 関心の分離 | 計算と通信、画面と状態、ボードと部品の処理を分ける | ない | 参考：[関心の分離](https://en.wikipedia.org/wiki/Separation_of_concerns) |
| デメテルの法則（遠くのものを直接たどらない） | クラスは、持っているものの口だけを使う | ROS 2のメッセージのたどり（`goal.pose.pose.position.x` など）：メッセージは振る舞いのないデータで、形が規格で決まっているため | 参考：[デメテルの法則](https://en.wikipedia.org/wiki/Law_of_Demeter)。データの入れ物を外すのは独自 |

: 設計の原則と、意図して外しているところ {#tbl-p03}
