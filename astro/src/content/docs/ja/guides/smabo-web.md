---
title: "smabo-web"
description: "設定変更・手動制御・センサ可視化を行うブラウザツール「smabo-web」を、smabo-appから開きます。"
---

## ロードマップ

本ページは、以下ロードマップ「smabo-web」のガイドページです。

また、本ページは「[smabo-app](/ja/guides/smabo-app/)」のガイドを実施している前提で話を進めます。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="web"
       aria-label="smabo 製作ガイドのロードマップ図（smabo-web をハイライト）"></svg>
</div>

## 概要

本ページでは「smabo-web」の使い方について解説します。

smabo-webはsmaboの中で

- smaboの設定の変更、手動操作、センサの可視化などの補助的ツール

の役割を担います。

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"web","to":"app","transport":"ws","lines":["制御値"]},{"from":"app","to":"web","transport":"ws","lines":["センサ値"]},{"from":"app","to":"web","transport":"webrtc","lines":["画像"]},{"from":"web","to":"mcu","transport":"rest","lines":["マイコンの設定変更"]}]' data-active="web"
       aria-label="smabo システム構成図（smabo-web をハイライト）"></svg>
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

## smabo-webのセットアップ

smabo-webは、smabo-appの内蔵Webサーバーが配信するので、別途インストールは不要です。

## 動作手順

### 起動手順

「<a href="/ja/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認">こちらの起動手順</a>」の内容を実行してください。

<br>

各種プログラムの起動、通信が確認できればOKです。

## 次回

次回は、以下ロードマップの

- [smaboの顔](/ja/guides/smabo_face/)
- [スマホのセンサー](/ja/guides/smabo_sensors/)
- [音声処理](/ja/guides/audioproc/)
- [画像処理](/ja/guides/imgproc/)
- [ベースパーツの作成](/ja/guides/base/)

について解説します。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="face,sensors,voice,imgproc,baseparts"
       aria-label="smabo 製作ガイドのロードマップ図（次回：顔・スマホセンサ・音声処理・画像処理・ベースパーツの作成 を順番にハイライト）"></svg>
</div>