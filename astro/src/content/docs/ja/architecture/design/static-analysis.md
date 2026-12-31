---
title: "静的解析"
description: "プログラムを動かさずに確かめていることと、その道具・場所の一覧です。"
---

<div class="points">

**要旨**

- Dartは `flutter analyze`、TypeScriptは `tsc`（strict）とESLintで検査する。どれもCIで走る。
- Pythonはruffで検査する。smabo-simとsmabo-rosは、mypyで型も検査する。
- トピックと型の写しが元と合っているかは、smabo-protocolのCIが全部のリポジトリーをまとめて確かめる。

</div>

静的解析は、プログラムを動かさずに、書き方の誤りや型の食い違いを見つけることです。
テストで動かして確かめることは[テスト方針](/ja/architecture/design/testing/)にあります。

## 使っている検査

@tbl-m89に、使っている検査をまとめます。

| リポジトリー | 道具 | 確かめること | 設定 | 走る場所 |
|---|---|---|---|---|
| smabo-app | `flutter analyze`（Dartのanalyzer） | 型の誤り、使っていないもの、`flutter_lints` の書き方の決まり | `analysis_options.yaml`（`package:flutter_lints/flutter.yaml` を読み込む） | CI・手元 |
| smabo_server（smabo-appの中） | `dart analyze --fatal-infos` | 型の誤り、使っていないもの（Dartの既定の決まり。infoも誤りにする） | ― | CI・手元 |
| smabo-web | `tsc`（`npm run build` の中） | 型の誤り（`strict`）、switchの抜け（`noFallthroughCasesInSwitch`） | `tsconfig.json` | CI・手元 |
| smabo-web | ESLint（`npm run lint`） | JavaScriptとTypeScriptの推奨の決まり、Reactのフックの使い方 | `eslint.config.js` | CI・手元 |
| smabo-rosの画面 | `tsc`（`npm run build` の中） | 型の誤り | `web/tsconfig.json` | CI |
| smabo-rosの画面 | ESLint（`npm run lint`） | smabo-webと同じ | `web/eslint.config.js` | CI |
| smabo-mcu | `python -m compileall` | 全部のファイルが構文として正しいか | ― | CI |
| smabo-mcu・smabo-sim・smabo-ros・smabo-protocol | ruff | 構文の誤り、使っていない名前、ありがちな不具合（`B`） | `ruff.toml` | CI・手元 |
| smabo-sim | mypy | 型の誤り | `pyproject.toml` の `[tool.mypy]` | CI・手元 |
| smabo-ros | mypy | 型の誤り（rclpyとメッセージの型はわからないものとして扱う） | `mypy.ini` | CI・手元 |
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
- `packages/**` は検査から外す。サーバー（`packages/smabo_server`）は、その中で `dart analyze` と `dart test` を走らせて確かめる。

### smabo-web（`tsconfig.json`）

@tbl-e67に、smabo-webの型の検査の設定（`tsconfig.json`）をまとめます。

| 項目 | 値 | 意味 |
|---|---|---|
| `strict` | `true` | nullの扱いなど、厳しい型の検査を全部使う |
| `noFallthroughCasesInSwitch` | `true` | switchのcaseの抜け落ちを誤りにする |
| `noUnusedLocals`・`noUnusedParameters` | `false` | 使っていない変数や引数は誤りにしない |
| `isolatedModules` | `true` | ファイルごとに変換できる書き方に限る（Viteのため） |

: smabo-webの型の検査の設定（`tsconfig.json`）{#tbl-e67}

### Python（`ruff.toml`・mypy）

Pythonの検査の決まりは、次のとおりです。

- ruffは、既定の決まり（`E4`・`E7`・`E9`・`F`）に、ありがちな不具合の決まり（`B`）を足して使う。
- smabo-mcuでは、`B904`（例外のつなぎ）と `B905`（`zip` の `strict`）を外す。MicroPythonにない機能のため。
- smabo-mcuの `fastpath.py` は、viperの型（`ptr8` など）を知らない名前として扱わない。
- mypyは、入っていないライブラリー（mujoco・aiortc・rclpyなど）の型をわからないもの（`Any`）として扱う（`ignore_missing_imports`）。
- smabo-rosの `smabo_interfaces` は、ビルドで作られるメッセージのため、mypyは中を読まない。

### TypeScript（`eslint.config.js`）

ESLintの決まりは、次のとおりです。

- JavaScriptとTypeScriptの推奨の決まり（`@eslint/js`・`typescript-eslint`）を使う。
- Reactのフックは、昔からある2つの決まり（`rules-of-hooks`・`exhaustive-deps`）だけを使う。プラグインの新しい決まりは、React Compiler向けで、smaboでは使わないため。

## 使っていない検査

@tbl-f73に、使っていない検査をまとめます。

| 種類 | 状態 |
|---|---|
| コードの整形（Prettier・`dart format` の強制など） | CIでは確かめていない |
| smabo-mcuの型の検査（mypy） | 入れていない。MicroPythonの型の情報がないため |
| ROS 2の標準のリンター（`ament_flake8` など） | 入れていない。テストはpytestだけ |
| 依存の脆弱性の検査 | CIでは走らせていない |

: 使っていない検査 {#tbl-f73}
