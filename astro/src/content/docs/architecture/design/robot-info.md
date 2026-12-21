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

## 動かす機器の情報（/joint_info・/mobile_robot_info）

### しくみ

ロボットを動かす機器（今は主に ESP32）は変わりうるものとし、関節や台車を動かす側は、その機器の設定を直接読みません。
代わりに、機器が自分で送り、サーバーがまとめて配る 2 つの情報を読みます。
この情報が届く前と後で何が変わるかは、[ロボットの機器](/architecture/design/communication/#ロボットの機器)の図にあります。

<pre class="mermaid">
flowchart LR
    esp["smabo-esp32&lt;br/&gt;設定から作る（robot_info.py）"] --&gt;|"/joint_info・/mobile_robot_info"| hub{{"サーバー&lt;br/&gt;まとめる（robot.dart）"}}
    own["ほかの機器"] --&gt;|"/joint_info・/mobile_robot_info"| hub
    hub --&gt; j["/joint_info&lt;br/&gt;関節の一覧"]
    hub --&gt; b["/mobile_robot_info&lt;br/&gt;移動ロボットの情報"]
    j --&gt; u["LLM のツール・smabo-web・画像処理の追従・外部のプログラム"]
    b --&gt; v["LLM のツール・オドメトリ・smabo-web・外部のプログラム"]
</pre>

| 情報 | 中身 | ESP32 での作り方 |
|---|---|---|
| `/joint_info` | 関節の名前・種類（回転 / 直動）・範囲・速さの上限・有効か・実際の角度を読めるか。任意でアームの形（`arms`） | 設定の `servos` と `arms` から |
| `/mobile_robot_info` | 走れるか・動いた量を測れるか・速さの上限・車輪の間隔と半径・`/odom` の frame 名と共分散 | 設定の `dc`・`encoder` から |

- 機器は、つないだときと、内容が変わったときに送ります。
- サーバーは、まとめた内容が変わったときと、新しく申し込まれたときに配ります。関節の一覧は、すべての機器の分を 1 つにします。移動ロボットの情報は、走れる機器のうち先に知らせたものを使います。切れた機器の分は消えます。
- 単位は `/joint_trajectory`・`/joint_states` と同じ rad・m・秒です。チャンネルやパルス幅のような部品ごとの値は ESP32 の設定に残り、見るのは設定画面だけです。
- `arms` は、`base_link` から手先までの関節の並び（URDF の joint と同じ意味）です。ESP32 では設定の `arms` にあり、既定は smabo のアームです。

ESP32 以外のプログラムが機器になるときは、`/cmd_vel` が 0.5 秒とぎれたら止まる、サーバーとの接続が切れたら止まる、という決まりを機器の側で守ります。
詳しくは smabo-protocol の README「ロボットの機器になる方法」を参照してください。

## 距離センサーと障害物（/range ・ /sensor_info）

障害物の手前で止まる判断は、サーバーの `obstacles.dart` が行います。センサーの種類は知らず、どの値も「ロボットのまわりの床の上の点」に直してから見ます。
そのため、`/range` を送るだけで、どのセンサーも使えます。

<pre class="mermaid">
flowchart LR
    li["LiDAR"] --&gt;|"/scan"| ob{{"obstacles.dart&lt;br/&gt;進む先の空き"}}
    us["自分で足したセンサー&lt;br/&gt;sensor_〇〇.py"] --&gt;|"/range"| ob
    pc["ほかの機器&lt;br/&gt;（Raspberry Pi など）"] --&gt;|"/range・/sensor_info"| ob
    cfg["smabo-esp32&lt;br/&gt;設定の sensors・lidar"] --&gt;|"/sensor_info（取り付け位置）"| ob
    ob --&gt; mv["move&lt;br/&gt;近づくと遅くし、10 cm 手前で止まる"]
    ob --&gt; gd["get_distances"]
</pre>

| 決まり | 値 |
|---|---|
| 見る範囲 | 進む向きの、ロボットの幅（両側に 2 cm の余裕）の中 |
| 止まる位置 | ロボットの端から 10 cm 手前。結果は `aborted`（`obstacle`）で、残りの距離と、見つけたセンサーの名前を返す |
| 古い値 | 0.6 秒より古い値は使わない。走行中にセンサーの値が来なくなったら止まる（`distance_sensor_went_silent`） |
| センサーがないとき | 止まらずに走り、結果で「見ていない」と伝える |
| ロボットの大きさ | `/mobile_robot_info` の `front`・`back`・`left`・`right`。なければ smabo の大きさ（前 7 cm・後ろ 7.5 cm・左右 8 cm） |

止まるのは LLM と MCP のツール `move` だけです。人の操作や、外部のナビゲーションには働きません。
