---
title: "LLM"
description: "smabo に話しかけた内容や文字を LLM に送り、返信を smabo が読み上げます。外部のプログラムのツールも追加できます。"
---

## ロードマップ

本ページは、以下ロードマップ「LLM」のガイドページです。

また、本ページは「[音声処理](/guides/audioproc/)」のガイドを実施している前提で話を進めます。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="llm"
       aria-label="smabo 製作ガイドのロードマップ図（LLM をハイライト）"></svg>
</div>

## 概要

本ページでは「LLM」との会話機能について解説します。

具体的には、以下の内容を実施します。
- smaboに話しかけた内容をLLMに送信し、返信をsmaboが読み上げ
- smabo-webから、文字でLLMに話しかける
![smabo-webのLLMタブで、文字で話しかけた画面](/images/web_llm_chat.png)
- 外部のプログラムのツールを、LLMから使えるようにする

## 必要パーツ

| 部品名 | 商品URL | 備考 |
| --- | --- | --- |
| スマートフォン | - | smabo-appをインストール済みのスマホ |

また、使用するLLMを1つ用意してください。

| LLM | 料金 | 必要なもの |
| --- | --- | --- |
| OpenAI、Gemini、Claudeなどの外部サービス | サービスの料金表を確認してください | APIキー |
| Ollama、LM StudioなどをPCで動かす | 無料 | スマホと同じWi-FiにつないだPC |

:::caution
有料サービスを使う場合、smaboに話しかけるたびに料金がかかります。使いすぎを防ぐため、サービス側で利用額の上限を設定しておくと安心です。
:::

## パーツの印刷

今回、印刷するパーツはありません。

## 組み立て手順

今回、組み立てはありません。

## 配線

今回、配線はありません。

## 完成形

今回、完成形の変更はありません。

## 動作手順

### 起動手順

「<a href="/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認">こちらの起動手順</a>」の内容を実行してください。

### LLMの設定

smabo-webの「設定（Config）」タブの「LLM（会話と MCP）」を開き、「LLM」の項目を入力して「保存」をクリックしてください。

| 項目 | 内容 |
| --- | --- |
| 種類 | Claudeを使う場合は「Claude (Messages API)」、それ以外は「OpenAI 互換」 |
| アドレス | 例: OpenAIは`https://api.openai.com/v1`、PCのOllamaは`http://<PCのアドレス>:11434/v1` |
| モデル | 使用するモデルの名前 |
| API キー | 外部サービスのAPIキー（Ollamaなどでは不要） |

![smabo-webのLLMの設定](/images/web_llm_settings.png)

保存後、「試す」をクリックして「OK（ツールも使えました）」と表示されれば、設定は完了です。

### LLMを使用する

以下のどちらかで、LLMをONにしてください。

- smabo-webの「LLM を使用する」をONにする
- smabo-appの顔の画面で「LLM」ボタンをONにする

![smabo-appの顔の画面の「LLM」ボタンと「話しかける」ボタン](/images/app_llm_button.png)

### 声で話しかける

smabo-appの「音声（Voice）」ボタンをONにして、「smabo」と話しかけるか、顔の画面の「話しかける」ボタンを押してください。

続けて話した内容がLLMに送信されます。「読み上げ（Speak）」をONにしている場合は、返信をsmaboが読み上げます。

:::note
ボタンが隠れているときは、画面をダブルタップすると表示されます。
:::

音声認識をする場所は、「設定（Config）」タブの「スマホ (smabo-app)」→「音声」で選べます。

| 場所 | 内容 |
| --- | --- |
| スマホ（無料） | スマホ内部で音声認識を実施します |
| 外部サービス | 話しかけた音声を外部サービスに送信し、音声認識した結果の文字列をLLMに渡します（有料サービスの場合、LLMがOFFでも、話しかけるたびに料金がかかります） |
| 機能拡張に送る | 話しかけた音声を`/speech/audio`に送り、`/speech/recognized`で返ってきた文字列（音声と同じidのもの）をLLMに渡します |

### 文字で話しかける

smabo-webの「LLM」タブで文章を入力し、「送信」をクリックしてください。声で話しかけた内容と返信も、ここに表示されます。

## ツールの追加（MCP）

LLMは「ツール」を使って、話す以外のこともできます。ツールとは、LLMが呼び出せる機能のことです。smaboには、はじめから以下のツールがあります。

| ツール | 内容 |
| --- | --- |
| `say` | 話す |
| `set_expression` | 表情を変える |
| `get_status` | smaboの状態（つながっている機器など）を読む |
| `look` | スマホのカメラで写真を撮り、LLMが見る |
| `get_detections` | 画像処理が見つけたもの（ARマーカー、QRコードなど）を読む（画像処理がONのとき） |
| `get_distances` | まわりの物までの距離を読む（LiDARか距離センサーを接続しているとき） |
| `get_posture` | スマホの傾きと、動かされているかを読む（IMUがONのとき） |
| `get_location` | スマホのGPSの位置を読む |
| `move`、`turn` | 走行する、その場で回る |
| `move_servo` | サーボを動かす |
| `move_arm` | ロボットアームの手先を、前後・左右・上下に動かす |
| `set_gripper` | グリッパーを開閉する |
| `stop` | 止まる |

### カメラを見せる、ロボットを動かす

`look`・`get_detections`・`get_location`と、ロボットを動かすツールは、はじめはOFFになっています。使う場合は、「設定（Config）」タブの「LLM・MCP に許可すること」でONにしてください。

| 項目 | 内容 |
| --- | --- |
| カメラを見る | 必要なときだけ、LLMが写真を撮ります。smabo-appのカメラがONの間だけ使えます。画像を読めるモデルが必要です |
| 位置を知る | LLMがGPSの位置を読みます。smabo-appのGPSがONの間だけ使えます |
| ロボットを動かす | 1回に1 mか1回転まで、ゆっくり動きます |

動いている間に「止まって」と話しかけるか、smabo-webからロボットを操作すると、止まります。

:::caution
- 小さなLLM（例：Ollamaの`qwen2.5:7b`）は、ツールを使わずに調べたような距離や場所を答えたり、違うツールを選んだりすることがあります。
- `move`は、LiDARか距離センサーを接続していれば、障害物の約10 cm手前で止まります。センサーの高さと向きにない物は見えません。センサーがなければ止まりません。距離センサーは自分で追加できます（[smabo-esp32のREADME](https://github.com/smabo-smartphone-robot/smabo-esp32#センサーを足す)）。
- `move`、`turn`、`move_arm`は障害物をよけません。床の上の広い場所で、ロボットが見える所で使ってください。
- 「止まって」は、音声認識が終わってから効きます。すぐに止めたいときは、電源を切ってください。
- 撮った写真と読んだ位置は、使用しているLLMのサービスに送信されます。
:::

### 外部のツールを追加する

smaboに接続した外部のプログラムは、任意のツールを追加できます。例えば、smabo-rosは、自律移動（Nav2）と動作計画（MoveIt2）が動いている間、以下のツールを追加します。

| ツール | 内容 |
| --- | --- |
| `where_am_i` | 地図の上の位置を読む |
| `remember_place` | 今いる場所に名前を付けて覚える |
| `go_to_place`、`go_to_position` | 覚えた場所、または地図の上の位置へ、障害物をよけて移動する |
| `move_arm_to_pose` | アームを、名前の付いた姿勢にする |

<div style="max-width:560px;margin-inline:auto">
  <svg viewBox="0 0 560 130" role="img" style="width:100%;height:auto" font-size="16" fill="currentColor"
       aria-label="smabo と外部のプログラムが接続されている間だけ、外部のツールが使える">
    <g fill="none" stroke="currentColor" stroke-width="1.5">
      <rect x="10" y="20" width="170" height="60" rx="8" />
      <rect x="380" y="20" width="170" height="60" rx="8" />
      <path d="M 190 50 H 370 M 200 44 L 190 50 L 200 56 M 360 44 L 370 50 L 360 56" />
    </g>
    <g text-anchor="middle">
      <text x="95" y="56">smabo</text>
      <text x="465" y="56">外部</text>
      <text x="280" y="38" font-size="13">接続</text>
      <text x="280" y="115" font-size="14">接続されている間だけ、外部のツールが使える</text>
    </g>
  </svg>
</div>

ツールの定義は、MCP（Model Context Protocol）のツールと同じ形です。追加の方法は[smabo-protocolのREADME](https://github.com/smabo-smartphone-robot/smabo-protocol)を参照してください。

:::note
外部のプログラムが追加した、ロボットを動かすツールも、「ロボットを動かす」がONの間だけ使えます。
:::

### 外部のLLMアプリからsmaboを使う

反対に、Claude CodeなどのMCPに対応したアプリから、smaboのツールを使うこともできます。接続先は「設定（Config）」タブの「MCP サーバー」に表示されます。

:::caution
同じWi-Fiにつないでいる人も、LLMを使ったり設定を変えたりできます。家のWi-Fiなど、信頼できるWi-Fiで使ってください。
:::

## 次回

次回は、以下ロードマップの

- [ベースパーツの作成](/guides/base/)

について解説します。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="baseparts"
       aria-label="smabo 製作ガイドのロードマップ図（次回：ベースパーツの作成 をハイライト）"></svg>
</div>
