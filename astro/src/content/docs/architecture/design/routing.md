---
title: "振り分けと操作権"
description: "サーバーが、届いたトピックを誰に配り、どの指令を通すかの決まりです。"
---

<div class="points">

**要旨**

- 誰に届くかは、受け取る側が申し込んで決める。サーバーは、申し込んだ全員に配る。
- 操縦できるブラウザーは1つだけ。停止は誰からでも通る。

</div>

## サーバーの振り分け

誰に届くかは、受け取る側が決めます。サーバーは、届いたトピックを、`subscribe` で申し込んだ全員に配ります。送り手自身には戻しません（`smabo_server` の `router.dart`）（@fig-j84）。

<pre class="mermaid">
flowchart TD
    p["トピックが届く"] --&gt; a{"サーバーだけが&lt;br/&gt;送るものか"}
    a -- "はい" --&gt; x["捨てる"]
    a -- "いいえ" --&gt; c{"操縦する画面からの&lt;br/&gt;走行・サーボの指令か"}
    c -- "はい" --&gt; o{"操作権があるか"}
    o -- "いいえ" --&gt; x
    o -- "はい" --&gt; d["申し込んだ全員に配る"]
    c -- "いいえ" --&gt; d
</pre>

: サーバーの振り分けの流れ {#fig-j84}

- `/cmd_vel` などの指令も同じように配るので、どのプログラムも、誰が送った指令でも読める（操作権で止められた指令は届かない）。
- smaboのプログラムが使うトピックは、[トピックとメッセージ](/architecture/design/topics/#一覧)にある。ほかのトピックも配る。

この形は、MQTTのブローカーが、申し込んだ相手に配るのと同じ考え方です。

次のものは、配るほかに、サーバーが自分でも使います（@tbl-c29）。

| トピック | サーバーがすること |
|---|---|
| `/hello` | 名前と版を `/server/clients` に載せ、プロトコル番号を確かめる |
| `/joint_info`・`/mobile_robot_info`・`/sensor_info` | 機器ごとの分を1つにまとめて配る |
| 機器の `/wheel_vels` | 積分して `/odom` を配る。機器が自分の `/odom` を送っていれば、作らない |
| 機器の `/joint_states`・`/odom`・`/scan`・`/range` | LLMのツールが、動いた量や障害物を知るために使う |
| `/speech/audio` | idを付けて、音声認識をするプログラムに渡す（[音声](/architecture/design/speech/)） |
| `/tools/list`・`/tools/result`・`/llm/prompt` | LLMとツールのために受け取る |

: トピックごとにサーバーがすること {#tbl-c29}

### ロボットの機器

サーバーは、`/joint_info`・`/mobile_robot_info`・`/sensor_info` のどれかを送った接続を、ロボットの機器として扱います（`robot.dart`）。マイコンも、自作のプログラムも同じです。

この3つは、機器が自分のことを知らせる「お知らせ」で、機器の**仕様書**にあたります。指令や測った値を通すかどうかには使いません。
サーバーや画面が、位置を計算したり、動かせる範囲を示したり、障害物の場所を求めたりするために使います（@fig-f37）。

![お知らせは許可証ではなく仕様書。/cmd_velで走る、/joint_trajectoryで動かす、/scan・/rangeの値を配ることは、届く前からできる。届くと、それぞれで次のことができるようになる。/mobile_robot_infoで位置の計算とLLMの走行、/joint_infoでアームタブのつまみとLLMの関節の操作、/sensor_infoで障害物の場所の正しい計算](/images/design/robot_parts.drawio.svg)

: お知らせでできるようになること {#fig-f37}

- 指令で実際に動くのは、機器の側でその機能がオンのとき。
- LLMが体を動かすには、smabo-webの設定の「ロボットを動かす」もオンにする。
- 3つの中身は、[関節と移動ロボットの共通の情報](/architecture/design/robot-info/#しくみ)にある。

- サーバーが計算に使う `/wheel_vels`・`/odom`・`/joint_states`・`/scan`・`/range` は、機器が送ったものだけ。
- ほかのプログラムが送ったときは、申し込んだ相手に配るだけ。
- 機器が切れると、その機器の情報は消える。

@fig-n9に、お知らせの有無による違いを示します。

![smabo-mcuは /mobile_robot_infoを送ったので、サーバーはその /wheel_velsから /odomを計算して配る。何も知らせていない自作のプログラムの /scanは、そのまま配るだけ](/images/design/robot_data.drawio.svg)

: お知らせの有無による違い {#fig-n9}

### 機器が複数あるとき

走行（`/cmd_vel`）とサーボ（`/joint_trajectory`）の指令は、つながっているすべての機器に届きます。機器は、自分に関係のない指令（持っていない関節など）を無視します。

## 自分で作ったプログラム

smaboのプログラムと同じアドレスにつなぎ、同じトピックを使えます。独自のトピックも通るので、自作のプログラムどうしでもやり取りできます。
作り方とテンプレートは、[外部のプログラムの作り方](/architecture/design/external-programs/)にあります。

どのプログラムにも、次の決まりがあります（@tbl-m90）。

| トピック | 決まり |
|---|---|
| `/server/info`・`/server/clients`・`/tools/call`・`/tools/cancel`・`/tools/status`・`/llm/response`・`/camera/snapshot` | サーバーだけが送る。ほかが送ると捨てる |
| `/hello`・`/tools/list`・`/tools/result`・`/llm/prompt`・`/camera/snapshot/result` | サーバーだけが受け取る。申し込んでも届かない |
| スマホの設定で「外部に送らない」と選んだもの（例: `/speech_to_text`） | controlの `join` を送った画面にだけ届く |

: 自分で作ったプログラム {#tbl-m90}

## 操作権（同時に操縦できるのは1つのブラウザーだけ）

複数のsmabo-web（タブ・人）が同時にロボットを見られます。ただし、走行（`/cmd_vel`）とアーム
（`/joint_trajectory`）を送れるのは、その時点で**操作権を持つ 1 つのブラウザー**だけです。
この決まりは `smabo_server` の `control.dart` にあります。2つのジョイスティックが互いの指令を打ち消し合うのを防ぎます。

- 対象は、controlの `join` を送った画面。smabo-webはつなぐたびに送る。
- 誰も操作権を持っていなければ、最初に走行かアームの指令を送ったブラウザーが、そのまま操作権を得る。
- 誰かが持っている間、ほかのブラウザーの指令は捨てられる。ほかのブラウザーには「（名前）が操作中です」と「操作を引き継ぐ」ボタン（`{"op":"control","action":"claim"}`）が出て、押すとすぐ操作権が移る。
- 停止（速度0の `/cmd_vel`）は誰からでも通る（操作権は取らない）。
- 操作権は `{"op":"control","action":"release"}`、タブを閉じる、接続が切れる、のいずれかで手放される。
- 操作権が移るとき（手放されたときも）、サーバーはロボットを止め（速度0の `/cmd_vel`）、`join` した全部の画面に今の持ち主を知らせる（`control` のnotice）。

操作権は、`join` した画面どうしの決まりです。画面と、`join` していないプログラムの間に、優先順位はありません。

同時に送ると、両方の指令が機器に届きます。ナビゲーション中は手動で動かさないなど、使う人が気をつけます。

LLMのツールは、人の操作で止まります。体を動かすツール（[LLM と MCP](/architecture/design/llm/#しくみ)）の実行中に、ブラウザーから走行かサーボの指令（停止を含む）が来ると、そのツールを止めます（@fig-g93）。

![空きのときに走行かアームの指令を送った画面が操縦中になる。ほかの画面が操作を引き継ぐか、手放すと、ロボットを止めてから移る。操縦中でない画面の指令は捨てるが、停止は通す](/images/design/control_right.drawio.svg)

: 操作権（同時に操縦できるのは1つのブラウザーだけ）{#fig-g93}

## 結果の返る指令

`/speech/say`（発話）と `/robot_face/expression`（表情）は、idを付けて送る指令です（protocol.jsonの `commands`）。

- 受け手（smabo-app）は、同じidで結果のトピックに `CommandResult`（`id`・`status`・`reason`）を返す。
- statusはROS 2のアクションに合わせて、accepted・succeeded・aborted・rejected。
- idのない指令は受け付けません。

@tbl-f89に、結果の返る指令をまとめます。

| 指令 | 送る項目 | 結果 | 結果の例 |
|---|---|---|---|
| `/speech/say` | `id`・`text` | `/speech/say/result` | accepted（話し始めた）→ succeeded（話し終えた）。別の発話で止まるとaborted（preempted）、TTSがオフならrejected（tts_off）、同じ文の繰り返しはrejected（repeated）、空ならrejected（empty） |
| `/robot_face/expression` | `id`・`name` | `/robot_face/expression/result` | succeeded。知らない名前はrejected（unknown_name）、空ならrejected（empty） |

: 結果の返る指令 {#tbl-f89}

結果は、申し込んだ全員に届きます。smabo-rosの `server_bridge` は、これをROS 2のアクション（`/smabo/say`・`/smabo/set_expression`）にします。
