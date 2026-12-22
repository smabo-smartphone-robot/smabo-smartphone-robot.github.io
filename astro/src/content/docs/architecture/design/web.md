---
title: "smabo-web"
description: "操作と設定の画面（ブラウザー）の、中の作りです。"
---

<div class="points">

**要旨**

- smabo-webはスマホから配られるので、アドレスを開くだけで使える。

</div>

ブラウザー上の制御UI（React / TypeScript）。タブはFace / Sensors / Drive / Servo / Vision /
LLM / Config / Logです。smabo-appが配るので、ブラウザーでスマホのアドレスを開くだけで使えます。

- **つなぎ方**: サーバーにWebSocketでつなぐ。ESP32・スマホのconfig / modeは、サーバーの `/devices/…` を通して各機器の **REST** へ送る。
- **設定の送り方**: ConfigタブのESP32のサーボ・走行・LiDARの値は、「保存」を押したときにまとめて送る。機能のオン・オフと、サーボの有効・無効はすぐに反映する。
- **関節**: Servoタブと画像処理の追従先は、ESP32の設定ではなく関節の一覧 `/joint_info` を使う。
- **LLM タブ**: 文字での会話と、声での会話の記録を扱う。
- **扱う範囲**: smabo本体（smabo-app・smabo-esp32）の画面で、ROSのことと、ほかのプログラムの画面は扱いません。
- **つながっているもの**:「接続」の「つながっているもの」に、サーバーが `/server/clients` で知らせる一覧（名前・バージョン・アドレス・つながった時刻・トピック）を出す。
- **Wi-Fi の設定**: Bluetooth（Web Bluetooth、Improv）でESP32にWi-Fiの設定を送ることもできる。

## コードの構成

@fig-k92に、smabo-webの3つの層を示します。

![smabo-webの中は3つの層。画面（作業場所・タブ・部品）が状態（store/ のuseServer・serverHandlers）を使う。通信（ws/server.tsのWebSocket、ws/esp32.tsほかのHTTP、rtc/webrtc.tsのカメラの映像）がサーバーに、ble/improv.tsがBluetoothでESP32につなぐ](/images/design/web_parts.drawio.svg)

: smabo-webの3つの層 {#fig-k92}

@tbl-e13に、層ごとの中身とファイルをまとめます。

| 層 | 中身 | ファイル（`src/` の下） |
|---|---|---|
| 画面 | 作業場所（枠を右か下に分ける・入れ替える・大きさを変える。4つまで。768 pxより狭いと縦に並べる）、8つのタブ、ジョイスティック・LiDARの図・走った跡などの部品 | `workspace/`・`tabs/`・`tabs/config/`・`components/` |
| 状態 | 接続の状態と、受け取った値（zustandの1つのストア）。届いたメッセージは `serverHandlers.ts` が受け、`convert.ts` が画面で使う形（四元数をロール・ピッチ・ヨーの度に、など）に直す | `store/` |
| 通信 | サーバーへのWebSocket（rosbridgeのあいさつ、3秒でつなぎ直す）、設定・LLM・音声認識・ツールの許可のREST、カメラの映像、BluetoothでのWi-Fiの設定 | `ws/`・`rtc/webrtc.ts`・`ble/improv.ts` |
| そのほか | リロード後も残す状態、テーマ、画面の言葉 | `hooks/`・`theme.ts`・`i18n/` |

: 層ごとの中身とファイル {#tbl-e13}

Configタブの区画（[W-07 設定](/architecture/design/screens/#w-07設定)）とファイルの対応は次のとおりです（@tbl-h78）。

| 区画 | ファイル（`src/tabs/config/` の下） |
|---|---|
| ESP32 | `ServoTable.tsx`・`RandomGroupSettings.tsx`（サーボ）、`EspDraft.tsx`・`espForm.ts`（「保存」で送る値と、保存できない理由） |
| ESP32の接続確認 | `Esp32CommCheck.tsx`。RESTは `GET /config`、WebSocketは `/ping` → `/pong` |
| BluetoothでのWi-Fiの設定 | `ImprovWifiSetup.tsx` |
| スマホ | `PhoneSettings.tsx`、`SpeechRecognition.tsx`（音声認識）、`ExpressionEditor.tsx`（表情。`GET /face/schema` からフォームを作る） |
| LLM | `LlmSettings.tsx`・`llmForm.ts`・`draft.tsx`（「保存」まで送らない入力） |
| LLM・MCPに許可すること | `ToolPermissions.tsx`（`/tools/config`） |

: Configタブの区画とファイル {#tbl-h78}

## 走行（Driveタブ）のキー操作

矢印キーを押している間だけ速度指令を送り、**キーを離したら**（またはウィンドウからフォーカスが外れたら）
すぐ停止（速度0）を送ります。短く押しただけで、ESP32のデッドマン（`dc.cmd_timeout`）まで進み続けることはありません。

## ジョイスティックの効き方

スティックの倒し具合s（−1〜1）を、次の式で速さの割合にします（`components/joystickCurve.ts`）。
中心のまわりの10 % は0にし、その外は2乗の曲線にします。小さく倒すとゆっくり進み、端まで倒すと上限の速さになります。

```text
|s| ≤ 0.1 のとき  0
それ以外         sign(s) × ((|s| − 0.1) / 0.9)²
```

たとえば30 % 倒すと上限の約5 %、50 % で約20 % です。キー（W/A/S/Dと矢印キー）は、押しているキーの向きにスティックを端まで倒したのと同じです。

## リロード後の状態保持

ページを読み込み直しても、利用者が選んだ状態はブラウザーの `localStorage` から戻します。
測定値・接続状態・実行中かどうかなどの「その場の状態」は保存しません（@fig-j16）。

![画面の入力・選択・開閉をusePersistentStateでlocalStorageに保存し、開いたときに型を確かめて戻す。壊れた値は既定値にする](/images/design/web_state.drawio.svg)

: 状態を残すしくみ {#fig-j16}

@tbl-c42に、保存するものとキーをまとめます。

| 保存するもの | キー |
|---|---|
| サーバー（smabo-app）・ESP32の接続先 | `smabo-server-host`・`smabo-esp32-host` |
| Driveの速度上限 | `smabo-ui:drive.*` |
| Faceの表情名・発話の履歴、Logのフィルター・送信欄、表情エディターの選択 | `smabo-ui:face.*`・`smabo-ui:log.*`・`smabo-ui:expr.*` |
| LLMの返事を読み上げるか | `smabo-ui:llm.*` |
| Configの各セクションの開閉 | `smabo-ui:details.*` |
| 言語・テーマ・タブの配置 | `smabo-web.lang`・`smabo-web.theme`・`smabo-web.workspace` |
| Sensors・Drive・Servo・Configのカードの並び、Servoの関節角 | `smabo-sensors-order`・`smabo-drive-order`・`smabo-arm-order`・`smabo-config-servos-order`・`smabo-arm-angles` |

: 保存するものとキー {#tbl-c42}
