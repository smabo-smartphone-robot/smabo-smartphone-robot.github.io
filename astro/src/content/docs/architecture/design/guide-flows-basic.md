---
title: "ガイドの流れ: 基礎"
description: "スマホだけで使うガイドと、LLM のガイドのシーケンス図です。"
---

## 共通の起動手順

対象のガイド: [共通の起動手順](/guides/startup/)

### smabo-app の起動と smabo-web の接続

smabo-app・smabo-web のガイドで行う処理はこれだけです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;app: smabo-app を起動
    app-&gt;&gt;srv: サーバーを :9090 で開始（mDNS で smabo-app.local を知らせる）
    app-&gt;&gt;srv: WebSocket で接続、/hello
    user-&gt;&gt;web: ブラウザで http://smabo-app.local:9090/ を開く
    web-&gt;&gt;srv: GET /（HTTP）
    srv--&gt;&gt;web: smabo-web の画面
    web-&gt;&gt;srv: WebSocket で接続、/hello
    srv--&gt;&gt;web: /server/info（プロトコル番号）・/server/clients（つながっているもの）
    Note over web: 「smabo-app に接続中」と表示
</pre>

### smabo-app と ESP32 の接続確認

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-esp32
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）
    participant web as smabo-web

    esp-&gt;&gt;srv: WebSocket で接続、/hello・/joint_info・/mobile_robot_info・/sensor_info・/config
    srv--&gt;&gt;esp: /server/info
    srv-&gt;&gt;web: /server/clients（smabo-esp32 が加わる）
    Note over app: 画面の上部に「ESP32 接続中」と表示
</pre>

### smabo-web と ESP32 の接続確認（Ping）

「REST (web↔ESP32)」の Ping は、設定を読めるかどうかで確かめます。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant esp as smabo-esp32

    user-&gt;&gt;web: 「Ping」をクリック
    web-&gt;&gt;srv: GET /devices/smabo-esp32/config
    srv-&gt;&gt;esp: GET /config（中継）
    esp--&gt;&gt;srv: 200 設定
    srv--&gt;&gt;web: 200 設定
    Note over web: OK と往復時間を表示
</pre>

「WS (smabo-app↔ESP32)」の Ping は、`/ping` に付けたトークンが `/pong` で返るまでを測ります（2 秒で打ち切り）。

### smabo-ros の起動と接続確認

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant ui as smabo-ros の操作画面
    participant ros as smabo-ros
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;ros: docker compose up
    ros-&gt;&gt;srv: hub_bridge が WebSocket で接続、/hello
    srv--&gt;&gt;ros: /server/info・/mobile_robot_info・/joint_info
    srv-&gt;&gt;web: /server/clients（smabo-ros-bridge が加わる）
    Note over web: 「接続の確認」の「つながっているもの」に表示
    user-&gt;&gt;ui: ブラウザで http://localhost:9091/ を開く
    ui-&gt;&gt;ros: 画面を読み込み（ui_server :9091）
    ui-&gt;&gt;ros: rosbridge（:9090）に WebSocket で接続
</pre>

## smaboの顔

対象のガイド: [smaboの顔](/guides/smabo_face/)

### 顔のカスタマイズ

「顔の設定」の変更は、スマホの設定の REST API に送ります。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    web-&gt;&gt;srv: GET /devices/smabo-app/face/schema・/face/expressions
    srv-&gt;&gt;app: 中継
    app--&gt;&gt;web: 設定できる項目と、表情の一覧（サーバー経由）
    user-&gt;&gt;web: 目の大きさ・種類・背景色などを変更
    web-&gt;&gt;srv: POST /devices/smabo-app/face/expressions/〈id〉（変えた項目だけ）
    srv-&gt;&gt;app: 中継
    Note over app: 保存して、顔に反映
    app--&gt;&gt;web: {"ok": true, "ignored": […]}（サーバー経由）
</pre>

### 表情の変更

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;web: 表情名を入力して「設定」、または表情名のボタン
    web-&gt;&gt;srv: /robot_face/expression（id・name）
    srv-&gt;&gt;app: /robot_face/expression
    alt 名前の表情がある
        Note over app: 表情を切り替える
        app-&gt;&gt;srv: /robot_face/expression/result（同じ id、succeeded）
    else ない
        app-&gt;&gt;srv: /robot_face/expression/result（同じ id、rejected、unknown_name）
    end
    srv-&gt;&gt;web: /robot_face/expression/result（同じ id）
</pre>

### 目をコントローラーで動かす

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: モードを「追従」に変更
    loop コントローラーを操作している間（最短 50 ms ごと）
        user-&gt;&gt;web: 「視線の操作」を動かす
        web-&gt;&gt;srv: /robot_face/look_at（見る方向）
        srv-&gt;&gt;app: /robot_face/look_at
        Note over app: 目をその方向へ向ける
    end
    Note over app: モードが「ランダム」のときは /robot_face/look_at を使わない
</pre>

## スマホセンサ

対象のガイド: [スマホセンサ](/guides/smabo_sensors/)

### IMU・GPS の可視化

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;app: センサのボタンを ON
    loop センサの値が出るたび
        app-&gt;&gt;srv: /imu/data・/gps/fix
        srv-&gt;&gt;web: 配信
        Note over web: 「センサー」タブに表示
    end
    user-&gt;&gt;app: OFF にすると送信を止める
</pre>

### カメラの映像（プレビュー）

映像はサーバーを通らず、WebRTC でスマホからブラウザへ直接届きます。サーバーは接続の準備（シグナリング）だけを中継します。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: 「カメラ」を ON
    user-&gt;&gt;web: 「プレビュー」をクリック
    web-&gt;&gt;srv: /webrtc/preview（enabled: true・peer）
    srv-&gt;&gt;app: /webrtc/preview
    app-&gt;&gt;srv: /webrtc/preview/offer（同じ peer）
    srv-&gt;&gt;web: /webrtc/preview/offer
    web-&gt;&gt;srv: /webrtc/preview/answer・/webrtc/preview/ice_candidate
    srv-&gt;&gt;app: /webrtc/preview/answer・/webrtc/preview/ice_candidate
    app--&gt;&gt;web: カメラの映像（WebRTC）
    Note over web: 10 秒待っても offer が来なければ、もう一度頼む
</pre>

## 音声処理

対象のガイド: [音声処理](/guides/audioproc/)

### 音声認識（スマホで認識する、既定）

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web

    user-&gt;&gt;app: 「smabo」と話しかける
    Note over app: ウェイクワードを見つけ、目を虹色にする
    user-&gt;&gt;app: 続けて話す
    Note over app: スマホの音声認識で文字にする
    app-&gt;&gt;srv: /speech_to_text（text）
    srv-&gt;&gt;web: /speech_to_text
    Note over web: 「顔」タブの「認識した音声」に表示
    opt 機能拡張がつながり、文字の送信が ON
        Note over srv: 機能拡張にも /speech_to_text を送る
    end
</pre>

LLM がオンのときは、サーバーが同じ文字を LLM にも渡します（[LLM のガイド](#llm)の図）。

### 音声認識（外部サービスで認識する）

「音声認識をする場所」が「外部サービス」のときの流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant stt as 音声認識のサービス
    participant web as smabo-web

    user-&gt;&gt;app: 「smabo」と話しかけ、続けて話す
    Note over app: 録音する（無音が 1.5 秒続いたら終わり）
    app-&gt;&gt;srv: /speech/audio（WAV）
    srv-&gt;&gt;stt: POST /audio/transcriptions（録音・モデル・言語）
    alt 文字になった
        stt--&gt;&gt;srv: 文字
        srv-&gt;&gt;web: /speech_to_text（text）
    else 失敗した
        stt--&gt;&gt;srv: エラー
        srv-&gt;&gt;web: 失敗の通知（notice）
    end
</pre>

### 音声認識（機能拡張で認識する）

「音声認識をする場所」が「機能拡張に送る」のときの流れです。機能拡張がつながっていない間は、スマホで認識します。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant ext as 機能拡張
    participant web as smabo-web

    user-&gt;&gt;app: 「smabo」と話しかけ、続けて話す
    Note over app: 録音する
    app-&gt;&gt;srv: /speech/audio（WAV）
    srv-&gt;&gt;ext: /speech/audio（id・data。id はサーバーが付ける）
    Note over ext: 音声を文字にする
    ext-&gt;&gt;srv: /speech_to_text（同じ id・text。失敗なら error）
    Note over srv: 60 秒以内の 1 回だけ受け取る
    srv-&gt;&gt;web: /speech_to_text
</pre>

### 音声発話

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;web: 文章を入力して「話す」をクリック
    web-&gt;&gt;srv: /speech/say（id・text）
    srv-&gt;&gt;app: /speech/say
    alt 「読み上げ」が ON
        app-&gt;&gt;srv: /speech/say/result accepted
        srv-&gt;&gt;web: accepted（同じ id）
        Note over app: 読み上げる（「吹き出し」が ON なら文も表示）
        app-&gt;&gt;srv: /speech/say/result succeeded
        srv-&gt;&gt;web: succeeded（同じ id）
    else OFF
        app-&gt;&gt;srv: /speech/say/result rejected（tts_off）
        srv-&gt;&gt;web: rejected（同じ id）
    end
</pre>

## 画像処理

対象のガイド: [画像処理](/guides/imgproc/)

### 画像認識

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: 「カメラ」を ON
    user-&gt;&gt;web: 「検出」を有効化し、モードと Min size を選ぶ
    web-&gt;&gt;srv: /vision/config/set（変えた項目だけ）
    srv-&gt;&gt;app: /vision/config/set
    app-&gt;&gt;srv: /vision/config（反映したあとの設定）
    srv-&gt;&gt;web: /vision/config
    loop capture_fps ごと（最大 10 回/秒）
        Note over app: カメラの画像から、マーカー・色・顔・QR を探す
        app-&gt;&gt;srv: /vision/detections（位置と大きさ）
        srv-&gt;&gt;web: /vision/detections
        opt マーカーか QR を見つけた
            app-&gt;&gt;srv: /vision/markers（番号・内容）
            srv-&gt;&gt;web: /vision/markers
        end
    end
</pre>

### 認識結果で目を動かす

首と走行の制御は、[首振り](/architecture/design/guide-flows-transform/#首振り)と[移動ロボット](/architecture/design/guide-flows-transform/#移動ロボット)の図を参照してください。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: 顔のモードを「追従」に変更
    user-&gt;&gt;web: 「動作」で目の制御を有効化
    web-&gt;&gt;srv: /vision/config/set
    srv-&gt;&gt;app: /vision/config/set
    loop 検出のたび
        Note over app: 一番大きい物体の位置を、見る方向に直す
        Note over app: 目をその方向へ向ける（アプリの中で完結。/robot_face/look_at は送らない）
    end
</pre>

## ベースパーツの作成

対象のガイド: [ベースパーツの作成](/guides/base/)。部品の作成と組み立てだけなので、通信の処理はありません。

## LLM

対象のガイド: [LLM](/guides/llm/)

### LLM の設定と「試す」

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス

    user-&gt;&gt;web: 種類・アドレス・モデル・API キーを入力して「保存」
    web-&gt;&gt;srv: POST /llm/config
    srv--&gt;&gt;web: 保存した設定（API キーは返さず、末尾 4 文字だけ）
    user-&gt;&gt;web: 「試す」をクリック
    web-&gt;&gt;srv: POST /llm/test
    srv-&gt;&gt;llm: 短い会話（get_status のツール付き）
    llm--&gt;&gt;srv: 返事・ツールの呼び出し
    srv--&gt;&gt;web: 結果（話せたか、ツールを使えたか）
    user-&gt;&gt;web: 「LLM を使用する」を ON
    web-&gt;&gt;srv: POST /llm/config {"enabled": true}
</pre>

### 声で話しかける

どの場所で音声認識をしても、文字になったあとは同じです（認識までの流れは[音声処理](#音声処理)の図）。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant app as smabo-app（顔・センサー）
    participant srv as サーバー（smabo-app 内）
    participant web as smabo-web
    participant llm as LLM のサービス

    user-&gt;&gt;app: 「smabo」と話しかけ、続けて話す
    Note over app,srv: 音声認識（スマホ・外部サービス・機能拡張のどれか）
    par お知らせ
        srv-&gt;&gt;web: /speech_to_text
    and LLM の会話（LLM が ON のときだけ）
        srv-&gt;&gt;llm: 会話の履歴と、使えるツールの一覧
        opt LLM がツールを選んだ（max_steps 回まで）
            llm--&gt;&gt;srv: ツールの呼び出し
            Note over srv: 許可と引数を確かめて実行
            srv-&gt;&gt;llm: ツールの結果
        end
        llm--&gt;&gt;srv: 返事の文
        srv-&gt;&gt;app: /speech/say（読み上げ）
        srv-&gt;&gt;web: /llm/response
    end
</pre>

### 文字で話しかける（smabo-web）

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス

    user-&gt;&gt;web: 「LLM」タブで文章を入力して「送信」
    web-&gt;&gt;srv: POST /llm/chat {"text", "speak"}
    srv-&gt;&gt;llm: 会話の履歴と、使えるツールの一覧
    llm--&gt;&gt;srv: 返事の文
    Note over srv: speak が true なら、smabo-app に /speech/say を送る
    srv-&gt;&gt;web: /llm/response
    srv--&gt;&gt;web: 200 {"prompt", "via", "text", "ok"}
</pre>

### 文字で話しかける（機能拡張）

<pre class="mermaid">
sequenceDiagram
    participant ext as 機能拡張
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス

    ext-&gt;&gt;srv: /llm/prompt（id・text）
    srv-&gt;&gt;llm: 会話の履歴と、使えるツールの一覧
    llm--&gt;&gt;srv: 返事の文
    srv-&gt;&gt;ext: /llm/response（同じ id）
    opt 返事から 60 秒以内に、同じ id がもう一度届いた
        ext-&gt;&gt;srv: /llm/prompt（同じ id）
        Note over srv: LLM には送らない
        srv-&gt;&gt;ext: /llm/response（前と同じ返事）
    end
</pre>

### カメラを見せる

「カメラを見る」を許可し、smabo-app のカメラが ON のときの流れです。

<pre class="mermaid">
sequenceDiagram
    participant llm as LLM のサービス
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    llm--&gt;&gt;srv: ツール look
    srv-&gt;&gt;app: /camera/snapshot（id）
    Note over app: 写真を 1 枚撮り、768 px までに縮める
    app-&gt;&gt;srv: /camera/snapshot/result（同じ id、JPEG）
    srv-&gt;&gt;llm: 写真
    llm--&gt;&gt;srv: 写真を見た返事
    Note over srv: 写真は保存しない
</pre>

### ロボットを動かす

「ロボットを動かす」を許可したときの、`move` の流れです。

<pre class="mermaid">
sequenceDiagram
    actor user as 人
    participant web as smabo-web
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス
    participant esp as smabo-esp32

    llm--&gt;&gt;srv: ツール move {"distance_m": 0.3}
    Note over srv: 許可・範囲・ほかに動いているツールがないかを確かめる
    loop 50 ms ごと、目標の距離まで
        srv-&gt;&gt;esp: /cmd_vel（0.15 m/s まで）
        esp-&gt;&gt;srv: /wheel_vels・/scan
        Note over srv: 進んだ距離と、前の障害物を見る
    end
    opt 途中で「止まって」と話すか、smabo-web で操作した
        user-&gt;&gt;web: 操作
        web-&gt;&gt;srv: /cmd_vel
        Note over srv: ツールを止める
    end
    srv-&gt;&gt;esp: /cmd_vel（速度 0）
    srv-&gt;&gt;llm: 結果（進んだ距離・止まった理由）
</pre>

### 外部のツールを追加する

途中でやめるときの流れは、[外部のプログラムのツール](/architecture/design/llm/#外部のプログラムのツール)の図を参照してください。

<pre class="mermaid">
sequenceDiagram
    participant ext as 機能拡張
    participant srv as サーバー（smabo-app 内）
    participant llm as LLM のサービス

    ext-&gt;&gt;srv: /tools/list （id、ツールの定義の一覧）
    srv-&gt;&gt;ext: /tools/status（同じ id、受け付けた名前・断った理由）
    llm--&gt;&gt;srv: 追加したツールの呼び出し
    srv-&gt;&gt;ext: /tools/call（id・name・args）
    Note over ext: 実行する
    ext-&gt;&gt;srv: /tools/result（同じ id）
    srv-&gt;&gt;llm: 結果
</pre>

### 外部の LLM アプリから使う（MCP）

会話は外のアプリの中で行い、smabo はツールだけを提供します。「LLM を使用する」が OFF でも使えます。

<pre class="mermaid">
sequenceDiagram
    participant host as 外の LLM アプリ
    participant srv as サーバー（smabo-app 内）
    participant app as smabo-app（顔・センサー）

    host-&gt;&gt;srv: POST /mcp initialize
    srv--&gt;&gt;host: サーバーの情報
    host-&gt;&gt;srv: POST /mcp tools/list
    srv--&gt;&gt;host: 使えるツールの一覧
    host-&gt;&gt;srv: POST /mcp tools/call（例: say）
    Note over srv: 許可と引数を確かめる
    srv-&gt;&gt;app: /speech/say
    app-&gt;&gt;srv: /speech/say/result
    srv--&gt;&gt;host: ツールの結果
</pre>
