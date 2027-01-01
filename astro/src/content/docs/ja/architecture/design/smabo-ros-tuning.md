---
title: "smabo-rosの調整"
description: "Nav2の値を変えた理由と、LiDAR・IMUの扱いの根拠です。"
---

<div class="points">

**要旨**

- Nav2の値は、smaboの重さとモーターに合わせて変えた。
- LiDARは1周に約0.1秒かかるので、回転中のゆがみを時刻で直す。
- スマホのIMUは雑音が少ないが、倍率の補正が要る。

</div>

## Nav2の調整（smabo向け）

`smabo_navigation/config/nav2_params.yaml` のうち、smaboの重さとモーターに合わせて変えた値です（@tbl-e85）。

| 項目 | 値 | 理由 |
|---|---|---|
| `FollowPath.rotate_to_goal_heading` | `true` | ゴールに着いたあとの向き合わせをRotationShimがその場での旋回で行う（DWBに任せると止まりかけの低速で時間がかかった） |
| `FollowPath.max_angular_accel` | `10.0` | RotationShimは「今の速度＋加速度÷周波数」までしか出さないので、2.0では止まった状態から0.2 rad/sしか出ず回らなかった |
| `acc_lim_theta` / `decel_lim_theta` | `8.0` / `-8.0` | DWBの探索範囲が最低回転速度に届くように |
| `min_speed_xy` / `min_speed_theta` | `0.05` / `0.75` | 遅すぎる指令ではモーターが鳴るだけで動かない。どちらかを超える軌道だけを候補にする（OR） |
| `always_send_full_costmap` | `true`（global / local） | 差分（`costmap_updates`）を使わない表示でも、コストマップがずれて見えないように |
| velocity_smoother `feedback` | `OPEN_LOOP` | 実測の速度に引きずられず、指令を素直に滑らかにする |

: Nav2の調整（smabo向け）{#tbl-e85}

## LiDARスキャンの時刻と回転中の歪み補正

LiDARは1周を約0.1秒かけて測ります。ロボットがその場にとどまって1 rad/sで回ると、1周の間に約6° 向きが変わるので、
1枚のスキャンが「ねじれ」ます。Cartographerは、i番目の光線を `stamp + i × time_increment` に測ったものとして扱います。そして、
オドメトリー（とIMU）からその瞬間の姿勢で光線を置き直し、このねじれを取り除きます。そのために次の2つをそろえています（@tbl-f3）。

| どこで | 何を |
|---|---|
| smabo-mcu（`lidar_ld06.py`） | 光線を**測った順**（1周の始まり＝LiDARの生の角度0から）に並べる。時計回りのLiDARでは `angle_increment` が負。`stamp` は1周の始まり、`time_increment = scan_time / bins` |
| smabo-ros（`server_bridge` の `clock_sync.py`） | マイコンの時計（起動からのms）をROSの時刻に換算する。受信した時刻をそのまま使わない |

: 時刻と歪み補正の分担 {#tbl-f3}

@fig-d55に、1周のスキャンの時刻を示します。

<pre class="mermaid">
sequenceDiagram
    participant L as LiDAR（時計回り）
    participant E as smabo-mcu
    participant R as server_bridge（smabo-app経由）
    participant C as Cartographer

    Note over L,E: 1周（約0.1秒）：生の角度0° → 359° の順に測る
    L-&gt;&gt;E: 点（UART）
    E-&gt;&gt;E: ranges[i] = 生の角度i° の距離（測った順）
    E-&gt;&gt;R: /scan（stamp = 1周の始まり[マイコンの時計]、time_increment、scan_time）
    Note over E,R: Wi-Fiの遅れ：ふつう数ms、まれに1秒近く
    R-&gt;&gt;R: 時計のずれ = 直近30秒のmin(受信時刻 − (stamp + scan_time))
    R-&gt;&gt;C: /scan（stamp = マイコンのstamp + 時計のずれ）
    C-&gt;&gt;C: 光線iの時刻 = stamp + i × time_incrementで姿勢を補間して置き直す
</pre>

: 1周のスキャンの時刻 {#fig-d55}

- **受信時刻を使わない理由**: 実測では、スキャンの遅れは中央値で数msですが、まとめて届くことがあり、90% 点で50 ms、最大1秒でした。受信時刻を付けると、そのスキャンを「別の向きで測った」ことになる。
- **時計のずれの求め方**（`ClockSync`）: 直近30秒でいちばん速く届いたメッセージの「受信時刻 − 送信時刻」を時計のずれとする。マイコンの時計の進み方のずれ（数十ppm）は30秒の窓で追従し、マイコンが再起動して時計が0に戻ったら（5秒以上の飛び）推定し直す。実測では、換算後のstampは前のスキャンの終わりと0.2 ms以内でつながった。
- **シミュレーター**: smabo-simのLiDARは全方向を一瞬で測るので、`time_increment = 0`（補正しない）。

## スマホIMUの評価（2026-11-22の実測）

smabo-appの `/imu/data`（加速度・角速度）を、SLAMの回転推定に使えるかを実機で確かめました。
基準はLiDARのスキャン照合（回転の前後で止まった状態のスキャンを比べ、スキャンどうしのずれ4〜5 mm）です（@tbl-h15）。

| 項目 | 結果 |
|---|---|
| 頻度・遅れ | 約20 Hz。スマホの時計はホストより約0.13秒進んでいた（受信側で付け直す必要がある） |
| 静止時 | ジャイロの平均はほぼ0、ばらつき0.0005〜0.0015 rad/s（OSが補正済み） |
| 付け方 | 横向き・画面が前。スマホのx軸が真上（加速度 +9.76 m/s²）。重力の向きでどちら向きに付けたかを判別できる |
| 回転量（実際 +370° / −365°） | ジャイロ +383° / −385°（**+4%**）、オドメトリー +353° / −351°（**−4%**） |
| 回転の速さの一致 | ジャイロとオドメトリーの相関0.99、時間のずれ0.02秒 |

: スマホIMUの評価（2026-11-22の実測）{#tbl-h15}

@fig-c55に、スマホIMUの評価（2026-11-22の実測）を示します。

![その場での旋回1回で測った角度。左回りはジャイロ383度、LiDAR 370度、オドメトリー353度。右回りはジャイロ385度、LiDAR 365度、オドメトリー351度](/images/design/imu-turn.drawio.svg)

: スマホIMUの評価（2026-11-22の実測）{#fig-c55}

> 棒は上から順にジャイロ・LiDAR（実際）・オドメトリー。ジャイロは多め、オドメトリーは少なめで、どちらも一定の倍率（約 0.96 と約 1.045）で直せる。

結論は次のとおりです。

- スマホIMUは雑音が少なく使えますが、倍率の補正が要る。
- 1スキャンの間（約0.1秒）の誤差は0.3° 程度でスキャン照合が直せるため、回転で地図がずれる主な原因ではありませんでした。
- 主な原因は[スキャンのねじれ](#lidarスキャンの時刻と回転中の歪み補正)と回転の速さ。SLAM中は回転を遅く（例えば0.5 rad/s程度に）すると改善が見込めます（未検証）。
