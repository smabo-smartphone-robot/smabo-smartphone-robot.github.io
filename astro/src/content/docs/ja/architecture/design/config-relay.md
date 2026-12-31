---
title: "設定の中継"
description: "ブラウザーがスマホのアドレスだけで、各機器の設定を読み書きできるしくみです。"
---

## 設定の中継

**ブラウザーが、スマホのアドレスだけを知っていれば済むようにするため**のしくみです。
マイコンのIPアドレスは、Wi-Fiにつなぎ直すと変わることがあります。中継があれば、変わっても何も設定し直さずに使えます（@tbl-j30）。

| 場面 | 中継がないとき | 中継があるとき（今の形） |
|---|---|---|
| 最初の準備 | ブラウザーごとに、マイコンのアドレスを調べて入れる | 要らない |
| マイコンのIPアドレスが変わった | **調べ直して、入れ直す** | **何もしなくてよい** |
| 別のPCやタブレットで開いた | その端末でも、マイコンのアドレスを入れる | スマホのアドレスを開くだけ |
| 設定を持つ機器が増えた | 機器の数だけ、アドレスを入れる | 名前で選べる |
| サーバー（smabo-app）が止まっている | マイコンに直接送れる | 使えない（直接送る形に切り替える） |

: 中継がないときとあるときの違い {#tbl-j30}

@fig-g40に、中継がないときに起きることを示します。

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-web
    participant srv asサーバー（smabo-app）
    participant esp as smabo-mcu

    Note over web,esp: 中継がないとき
    web-&gt;&gt;esp: 前のアドレスに設定を送る
    Note over esp: つなぎ直して&lt;br/&gt;新しいアドレスに変わる
    web--xesp: 前のアドレスに送っても届かない
    Note over web: 人がアドレスを&lt;br/&gt;調べて入れ直す
    web-&gt;&gt;esp: 新しいアドレスに設定を送る

    Note over web,esp: 中継があるとき
    web-&gt;&gt;srv: smabo-mcuあての設定
    srv-&gt;&gt;esp: 前のアドレスに渡す
    Note over esp: つなぎ直して&lt;br/&gt;新しいアドレスに変わる
    esp-&gt;&gt;srv: 自分からつなぎ、/helloで名乗る
    Note over srv: 新しいアドレスを覚える
    web-&gt;&gt;srv: smabo-mcuあての設定（同じ送り方）
    srv-&gt;&gt;esp: 新しいアドレスに渡す
</pre>

: 中継がないときに起きること {#fig-g40}

- 中継がなくても、`〇〇.local` のような名前（mDNS）で探せることがある。ただし、端末やネットワークによっては名前を引けないので、それだけには頼らない。
- 中継で済むのは、マイコンのアドレスが変わったとき。**スマホのアドレス**は、ブラウザーとマイコンの両方がつなぐ先なので、変わったら合わせ直す。`smabo-app.local` を使えば、名前を引ける環境では合わせ直さなくてよい。

サーバーが機器ごとに覚えるのは、次の3つです。設定の中身は知らず、機器の返事をそのまま返します（@tbl-j43）。

| 覚えること | 例 | わかる理由 |
|---|---|---|
| 名前 | `smabo-mcu` | `/hello` の `client` |
| アドレス | `192.0.2.10` | つないできた相手のアドレス |
| 設定の番号 | `80` | `/hello` の `http_port` |

: 機器について覚えること {#tbl-j43}

設定にトピックではなくRESTを使うのは、「保存できたか」「値が正しいか」の返事が、送るたびに要るからです。

smabo-webはマイコン・スマホの設定（config / mode）をサーバーの
`/devices/smabo-mcu/…`・`/devices/smabo-app/…` へ送ります。サーバーは、その名前の機器のREST API
（マイコン `:80`、スマホ `:8081`）へ転送します（`smabo_server` の `gateway.dart`）。転送先は、その機器が
サーバーにつないでいるWebSocketの相手のアドレスです（@tbl-c70）。

| 項目 | 内容 |
|---|---|
| 機器の場所 | 機器は、RESTの番号を `/hello` の `http_port` で知らせる。同じ名前が複数あれば、最後につないだもの |
| 変更の知らせ | 設定が変わると、機器は `/config`（マイコン、Wi-Fiを除く）・`/phone/config`（スマホ）を送る。smabo-webはそれを見てRESTで読み直す |
| 機器が未接続 | その名前の機器がサーバーにつながっていないときは `504 device_offline`。中継は5秒で打ち切る |
| 例外 | BluetoothのWi-Fi設定（Improv）は、smabo-webが機器へ直接送る |

: 中継の決まり {#tbl-c70}

各機器のREST APIは、LANの中で開いたページからなら、ブラウザーから直接呼ぶこともできます。

設定を変えるときの流れは@fig-k64のとおりです。

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-web
    participant srv as smabo-app（サーバー）
    participant dev as マイコン / スマホ（REST）

    dev-&gt;&gt;srv: /hello（名前とhttp_port）
    srv-&gt;&gt;web: /server/clients
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config（部分パッチ）
    srv-&gt;&gt;dev: POST /config（WebSocketの相手のアドレスへ転送）
    dev--&gt;&gt;srv: {"ok": true}
    srv--&gt;&gt;web: {"ok": true}
    dev-&gt;&gt;srv: /config・/phone/config（変更の知らせ）
    srv-&gt;&gt;web: 配信
    web-&gt;&gt;srv: GET /devices/smabo-mcu/configで読み直す
</pre>

: 設定を変えるときの流れ {#fig-k64}
