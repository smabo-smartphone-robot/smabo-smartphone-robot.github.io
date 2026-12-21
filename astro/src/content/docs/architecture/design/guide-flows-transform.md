---
title: "ガイドの流れ: 変形"
description: "スマホと ESP32 で使うガイドのシーケンス図です。"
---

## smabo-esp32

対象のガイド: [smabo-esp32](/guides/smabo-esp32/)

### 書き込みから接続まで

接続の確認は[共通の起動手順](/architecture/design/guide-flows-basic/#共通の起動手順)、起動の中身は [起動シーケンス](/architecture/design/esp32-flows/#起動シーケンス)・[サーバーへの接続](/architecture/design/esp32-flows/#サーバーへの接続ハンドシェイク) を参照してください。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant esp as smabo-esp32
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;esp: Thonny でソースコードと config.json を書き込む（USB）
    Note over esp: 再起動し、config.json を読む
    esp-&gt;&gt;esp: Wi-Fi に接続（2.4 GHz）
    loop つながるまで（3 秒ごと）
        esp-&gt;&gt;srv: WebSocket で接続（config.json の server.host。見本では smabo-app.local）
    end
    esp-&gt;&gt;srv: /hello・/joint_info・/mobile_robot_info・/sensor_info・/config
    srv--&gt;&gt;esp: /server/info
    srv-&gt;&gt;web: /config・/joint_info・/mobile_robot_info
    web-&gt;&gt;srv: GET /devices/smabo-esp32/config
    srv-&gt;&gt;esp: GET /config
    esp--&gt;&gt;web: 設定（サーバー経由）
    Note over web: 「設定」タブに表示
</pre>

## ハンド

対象のガイド: [ハンド](/guides/hand/)

### サーボ設定

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「right_hand」の「inverse」を有効にして「保存」。左右を有効化
    web-&gt;&gt;srv: POST /devices/smabo-esp32/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/smabo-esp32/config で読み直す
</pre>

### コントローラー制御

「mode」を「manual」にして保存したあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「サーボ」タブで角度を変更
    web-&gt;&gt;srv: /joint_trajectory（関節名と角度）
    Note over srv: 操作権を確かめる
    srv-&gt;&gt;esp: /joint_trajectory
    loop 20 ms ごと
        Note over esp: max_speed の範囲で、目標の角度に近づける
    end
    loop 1 秒に 20 回（既定）
        esp-&gt;&gt;srv: /joint_states（サーボの角度）
    end
</pre>

### ランダム制御

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「mode」を「random」、「group」を選んで「保存」
    web-&gt;&gt;srv: POST /devices/smabo-esp32/config （left_hand・right_hand を random、group は hands）
    srv-&gt;&gt;esp: POST /config（中継）
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    loop グループごとの間隔（ランダム）
        Note over esp: 同じグループのサーボ（左右の手）を、同じタイミングで動かす
    end
    Note over web,esp: 動かすのは ESP32 だけ（/joint_trajectory は流れない）
</pre>

詳しくは [ランダム動作](/architecture/design/esp32-flows/#ランダム動作グループ独立タイマー) を参照してください。

## 首振り

対象のガイド: [首振り](/guides/neck/)

### サーボ設定

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「head_pan」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-esp32/config {"servos": {"joints": {"head_pan": {"enabled": true}}}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/smabo-esp32/config で読み直す
</pre>

### コントローラー制御

「mode」を「manual」にして保存したあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「サーボ」タブで角度を変更
    web-&gt;&gt;srv: /joint_trajectory（関節名と角度）
    Note over srv: 操作権を確かめる
    srv-&gt;&gt;esp: /joint_trajectory
    loop 20 ms ごと
        Note over esp: max_speed の範囲で、目標の角度に近づける
    end
    loop 1 秒に 20 回（既定）
        esp-&gt;&gt;srv: /joint_states（サーボの角度）
    end
</pre>

### ランダム制御

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「mode」を「random」、「group」を選んで「保存」
    web-&gt;&gt;srv: POST /devices/smabo-esp32/config （head_pan を random、group は neck）
    srv-&gt;&gt;esp: POST /config（中継）
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    loop グループごとの間隔（ランダム）
        Note over esp: head_pan を、ランダムなタイミングで左右に動かす
    end
    Note over web,esp: 動かすのは ESP32 だけ（/joint_trajectory は流れない）
</pre>

### 画像処理による制御

「カメラ」を ON、「head_pan」を「manual」にしたあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「検出」と「Servo follow」を有効化し、パンの関節と向きを選ぶ
    web-&gt;&gt;srv: /vision/config/set
    srv-&gt;&gt;app: /vision/config/set
    loop 検出のたび
        esp-&gt;&gt;srv: /joint_states（今の角度）
        srv-&gt;&gt;app: /joint_states
        Note over app: 一番大きい物体が画面の中央に来る角度を計算
        app-&gt;&gt;srv: /joint_trajectory（head_pan）
        srv-&gt;&gt;esp: /joint_trajectory
        Note over esp: 首を動かす
    end
</pre>

## 移動ロボット

対象のガイド: [移動ロボット](/guides/mobile/)

### DC モータの有効化

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「dc_drive」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-esp32/mode {"dc_drive": true, …}
    srv-&gt;&gt;esp: POST /mode（中継）
    Note over esp: 保存し、モーターを使えるようにする
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/mobile_robot_info
</pre>

### コントローラー制御

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「走行」タブのコントローラーを操作
    web-&gt;&gt;srv: /cmd_vel（速度と角速度）
    Note over srv: 操作権を確かめる（ほかのブラウザが操縦中なら捨てる）
    srv-&gt;&gt;esp: /cmd_vel
    Note over esp: 左右の車輪の速さに直して、モーターを回す
    user-&gt;&gt;web: コントローラーを離す
    web-&gt;&gt;srv: /cmd_vel（速度 0）
    srv-&gt;&gt;esp: /cmd_vel（速度 0）
    Note over esp: 止まる。指令が途切れたとき（cmd_timeout）も、自分で止まる
</pre>

### 画像処理による制御

「カメラ」を ON にしたあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「検出」と「Drive follow」を有効化
    web-&gt;&gt;srv: /vision/config/set
    srv-&gt;&gt;app: /vision/config/set
    loop 検出のたび
        alt 物体が見えている
            Note over app: 左右のずれから旋回、大きさと Target size の差から前後の速さを計算
            app-&gt;&gt;srv: /cmd_vel
        else 見失った
            app-&gt;&gt;srv: /cmd_vel（速度 0）
        end
        srv-&gt;&gt;esp: /cmd_vel
        Note over esp: モーターを回す
    end
</pre>

## ロボットアーム

対象のガイド: [ロボットアーム](/guides/arm/)

### サーボ設定

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「arm_joint_1」〜「arm_joint_4」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-esp32/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/smabo-esp32/config で読み直す
</pre>

### コントローラー制御

「mode」を「manual」にして保存したあとの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「サーボ」タブで角度を変更
    web-&gt;&gt;srv: /joint_trajectory（関節名と角度）
    Note over srv: 操作権を確かめる
    srv-&gt;&gt;esp: /joint_trajectory
    loop 20 ms ごと
        Note over esp: max_speed の範囲で、目標の角度に近づける
    end
    loop 1 秒に 20 回（既定）
        esp-&gt;&gt;srv: /joint_states（サーボの角度）
    end
</pre>

## エンコーダ付

対象のガイド: [エンコーダ付](/guides/encmobile/)

### エンコーダ走行の有効化

「encoder」を有効にすると、モードは `dc_drive` から `encoder_drive` に替わります。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「dc_drive」の中の「encoder」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-esp32/mode {"encoder_drive": true, "dc_drive": false, …}
    srv-&gt;&gt;esp: POST /mode（中継）
    Note over esp: 保存し、エンコーダーと車輪の速度制御を始める
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/mobile_robot_info
</pre>

### 走行と自己位置の表示

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「走行」タブのコントローラーを操作
    web-&gt;&gt;srv: /cmd_vel
    srv-&gt;&gt;esp: /cmd_vel
    loop 1 秒に 20 回（既定）
        Note over esp: エンコーダーで車輪の速さを測り、目標の速さに合わせる
        esp-&gt;&gt;srv: /wheel_vels（左右の車輪の速さ）
        Note over srv: 積分して自己位置を計算
        srv-&gt;&gt;web: /odom・/wheel_vels
        Note over web: 「位置」と「走行の軌跡」に表示
    end
</pre>
