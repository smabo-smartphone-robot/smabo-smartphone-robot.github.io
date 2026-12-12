---
title: "画像処理"
description: "スマホのカメラ映像を smabo-app で画像認識（ARマーカー・色・顔・QR）し、認識結果をもとに smabo の目やサーボ、走行を制御します。"
---

## ロードマップ

本ページは、以下ロードマップ「画像処理」のガイドページです。

また、本ページは「[smabo-web](/guides/smabo-web/)」のガイドを実施している前提で話を進めます。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1150" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="imgproc"
       aria-label="smabo 製作ガイドのロードマップ図（画像処理 をハイライト）"></svg>
</div>

## 概要

本ページでは「画像処理機能」について解説します。

具体的には、以下の内容を実施します。
- カメラから取得した画像をもとに、対象物体を識別
  - 識別結果をsmabo-webで可視化
  - 識別結果をもとにsmaboの目を制御
<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/img_proc_smabo_web.mp4" type="video/mp4"></video>
<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/eye_control_img_proc.mp4" type="video/mp4"></video>

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"app","to":"web","transport":"webrtc","lines":["画像"]},{"from":"web","to":"app","transport":"ws","lines":["画像処理設定"]},{"from":"app","to":"web","transport":"ws","lines":["画像処理結果"]},{"from":"app","to":"esp32","transport":"ws","lines":["サーボ・速度指令"]}]'
       aria-label="smabo システム構成図（画像処理 をハイライト）"></svg>
</div>

## 必要パーツ

今回、必要なパーツはありません。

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

その後、smabo-webの「画像処理（Vision）」タブを開いてください。

### smabo-appの設定

smabo-appの画面下にある「カメラ（Camera）」ボタンをONにしてください。

![smabo-appの画面下の「カメラ」ボタン](/images/app_camera_button.png)

<br>

今回はスマホ内部で画像処理した結果を送信するため、smabo-webの「設定（Config）」タブの「スマホ (smabo-app)」→「カメラ」で
- 画像処理の結果 (/vision/\*)

をONにしてください（初期設定ではONになっています）。

![smabo-webの設定タブの「スマホ (smabo-app)」→「カメラ」→「送信するデータ」](/images/app_settings_vision_results.png)

:::note
「映像 (WebRTC)」をONにすると、映像を外部（PCなど）に送信して、そちらで画像処理することもできます。
:::

### 画像認識

smabo-webの「画像処理（Vision）」タブにて画像認識に関する設定が可能で、「検出（Detection）」の「有効（Enabled）」を有効化することで、画像認識機能を有効化できます。

![smabo-webのVisionタブで画像認識を有効化](/images/web_vision_detection.png)

<br>

画像認識はいくつかの種類が用意してあり、「モード（Mode）」を変更することで、以下の物体を認識可能です。
- ARマーカー
- 指定した色の物体
- 顔認識
- QRコード

![画像認識モードの選択（ARマーカー・色・顔・QRコード）](/images/web_vision_mode.png)

<br>

なお、Min sizeを設定することで
- 画像内で認識対象とする物体の最小サイズ（このサイズ以上の物体は認識対象とする）

を設定可能です（プレビューを有効化すると、右下に最小サイズの枠が表示されます）。

![画像認識の最小サイズ設定とプレビューの枠](/images/web_vision_min_size.png)
 
### 物体認識をもとに制御

「動作（Behaviors）」にて、認識結果をもとにした制御も可能です。

具体的には、
- 認識した中で、「一番大きい物体」の座標や画像サイズをもとに制御

します。

![認識した物体の座標をもとに制御するBehaviors設定](/images/web_vision_behaviors.png)

<br>

制御の種類としては、以下になります。
- 目の制御
  - 認識した物体を追従するようにsmaboの目が動作
- サーボの制御
  - 認識した物体に追従するようにサーボが動作
  - 左右方向、上下方向それぞれにサーボを設定可能
  - 詳細は「[首振り](/guides/neck/)」にて解説
- 二輪駆動ロボットの制御
  - 認識した物体を追従するようにロボットを制御
  - 物体のサイズが、target sizeに設定されたサイズを維持するように、ロボットが前進、後退
  - 詳細は、「[移動ロボット](/guides/mobile/)」にて解説

<br>

例えば、「目の制御」の場合、
- smabo-appの顔のモードを「追従（Follow）」に

![smabo-appの顔のモードを「追従（Follow）」に設定](/images/app_eye_follow_mode.png)

設定します。

この状態で、認識対象の物体をカメラの前に持ってくると、smaboの目が追従することが確認できます。

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/eye_control_img_proc.mp4" type="video/mp4"></video>

## 次回

次回は、以下ロードマップの

- [ベースパーツの作成](/guides/base/)

について解説します。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1150" role="img"
       data-guide-dir="/guides/" data-design-dir="/architecture/" data-active="baseparts"
       aria-label="smabo 製作ガイドのロードマップ図（次回：ベースパーツの作成 をハイライト）"></svg>
</div>
