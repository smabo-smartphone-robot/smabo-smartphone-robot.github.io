---
title: "ガイドの流れ"
description: "製作ガイドの操作ごとに、裏で起きていることのシーケンス図です。"
---

<div class="points">

**要点**

- 図は 47 個。ガイドと同じ 3 つのまとまりに分けた。
- 表のガイドの名前はガイドのページへ、「○ 個」は図へのリンク。

</div>

## 図の一覧

[製作ガイド](/guides/smabo-app/)で紹介している処理ごとの流れです。ガイドの手順の順に並べています。

- 「サーバー」は smabo-app の中で動くサーバー（`:9090`）、「smabo-app」は同じスマホの顔・センサー・画像処理の部分です。
- 送信元 prefix（`/web`・`/app`・`/esp32`・`/ext`）は省き、外したあとのトピック名で書いています（[送信元 prefix 規約](/architecture/design/communication/#送信元-prefix)）。
- smabo-esp32 の中の動きは [ESP32 の動き](/architecture/design/esp32-flows/#図の見方) にあります。

| ガイド | シーケンス図 |
|---|---|
| [共通の起動手順](/guides/startup/) | [4 個](/architecture/design/guide-flows-basic/#共通の起動手順): smabo-app の起動と smabo-web の接続・smabo-app と ESP32 の接続確認・smabo-web と ESP32 の接続確認（Ping）・smabo-ros の起動と接続確認 |
| [smaboの顔](/guides/smabo_face/) | [3 個](/architecture/design/guide-flows-basic/#smaboの顔): 顔のカスタマイズ・表情の変更・目をコントローラーで動かす |
| [スマホセンサ](/guides/smabo_sensors/) | [2 個](/architecture/design/guide-flows-basic/#スマホセンサ): IMU・GPS の可視化・カメラの映像（プレビュー） |
| [音声処理](/guides/audioproc/) | [4 個](/architecture/design/guide-flows-basic/#音声処理): 音声認識（スマホで認識する、既定）・音声認識（外部サービスで認識する）・音声認識（機能拡張で認識する）・音声発話 |
| [画像処理](/guides/imgproc/) | [2 個](/architecture/design/guide-flows-basic/#画像処理): 画像認識・認識結果で目を動かす |
| [ベースパーツの作成](/guides/base/) | なし（組み立てだけ） |
| [smabo-esp32](/guides/smabo-esp32/) | [1 個](/architecture/design/guide-flows-transform/#smabo-esp32): 書き込みから接続まで |
| [ハンド](/guides/hand/) | [3 個](/architecture/design/guide-flows-transform/#ハンド): サーボ設定・コントローラー制御・ランダム制御 |
| [首振り](/guides/neck/) | [4 個](/architecture/design/guide-flows-transform/#首振り): サーボ設定・コントローラー制御・ランダム制御・画像処理による制御 |
| [移動ロボット](/guides/mobile/) | [3 個](/architecture/design/guide-flows-transform/#移動ロボット): DC モータの有効化・コントローラー制御・画像処理による制御 |
| [ロボットアーム](/guides/arm/) | [2 個](/architecture/design/guide-flows-transform/#ロボットアーム): サーボ設定・コントローラー制御 |
| [エンコーダ付](/guides/encmobile/) | [2 個](/architecture/design/guide-flows-transform/#エンコーダ付): エンコーダ走行の有効化・走行と自己位置の表示 |
| [smabo-ros](/guides/smabo-ros/) | [1 個](/architecture/design/guide-flows-extension/#smabo-ros): 起動とデータの変換 |
| [ナビゲーション](/guides/nav/) | [4 個](/architecture/design/guide-flows-extension/#ナビゲーション): エンコーダ走行と LiDAR の有効化・Nav2 の開始・地図作成（SLAM）・ナビゲーション |
| [動作計画](/guides/plan/) | [4 個](/architecture/design/guide-flows-extension/#動作計画): サーボ設定・MoveIt の開始・目標姿勢の指定と計画・実行 |
| [LLM](/guides/llm/) | [8 個](/architecture/design/guide-flows-basic/#llm): LLM の設定と「試す」・声で話しかける・文字で話しかける（smabo-web）・文字で話しかける（機能拡張）・カメラを見せる・ロボットを動かす・外部のツールを追加する・外部の LLM アプリから使う（MCP） |

## ページ

- [基礎（スマホだけ）](/architecture/design/guide-flows-basic/)
- [変形（スマホ + ESP32）](/architecture/design/guide-flows-transform/)
- [機能拡張（スマホ + ESP32 + PC/SBC）](/architecture/design/guide-flows-extension/)
