---
title: "部品表"
description: "ガイドごとに、印刷する部品と買う部品、数、材料の量をまとめます。"
---

<div class="points">

**要旨**

- 部品は、ガイドごとに印刷する部品と買う部品に分けて、数と一緒に持つ。
- ガイドの全部の部品を印刷すると、サポート材も含めて約792 g（1 kgのフィラメントの約0.79巻き）。
- 材料の量は形の体積ではなく、スライサーで出した値を使う。

</div>

## 印刷する部品

@tbl-hw05に、ガイドごとの印刷する部品と材料の量をまとめます。
量はサポート材を含みます。
首は、チルトを含めて数えます。

| ガイド | 部品（数） | 部品の数 | 材料 | 根拠 |
|---|---|---|---|---|
| ベース | `base`（4）、`cover_back_bread_board`、`cover_smartphone_base`、`smartphone_long`（2）、`smartphone_short`（2）、`half_wall_plate`（6） | 16 | 249.7 g | スライサーの値 |
| マイコン | `bread_board_stopper_bottom_l`・`_r`、`bread_board_stopper`、`mini_bread_board_stand`、`pca9685_stopper_l`・`_r_bottom`・`_r_top` | 7 | 11.9 g | スライサーの値 |
| 首振り | `tilt_holder_side`・`_top`・`_bottom`、`tilt_post`、`tilt_horn_lid`、`pan_plate_top`、`pan_stand_left`・`_right` | 8 | 199.8 g | スライサーの値 |
| アーム | `sg90_1_L`・`_R`、`sg90_2`、`sg90_3`〜`sg90_5` の凹凸、`sg90_5_hand`、`pca9685_stopper_l`、`pca9685_stopper_r_top`（2） | 13 | 93.5 g | スライサーの値 |
| ハンド | `sg90_plate_1`（2）、`sg90_plate_2`（2）、`sg90_base`（2）、`arm_hand`（2） | 8 | 105.2 g | スライサーの値 |
| 移動ロボット | `dc_motor_caster`、`tt_motor_bottom`、`tt_motor_stopper1`（2）、`tt_motor_stopper2_LR` | 5 | 54.0 g | スライサーの値 |
| エンコーダ付き移動ロボット | `DG1D-E_bottom`、`DG01D-E_stopper1_L`・`_R`、`DG01D-E_stopper2_LR` | 4 | 43.5 g | スライサーの値 |
| ナビゲーション | `ld19_base`、`ld19_stopper1`、`ld19_stopper2` | 3 | 34.1 g | スライサーの値 |
| 合計 | | 64 | 791.7 g | 各行の和 |

: ガイドごとの印刷する部品 {#tbl-hw05}

移動ロボットとエンコーダ付き移動ロボットは、どちらか一方を作ります。
マイコンのガイドの `in_base_plate_wire_hole`（13.9 g）は任意なので、数えていません。

材料の量は、OrcaSlicer 2.5.4で部品を1つずつスライスした値です。
設定は、[材料と印刷](/ja/architecture/design/hardware-print/)の条件にしました。
向きは、ガイドの画像の向きです。
印刷の失敗や、ブリムとパージの分は含みません。

1 kgのフィラメントの巻きは、事実上の標準です（[Fabbaloo](https://www.fabbaloo.com/2015/08/do-we-need-ultra-large-3d-printer-filament-spools)）。
全部の部品は1巻きに収まりますが、余りは少なくなります。

## 買う部品

@tbl-hw06に、ガイドごとの買う部品をまとめます。
店と型番は、各ガイドの表にあります。

| ガイド | 部品（数） | 根拠 |
|---|---|---|
| ベース | スマートフォン（手持ちのもの） | ベースのガイドの表 |
| マイコン | ESP32-DevKitC、6穴のブレッドボード（SAD101）、ジャンプワイヤー、電池ボックス（単3×4本）と電池スナップ、充電式の単3電池（4）と充電器、PCA9685、ミニブレッドボード、TB6612FNG | マイコンのガイドの表 |
| 首振り | MG996R（2） | 首振りのガイドの表 |
| アーム | SG90（4） | アームのガイドの表 |
| ハンド | SG90（2） | ハンドのガイドの表 |
| 移動ロボット | TTモーターとタイヤ、どこでもキャスターS | 移動ロボットのガイドの表 |
| エンコーダ付き移動ロボット | DG01D-E（2） | エンコーダ付き移動ロボットのガイドの表 |
| ナビゲーション | LD19、ブレッドボードとJST-ZHRのケーブル | ナビゲーションのガイドの表 |

: ガイドごとの買う部品 {#tbl-hw06}

PCA9685はサーボを使うガイド、TB6612FNGは台車のガイドを作るときだけ要ります。
部品は工具を使わず、はめ込みで付けます（READMEの説明）。
