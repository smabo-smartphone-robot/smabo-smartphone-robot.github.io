---
title: "テスト方針"
description: "何を、どの段階で、どの道具で確かめるかと、終わりにしてよい基準です。"
---

<div class="points">

**要旨**

- テストは3段。コンポーネントごとの単体テスト、シミュレーターでの通し、実機での確認。
- 単体テストはハードウェアなしで動く。全部のリポジトリーでCIが走る。
- マージの前にCIが全部通ること。実機でしか確かめられないことは、版ごとに記録する。

</div>

テスト方針には、テストの範囲・段階・環境・合格の基準を書きます（参考： [IEEE 829](https://wikipedia.com/wiki/IEEE_829)。後継はISO/IEC/IEEE 29119-3）。

## テストの段階

@fig-h94に、テストの段階の流れを示します。

<pre class="mermaid">
flowchart LR
    unit["単体テスト&lt;br/&gt;（コンポーネントごと・CI）"] --&gt; sim["通しのテスト&lt;br/&gt;（サーバー＋smabo-sim）"] --&gt; real["実機での確認&lt;br/&gt;（スマホ・マイコン）"]
</pre>

: テストの段階の流れ {#fig-h94}

@tbl-n45に、段階ごとに確かめることをまとめます。

| 段階 | 確かめること | 環境 | 誰が・いつ |
|---|---|---|---|
| 単体テスト | コンポーネントの中の計算・変換・決まり（例: 操作権、オドメトリー、設定のマージ、idの照合） | 各リポジトリーのCIと手元のPC。ハードウェアは使わない | pull requestのたび（CI） |
| 通しのテスト | コンポーネントをつないだときの流れ（つなぐ、指令が届く、結果が返る） | PCのサーバー（`dart run smabo_server`）とsmabo-sim。必要ならsmabo-rosとヘッドレスのブラウザー | 機能を足したとき |
| 実機での確認 | 本物の機器でしかわからないこと（モーター・サーボ・センサー・音声・電波） | スマホ・マイコン・組み立てたロボット | 版を出す前 |

: 段階ごとに確かめること {#tbl-n45}

## 単体テスト

@tbl-c0に、単体テストをまとめます。

| リポジトリー | 道具 | 数 | 主に確かめること |
|---|---|---|---|
| smabo-app | `flutter test` | 61 | 指令と結果、顔の描画、設定、音声の振り分け、画像処理、翻訳 |
| smabo_server（smabo-appの中） | `dart test` | 161 | 中継と振り分け、操作権、オドメトリー、関節と移動ロボット、障害物、LLMとMCP、接続元の確認 |
| smabo-web | Vitest | 94 | サーバーからのメッセージの扱い、変換、設定のマージ、翻訳 |
| smabo-mcu | pytest（PCのPython） | 144 | 設定、ボード、台車の運動学、モーターと指令のタイムアウト、ドライバー、エンコーダー、BluetoothでのWi-Fiの設定、LiDAR、センサー、サーボ、接続 |
| smabo-sim | pytest | 133 | マイコンとスマホのまね（実機のマイコンとの一致を含む）、REST API、ワールド、MuJoCo |
| smabo-ros | colcon test（pytest） | 124 | ブリッジの振り分け、時刻の換算、オドメトリー、ロボットの構成 |
| smabo-rosの画面 | Vitest | 33 | ROSの型の変換、TF、ロボットのモデル |
| smabo-extension-template | pytest | 5 | 接続とつなぎ直し、番号の違いの警告、3つの例 |
| サイト | `node --test` | 11 | ロードマップの図のつながりとガイドのページ、構成図の線の分け方と文字の折り返し |

: 単体テスト {#tbl-c0}

数は2026-12-22時点のテストの数です。

- **ハードウェアなしで動かす**: smabo-mcuは、`tests/conftest.py` でMicroPythonの `machine` などをまねて、PCのPythonで動かす。
- **期待値をファイルにする**: オドメトリーのようにコンポーネントをまたいで同じ答えが要るものは、入力と答えの組をJSONに書いて使う。smabo-protocolの `odometry_cases.json` を、サーバーとsmabo-rosのテストが共有する。

## CI

サイト以外の全部のリポジトリーで、mainへのpushとpull requestのたびにGitHub Actionsが走ります。サイトはmainへ入ったときに走り、そのまま公開します（@tbl-d42）。

| リポジトリー | CIがすること |
|---|---|
| smabo-app | `flutter analyze`・`flutter test`・`dart analyze` と `dart test`（サーバー） |
| smabo-web | ESLint・型の検査とビルド（`npm run build`）・`npm test` |
| smabo-mcu | ruff・pytest・全部のファイルのコンパイル |
| smabo-sim | ruff・mypy・pytest。smabo-mcuも取り込み、走行の写しが実機の処理と同じに動くかを確かめる |
| smabo-ros | ROS 2 Jazzyでのビルドと `colcon test`、Python（ruff・mypy）・XML・シェルの検査、画面のESLint・テスト・ビルド |
| smabo-extension-template | pytest |
| smabo-protocol | ruff・生成ファイルの確かめ（[静的解析](/ja/architecture/design/static-analysis/)） |
| サイト | JSのテスト、設計書の文の検査、ビルドとリンクの検査、公開 |

: CI {#tbl-d42}

検査の中身は[静的解析](/ja/architecture/design/static-analysis/)にあります。

## 合格の基準

@tbl-c51に、合格の基準をまとめます。

| 項目 | 基準 |
|---|---|
| マージ | CIが全部通っていること |
| 版を出す | 版の番号とタグが合っていること（smabo-webのリリースのCIが確かめる）。実機で確かめたことと、確かめていないことを記録する |
| 実機で確かめていないこと | [制限と残っている課題](/ja/architecture/design/limits/#実機でまだ確かめていないこと)に書く |

: 合格の基準 {#tbl-c51}

## テストしないこと

@tbl-h54に、テストしないことをまとめます。

| 対象 | 理由 |
|---|---|
| クラウドのLLMの答えの中身 | 答えが毎回変わる。ツールを呼ぶ往復が通るかだけを、偽のLLMとローカルのLLMで確かめる |
| マイコンの実際のピン・I2C・PWM | PCでは動かせない。実機で確かめる |
| ネットワークの遅れや切断の細かい時間 | 環境で変わる。実測は[smabo-rosの調整](/ja/architecture/design/smabo-ros-tuning/)にある |

: テストしないこと {#tbl-h54}
