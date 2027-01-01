---
title: "ガイドの流れ: 基礎"
description: "スマホだけで使うガイドと、LLMのガイドのシーケンス図です。"
---

## 共通の起動手順

対象のガイド： [共通の起動手順](/ja/guides/startup/)

### smabo-appの起動とsmabo-webの接続

smabo-app・smabo-webのガイドで行う処理はこれだけです（@fig-n34）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant app as smabo-app（顔・センサー）
    participant srv asサーバー（smabo-app内）
    participant web as smabo-web

    user-&gt;&gt;app: smabo-appを起動
    app-&gt;&gt;srv: サーバーを :9090で開始（mDNSでsmabo-app.localを知らせる）
    app-&gt;&gt;srv: WebSocketで接続、/hello
    user-&gt;&gt;web: ブラウザーでhttp://smabo-app.local:9090/ を開く
    web-&gt;&gt;srv: GET /（HTTP）
    srv--&gt;&gt;web: smabo-webの画面
    web-&gt;&gt;srv: WebSocketで接続、/hello
    srv--&gt;&gt;web: /server/info（プロトコル番号）・/server/clients（つながっているもの）
    Note over web: 「smabo-appに接続中」と表示
</pre>

: smabo-appの起動とsmabo-webの接続 {#fig-n34}

### smabo-appとマイコンの接続確認

@fig-k56に、smabo-appとマイコンの接続確認を示します。

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-mcu
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）
    participant web as smabo-web

    esp-&gt;&gt;srv: WebSocketで接続、/hello・/joint_info・/mobile_robot_info・/sensor_info・/config
    srv--&gt;&gt;esp: /server/info
    srv-&gt;&gt;web: /server/clients（smabo-mcuが加わる）
    Note over app: 画面の上部に「マイコン接続中」と表示
</pre>

: smabo-appとマイコンの接続確認 {#fig-k56}

### smabo-webとマイコンの接続確認（Ping）

「REST (web↔smabo-mcu)」のPingは、設定を読めるかどうかで確かめます（@fig-m67）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant esp as smabo-mcu

    user-&gt;&gt;web: 「Ping」をクリック
    web-&gt;&gt;srv: GET /devices/smabo-mcu/config
    srv-&gt;&gt;esp: GET /config（中継）
    esp--&gt;&gt;srv: 200設定
    srv--&gt;&gt;web: 200設定
    Note over web: OKと往復時間を表示
</pre>

: smabo-webとマイコンの接続確認（Ping）{#fig-m67}

「WS (smabo-app↔smabo-mcu)」のPingは、`/ping` に付けたトークンが `/pong` で返るまでを測ります（2秒で打ち切り）。

### smabo-rosの起動と接続確認

@fig-d8に、smabo-rosの起動と接続確認を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant ui as smabo-rosの操作画面
    participant ros as smabo-ros
    participant srv asサーバー（smabo-app内）
    participant web as smabo-web

    user-&gt;&gt;ros: docker compose up
    ros-&gt;&gt;srv: server_bridgeがWebSocketで接続、/hello
    srv--&gt;&gt;ros: /server/info・/mobile_robot_info・/joint_info
    srv-&gt;&gt;web: /server/clients（smabo-ros-bridgeが加わる）
    Note over web: 「接続の確認」の「つながっているもの」に表示
    user-&gt;&gt;ui: ブラウザーでhttp://localhost:9091/ を開く
    ui-&gt;&gt;ros: 画面を読み込み（ui_server :9091）
    ui-&gt;&gt;ros: rosbridge（:9090）にWebSocketで接続
</pre>

: smabo-rosの起動と接続確認 {#fig-d8}

## smaboの顔

対象のガイド： [smaboの顔](/ja/guides/smabo_face/)

### 顔のカスタマイズ

「顔の設定」の変更は、スマホの設定のREST APIに送ります（@fig-j67）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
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

: 顔のカスタマイズ {#fig-j67}

### 表情の変更

@fig-m98に、表情の変更を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;web: 表情名を入力して「設定」、または表情名のボタン
    web-&gt;&gt;srv: /robot_face/expression（id・name）
    srv-&gt;&gt;app: /robot_face/expression
    alt名前の表情がある
        Note over app: 表情を切り替える
        app-&gt;&gt;srv: /robot_face/expression/result（同じid、succeeded）
    elseない
        app-&gt;&gt;srv: /robot_face/expression/result（同じid、rejected、unknown_name）
    end
    srv-&gt;&gt;web: /robot_face/expression/result（同じid）
</pre>

: 表情の変更 {#fig-m98}

### 目をコントローラーで動かす

@fig-m34に、目をコントローラーで動かすを示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: モードを「追従」に変更
    loopコントローラーを操作している間（最短50 msごと）
        user-&gt;&gt;web: 「視線の操作」を動かす
        web-&gt;&gt;srv: /robot_face/look_at（見る方向）
        srv-&gt;&gt;app: /robot_face/look_at
        Note over app: 目をその方向へ向ける
    end
    Note over app: モードが「ランダム」のときは /robot_face/look_atを使わない
</pre>

: 目をコントローラーで動かす {#fig-m34}

## スマホセンサー

対象のガイド： [スマホセンサー](/ja/guides/smabo_sensors/)

### IMU・GPSの可視化

@fig-h75に、IMU・GPSの可視化を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant app as smabo-app（顔・センサー）
    participant srv asサーバー（smabo-app内）
    participant web as smabo-web

    user-&gt;&gt;app: センサーのボタンをON
    loopセンサーの値が出るたび
        app-&gt;&gt;srv: /imu/data・/gps/fix
        srv-&gt;&gt;web: 配信
        Note over web: 「センサー」タブに表示
    end
    user-&gt;&gt;app: OFFにすると送信を止める
</pre>

: IMU・GPSの可視化 {#fig-h75}

### カメラの映像（プレビュー）

映像はサーバーを通らず、WebRTCでスマホからブラウザーへ直接届きます。サーバーは接続の準備（シグナリング）だけを中継します（@fig-g80）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: 「カメラ」をON
    user-&gt;&gt;web: 「プレビュー」をクリック
    web-&gt;&gt;srv: /webrtc/preview（enabled: true・peer）
    srv-&gt;&gt;app: /webrtc/preview
    app-&gt;&gt;srv: /webrtc/preview/offer（同じpeer）
    srv-&gt;&gt;web: /webrtc/preview/offer
    web-&gt;&gt;srv: /webrtc/preview/answer・/webrtc/preview/ice_candidate
    srv-&gt;&gt;app: /webrtc/preview/answer・/webrtc/preview/ice_candidate
    app--&gt;&gt;web: カメラの映像（WebRTC）
    Note over web: 10秒待ってもofferが来なければ、もう一度頼む
</pre>

: カメラの映像（プレビュー）{#fig-g80}

## 音声処理

対象のガイド： [音声処理](/ja/guides/audioproc/)

### 音声認識（スマホで認識する、既定）

@fig-k47に、音声認識（スマホで認識する、既定）を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant app as smabo-app（顔・センサー）
    participant srv asサーバー（smabo-app内）
    participant web as smabo-web

    user-&gt;&gt;app: 「smabo」と話しかける
    Note over app: ウェイクワードを見つけ、目を虹色にする
    user-&gt;&gt;app: 続けて話す
    Note over app: スマホの音声認識で文字にする
    app-&gt;&gt;srv: /speech_to_text（text）
    srv-&gt;&gt;web: /speech_to_text
    Note over web: 「顔」タブの「認識した音声」に表示
    opt機能拡張がつながり、文字の送信がON
        Note over srv: 機能拡張にも /speech_to_textを送る
    end
</pre>

: 音声認識（スマホで認識する、既定）{#fig-k47}

LLMがオンのときは、サーバーが同じ文字をLLMにも渡します（[LLM のガイド](#llm)の図）。

### 音声認識（外部サービスで認識する）

「音声認識をする場所」が「外部サービス」のときの流れです（@fig-j32）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant app as smabo-app（顔・センサー）
    participant srv asサーバー（smabo-app内）
    participant stt as音声認識のサービス
    participant web as smabo-web

    user-&gt;&gt;app: 「smabo」と話しかけ、続けて話す
    Note over app: 録音する（無音が1.5秒続いたら終わり）
    app-&gt;&gt;srv: /speech/audio（WAV）
    srv-&gt;&gt;stt: POST /audio/transcriptions（録音・モデル・言語）
    alt文字になった
        stt--&gt;&gt;srv: 文字
        srv-&gt;&gt;web: /speech_to_text（text）
    else失敗した
        stt--&gt;&gt;srv: エラー
        srv-&gt;&gt;web: 失敗の通知（notice）
    end
</pre>

: 音声認識（外部サービスで認識する）{#fig-j32}

### 音声認識（機能拡張で認識する）

「音声認識をする場所」が「機能拡張に送る」のときの流れです。機能拡張がつながっていない間は、スマホで認識します（@fig-h8）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant app as smabo-app（顔・センサー）
    participant srv asサーバー（smabo-app内）
    participant ext as機能拡張
    participant web as smabo-web

    user-&gt;&gt;app: 「smabo」と話しかけ、続けて話す
    Note over app: 録音する
    app-&gt;&gt;srv: /speech/audio（WAV）
    srv-&gt;&gt;ext: /speech/audio（id・data。idはサーバーが付ける）
    Note over ext: 音声を文字にする
    ext-&gt;&gt;srv: /speech_to_text（同じid・text。失敗ならerror）
    Note over srv: 60秒以内の1回だけ受け取る
    srv-&gt;&gt;web: /speech_to_text
</pre>

: 音声認識（機能拡張で認識する）{#fig-h8}

### 音声合成

@fig-m93に、音声合成を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;web: 文章を入力して「話す」をクリック
    web-&gt;&gt;srv: /speech/say（id・text）
    srv-&gt;&gt;app: /speech/say
    alt「読み上げ」がON
        app-&gt;&gt;srv: /speech/say/result accepted
        srv-&gt;&gt;web: accepted（同じid）
        Note over app: 読み上げる（「吹き出し」がONなら文も表示）
        app-&gt;&gt;srv: /speech/say/result succeeded
        srv-&gt;&gt;web: succeeded（同じid）
    else OFF
        app-&gt;&gt;srv: /speech/say/result rejected（tts_off）
        srv-&gt;&gt;web: rejected（同じid）
    end
</pre>

: 音声合成 {#fig-m93}

## 画像処理

対象のガイド： [画像処理](/ja/guides/imgproc/)

### 画像認識

@fig-g3に、画像認識を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: 「カメラ」をON
    user-&gt;&gt;web: 「検出」を有効化し、モードとMin sizeを選ぶ
    web-&gt;&gt;srv: /vision/config/set（変えた項目だけ）
    srv-&gt;&gt;app: /vision/config/set
    app-&gt;&gt;srv: /vision/config（反映したあとの設定）
    srv-&gt;&gt;web: /vision/config
    loop capture_fpsごと（最大10回/秒）
        Note over app: カメラの画像から、マーカー・色・顔・QRを探す
        app-&gt;&gt;srv: /vision/detections（位置と大きさ）
        srv-&gt;&gt;web: /vision/detections
        optマーカーかQRを見つけた
            app-&gt;&gt;srv: /vision/markers（番号・内容）
            srv-&gt;&gt;web: /vision/markers
        end
    end
</pre>

: 画像認識 {#fig-g3}

### 認識結果で目を動かす

首と走行の制御は、[首振り](/ja/architecture/design/guide-flows-transform/#首振り)と[移動ロボット](/ja/architecture/design/guide-flows-transform/#移動ロボット)の図を参照してください（@fig-f21）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）

    user-&gt;&gt;app: 顔のモードを「追従」に変更
    user-&gt;&gt;web: 「動作」で目の制御を有効化
    web-&gt;&gt;srv: /vision/config/set
    srv-&gt;&gt;app: /vision/config/set
    loop検出のたび
        Note over app: 一番大きい物体の位置を、見る方向に直す
        Note over app: 目をその方向へ向ける（アプリの中で完結。/robot_face/look_atは送らない）
    end
</pre>

: 認識結果で目を動かす {#fig-f21}

## ベースパーツの作成

対象のガイド： [ベースパーツの作成](/ja/guides/base/)。部品の作成と組み立てだけなので、通信の処理はありません。

@fig-robot-baseは、このガイドを終えたときのsmaboです。

![ベースパーツの完成形。白い本体の前に、青い目を映したスマホが付いている](/images/design/robots/base.png)

: ベースパーツの完成形：本体の箱の前にスマホを付ける {#fig-robot-base}

## LLM

対象のガイド： [LLM](/ja/guides/llm/)

### LLMの設定と「試す」

@fig-g33に、LLMの設定と「試す」を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant llm as LLMのサービス

    user-&gt;&gt;web: 種類・アドレス・モデル・APIキーを入力して「保存」
    web-&gt;&gt;srv: POST /llm/config
    srv--&gt;&gt;web: 保存した設定（APIキーは返さず、末尾4文字だけ）
    user-&gt;&gt;web: 「試す」をクリック
    web-&gt;&gt;srv: POST /llm/test
    srv-&gt;&gt;llm: 短い会話（get_statusのツール付き）
    llm--&gt;&gt;srv: 返事・ツールの呼び出し
    srv--&gt;&gt;web: 結果（話せたか、ツールを使えたか）
    user-&gt;&gt;web: 「LLMを使用する」をON
    web-&gt;&gt;srv: POST /llm/config {"enabled": true}
</pre>

: LLMの設定と「試す」{#fig-g33}

### 声で話しかける

どの場所で音声認識をしても、文字になったあとは同じです（認識までの流れは[音声処理](#音声処理)の図）（@fig-d49）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant app as smabo-app（顔・センサー）
    participant srv asサーバー（smabo-app内）
    participant web as smabo-web
    participant llm as LLMのサービス

    user-&gt;&gt;app: 「smabo」と話しかけ、続けて話す
    Note over app,srv: 音声認識（スマホ・外部サービス・機能拡張のどれか）
    parお知らせ
        srv-&gt;&gt;web: /speech_to_text
    and LLMの会話（LLMがONのときだけ）
        srv-&gt;&gt;llm: 会話の履歴と、使えるツールの一覧
        opt LLMがツールを選んだ（max_steps回まで）
            llm--&gt;&gt;srv: ツールの呼び出し
            Note over srv: 許可と引数を確かめて実行
            srv-&gt;&gt;llm: ツールの結果
        end
        llm--&gt;&gt;srv: 返事の文
        srv-&gt;&gt;app: /speech/say（読み上げ）
        srv-&gt;&gt;web: /llm/response
    end
</pre>

: 声で話しかける {#fig-d49}

### 文字で話しかける（smabo-web）

@fig-d15に、文字で話しかける（smabo-web）を示します。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant llm as LLMのサービス

    user-&gt;&gt;web: 「LLM」タブで文章を入力して「送信」
    web-&gt;&gt;srv: POST /llm/chat {"text", "speak"}
    srv-&gt;&gt;llm: 会話の履歴と、使えるツールの一覧
    llm--&gt;&gt;srv: 返事の文
    Note over srv: speakがtrueなら、smabo-appに /speech/sayを送る
    srv-&gt;&gt;web: /llm/response
    srv--&gt;&gt;web: 200 {"prompt", "via", "text", "ok"}
</pre>

: 文字で話しかける（smabo-web）{#fig-d15}

### 文字で話しかける（機能拡張）

@fig-c75に、文字で話しかける（機能拡張）を示します。

<pre class="mermaid">
sequenceDiagram
    participant ext as機能拡張
    participant srv asサーバー（smabo-app内）
    participant llm as LLMのサービス

    ext-&gt;&gt;srv: /llm/prompt（id・text）
    srv-&gt;&gt;llm: 会話の履歴と、使えるツールの一覧
    llm--&gt;&gt;srv: 返事の文
    srv-&gt;&gt;ext: /llm/response（同じid）
    opt返事から60秒以内に、同じidがもう一度届いた
        ext-&gt;&gt;srv: /llm/prompt（同じid）
        Note over srv: LLMには送らない
        srv-&gt;&gt;ext: /llm/response（前と同じ返事）
    end
</pre>

: 文字で話しかける（機能拡張）{#fig-c75}

### カメラを見せる

「カメラを見る」を許可し、smabo-appのカメラがONのときの流れです（@fig-h74）。

<pre class="mermaid">
sequenceDiagram
    participant llm as LLMのサービス
    participant srv asサーバー（smabo-app内）
    participant app as smabo-app（顔・センサー）

    llm--&gt;&gt;srv: ツールlook
    srv-&gt;&gt;app: /camera/snapshot（id）
    Note over app: 写真を1枚撮り、768 pxまでに縮める
    app-&gt;&gt;srv: /camera/snapshot/result（同じid、JPEG）
    srv-&gt;&gt;llm: 写真
    llm--&gt;&gt;srv: 写真を見た返事
    Note over srv: 写真は保存しない
</pre>

: カメラを見せる {#fig-h74}

### ロボットを動かす

「ロボットを動かす」を許可したときの、`move` の流れです（@fig-c59）。

<pre class="mermaid">
sequenceDiagram
    actor user as人
    participant web as smabo-web
    participant srv asサーバー（smabo-app内）
    participant llm as LLMのサービス
    participant esp as smabo-mcu

    llm--&gt;&gt;srv: ツールmove {"distance_m": 0.3}
    Note over srv: 許可・範囲・ほかに動いているツールがないかを確かめる
    loop 50 msごと、目標の距離まで
        srv-&gt;&gt;esp: /cmd_vel（0.15 m/sまで）
        esp-&gt;&gt;srv: /odom・/joint_states・/scan
        Note over srv: 進んだ距離と、前の障害物を見る
    end
    opt途中で「止まって」と話すか、smabo-webで操作した
        user-&gt;&gt;web: 操作
        web-&gt;&gt;srv: /cmd_vel
        Note over srv: ツールを止める
    end
    srv-&gt;&gt;esp: /cmd_vel（速度0）
    srv-&gt;&gt;llm: 結果（進んだ距離・止まった理由）
</pre>

: ロボットを動かす {#fig-c59}

### 外部のツールを追加する

途中でやめるときの流れは、[外部のプログラムのツール](/ja/architecture/design/llm/#外部のプログラムのツール)の図を参照してください（@fig-k49）。

<pre class="mermaid">
sequenceDiagram
    participant ext as機能拡張
    participant srv asサーバー（smabo-app内）
    participant llm as LLMのサービス

    ext-&gt;&gt;srv: /tools/list（id、ツールの定義の一覧）
    srv-&gt;&gt;ext: /tools/status（同じid、受け付けた名前・断った理由）
    llm--&gt;&gt;srv: 追加したツールの呼び出し
    srv-&gt;&gt;ext: /tools/call（id・name・args）
    Note over ext: 実行する
    ext-&gt;&gt;srv: /tools/result（同じid）
    srv-&gt;&gt;llm: 結果
</pre>

: 外部のツールを追加する {#fig-k49}

### 外部のLLMアプリから使う（MCP）

会話は外のアプリの中で行い、smaboはツールだけを提供します。「LLMを使用する」がOFFでも使えます（@fig-g37）。

<pre class="mermaid">
sequenceDiagram
    participant host as外のLLMアプリ
    participant srv asサーバー（smabo-app内）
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

: 外部のLLMアプリから使う（MCP）{#fig-g37}
