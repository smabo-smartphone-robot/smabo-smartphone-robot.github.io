---
title: "はじめに"
description: ""
---

smaboは、次のロードマップに示すように
- スマホのみ
- スマホ+マイコン
- スマホ+マイコン+PC/SBC

の3段階で、順次機能を拡張していくことができる構成になっています。

<br>

ご自身の環境に合わせて、ロードマップから必要なガイドを選択して進めてください。

:::note
smaboのソースコードと3Dモデルは、GitHubの[smabo-smartphone-robot](https://github.com/smabo-smartphone-robot)で公開しています。
:::

## ロードマップ

ガイドは、以下のロードマップの順番に進めます。
上から順に進めていき、下の段の機能は、つながっている上の段のガイドを終えてから進めてください。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="app"
       aria-label="smabo 製作ガイドのロードマップ図（smabo-app をハイライト）"></svg>
</div>

## 段階ごとに必要なもの

各段階で必要なものを以下に記載します。
商品のリンクなどの詳細は、各ガイドの「必要パーツ」を参照してください。

### 1. 基礎（スマホだけ）

| ガイド | 必要なもの |
| --- | --- |
| [smabo-app](/ja/guides/smabo-app/) | スマートフォン |
| [smabo-web](/ja/guides/smabo-web/) | 同上 |
| [smaboの顔](/ja/guides/smabo_face/) | 同上 |
| [スマホセンサ](/ja/guides/smabo_sensors/) | 同上 |
| [音声処理](/ja/guides/audioproc/) | 同上 |
| [画像処理](/ja/guides/imgproc/) | 同上 |
| [ベースパーツの作成](/ja/guides/base/) | 同上 + 3Dプリンタ |

### 2. 変形（スマホ+マイコン）

| ガイド | 必要なもの |
| --- | --- |
| [smabo-mcu](/ja/guides/smabo-mcu/) | 「ベースパーツの作成」で使用する部品に追加して、以下の部品 <ul><li>ESP32-DevKitC</li><li>ブレッドボード（SAD101）</li><li>ジャンプワイヤー</li><li>電池ボックス（単3×4本、電池スナップ対応）</li><li>電池スナップ</li><li>充電式単三電池 × 4</li><li>電池充電器</li><li>サーボモータドライバ PCA9685</li><li>ミニブレッドボード</li><li>TB6612FNG搭載 デュアルモータードライバ</li></ul> |
| [ハンド](/ja/guides/hand/) | 「smabo-mcu」で使用する部品に追加して、以下の部品 <ul><li>SG90 × 2</li></ul> |
| [首振り](/ja/guides/neck/) | 「smabo-mcu」で使用する部品に追加して、以下の部品 <ul><li>MG996R × 2</li></ul> |
| [移動ロボット](/ja/guides/mobile/) | 「smabo-mcu」で使用する部品に追加して、以下の部品 <ul><li>TTモータ</li><li>トイDCモータ用タイヤ</li><li>どこでもキャスターS</li></ul> |
| [ロボットアーム](/ja/guides/arm/) | 「smabo-mcu」で使用する部品に追加して、以下の部品 <ul><li>SG90 × 4</li></ul> |
| [エンコーダ付き移動ロボット](/ja/guides/encmobile/) | 「移動ロボット」で使用する部品に追加して、以下の部品 <ul><li>エンコーダ付きホビーメタルギアドモーター（DG01D-E）</li></ul> |

### 3. 機能拡張（スマホ+マイコン+PC/SBC）

| ガイド | 必要なもの |
| --- | --- |
| [smabo-ros](/ja/guides/smabo-ros/) | 「smabo-mcu」で使用する部品に追加して、以下の部品 <ul><li>PC or SBC</li></ul> |
| [ナビゲーション](/ja/guides/nav/) | 「エンコーダ付き移動ロボット」「smabo-ros」で使用する部品に追加して、以下の部品 <ul><li>LiDAR（LDROBOT LD19）</li></ul> |
| [動作計画](/ja/guides/plan/) | 「ロボットアーム」「smabo-ros」で使用する部品|

