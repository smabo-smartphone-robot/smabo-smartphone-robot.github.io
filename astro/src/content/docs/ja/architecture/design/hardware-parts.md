---
title: "部品ごとの説明"
description: "印刷する部品の役割と形を、部品ごとに3Dで見せます。"
---

<div class="points">

**要旨**

- 部品ごとに、役割と使い方を書く。
- どの部品も、印刷する向き（ガイドの画像と同じ向き）の3Dで回して見られる。
- 材料は、OrcaSlicer 2.5.4でこの向きのまま測った値。

</div>

部品は、使うガイドごとに分けて並べます。
各部品には、次の項目を書きます。

- 説明：部品の役割と使い方。
- ファイル：smabo-hardwareの中の、STLファイルの場所。
- 数：そのガイドで印刷する個数。ガイドで使わない部品は「必要なときだけ」。
- 材料：部品1個の印刷に使うフィラメントの量。かっこの中は、そのうちのサポート材の量。
- 3Dビュー：印刷する向き（ガイドの画像と同じ向き）の形。ドラッグで回し、ホイールで拡大できる。格子は10 mm。

材料は、[材料と印刷](/ja/architecture/design/hardware-print/)の条件で、OrcaSlicer 2.5.4でスライスした値です。

## ベース

箱と、スマホを載せる部品です。

### base

箱の板です。
同じ部品を4個印刷して、はめ込んで箱にします。

- ファイル：`stl/base/base.stl`
- 数：4個
- 材料：20.31 g（うちサポート1.74 g）

<p>
  <iframe src="/parts3d/view.html?p=base/base.stl" title="baseの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_back_bread_board

箱の背面をふさぐカバーです。

- ファイル：`stl/base/cover_back_bread_board.stl`
- 数：1個
- 材料：43.0 g（うちサポート19.45 g）

<p>
  <iframe src="/parts3d/view.html?p=base/cover_back_bread_board.stl" title="cover_back_bread_boardの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_smartphone_base

スマホを載せる板です。

- ファイル：`stl/smart_phone/cover_smartphone_base.stl`
- 数：1個
- 材料：44.19 g（うちサポート7.1 g）

<p>
  <iframe src="/parts3d/view.html?p=smart_phone/cover_smartphone_base.stl" title="cover_smartphone_baseの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### smartphone_long_width_75_height_11

スマホの長い辺を押さえる部品です。
手持ちのスマホに合わせて、大きさを変えてから印刷します。

- ファイル：`stl/smart_phone/smartphone_long_width_75_height_11.stl`
- 数：2個
- 材料：6.75 g（うちサポート0.72 g）

<p>
  <iframe src="/parts3d/view.html?p=smart_phone/smartphone_long_width_75_height_11.stl" title="smartphone_long_width_75_height_11の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### smartphone_short_width_37_height_11

スマホの短い辺を押さえる部品です。
手持ちのスマホに合わせて、大きさを変えてから印刷します。

- ファイル：`stl/smart_phone/smartphone_short_width_37_height_11.stl`
- 数：2個
- 材料：2.96 g（うちサポート0.28 g）

<p>
  <iframe src="/parts3d/view.html?p=smart_phone/smartphone_short_width_37_height_11.stl" title="smartphone_short_width_37_height_11の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### half_wall_plate

箱の面の穴をふさぐ板です。
1つの穴を、この部品2枚でふさぎます。
2枚目は、180度回して付けます。

- ファイル：`stl/base/half_wall_plate.stl`
- 数：6個
- 材料：10.44 g（サポートなし）

<p>
  <iframe src="/parts3d/view.html?p=base/half_wall_plate.stl" title="half_wall_plateの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## マイコン

ブレッドボードとサーボドライバーを、箱に付ける部品です。

### bread_board_stopper_bottom_l

ブレッドボードを固定する部品です。

- ファイル：`stl/base/bread_board_stopper_bottom_l.stl`
- 数：1個
- 材料：0.88 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=base/bread_board_stopper_bottom_l.stl" title="bread_board_stopper_bottom_lの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### bread_board_stopper_bottom_r

ブレッドボードを固定する部品です。

- ファイル：`stl/base/bread_board_stopper_bottom_r.stl`
- 数：1個
- 材料：0.88 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=base/bread_board_stopper_bottom_r.stl" title="bread_board_stopper_bottom_rの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### bread_board_stopper

ブレッドボードを固定する部品です。

- ファイル：`stl/base/bread_board_stopper.stl`
- 数：1個
- 材料：0.35 g（うちサポート0.01 g）

<p>
  <iframe src="/parts3d/view.html?p=base/bread_board_stopper.stl" title="bread_board_stopperの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mini_bread_board_stand

ミニブレッドボードの台です。
ミニブレッドボードは、裏の粘着テープで貼り付けます。

- ファイル：`stl/base/mini_bread_board_stand.stl`
- 数：1個
- 材料：6.34 g（うちサポート0.23 g）

<p>
  <iframe src="/parts3d/view.html?p=base/mini_bread_board_stand.stl" title="mini_bread_board_standの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pca9685_stopper_l

サーボドライバー（PCA9685）を固定する部品です。
アームを作るときは、PCA9685を箱の上に付け替えるのにも使います。

- ファイル：`stl/base/pca9685_stopper_l.stl`
- 数：1個
- 材料：2.37 g（うちサポート0.14 g）

<p>
  <iframe src="/parts3d/view.html?p=base/pca9685_stopper_l.stl" title="pca9685_stopper_lの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pca9685_stopper_r_bottom

サーボドライバー（PCA9685）を固定する部品です。

- ファイル：`stl/base/pca9685_stopper_r_bottom.stl`
- 数：1個
- 材料：0.55 g（うちサポート0.09 g）

<p>
  <iframe src="/parts3d/view.html?p=base/pca9685_stopper_r_bottom.stl" title="pca9685_stopper_r_bottomの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pca9685_stopper_r_top

サーボドライバー（PCA9685）を固定する部品です。
アームを作るときは、2個使ってPCA9685を箱の上に付け替えます。

- ファイル：`stl/base/pca9685_stopper_r_top.stl`
- 数：1個
- 材料：0.63 g（うちサポート0.1 g）

<p>
  <iframe src="/parts3d/view.html?p=base/pca9685_stopper_r_top.stl" title="pca9685_stopper_r_topの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### in_base_plate_wire_hole

箱の中の仕切りとして使える部品です。
作らなくてもかまいません。

- ファイル：`stl/base/in_base_plate_wire_hole.stl`
- 数：1個
- 材料：13.91 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=base/in_base_plate_wire_hole.stl" title="in_base_plate_wire_holeの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## 首振り

首を左右（パン）と上下（チルト）に振る部品です。サーボはMG996Rを使います。

### pan_stand_left

パンのMG996Rを固定する部品です。
`pan_stand_right` と2つで固定します。

- ファイル：`stl/neck/mg996r/pan_stand_left.stl`
- 数：1個
- 材料：46.81 g（うちサポート7.09 g）

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/pan_stand_left.stl" title="pan_stand_leftの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pan_stand_right

パンのMG996Rを固定する部品です。
`pan_stand_left` と2つで固定します。

- ファイル：`stl/neck/mg996r/pan_stand_right.stl`
- 数：1個
- 材料：47.91 g（うちサポート7.89 g）

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/pan_stand_right.stl" title="pan_stand_rightの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pan_plate_top

パンのMG996Rに上から被せ、ホーンにはめる部品です。

- ファイル：`stl/neck/mg996r/pan_plate_top.stl`
- 数：1個
- 材料：12.59 g（うちサポート1.01 g）

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/pan_plate_top.stl" title="pan_plate_topの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_holder_top

チルトのMG996Rを、上から押さえる部品です。
`tilt_holder_bottom` と上下から挟んで、サーボの位置を決めます。

- ファイル：`stl/neck/mg996r/tilt_holder_top.stl`
- 数：1個
- 材料：11.14 g（うちサポート1.37 g）

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_holder_top.stl" title="tilt_holder_topの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_holder_bottom

チルトのMG996Rを、下から支える部品です。

- ファイル：`stl/neck/mg996r/tilt_holder_bottom.stl`
- 数：1個
- 材料：26.01 g（うちサポート2.15 g）

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_holder_bottom.stl" title="tilt_holder_bottomの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_holder_side

首の横の部品で、電池の台を持ちます。

- ファイル：`stl/neck/mg996r/tilt_holder_side.stl`
- 数：1個
- 材料：24.0 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_holder_side.stl" title="tilt_holder_sideの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_post

チルトのサーボのホーンにはめて、首を支える部品です。
ホーンがぴったり入るくぼみを持ちます。
左にも柱があり、首を左右の両側で支えます。

- ファイル：`stl/neck/mg996r/tilt_post.stl`
- 数：1個
- 材料：28.51 g（うちサポート10.58 g）

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_post.stl" title="tilt_postの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_horn_lid

`tilt_post` のくぼみを、上からふさぐ蓋です。
ホーンが上へ抜けるのを防ぎます。
直径5 mmのピン3本を、`tilt_post` の穴にはめます。

- ファイル：`stl/neck/mg996r/tilt_horn_lid.stl`
- 数：1個
- 材料：2.78 g（うちサポート0.54 g）

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_horn_lid.stl" title="tilt_horn_lidの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## アーム

SG90を4個使うアームの部品です。

### sg90_1_L

根元のSG90を固定して、箱に付ける部品です。

- ファイル：`stl/arm/sg90/sg90_1_L.stl`
- 数：1個
- 材料：17.08 g（うちサポート2.86 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_1_L.stl" title="sg90_1_Lの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_1_R

根元のSG90を固定して、箱に付ける部品です。

- ファイル：`stl/arm/sg90/sg90_1_R.stl`
- 数：1個
- 材料：16.98 g（うちサポート2.69 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_1_R.stl" title="sg90_1_Rの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_2

根元のSG90に上から被せ、ホーンにはめる部品です。

- ファイル：`stl/arm/sg90/sg90_2.stl`
- 数：1個
- 材料：8.99 g（うちサポート0.3 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_2.stl" title="sg90_2の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_3_concave

`sg90_3_convex` と組み合わせて、アームの本体にする部品です。

- ファイル：`stl/arm/sg90/sg90_3_concave.stl`
- 数：1個
- 材料：7.07 g（うちサポート1.69 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_3_concave.stl" title="sg90_3_concaveの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_3_convex

`sg90_3_concave` と組み合わせて、アームの本体にする部品です。

- ファイル：`stl/arm/sg90/sg90_3_convex.stl`
- 数：1個
- 材料：7.31 g（うちサポート1.76 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_3_convex.stl" title="sg90_3_convexの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_4_concave

`sg90_4_convex` と組み合わせて、アームの本体にする部品です。

- ファイル：`stl/arm/sg90/sg90_4_concave.stl`
- 数：1個
- 材料：13.65 g（うちサポート5.48 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_4_concave.stl" title="sg90_4_concaveの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_4_convex

`sg90_4_concave` と組み合わせて、アームの本体にする部品です。

- ファイル：`stl/arm/sg90/sg90_4_convex.stl`
- 数：1個
- 材料：7.87 g（うちサポート0.09 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_4_convex.stl" title="sg90_4_convexの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_5_concave

`sg90_5_convex` と組み合わせて、アームの本体にする部品です。

- ファイル：`stl/arm/sg90/sg90_5_concave.stl`
- 数：1個
- 材料：7.11 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_5_concave.stl" title="sg90_5_concaveの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_5_convex

`sg90_5_concave` と組み合わせて、アームの本体にする部品です。

- ファイル：`stl/arm/sg90/sg90_5_convex.stl`
- 数：1個
- 材料：14.79 g（うちサポート4.76 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_5_convex.stl" title="sg90_5_convexの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_5_hand

アームの本体を作ったあとに取り付ける部品です。

- ファイル：`stl/arm/sg90/sg90_5_hand.stl`
- 数：1個
- 材料：1.1 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_5_hand.stl" title="sg90_5_handの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## ハンド

左右に1本ずつ、SG90で動かすハンドの部品です。

### sg90_plate_1

SG90を固定して、箱に付ける部品です。

- ファイル：`stl/hand/sg90/sg90_plate_1.stl`
- 数：2個
- 材料：13.99 g（うちサポート1.72 g）

<p>
  <iframe src="/parts3d/view.html?p=hand/sg90/sg90_plate_1.stl" title="sg90_plate_1の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_plate_2

SG90を固定して、箱に付ける部品です。

- ファイル：`stl/hand/sg90/sg90_plate_2.stl`
- 数：2個
- 材料：13.97 g（うちサポート1.71 g）

<p>
  <iframe src="/parts3d/view.html?p=hand/sg90/sg90_plate_2.stl" title="sg90_plate_2の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_base

SG90に上から被せ、ホーンにはめる部品です。

- ファイル：`stl/hand/sg90/sg90_base.stl`
- 数：2個
- 材料：8.99 g（うちサポート0.3 g）

<p>
  <iframe src="/parts3d/view.html?p=hand/sg90/sg90_base.stl" title="sg90_baseの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### arm_hand

ハンドの部品です。
左右のハンドに1個ずつ使います。

- ファイル：`stl/hand/sg90/arm_hand.stl`
- 数：2個
- 材料：17.3 g（うちサポート1.15 g）

<p>
  <iframe src="/parts3d/view.html?p=hand/sg90/arm_hand.stl" title="arm_handの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## 移動ロボット

TTモーターで走る台車の部品です。

### dc_motor_caster

キャスターを貼る部品です。
エンコーダ付き移動ロボットでも使います。

- ファイル：`stl/mobile_robot/dc_motor_caster.stl`
- 数：1個
- 材料：4.61 g（うちサポート0.21 g）

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/dc_motor_caster.stl" title="dc_motor_casterの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tt_motor_bottom

TTモーターを付ける、底面の板です。

- ファイル：`stl/mobile_robot/tt_motor/tt_motor_bottom.stl`
- 数：1個
- 材料：30.3 g（うちサポート11.0 g）

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/tt_motor/tt_motor_bottom.stl" title="tt_motor_bottomの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tt_motor_stopper1

TTモーターを `tt_motor_bottom` に固定する部品です。

- ファイル：`stl/mobile_robot/tt_motor/tt_motor_stopper1.stl`
- 数：2個
- 材料：4.39 g（うちサポート0.18 g）

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/tt_motor/tt_motor_stopper1.stl" title="tt_motor_stopper1の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tt_motor_stopper2_LR

TTモーターを `tt_motor_bottom` に固定する部品です。

- ファイル：`stl/mobile_robot/tt_motor/tt_motor_stopper2_LR.stl`
- 数：1個
- 材料：10.33 g（うちサポート1.27 g）

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/tt_motor/tt_motor_stopper2_LR.stl" title="tt_motor_stopper2_LRの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## エンコーダ付き移動ロボット

エンコーダ付きのモーター（DG01D-E）で走る台車の部品です。

### DG1D-E_bottom

DG01D-Eを付ける、底面の板です。

- ファイル：`stl/mobile_robot/DG01D-E/DG1D-E_bottom.stl`
- 数：1個
- 材料：30.21 g（うちサポート12.66 g）

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/DG01D-E/DG1D-E_bottom.stl" title="DG1D-E_bottomの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### DG01D-E_stopper1_L

左のDG01D-Eを固定する部品です。

- ファイル：`stl/mobile_robot/DG01D-E/DG01D-E_stopper1_L.stl`
- 数：1個
- 材料：2.85 g（うちサポート0.07 g）

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/DG01D-E/DG01D-E_stopper1_L.stl" title="DG01D-E_stopper1_Lの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### DG01D-E_stopper1_R

右のDG01D-Eを固定する部品です。

- ファイル：`stl/mobile_robot/DG01D-E/DG01D-E_stopper1_R.stl`
- 数：1個
- 材料：2.85 g（うちサポート0.07 g）

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/DG01D-E/DG01D-E_stopper1_R.stl" title="DG01D-E_stopper1_Rの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### DG01D-E_stopper2_LR

左右のDG01D-Eを固定する部品です。

- ファイル：`stl/mobile_robot/DG01D-E/DG01D-E_stopper2_LR.stl`
- 数：1個
- 材料：7.62 g（うちサポート0.22 g）

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/DG01D-E/DG01D-E_stopper2_LR.stl" title="DG01D-E_stopper2_LRの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## ナビゲーション

LiDAR（LD19）を載せる部品です。

### ld19_base

LD19の土台です。

- ファイル：`stl/lidar/ld19/ld19_base.stl`
- 数：1個
- 材料：28.92 g（うちサポート3.74 g）

<p>
  <iframe src="/parts3d/view.html?p=lidar/ld19/ld19_base.stl" title="ld19_baseの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### ld19_stopper1

LD19を固定する部品です。

- ファイル：`stl/lidar/ld19/ld19_stopper1.stl`
- 数：1個
- 材料：3.82 g（うちサポート0.97 g）

<p>
  <iframe src="/parts3d/view.html?p=lidar/ld19/ld19_stopper1.stl" title="ld19_stopper1の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### ld19_stopper2

LD19を固定する部品です。

- ファイル：`stl/lidar/ld19/ld19_stopper2.stl`
- 数：1個
- 材料：1.35 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=lidar/ld19/ld19_stopper2.stl" title="ld19_stopper2の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## ガイドで使わない部品

READMEの部品の一覧には載っているが、ガイドでは使わない部品です。

### smabo_base

組み立てた状態の形です。
印刷するためではなく、組み立てを確かめるために置いています。

- ファイル：`stl/assembly/smabo_base.stl`
- 数：必要なときだけ
- 材料：249.98 g（うちサポート95.6 g）

<p>
  <iframe src="/parts3d/view.html?p=assembly/smabo_base.stl" title="smabo_baseの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### base_old

形を大きく変える前の、箱の板です。
前の版で組み立てた人が、同じ部品を刷り直せるように残しています。

- ファイル：`stl/base/base_old.stl`
- 数：必要なときだけ
- 材料：160.9 g（うちサポート76.54 g）

<p>
  <iframe src="/parts3d/view.html?p=base/base_old.stl" title="base_oldの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### in_base_plate_template

箱の中に付ける部品を新しく作るときの、もとの形です。

- ファイル：`stl/base/in_base_plate_template.stl`
- 数：必要なときだけ
- 材料：13.16 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=base/in_base_plate_template.stl" title="in_base_plate_templateの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mobile_battery_case_partition

モバイルバッテリーの箱の、仕切りの部品です。

- ファイル：`stl/battery_box/mobile_battery_case_partition.stl`
- 数：必要なときだけ
- 材料：7.58 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=battery_box/mobile_battery_case_partition.stl" title="mobile_battery_case_partitionの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mobile_battery_cover_template

モバイルバッテリーの箱の、カバーのもとの形です。

- ファイル：`stl/battery_box/mobile_battery_cover_template.stl`
- 数：必要なときだけ
- 材料：16.44 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=battery_box/mobile_battery_cover_template.stl" title="mobile_battery_cover_templateの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mobile_battery_cover_length_plus_7.5mm

モバイルバッテリーの箱のカバーを、7.5 mm長くした形です。

- ファイル：`stl/battery_box/mobile_battery_cover_length_plus_7.5mm.stl`
- 数：必要なときだけ
- 材料：24.38 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=battery_box/mobile_battery_cover_length_plus_7.5mm.stl" title="mobile_battery_cover_length_plus_7.5mmの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mobile_battery_cover_length_plus_15mm

モバイルバッテリーの箱のカバーを、15 mm長くした形です。

- ファイル：`stl/battery_box/mobile_battery_cover_length_plus_15mm.stl`
- 数：必要なときだけ
- 材料：26.89 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=battery_box/mobile_battery_cover_length_plus_15mm.stl" title="mobile_battery_cover_length_plus_15mmの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_camera_stand_bottom

Raspberry Piのカメラモジュールの台です。

- ファイル：`stl/camera/raspi_camera/raspi_camera_stand_bottom.stl`
- 数：必要なときだけ
- 材料：22.76 g（うちサポート0.48 g）

<p>
  <iframe src="/parts3d/view.html?p=camera/raspi_camera/raspi_camera_stand_bottom.stl" title="raspi_camera_stand_bottomの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_camera_stand_front

Raspberry Piのカメラモジュールの台です。

- ファイル：`stl/camera/raspi_camera/raspi_camera_stand_front.stl`
- 数：必要なときだけ
- 材料：29.84 g（うちサポート6.79 g）

<p>
  <iframe src="/parts3d/view.html?p=camera/raspi_camera/raspi_camera_stand_front.stl" title="raspi_camera_stand_frontの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### rp_lidar_a1_stand

LiDAR（RPLIDAR A1M8）の台です。

- ファイル：`stl/lidar/a1m8/rp_lidar_a1_stand.stl`
- 数：必要なときだけ
- 材料：38.69 g（うちサポート8.22 g）

<p>
  <iframe src="/parts3d/view.html?p=lidar/a1m8/rp_lidar_a1_stand.stl" title="rp_lidar_a1_standの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_magsage

MagSafe互換のマウントの部品です。

- ファイル：`stl/magsafe/cover_magsage.stl`
- 数：必要なときだけ
- 材料：50.91 g（うちサポート15.35 g）

<p>
  <iframe src="/parts3d/view.html?p=magsafe/cover_magsage.stl" title="cover_magsageの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_stand

Raspberry Piの台です。

- ファイル：`stl/raspi/raspi_stand.stl`
- 数：必要なときだけ
- 材料：43.61 g（うちサポート7.75 g）

<p>
  <iframe src="/parts3d/view.html?p=raspi/raspi_stand.stl" title="raspi_standの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_stopper1

Raspberry Piを固定する部品です。

- ファイル：`stl/raspi/raspi_stopper1.stl`
- 数：必要なときだけ
- 材料：0.52 g（うちサポート0.02 g）

<p>
  <iframe src="/parts3d/view.html?p=raspi/raspi_stopper1.stl" title="raspi_stopper1の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_stopper2

Raspberry Piを固定する部品です。

- ファイル：`stl/raspi/raspi_stopper2.stl`
- 数：必要なときだけ
- 材料：0.61 g（うちサポート0.03 g）

<p>
  <iframe src="/parts3d/view.html?p=raspi/raspi_stopper2.stl" title="raspi_stopper2の3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_top_plate

Raspberry Piの上の板です。

- ファイル：`stl/raspi/raspi_top_plate.stl`
- 数：必要なときだけ
- 材料：20.71 g（うちサポート0.21 g）

<p>
  <iframe src="/parts3d/view.html?p=raspi/raspi_top_plate.stl" title="raspi_top_plateの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### poll_25mm

Raspberry Piの部品に使う、長さ25 mmの柱です。

- ファイル：`stl/raspi/poll_25mm.stl`
- 数：必要なときだけ
- 材料：0.95 g（うちサポート0.09 g）

<p>
  <iframe src="/parts3d/view.html?p=raspi/poll_25mm.stl" title="poll_25mmの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_template

面に付ける部品を新しく作るときの、もとの形です。
箱の穴に合う差し込み部分だけを持ちます。

- ファイル：`stl/template/cover_template.stl`
- 数：必要なときだけ
- 材料：37.9 g（うちサポート0.0 g）

<p>
  <iframe src="/parts3d/view.html?p=template/cover_template.stl" title="cover_templateの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_back_template

背面に付ける部品を新しく作るときの、もとの形です。

- ファイル：`stl/template/cover_back_template.stl`
- 数：必要なときだけ
- 材料：42.73 g（うちサポート8.02 g）

<p>
  <iframe src="/parts3d/view.html?p=template/cover_back_template.stl" title="cover_back_templateの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_back_depth_5_template

背面に付ける部品の、厚さ5 mmのもとの形です。

- ファイル：`stl/template/cover_back_depth_5_template.stl`
- 数：必要なときだけ
- 材料：53.06 g（うちサポート11.65 g）

<p>
  <iframe src="/parts3d/view.html?p=template/cover_back_depth_5_template.stl" title="cover_back_depth_5_templateの3Dビュー"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>
