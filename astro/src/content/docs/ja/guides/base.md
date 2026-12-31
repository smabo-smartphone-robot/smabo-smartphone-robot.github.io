---
title: "ベースパーツの作成"
description: "自分のスマホに合わせて固定用パーツを調整し、ベースパーツを3Dプリントして組み立てます。"
---

## ロードマップ

本ページは、以下ロードマップ「ベースパーツの作成」のガイドページです。

また、本ページは「[smabo-web](/ja/guides/smabo-web/)」のガイドを実施している前提で話を進めます。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="baseparts"
       aria-label="smabo 製作ガイドのロードマップ図（ベースパーツの作成をハイライト）"></svg>
</div>

## 概要

本ページでは「ベースパーツの作成」手順について解説します。

<br>

具体的には、以下の内容を実施します。

- 自分のスマホのサイズに合わせた3Dモデルの修正
![Fusionでスマホ長手方向の内側面をExtrudeしてサイズを合わせる](/images/base-long-inner-extrude.jpg)

- ベースパーツの3Dプリンタによる印刷
![3Dプリンタで印刷したsmaboのベースパーツ](/images/base-print-base.jpg)

## 必要パーツ

本機能の実装に必要なパーツを以下に記載します。

| 部品名 | 商品URL | 備考 |
| --- | --- | --- |
| スマートフォン | - | お手持ちのスマートフォン |

## smabo-hardwareリポジトリのダウンロード

最初に、
- smaboで使用する「3Dパーツのstl, stepファイル」

が管理された、以下のsmabo-hardwareリポジトリをPCにダウンロードします。

https://github.com/smabo-smartphone-robot/smabo-hardware

> smabo-hardwareリポジトリは、全てのパーツが格納されており、今後も使用するので、管理しやすい場所にDLしてください。

## スマホ固定用パーツの修正

smaboでは、スマートフォンを固定することができますが、スマホのサイズは人それぞれ異なるため、ここでは

- スマホ固定用パーツのサイズの修正手順

について解説します。

### スマホのサイズ計測

最初に、お手持ちのスマホの
- 長手方向
- 短手方向
- 厚み（カメラが出っ張っている場合は、一番分厚い箇所）

を「mm単位」で計測してください（カバーをつけている場合は、カバー込みのサイズ）。

:::note[ノギス]
計測の際は、「公式サイトのカタログスペックを確認する」「定規で測る」などの方法がありますが、
- ノギスを使用する

という方法もおすすめです。
<br>
ノギスは、定規よりも高精度にサイズを計測できる道具です。
ロボットの作成ではよく使用するので、興味がある方は購入を検討ください。
:::

### パーツの寸法修正

次に、各パーツをお手持ちのスマホに合わせて寸法を修正する手順を説明します。

:::note[CADソフト]
使用するCADソフトはなんでも良いですが、ここではfusion360を使用する場合の手順を補足欄に記載します。
:::

#### 左右固定用パーツ

「smabo-hardware/step/smart_phone/smartphone_long_width_75_height_11.step」をインポートし、「パーツの先端〜内側面」までの長さが
- 「スマホの長手方向/2」+ 1mm

になるように調整します。

:::note[fusion360の場合の具体的な手順]
左側タブの「Upload」をクリックします。
![Fusionの左側タブの「Upload」ボタン](/images/base-fusion-upload.jpg)

<br>

「Select Files」をクリックします。
![Fusionのアップロード画面の「Select Files」](/images/base-fusion-select-files.jpg)

<br>

「smartphone_long_width_75_height_11.step」を選択します。
![smartphone_long_width_75_height_11.stepを選択する画面](/images/base-fusion-select-long-step.jpg)

<br>

インポートが完了したら、smartphone_long_width_75_height_11を開きます。

<br>

外側面を選択した状態で「Extrude」をクリックします。
![Fusionでスマホ長手方向の外側面を選択してExtrude](/images/base-long-outer-extrude.jpg)

<br>

長さを「スマホの長手方向/2」 + 3 + 1 に設定します。
![外側面のExtrude長さを「スマホの長手方向/2 + 3 + 1」に設定](/images/base-long-outer-length.jpg)

<br>

同様に内側面を選択した状態で「Extrude」をクリックします。
![Fusionでスマホ長手方向の内側面をExtrudeしてサイズを合わせる](/images/base-long-inner-extrude.jpg)

<br>

長さを「スマホの長手方向/2」 +  1 に設定します。
![内側面のExtrude長さを「スマホの長手方向/2 + 1」に設定](/images/base-long-inner-length.jpg)
:::

<br>

<br>

また、「固定部の上側面〜下側面」までの長さは
- 「スマホの厚み」+ 1mm

になるように調整します。

:::note[fusion360の場合の具体的な手順]
上面を選択し、「Extrude」をクリックします。
![Fusionで上面を選択してExtrude](/images/base-long-top-extrude.jpg)

<br>

長さを「スマホの厚さ」+ 1 + 3 に設定します。
![上面のExtrude長さを「スマホの厚さ + 1 + 3」に設定](/images/base-long-top-length.jpg)

<br>

下面を選択し、「Extrude」をクリックします。
![Fusionで下面を選択してExtrude](/images/base-long-bottom-extrude.jpg)

<br>

長さを「スマホの厚さ」+ 1 に設定します。
![下面のExtrude長さを「スマホの厚さ + 1」に設定](/images/base-long-bottom-length.jpg)
:::

#### 上下固定用パーツ

「smabo-hardware/step/smart_phone/smartphone_short_width_37_height_11.step」をインポートし、「パーツの先端〜内側面」までの長さが
- 「スマホの短手方向/2」+ 1mm

になるように調整します。

:::note[fusion360の場合の具体的な手順]
「左右固定用パーツ」の時と同様の手順で、「スマホの短手方向」を基準にサイズを調整します。
:::

<br>

<br>

また、「固定部の上側面〜下側面」までの長さは
- 「スマホの厚み」+ 1mm

になるように調整します。

:::note[fusion360の場合の具体的な手順]
「左右固定用パーツ」の時と同様の手順でサイズを調整します。
:::

### パーツのエクスポート

パーツのサイズ調整が完了したら、stlファイルとしてエクスポートします。

:::note[fusion360の場合の具体的な手順]
左上から「File」->「Export」を選択します。
![Fusionの「File」→「Export」メニュー](/images/base-fusion-export-menu.jpg)

<br>

それぞれ、以下のように設定し「Export」を選択し、ファイルをエクスポートします。
- Name：任意の名称
- Type：stl
- Location：任意の場所

![FusionのExport設定（Typeをstlに指定）](/images/base-fusion-export-settings.jpg)
:::

## パーツの印刷

今回、新たに追加されるパーツを3Dプリンタで印刷します。

> 3Dプリンタは機種によって「印刷する際に使用するソフト」が異なるため、ここでは具体的な設定手順ではなく、ポイントのみを記載します。

<br>

<br>

以下のパーツを図の向きに設定して、印刷してください。

:::note[印刷の際の注意点]
- パーツのつけ外しの際に、根本から折れにくくするため、凸部は横向きにして印刷
- サポート材は必ずONにした状態で印刷
:::

- smabo-hardware/stl/base/base.stl × 4
    ![3Dプリンタで印刷したsmaboのベースパーツ](/images/base-print-base.jpg)

<br>

- smabo-hardware/stl/base/cover_back_bread_board.stl
    ![3Dプリントしたcover_back_bread_board（背面カバー）](/images/base-print-cover-back-bread-board.jpg)

<br>

- smabo-hardware/stl/smart_phone/cover_smartphone_base.stl
    ![3Dプリントしたcover_smartphone_base](/images/base-print-cover-smartphone-base.jpg)

<br>

- smabo-hardware/stl/smart_phone/smartphone_long_width_75_height_11.stl（元サイズからお持ちのスマホ用に調整したもの） × 2
  - 左右で同じパーツを使用するため2つ印刷します
    ![3Dプリントしたsmartphone_long（スマホ固定パーツ・長辺用）](/images/base-print-smartphone-long.jpg)

<br>

- smabo-hardware/stl/smart_phone/smartphone_short_width_37_height_11.stl（元サイズからお持ちのスマホ用に調整したもの）× 2
  - 上下で同じパーツを使用するため2つ印刷します
    ![3Dプリントしたsmartphone_short（スマホ固定パーツ・短辺用）](/images/base-print-smartphone-short.jpg)

<br>

- smabo-hardware/stl/base/half_wall_plate.stl × 6
  - 1つの穴を2枚でふさぐため6つ印刷します
    ![3Dプリントしたhalf_wall_plate](/images/base-print-half-wall-plate.jpg)

## 組み立て手順

以下動画のように、必要パーツを組み立てます。

※ 動画には、前回までに印刷したパーツも含まれます

<p>
  <iframe src="/assembly_movie/base.html" title="ベースパーツ 組み立て手順"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

:::note[組み立ての際のポイント]
上下のパーツに関しては、頻繁に取り外しをする想定ならば
- 下のパーツだけ取り付けて、スマホはスライドしてつけ外しする

ような形にしてもOKです。
（この場合、もちろん上下逆さまにひっくり返すとスマホが落ちるので注意してください）。
:::

### スマホの取り付け

スマホがちゃんと取り付けられるか確認しましょう。

## 配線

今回、配線はありません。


## 動作手順

今回、動作手順はありません。

## 次回

次回は、以下ロードマップの

- [smabo-mcu](/ja/guides/smabo-mcu/)

について解説します。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="mcu"
       aria-label="smabo 製作ガイドのロードマップ図（次回：smabo-mcu をハイライト）"></svg>
</div>
