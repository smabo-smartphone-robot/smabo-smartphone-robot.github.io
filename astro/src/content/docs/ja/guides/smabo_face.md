---
title: "smaboの顔"
description: "スマホ画面に表示される smabo の顔をカスタマイズし、表情の変更やコントローラーでの視線操作を行います。"
---

## ロードマップ

本ページは、以下ロードマップ「smaboの顔」のガイドページです。

また、本ページは「smabo-web」のガイドを実施している前提で話を進めます。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="face"
       aria-label="smabo 製作ガイドのロードマップ図（smaboの顔 をハイライト）"></svg>
</div>

## 概要

本ページでは「smaboの顔機能」について解説します。

具体的には、以下の内容を実施します。

- smabo-webから、smaboの表情を変更
<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/eye-change.mp4" type="video/mp4"></video>

- smabo-webから、smaboの目をコントロール
<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/eye-control-manual.mp4" type="video/mp4"></video>

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"web","to":"app","transport":"ws","lines":["表情変更","目の制御"]}]'
       aria-label="smabo システム構成図（smaboの顔 をハイライト）"></svg>
</div>

## 必要パーツ

本機能の実装に必要なパーツを以下に記載します。

| 部品名 | 商品URL | 備考 |
| --- | --- | --- |
| スマートフォン | - | smabo-appをインストールしたスマートフォン |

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

「<a href="/ja/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認">こちらの起動手順</a>」の内容を実行してください。

その後、smabo-webの「顔」タブを開いてください。

### smaboの顔のカスタマイズ

smaboの顔は、「顔の設定」から設定を変更できます。

![smabo-appの「顔の設定」ボタン](/images/app-face-settings-button.png)

<br>

設定では「目の大きさ」「目の種類」「背景色の変更」などができます。

![smabo-appの顔の設定画面（目の種類・背景色など）](/images/app-face-settings.png)

### smaboの表情の変更

smabo-webの「顔」タブの「表情」で表情名を入力し「設定」をクリックすると、smaboの表情が変化します。

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/eye-change.mp4" type="video/mp4"></video>

### smaboの目をコントローラーで動かす

smaboの目はデフォルトでは、ランダムに動きますが、モードを「追従」に変更すると、外部からの通信により自由に動かすことができます。

![smabo-appの顔のモードを「追従」に設定](/images/app-eye-follow-mode.png)

<br>

例えば、smabo-webの「顔」タブの「視線の操作」でコントローラを操作すると、それに合わせて目が動くことが確認できます。

<video autoplay loop muted playsinline style="max-width:100%"><source src="/video/eye-control-manual.mp4" type="video/mp4"></video>

## 次回

次回は、以下ロードマップの

- [ベースパーツの作成](/ja/guides/base/)

について解説します。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="baseparts"
       aria-label="smabo 製作ガイドのロードマップ図（次回：ベースパーツの作成 をハイライト）"></svg>
</div>
