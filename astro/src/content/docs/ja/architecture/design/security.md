---
title: "セキュリティー"
description: "どんな攻撃を考え、どこまで防いでいるかの一覧です。"
---

<div class="points">

**要旨**

- 信頼できる人だけが使うWi-Fiの中で使う前提。認証と暗号化はない。
- ほかのサイトのページからの操作は、どの入口でも断る。
- 体を動かす・カメラ・位置は、許可するまでLLMにも使わせない。

</div>

<div class="tally">
<div class="st-ok"><b>10</b>対応済み</div>
<div class="st-part"><b>9</b>一部対応</div>
<div class="st-no"><b>8</b>未対応</div>
<div class="st-na"><b>7</b>対応不要</div>
</div>

## 前提と表の見方

smaboは、**信頼できる人だけが使う Wi-Fi** の中で動かす前提です。
守るのは、ロボットの操作（走行・サーボ）、カメラ・マイク・位置、Wi-Fiのパスワード、APIキーです。

攻撃の名前は、[OWASP の攻撃の一覧](https://owasp.org/www-community/attacks/)・[OWASP IoT](https://owasp.org/www-project-internet-of-things/)・[ROS 2 の脅威モデル](https://design.ros2.org/articles/ros2_threat_model.html) などで使われるものです。決まった名前がないものは、内容で書いています（@tbl-g18）。

| 状態 | 意味 |
|---|---|
| <span class="st st-ok">対応済み</span> | 防ぐ処理がある |
| <span class="st st-part">一部対応</span> | 防げない場合が残っている |
| <span class="st st-no">未対応</span> | 防ぐ処理がない。前提（信頼できるWi-Fi）で避ける |
| <span class="st st-na">対応不要</span> | 攻撃の対象になるものがsmaboにないか、smaboの外で守るもの |

: 前提と表の見方 {#tbl-g18}

## 信頼の境目

境目を越えるところで、何を確かめるかの図です（@fig-h38）。

![家のWi-Fiの中のsmabo-web・プログラムは認証なしで通し、サーバーとマイコンの間は暗号化しない。インターネットのほかのサイトのページは、OriginとHostを確かめて403で断る。LLMのサービスへはhttps（設定のアドレスによる）。APIキーはスマホのKeystore・Keychainで暗号化する](/images/design/trust-boundary.drawio.svg)

: 信頼の境目 {#fig-h38}

## WebとAPIへの攻撃

<div class="attacks">

@tbl-j9に、WebとAPIへの攻撃をまとめます。

| 攻撃 | 状態 | 内容 |
|---|---|---|
| [CSRF（クロスサイトリクエストフォージェリー）](/ja/architecture/design/security-flows/#csrf) | <span class="st st-ok">対応済み</span> | ほかのサイトのページからのREST・MCPは、`Origin` を確かめて403 |
| [CSWSH（クロスサイトWebSocketハイジャック）](/ja/architecture/design/security-flows/#cswsh) | <span class="st st-ok">対応済み</span> | サーバーとsmabo-rosのrosbridgeは、WebSocketでも `Origin` を確かめて403 |
| [DNSリバインディング](/ja/architecture/design/security-flows/#dnsリバインディング) | <span class="st st-ok">対応済み</span> | `Host` がIPアドレスかLANの中の名前でなければ403 |
| [パストラバーサル](/ja/architecture/design/security-flows/#パストラバーサル) | <span class="st st-ok">対応済み</span> | 画面のファイル・地図・ロボットのモデルは、決まったフォルダーの外を読み書きしない |
| [Zip Slip・Zip爆弾](/ja/architecture/design/security-flows/#zip-slipzip爆弾) | <span class="st st-ok">対応済み</span> | ロボットのパッケージのzipは、中のパス・ファイル数（2000まで）・展開後の大きさ（64 MBまで）を確かめる |
| [XXE（XML外部エンティティー参照）・Billion Laughs](/ja/architecture/design/security-flows/#xxebillion-laughs) | <span class="st st-ok">対応済み</span> | URDF・SRDFを読むXMLパーサー（expat）が拒否する |
| [OSコマンドインジェクション](/ja/architecture/design/security-flows/#osコマンドインジェクション) | <span class="st st-ok">対応済み</span> | 外のプログラムは、シェルを通さず引数の配列で起動する |
| [安全でないデシリアライゼーション](/ja/architecture/design/security-flows/#安全でないデシリアライゼーション) | <span class="st st-ok">対応済み</span> | 受け取るのはJSONと、`yaml.safe_load` で読むYAMLだけ |
| [XSS（クロスサイトスクリプティング）](/ja/architecture/design/security-flows/#xss) | <span class="st st-ok">対応済み</span> | smabo-webとsmabo-rosの画面はReactで文字として表示し、HTMLとして差し込まない |
| [クリックジャッキング](/ja/architecture/design/security-flows/#クリックジャッキング) | <span class="st st-part">一部対応</span> | サーバーが配る画面は `X-Frame-Options: SAMEORIGIN`。smabo-rosの画面（`:9091`）にはない |
| [SSRF（サーバーサイドリクエストフォージェリー）](/ja/architecture/design/security-flows/#ssrf) | <span class="st st-part">一部対応</span> | 設定の中継の行き先は、サーバーにつないでいる相手自身のアドレスだけ。LLMと音声認識のアドレスは、同じWi-Fiの機器が自由に変えられる |
| SQLインジェクション | <span class="st st-na">対応不要</span> | データベースを使っていない |
| ブルートフォース・パスワードリスト攻撃 | <span class="st st-na">対応不要</span> | ログインもパスワードもない（下の「不正アクセス」を参照） |
| セッションハイジャック・セッション固定 | <span class="st st-na">対応不要</span> | ログインの状態もCookieも持たない |

: WebとAPIへの攻撃 {#tbl-j9}

</div>

## ネットワークへの攻撃

<div class="attacks">

@tbl-m6に、ネットワークへの攻撃をまとめます。

| 攻撃 | 状態 | 内容 |
|---|---|---|
| [不正アクセス（認証なし）](/ja/architecture/design/security-flows/#不正アクセス) | <span class="st st-no">未対応</span> | 同じWi-Fiの機器は、どれでも操作・設定の変更・LLMの利用ができる |
| [なりすまし（スプーフィング）](/ja/architecture/design/security-flows/#なりすまし) | <span class="st st-no">未対応</span> | `/hello` の名前、`/joint_info` などの機器の情報、mDNSの名前は、本物かを確かめていない |
| [盗聴（スニッフィング）](/ja/architecture/design/security-flows/#盗聴) | <span class="st st-no">未対応</span> | `http`・`ws` で暗号化していない。画面で入力したAPIキーも、Wi-Fiの中をそのまま流れる。サーバーからクラウドのLLMへは、設定のアドレスが `https` なら暗号化される |
| [中間者攻撃（MITM）・リプレイ攻撃](/ja/architecture/design/security-flows/#中間者攻撃リプレイ攻撃) | <span class="st st-no">未対応</span> | 通信が途中で書き換えられたり、送り直されたりしたことを見分けられない |
| [DoS（サービス拒否）・DDoS](/ja/architecture/design/security-flows/#dosddos) | <span class="st st-no">未対応</span> | サーバーとマイコンに、接続数・大きさ・回数の上限がない。指令が途絶えたときは、ウォッチドッグが車輪を止める |
| [DDSへの割り込み（ROS 2）](/ja/architecture/design/security-flows/#ddsへの割り込み) | <span class="st st-no">未対応</span> | smabo-rosはSROS 2（DDSの認証と暗号化）を使っていない |
| インターネットからの直接の侵入 | <span class="st st-na">対応不要</span> | 外に公開しない。ルーターでポートを開けないこと |
| Wi-Fiへの攻撃（偽アクセスポイント・認証解除・電波妨害） | <span class="st st-na">対応不要</span> | ルーターとOSの側で守るもの。WPA2 / WPA3と、推測されにくいパスワードを使う |

: ネットワークへの攻撃 {#tbl-m6}

</div>

## LLMとMCPへの攻撃

<div class="attacks">

@tbl-d75に、LLMとMCPへの攻撃をまとめます。

| 攻撃 | 状態 | 内容 |
|---|---|---|
| [プロンプトインジェクション](/ja/architecture/design/security-flows/#プロンプトインジェクション) | <span class="st st-part">一部対応</span> | 体を動かす・カメラ・位置は、最初は許可しない。許可したあとは、カメラに写った文字などの指示にLLMが従うことを防ぎきれない |
| [過剰な権限（Excessive Agency）](/ja/architecture/design/security-flows/#過剰な権限) | <span class="st st-ok">対応済み</span> | 許可はツールの層で確かめる。LLMの指示でも、走行とサーボには上限が、走行には障害物の手前での停止が効く |
| [際限のない消費（Unbounded Consumption）](/ja/architecture/design/security-flows/#際限のない消費) | <span class="st st-part">一部対応</span> | 1回の発話でのツールの往復に上限（`max_steps`）がある。会話は1分に10回まで。1日などの合計の回数と、料金には上限がない |
| [ツールポイズニング](/ja/architecture/design/security-flows/#ツールポイズニング) | <span class="st st-no">未対応</span> | 同じWi-Fiの機器は、どれでもツールを登録できる。説明文はLLMにそのまま渡る |
| [APIキーの盗み出し](/ja/architecture/design/security-flows/#apiキーの盗み出し) | <span class="st st-part">一部対応</span> | 読み出しでは末尾4文字だけを返し、接続先を変えるとキーを消す。画面で入力するときの盗聴は防げない |
| 学習データの汚染・モデルの盗用 | <span class="st st-na">対応不要</span> | smaboはモデルの学習も配布もしない |

: LLMとMCPへの攻撃 {#tbl-d75}

</div>

## 端末と配布物への攻撃

<div class="attacks">

@tbl-g23に、端末と配布物への攻撃をまとめます。

| 攻撃 | 状態 | 内容 |
|---|---|---|
| [偽のアプリでの上書き](/ja/architecture/design/security-flows/#偽のアプリでの上書き) | <span class="st st-part">一部対応</span> | 配布用の鍵でAPKに署名できる。鍵がないときはデバッグ用の鍵で署名し、警告を出す |
| [サプライチェーン攻撃](/ja/architecture/design/security-flows/#サプライチェーン攻撃) | <span class="st st-part">一部対応</span> | 画面の依存は `package-lock.json` で固定し、`npm ci` で入れる。弱点の自動の検査はない |
| [悪意のあるロボットのパッケージ](/ja/architecture/design/security-flows/#悪意のあるロボットのパッケージ) | <span class="st st-part">一部対応</span> | zipの形とURDFを確かめる。xacroや設定の中身が安全かは見分けられないので、信頼できる人のものだけを使う |
| [Bluetoothからの設定の書き換え](/ja/architecture/design/security-flows/#bluetoothからの設定の書き換え) | <span class="st st-part">一部対応</span> | 受け付けるのは、起動時にWi-Fiにつながらない間だけ。その間は、近くの誰でも設定できる。`improv.enabled: false` で止められる |
| [物理的な攻撃（本体からの読み出し）](/ja/architecture/design/security-flows/#物理的な攻撃) | <span class="st st-no">未対応</span> | マイコンの `config.json` のWi-Fiのパスワードは暗号化していない。手放すときは消す |
| OTA（無線での更新）の乗っ取り | <span class="st st-na">対応不要</span> | マイコンにOTAの機能がない。書き込みはUSBだけ |

: 端末と配布物への攻撃 {#tbl-g23}

</div>

攻撃ごとの流れは、[攻撃ごとのシーケンス図](/ja/architecture/design/security-flows/)にあります。
