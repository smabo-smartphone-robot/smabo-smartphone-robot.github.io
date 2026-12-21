---
title: "ガイドの流れ: 機能拡張"
description: "smabo-ros を足して使うガイドのシーケンス図です。"
---

## smabo-ros

対象のガイド: [smabo-ros](/guides/smabo-ros/)。図の「smabo-ros」は、Nav2・MoveIt2・自分で作ったノードなど、`hub_bridge` 以外のノードです

### 起動とデータの変換

接続までは[共通の起動手順](/architecture/design/guide-flows-basic/#共通の起動手順)を参照してください。つながったあとは、`hub_bridge` が両方向に変換します。

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-esp32
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant hb as hub_bridge
    participant ros as smabo-ros

    par センサーの値
        esp-&gt;&gt;srv: /wheel_vels・/scan・/joint_states
        app-&gt;&gt;srv: /imu/data・/gps/fix など
        srv-&gt;&gt;hb: 配信（/odom はサーバーが計算）
        Note over hb: 時刻を ROS の時刻に直す
        hb-&gt;&gt;ros: ROS 2 の同じ名前のトピックに publish
    and 指令
        ros-&gt;&gt;hb: /cmd_vel・/joint_trajectory・/robot_face/look_at など
        hb-&gt;&gt;srv: 同じ名前のトピックで送る
        srv-&gt;&gt;esp: /cmd_vel・/joint_trajectory
        srv-&gt;&gt;app: /robot_face/look_at など
    end
</pre>

## ナビゲーション

対象のガイド: [ナビゲーション](/guides/nav/)

### エンコーダ走行と LiDAR の有効化

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「dc_drive」と「encoder」、「lidar」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-esp32/mode {"encoder_drive": true, "lidar": true, …}
    srv-&gt;&gt;esp: POST /mode（中継）
    Note over esp: 保存し、エンコーダーと LiDAR の読み取りを始める
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/mobile_robot_info
    loop 動いている間
        esp-&gt;&gt;srv: /scan・/wheel_vels
    end
</pre>

### Nav2 の開始

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant rm as robot_manager
    participant sr as stack_runner
    participant nav as Nav2

    user-&gt;&gt;ui: 「Nav2 を開始」をクリック
    ui-&gt;&gt;rm: サービス /robot/start_stack（stack: nav）
    rm-&gt;&gt;sr: /robot/state（nav を開始・ロボットの速さと大きさの上限）
    sr-&gt;&gt;nav: 起動（子プロセス）
    rm-&gt;&gt;ui: /robot/state（nav.running: true）
    Note over ui: 「Nav2 実行中、地図なし」と表示
</pre>

### 地図作成（SLAM）

保存に失敗したときの流れは、[Navigation の起動と、SLAM / 地図ナビの切り替え](/architecture/design/smabo-ros/#navigation-の起動とslam--地図ナビの切り替え)の図を参照してください。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant nm as nav_manager
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;ui: 「SLAM を開始」をクリック
    ui-&gt;&gt;nm: サービス /nav/start_mapping
    Note over nm: Cartographer を起動
    loop 地図ができるまで
        user-&gt;&gt;web: コントローラーで走らせる
        web-&gt;&gt;srv: /cmd_vel
        srv-&gt;&gt;esp: /cmd_vel
        esp-&gt;&gt;srv: /scan・/wheel_vels
        srv-&gt;&gt;nm: /scan・/odom（hub_bridge 経由で Cartographer へ）
        nm-&gt;&gt;ui: /map（Cartographer が作る地図）
    end
    user-&gt;&gt;ui: 地図名を入力して「保存」
    ui-&gt;&gt;nm: サービス /nav/save_map（name）
    Note over nm: 地図をファイルに保存
    nm--&gt;&gt;ui: success: true
    ui-&gt;&gt;nm: サービス /nav/stop
</pre>

### ナビゲーション

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant nm as nav_manager
    participant nav as Nav2
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;ui: 地図を選んで「ナビゲーションを開始」
    ui-&gt;&gt;nm: サービス /nav/start_navigation（name）
    Note over nm: map_server と AMCL を起動
    alt 同じ地図の SLAM から続けて切り替えた
        nm-&gt;&gt;nm: SLAM での位置を AMCL に渡す（/initialpose）
    else それ以外、または位置がずれた
        user-&gt;&gt;ui: 「位置の推定」で今の位置を指定
        ui-&gt;&gt;nm: /initialpose（AMCL へ）
    end
    user-&gt;&gt;ui: 「Nav2 のゴール」で位置と向きを指定
    ui-&gt;&gt;nav: アクション /navigate_to_pose
    loop 着くまで
        esp-&gt;&gt;srv: /scan・/wheel_vels
        srv-&gt;&gt;nav: /scan・/odom（hub_bridge 経由）
        Note over nav: 自己位置をもとに経路を計算し、障害物をよける
        nav-&gt;&gt;srv: /cmd_vel（hub_bridge 経由）
        srv-&gt;&gt;esp: /cmd_vel
    end
    nav--&gt;&gt;ui: アクションの結果
</pre>

Nav2 と手動の操作に優先順位はなく、同時に送ると両方が届きます。ナビゲーション中は、手動で動かさないでください（[操作権](/architecture/design/communication/#操作権同時に操縦できるのは-1-つのブラウザだけ)）。

## 動作計画

対象のガイド: [動作計画](/guides/plan/)

### サーボ設定

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「arm_joint_1」〜「arm_joint_4」を有効化し、「manual」で「保存」
    web-&gt;&gt;srv: POST /devices/smabo-esp32/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/smabo-esp32/config で読み直す
</pre>

### MoveIt の開始

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant rm as robot_manager
    participant sr as stack_runner
    participant mg as MoveIt2（move_group）

    user-&gt;&gt;ui: 「MoveIt を開始」をクリック
    ui-&gt;&gt;rm: サービス /robot/start_stack（stack: plan）
    rm-&gt;&gt;sr: /robot/state（plan を開始・関節の範囲と速さ）
    sr-&gt;&gt;mg: 起動（子プロセス）
    rm-&gt;&gt;ui: /robot/state（plan.running: true）
    Note over ui: 「動作計画: 実行中」と表示
</pre>

### 目標姿勢の指定と計画

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant mg as MoveIt2（move_group）

    user-&gt;&gt;ui: 計画グループ「arm」と、各関節の目標の角度を指定
    user-&gt;&gt;ui: 「計画」をクリック
    ui-&gt;&gt;mg: サービス /plan_kinematic_path（目標の角度）
    Note over mg: 今の姿勢から目標までの、ぶつからない軌道を計算
    mg--&gt;&gt;ui: 軌道（または失敗の理由）
    Note over ui: 軌道を 3D で表示
</pre>

### 実行

「計画して実行」は、計画が成功したら続けてこの流れになります。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant mg as MoveIt2（move_group）
    participant tb as servo_trajectory_bridge
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;ui: 「実行」をクリック
    ui-&gt;&gt;mg: アクション /execute_trajectory（軌道）
    mg-&gt;&gt;tb: アクション FollowJointTrajectory
    tb-&gt;&gt;srv: /joint_trajectory（軌道の全部の点。hub_bridge 経由）
    srv-&gt;&gt;esp: /joint_trajectory
    Note over esp: 各点の時刻に合わせてアームを動かす
    esp-&gt;&gt;srv: /joint_states（関節の今の角度）
    srv-&gt;&gt;tb: /joint_states（hub_bridge 経由）
    alt 軌道の終わりから 2 秒以内に、全部の関節が目標に着いた
        tb--&gt;&gt;mg: 成功
    else 着かない
        tb--&gt;&gt;mg: 失敗（GOAL_TOLERANCE_VIOLATED と、ずれた関節）
    end
    mg--&gt;&gt;ui: 結果
</pre>

SG90 などのサーボは実際の角度を返さず、ESP32 の `/joint_states` はサーボに出している角度です。そのため、成功は「ESP32 が目標の角度まで動かした」という意味で、アームが物に引っかかったことまではわかりません。
