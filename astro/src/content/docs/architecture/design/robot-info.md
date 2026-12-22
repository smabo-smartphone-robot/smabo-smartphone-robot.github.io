---
title: "関節・走行・センサーの共通の情報"
description: "ロボットを動かす機器やセンサーが変わっても、上の仕組みを変えずに済ませるための情報です。"
---

<div class="points">

**要点**

- 動かす側は ESP32 の設定を読まず、サーバーが配る `/joint_info` と `/mobile_robot_info` だけを読む。
- ほかの機器は、同じ情報を自分で送れば ESP32 の代わりになれる。
- 距離センサーは `/range` を送るだけで、障害物の手前で止まるのに使われる。

</div>

## 位置と向きの測り方

位置・向き・大きさは、どの情報でも `base_link` から同じ向きで測ります。

![上から見た smabo。base_link は本体の箱の底の中心で、前が x、左が y、左回りが正。車輪の間隔は dc.wheel_separation、本体の端は body の front・back・left・right、距離センサーは x・y・yaw で書く。LiDAR の生の角度は lidar.clockwise と angle_offset で、左回りが正の角度に直す](/images/design_robot_frames.webp)

## 動かす機器の情報（/joint_info・/mobile_robot_info）

### しくみ

ロボットを動かす機器（今は主に ESP32）は変わりうるものとし、関節や台車を動かす側は、その機器の設定を直接読みません。
代わりに、機器が自分で送り、サーバーがまとめて配る 2 つの情報を読みます。
この情報が届く前と後で何が変わるかは、[ロボットの機器](/architecture/design/communication/#ロボットの機器)の図にあります。

![smabo-esp32 やほかの機器が /joint_info と /mobile_robot_info を送り、サーバーがまとめて配る。関節の一覧は LLM のツール・smabo-web・画像処理の追従・外部のプログラム、走行の情報は LLM のツール・オドメトリ・smabo-web・外部のプログラムが使う](/images/design/robot_info_flow.drawio.svg)

| 情報 | 中身 | ESP32 での作り方 |
|---|---|---|
| `/joint_info` | 関節の名前・種類（回転 / 直動）・範囲・速さの上限・有効か・実際の角度を読めるか。任意でアームの形（`arms`） | 設定の `servos` と `arms` から |
| `/mobile_robot_info` | 走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径・`/odom` の frame 名と共分散 | 設定の `dc`・`encoder` から |

- 機器は、つないだときと、内容が変わったときに送ります。
- サーバーは、まとめた内容が変わったときと、新しく申し込まれたときに配ります。関節の一覧は、すべての機器の分を 1 つにします。移動ロボットの情報は、走れる機器のうち先に知らせたものを使います。切れた機器の分は消えます。
- 単位は `/joint_trajectory`・`/joint_states` と同じ rad・m・秒です。チャンネルやパルス幅のような部品ごとの値は ESP32 の設定に残り、見るのは設定画面だけです。
- `arms` は、`base_link` から手先までの関節の並び（URDF の joint と同じ意味）です。ESP32 では設定の `arms` にあり、既定は smabo のアームです。

![右横から見た smabo のアーム。base_link から ① arm_joint_1（xyz 0.010, 0, 0.105、縦の軸）、② arm_joint_2（xyz 0, 0, 0.0365、前後に倒す軸）、③ arm_joint_3（xyz 0, 0, 0.0515）、④ 手先（xyz 0.0125, 0.0012, 0.06745）と順にたどる。次の段は、回ったあとの向きで進む](/images/design_robot_arm.webp)

ESP32 以外のプログラムが機器になるときは、`/cmd_vel` が 0.5 秒とぎれたら止まる、サーバーとの接続が切れたら止まる、という決まりを機器の側で守ります。
詳しくは smabo-protocol の README「ロボットの機器になる方法」を参照してください。

## 距離センサーと障害物（/range ・ /sensor_info）

障害物の手前で止まる判断は、サーバーの `obstacles.dart` が行います。センサーの種類は知らず、どの値も「ロボットのまわりの床の上の点」に直してから見ます。
そのため、`/range` を送るだけで、どのセンサーも使えます。

![LiDAR の /scan、自分で足したセンサーの /range、ほかの機器の /range と /sensor_info、smabo-esp32 の /sensor_info を obstacles.dart がまとめ、進む先の空きを調べる。move は近づくと遅くして 10 cm 手前で止まり、get_distances は距離を答える](/images/design/obstacles.drawio.svg)

| 決まり | 値 |
|---|---|
| 見る範囲 | 進む向きの、ロボットの幅（両側に 2 cm の余裕）の中 |
| 止まる位置 | ロボットの端から 10 cm 手前。結果は `aborted`（`obstacle`）で、残りの距離と、見つけたセンサーの名前を返す |
| 古い値 | 0.6 秒より古い値は使わない。走行中にセンサーの値が来なくなったら止まる（`distance_sensor_went_silent`） |
| センサーがないとき | 止まらずに走り、結果で「見ていない」と伝える |
| ロボットの大きさ | `/mobile_robot_info` の `front`・`back`・`left`・`right`。なければ smabo の大きさ（前 7 cm・後ろ 7.5 cm・左右 8 cm） |

止まるのは LLM と MCP のツール `move` だけです。人の操作や、外部のナビゲーションには働きません。
