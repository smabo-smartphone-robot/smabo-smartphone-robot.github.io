# SBC（ラズパイ）に smabo-ros を載せる話（サイトから外した下書き）

2026-12-12 に、smabo-ros は PC で動かす前提にしたため、サイトから外しました。
いつか戻すときのために、文章と画像をここに残しています。このフォルダはサイトのビルド（`astro/`）に含まれません。

- 元の場所: ベースパーツのガイド（`astro/src/content/docs/guides/base.md`、英語版は `en/guides/base.md`）の「パーツの印刷」と「組み立て手順」。一時期 smabo-ros のガイドに移していました
- 戻すとき: `images/` の中身を `astro/public/images/` に、`assembly_movie/smabo_raspi.html` を `astro/public/assembly_movie/` に戻し、下の文章をガイドに入れる
- 注意: `smabo_raspi.html` が読む `models/smabo_raspi.glb` は、外した時点で `astro/public/assembly_movie/models/` にありませんでした

## 日本語（パーツの印刷）

#### SBC=ラズパイ（4 or 5）の場合

- smabo-hardware/stl/raspi/raspi_stand.stl
    ![3Dプリントしたラズパイ用スタンド（raspi_stand）](/images/raspi_print_stand.jpg)

<br>

- smabo-hardware/stl/raspi/raspi_stopper1.stl
    ![3Dプリントしたラズパイ固定用パーツ（raspi_stopper1）](/images/raspi_print_stopper1.jpg)

<br>

- smabo-hardware/stl/raspi/raspi_stopper2.stl
    ![3Dプリントしたラズパイ固定用パーツ（raspi_stopper2）](/images/raspi_print_stopper2.jpg)

## 日本語（組み立て手順）

#### SBC=ラズパイ（4 or 5）の場合

<p>
  <iframe src="/assembly_movie/smabo_raspi.html" title="ラズパイ 組み立て手順"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

:::note[組み立ての際のポイント]
下図のように、ラズパイを各パーツでraspi_standに固定してください。
![ラズパイをraspi_standに固定した状態](/images/assemble_raspi_stand.jpg)
:::

## English (3D Printing Parts)

#### For Raspberry Pi (4 or 5)

- smabo-hardware/stl/raspi/raspi\_stand.stl

    <br />

    ![3D-printed Raspberry Pi stand (raspi_stand)](/images/raspi_print_stand.jpg)

<br />

- smabo-hardware/stl/raspi/raspi\_stopper1.stl

    <br />

    ![3D-printed Raspberry Pi stopper (raspi_stopper1)](/images/raspi_print_stopper1.jpg)

<br />

- smabo-hardware/stl/raspi/raspi\_stopper2.stl

    <br />

    ![3D-printed Raspberry Pi stopper (raspi_stopper2)](/images/raspi_print_stopper2.jpg)

## English (Assembly)

#### For Raspberry Pi (4 or 5)

<p>
  <iframe src="/assembly_movie/smabo_raspi.html" title="Raspberry Pi mounting parts assembly"
          loading="lazy" allowfullscreen
          style="width:100%; height:520px; max-height:80vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#0a0e16;"></iframe>
</p>

:::note[Assembly tip]
Fix the Raspberry Pi to raspi\_stand using the parts shown below.<br />
![Raspberry Pi mounted on raspi_stand](/images/assemble_raspi_stand.jpg)
:::

## そのほか、SBC に触れていた記述

- smabo-ros のガイドの Docker のインストール: 「Linux（Ubuntu・ラズパイなど）」/ "Linux (Ubuntu, Raspberry Pi, etc.)"
- 構成図（`astro/public/js/sysmap.js`）の smabo-ros の説明: 「PC or SBC」
