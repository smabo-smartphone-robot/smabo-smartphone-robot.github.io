---
title: "技術選定"
description: "選んだ技術と、その理由の一覧です。"
---

<div class="points">

**要旨**

- サーバーはスマホの中に置き、Flutterに頼らないDartのパッケージで作る。
- コンポーネントの間は、rosbridge v2.0互換のWebSocket JSONでつなぐ。
- 理由がまだ決まっていないものは「未定」と書く。

</div>

選んだ技術と、その理由です。

- 理由がまだ決まっていないものは「未定」と書いている。
- 未定のものは、[理由の記録がないもの](/ja/architecture/design/decisions/#理由の記録がないもの)にも並べている。

@tbl-f22に、技術選定をまとめます。

| 決めたこと | 選んだもの | 理由 |
|---|---|---|
| サーバーの場所 | スマホの中（smabo-app） | PCがなくても、スマホとマイコンだけで動く（[設計の考え方](/ja/architecture/design/principles/)） |
| サーバーの作り | Flutterに依存しないDartのパッケージ（`smabo_server`） | スマホの中でも、PCの `dart run smabo_server` でも同じものが動く |
| コンポーネントの間の通信 | rosbridge v2.0互換のWebSocket JSON | ROS 2の型と名前をそのまま使え、smabo-rosはrosbridgeの形のまま話せる |
| 設定の読み書き | 各機器のREST API（HTTP） | 確実に届くことを考えて選んだが、強い理由ではなく見直し中（WebSocketにすることもある）。今は、設定を機器ごとに持ち、サーバーは中継するだけ |
| 映像 | WebRTC（スマホからブラウザーへ直接） | 映像だけはサーバーを通さない |
| スマホのアプリ | Flutter | AndroidとiOSを1つのコードで作る |
| 操作の画面 | ReactとTypeScript（Vite） | 未定。なお、smabo-appがzipを取り込んで配るので、ブラウザーでスマホのアドレスを開くだけで使える |
| マイコンのプログラム | MicroPython | 書き込んだあと、ビルドなしでその場で直せる。テストでは `machine` をまねて、PCのPythonで動かせる |
| ナビゲーションと動作計画 | ROS 2 JazzyのNav2・MoveIt2（Docker） | Jazzyは長期サポート版。DockerならMacやWindowsでも同じものが動く。smabo本体とは別の、外部のプログラムとして足せる |
| シミュレーター | Python（任意でMuJoCo） | 未定。なお、実機のマイコンと同じトピックとREST APIで、マイコンとスマホの代わりをする |
| トピックと型 | `protocol.json` を1つの元にし、各リポジトリーの写しを生成 | コンポーネントごとの食い違いをCIで見つけられる |
| データベース | 使わない | 設定は各機器のファイルとアプリの設定に保存する |

: 技術選定 {#tbl-f22}
