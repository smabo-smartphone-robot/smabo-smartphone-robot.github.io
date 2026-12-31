---
title: "外部のプログラムの作り方"
description: "smaboに自分のプログラムをつなぐ手順と、そのまま使えるテンプレートです。"
---

PCなどで動く自分のプログラムを、smaboのサーバーにつなぐ方法です。
smabo-appの設定とビルドのし直しは要りません。サーバーにつなぎ、使うトピックを申し込むだけです。

- **どの言語でもよい。** WebSocketとJSONが使えればつながる。このページの例はPython。
- **ROS 2 は要らない。** [smabo-ros](/ja/architecture/design/smabo-ros/) は、同じしくみでROS 2につなぐ実装例の1つ。

## つなぎ方を選ぶ

@tbl-m64に、つなぎ方を選ぶをまとめます。

| 作りたいもの | つなぐ先 | 見るところ |
|---|---|---|
| センサーの値を読む、ロボットを動かす | `ws://<スマホ>:9090` | [走らせる](#例1-走らせる) |
| LLMから使えるツールを足す | `ws://<スマホ>:9090` | [LLMのツールを足す](#例2-llmのツールを足す) |
| 音声認識を自分のものに替える | `ws://<スマホ>:9090` | [音声認識をする](#例3-音声認識をする) |
| 自分のプログラムどうしでやり取りする | `ws://<スマホ>:9090` | [独自のトピック](#独自のトピック) |
| マイコンの代わりに車輪や関節を動かす、距離センサーを足す | `ws://<スマホ>:9090` | [関節・走行・センサー](/ja/architecture/design/robot-info/) |
| MCPに対応したアプリから、ロボットのツールを使う | `http://<スマホ>:9090/mcp` | [LLMとMCP](/ja/architecture/design/llm/) |

: つなぎ方を選ぶ {#tbl-m64}

## つながるまでの流れ

@fig-m17に、つながるまでの流れを示します。

<pre class="mermaid">
sequenceDiagram
    participant p as自分のプログラム
    participant srv asサーバー（smabo-app）

    p-&gt;&gt;srv: ws://スマホ:9090に接続
    srv-&gt;&gt;p: /server/info（サーバーの番号と版）
    Note over p: 番号が違えば警告する
    p-&gt;&gt;srv: subscribe（受け取るトピックごとに1回）
    p-&gt;&gt;srv: /hello（名前・版・プロトコルの番号）
    loopつながっている間
        srv-&gt;&gt;p: 申し込んだトピック
        p-&gt;&gt;srv: publish（指令や結果）
    end
    Note over p,srv: 切れたら、少し待ってつなぎ直す
</pre>

: つながるまでの流れ {#fig-m17}

送り合うのは、1つにつき1行のJSONです。

```json
{"op": "subscribe", "topic": "/odom"}
{"op": "publish", "topic": "/speech/say", "msg": {"id": "1", "text": "こんにちは"}}
```

`/hello` を送ると、smabo-webの「接続」に名前と版が出ます。使えないトピックは、[自分で作ったプログラム](/ja/architecture/design/routing/#自分で作ったプログラム)を参照してください。

## テンプレート

このページのコードは、[smabo-extension-template](https://github.com/smabo-smartphone-robot/smabo-extension-template) にあります。「Use this template」から自分のリポジトリーを作り、`my_program.py` から書き始めます。

接続・申し込み・番号の確認・つなぎ直しは、`smabo_program.py` にまとめてあります。
動かすにはPython 3.11以上と、`websockets` が要ります。

```bash
pip install -r requirements.txt
```

```python
# smabo_program.py
"""smabo のサーバーにつなぐプログラムのひな形。"""
import asyncio
import json
import os
import traceback

import websockets

# 見つからないときは、環境変数 SMABO_SERVER を ws://<スマホの IP アドレス>:9090 にする
SERVER = os.environ.get("SMABO_SERVER", "ws://smabo-app.local:9090")
PROTOCOL = 8  # smabo-protocol の番号
RETRY_S = 3  # 切れたら、この秒数だけ待ってつなぎ直す


class Program:
    name = "my-program"  # smabo-web の「接続」に出る名前
    version = "0.1.0"
    subscribe = []       # 受け取るトピック

    async def on_message(self, topic, msg):
        """トピックが届くたびに呼ばれる。時間のかかる処理は asyncio.create_task で分ける。"""

    async def run(self):
        """つながるたびに 1 回呼ばれる。自分から送るものはここに書く。"""

    async def send(self, topic, msg):
        await self.ws.send(json.dumps({"op": "publish", "topic": topic, "msg": msg}))

    async def _run(self):
        try:
            await self.run()
        except Exception:
            traceback.print_exc()

    async def _receive(self):
        async for text in self.ws:
            frame = json.loads(text)
            if frame.get("op") != "publish":
                continue
            topic, msg = frame["topic"], frame["msg"]
            if topic == "/server/info" and msg["protocol"] != PROTOCOL:
                print(f"プロトコルの番号が違います: サーバー {msg['protocol']}、自分 {PROTOCOL}")
            if topic in self.subscribe:
                await self.on_message(topic, msg)

    async def _connected(self):
        for topic in {*self.subscribe, "/server/info"}:
            await self.ws.send(json.dumps({"op": "subscribe", "topic": topic}))
        await self.send("/hello", {"client": self.name, "version": self.version, "protocol": PROTOCOL})
        print("つながりました")
        run = asyncio.create_task(self._run())
        try:
            await self._receive()  # 切れるまで続く
        finally:
            run.cancel()
            await asyncio.gather(run, return_exceptions=True)

    async def main(self, server=SERVER):
        while True:
            try:
                async with websockets.connect(server, max_size=2**24) as self.ws:
                    await self._connected()
            except (OSError, websockets.WebSocketException) as e:
                print("つながりません:", e)
            await asyncio.sleep(RETRY_S)
```

自分のプログラムで書くのは、次の4つです（@tbl-n14）。

| 書くもの | 内容 |
|---|---|
| `name`・`version` | smabo-webの「接続」に出る名前と版 |
| `subscribe` | 受け取るトピック（[トピックとメッセージ](/ja/architecture/design/topics/#一覧)） |
| `on_message` | 届いたときにすること |
| `run` | 自分から送ること。**つなぎ直すたびに、もう一度呼ばれる** |

: テンプレート {#tbl-n14}

### 例1: 走らせる

`/odom` で位置を見ながら30 cm進んで止まります。

```python
# go_forward.py
import asyncio
import math

from smabo_program import Program


class GoForward(Program):
    name = "go-forward"
    subscribe = ["/odom"]
    position = None
    started = False

    async def on_message(self, topic, msg):
        p = msg["pose"]["pose"]["position"]
        self.position = (p["x"], p["y"])

    async def drive(self, speed):
        await self.send("/cmd_vel", {"linear": {"x": speed}, "angular": {"z": 0.0}})

    async def run(self):
        if self.started:  # つなぎ直したときに、もう一度走らせない
            return
        while self.position is None:  # 最初の位置を待つ
            await asyncio.sleep(0.1)
        self.started = True
        start = self.position
        try:
            while math.dist(start, self.position) < 0.3:
                await self.drive(0.1)  # 送り続ける。途切れると、ロボットが自分で止まる
                await asyncio.sleep(0.1)
            print("着きました")
        finally:
            await self.drive(0.0)  # 途中で終わるときも止める


if __name__ == "__main__":
    asyncio.run(GoForward().main())
```

- `/cmd_vel` は送り続ける。途切れると、マイコンが[`dc.cmd_timeout`](/ja/architecture/design/mcu-config/)で車輪を止める。
- 終わるときと、途中で止めるときは、速度0を送る。
- 障害物では止まらない。止めたいときは、`/scan` か `/range` も受け取って自分で判断する。

### 例2: LLMのツールを足す

smaboに「居間は暑い」と聞くと、LLMがこのツールを呼べます。MCPサーバーにも同じツールが出ます。

```python
# temperature_tool.py
import asyncio
import json

from smabo_program import Program

TOOLS = [{
    "name": "get_room_temperature",
    "description": "部屋の温度を調べる。暑いか寒いかを聞かれたときに使う。",
    "input_schema": json.dumps({"type": "object", "properties": {"room": {"type": "string"}}, "required": ["room"]}),
    "moves": False,  # 体を動かすツールは True。省くと True になる
}]


class TemperatureTool(Program):
    name = "temperature"
    subscribe = ["/tools/status", "/tools/call", "/tools/cancel"]

    async def run(self):
        self.calls = {}
        await self.send("/tools/list", {"id": "1", "tools": TOOLS})

    async def on_message(self, topic, msg):
        if topic == "/tools/status":
            print("受け付け:", msg["accepted"], "断られた:", msg["rejected"])
        elif topic == "/tools/call":
            self.calls[msg["id"]] = asyncio.create_task(self.answer(msg))
        elif msg["id"] in self.calls:  # /tools/cancel
            self.calls[msg["id"]].cancel()

    async def answer(self, call):
        try:
            args = json.loads(call["args"])
            text = f"{args['room']}は 24.5 度です"  # ここで、本物のセンサーなどを読む
            result = {"status": "succeeded", "content": text}
        except Exception as e:
            result = {"status": "aborted", "reason": str(e)}
        finally:
            self.calls.pop(call["id"], None)
        await self.send("/tools/result", {"id": call["id"], **result})


if __name__ == "__main__":
    asyncio.run(TemperatureTool().main())
```

- つなぐたびに `/tools/list` を送る。切れると、サーバーはそのプログラムのツールを消す。
- `/tools/call` には、同じ `id` で `/tools/result` を返す。待つのは、既定で30秒（ツールの `timeout_s` で変えられる）。
- 引数がツールの `input_schema` に合うかは、サーバーが先に確かめる。
- 体を動かすツールは `"moves": True` にする。「ロボットを動かす」を許可したときだけ使える。`/tools/cancel` が届いたら、動きをすぐに止める。

流れの図は、[外部のプログラムのツール](/ja/architecture/design/llm/#外部のプログラムのツール)にあります。

### 例3: 音声認識をする

スマホの録音を受け取り、文字にして返します。smabo-webの「設定」タブで、音声認識をする場所を「機能拡張に送る」にして使います。

```python
# speech_to_text.py
import asyncio
import base64

from smabo_program import Program


def recognize(wav: bytes) -> str:
    """WAV を文字にする。ここで、好きな音声認識を呼ぶ。"""
    return f"{len(wav)} バイトの音声"


class SpeechToText(Program):
    name = "speech-to-text"
    subscribe = ["/speech/audio"]

    async def on_message(self, topic, msg):
        if msg.get("id"):  # id がないものは、認識の依頼ではない
            asyncio.create_task(self.answer(msg))

    async def answer(self, msg):
        try:
            text = await asyncio.to_thread(recognize, base64.b64decode(msg["data"]))
            result = {"text": text}
        except Exception as e:
            result = {"text": "", "error": str(e)}
        await self.send("/speech_to_text", {"id": msg["id"], **result})


if __name__ == "__main__":
    asyncio.run(SpeechToText().main())
```

- `/speech/audio` には、`id` と `data`（16 kHz・モノラルのWAVをbase64にしたもの）が入る。
- 同じ `id` で `/speech_to_text` を返す。60秒以内の1回だけが使われる。
- 失敗したら `text` を空にし、`error` に理由を入れる。

### 独自のトピック

smaboにないトピックを、自分で決めて使えます。登録は要らず、申し込んだプログラムに届きます。
名前は、[トピックとメッセージ](/ja/architecture/design/topics/#一覧)にあるものと重ならないようにします。

```python
await self.send("/my_robot/battery", {"percent": 80})   # 送る側
subscribe = ["/my_robot/battery"]                        # 受け取る側
```

- 名前の前に自分の名前（`/my_robot/…`）を付けると、ほかのプログラムと重ならない。
- マイコンに足したセンサーが送る独自のトピックも、同じように受け取れる。
- smabo-webとsmabo-appは、独自のトピックを受け取らない。

## smabo側の変更が要るとき

@tbl-j13に、smabo側の変更が要るときをまとめます。

| やりたいこと | smabo側の変更 |
|---|---|
| 新しいプログラムをつなぐ、今あるトピックを使う、独自のトピックを送り合う | 要らない |
| LLMのツールを足す | 要らない |
| マイコンに足したセンサーの値を、外部のプログラムで受け取る | smabo-mcuだけ |
| 独自のトピックを、smabo-webの画面に出す・smabo-appで使う | smabo-protocolにトピックを足し、smabo-web・smabo-appを直してビルドし直す |

: smabo側の変更が要るとき {#tbl-j13}

## 守ること

外部のプログラムは、次のことを守ります。

- **名前とトピックの決まりに合わせる。** smaboのプログラムの名前（`smabo-mcu` など）は、その代わりになるもの以外では使わない。くわしくは[決まっていることと、自由なこと](/ja/architecture/design/connect/#決まっていることと自由なこと)。
- **指令に優先順位はない。** 人の操作やほかのプログラムと同時に `/cmd_vel`・`/joint_trajectory` を送ると、両方が機器に届く。同時に動かさない。
- **切れたときのことを決めておく。** つなぎ直したあとに、同じ動きをもう一度始めない（例1の `started`）。
- **受け取る処理を止めない。** 時間のかかる処理は別のタスクに分ける。分けないと、取り消しや停止の知らせに気づけない。
- **同じ Wi-Fi の中で使う。** 認証はない（[セキュリティー](/ja/architecture/design/security/)）。
- **人が操縦する画面を作るときは、`{"op":"control","action":"join"}` を送る。** 送らないと操作権の対象にならず、ほかのブラウザーと同時に操縦できてしまう。
- ブラウザーのページからつなぐときは、LANの中で開いたページだけが使える。

## 実機がないとき

PCでサーバーとシミュレーターを動かすと、スマホとマイコンなしで試せます。環境変数 `SMABO_SERVER` を `ws://localhost:9090` にして、テンプレートのプログラムを動かします。
起動のしかたは、[smabo-sim の README](https://github.com/smabo-smartphone-robot/smabo-sim) を参照してください。

## うまくいかないとき

@tbl-m98に、うまくいかないときをまとめます。

| 起きること | 見るところ |
|---|---|
| つながらない | スマホと同じWi-Fiか。環境変数 `SMABO_SERVER` を `ws://<スマホの IP アドレス>:9090` にして試す |
| 403で断られる | LANの外で開いたWebページからつないでいないか |
| トピックが届かない | `subscribe` に入れたか。相手が送っているか（smabo-webの「接続」に、送ったトピックが出る） |
| 送っても動かない | smabo-webの設定で、走行やサーボの機能がオンか |
| ツールが断られる | `/tools/status` の `rejected` に理由が出る（`invalid`: 書き方の誤り、`duplicate`: 同じ名前がある） |

: うまくいかないとき {#tbl-m98}
