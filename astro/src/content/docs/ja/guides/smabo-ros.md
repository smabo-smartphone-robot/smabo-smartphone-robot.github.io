---
title: "smabo-ros（セットアップ・概要）"
description: "必要な構成：smabo-app + smabo-mcu + smabo-ros"
---

## ロードマップ

本ページは、以下ロードマップ「smabo-ros」のガイドページです。

また、本ページは「[smabo-mcu](/ja/guides/smabo-mcu/)」のガイドを実施している前提で話を進めます。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="ros"
       aria-label="smabo 製作ガイドのロードマップ図（smabo-ros をハイライト）"></svg>
</div>

## 概要

本ページでは「smabo-ros」のセットアップ手順について解説します。

smabo-rosはsmaboの中で

- smaboのセンサ値や制御値をROS2通信として扱う

役割を担います。

ROS2通信を使うことで、以降のガイドで登場する「ナビゲーション」や「動作計画」で使用するライブラリ（Nav2やMoveIt2など）を利用することができます。

なお、smabo-rosはPCにてセットアップします。

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 520" role="img"
       data-flows='[{"from":"app","to":"ros","transport":"ws","lines":["センサ値"]},{"from":"app","to":"ros","transport":"webrtc","lines":["画像"]},{"from":"ros","to":"app","transport":"ws","lines":["制御値"]},{"from":"app","to":"mcu","transport":"ws","lines":["制御値"]},{"from":"mcu","to":"app","transport":"ws","lines":["センサ値"]}]' data-active="ros"
       aria-label="smabo システム構成図（smabo-ros は smabo-app のサーバーにつなぐ外部のプログラムの 1 つ）"></svg>
</div>

<br>

smabo-rosの中は、下図のようになっています。

<div class="sys-wrap" style="max-width:760px;margin-inline:auto">
  <svg class="sys-svg" viewBox="0 0 1200 540" role="img" data-variant="ros-detail"
       aria-label="smabo-ros の内部（smabo-app・smabo-mcu から来るデータを ROS 2 に変換し、ROS2 ノードと Nav2・MoveIt2 などの ROS 2 のツールが ROS 2 で通信する）"></svg>
</div>

## 必要パーツ

必要なパーツはありません。

## パーツの印刷

今回、新たに追加されるパーツはありません。

## 組み立て手順

今回、組み立てはありません。

## 配線

今回、配線はありません。

## 完成形

今回、完成形の変更はありません。

## 環境の構築

smabo-rosの環境構築手順を以下に示します。

### Dockerのインストール

smabo-rosはDockerで動かすため、PCにDockerをインストールしてください。

- Windows
  - WSLに[Docker Engine (ubuntu)](https://docs.docker.com/engine/install/ubuntu/) をインストールします。
  - インストールが完了したら、sudoなしでDockerを使えるようにします。
    - [参考：Dockerコマンドをsudoなしで実行する方法](https://qiita.com/DQNEO/items/da5df074c48b012152ee)
- Mac
  - [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/) をインストールします。
- Linux（Ubuntu など）
  - [Docker Engine](https://docs.docker.com/engine/install/)をインストールします。
    - 使用するLinuxディストリビューションに応じて、インストール手順が異なります。
  - インストールが完了したら、sudoなしでDockerを使えるようにします。
    - [参考：Dockerコマンドをsudoなしで実行する方法](https://qiita.com/DQNEO/items/da5df074c48b012152ee)

<br />


### smabo-rosのクローン

以下コマンドでsmabo-rosリポジトリをクローンします。

```bash
# ホームディレクトリへ移動
cd ~
```

```bash
# smabo-rosリポジトリのクローン
git clone https://github.com/smabo-smartphone-robot/smabo-ros
```

### Docker Imageのビルド

以下コマンドで、Docker Imageをビルドします。  
※ 初回はビルドに時間がかかります（数十分程度）。

```bash
cd ~/smabo-ros
```

```bash
docker compose build
```



<br>

エラーが出ずに完了すればOKです。

<br>

:::note[プログラムを更新したとき]
smabo-rosを更新したときは、もう一度`docker compose build`を実行してください。
:::

## 動作手順

以下手順で、動作の確認を行います。

### 起動手順

「<a href="/ja/guides/startup/" data-steps="smabo-appの起動,smabo-webを開く,smabo-app---smabo-webの接続確認,smabo-app---smabo-mcuの接続確認,smabo-rosの起動,smabo-rosの操作画面を開く,smabo-app---外部端末smabo-rosの接続確認">こちらの起動手順</a>」の内容を実行してください。

<br />

各種プログラムの起動、通信が確認できればOKです。

## 次回

次回は、以下ロードマップの

- [ナビゲーション](/ja/guides/nav/)
- [動作計画](/ja/guides/plan/)

について解説します。

<div class="rmap-wrap" style="max-width:520px;margin-inline:auto">
  <svg id="rmap-svg-next" class="rmap-svg" viewBox="220 -28 920 1290" role="img"
       data-guide-dir="/ja/guides/" data-design-dir="/ja/architecture/" data-active="nav,plan"
       aria-label="smabo 製作ガイドのロードマップ図（ナビゲーション・動作計画 をハイライト）"></svg>
</div>
