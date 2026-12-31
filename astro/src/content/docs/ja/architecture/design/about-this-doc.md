---
title: "この設計書の作り方"
description: "この設計書の章の分け方・ページの形・書き方・図の描き方と、そうした理由です。"
---

<div class="points">

**要旨**

- 章は、読む人と、その人が知りたいことで分けている。前の章ほど全体、後ろの章ほどコンポーネントの中。
- どのページも、最初に「要旨」を置き、見出しと箇条書きで拾い読みできるようにする。
- 線の多い図はdraw.io、流れの図はMermaidで描く。

</div>

このページは、設計書を直す人のための説明です。
章やページを足すときは、ここの決まりに合わせます。

## 章の並び

前の章ほど全体の話で、後ろの章ほどコンポーネントの中の話です。

- **1〜3章**（知る）: 何のためにあり、何でできているか。全員が最初に読む。
- **4〜8章**（しくみ）: コンポーネントどうしや使う人との約束（基本設計にあたる）。変えると、相手の側も直す。
- **9〜11章**（中身）: 1つのコンポーネントの中だけで変えられる作りと、ロボットの体（詳細設計にあたる）。
- **12〜15章**（資料）: 決まり、流れの図集、判断の記録、付録。必要なときに引く。

2〜14章の最初のページは、その章の概要です。章で扱うことと、章のページのカードを載せます。

この並びにした理由は、[章の分け方](#章の分け方)にあります。

@tbl-m77に、章ごとの中身と読む人をまとめます。

| 章 | 中身 | 主に読む人 |
|---|---|---|
| 2. 要件 | 誰が何に使い、何ができるべきか。動かすのに要る機器と版、規格 | 全員 |
| 3. 全体の構成 | コンポーネントの役割、置き場所、起動の順番 | 全員 |
| 4. 通信 | つなぎ方、振り分けと操作権、設定の中継、トピックの一覧 | コンポーネントや外部のプログラムを作る人 |
| 5. セキュリティー | どんな攻撃を考え、どこまで防いでいるか | 全員 |
| 6. 機能 | 関節・走行・センサー、画像処理、音声、LLM | 使う人、コンポーネントを作る人 |
| 7. 画面 | 画面ごとの中身 | 使う人、画面を直す人 |
| 8. 外部のプログラム | 作り方 | 外部のプログラムを作る人 |
| 9・10. コンポーネントの中 | smabo-app・smabo-web・smabo-sim・smabo-ros・マイコンのファイルと計算 | そのコンポーネントを直す人 |
| 11. ハードウェア | 3Dプリントの部品の設計ファイル、部品表、形、寸法、印刷、確かめ方 | 部品を印刷する人、形を変える人 |
| 12. 開発の決まり | テスト・書き方・検査 | コンポーネントを直す人 |
| 13. シーケンス図集 | ガイドの操作ごと、攻撃ごとの流れ | 流れを細かく追いたい人 |
| 14. 判断と課題 | なぜその方式を選んだか、選んだ技術。できないこと、まだ確かめていないこと | 全員 |
| 15. その他 | 設計の考え方。この設計書の作り方と、その理由。このサイトのしくみ。smabo-rosの調整。付録 | 全員、設計書やサイトを直す人 |

: 章ごとの中身と読む人 {#tbl-m77}

## 読みたいことから探す

@tbl-c73に、知りたいことごとのページをまとめます。

| 知りたいこと | ページ |
|---|---|
| コンポーネントどうしが、どうつながって話すか | [通信のしくみ](/ja/architecture/design/communication/) |
| どんなデータが流れているか | [トピックとメッセージ](/ja/architecture/design/topics/) |
| 2人が同時に操作したらどうなるか | [操作権](/ja/architecture/design/routing/#操作権同時に操縦できるのは1つのブラウザーだけ) |
| 別のモーターや機器、センサーを使いたい | [関節・走行・センサーの共通の情報](/ja/architecture/design/robot-info/) |
| 自分のプログラムをつなぎたい | [外部のプログラムの作り方](/ja/architecture/design/external-programs/) |
| 声やLLMで動かすしくみ | [音声](/ja/architecture/design/speech/)・[LLMとMCP](/ja/architecture/design/llm/) |
| どんな攻撃を防いでいるか | [セキュリティー](/ja/architecture/design/security/) |
| マイコンのプログラムを直したい | [マイコンの構成](/ja/architecture/design/mcu/) |
| 誰が何に使うか、何ができるべきか | [ユースケース](/ja/architecture/design/usecases/)・[機能要件](/ja/architecture/design/functional/)・[非機能要件](/ja/architecture/design/non-functional/) |
| 動かすのに要る機器と版 | [環境要件](/ja/architecture/design/environment/) |
| 選んだ技術と、その理由 | [技術選定](/ja/architecture/design/tech-choices/) |
| 画面の一覧と中身 | [画面仕様](/ja/architecture/design/screens/) |
| 起動の順番と、動いているプロセス | [システム起動構成](/ja/architecture/design/startup/) |
| テスト・書き方・構成・検査の決まり | [テスト方針](/ja/architecture/design/testing/)・[コーディング規約](/ja/architecture/design/coding/)・[構成とデザインパターン](/ja/architecture/design/patterns/)・[静的解析](/ja/architecture/design/static-analysis/) |
| どの機器で何が動き、どのポートを使うか | [動かす場所の構成](/ja/architecture/design/deployment/) |
| できないこと、残っている課題 | [制限と残っている課題](/ja/architecture/design/limits/) |
| 設定の項目と既定値 | [マイコンの設定](/ja/architecture/design/mcu-config/) |
| ガイドの操作の裏で、何が起きているか | [ガイドの流れ](/ja/architecture/design/guide-flows/) |

: 知りたいことごとのページ {#tbl-c73}

## 根拠の書き方

決まりと判断には、なぜそうするかの根拠を書きます。
根拠は、@tbl-r01の上から順に探し、当たるものを書きます。

| 種類 | 中身 | 例 |
|---|---|---|
| 規格 | 国際規格・国の規格・標準化団体の仕様 | ISO・IEC・IEEE・JIS・RFC・W3C・ROSのREP |
| 手引き | 公的な機関・業界団体の手引き、言語や道具の公式の手引き | 公用文作成の考え方（文化審議会）・JTF日本語標準スタイルガイド・OWASP・Effective Dart・PEP 8 |
| 例 | 複数の製品・サイト・手引きが同じ形にしている例 | GitHub flowとGitLab flow・GoogleとMicrosoftの書き方の手引き |
| 調査 | 研究や調査の結果 | 論文 |
| 参考 | 出典が1つだけで、同じ形のほかの製品やサイトが見つからなかったもの。参考程度に扱う | TurtleBot3の案内 |
| 独自 | 上のどれにも当たらない、smaboだけの決まり | 段落を2文までにする |

: 根拠の種類 {#tbl-r01}

根拠の書き方は、次のとおりです。

- 出典へのリンク。
- 例は、2つ以上の製品・サイト・手引きで同じ形のときだけ書く。
- 出典が1つしか見つからないものは「参考」とし、参考程度であることがわかるように書く。出典がないものは「独自」とする。
- ほかの形の例もあるときは、そのことも書く。
- 決まりの一部だけが独自なら、どの部分が独自かを書く。

## 章の分け方

@tbl-j22に、章の分け方をまとめます。

| 決めたこと | 理由 | 根拠 |
|---|---|---|
| 読む人と、知りたいことで章を分ける | 設計の文書は、読む人（関係者）ごとの関心に合わせて、見方（ビュー）を分けて書くのが国際規格の考え方です（[ISO/IEC/IEEE 42010](https://www.iso.org/standard/74393.html)・IEEE 1016）。開発者が文書を役に立つと感じるかは、形式より、探している情報の種類で決まるという調査もあります（[Ernst & Robillard, 2023](https://arxiv.org/abs/2305.17286)） | 規格 |
| 目的と要件、全体、約束、中身、資料の順に並べる | 前の章ほど全体の話で、後ろの章ほどコンポーネントの中の話です。読む人は、知りたいことがわかった所で読むのをやめられます。4〜8章はコンポーネントどうしの約束（基本設計にあたる）、9・10章は1つのコンポーネントの中だけで変えられる作り（詳細設計にあたる）です。約束を変えると相手の側も直すので、先に読めるようにしています | 例（[arc42](https://arc42.org/overview)は、導入と目標・制約から始め、全体の構成、中の構成、横断的な概念、判断、課題、用語集の順に並べる。[Googleのデザインドック](https://www.industrialempathy.com/posts/design-docs-at-google/)も、背景と目標から始め、概要から詳細へ進む） |
| 最初のページに、全体の構成・コンポーネント・用語集をまとめる | 初めて読む人が、1ページで全体をつかめるようにします | 例（arc42の1節「導入と目標」と3節「コンテキスト」、Googleのデザインドックの「概要」は、どれも文書の最初に置く） |
| 要件と、選んだ技術を分ける | 要件は「守らなければならないこと」、技術は「設計で選んだこと」です。混ぜると、変えてよいものと変えられないものの区別がつきにくくなります。選んだ技術は、判断の記録と同じ章に置きます | 例（arc42は2節「制約」と4節「解決の方針」を分ける（[2節](https://docs.arc42.org/section-2/)・[4節](https://docs.arc42.org/section-4/)）。Googleのデザインドックも、目標と非目標（要件）を、設計の本文と分ける） |
| セキュリティーは、機能とは別の章に置く | セキュリティーは1つの機能ではなく、全部のコンポーネントと通信にかかわります。全部にかかわる話がほかにないうちは、章の名前もセキュリティーにします | 例（arc42は8節「横断的な概念」（[説明](https://docs.arc42.org/section-8/)）、Googleのデザインドックは「横断的な関心事（cross-cutting concerns）」として、機能とは別に書く） |
| コンポーネントの中の作りは、1つの章にまとめる | どのコンポーネントの中の作りも、同じ章で探せるようにします。smabo-rosも、外部のプログラムの章ではなく、ここに置きます | 参考（arc42の5節は、全体の構成の下に、各部分の中の構成を同じ形で重ねて書く（[説明](https://docs.arc42.org/section-5/)）。出典は1つだけ） |
| 説明・一覧・手順を同じページに混ぜない | 使い方の手順はガイドに、しくみの説明は設計書に、一覧（トピック・画面）はそれぞれのページに分けます（[Diátaxis](https://diataxis.fr/)） | 例（Diátaxis。Canonicalが製品の文書に採用している。[Canonical](https://ubuntu.com/blog/diataxis-a-new-foundation-for-canonical-documentation)） |
| 1ページに1つの話題 | 長いページは、目次（右側）があっても探しにくくなります。話題が2つになったら、ページを分けます | 独自 |
| なぜその方式かを、別のページにまとめる | 判断の理由は、しくみの説明に混ぜると見落とされます。決めたこと・ほかの案・理由を、同じ形で1か所に書きます（[設計の判断](/ja/architecture/design/decisions/)。形は [NygardのADR](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)） | 例（ADR。AWS（[説明](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/welcome.html)）・Microsoft Azure（[説明](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record)）の手引きも同じ形を勧めている） |
| 章の最初に、概要のページを置く | はじめにからは章の概要へつなぎ、概要から各ページへ案内します。ページを足したり名前を変えたりしても、はじめにを直さずに済みます。1ページだけの章にも、あとでページが増えるときのために、同じ形で置きます。中身の寄せ集めの14. その他には置きません | 例（[Docusaurus](https://docusaurus.io/docs/sidebar/items)は、章（カテゴリー）ごとに、中のページをカードで並べた入口のページを持てる。[MediaWikiの説明書の作り方](https://www.mediawiki.org/wiki/Documentation/Patterns/Landing_page)は、入口のページは広く浅くし、詳しいページへは段階を追って案内するよう勧める） |

: 章の分け方 {#tbl-j22}

## サイトの形

@tbl-c99に、サイトの形をまとめます。

| 決めたこと | 理由 | 根拠 |
|---|---|---|
| 左に、番号付きの章とページの一覧を置く | 同じ区画の中を横に移れる「区画内のナビゲーション」です。2〜3段までなら一覧で足り、それより深いときにパンくずリストを使うとされています（[NN/g: Local Navigation](https://www.nngroup.com/articles/local-navigation/)・[NN/g: Breadcrumbs](https://www.nngroup.com/articles/breadcrumbs/)）。この設計書は章とページの2段なので、パンくずリストは置きません | 例（[Docusaurus](https://docusaurus.io/docs/sidebar)・[Starlight](https://starlight.astro.build/)・[Read the Docsのテーマ](https://sphinx-rtd-theme.readthedocs.io/en/latest/configuring.html)の既定の形）。パンくずリストを階層の浅いサイトに置かないのも、英国政府の[GOV.UK](https://design-system.service.gov.uk/components/breadcrumbs/)・[ONS](https://service-manual.ons.gov.uk/design-system/components/breadcrumbs)のデザインシステムと同じ |
| 右に、ページの中の目次を置く | ページの中のリンクは、長いページで役に立ちます。スクロールしても消えない目次は、見失いません（[NN/g: In-Page Links](https://www.nngroup.com/articles/in-page-links-content-navigation/)）。狭い画面では、ページの上の「このページの内容」になります | 例（[Docusaurus](https://docusaurus.io/docs/markdown-features/toc)・[Starlight](https://starlight.astro.build/)の既定の形）。長いページに目次を置くのは、[GOV.UK](https://design-guide.publishing.service.gov.uk/components/content-list)・[NHS](https://service-manual.nhs.uk/design-system/components/contents-list)のデザインシステムと同じ |
| ページの下に「前へ」「次へ」を置く | 章の順に、続けて読めるようにします | 例（[Starlight](https://starlight.astro.build/)・[Read the Docsのテーマ](https://sphinx-rtd-theme.readthedocs.io/en/latest/configuring.html)の既定の形） |
| 本文の幅を広げすぎない | 1行が長すぎると読みにくく、人は短め〜中くらいの行を好むという調査があります（[Dyson, 2004](https://gwern.net/doc/design/typography/2004-dyson.pdf)）。本文はサイトの既定の幅のままにし、大きな図だけを広げます | 規格（[WCAG 2.2の1.4.8](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation)は、1行の長さを日本語で40字までとしている。今の幅がこれに合うかは確かめていない）。調査 |

: サイトの形 {#tbl-c99}

## ページの形

@tbl-g65に、ページの形をまとめます。

| 決めたこと | 理由 | 根拠 |
|---|---|---|
| 最初に「要旨」を3〜5個置く | 大事なことを先に書くと、最初の数行で、読み進めるかを決められます。人はWebのページを、見出しと最初の数語を拾い読みします（[NN/g: Layer-Cake Pattern](https://www.nngroup.com/articles/layer-cake-pattern-scanning/)・[NN/g: Concise, Scannable, and Objective](https://www.nngroup.com/articles/concise-scannable-and-objective-how-to-write-for-the-web/)） | 規格（文書の抄録の書き方の[ISO 214](https://www.iso.org/standard/4084.html)）。手引き（[公用文作成の考え方](https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93731901_01.pdf)の「結論は早めに示し」）。例（大事なことを先に書くのは、[GOV.UK](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-structure/)・[ONS](https://service-manual.ons.gov.uk/content/writing-for-users/structuring-content)の書き方の手引きと同じ） |
| 見出しに、中身がわかる言葉を使う | 開発者は、見出しや名前を手がかりにたどって探します（[Lawranceほか, 2013](https://web.engr.oregonstate.edu/~burnett/Reprints/TSE-IFT-2013-asprinted.pdf)） | 調査。手引き（[公用文作成の考え方](https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93731901_01.pdf)の「見出しを追えば全体の内容がつかめるようにする」） |
| 同じ種類の節は、同じ順番で書く | 判断は「決めたこと・ほかの案・理由・詳しく」、画面は「図・番号の表・状態」の順です。形がそろうと、2つ目からは探す場所がわかります | 独自 |
| 画面は、番号を付けた図と、番号ごとの表で書く | 図の番号と表の行が1対1になり、部品ごとの働きを探せます（[Balsamiq: Annotations](https://balsamiq.com/learn/annotations/)）。表の列は、日本の画面設計書の項目（項目・種類・動き・入出力）に合わせています（参考： [画面設計書の書き方](https://www.issoh.co.jp/column/details/19788/)。出典は1つだけです） | 例（番号を付けた注記は、[Balsamiq](https://balsamiq.com/learn/annotations/)・[GitHubのAnnotation Toolkit](https://github.blog/enterprise-software/collaboration/level-up-design-to-code-collaboration-with-githubs-open-source-annotation-toolkit/)・[Whimsical](https://help.whimsical.com/article/666-annotating-files-for-more-detail)と同じ）。表の列を日本の画面設計書に合わせたのは参考（出典は1つだけ） |

: ページの形 {#tbl-g65}

## 書き方

@tbl-c41に、書き方をまとめます。

| 決めたこと | 理由 | 根拠 |
|---|---|---|
| 1つの段落は1つの話題で、2文まで | 長い段落は、拾い読みで飛ばされます | 独自 |
| 3つ以上並ぶもの（条件・場合・理由）は箇条書き、手順は番号付き | 並びが目で見てわかります | 手引き（公用文作成の考え方の「三つ以上の情報を並べるときには、箇条書を利用する」） |
| いくつかのものを同じ観点で比べるときは表 | 列の見出しが、何を比べているかを示します | 独自 |
| 2文で済むものは、箇条書きにしない。1項目だけの箇条書き、3段以上の入れ子は作らない | 何でも箇条書きにすると、つながりや理由が切れて、かえって読みにくくなります | 独自 |
| 本文は「です・ます」、要旨・表・図の中は言い切り | 短い所は短く書くためです | 本文は手引き（公用文作成の考え方。解説や広報は「です・ます」を基本にする）。言い切りは独自 |
| 同じものは、どのページでも同じ言葉で呼ぶ | 言葉は[はじめに](/ja/architecture/design/)の表にあります | 独自 |
| 今の作りだけを書く | 前の作りや、変えた経緯は書きません。経緯は各リポジトリーの履歴にあります | 独自 |

: 書き方 {#tbl-c41}

決まりの細かい所は、サイトのリポジトリーの `tools/design-writing/README.md` にあります。

<!-- textlint-disable ja-technical-writing/ja-no-weak-phrase,ja-technical-writing/no-exclamation-question-mark,no-position-reference -->

### 文と記号

@tbl-r02に、文と記号の決まりをまとめます。

| 決めたこと | 根拠 |
|---|---|
| 1文は100文字まで。読点は1文に3つまで | 手引き（[公用文作成の考え方](https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93731901_01.pdf)の「一文を短くする」）。100文字と3つは参考（[textlintの技術文書向けの決まり](https://github.com/textlint-ja/textlint-rule-preset-ja-technical-writing)の既定の値。出典は1つだけ） |
| 漢字を7文字以上続けない | 参考（textlintの既定の値。出典は1つだけ） |
| 1文で言うことは1つ | 手引き（公用文作成の考え方の「一文の論点は、一つにする」） |
| 結論を先に書き、続けて理由を書く | 手引き（公用文作成の考え方の「結論は早めに示し、続けて理由や詳細を説明する」） |
| 二重否定を使わない。同じ助詞を続けない | 手引き（公用文作成の考え方） |
| ら抜き言葉・弱い言い方（「〜と思う」など）・くどい言い方を使わない | 参考（textlintの決まり。出典は1つだけ） |
| 略語は、最初に出てきたところで元の言葉を書く | 手引き（公用文作成の考え方の「略語は、元になった用語を示してから用い」） |
| 句読点は「、」「。」 | 手引き（[JTF日本語標準スタイルガイド](https://www.ospn.jp/osc2013-spring/pdf/osc2013spring_jtf_style_guide.pdf)・公用文作成の考え方） |
| 数字と英字は半角。漢字・かな・記号・括弧は全角 | 手引き（JTF日本語標準スタイルガイド） |
| 半角と全角の間に空白を入れない | 手引き（JTF日本語標準スタイルガイド） |
| カタカナ語の終わりの長音を書く（「ブラウザー」「モーター」） | 手引き（JTF日本語標準スタイルガイド） |
| 数は算用数字で書く。「箇所」は「か所」と書く | 手引き（公用文作成の考え方） |
| 「！」「？」を使わない | 手引き（JTF日本語標準スタイルガイドは、実務の文章では「？」を多用せず「。」を使うとしている）。「！」を使わないのは独自 |
| 括弧は（）と「」を基本にする | 手引き（公用文作成の考え方） |
| 見出しは、中身をまとめた言葉にする | 手引き（公用文作成の考え方の「見出しを追えば全体の内容がつかめるようにする」） |

: 文と記号の決まり {#tbl-r02}

### 箇条書き

@tbl-r03に、箇条書きの決まりをまとめます。

| 決めたこと | 根拠 |
|---|---|
| 3つ以上並ぶものは箇条書きにする | 手引き（公用文作成の考え方） |
| 箇条書きの前に、導入の文を置く | 手引き（公用文作成の考え方の例は「次の五つがある。」と書いてから並べている）。例（[Google](https://developers.google.com/style/lists)・[Microsoft](https://learn.microsoft.com/en-us/style-guide/scannable-content/lists)の書き方の手引き） |
| 項目の形をそろえる（名詞で終えるなら全部名詞） | 例（[Google](https://developers.google.com/style/lists)・[Microsoft](https://learn.microsoft.com/en-us/style-guide/scannable-content/lists)の書き方の手引き） |
| 1項目だけの箇条書きを作らない | 独自 |
| 順番に意味があるときだけ番号を付ける | 例（[Google](https://developers.google.com/style/lists)・[Microsoft](https://learn.microsoft.com/en-us/style-guide/scannable-content/lists)の書き方の手引き） |
| 頭の記号を、文書の中でそろえる | 手引き（公用文作成の考え方の「箇条書等の冒頭に用いる符号は、文書内で用法を統一して使う」） |
| 項目は、できるだけ名詞で終える（体言止め） | 独自 |

: 箇条書きの決まり {#tbl-r03}

### 図と表

図と表には、ページごとに番号と題を付けます。図・表・カードのあとは、1行分あけます（@tbl-r04）。

| 決めたこと | 根拠 |
|---|---|
| 表の題は表の上、図の題は図の下に置く | 例（IEEEの論文の書き方（[Purdue OWL: IEEE](https://owl.purdue.edu/owl/research_and_citation/ieee_style/tables_figures_and_equations.html)）・[Penn State](https://courses.ems.psu.edu/styleforstudents/node/1946)・[NC State](https://grad.ncsu.edu/students/etd/etd-guide/tables-figures)の手引き） |
| 図と表には、番号だけでなく題を付ける | 例（Penn State・NC State） |
| 図と表は、出てくる前に本文で番号を挙げて指す | 例（APAの論文の書き方（[Purdue OWL: APA](https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/apa_tables_and_figures.html)）・NC Stateの手引き） |
| 「図」「表」と番号の間で改行しない | 参考（LaTeXで `Figure~\ref{…}` と書き、改行しない空白でつなぐ慣習。[LaTeX/Labels and Cross-referencing](https://en.wikibooks.org/wiki/LaTeX/Labels_and_Cross-referencing)。出典は1つだけ） |
| 「下の図」「上記」のように、位置で指さない | 例（APAの論文の書き方（[Monash University: APA 7th](https://guides.lib.monash.edu/apa-7/tables-and-figures)）・[Google](https://developers.google.com/style/accessibility)・[Microsoft](https://learn.microsoft.com/en-us/style-guide/accessibility/writing-all-abilities)の書き方の手引きが、位置の言葉で指さないよう勧めている）。公用文作成の考え方は「下記」の活用を勧めているが、この設計書は番号で指すので使わない |
| 図・表のあとは、次の段落との間を1行分あける | 例（[NDSU](https://www.ndsu.edu/cfwriters/disquisitions/dqkb/non-text-items)の手引きは、図や表と本文・見出しの間を1行あけるよう勧めている。[ユタ大学](https://gradschool.utah.edu/thesis/handbook/spacing-requirements.php)の手引きは、行の間隔より狭くしないとしている） |
| カードの並びのあとも、同じく1行分あける | 独自（図・表と同じく、まとまりの終わりを見て分かるようにするため） |
| 1行分の間は、空行を足すのではなく、見た目の決まりで付ける | 参考（[UNLV](https://www.unlv.edu/sites/default/files/media/document/2026-04/TD_Font_Spacing_Language_Accessibility_and_Formatting_Guidelines_Spring_2026.pdf)の手引きは、空行は読み上げソフトが1つずつ読むため、段落の間隔の設定で空けるよう勧めている。出典は1つだけ） |

: 図と表の決まり {#tbl-r04}

番号は自分では書きません。
次のように書くと、ビルドのときに番号が付き、指している所が番号のリンクになります。

- 表や図のすぐ次の行に、題とラベルを書く（`: 題 {#tbl-名前}`、図は `{#fig-名前}`）。
- 本文では、`@tbl-名前`・`@fig-名前` で指す。

次のどれかに当たると、ビルドが止まります。

- 題がない。
- どこからも指していない。
- 初めて指すのが、図や表より後。

<!-- textlint-enable -->

### 検査

文の決まりは、textlintで確かめます。
サイトのリポジトリーの `astro` で `npm run lint:design` を動かすと、設計書の全ページを検査します。
textlintで確かめられない「位置で指す言い方」と「箇条書きの前の導入の文」は、`astro/textlint-rules/` の決まりで確かめます。


## 図の描き方

@tbl-k2に、図の描き方をまとめます。

| 決めたこと | 理由 | 根拠 |
|---|---|---|
| 構成・つながり・状態・画面の図はdraw.io（`.drawio.svg`） | Mermaidは線の置き場所を自動で決めるので、線が多い図では線が交わって見にくくなります。draw.ioなら置き場所を決めて描けます。ファイルの中に編集用のデータが入るので、同じファイルを直せます | 独自 |
| シーケンス図・クラス図・フローチャートはMermaid | 流れの図は線の置き方が決まっているので、自動で描いても見やすく、文字で直せます | 独自 |
| smaboの姿は、本物のCADデータから描く | 実物と違う絵にしないためです | 独自 |
| 1枚で伝えることは1つ | 図の題が、そのまま伝えたいことになります | 独自 |

: 図の描き方 {#tbl-k2}

描き方の細かい所は、サイトのリポジトリーの `tools/design-figures/README.md` にあります。
