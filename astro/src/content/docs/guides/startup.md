---
title: "起動手順"
description: "各コンポーネント（smabo-app / smabo-web / esp32 / smabo-ros）の起動・接続手順をまとめた共通ページです。各ガイドの「動作手順」から参照されます。"
---

**スマホ、PC、ESP32は全て「同一ネットワーク」に接続した状態で、以下手順を実行してください。**

## smabo-appの起動

最初に、スマホでsmabo-appを起動します。

smabo-appは、smaboの各コンポーネントがつなぐサーバーも兼ねています。smabo-appを起動すると、サーバーも一緒に起動します。

## smabo-webを開く

smabo-webは、smabo-appが配っています。PCのブラウザから、以下のアドレスにアクセスしてください。

```
http://smabo-app.local:9090/
```

:::note[開けなかった場合]
smabo-appの設定画面の「接続」に、smabo-webのアドレス（スマホのIPアドレスを使ったもの）が表示されます。`smabo-app.local`で開けない場合は、こちらのアドレスを使ってください。
:::

## smabo-app <-> smabo-webの接続

smabo-webアクセス時に、右下に「smabo-app に接続中」と表示されればOKです。

![smabo-web右下の接続表示](/images/web_app_connected.png)

## smabo-app <-> esp32の接続

smabo-appの画面上部に「ESP32 接続中」と表示されればOKです。

smabo-webからも確認できます。smabo-webの「設定（Config）」タブにて、「WS (smabo-app↔ESP32)」の右側にある「Ping」ボタンをクリックし、OKと表示されれば良いです。

![smabo-webからESP32へのWebSocket疎通確認（OK表示）](/images/esp32_web_ws_ping.png)

:::note[接続できなかった場合]
上記手順で通信の疎通が失敗した場合は、`config.json`のWiFiの設定を確認してください。もし、間違っている箇所があった場合、修正した後esp32に再書き込みしてください。
:::

## smabo-web <-> esp32の接続

「設定（Config）」タブの「REST (web↔ESP32)」の右の「Ping」ボタンをクリックし、OKと表示されれば良いです。

![smabo-webからESP32へのREST疎通確認（OK表示）](/images/esp32_web_rest_ping.png)

## smabo-rosの起動

PCからsmabo-rosを起動します。`hub_url`には、smabo-appのサーバーのアドレスを指定します。

```bash
cd ~/smabo-ros
```

```bash
docker compose run --rm smabo-ros ros2 launch smabo_bringup bringup.launch.py hub_url:=ws://smabo-app.local:9090/
```

起動後、smabo-appの画面上部に「外部のプログラム接続中」と表示されればOKです。

## smabo-ros <-> smabo-webの接続

smabo-webの「ナビゲーション（Navigation）」タブ・「動作計画（Motion Plan）」タブは、smabo-rosに直接つなぎます。

1. タブ内の「ROS のホスト」に、smabo-rosを動かしているPCのアドレス（例：`192.168.1.10:9090`）を入力します。
2. 「ナビゲーション（Navigation）」タブの「SLAM を開始（Start SLAM）」「ナビゲーションを開始（Start Navigation）」や、「動作計画（Motion Plan）」タブの「Motion Plan を開始（Start Motion Plan）」を押すと、smabo-rosへ自動で接続します。

接続後、インジケーターが緑色になればOKです。

![smabo-webのNavigationタブで、smabo-rosに接続した後の緑色のインジケーター](/images/web_ros_connected.png)
