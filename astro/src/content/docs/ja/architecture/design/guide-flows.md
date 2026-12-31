---
title: "ガイドの流れ"
description: "製作ガイドの操作ごとに、裏で起きていることのシーケンス図です。"
---

<div class="points">

**要旨**

- 図は47個。ガイドと同じ3つのまとまりに分けた。
- 表のガイドの名前はガイドのページへ、「○ 個」は図へのリンク。

</div>

## 図の一覧

[製作ガイド](/ja/guides/smabo-app/)で紹介している処理ごとの流れです。ガイドの手順の順に並べています。

- 「サーバー」はsmabo-appの中で動くサーバー（`:9090`）、「smabo-app」は同じスマホの顔・センサー・画像処理の部分。
- smabo-mcuの中の動きは [マイコンの動き](/ja/architecture/design/mcu-flows/#図の見方) にある。

@tbl-d69に、図の一覧をまとめます。

| ガイド | シーケンス図 |
|---|---|
| [共通の起動手順](/ja/guides/startup/) | [4個](/ja/architecture/design/guide-flows-basic/#共通の起動手順): smabo-appの起動とsmabo-webの接続・smabo-appとマイコンの接続確認・smabo-webとマイコンの接続確認（Ping）・smabo-rosの起動と接続確認 |
| [smaboの顔](/ja/guides/smabo_face/) | [3個](/ja/architecture/design/guide-flows-basic/#smaboの顔): 顔のカスタマイズ・表情の変更・目をコントローラーで動かす |
| [スマホセンサー](/ja/guides/smabo_sensors/) | [2個](/ja/architecture/design/guide-flows-basic/#スマホセンサー): IMU・GPSの可視化・カメラの映像（プレビュー） |
| [音声処理](/ja/guides/audioproc/) | [4個](/ja/architecture/design/guide-flows-basic/#音声処理): 音声認識（スマホで認識する、既定）・音声認識（外部サービスで認識する）・音声認識（機能拡張で認識する）・音声発話 |
| [画像処理](/ja/guides/imgproc/) | [2個](/ja/architecture/design/guide-flows-basic/#画像処理): 画像認識・認識結果で目を動かす |
| [ベースパーツの作成](/ja/guides/base/) | なし（組み立てだけ） |
| [smabo-mcu](/ja/guides/smabo-mcu/) | [1個](/ja/architecture/design/guide-flows-transform/#smabo-mcu): 書き込みから接続まで |
| [ハンド](/ja/guides/hand/) | [3個](/ja/architecture/design/guide-flows-transform/#ハンド): サーボ設定・コントローラー制御・ランダム制御 |
| [首振り](/ja/guides/neck/) | [4個](/ja/architecture/design/guide-flows-transform/#首振り): サーボ設定・コントローラー制御・ランダム制御・画像処理による制御 |
| [移動ロボット](/ja/guides/mobile/) | [3個](/ja/architecture/design/guide-flows-transform/#移動ロボット): DCモーターの有効化・コントローラー制御・画像処理による制御 |
| [ロボットアーム](/ja/guides/arm/) | [2個](/ja/architecture/design/guide-flows-transform/#ロボットアーム): サーボ設定・コントローラー制御 |
| [エンコーダー付](/ja/guides/encmobile/) | [2個](/ja/architecture/design/guide-flows-transform/#エンコーダー付): エンコーダー走行の有効化・走行と自己位置の表示 |
| [smabo-ros](/ja/guides/smabo-ros/) | [1個](/ja/architecture/design/guide-flows-extension/#smabo-ros): 起動とデータの変換 |
| [ナビゲーション](/ja/guides/nav/) | [4個](/ja/architecture/design/guide-flows-extension/#ナビゲーション): エンコーダー走行とLiDARの有効化・Nav2の開始・地図作成（SLAM）・ナビゲーション |
| [動作計画](/ja/guides/plan/) | [4個](/ja/architecture/design/guide-flows-extension/#動作計画): サーボ設定・MoveItの開始・目標姿勢の指定と計画・実行 |
| [LLM](/ja/guides/llm/) | [8個](/ja/architecture/design/guide-flows-basic/#llm): LLMの設定と「試す」・声で話しかける・文字で話しかける（smabo-web）・文字で話しかける（機能拡張）・カメラを見せる・ロボットを動かす・外部のツールを追加する・外部のLLMアプリから使う（MCP） |

: 図の一覧 {#tbl-d69}

## ページ

ガイドの流れのページは、次のとおりです。

- [基礎（スマホだけ）](/ja/architecture/design/guide-flows-basic/)
- [変形（スマホ + マイコン）](/ja/architecture/design/guide-flows-transform/)
- [機能拡張（スマホ + マイコン + PC/SBC）](/ja/architecture/design/guide-flows-extension/)
