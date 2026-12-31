# 設計書の文章の書き方

設計書（日本語は `astro/src/content/docs/ja/architecture/`、英語は `astro/src/content/docs/architecture/`）の文章の決まりです。図の決まりは [`tools/design-figures`](../design-figures/README.md) にあります。

読む人は、文章を頭から読むより、見出しと最初の数語を拾い読みして探します。
そのため、1 つのまとまりに書くことを少なくし、大事なことを先に書きます。

## 決まり

### ページ

- ページの最初に「要旨」を置く。3〜5 個の箇条書きで、そのページでいちばん大事なことを書く。
- 1 ページで扱う話題は 1 つ。話題が 2 つ以上になったら、ページを分ける。
- 同じ種類の節は、同じ順番で書く。
  1. 何のためのものか（1〜2 文）
  2. しくみ（図）
  3. 決まり（表か箇条書き）
  4. 例
  5. 関係するページ

### 段落と箇条書き

- 1 つの段落は 1 つの話題で、2 文まで。それより長くなるときは、段落を分けるか、箇条書きにする。
- 3 つ以上並ぶもの（条件・場合・理由）は箇条書きにする。順番があるもの（手順）は番号付きにする。
- いくつかのものを同じ観点で比べるときは、表にする。
- 箇条書きの 1 項目は 1〜2 文。項目の種類がばらばらなときは、頭に短い太字の語を付ける（例: `**保存**: …`）。
- 1 つの文に「、」でつなぐ条件は 2 つまで（読点は 1 文に 3 つまで）。

### 文体

- 本文は「です・ます」（必ず）。
- 箇条書きの項目は、できるだけ名詞で終える（体言止め）。文で書くときは言い切り（「〜する」）。
- 要旨・表・図の中は、言い切り（「〜する」「〜だけ」）。
- 同じものは、どのページでも同じ言葉で呼ぶ（[はじめに](https://smabo-smartphone-robot.github.io/architecture/design/#言葉)の「言葉」の表）。

### やりすぎない

- 2 文で済む段落を、わざわざ箇条書きにしない。
- 1 項目だけの箇条書きは作らない。
- 箇条書きの入れ子は 2 段まで。
- 理由や「なぜ」は、箇条書きにすると切れてしまうときは、文章のまま残す。

### 文と記号

- 1 文は 100 文字まで。1 文で言うことは 1 つ。結論を先に書く。
- 漢字を 7 文字以上続けない。二重否定・ら抜き言葉・同じ助詞の連続・弱い言い方（「〜と思う」）を使わない。
- 略語は、最初に出てきたところで元の言葉を書く。
- 句読点は「、」「。」。数字と英字は半角、それ以外の文字と記号・括弧は全角。半角と全角の間に空白を入れない。
- カタカナ語の終わりの長音を書く（ブラウザー・モーター・パラメーター）。
- 数は算用数字。「箇所」は「か所」。「！」「？」は使わない。
- 見出しは、中身をまとめた言葉にする。

### 箇条書き

- 箇条書きの前に、導入の文を置く（例: 「次の 3 つがあります。」）。見出しのすぐ下に箇条書きを置かない。
- 項目の形をそろえる。順番に意味があるときだけ番号を付ける。

### 図と表

- 表や図のすぐ次の行に、題とラベルを書く。

  ```md
  | 名前 | 意味 |
  |---|---|
  | … | … |

  : トピックの一覧 {#tbl-topics}
  ```

  図（Mermaid の `<pre class="mermaid">` か画像）は `{#fig-名前}` にする。`.mdx` のページでは `\{#tbl-名前\}` と書く。
- 本文では、図や表より前に `@tbl-名前`・`@fig-名前` で指す。ビルドで「表 1」「図 1」のリンクになる。
- 表の題は表の上、図の題は図の下に出る（ビルドが並べ替える）。
- 「下の図」「上記」のように位置で指さない。
- 図・表・カードの並びのあとは、次の段落との間を1行分あける。Markdown に空行を足すのではなく、見た目で付ける（`astro/src/styles/design-ui.css` の `.design-body`）。次が見出しのときは、見出しの間の広さのまま。
- 題がない・どこからも指していない・指すのが後、のどれかに当たると、ビルドが止まる（`astro/src/plugins/remark-figrefs.mjs`）。

### 根拠

- 決まりや判断には根拠を書く。規格 → 手引き（公的機関・業界団体・言語や道具の公式） → 例 → 調査 → 参考 → 独自 の順に探す。
- 例は、2 つ以上の製品・サイト・手引きで同じ形のときだけ書く。
- 出典が 1 つしか見つからないものは「参考」とし、参考程度であることがわかるように書く（「出典は1つだけ」）。出典がないものは「独自」にする。
- どれにも当たらないものは「独自」と書く。

## 検査

```sh
cd astro
npm run lint:design
```

textlint（`astro/.textlintrc.json`）と、この設計書だけの決まり（`astro/textlint-rules/`: 位置で指す言い方、箇条書きの前の導入の文）で確かめる。
決まりの例を書くために検査を外すときは、`<!-- textlint-disable 決まりの名前 -->` と `<!-- textlint-enable -->` で囲む。

## もとにしたもの

- 読み手は拾い読みし、目は主に見出しに止まる: [NN/g: The Layer-Cake Pattern of Scanning Content on the Web](https://www.nngroup.com/articles/layer-cake-pattern-scanning/)
- 1 つのまとまりに 1〜2 つの考え、大事なことを先に: [NN/g: Concise, Scannable, and Objective](https://www.nngroup.com/articles/concise-scannable-and-objective-how-to-write-for-the-web/)
- 開発者は手がかり（見出しや名前）をたどって探す: [Lawrance ほか, IEEE TSE 2013](https://web.engr.oregonstate.edu/~burnett/Reprints/TSE-IFT-2013-asprinted.pdf)
- 形式より、読む人が何を探しているかが効く: [Ernst & Robillard, 2023](https://arxiv.org/abs/2305.17286)
- 説明・参照・手順を混ぜない: [Diátaxis](https://nix.dev/contributing/documentation/diataxis)
- 文・記号・箇条書きの決まり: [公用文作成の考え方（文化審議会, 2022）](https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93731901_01.pdf)・[JTF 日本語標準スタイルガイド](https://www.ospn.jp/osc2013-spring/pdf/osc2013spring_jtf_style_guide.pdf)・[textlint-rule-preset-ja-technical-writing](https://github.com/textlint-ja/textlint-rule-preset-ja-technical-writing)
- 図と表の番号: [Penn State: Style for Students Online](https://courses.ems.psu.edu/styleforstudents/node/1946)・[NC State: Tables and Figures](https://grad.ncsu.edu/students/etd/etd-guide/tables-figures)
- 図・表のあとの1行分の間: [NDSU: Non-text Items](https://www.ndsu.edu/cfwriters/disquisitions/dqkb/non-text-items)・[University of Utah: Spacing Requirements](https://gradschool.utah.edu/thesis/handbook/spacing-requirements.php)・[UNLV: Formatting Guidelines](https://www.unlv.edu/sites/default/files/media/document/2026-04/TD_Font_Spacing_Language_Accessibility_and_Formatting_Guidelines_Spring_2026.pdf)
- 決まりごとの根拠の一覧は、設計書の「この設計書の作り方」にある。
