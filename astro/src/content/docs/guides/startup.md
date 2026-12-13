---
title: "起動手順"
description: "各コンポーネント（smabo-app / smabo-web / esp32 / smabo-ros）の起動・接続手順をまとめた共通ページです。各ガイドの「動作手順」から参照されます。"
---

**スマホ、PC、ESP32は全て「同一ネットワーク」に接続した状態で、以下手順を実行してください。**

## smabo-appの起動

スマホでsmabo-appを起動します。


## smabo-webを開く

PCなどのブラウザから、以下のアドレスにアクセスしてください。

```
http://smabo-app.local:9090/
```

### smabo-appから直接開く

smabo-webは、smabo-appの「smabo-webを開く」ボタンからも開くことが可能です。

![smabo-appの設定画面の「smabo-webを開く」ボタン](/images/app_open_web.png)

:::note
smabo-appは、バックグラウンド動作に対応していませんが、「smabo-webを開く」ボタン経由で開いた場合は、smabo-app上でsmabo-webを開くことになるため、通信状態は維持されます。
:::

## smabo-app <-> smabo-webの接続確認

smabo-webアクセス時に、右下に「smabo-app に接続中」と表示されればOKです。

![smabo-web右下の接続表示](/images/web_app_connected.png)

## smabo-app <-> esp32の接続確認

smabo-appの画面上部に「ESP32 接続中」と表示されればOKです。

![smabo-appの画面上部の「ESP32 接続中」表示](/images/app_esp32_connected.png)

## smabo-web <-> esp32の接続確認

「設定（Config）」タブの「ESP32 (smabo-esp32)」→「ESP32 の接続確認」で、「REST (web↔ESP32)」の右の「Ping」ボタンをクリックし、OKと表示されれば良いです。

![smabo-webからESP32へのREST疎通確認（OK表示）](/images/esp32_web_rest_ping.png)

## smabo-rosの起動

PCからsmabo-rosを起動します。

```bash
cd ~/smabo-ros
```

```bash
docker compose run --rm smabo-ros ros2 launch smabo_bringup bringup.launch.py hub_url:=ws://smabo-app.local:9090/
```

## smabo-app <-> 外部端末（smabo-ros）の接続確認

smabo-webの「接続の確認」を開き、「外部端末」に`smabo-ros-bridge`が表示されればOKです。

![smabo-webの「接続の確認」の「外部端末」に、smabo-ros-bridgeが表示された状態](/images/web_ext_connected.png)

## smabo-rosの操作画面を開く

smabo-rosの操作画面（ナビゲーション・動作計画）は、smabo-rosを起動したPCのブラウザで`http://localhost:9091/`を開きます。ほかの端末からは`http://<PCのアドレス>:9091/`を開きます。
