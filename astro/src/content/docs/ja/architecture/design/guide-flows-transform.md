---
title: "ガイドの流れ: 変形"
description: "スマホとマイコンで使うガイドのシーケンス図です。"
---

## smabo-mcu

対象のガイド： [smabo-mcu](/ja/guides/smabo-mcu/)

### 書き込みから接続まで

接続の確認は[共通の起動手順](/ja/architecture/design/guide-flows-basic/#共通の起動手順)、起動の中身は [起動シーケンス](/ja/architecture/design/mcu-flows/#起動シーケンス)・[サーバーへの接続](/ja/architecture/design/mcu-flows/#サーバーへの接続ハンドシェイク) を参照してください（@fig-m6）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant esp as smabo-mcu
    participant srv asサーバー（smabo-app内）
    participant web as smabo-web

    user-&gt;&gt;esp: Thonnyでソースコードとconfig.jsonを書き込む（USB）
    Note over esp: 再起動し、config.jsonを読む
    esp-&gt;&gt;esp: Wi-Fiに接続（2.4 GHz）
    loopつながるまで（3秒ごと）
        esp-&gt;&gt;srv: WebSocketで接続（config.jsonのserver.host。見本ではsmabo-app.local）
    end
    esp-&gt;&gt;srv: /hello・/joint_info・/mobile_robot_info・/sensor_info・/config
    srv--&gt;&gt;esp: /server/info
    srv-&gt;&gt;web: /config・/joint_info・/mobile_robot_info
    web-&gt;&gt;srv: GET /devices/smabo-mcu/config
    srv-&gt;&gt;esp: GET /config
    esp--&gt;&gt;web: 設定（サーバー経由）
    Note over web: 「設定」タブに表示
</pre>

: 書き込みから接続まで {#fig-m6}

## ハンド

対象のガイド： [ハンド](/ja/guides/hand/)

@fig-robot-handは、このガイドを終えたときのsmaboです。配線と、中に隠れるサーボ・電池ボックスは描いていません。

![ハンドの完成形。白い本体の前に、青い目を映したスマホが付いている](/images/design/robots/hand.png)

: ハンドの完成形：本体の左右に、サーボで動く手が付く {#fig-robot-hand}

### サーボ設定

@fig-g71に、ハンドのサーボ設定を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「right_hand」の「inverse」を有効にして「保存」。左右を有効化
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/smabo-mcu/configで読み直す
</pre>

: ハンドのサーボ設定 {#fig-g71}

### コントローラー制御

「mode」を「manual」にして保存したあとの流れです（@fig-c38）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「サーボ」タブで角度を変更
    web-&gt;&gt;srv: /joint_trajectory（関節名と角度）
    Note over srv: 操作権を確かめる
    srv-&gt;&gt;esp: /joint_trajectory
    loop 20 msごと
        Note over esp: max_speedの範囲で、目標の角度に近づける
    end
    loop 1秒に20回（既定）
        esp-&gt;&gt;srv: /joint_states（サーボの角度）
    end
</pre>

: ハンドのコントローラー制御 {#fig-c38}

### ランダム制御

@fig-h92に、ハンドのランダム制御を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「mode」を「random」、「group」を選んで「保存」
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config（left_hand・right_handをrandom、groupはhands）
    srv-&gt;&gt;esp: POST /config（中継）
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    loopグループごとの間隔（ランダム）
        Note over esp: 同じグループのサーボ（左右の手）を、同じタイミングで動かす
    end
    Note over web,esp: 動かすのはマイコンだけ（/joint_trajectoryは流れない）
</pre>

: ハンドのランダム制御 {#fig-h92}

詳しくは [ランダム動作](/ja/architecture/design/mcu-flows/#ランダム動作グループ独立タイマー) を参照してください。

## 首振り

対象のガイド： [首振り](/ja/guides/neck/)

@fig-robot-neckは、このガイドを終えたときのsmaboです。配線と、中に隠れるサーボ・電池ボックスは描いていません。

![首振りの完成形。白い本体の前に、青い目を映したスマホが付いている](/images/design/robots/neck.png)

: 首振りの完成形：本体の下に、首を回すサーボの台が付く {#fig-robot-neck}

### サーボ設定

@fig-m30に、首振りのサーボ設定を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「head_pan」と「head_tilt」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config {"servos": {"joints": {"head_pan": {"enabled": true}, "head_tilt": {"enabled": true}}}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/smabo-mcu/configで読み直す
</pre>

: 首振りのサーボ設定 {#fig-m30}

### コントローラー制御

「mode」を「manual」にして保存したあとの流れです（@fig-j45）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「サーボ」タブで角度を変更
    web-&gt;&gt;srv: /joint_trajectory（関節名と角度）
    Note over srv: 操作権を確かめる
    srv-&gt;&gt;esp: /joint_trajectory
    loop 20 msごと
        Note over esp: max_speedの範囲で、目標の角度に近づける
    end
    loop 1秒に20回（既定）
        esp-&gt;&gt;srv: /joint_states（サーボの角度）
    end
</pre>

: 首振りのコントローラー制御 {#fig-j45}

### ランダム制御

@fig-g67に、首振りのランダム制御を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「mode」を「random」、「group」を選んで「保存」
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config（head_panとhead_tiltをrandom、groupはneck）
    srv-&gt;&gt;esp: POST /config（中継）
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    loopグループごとの間隔（ランダム）
        Note over esp: head_panとhead_tiltを、ランダムなタイミングで左右と上下に動かす
    end
    Note over web,esp: 動かすのはマイコンだけ（/joint_trajectoryは流れない）
</pre>

: 首振りのランダム制御 {#fig-g67}

### 画像処理による制御

「カメラ」をON、「head_pan」と「head_tilt」を「manual」にしたあとの流れです（@fig-f69）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「検出」と「Servo follow」を有効化し、パンとチルトの関節と向きを選ぶ
    web-&gt;&gt;srv: /vision/config/set
    srv-&gt;&gt;app: /vision/config/set
    loop検出のたび
        esp-&gt;&gt;srv: /joint_states（今の角度）
        srv-&gt;&gt;app: /joint_states
        Note over app: 一番大きい物体が画面の中央に来る角度を計算
        app-&gt;&gt;srv: /joint_trajectory（head_pan・head_tilt）
        srv-&gt;&gt;esp: /joint_trajectory
        Note over esp: 首を動かす
    end
</pre>

: 首振りの画像処理による制御 {#fig-f69}

## 移動ロボット

対象のガイド： [移動ロボット](/ja/guides/mobile/)

@fig-robot-mobileは、このガイドを終えたときのsmaboです。配線と、中に隠れるサーボ・電池ボックスは描いていません。

![移動ロボットの完成形。白い本体の前に、青い目を映したスマホが付いている](/images/design/robots/mobile.png)

: 移動ロボットの完成形：本体の下に、TTモーターと車輪が付く {#fig-robot-mobile}

### DCモーターの有効化

@fig-n30に、DCモーターの有効化を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「dc_drive」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-mcu/mode {"dc_drive": true, …}
    srv-&gt;&gt;esp: POST /mode（中継）
    Note over esp: 保存し、モーターを使えるようにする
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/mobile_robot_info
</pre>

: DCモーターの有効化 {#fig-n30}

### コントローラー制御

@fig-f67に、移動ロボットのコントローラー制御を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「走行」タブのコントローラーを操作
    web-&gt;&gt;srv: /cmd_vel（速度と角速度）
    Note over srv: 操作権を確かめる（ほかのブラウザーが操縦中なら捨てる）
    srv-&gt;&gt;esp: /cmd_vel
    Note over esp: 左右の車輪の速さに直して、モーターを回す
    user-&gt;&gt;web: コントローラーを離す
    web-&gt;&gt;srv: /cmd_vel（速度0）
    srv-&gt;&gt;esp: /cmd_vel（速度0）
    Note over esp: 止まる。指令が途切れたとき（cmd_timeout）も、自分で止まる
</pre>

: 移動ロボットのコントローラー制御 {#fig-f67}

### 画像処理による制御

「カメラ」をONにしたあとの流れです（@fig-d71）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「検出」と「Drive follow」を有効化
    web-&gt;&gt;srv: /vision/config/set
    srv-&gt;&gt;app: /vision/config/set
    loop検出のたび
        alt物体が見えている
            Note over app: 左右のずれから旋回、大きさとTarget sizeの差から前後の速さを計算
            app-&gt;&gt;srv: /cmd_vel
        else見失った
            app-&gt;&gt;srv: /cmd_vel（速度0）
        end
        srv-&gt;&gt;esp: /cmd_vel
        Note over esp: モーターを回す
    end
</pre>

: 移動ロボットの画像処理による制御 {#fig-d71}

## ロボットアーム

対象のガイド： [ロボットアーム](/ja/guides/arm/)

@fig-robot-armは、このガイドを終えたときのsmaboです。配線と、中に隠れるサーボ・電池ボックスは描いていません。

![ロボットアームの完成形。白い本体の前に、青い目を映したスマホが付いている](/images/design/robots/arm.png)

: ロボットアームの完成形：本体の上に、サーボでつないだアームが付く {#fig-robot-arm}

### サーボ設定

@fig-c60に、ロボットアームのサーボ設定を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「arm_joint_1」〜「arm_joint_4」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config（中継）
    Note over esp: 保存し、新しい設定でサーボを作り直す
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/joint_info
    web-&gt;&gt;srv: GET /devices/smabo-mcu/configで読み直す
</pre>

: ロボットアームのサーボ設定 {#fig-c60}

### コントローラー制御

「mode」を「manual」にして保存したあとの流れです（@fig-k55）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「サーボ」タブで角度を変更
    web-&gt;&gt;srv: /joint_trajectory（関節名と角度）
    Note over srv: 操作権を確かめる
    srv-&gt;&gt;esp: /joint_trajectory
    loop 20 msごと
        Note over esp: max_speedの範囲で、目標の角度に近づける
    end
    loop 1秒に20回（既定）
        esp-&gt;&gt;srv: /joint_states（サーボの角度）
    end
</pre>

: ロボットアームのコントローラー制御 {#fig-k55}

## エンコーダー付

対象のガイド： [エンコーダー付](/ja/guides/encmobile/)

@fig-robot-encmobileは、このガイドを終えたときのsmaboです。配線と、中に隠れるサーボ・電池ボックスは描いていません。

![エンコーダー付の完成形。白い本体の前に、青い目を映したスマホが付いている](/images/design/robots/encmobile.png)

: エンコーダー付の完成形：本体の下に、エンコーダー付きのモーターと車輪が付く {#fig-robot-encmobile}

### エンコーダー走行の有効化

「encoder」を有効にすると、モードは `dc_drive` から `encoder_drive` に替わります（@fig-f54）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「dc_drive」の中の「encoder」を有効化
    web-&gt;&gt;srv: POST /devices/smabo-mcu/mode {"encoder_drive": true, "dc_drive": false, …}
    srv-&gt;&gt;esp: POST /mode（中継）
    Note over esp: 保存し、エンコーダーと車輪の速度制御を始める
    esp--&gt;&gt;web: {"ok": true}（サーバー経由）
    esp-&gt;&gt;srv: /config（変わったことの知らせ）
    srv-&gt;&gt;web: /config・/mobile_robot_info
</pre>

: エンコーダー走行の有効化 {#fig-f54}

### 走行と自己位置の表示

@fig-m82に、走行と自己位置の表示を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「走行」タブのコントローラーを操作
    web-&gt;&gt;srv: /cmd_vel
    srv-&gt;&gt;esp: /cmd_vel
    loop 1秒に20回（既定）
        Note over esp: エンコーダーで車輪の速さを測り、目標の速さに合わせる
        Note over esp: 積分して自己位置を計算
        esp-&gt;&gt;srv: /odom・/joint_states（自己位置と車輪の速さ）
        srv-&gt;&gt;web: /odom・/joint_states
        Note over web: 「位置」と「走行の軌跡」に表示
    end
</pre>

: 走行と自己位置の表示 {#fig-m82}
