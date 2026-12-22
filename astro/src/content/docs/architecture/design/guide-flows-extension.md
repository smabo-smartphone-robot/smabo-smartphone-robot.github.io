---
title: "ガイドの流れ: 機能拡張"
description: "smabo-rosを足して使うガイドのシーケンス図です。"
---

## smabo-ros

対象のガイド： [smabo-ros](/guides/smabo-ros/)。図の「smabo-ros」は、Nav2・MoveIt2・自分で作ったノードなど、`server_bridge` 以外のノードです。

### 起動とデータの変換

接続までは[共通の起動手順](/architecture/design/guide-flows-basic/#共通の起動手順)を参照してください。つながったあとは、`server_bridge` が両方向に変換します（@fig-g51）。

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-mcu
    participant app as smabo-app（顔・センサー）
    participant srv asサーバー（smabo-app内）
    participant hb as server_bridge
    participant ros as smabo-ros

    parセンサーの値
        esp-&gt;&gt;srv: /wheel_vels・/scan・/joint_states
        app-&gt;&gt;srv: /imu/data・/gps/fixなど
        srv-&gt;&gt;hb: 配信（/odomはサーバーが計算）
        Note over hb: 時刻をROSの時刻に直す
        hb-&gt;&gt;ros: ROS 2の同じ名前のトピックにpublish
    and指令
        ros-&gt;&gt;hb: /cmd_vel・/joint_trajectory・/robot_face/look_atなど
        hb-&gt;&gt;srv: 同じ名前のトピックで送る
        srv-&gt;&gt;esp: /cmd_vel・/joint_trajectory
        srv-&gt;&gt;app: /robot_face/look_atなど
    end
</pre>

: 起動とデータの変換 {#fig-g51}

## ナビゲーション

対象のガイド： [ナビゲーション](/guides/nav/)

@fig-robot-navは、このガイドを終えたときのsmaboです。配線と、中に隠れるサーボ・電池ボックスは描いていません。

![ナビゲーションの完成形。白い本体の前に、青い目を映したスマホが付いている](/images/design/robots/nav.png)

: ナビゲーションの完成形：エンコーダー付の上に、LiDARが付く {#fig-robot-nav}

### エンコーダー走行とLiDARの有効化

@fig-h88に、エンコーダー走行とLiDARの有効化を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「dc_drive」と「encoder」、「lidar」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-mcu/mode {"encoder_drive": true, "lidar": true, …}
    srv-&gt;&gt;esp: POST /mode（中継）
    Note over esp: 保存し、エンコーダーとLiDARの読み取りを始める
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/mobile_robot_info
    loop動いている間
        esp-&gt;&gt;srv: /scan・/wheel_vels
    end
</pre>

: エンコーダー走行とLiDARの有効化 {#fig-h88}

### Nav2の開始

@fig-c19に、Nav2の開始を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant ui as smabo-rosの操作画面
    participant rm as robot_manager
    participant sr as stack_runner
    participant nav as Nav2

    user-&gt;&gt;ui: 「Nav2を開始」をクリック
    ui-&gt;&gt;rm: サービス /robot/start_stack（stack: nav）
    rm-&gt;&gt;sr: /robot/state（navを開始・ロボットの速さと大きさの上限）
    sr-&gt;&gt;nav: 起動（子プロセス）
    rm-&gt;&gt;ui: /robot/state（nav.running: true）
    Note over ui: 「Nav2実行中、地図なし」と表示
</pre>

: Nav2の開始 {#fig-c19}

### 地図作成（SLAM）

保存に失敗したときの流れは、[Navigation の起動と、SLAM / 地図ナビの切り替え](/architecture/design/smabo-ros/#navigationの起動とslam--地図ナビの切り替え)の図を参照してください（@fig-k90）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant ui as smabo-rosの操作画面
    participant nm as nav_manager
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;ui: 「SLAMを開始」をクリック
    ui-&gt;&gt;nm: サービス /nav/start_mapping
    Note over nm: Cartographerを起動
    loop地図ができるまで
        user-&gt;&gt;web: コントローラーで走らせる
        web-&gt;&gt;srv: /cmd_vel
        srv-&gt;&gt;esp: /cmd_vel
        esp-&gt;&gt;srv: /scan・/wheel_vels
        srv-&gt;&gt;nm: /scan・/odom（server_bridge経由でCartographerへ）
        nm-&gt;&gt;ui: /map（Cartographerが作る地図）
    end
    user-&gt;&gt;ui: 地図名を入力して「保存」
    ui-&gt;&gt;nm: サービス /nav/save_map（name）
    Note over nm: 地図をファイルに保存
    nm--&gt;&gt;ui: success: true
    ui-&gt;&gt;nm: サービス /nav/stop
</pre>

: 地図作成（SLAM）{#fig-k90}

### ナビゲーション

@fig-h45に、ナビゲーションを示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant ui as smabo-rosの操作画面
    participant nm as nav_manager
    participant nav as Nav2
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;ui: 地図を選んで「ナビゲーションを開始」
    ui-&gt;&gt;nm: サービス /nav/start_navigation（name）
    Note over nm: map_serverとAMCLを起動
    alt同じ地図のSLAMから続けて切り替えた
        nm-&gt;&gt;nm: SLAMでの位置をAMCLに渡す（/initialpose）
    elseそれ以外、または位置がずれた
        user-&gt;&gt;ui: 「位置の推定」で今の位置を指定
        ui-&gt;&gt;nm: /initialpose（AMCLへ）
    end
    user-&gt;&gt;ui: 「Nav2のゴール」で位置と向きを指定
    ui-&gt;&gt;nav: アクション /navigate_to_pose
    loop着くまで
        esp-&gt;&gt;srv: /scan・/wheel_vels
        srv-&gt;&gt;nav: /scan・/odom（server_bridge経由）
        Note over nav: 自己位置をもとに経路を計算し、障害物をよける
        nav-&gt;&gt;srv: /cmd_vel（server_bridge経由）
        srv-&gt;&gt;esp: /cmd_vel
    end
    nav--&gt;&gt;ui: アクションの結果
</pre>

: ナビゲーション {#fig-h45}

Nav2と手動の操作に優先順位はなく、同時に送ると両方が届きます。ナビゲーション中は、手動で動かさないでください（[操作権](/architecture/design/routing/#操作権同時に操縦できるのは1つのブラウザーだけ)）。

## 動作計画

対象のガイド： [動作計画](/guides/plan/)

@fig-robot-planは、このガイドを終えたときのsmaboです。配線と、中に隠れるサーボ・電池ボックスは描いていません。

![動作計画で使うsmabo。白い本体の前に、青い目を映したスマホが付いている](/images/design/robots/arm.png)

: 動作計画で使うsmabo：ロボットアームと同じ形 {#fig-robot-plan}

### サーボ設定

@fig-c10に、サーボ設定を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「arm_joint_1」〜「arm_joint_4」を有効化し、「manual」で「保存」
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/smabo-mcu/configで読み直す
</pre>

: サーボ設定 {#fig-c10}

### MoveItの開始

@fig-d51に、MoveItの開始を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant ui as smabo-rosの操作画面
    participant rm as robot_manager
    participant sr as stack_runner
    participant mg as MoveIt2（move_group）

    user-&gt;&gt;ui: 「MoveItを開始」をクリック
    ui-&gt;&gt;rm: サービス /robot/start_stack（stack: plan）
    rm-&gt;&gt;sr: /robot/state（planを開始・関節の範囲と速さ）
    sr-&gt;&gt;mg: 起動（子プロセス）
    rm-&gt;&gt;ui: /robot/state（plan.running: true）
    Note over ui: 「動作計画: 実行中」と表示
</pre>

: MoveItの開始 {#fig-d51}

### 目標姿勢の指定と計画

@fig-k14に、目標姿勢の指定と計画を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant ui as smabo-rosの操作画面
    participant mg as MoveIt2（move_group）

    user-&gt;&gt;ui: 計画グループ「arm」と、各関節の目標の角度を指定
    user-&gt;&gt;ui: 「計画」をクリック
    ui-&gt;&gt;mg: サービス /plan_kinematic_path（目標の角度）
    Note over mg: 今の姿勢から目標までの、ぶつからない軌道を計算
    mg--&gt;&gt;ui: 軌道（または失敗の理由）
    Note over ui: 軌道を3Dで表示
</pre>

: 目標姿勢の指定と計画 {#fig-k14}

### 実行

「計画して実行」は、計画が成功したら続けてこの流れになります（@fig-k2）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant ui as smabo-rosの操作画面
    participant mg as MoveIt2（move_group）
    participant tb as servo_trajectory_bridge
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;ui: 「実行」をクリック
    ui-&gt;&gt;mg: アクション /execute_trajectory（軌道）
    mg-&gt;&gt;tb: アクションFollowJointTrajectory
    tb-&gt;&gt;srv: /joint_trajectory（軌道の全部の点。server_bridge経由）
    srv-&gt;&gt;esp: /joint_trajectory
    Note over esp: 各点の時刻に合わせてアームを動かす
    esp-&gt;&gt;srv: /joint_states（関節の今の角度）
    srv-&gt;&gt;tb: /joint_states（server_bridge経由）
    alt軌道の終わりから2秒以内に、全部の関節が目標に着いた
        tb--&gt;&gt;mg: 成功
    else着かない
        tb--&gt;&gt;mg: 失敗（GOAL_TOLERANCE_VIOLATEDと、ずれた関節）
    end
    mg--&gt;&gt;ui: 結果
</pre>

: 実行 {#fig-k2}

SG90などのサーボは実際の角度を返さず、マイコンの `/joint_states` はサーボに出している角度です。そのため、成功は「マイコンが目標の角度まで動かした」という意味で、アームが物に引っかかったことまではわかりません。
