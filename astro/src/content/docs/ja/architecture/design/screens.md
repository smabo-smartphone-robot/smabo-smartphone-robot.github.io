---
title: "画面仕様"
description: "smabo-app・smabo-web・smabo-ros・smabo-simの画面の一覧、移り方、共通の決まり、各画面の中身です。"
---

<div class="points">

**要旨**

- 画面は4つのコンポーネントにある。スマホの顔（smabo-app）、操作と設定（smabo-web）、ナビゲーションと動作計画（smabo-ros）、シミュレーター（smabo-sim）。
- 設定はsmabo-webに集めている。smabo-appの設定画面には、接続・言語・ログだけを置く。
- 操縦できるのは1つのブラウザーだけ。ほかのブラウザーは見るだけになる。

</div>

画面仕様は、画面一覧・画面の移り方・共通の決まり・各画面の中身の順に書きます（参考： [画面設計書の書き方](https://www.issoh.co.jp/column/details/19788/)）。
使い方の手順は各ガイドにあります。

各画面は、次の順に書きます。

1. **図**: 画面の部品に番号を付けたもの。
2. **番号の表**: 番号ごとの部品・種類・操作したときに起きること・使うトピックやAPI。
3. **状態**: 図に出ていない表示（つながっていないとき、使えないときなど）。

## 画面一覧

@tbl-k54に、画面一覧をまとめます。

| ID | コンポーネント | 画面 | 中身 |
|---|---|---|---|
| A-01 | smabo-app | 顔 | 目を全画面に出す。上に接続の状態、下にセンサーの切り替えと設定ボタン |
| A-02 | smabo-app | 設定 | 接続の状態、接続先、smabo-webを開く、言語、ログ |
| A-03 | smabo-app | 顔の設定 | 表情の一覧と、目の形・色の編集（横向き） |
| A-04 | smabo-app | smabo-web（アプリの中） | smabo-webをアプリの中で開く |
| W-00 | smabo-web | 全体の枠 | ヘッダー（接続・テーマ・言語）、タブを並べる作業場所、操作権の帯 |
| W-01 | smabo-web | 顔 | 表情、発話、視線、認識した音声 |
| W-02 | smabo-web | センサー | IMU、GPS、LiDAR、距離センサー、カメラ |
| W-03 | smabo-web | 走行 | コントローラー、速度の上限、オドメトリー、車輪、走った跡 |
| W-04 | smabo-web | サーボ | 関節ごとの角度、有効・脱力、ランダム動作 |
| W-05 | smabo-web | 画像処理 | 見つけるもの（モード）、動き、検出結果 |
| W-06 | smabo-web | LLM | 文字での会話と、声での会話の記録 |
| W-07 | smabo-web | 設定 | マイコンとスマホの設定、LLMと許可 |
| W-08 | smabo-web | ログ | 送ったもの・届いたものの記録、絞り込み、手で送る |
| R-01 | smabo-ros | Navigation | 地図作り（SLAM）とナビゲーション、3Dの表示 |
| R-02 | smabo-ros | Motion Plan | アームの目標、計画、実行、3Dの表示 |
| S-01 | smabo-sim | `/view` | シミュレーターの3Dの表示と、モデルの切り替え |
| S-02 | smabo-sim | `/phone` | まねたスマホの画面とカメラ |

: 画面一覧 {#tbl-k54}

## 画面の移り方

@fig-e99に、画面の移り方を示します。

![smabo-appは顔の画面から設定と顔の設定へ、設定からsmabo-webへ移る。smabo-webは全体の枠の中にW-01〜W-08のタブを出す。smabo-rosはNavigationとMotion Planをタブで切り替える](/images/design/screen-map.drawio.svg)

: 画面の移り方 {#fig-e99}

smabo-webはタブで移ります。ページは1つで、画面の移り変わりはありません。

## 共通の決まり

@tbl-h20に、共通の決まりをまとめます。

| 項目 | 決まり |
|---|---|
| 言語 | 日本語と英語。smabo-appは「自動（スマホの言語）」、smabo-webは「自動（ブラウザーの言語）」が既定 |
| テーマ | smabo-webは自動・ライト・ダーク。smabo-appは黒い背景だけ |
| スマホの向き | smabo-appは横向き（顔として使うため）。smabo-webをアプリの中で開くときは縦向き |
| 操作権 | 走らせたり動かしたりできるのは1つのブラウザーだけ。ほかのブラウザーには「（名前）が操作中です。見るだけですが、STOPは使えます。」と出て、「操作を引き継ぐ」で移せる |
| 止める | 走行の指令は、キーを離したとき、ウィンドウから離れたときに0を送る。STOPは誰でも押せる |
| 接続の表示 | smabo-webは右下、smabo-appは顔の画面の上に出す |
| 使えないとき | 機器がつながっていない、設定がまだ届いていないなどで操作できないときは、その理由を出してボタンを使えなくする |
| 状態の保存 | smabo-webで利用者が選んだもの（タブの配置、速度の上限など）は、読み込み直しても戻す（[リロード後の状態保持](/ja/architecture/design/web/#リロード後の状態保持)） |
| 結果の返る指令 | 送ったあと「スマホの返事を待っています…」を出し、返事で「完了」「途中で止まりました」「実行されませんでした」に変える |

: 共通の決まり {#tbl-h20}

## smabo-app

図は、iOSシミュレーターで動かしたsmabo-appです（日本語の表示）。

### A-01顔

<div class="annot">
<img src="/images/design/screens/app-face.png" alt="smabo-app の顔の画面。目の上に状態とボタン、下にセンサーの切り替えと話しかけるボタン" width="1568" height="721" />
<span class="pin" style="left:7.7%;top:2.8%">1</span>
<span class="pin" style="left:42.7%;top:13.6%">2</span>
<span class="pin" style="left:27.1%;top:23.6%">3</span>
<span class="pin" style="left:42.7%;top:23.6%">4</span>
<span class="pin" style="left:58.4%;top:23.6%">5</span>
<span class="pin" style="left:86.7%;top:13.6%">6</span>
<span class="pin" style="left:40.9%;top:64.8%">7</span>
<span class="pin" style="left:6.7%;top:87.7%">8</span>
<span class="pin" style="left:88.3%;top:87.7%">9</span>
<span class="pin" style="left:15.9%;top:48.5%">10</span>
</div>

@tbl-d97に、A-01顔をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 状態の帯 | 表示 | サーバーにつながっているもの（smabo-web・マイコン・外部のプログラム）を、名前と通信ごとのランプで出す。プロトコルの番号が違えば「プロトコルの不一致」 | — |
| 2 | 目の動き | 切り替え | ランダムに動く「ランダム」と、指示された場所を見る「Follow」。どちらもまばたきする | `/robot_face/look_at` |
| 3 | 吹き出し | 切り替え | 届いた文章を、顔の上に吹き出しで出すか | `/speech/say` |
| 4 | 読み上げ | 切り替え | 届いた文章を読み上げるか | `/speech/say` |
| 5 | LLM | 切り替え | LLMとの会話のオン・オフ。オンにする前に、話した内容がLLMに送られることと料金を確かめる。未設定なら、smabo-webで設定するように出す | `POST /llm/config` |
| 6 | 顔の設定 | ボタン | A-03を開く | — |
| 7 | 話しかける | ボタン | 押すと、ウェイクワードなしで聞き取る。聞いている間は、そのことを出す | `/speech_to_text` |
| 8 | センサーの切り替え | 切り替え | 音声・カメラ・IMU・GPSを、それぞれ使うかどうか | `/speech_to_text`・`/imu/data`・`/gps/fix` など |
| 9 | 設定 | ボタン | A-02を開く | — |
| 10 | 目 | 表示 | smaboの目。表情で形と色が変わる | `/robot_face/expression` |

: A-01顔 {#tbl-d97}

1〜9は、設定によって、しばらく触らないと隠れます。画面をダブルタップすると、また出ます。

### A-02設定

<div class="annot portrait">
<img src="/images/design/screens/app-settings.png" alt="smabo-app の設定画面。目次、通信状態、接続、その他の設定、言語" width="721" height="1568" />
<span class="pin" style="left:3.3%;top:17.2%">1</span>
<span class="pin" style="left:1.9%;top:26.1%">2</span>
<span class="pin" style="left:1.9%;top:48.3%">3</span>
<span class="pin" style="left:2.5%;top:75.1%">4</span>
<span class="pin" style="left:1.9%;top:81.9%">5</span>
<span class="pin" style="left:1.9%;top:98.5%">6</span>
</div>

@tbl-e98に、A-02設定をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 目次 | リンク | 下の各項目へ移る | — |
| 2 | 通信状態 | 表示 | 今つながっているものと、通信ごとのランプ（緑: つながっている、赤: 応答がない） | — |
| 3 | 接続 | 表示 | サーバーの状態と、smabo-webを開くアドレス（図では隠している） | — |
| 4 | smabo-webを開く | ボタン | A-04を開く。センサー・画像処理・オドメトリー・音声などの設定はsmabo-webで変える | — |
| 5 | 言語 | 選択 | 自動（スマホの言語）・English・日本語 | — |
| 6 | ログ | 表示 | アプリの記録 | — |

: A-02設定 {#tbl-e98}

### A-03顔の設定

<div class="annot">
<img src="/images/design/screens/app-face-settings.png" alt="smabo-app の顔の設定画面。左に見本、右に表情の一覧と編集" width="1568" height="721" />
<span class="pin" style="left:8.6%;top:5.5%">1</span>
<span class="pin" style="left:12.8%;top:37.3%">2</span>
<span class="pin" style="left:51.7%;top:22.5%">3</span>
<span class="pin" style="left:77.5%;top:22.5%">4</span>
<span class="pin" style="left:86.1%;top:22.5%">5</span>
<span class="pin" style="left:51.0%;top:34.4%">6</span>
<span class="pin" style="left:52.3%;top:74.9%">7</span>
<span class="pin" style="left:62.8%;top:74.9%">8</span>
<span class="pin" style="left:78.8%;top:74.9%">9</span>
<span class="pin" style="left:50.7%;top:86.7%">10</span>
</div>

@tbl-g2に、A-03顔の設定をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 戻る | ボタン | A-01に戻る | — |
| 2 | 見本 | 表示 | 選んでいる表情の目 | — |
| 3 | 表情 | 表示 | 表情の一覧の見出し | — |
| 4 | 追加 | ボタン | 表情を足す | — |
| 5 | ひな形に戻す | ボタン | 表情の一覧を、ひな形に戻す | — |
| 6 | 表情の一覧 | ボタン | 押した表情を選ぶ。● は今の表情 | — |
| 7 | 複製 | ボタン | 選んだ表情を写す | — |
| 8 | 名前を変える | ボタン | 選んだ表情の名前を変える | — |
| 9 | 削除 | ボタン | 選んだ表情を消す | — |
| 10 | 編集中 | 表示 | 編集している表情。この下で、目の形（丸・弧・ハートなど）と色を変える。左右の目を別々にもできる（ウインクなど） | — |

: A-03顔の設定 {#tbl-g2}

### A-04 smabo-web（アプリの中）

smabo-appのサーバーからsmabo-webを開きます。中身はW-00〜W-08と同じです。

- ブラウザーに切り替えるとアプリが裏に回り、OSにサーバーを止められることがある。アプリを前面に出したまま使うための画面。
- 「閉じる」と「読み込み直す」がある。

## smabo-web

### W-00全体の枠

<div class="annot">
<img src="/images/design/screens/web-frame.png" alt="smabo-web の全体の枠。上にヘッダー、その下にタブと作業場所" width="1280" height="900" />
<span class="pin" style="left:8.6%;top:1.8%">1</span>
<span class="pin" style="left:15.1%;top:1.8%">2</span>
<span class="pin" style="left:28.1%;top:1.8%">3</span>
<span class="pin" style="left:32.9%;top:1.8%">4</span>
<span class="pin" style="left:71.1%;top:1.8%">5</span>
<span class="pin" style="left:83.7%;top:1.8%">6</span>
<span class="pin" style="left:0.9%;top:8.4%">7</span>
<span class="pin" style="left:92.9%;top:7.7%">8</span>
</div>

@tbl-g19に、W-00全体の枠をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 接続の確認 | ボタン | つながっているものの一覧（[項目](/ja/architecture/design/topics/#serverclients)）を開く | `/server/clients` |
| 2 | サーバーのアドレス | 入力 | smabo-appのhost:port。既定は、開いたページのアドレス | — |
| 3 | 接続・切断 | ボタン | サーバーにつなぐ・切る | WebSocket |
| 4 | メッセージの数 | 表示 | 1秒あたりに届いたメッセージの数 | — |
| 5 | テーマ | 切り替え | 自動・ライト・ダーク | — |
| 6 | 言語 | 選択 | 自動（ブラウザーの言語）・English・日本語 | — |
| 7 | タブ | 切り替え | 顔・センサー・走行・サーボ・画像処理・LLM・設定・ログ（W-01〜W-08） | — |
| 8 | 枠の分割 | ボタン | 右か下に枠を足す（4つまで）。枠はつまみで入れ替え、× で閉じる | — |

: W-00全体の枠 {#tbl-g19}

つないでいる間、ヘッダーには次のものも出ます（図にはありません）。

- 停止：押すと `/emergency_stop` で車輪と関節を止める。止めている間は「停止中」と「解除」のボタンを出す。ソフトウェアの停止で、安全装置ではない。
- 電池：届いた電池を、場所ごとに残り（%）か電圧で出す。スマホの電池は「スマホ」と出す。3分届かないと消す。

画面に出ていないときの表示です。

- **切断中**: 2の横に、マイコンのアドレスの欄も出る。
- **操作権の帯**: 走行やアームを動かすと、「あなたが操作中」「操作をやめる」の帯が出る。ほかの人が操作中のときは「操作を引き継ぐ」が出る。

### W-01顔

<div class="annot">
<img src="/images/design/screens/web-face.png" alt="smabo-web の顔タブ。認識した音声、視線の操作、表情、発話の枠" width="1280" height="900" />
<span class="pin" style="left:2.8%;top:15.8%">1</span>
<span class="pin" style="left:2.8%;top:30.1%">2</span>
<span class="pin" style="left:45.6%;top:59.9%">3</span>
<span class="pin" style="left:17.4%;top:70.9%">4</span>
<span class="pin" style="left:29.0%;top:70.9%">5</span>
<span class="pin" style="left:2.8%;top:74.6%">6</span>
<span class="pin" style="left:2.8%;top:85.4%">7</span>
<span class="pin" style="left:91.0%;top:85.4%">8</span>
</div>

@tbl-d16に、W-01顔をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 認識した音声 | 表示 | スマホから届いた音声認識の文字。届く前は「まだ届いていません」 | `/speech_to_text` |
| 2 | 視線の操作 | パッド | 点を動かすと、視線が動く（スマホの目をFollowにしたとき） | `/robot_face/look_at` |
| 3 | 中央に戻す | ボタン | 視線を真ん中に戻す | `/robot_face/look_at` |
| 4 | 表情の名前 | 入力 | アプリでの表情の名前 | — |
| 5 | 設定 | ボタン | 4の表情を送り、結果を出す | `/robot_face/expression`・`/robot_face/expression/result` |
| 6 | 表情の候補 | ボタン | 押した表情を送る。候補は、スマホにある表情の一覧 | `/robot_face/expression` |
| 7 | 話す文章 | 入力 | 読み上げる文章 | — |
| 8 | 話す | ボタン | 7を送り、読み上げの結果を出す | `/speech/say`・`/speech/say/result` |

: W-01顔 {#tbl-d16}

画像処理が視線を動かしている間は、2を使えなくし、そのことを出します。

### W-02センサー

見出しの横の点は、値が届いているかを示します。

<div class="annot">
<img src="/images/design/screens/web-sensors.png" alt="smabo-web のセンサータブ。IMU、GPS、カメラ、LiDAR の枠" width="1280" height="900" />
<span class="pin" style="left:4.3%;top:15.8%">1</span>
<span class="pin" style="left:28.2%;top:15.8%">2</span>
<span class="pin" style="left:26.7%;top:31.9%">3</span>
<span class="pin" style="left:52.0%;top:16.1%">4</span>
<span class="pin" style="left:63.1%;top:16.1%">5</span>
<span class="pin" style="left:75.9%;top:15.8%">6</span>
</div>

@tbl-j61に、W-02センサーをまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | IMU | 表示 | 姿勢（ロール・ピッチ・ヨー）、ジャイロ、加速度 | `/imu/data` |
| 2 | GPS | 表示 | 緯度・経度・高度・精度 | `/gps/fix` |
| 3 | Googleマップで開く | ボタン | 今の位置をGoogleマップで開く | — |
| 4 | カメラ | 表示 | WebRTCのプレビュー。止めているときは「プレビューはオフ」 | `/webrtc/preview/*` |
| 5 | プレビュー | ボタン | プレビューを始める・止める | `/webrtc/preview/offer` など |
| 6 | LiDAR | 表示 | 点の図、点の数、最遠、フレーム | `/scan` |

: W-02センサー {#tbl-j61}

距離センサーがあるときは、`/range` の値の枠も出ます。範囲内に何もないときは、そう出します。
`/sensor_values` が届くと、「センサーの値」の枠に、送り元ごとに全部の値を出します。

### W-03走行

<div class="annot">
<img src="/images/design/screens/web-drive.png" alt="smabo-web の走行タブ。左に速度と位置、中央にジョイスティック、右に走行の軌跡" width="1280" height="900" />
<span class="pin" style="left:2.8%;top:18.0%">1</span>
<span class="pin" style="left:2.8%;top:31.4%">2</span>
<span class="pin" style="left:2.8%;top:48.0%">3</span>
<span class="pin" style="left:17.0%;top:48.0%">4</span>
<span class="pin" style="left:2.8%;top:67.8%">5</span>
<span class="pin" style="left:2.8%;top:81.1%">6</span>
<span class="pin" style="left:1.6%;top:93.6%">7</span>
<span class="pin" style="left:33.5%;top:39.8%">8</span>
<span class="pin" style="left:61.8%;top:18.3%">9</span>
<span class="pin" style="left:91.8%;top:18.3%">10</span>
</div>

@tbl-d93に、W-03走行をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 速度 | 表示 | 直進と回転の速さ | `/odom` |
| 2 | 位置 | 表示 | x・y・θ | `/odom` |
| 3 | 車輪 | 表示 | 左右の車輪の速さと回転 | `/joint_states` |
| 4 | リセット | ボタン | 3の表示を消す | — |
| 5 | 送った指令 | 表示 | 送った直進と回転 | `/cmd_vel` |
| 6 | 速度の上限 | スライダー | 直進（m/s）と回転（rad/s）の上限。読み込み直しても戻す | — |
| 7 | 停止 | ボタン | 0を送って止める。操作権がなくても押せる | `/cmd_vel` |
| 8 | コントローラー | ジョイスティック・キー | 倒した向きと量で走る。W・A・S・D（矢印キー）でも動き、Spaceで止まる。離すと0を送る | `/cmd_vel` |
| 9 | 走行の軌跡 | 表示 | 走った跡 | `/odom` |
| 10 | 消去 | ボタン | 9を消す | — |

: W-03走行 {#tbl-d93}

画像処理が走行を動かしている間は、そのことを出します。

- 横に動ける台車（`/mobile_robot_info` の `max_lateral`）では、「横に動く（押している間）」のボタンと、送った横の速さを出す。
- その場で回れない台車（`min_turning_radius`）では、その場の回転を送らず、曲がれる円の半径を出す。

### W-04サーボ

関節は `/joint_info` から出します（図は、アームのモデルのシミュレーターにつないだとき）。

<div class="annot">
<img src="/images/design/screens/web-servo.png" alt="smabo-web のサーボタブ。ホームボタンと、関節ごとの枠" width="1280" height="900" />
<span class="pin" style="left:1.6%;top:15.2%">1</span>
<span class="pin" style="left:4.3%;top:29.8%">2</span>
<span class="pin" style="left:2.8%;top:33.1%">3</span>
<span class="pin" style="left:2.8%;top:23.9%">4</span>
</div>

@tbl-g35に、W-04サーボをまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | ホーム | ボタン | 全部の関節を初期の角度へ動かす | `/joint_trajectory` |
| 2 | 関節の名前 | 表示 | 関節の名前。つまみで並べ替えられる | `/joint_info` |
| 3 | 角度 | スライダー | 動かすと、その角度を送る。下に範囲と初期の角度、右に今の角度と、その関節だけのホーム | `/joint_trajectory` |
| 4 | 使えない関節 | 表示 | 有効でない（脱力している）関節は薄く出し、前回の角度だけを出す | `/joint_info` |

: W-04サーボ {#tbl-g35}

- ランダム動作のグループがあるときは、グループごとに、ランダムに動かすかどうかを選ぶ欄が出る。
- smabo-appやマイコンにつながっていないとき、サーボが設定されていないときは、その理由を出して操作できなくする。
- 速さで動かす関節（`/joint_info` の `command` が `velocity`。360°サーボなど）は、角度のスライダーの代わりに「↺ 回す」「回す ↻」を出す。押している間、最大の半分の速さで `/joint_command` を送る。

### W-05画像処理

設定を変えると `/vision/config/set` で送り、スマホが返す `/vision/config` で表示を直します。

<div class="annot">
<img src="/images/design/screens/web-vision.png" alt="smabo-web の画像処理タブ。検出、動作、検出結果の枠" width="1280" height="900" />
<span class="pin" style="left:2.8%;top:15.8%">1</span>
<span class="pin" style="left:2.8%;top:19.8%">2</span>
<span class="pin" style="left:2.8%;top:24.4%">3</span>
<span class="pin" style="left:2.8%;top:29.0%">4</span>
<span class="pin" style="left:2.8%;top:38.4%">5</span>
<span class="pin" style="left:2.8%;top:52.3%">6</span>
<span class="pin" style="left:26.7%;top:15.8%">7</span>
<span class="pin" style="left:26.7%;top:24.9%">8</span>
<span class="pin" style="left:26.7%;top:29.4%">9</span>
<span class="pin" style="left:26.7%;top:33.8%">10</span>
<span class="pin" style="left:2.8%;top:59.7%">11</span>
</div>

@tbl-f99に、W-05画像処理をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 検出 | 枠 | 見つけるものの条件。カメラの水平画角（deg）もここで入れる | `/vision/config/set` |
| 2 | 有効 | チェック | 検出をするか | `/vision/config/set` |
| 3 | モード | 選択 | 顔・色・ArUco・QR。モードに合わせて、色やマーカーの条件の欄が出る | `/vision/config/set` |
| 4 | 検出した文字を読み上げる | チェック | QRなどの文字を読み上げる | `/vision/config/set` |
| 5 | 検出の頻度 | スライダー | 1秒に処理する数（smabo-appは最大10） | `/vision/config/set` |
| 6 | 最小の大きさ | スライダー | これより小さいものは見つけない | `/vision/config/set` |
| 7 | 動作 | 枠 | 見つけた方向で、何を動かすか | — |
| 8 | Gaze | チェック | 目で追う | `/robot_face/look_at` |
| 9 | Servo follow | チェック | 首で追う。選ぶと、関節・向き・PIDの欄が出る | `/joint_trajectory` |
| 10 | Drive follow | チェック | 体で追う。選ぶと、目標の大きさ・速さの上限・PIDの欄が出る | `/cmd_vel` |
| 11 | 検出結果 | 表示 | 見つけた数とマーカー。「プレビュー」で映像に枠を重ねる | `/vision/detections`・`/vision/markers` |

: W-05画像処理 {#tbl-f99}

スマホの設定がまだ届かないときは、「smabo-appからの /vision/configを待っています…」とだけ出します。

### W-06 LLM

LLMの設定はW-07にあります。

<div class="annot">
<img src="/images/design/screens/web-llm.png" alt="smabo-web の LLM タブ。オン・オフ、入力欄、会話の記録" width="1280" height="900" />
<span class="pin" style="left:1.9%;top:18.7%">1</span>
<span class="pin" style="left:1.9%;top:26.7%">2</span>
<span class="pin" style="left:85.7%;top:26.7%">3</span>
<span class="pin" style="left:92.0%;top:26.7%">4</span>
<span class="pin" style="left:1.9%;top:32.6%">5</span>
</div>

@tbl-m99に、W-06 LLMをまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | LLMを使用する | チェック | 会話ホストのオン・オフ | `POST /llm/config` |
| 2 | 文字で話しかける | 入力 | Enterで送る。オフのときは「先に『LLMを使用する』をONにしてください」と出て使えない | `POST /llm/chat` |
| 3 | 読み上げる | チェック | 返事をスマホで読み上げるか | — |
| 4 | 送信 | ボタン | 2を送る | `POST /llm/chat` |
| 5 | 会話 | 表示 | 文字と声での会話の記録 | `/llm/response` |

: W-06 LLM {#tbl-m99}

### W-07設定

区画は開いて閉じられます。図は全部を閉じたところです。

<div class="annot">
<img src="/images/design/screens/web-config.png" alt="smabo-web の設定タブ。マイコン、スマホ、LLM・MCP に許可すること、LLM の 4 つの区画を閉じた状態" width="1280" height="900" />
<span class="pin" style="left:1.7%;top:15.6%">1</span>
<span class="pin" style="left:3.9%;top:21.3%">2</span>
<span class="pin" style="left:1.7%;top:27.0%">3</span>
<span class="pin" style="left:1.7%;top:32.6%">4</span>
</div>

@tbl-k83に、W-07設定をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | Microcontroller (smabo-mcu) | 区画 | モード、サーボ、走行（dc_drive）、LiDAR、詳細（ピン・バス・Wi-Fi。保存で再起動）、設定全体（JSON）。接続確認（RESTとWebSocketのPing）もここにある | `/devices/smabo-mcu/…`・`/ping` |
| 2 | スマホ (smabo-app) | 区画 | カメラ・IMU・GPS・オドメトリー・音声・画面のボタン・顔の設定、表情の編集、設定全体（JSON） | `/devices/smabo-app/…` |
| 3 | LLM・MCPに許可すること | 区画 | 体を動かす・カメラを見る・位置を知る、の許可 | `/tools/config` |
| 4 | LLM（会話とMCP） | 区画 | 種類・アドレス・モデル・APIキー（入力だけ）・システムプロンプト・上限。「試す」で確かめる | `/llm/config`・`/llm/test` |

: W-07設定 {#tbl-k83}

- サーボ・走行・LiDARの値は「保存」でまとめて送る。機能のオン・オフと、サーボの有効・無効はすぐに反映する。
- マイコンの設定がまだ届かないときは、その理由と、BluetoothでWi-Fiを設定するボタンを出す。
- マイコンが電池のドライバーを知らせたときは、「電池」の区画も出す。

### W-08ログ

<div class="annot">
<img src="/images/design/screens/web-log.png" alt="smabo-web のログタブ。絞り込み、一時停止、消去、記録、手で送る欄" width="1280" height="900" />
<span class="pin" style="left:1.6%;top:15.2%">1</span>
<span class="pin" style="left:80.3%;top:15.2%">2</span>
<span class="pin" style="left:87.0%;top:15.2%">3</span>
<span class="pin" style="left:91.6%;top:15.2%">4</span>
<span class="pin" style="left:1.6%;top:53.9%">5</span>
<span class="pin" style="left:92.1%;top:92.9%">6</span>
</div>

@tbl-j6に、W-08ログをまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 絞り込み | 入力 | 入れた文字を含む記録だけを出す | — |
| 2 | 一時停止 | ボタン | 記録を止める・再開する | — |
| 3 | 消去 | ボタン | 記録を消す | — |
| 4 | 件数 | 表示 | 出している数 / 残している数（500まで） | — |
| 5 | 記録 | 表示 | 届いたものと、送ったもの（`[SENT]`） | 全部のトピック |
| 6 | 手で送る | 入力・ボタン | JSONを書いて「送信」で送る | 書いたトピック |

: W-08ログ {#tbl-j6}

部品の問題（`/diagnostics` の警告以上）が届いたり変わったりすると、記録に注意のアイコン（三角）を付けて出します。

## smabo-ros

smabo-rosの操作画面は、同じPCのrosbridgeに直接つなぎます（[smabo-ros](/ja/architecture/design/smabo-ros/)）。
図は、rosbridgeにつながっていないときのものです。

### R-01ナビゲーション

<div class="annot">
<img src="/images/design/screens/ros-nav.png" alt="smabo-ros のナビゲーションの画面。左に操作、右に地図の表示" width="1280" height="900" />
<span class="pin" style="left:10.4%;top:1.8%">1</span>
<span class="pin" style="left:1.0%;top:8.7%">2</span>
<span class="pin" style="left:1.1%;top:15.9%">3</span>
<span class="pin" style="left:1.0%;top:27.6%">4</span>
<span class="pin" style="left:1.0%;top:36.3%">5</span>
<span class="pin" style="left:70.9%;top:6.3%">6</span>
<span class="pin" style="left:79.2%;top:6.3%">7</span>
<span class="pin" style="left:89.1%;top:6.3%">8</span>
<span class="pin" style="left:96.2%;top:6.3%">9</span>
</div>

@tbl-m85に、R-01ナビゲーションをまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 画面の切り替え | タブ | ナビゲーション（R-01）と動作計画（R-02） | — |
| 2 | 接続の状態 | 表示 | rosbridgeのアドレスと、つながっているか。つながらないときは理由を出す | rosbridge |
| 3 | SLAM・ナビゲーション | タブ | 地図を作る（SLAM）か、作った地図で動く（ナビゲーション）かを選ぶ | — |
| 4 | 地図 | 選択 | 保存した地図。ないときは「SLAMで作る」ように出す | `/nav/…` のサービス |
| 5 | ナビゲーションを開始 | ボタン | 選んだ地図でAMCLとナビゲーションを始める | `/nav/…` のサービス |
| 6 | 位置の推定 | ボタン | 地図の上を押して、今の位置と向きを教える | `/initialpose` |
| 7 | Nav2のゴール | ボタン | 地図の上を押して、行き先を決める | Nav2 |
| 8 | ゴールを取り消す | ボタン | 行き先を取り消して止める | Nav2 |
| 9 | 3D | 切り替え | 地図の表示を3Dにする。ロボットのモデル、地図、コストマップ、レーザーなどを、層ごとに出す・隠す | — |

: R-01ナビゲーション {#tbl-m85}

「SLAM」タブには、「SLAMを開始」、地図の名前と「保存」があります。保存するとSLAMは止まり、ナビゲーションのタブでその地図を使えます。

### R-02動作計画

<div class="annot">
<img src="/images/design/screens/ros-plan.png" alt="smabo-ros の動作計画の画面。左に計画の操作、右に 3D の表示" width="1280" height="900" />
<span class="pin" style="left:1.0%;top:8.7%">1</span>
<span class="pin" style="left:1.0%;top:24.3%">2</span>
<span class="pin" style="left:1.0%;top:35.2%">3</span>
<span class="pin" style="left:1.0%;top:46.1%">4</span>
<span class="pin" style="left:4.1%;top:72.1%">5</span>
<span class="pin" style="left:8.8%;top:72.1%">6</span>
<span class="pin" style="left:15.4%;top:72.1%">7</span>
<span class="pin" style="left:22.0%;top:72.1%">8</span>
<span class="pin" style="left:1.0%;top:80.1%">9</span>
<span class="pin" style="left:7.0%;top:82.4%">10</span>
<span class="pin" style="left:17.0%;top:81.6%">11</span>
<span class="pin" style="left:1.6%;top:89.3%">12</span>
<span class="pin" style="left:31.6%;top:8.7%">13</span>
</div>

@tbl-g92に、R-02動作計画をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 接続の状態 | 表示 | rosbridgeのアドレスと、つながっているか。「接続」でつなぎ直す | rosbridge |
| 2 | 計画グループ | 選択 | 動かす関節のまとまり（SRDFのグループ） | MoveIt2 |
| 3 | 目標の姿勢 | ボタン | 名前の付いた姿勢（SRDF）を目標にする。3Dで手先を動かしても目標を決められる（位置だけのIK） | `/compute_ik` |
| 4 | 計画のパラメーター | 入力 | 速さ・加速度の倍率、計画の時間、試す回数 | MoveIt2 |
| 5 | 計画 | ボタン | 目標までの道すじを求める | `/plan_kinematic_path` |
| 6 | 実行 | ボタン | 求めた道すじで動かす | `/execute_trajectory` |
| 7 | 計画して実行 | ボタン | 5と6を続けて行う | `/plan_kinematic_path`・`/execute_trajectory` |
| 8 | 停止 | ボタン | 動きを止める | `/trajectory_execution_event` |
| 9 | 直接実行 | ボタン | 求めた道すじを、MoveItの実行を通さずに送る（アクションを使えないrosbridgeのため） | `/joint_trajectory` |
| 10 | 計画した経路を表示 | チェック | 求めた道すじを3Dに出すか | — |
| 11 | 目標を直接送る | ボタン | 計画せずに、目標の角度をそのまま送る（MoveItを通さない） | `/joint_trajectory` |
| 12 | 結果 | 表示 | 計画と実行の結果 | — |
| 13 | 3Dビュー | 表示 | 今の姿勢・目標・計画した道すじ | `/joint_states` など |

: R-02動作計画 {#tbl-g92}

## smabo-sim

シミュレーターだけにある画面です（ポートは `--view-port`、既定8090）。

### S-01 `/view`

MuJoCoで描いたロボットとワールドの3D表示です（`--engine mujoco` のときだけ）（@tbl-f95）。

| 部品 | 種類 | 操作したとき・中身 |
|---|---|---|
| 3Dの表示 | 表示 | ドラッグで回す、Shiftか右ドラッグで動かす、ホイールで寄る |
| モデル | ボタン | ロボットの構成（スマホだけ・ベース＋スマホ・ハンド・首振り・移動ロボット・エンコーダー付・ロボットアーム・ナビゲーション）を切り替える |
| ターゲットを揺らす | ボタン | 画像処理の的（顔・ArUco・QR・赤い球）を横に揺らす |
| ロボットを追う・視点リセット・真上・＋・− | ボタン | 視点を変える |
| LiDAR点 | 切り替え | LiDARの点を出す |
| スマホ画面 | リンク | S-02を開く |

: S-01 `/view` {#tbl-f95}

### S-02 `/phone`

<div class="annot">
<img src="/images/design/screens/sim-phone.png" alt="smabo-sim のスマホの画面。顔、前のカメラ、話しかける欄" width="1280" height="900" />
<span class="pin" style="left:0.9%;top:3.2%">1</span>
<span class="pin" style="left:0.9%;top:36.1%">2</span>
<span class="pin" style="left:0.9%;top:46.4%">3</span>
<span class="pin" style="left:88.9%;top:42.8%">4</span>
<span class="pin" style="left:95.2%;top:42.8%">5</span>
</div>

@tbl-c14に、S-02（`/phone`）の部品をまとめます。

| 番号 | 部品 | 種類 | 操作したとき・中身 | 使うもの |
|---|---|---|---|---|
| 1 | 顔 | 表示 | まねたスマホの顔（smabo-appのA-01にあたる） | `/robot_face/*` |
| 2 | 前のカメラ | 表示 | スマホの前のカメラの映像（`--engine mujoco` のときだけ） | — |
| 3 | 話しかける内容 | 入力 | スマホが聞き取った文字として送る | `/speech_to_text` |
| 4 | Send | ボタン | 3を送る | `POST /phone/speech` |
| 5 | Record | ボタン | PCのマイクで録音し、音声データとして送る（外部のプログラムが文字にする） | `/speech/audio` |

: S-02（`/phone`）の部品 {#tbl-c14}
