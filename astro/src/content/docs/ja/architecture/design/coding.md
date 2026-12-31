---
title: "コーディング規約"
description: "全部のリポジトリーで守る書き方と、言語ごとの決まりです。"
---

<div class="points">

**要旨**

- コードとコメントは英語。画面の文字は英語を元にして、日本語の訳を辞書に持つ。
- 生成されたファイルは手で直さない。元の `protocol.json` を直して作り直す。
- 書き方の細かい形は、各言語の検査（[静的解析](/ja/architecture/design/static-analysis/)）に任せる。
- サイトの動画は無音のMP4で、実機の動画は横640×縦360にする。画像はPNGで、写真は横800px・100KB以下にする。

</div>

表の「根拠」には、同じ決まりを定めた規格・公式の手引きや、複数のプロジェクトでの例を書きます。出典が1つだけなら「参考」、どれにも当たらないものは「独自」と書きます。

## 全部のリポジトリーで

@tbl-h17に、全部のリポジトリーで守る決まりをまとめます。

| 項目 | 決まり | 根拠 |
|---|---|---|
| コードとコメント | 英語で書く | 独自 |
| 画面の文字 | 英語の文をキーにして `tr('…')` で囲み、日本語は訳の辞書（smabo-appの `i18n.dart`、smabo-webの `i18n/ja.ts`）に書く。辞書にない文は英語のまま出る | 例：英語の文をそのままキーにし、訳がなければ英語を出す形は、[GNU gettext](https://www.gnu.org/software/gettext/manual/gettext.html)・[Qt](https://doc.qt.io/qt-6/i18n-source-translation.html)と同じ |
| README | 英語の `README.md` と日本語の `README.ja.md` の2つを持つ | 例：英語を `README.md` にし、ほかの言語は `README.ja.md` のように言語の符号を付ける形が、よく使われている（[Lara Translateの手引き](https://blog.laratranslate.com/how-to-localize-a-readme-file-github)） |
| トピック名と型 | smabo-protocolの `protocol.json`（型の中身は `messages.json`）だけに書く。各リポジトリーの `protocol_gen.*` は `gen.py` が作るので、手で直さない（先頭に「GENERATED … Do not edit」と書いてある） | 例：1つの定義から各言語のコードを作る形は、ROS 2の[rosidl](https://docs.ros.org/en/jazzy/Concepts/Advanced/About-Internal-Interfaces.html)・[Protocol Buffers](https://protobuf.dev/overview/)と同じ |
| 秘密の情報 | 署名の鍵（`*.keystore`・`key.properties`）とWi-Fiの設定はコミットしない（`.gitignore`） | 手引き：秘密の情報をソースコードに置かない（[OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)） |
| 単位 | ROSの決まりに合わせる。角度はラジアン、長さはm、速さはm/s・rad/s（画面では度で見せることがある） | 規格: [REP-103](https://www.ros.org/reps/rep-0103.html) |
| 指令と結果 | 結果の返る指令には `id` を付け、結果は同じ `id` で返す（[トピックとメッセージ](/ja/architecture/design/topics/)） | 規格: [JSON-RPC 2.0](https://www.jsonrpc.org/specification) のidと同じ形 |

: 全部のリポジトリーで守る決まり {#tbl-h17}

トピック名と型から各リポジトリーのコードを作る流れを、@fig-g18に示します。

![protocol.jsonとmessages.jsonから、gen.pyがsmabo-ros・smabo-sim・smabo-mcu・smabo-web・smabo-appの写しを作る。写しが古ければ、各リポジトリーのCIが失敗する](/images/design/protocol-gen.drawio.svg)

: 定義から各リポジトリーのコードを作る流れ {#fig-g18}

## ブランチとコミット

@tbl-k31に、ブランチとコミットをまとめます。

| 項目 | 決まり | 根拠 |
|---|---|---|
| ブランチ | mainから切る。名前は種類を先に付ける（`feat/`・`fix/`・`docs/`・`refactor/`・`release/`） | 例：mainから切るのは、[GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)・[GitLab flow](https://archives.docs.gitlab.com/16.0/ee/topics/gitlab_flow.html)と同じ。種類の名前をブランチ名に付けるのは独自 |
| コミットのメッセージ | 日本語で、何をしたかを1行で書く（例: 「サーバーの名前を別スレッドで探し、ほかのタスクを止めない」） | 独自 |
| mainへの取り込み | pull requestで、CIが通ってからマージする | 例：[GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)・GitLabの「Pipelines must succeed」（[説明](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)）と同じ |
| 版 | `x.y.z`。版を上げるときは `release/x.y.z` のブランチで番号を変え、タグを付けて出す | 例：番号の形は[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html)と同じ。[npm](https://docs.npmjs.com/about-semantic-versioning)・[Cargo](https://doc.rust-lang.org/cargo/reference/semver.html)・[pub](https://dart.dev/tools/pub/versioning)もこの形を使う |

: ブランチとコミット {#tbl-k31}

@fig-b24に、ブランチを切ってから取り込み、版を出すまでの流れを示します。

<pre class="mermaid">
flowchart LR
    main["main"] -- 切る --&gt; br["作業のブランチ&lt;br/&gt;feat/・fix/・docs/・refactor/"]
    main -- 切る --&gt; rel["release/x.y.z&lt;br/&gt;番号を変える"]
    br --&gt; pr["pull request"]
    rel --&gt; pr
    pr --&gt; ci{"CIが通る？"}
    ci -- いいえ --&gt; fix["直してpushする"]
    fix --&gt; ci
    ci -- はい --&gt; mg["mainにマージ"]
    mg -. release/のとき .-&gt; tag["マージした点に&lt;br/&gt;タグ（例：v0.10.0）を付ける"]
</pre>

: ブランチから版を出すまで {#fig-b24}

## サイトの動画と画像

ガイドなど、サイトに新しく置く動画（`public/video/`）と画像（`public/images/`）の決まりです。
数字は、Webに載せる動画と画像の手引きで、よく勧められている値に合わせています。
設計書の図の描き方は、[この設計書の作り方](/ja/architecture/design/about-this-doc/)にあります。

@tbl-v52に、動画の決まりをまとめます。

| 項目 | 決まり | 根拠 |
|---|---|---|
| 形式 | MP4（H.264、`yuv420p`）。先頭に再生用の情報を置く（`-movflags +faststart`） | 例：[Warwick大学](https://warwick.ac.uk/services/idg/services-support/web/sitebuilder2/manual/content/resize-video)・[LSUHSC](https://www.lsuhsc.edu/webredesign/hero_video_guidance.aspx)の手引きはMP4、[web.dev](https://web.dev/articles/replace-gifs-with-videos)はH.264と`yuv420p`で作る |
| 音 | 音声トラックを入れない（無音） | 例：Warwick大学の手引きは、自動で再生する動画は音声トラックなしで作るよう勧めている。[MDN](https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay)によると、音声トラックがなければ自動再生を止められない |
| 解像度 | ガイドの実機の動画は横640×縦360（16:9）。画面の動画も含め、横1280×縦720まで | 独自（今のガイドの実機の動画にそろえる）。上限は例：LSUHSCの手引きは720p、Warwick大学の手引きは1280×720まで |
| 画質 | CRF 28（20〜28の範囲）。横640×縦360で、1秒あたり100〜250kbps前後になる | 例：Warwick大学の手引きは20〜28で25から、web.devはCRF 25で作る。28は今のガイドの実機の動画の大きさにそろえる値 |
| ファイルの大きさ | 1本10MB未満。実機の動画は1本300KB前後まで | 例：LSUHSC・Warwick大学の手引きが10MB未満。300KBは今のガイドの実機の動画（130〜480KB）にそろえる値 |
| 埋め込み | `<video autoplay loop muted playsinline>` で、GIFのように繰り返す | 例：web.devはこの形でGIFを置き換える。MDNは、Safariで自動再生するには`playsinline`が要るとしている || ファイル名 | 単語の区切りは `-`（例: `smabo-neck-manual.mp4`）。英語版は末尾に `-en` を付ける | 手引き：[Google検索セントラル](https://developers.google.com/search/docs/crawling-indexing/url-structure)は、URLの単語の区切りに`_`でなく`-`を使うよう勧めている |
| ファイル名 | 単語の区切りは `-`（例: `smabo-neck-manual.mp4`）。英語版は末尾に `-en` を付ける | 手引き：[Google検索セントラル](https://developers.google.com/search/docs/crawling-indexing/url-structure)は、URLの単語の区切りに`_`でなく`-`を使うよう勧めている |

: サイトの動画の決まり {#tbl-v52}

@tbl-v53に、画像の決まりをまとめます。

| 項目 | 決まり | 根拠 |
|---|---|---|
| 幅 | 写真は横800px。画面のスクショは横1200px | 写真の800pxは独自（PNGで今のガイドの写真の大きさに収める）。スクショは例：[TinySEO](https://tinyseo.com/blog/best-image-size-for-website)は本文の画像を約1200px、[HubSpot](https://blog.hubspot.com/website/image-size-for-website)・[ShortPixel](https://shortpixel.com/blog/best-image-size-for-websites/)は記事の画像を横1200pxとしている |
| ファイルの大きさ | 写真は1枚100KB以下、スクショは200KB以下 | 例：TinySEO・HubSpot・ShortPixelが200KB以下。写真の100KBは、今のガイドの写真（30〜110KB）にそろえる値 |
| 形式 | 新しく置く画像と差し替える画像はPNG。描ける図はSVG | 独自（サイトの画像をPNGにそろえる）。[web.dev](https://web.dev/articles/choose-the-right-image-format)は細かい絵はPNG、描ける図はベクターとしている。写真には、web.dev・TinySEOはWebPを勧めている |
| 圧縮 | 256色に減らし、ディザなしで保存する（Pillowの`quantize`と`optimize`） | 独自（PNGの写真を100KB以下に収めるため） |
| 動く絵 | GIFにせず、動画にする（@tbl-v52） | 手引き：web.devは、動く絵にはGIFでなく`<video>`を使うよう勧めている || ファイル名 | 単語の区切りは `-`（例: `mcu-config-copy.png`）。英語の画面は末尾に `-en` を付ける | 手引き：[Google検索セントラル](https://developers.google.com/search/docs/crawling-indexing/url-structure)は、URLの単語の区切りに`_`でなく`-`を使うよう勧めている |
| ファイル名 | 単語の区切りは `-`（例: `mcu-config-copy.png`）。英語の画面は末尾に `-en` を付ける | 手引き：[Google検索セントラル](https://developers.google.com/search/docs/crawling-indexing/url-structure)は、URLの単語の区切りに`_`でなく`-`を使うよう勧めている |

: サイトの画像の決まり {#tbl-v53}

## 言語ごと

### Dart（smabo-app・smabo_server）

@tbl-c54に、Dartの決まりをまとめます。

| 項目 | 決まり | 根拠 |
|---|---|---|
| ファイル名 | 小文字と `_`（例: `face_screen.dart`） | 手引き：言語の公式の手引き（[Effective Dart: Style](https://dart.dev/effective-dart/style)） |
| 書き方の検査 | `flutter_lints` の決まり（`analysis_options.yaml`）に従う | 手引き：Flutterの公式の検査（[flutter_lints](https://pub.dev/packages/flutter_lints)） |
| 説明のコメント | クラスや関数の説明は `///` で書く | 手引き：言語の公式の手引き（[Effective Dart: Documentation](https://dart.dev/effective-dart/documentation)） |
| サーバー | `packages/smabo_server` はFlutterに依存させない（PCのDartでも動かすため） | 独自 |
| テスト | `test/` に `*_test.dart` で置く | 手引き：道具の決まり（`dart test` は `test/` の `*_test.dart` を動かす。[package:test](https://pub.dev/packages/test)） |

: Dartの決まり {#tbl-c54}

### TypeScript（smabo-web・smabo-rosの画面）

@tbl-e52に、TypeScriptの決まりをまとめます。

| 項目 | 決まり | 根拠 |
|---|---|---|
| ファイル名 | 画面の部品は大文字で始める（例: `Drive.tsx`）。それ以外は小文字で始める（例: `driveModes.ts`） | 例：画面の部品のファイルを大文字で始めるのは、[Airbnb](https://github.com/airbnb/javascript/tree/master/react)・[Dynatrace](https://developer.dynatrace.com/develop/reference/react-style-guide/)のReactの書き方の手引きと同じ |
| 型の検査 | `strict` で検査する（`tsconfig.json`） | 手引き：道具の既定（`tsc --init` が作る設定でも `strict` は有効。[TypeScript: strict](https://www.typescriptlang.org/tsconfig/#strict)） |
| 状態 | 全体の状態は `zustand` のストアに置く。利用者が選んだ状態は `localStorage` に保存して戻す（[リロード後の状態保持](/ja/architecture/design/web/#リロード後の状態保持)） | 独自 |
| テスト | 元のファイルの隣に `*.test.ts` で置く | 独自 |

: TypeScriptの決まり {#tbl-e52}

### Python（smabo-mcu・smabo-sim・smabo-ros）

@tbl-h7に、Pythonの決まりをまとめます。

| 項目 | 決まり | 根拠 |
|---|---|---|
| ファイル名 | 小文字と `_`（例: `servo_bank.py`） | 手引き：言語の公式の手引き（[PEP 8](https://peps.python.org/pep-0008/#package-and-module-names)） |
| マイコン | MicroPythonとPCのPythonの両方で読み込めるように書く（例: `uasyncio` がなければ `asyncio` を使う）。テストをPCで動かすため | 独自 |
| ROS 2 | 計算だけの部分（例: オドメトリー）を、ROSにつなぐ部分と分ける。計算の部分はROSなしでテストできる | 独自 |
| テスト | `tests/`（smabo-rosは各パッケージの `test/`）に `test_*.py` で置く | 手引き：道具の決まり（pytestは `test_*.py` を探して動かす。[pytest](https://docs.pytest.org/en/stable/explanation/goodpractices.html)） |

: Pythonの決まり {#tbl-h7}
