---
title: "セキュリティ"
description: "どんな攻撃を考え、どこまで防いでいるかの一覧です。"
---

<div class="points">

**要点**

- 信頼できる人だけが使う Wi-Fi の中で使う前提。認証と暗号化はない。
- ほかのサイトのページからの操作は、どの入口でも断る。
- 体を動かす・カメラ・位置は、許可するまで LLM にも使わせない。

</div>

<div class="tally">
<div class="st-ok"><b>10</b>対応済み</div>
<div class="st-part"><b>9</b>一部対応</div>
<div class="st-no"><b>8</b>未対応</div>
<div class="st-na"><b>7</b>対応不要</div>
</div>

## 前提と表の見方

smabo は、**信頼できる人だけが使う Wi-Fi** の中で動かす前提です。
守るのは、ロボットの操作（走行・サーボ）、カメラ・マイク・位置、Wi-Fi のパスワード、API キーです。

攻撃の名前は、[OWASP の攻撃の一覧](https://owasp.org/www-community/attacks/)・[OWASP IoT](https://owasp.org/www-project-internet-of-things/)・[ROS 2 の脅威モデル](https://design.ros2.org/articles/ros2_threat_model.html) などで使われるものです。決まった名前がないものは、内容で書いています。

| 状態 | 意味 |
|---|---|
| <span class="st st-ok">対応済み</span> | 防ぐ処理がある |
| <span class="st st-part">一部対応</span> | 防げない場合が残っている |
| <span class="st st-no">未対応</span> | 防ぐ処理がない。前提（信頼できる Wi-Fi）で避ける |
| <span class="st st-na">対応不要</span> | 攻撃の対象になるものが smabo にないか、smabo の外で守るもの |

## 信頼の境目

境目を越えるところで、何を確かめるかの図です。

<pre class="mermaid">
flowchart LR
    subgraph inet["インターネット"]
        evil["ほかのサイトのページ"]
        llm["LLM のサービス"]
    end
    subgraph lan["家の Wi-Fi（信頼する範囲）"]
        web["smabo-web のページ"]
        prog["プログラム・MCP のアプリ"]
        subgraph phone["スマホ"]
            srv{{"サーバー"}}
            key[("API キー&lt;br/&gt;Keystore・Keychain で暗号化")]
        end
        esp["ESP32"]
    end
    evil --&gt;|"Origin・Host を確かめて 403"| srv
    web --&gt;|"通す（認証なし）"| srv
    prog --&gt;|"通す（認証なし）"| srv
    srv --&gt;|"https（設定のアドレスによる）"| llm
    srv &lt;--&gt;|"暗号化なし"| esp
    key --- srv
</pre>

## Web と API への攻撃

<div class="attacks">

| 攻撃 | 状態 | 内容 |
|---|---|---|
| [CSRF（クロスサイトリクエストフォージェリ）](/architecture/design/security-flows/#csrf) | <span class="st st-ok">対応済み</span> | ほかのサイトのページからの REST・MCP は、`Origin` を確かめて 403 |
| [CSWSH（クロスサイト WebSocket ハイジャック）](/architecture/design/security-flows/#cswsh) | <span class="st st-ok">対応済み</span> | サーバーと smabo-ros の rosbridge は、WebSocket でも `Origin` を確かめて 403 |
| [DNS リバインディング](/architecture/design/security-flows/#dns-リバインディング) | <span class="st st-ok">対応済み</span> | `Host` が IP アドレスか LAN の中の名前でなければ 403 |
| [パストラバーサル](/architecture/design/security-flows/#パストラバーサル) | <span class="st st-ok">対応済み</span> | 画面のファイル・地図・ロボットのモデルは、決まったフォルダーの外を読み書きしない |
| [Zip Slip・Zip 爆弾](/architecture/design/security-flows/#zip-slipzip-爆弾) | <span class="st st-ok">対応済み</span> | ロボットのパッケージの zip は、中のパス・ファイル数（2000 まで）・展開後の大きさ（64 MB まで）を確かめる |
| [XXE（XML 外部エンティティ参照）・Billion Laughs](/architecture/design/security-flows/#xxebillion-laughs) | <span class="st st-ok">対応済み</span> | URDF・SRDF を読む XML パーサー（expat）が拒否する |
| [OS コマンドインジェクション](/architecture/design/security-flows/#os-コマンドインジェクション) | <span class="st st-ok">対応済み</span> | 外のプログラムは、シェルを通さず引数の配列で起動する |
| [安全でないデシリアライゼーション](/architecture/design/security-flows/#安全でないデシリアライゼーション) | <span class="st st-ok">対応済み</span> | 受け取るのは JSON と、`yaml.safe_load` で読む YAML だけ |
| [XSS（クロスサイトスクリプティング）](/architecture/design/security-flows/#xss) | <span class="st st-ok">対応済み</span> | smabo-web と smabo-ros の画面は React で文字として表示し、HTML として差し込まない |
| [クリックジャッキング](/architecture/design/security-flows/#クリックジャッキング) | <span class="st st-part">一部対応</span> | サーバーが配る画面は `X-Frame-Options: SAMEORIGIN`。smabo-ros の画面（`:9091`）にはない |
| [SSRF（サーバーサイドリクエストフォージェリ）](/architecture/design/security-flows/#ssrf) | <span class="st st-part">一部対応</span> | 設定の中継の行き先は、サーバーにつないでいる相手自身のアドレスだけ。LLM と音声認識のアドレスは、同じ Wi-Fi の機器が自由に変えられる |
| SQL インジェクション | <span class="st st-na">対応不要</span> | データベースを使っていない |
| ブルートフォース・パスワードリスト攻撃 | <span class="st st-na">対応不要</span> | ログインもパスワードもない（下の「不正アクセス」を参照） |
| セッションハイジャック・セッション固定 | <span class="st st-na">対応不要</span> | ログインの状態も Cookie も持たない |

</div>

## ネットワークへの攻撃

<div class="attacks">

| 攻撃 | 状態 | 内容 |
|---|---|---|
| [不正アクセス（認証なし）](/architecture/design/security-flows/#不正アクセス) | <span class="st st-no">未対応</span> | 同じ Wi-Fi の機器は、どれでも操作・設定の変更・LLM の利用ができる |
| [なりすまし（スプーフィング）](/architecture/design/security-flows/#なりすまし) | <span class="st st-no">未対応</span> | `/hello` の名前、`/joint_info` などの機器の情報、mDNS の名前は、本物かを確かめていない |
| [盗聴（スニッフィング）](/architecture/design/security-flows/#盗聴) | <span class="st st-no">未対応</span> | `http`・`ws` で暗号化していない。画面で入力した API キーも、Wi-Fi の中をそのまま流れる。サーバーからクラウドの LLM へは、設定のアドレスが `https` なら暗号化される |
| [中間者攻撃（MITM）・リプレイ攻撃](/architecture/design/security-flows/#中間者攻撃リプレイ攻撃) | <span class="st st-no">未対応</span> | 通信が途中で書き換えられたり、送り直されたりしたことを見分けられない |
| [DoS（サービス拒否）・DDoS](/architecture/design/security-flows/#dosddos) | <span class="st st-no">未対応</span> | サーバーと ESP32 に、接続数・大きさ・回数の上限がない。指令が途絶えたときは、ウォッチドッグが車輪を止める |
| [DDS への割り込み（ROS 2）](/architecture/design/security-flows/#dds-への割り込み) | <span class="st st-no">未対応</span> | smabo-ros は SROS 2（DDS の認証と暗号化）を使っていない |
| インターネットからの直接の侵入 | <span class="st st-na">対応不要</span> | 外に公開しない。ルーターでポートを開けないこと |
| Wi-Fi への攻撃（偽アクセスポイント・認証解除・電波妨害） | <span class="st st-na">対応不要</span> | ルーターと OS の側で守るもの。WPA2 / WPA3 と、推測されにくいパスワードを使う |

</div>

## LLM と MCP への攻撃

<div class="attacks">

| 攻撃 | 状態 | 内容 |
|---|---|---|
| [プロンプトインジェクション](/architecture/design/security-flows/#プロンプトインジェクション) | <span class="st st-part">一部対応</span> | 体を動かす・カメラ・位置は、最初は許可しない。許可したあとは、カメラに写った文字などの指示に LLM が従うことを防ぎきれない |
| [過剰な権限（Excessive Agency）](/architecture/design/security-flows/#過剰な権限) | <span class="st st-ok">対応済み</span> | 許可はツールの層で確かめる。LLM の指示でも、走行とサーボには上限が、走行には障害物の手前での停止が効く |
| [際限のない消費（Unbounded Consumption）](/architecture/design/security-flows/#際限のない消費) | <span class="st st-part">一部対応</span> | 1 回の発話でのツールの往復に上限（`max_steps`）がある。会話は 1 分に 10 回まで。1 日などの合計の回数と、料金には上限がない |
| [ツールポイズニング](/architecture/design/security-flows/#ツールポイズニング) | <span class="st st-no">未対応</span> | 同じ Wi-Fi の機器は、どれでもツールを登録できる。説明文は LLM にそのまま渡る |
| [API キーの盗み出し](/architecture/design/security-flows/#api-キーの盗み出し) | <span class="st st-part">一部対応</span> | 読み出しでは末尾 4 文字だけを返し、接続先を変えるとキーを消す。画面で入力するときの盗聴は防げない |
| 学習データの汚染・モデルの盗用 | <span class="st st-na">対応不要</span> | smabo はモデルの学習も配布もしない |

</div>

## 端末と配布物への攻撃

<div class="attacks">

| 攻撃 | 状態 | 内容 |
|---|---|---|
| [偽のアプリでの上書き](/architecture/design/security-flows/#偽のアプリでの上書き) | <span class="st st-part">一部対応</span> | 配布用の鍵で APK に署名できる。鍵がないときはデバッグ用の鍵で署名し、警告を出す |
| [サプライチェーン攻撃](/architecture/design/security-flows/#サプライチェーン攻撃) | <span class="st st-part">一部対応</span> | 画面の依存は `package-lock.json` で固定し、`npm ci` で入れる。弱点の自動の検査はない |
| [悪意のあるロボットのパッケージ](/architecture/design/security-flows/#悪意のあるロボットのパッケージ) | <span class="st st-part">一部対応</span> | zip の形と URDF を確かめる。xacro や設定の中身が安全かは見分けられないので、信頼できる人のものだけを使う |
| [Bluetooth からの設定の書き換え](/architecture/design/security-flows/#bluetooth-からの設定の書き換え) | <span class="st st-part">一部対応</span> | 受け付けるのは、起動時に Wi-Fi につながらない間だけ。その間は、近くの誰でも設定できる。`improv.enabled: false` で止められる |
| [物理的な攻撃（本体からの読み出し）](/architecture/design/security-flows/#物理的な攻撃) | <span class="st st-no">未対応</span> | ESP32 の `config.json` の Wi-Fi のパスワードは暗号化していない。手放すときは消す |
| OTA（無線での更新）の乗っ取り | <span class="st st-na">対応不要</span> | ESP32 に OTA の機能がない。書き込みは USB だけ |

</div>

攻撃ごとの流れは、[攻撃ごとのシーケンス図](/architecture/design/security-flows/)にあります。
