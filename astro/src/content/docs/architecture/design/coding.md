---
title: "コーディング規約"
description: "全部のリポジトリで守る書き方と、言語ごとの決まりです。"
---

<div class="points">

**要点**

- コードとコメントは英語。画面の文字は英語を元にして、日本語の訳を辞書に持つ。
- 生成されたファイルは手で直さない。元の `protocol.json` を直して作り直す。
- 書き方の細かい形は、各言語の検査（[静的解析](/architecture/design/static-analysis/)）に任せる。

</div>

## 全部のリポジトリで

| 項目 | 決まり |
|---|---|
| コードとコメント | 英語で書く |
| 画面の文字 | 英語の文をキーにして `tr('…')` で囲み、日本語は訳の辞書（smabo-app の `i18n.dart`、smabo-web の `i18n/ja.ts`）に書く。辞書にない文は英語のまま出る |
| README | 日本語の `README.md` と英語の `README_en.md` の 2 つを持つ |
| トピック名と型 | smabo-protocol の `protocol.json`（型の中身は `messages.json`）だけに書く。各リポジトリの `protocol_gen.*` は `gen.py` が作るので、手で直さない（先頭に「GENERATED … Do not edit」と書いてある） |
| 秘密の情報 | 署名の鍵（`*.keystore`・`key.properties`）と Wi-Fi の設定はコミットしない（`.gitignore`） |
| 単位 | ROS の決まりに合わせる。角度はラジアン、長さは m、速さは m/s・rad/s（画面では度で見せることがある） |
| 指令と結果 | 結果の返る指令には `id` を付け、結果は同じ `id` で返す（[トピックとメッセージ](/architecture/design/topics/)） |

## ブランチとコミット

| 項目 | 決まり |
|---|---|
| ブランチ | main から切る。名前は種類を先に付ける（`feat/`・`fix/`・`docs/`・`refactor/`・`release/`） |
| コミットのメッセージ | 日本語で、何をしたかを 1 行で書く（例: 「サーバーの名前を別スレッドで探し、ほかのタスクを止めない」） |
| main への取り込み | pull request で、CI が通ってからマージする |
| 版 | `x.y.z`。版を上げるときは `release/x.y.z` のブランチで番号を変え、タグを付けて出す |

## 言語ごと

### Dart（smabo-app・smabo_hub）

| 項目 | 決まり |
|---|---|
| ファイル名 | 小文字と `_`（例: `face_screen.dart`） |
| 書き方の検査 | `flutter_lints` の決まり（`analysis_options.yaml`）に従う |
| 説明のコメント | クラスや関数の説明は `///` で書く |
| サーバー | `packages/smabo_hub` は Flutter に依存させない（PC の Dart でも動かすため） |
| テスト | `test/` に `*_test.dart` で置く |

### TypeScript（smabo-web・smabo-ros の画面）

| 項目 | 決まり |
|---|---|
| ファイル名 | 画面の部品は大文字で始める（例: `Drive.tsx`）。それ以外は小文字で始める（例: `driveModes.ts`） |
| 型の検査 | `strict` で検査する（`tsconfig.json`） |
| 状態 | 全体の状態は `zustand` のストアに置く。利用者が選んだ状態は `localStorage` に保存して戻す（[リロード後の状態保持](/architecture/design/components/#リロード後の状態保持)） |
| テスト | 元のファイルの隣に `*.test.ts` で置く |

### Python（smabo-esp32・smabo-sim・smabo-ros）

| 項目 | 決まり |
|---|---|
| ファイル名 | 小文字と `_`（例: `servo_bank.py`） |
| ESP32 | MicroPython と PC の Python の両方で読み込めるように書く（例: `uasyncio` がなければ `asyncio` を使う）。テストを PC で動かすため |
| ROS 2 | 計算だけの部分（例: オドメトリ）を、ROS につなぐ部分と分ける。計算の部分は ROS なしでテストできる |
| テスト | `tests/`（smabo-ros は各パッケージの `test/`）に `test_*.py` で置く |
