---
title: "テスト方針"
description: "何を、どの段階で、どの道具で確かめるかと、終わりにしてよい基準です。"
---

<div class="points">

**要点**

- テストは 3 段。部品ごとの単体テスト、シミュレータでの通し、実機での確認。
- 単体テストはハードウェアなしで動く。全部のリポジトリで CI が走る。
- マージの前に CI が全部通ること。実機でしか確かめられないことは、版ごとに記録する。

</div>

テスト方針には、テストの範囲・段階・環境・合格の基準を書きます（参考: [IEEE 829](https://wikipedia.com/wiki/IEEE_829)。後継は ISO/IEC/IEEE 29119-3）。

## テストの段階

<pre class="mermaid">
flowchart LR
    unit["単体テスト&lt;br/&gt;（部品ごと・CI）"] --&gt; sim["通しのテスト&lt;br/&gt;（サーバー＋smabo-sim）"] --&gt; real["実機での確認&lt;br/&gt;（スマホ・ESP32）"]
</pre>

| 段階 | 確かめること | 環境 | 誰が・いつ |
|---|---|---|---|
| 単体テスト | 部品の中の計算・変換・決まり（例: 操作権、オドメトリ、設定のマージ、id の照合） | 各リポジトリの CI と手元の PC。ハードウェアは使わない | pull request のたび（CI） |
| 通しのテスト | 部品をつないだときの流れ（つなぐ、指令が届く、結果が返る） | PC のサーバー（`dart run smabo_hub`）と smabo-sim。必要なら smabo-ros とヘッドレスのブラウザ | 機能を足したとき |
| 実機での確認 | 本物の機器でしかわからないこと（モーター・サーボ・センサー・音声・電波） | スマホ・ESP32・組み立てたロボット | 版を出す前 |

## 単体テスト

| リポジトリ | 道具 | 数 | 主に確かめること |
|---|---|---|---|
| smabo-app | `flutter test` | 59 | 指令と結果、顔の描画、設定、音声の振り分け、画像処理、翻訳 |
| smabo_hub（smabo-app の中） | `dart test` | 161 | 中継と振り分け、操作権、オドメトリ、関節と移動ロボット、障害物、LLM と MCP、接続元の確認 |
| smabo-web | Vitest | 94 | サーバーからのメッセージの扱い、変換、設定のマージ、翻訳 |
| smabo-esp32 | pytest（PC の Python） | 134 | 設定、モーターとデッドマン、ドライバー、エンコーダ、Bluetooth での Wi-Fi の設定、LiDAR、センサー、サーボ、接続 |
| smabo-sim | pytest | 132 | ESP32 とスマホのまね（実機の ESP32 との一致を含む）、REST API、ワールド、MuJoCo |
| smabo-ros | colcon test（pytest） | 124 | ブリッジの振り分け、時刻の換算、オドメトリ、ロボットの構成 |
| smabo-ros の画面 | Vitest | 33 | ROS の型の変換、TF、ロボットのモデル |
| smabo-extension-template | pytest | 5 | 接続とつなぎ直し、番号の違いの警告、3 つの例 |

数は 2026-12-22 時点のテストの数です。

- **ハードウェアなしで動かす**: smabo-esp32 は、`tests/conftest.py` で MicroPython の `machine` などをまねて、PC の Python で動かします。
- **期待値をファイルにする**: オドメトリのように部品をまたいで同じ答えが要るものは、入力と答えの組を JSON に書いて使います（smabo-protocol の `odometry_cases.json`。サーバーと smabo-ros のテストが同じものを使う）。

## CI

サイト以外の全部のリポジトリで、main への push と pull request のたびに GitHub Actions が走ります。サイトは main に入ったときに走り、そのまま公開します。

| リポジトリ | CI がすること |
|---|---|
| smabo-app | `flutter analyze`・`flutter test`・`dart test`（サーバー） |
| smabo-web | 型の検査とビルド（`npm run build`）・`npm test` |
| smabo-esp32 | pytest・全部のファイルのコンパイル |
| smabo-sim | pytest |
| smabo-ros | ROS 2 Jazzy でのビルドと `colcon test`、Python・XML・シェルの検査、画面のテストとビルド |
| smabo-extension-template | pytest |
| smabo-protocol | 各リポジトリの生成ファイルが `protocol.json` と合っているか（`gen.py --check`） |
| サイト | ビルドとリンクの検査、公開 |

検査の中身は[静的解析](/architecture/design/static-analysis/)にあります。

## 合格の基準

| 項目 | 基準 |
|---|---|
| マージ | CI が全部通っていること |
| 版を出す | 版の番号とタグが合っていること（smabo-web のリリースの CI が確かめる）。実機で確かめたことと、確かめていないことを記録する |
| 実機で確かめていないこと | [制限と残っている課題](/architecture/design/limits/#実機でまだ確かめていないこと)に書く |

## テストしないこと

| 対象 | 理由 |
|---|---|
| クラウドの LLM の答えの中身 | 答えが毎回変わる。ツールを呼ぶ往復が通るかだけを、偽の LLM とローカルの LLM で確かめる |
| ESP32 の実際のピン・I2C・PWM | PC では動かせない。実機で確かめる |
| ネットワークの遅れや切断の細かい時間 | 環境で変わる。実測は[smabo-ros の調整](/architecture/design/smabo-ros-tuning/)にある |
