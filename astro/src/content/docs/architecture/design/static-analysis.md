---
title: "静的解析"
description: "プログラムを動かさずに確かめていることと、その道具・場所の一覧です。"
---

<div class="points">

**要点**

- Dart は `flutter analyze`、TypeScript は `tsc`（strict）で検査する。どちらも CI で走る。
- Python は、全部のファイルがコンパイルできるかだけを確かめる。書き方の検査（リンター）はない。
- トピックと型の写しが元と合っているかは、smabo-protocol の CI が全部のリポジトリをまとめて確かめる。

</div>

静的解析は、プログラムを動かさずに、書き方の誤りや型の食い違いを見つけることです。
テストで動かして確かめることは[テスト方針](/architecture/design/testing/)にあります。

## 使っている検査

| リポジトリ | 道具 | 確かめること | 設定 | 走る場所 |
|---|---|---|---|---|
| smabo-app | `flutter analyze`（Dart の analyzer） | 型の誤り、使っていないもの、`flutter_lints` の書き方の決まり | `analysis_options.yaml`（`package:flutter_lints/flutter.yaml` を読み込む） | CI・手元 |
| smabo-web | `tsc`（`npm run build` の中） | 型の誤り（`strict`）、switch の抜け（`noFallthroughCasesInSwitch`） | `tsconfig.json` | CI・手元 |
| smabo-ros の画面 | `tsc`（`npm run build` の中） | 型の誤り | `web/tsconfig.json` | CI |
| smabo-esp32 | `python -m compileall` | 全部のファイルが構文として正しいか | ― | CI |
| smabo-ros | `python -m compileall` | Python と launch ファイルが構文として正しいか | ― | CI |
| smabo-ros | XML の読み込み | `package.xml` と URDF が XML として正しいか | ― | CI |
| smabo-ros | `bash -n` | シェルスクリプトが構文として正しいか | ― | CI |
| smabo-protocol | `gen.py --check` | 各リポジトリの生成ファイル（`protocol_gen.*` など）が `protocol.json`・`messages.json` と合っているか | `protocol.json`・`messages.json` | CI（ほかのリポジトリを並べて取り込む） |
| サイト | starlight-links-validator | 設計書とガイドの中のリンク先があるか | `astro.config.mjs` | ビルドのたび |

## 設定の中身

### smabo-app（`analysis_options.yaml`）

- `flutter_lints` の決まりをそのまま使い、足したり外したりしていません。
- `packages/**` は検査から外します。サーバー（`packages/smabo_hub`）は、その中で `dart test` を走らせて確かめます。

### smabo-web（`tsconfig.json`）

| 項目 | 値 | 意味 |
|---|---|---|
| `strict` | `true` | null の扱いなど、厳しい型の検査を全部使う |
| `noFallthroughCasesInSwitch` | `true` | switch の case の抜け落ちを誤りにする |
| `noUnusedLocals`・`noUnusedParameters` | `false` | 使っていない変数や引数は誤りにしない |
| `isolatedModules` | `true` | ファイルごとに変換できる書き方に限る（Vite のため） |

## 使っていない検査

| 種類 | 状態 |
|---|---|
| TypeScript のリンター（ESLint など） | 入れていない。型の検査だけ |
| コードの整形（Prettier・`dart format` の強制など） | CI では確かめていない |
| Python のリンターと型の検査（flake8・ruff・mypy など） | 入れていない。構文の検査とテストだけ |
| ROS 2 の標準のリンター（`ament_flake8` など） | 入れていない。テストは pytest だけ |
| 依存の脆弱性の検査 | CI では走らせていない |
