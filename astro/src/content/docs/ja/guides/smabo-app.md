---
title: "smabo-app"
description: "smaboの「顔」とセンサ、各コンポーネントをつなぐサーバーを担う smabo-app をスマホにインストールし、起動と接続を確認します。"
---

## ロードマップ

本ページは、以下ロードマップ「smabo-app」のガイドページです。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="app"
       aria-label="smabo 製作ガイドのロードマップ図（smabo-app をハイライト）"></svg>
</div>

## 概要

本ページでは「smabo-app」のセットアップ手順について解説します。

smabo-appはsmaboの中で

- smaboの顔
- smaboのセンサー（スマホのセンサーを使用）
- 各コンポーネントをつなぐサーバー

の役割を担います。


<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"app","to":"web","transport":"webrtc","lines":["画像"]},{"from":"app","to":"web","transport":"ws","lines":["スマホ\u200bセンサ値"]},{"from":"web","to":"app","transport":"ws","lines":["制御値"]},{"from":"app","to":"mcu","transport":"ws","lines":["制御値"]},{"from":"mcu","to":"app","transport":"ws","lines":["センサ値"]}]' data-active="app"
       aria-label="smabo システム構成図（smabo-app をハイライト）"></svg>
</div>

## 必要パーツ

本機能の実装に必要なパーツを以下に記載します。

| 部品名 | 商品URL | 備考 |
| --- | --- | --- |
| スマートフォン | - | お手持ちのスマートフォン |

## パーツの印刷

今回、印刷するパーツはありません。

## 組み立て手順

今回、組み立てはありません。

## 配線

今回、配線はありません。

## 完成形

今回、完成形の変更はありません。

## smabo-appのセットアップ

### smabo-appのインストール

スマホにsmabo-appをインストールします。

なお、ここではandroidの手順のみを記載します。

> iOSの場合、flutterのインストールなどが必要になり、少し手順が多くなるため、詳しくは[smabo-appのリポジトリ](https://github.com/smabo-smartphone-robot/smabo-app)のREADMEを確認してください。
>
> また、iOSの場合、アプリのインストールに、macOSのPCが必要です。

スマホから[smabo-appのReleaseページ](https://github.com/smabo-smartphone-robot/smabo-app/releases)にアクセスします。

いくつかあるバージョンの中で、一番最新バージョンのapkファイルをダウンロードしてください。

ダウンロードしたapkファイルを実行するとsmabo-appがインストールされます。

## 動作手順

### 起動手順

「<a href="/ja/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認">こちらの起動手順</a>」の内容を実行してください。

<br>

各種プログラムの起動、通信が確認できればOKです。

## 次回

次回は、以下ロードマップの

- [smabo-web](/ja/guides/smabo-web/)

について解説します。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="web"
       aria-label="smabo 製作ガイドのロードマップ図（次回：smabo-web をハイライト）"></svg>
</div>
