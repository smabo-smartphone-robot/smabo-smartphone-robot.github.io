---
title: "関節・走行・センサーの共通の情報"
description: "ロボットを動かす機器やセンサーが変わっても、上の仕組みを変えずに済ませるための情報です。"
---

<div class="points">

**要旨**

- 動かす側はマイコンの設定を読まず、サーバーが配る `/joint_info` と `/mobile_robot_info` だけを読む。
- ほかの機器は、同じ情報を自分で送ればマイコンの代わりになれる。
- 距離センサーは `/range` を送るだけで、障害物の手前で止まるのに使われる。

</div>

## 位置と向きの測り方

位置・向き・大きさは、どの情報でも `base_link` から同じ向きで測ります（@fig-g63）。

![上から見たsmabo。base_linkは本体の箱の底の中心で、前がx、左がy、左回りが正。車輪の間隔はdc.wheel_separation、本体の端はbodyのfront・back・left・right、距離センサーはx・y・yawで書く。LiDARの生の角度はlidar.clockwiseとangle_offsetで、左回りが正の角度に直す](/images/design/robot_frames.drawio.svg)

: 位置と向きの測り方 {#fig-g63}

## 動かす機器の情報（/joint_info・/mobile_robot_info）

### しくみ

ロボットを動かす機器（今は主にマイコン）は変わりうるものとし、関節や台車を動かす側は、その機器の設定を直接読みません。
代わりに、機器が自分で送り、サーバーがまとめて配る2つの情報を読みます。
この情報が届く前と後で何が変わるかは、[ロボットの機器](/architecture/design/routing/#ロボットの機器)の図にあります（@fig-c43）。

![smabo-mcuやほかの機器が /joint_infoと /mobile_robot_infoを送り、サーバーがまとめて配る。関節の一覧はLLMのツール・smabo-web・画像処理の追従・外部のプログラム、走行の情報はLLMのツール・オドメトリー・smabo-web・外部のプログラムが使う](/images/design/robot_info_flow.drawio.svg)

: 共通の情報の流れ {#fig-c43}

@tbl-h69に、共通の情報の中身をまとめます。

| 情報 | 中身 | マイコンでの作り方 |
|---|---|---|
| `/joint_info` | 関節の名前・種類（回転 / 直動）・範囲・速さの上限・有効か・実際の角度を読めるか。任意でアームの形（`arms`） | 設定の `servos` と `arms` から |
| `/mobile_robot_info` | 走れるか・動いた量を測れるか・速さの上限・横に動けるか（`max_lateral`）・車輪の間隔と半径・`/odom` のframe名と共分散 | 設定の `dc`・`encoder` と、台車の`LATERAL`から |

: 共通の情報の中身 {#tbl-h69}

- 機器は、つないだときと、内容が変わったときに送る。
- サーバーは、まとめた内容が変わったときと、新しく申し込まれたときに配る。関節の一覧は、すべての機器の分を1つにする。移動ロボットの情報は、走れる機器のうち先に知らせたものを使う。切れた機器の分は消える。
- 単位は `/joint_trajectory`・`/joint_states` と同じrad・m・秒。チャンネルやパルス幅のような部品ごとの値はマイコンの設定に残り、見るのは設定画面だけ。
- `arms` は、`base_link` から手先までの関節の並び（URDFのjointと同じ意味）。マイコンでは設定の `arms` にあり、既定はsmaboのアーム。

@fig-g79に、アームの形のたどり方を示します。

![右横から見たsmaboのアーム。base_linkから ① arm_joint_1（xyz 0.010 0 0.105、縦の軸）、② arm_joint_2（xyz 0 0 0.0365、前後に倒す軸）とたどる。続けて ③ arm_joint_3（xyz 0 0 0.0515）、④ 手先（xyz 0.0125 0.0012 0.06745）とたどる。次の段は、回ったあとの向きで進む](/images/design/robot_arm.drawio.svg)

: アームの形のたどり方 {#fig-g79}

マイコン以外のプログラムが機器になるときは、`/cmd_vel` が0.5秒とぎれたら止まる、サーバーとの接続が切れたら止まる、という決まりを機器の側で守ります。
詳しくはsmabo-protocolのREADME「ロボットの機器になる方法」を参照してください。

## 距離センサーと障害物（/range・ /sensor_info）

障害物の手前で止まる判断は、サーバーの `obstacles.dart` が行います。センサーの種類は知らず、どの値も「ロボットのまわりの床の上の点」に直してから見ます。
そのため、`/range` を送るだけで、どのセンサーも使えます（@fig-j33）。

![LiDARの /scan、自分で足したセンサーの /range、ほかの機器の /rangeと /sensor_info、smabo-mcuの /sensor_infoをobstacles.dartがまとめる。obstacles.dartは、進む先の空きを調べる。moveは近づくと遅くして10 cm手前で止まり、get_distancesは距離を答える](/images/design/obstacles.drawio.svg)

: 距離センサーと障害物（/range ・ /sensor_info）{#fig-j33}

@tbl-k66に、距離センサーと障害物（/range ・ /sensor_info）をまとめます。

| 決まり | 値 |
|---|---|
| 見る範囲 | 進む向きの、ロボットの幅（両側に2 cmの余裕）の中 |
| 止まる位置 | ロボットの端から10 cm手前。結果は `aborted`（`obstacle`）で、残りの距離と、見つけたセンサーの名前を返す |
| 古い値 | 0.6秒より古い値は使わない。走行中にセンサーの値が来なくなったら止まる（`distance_sensor_went_silent`） |
| センサーがないとき | 止まらずに走り、結果で「見ていない」と伝える |
| その場で回るとき | 体の角が通る円（smaboでは半径約11 cm）より3 cm外までに点があれば止まる。体の中のLiDARの点は、自分の部品として見ない |
| ロボットの大きさ | `/mobile_robot_info` の `front`・`back`・`left`・`right`。なければsmaboの大きさ（前7 cm・後ろ7.5 cm・左右8 cm） |

: 距離センサーと障害物（/range ・ /sensor_info）{#tbl-k66}

止まるのはLLMとMCPのツール `move`・`move_sideways`・`turn` だけです。人の操作や、外部のナビゲーションには働きません。
