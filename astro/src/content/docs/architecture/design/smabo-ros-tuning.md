---
title: "smabo-ros の調整"
description: "Nav2 の値を変えた理由と、LiDAR・IMU の扱いの根拠です。"
---

<div class="points">

**要点**

- Nav2 の値は、smabo の重さとモーターに合わせて変えた。
- LiDAR は 1 周に約 0.1 秒かかるので、回転中のゆがみを時刻で直す。
- スマホの IMU は雑音が少ないが、倍率の補正が要る。

</div>

## Nav2 の調整（smabo 向け）

`smabo_navigation/config/nav2_params.yaml` のうち、smabo の重さとモータに合わせて変えた値です。

| 項目 | 値 | 理由 |
|---|---|---|
| `FollowPath.rotate_to_goal_heading` | `true` | ゴールに着いたあとの向き合わせを RotationShim がその場回転で行う（DWB に任せると止まりかけの低速で時間がかかった） |
| `FollowPath.max_angular_accel` | `10.0` | RotationShim は「今の速度＋加速度÷周波数」までしか出さないので、2.0 では止まった状態から 0.2 rad/s しか出ず回らなかった |
| `acc_lim_theta` / `decel_lim_theta` | `8.0` / `-8.0` | DWB の探索範囲が最低回転速度に届くように |
| `min_speed_xy` / `min_speed_theta` | `0.05` / `0.75` | 遅すぎる指令ではモータが鳴るだけで動かない。どちらかを超える軌道だけを候補にする（OR） |
| `always_send_full_costmap` | `true`（global / local） | 差分（`costmap_updates`）を使わない表示でも、コストマップがずれて見えないように |
| velocity_smoother `feedback` | `OPEN_LOOP` | 実測の速度に引きずられず、指令を素直に滑らかにする |

## LiDAR スキャンの時刻と回転中の歪み補正

LiDAR は 1 周を約 0.1 秒かけて測ります。ロボットがその場で 1 rad/s で回ると、1 周の間に約 6° 向きが変わるので、
1 枚のスキャンが「ねじれ」ます。Cartographer は、i 番目の光線を `stamp + i × time_increment` に測ったとして、
オドメトリ（と IMU）からその瞬間の姿勢で光線を置き直し、このねじれを取り除きます。そのために次の 2 つをそろえています。

| どこで | 何を |
|---|---|
| smabo-esp32（`lidar_ld06.py`） | 光線を**測った順**（1 周の始まり＝LiDAR の生の角度 0 から）に並べる。時計回りの LiDAR では `angle_increment` が負。`stamp` は 1 周の始まり、`time_increment = scan_time / bins` |
| smabo-ros（`hub_bridge` の `clock_sync.py`） | ESP32 の時計（起動からの ms）を ROS の時刻に換算する。受信した時刻をそのまま使わない |

<pre class="mermaid">
sequenceDiagram
    participant L as LiDAR（時計回り）
    participant E as smabo-esp32
    participant R as hub_bridge（smabo-app 経由）
    participant C as Cartographer

    Note over L,E: 1 周（約 0.1 秒）：生の角度 0° → 359° の順に測る
    L-&gt;&gt;E: 点（UART）
    E-&gt;&gt;E: ranges[i] = 生の角度 i° の距離（測った順）
    E-&gt;&gt;R: /scan（stamp = 1 周の始まり[ESP32 の時計]、time_increment、scan_time）
    Note over E,R: Wi-Fi の遅れ：ふつう数 ms、まれに 1 秒近く
    R-&gt;&gt;R: 時計のずれ = 直近 30 秒の min(受信時刻 − (stamp + scan_time))
    R-&gt;&gt;C: /scan（stamp = ESP32 の stamp + 時計のずれ）
    C-&gt;&gt;C: 光線 i の時刻 = stamp + i × time_increment で姿勢を補間して置き直す
</pre>

- **受信時刻を使わない理由**: 実測では、スキャンの遅れは中央値で数 ms ですが、まとめて届くことがあり、90% 点で 50 ms、最大 1 秒でした。受信時刻を付けると、そのスキャンを「別の向きで測った」ことになります。
- **時計のずれの求め方**（`ClockSync`）: 直近 30 秒でいちばん速く届いたメッセージの「受信時刻 − 送信時刻」を時計のずれとします。ESP32 の時計の進み方のずれ（数十 ppm）は 30 秒の窓で追従し、ESP32 が再起動して時計が 0 に戻ったら（5 秒以上の飛び）推定し直します。実測では、換算後の stamp は前のスキャンの終わりと 0.2 ms 以内でつながりました。
- **シミュレータ**: smabo-sim の LiDAR は全方向を一瞬で測るので、`time_increment = 0`（補正しない）。

## スマホ IMU の評価（2026-11-22 の実測）

smabo-app の `/imu/data`（加速度・角速度）を、SLAM の回転推定に使えるかを実機で確かめました。
基準は LiDAR のスキャン照合（回転の前後で止まった状態のスキャンを比べ、一致誤差 4〜5 mm）です。

| 項目 | 結果 |
|---|---|
| 頻度・遅れ | 約 20 Hz。スマホの時計はホストより約 0.13 秒進んでいた（受信側で付け直す必要がある） |
| 静止時 | ジャイロの平均はほぼ 0、ばらつき 0.0005〜0.0015 rad/s（OS が補正済み） |
| 付け方 | 横向き・画面が前。スマホの x 軸が真上（加速度 +9.76 m/s²）。重力の向きでどちら向きに付けたかを判別できる |
| 回転量（実際 +370° / −365°） | ジャイロ +383° / −385°（**+4%**）、オドメトリ +353° / −351°（**−4%**） |
| 回転の速さの一致 | ジャイロとオドメトリの相関 0.99、時間のずれ 0.02 秒 |

<pre class="mermaid">
xychart-beta
    title "その場回転 1 回あたりの回転量（LiDAR = 基準）"
    x-axis ["左回り", "右回り"]
    y-axis "回転量 (deg, 絶対値)" 330 --&gt; 400
    bar [383, 385]
    bar [370, 365]
    bar [353, 351]
</pre>

> 棒は左から順にジャイロ・LiDAR（実際）・オドメトリ。ジャイロは多め、オドメトリは少なめで、どちらも一定の倍率（約 0.96 と約 1.045）で直せる。

結論: スマホ IMU は雑音が少なく使えますが、倍率の補正が要ります。1 スキャンの間（約 0.1 秒）の誤差は 0.3° 程度で
スキャン照合が直せるため、回転で地図がずれる主な原因ではありませんでした。主な原因は[スキャンのねじれ](#lidar-スキャンの時刻と回転中の歪み補正)と回転の速さで、
SLAM 中は回転を遅く（例えば 0.5 rad/s 程度に）すると改善が見込めます（未検証）。
