---
title: "静的解析"
description: "プログラムを動かさずに確かめていることと、その道具・場所の一覧です。"
---

<div class="points">

**要旨**

- Dartは `flutter analyze`、TypeScriptは `tsc`（strict）で検査する。どちらもCIで走る。
- Pythonは、全部のファイルがコンパイルできるかだけを確かめる。書き方の検査（リンター）はない。
- トピックと型の写しが元と合っているかは、smabo-protocolのCIが全部のリポジトリーをまとめて確かめる。

</div>

静的解析は、プログラムを動かさずに、書き方の誤りや型の食い違いを見つけることです。
テストで動かして確かめることは[テスト方針](/architecture/design/testing/)にあります。

## 使っている検査

@tbl-m89に、使っている検査をまとめます。

| リポジトリー | 道具 | 確かめること | 設定 | 走る場所 |
|---|---|---|---|---|
| smabo-app | `flutter analyze`（Dartのanalyzer） | 型の誤り、使っていないもの、`flutter_lints` の書き方の決まり | `analysis_options.yaml`（`package:flutter_lints/flutter.yaml` を読み込む） | CI・手元 |
| smabo-web | `tsc`（`npm run build` の中） | 型の誤り（`strict`）、switchの抜け（`noFallthroughCasesInSwitch`） | `tsconfig.json` | CI・手元 |
| smabo-rosの画面 | `tsc`（`npm run build` の中） | 型の誤り | `web/tsconfig.json` | CI |
| smabo-esp32 | `python -m compileall` | 全部のファイルが構文として正しいか | ― | CI |
| smabo-ros | `python -m compileall` | Pythonとlaunchファイルが構文として正しいか | ― | CI |
| smabo-ros | XMLの読み込み | `package.xml` とURDFがXMLとして正しいか | ― | CI |
| smabo-ros | `bash -n` | シェルスクリプトが構文として正しいか | ― | CI |
| smabo-protocol | `gen.py --check` | 各リポジトリーの生成ファイル（`protocol_gen.*` など）が `protocol.json`・`messages.json` と合っているか | `protocol.json`・`messages.json` | CI（ほかのリポジトリーを並べて取り込む） |
| サイト | starlight-links-validator | 設計書とガイドの中のリンク先があるか | `astro.config.mjs` | ビルドのたび |

: 使っている検査 {#tbl-m89}

## 設定の中身

### smabo-app（`analysis_options.yaml`）

smabo-appの検査の決まりは、次のとおりです。

- `flutter_lints` の決まりをそのまま使い、足したり外したりしていません。
- `packages/**` は検査から外す。サーバー（`packages/smabo_hub`）は、その中で `dart test` を走らせて確かめる。

### smabo-web（`tsconfig.json`）

@tbl-e67に、smabo-webの型の検査の設定（`tsconfig.json`）をまとめます。

| 項目 | 値 | 意味 |
|---|---|---|
| `strict` | `true` | nullの扱いなど、厳しい型の検査を全部使う |
| `noFallthroughCasesInSwitch` | `true` | switchのcaseの抜け落ちを誤りにする |
| `noUnusedLocals`・`noUnusedParameters` | `false` | 使っていない変数や引数は誤りにしない |
| `isolatedModules` | `true` | ファイルごとに変換できる書き方に限る（Viteのため） |

: smabo-webの型の検査の設定（`tsconfig.json`）{#tbl-e67}

## 使っていない検査

@tbl-f73に、使っていない検査をまとめます。

| 種類 | 状態 |
|---|---|
| TypeScriptのリンター（ESLintなど） | 入れていない。型の検査だけ |
| コードの整形（Prettier・`dart format` の強制など） | CIでは確かめていない |
| Pythonのリンターと型の検査（flake8・ruff・mypyなど） | 入れていない。構文の検査とテストだけ |
| ROS 2の標準のリンター（`ament_flake8` など） | 入れていない。テストはpytestだけ |
| 依存の脆弱性の検査 | CIでは走らせていない |

: 使っていない検査 {#tbl-f73}
