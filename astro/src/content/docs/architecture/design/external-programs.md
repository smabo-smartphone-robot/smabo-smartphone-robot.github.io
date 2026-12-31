---
title: "Writing external programs"
description: "How to connect your own program to smabo, and a template you can use as it is."
---

This is how to connect your own program, running on a PC or elsewhere, to smabo's server.
There is no need to change smabo-app's settings or rebuild it. Just connect to the server and subscribe to the topics you use.

- **Any language will do.** Anything that can use WebSocket and JSON can connect. The examples on this page are in Python.
- **ROS 2 is not needed.** [smabo-ros](/architecture/design/smabo-ros/) is one example implementation that connects to ROS 2 by the same mechanism.

## Choosing how to connect

@tbl-m64 helps choose how to connect.

| What you want to make | Connect to | Where to look |
|---|---|---|
| Read sensor values, move the robot | `ws://<phone>:9090` | [Driving](#example-1-driving) |
| Add tools the LLM can use | `ws://<phone>:9090` | [Adding an LLM tool](#example-2-adding-an-llm-tool) |
| Replace speech recognition with your own | `ws://<phone>:9090` | [Doing speech recognition](#example-3-doing-speech-recognition) |
| Exchange data between your own programs | `ws://<phone>:9090` | [Topics of your own](#topics-of-your-own) |
| Move wheels or joints in place of the microcontroller, add range sensors | `ws://<phone>:9090` | [Joints, driving and sensors](/architecture/design/robot-info/) |
| Use the robot's tools from an app that supports MCP | `http://<phone>:9090/mcp` | [LLM and MCP](/architecture/design/llm/) |

: Choosing how to connect {#tbl-m64}

## Flow until connected

@fig-m17 shows the flow until connected.

<pre class="mermaid">
sequenceDiagram
    participant p as Your program
    participant srv as Server (smabo-app)

    p-&gt;&gt;srv: Connect to ws://phone:9090
    srv-&gt;&gt;p: /server/info (the server's number and version)
    Note over p: Warn if the number differs
    p-&gt;&gt;srv: subscribe (once per topic to receive)
    p-&gt;&gt;srv: /hello (name, version, protocol number)
    loop While connected
        srv-&gt;&gt;p: Subscribed topics
        p-&gt;&gt;srv: publish (commands and results)
    end
    Note over p,srv: If dropped, wait a little and reconnect
</pre>

: Flow until connected {#fig-m17}

Each message is one line of JSON.

```json
{"op": "subscribe", "topic": "/odom"}
{"op": "publish", "topic": "/speech/say", "msg": {"id": "1", "text": "Hello"}}
```

Sending `/hello` shows the name and version under "Connection" in smabo-web. For topics that cannot be used, see [Your own programs](/architecture/design/routing/#your-own-programs).

## Template

The code on this page is in [smabo-extension-template](https://github.com/smabo-smartphone-robot/smabo-extension-template). Make your own repository with "Use this template" and start writing in `my_program.py`.

Connecting, subscribing, checking the number and reconnecting are gathered in `smabo_program.py`.
Running it needs Python 3.11 or later and `websockets`.
The code below has its comments and messages translated into English; the files in the template are in Japanese.

```bash
pip install -r requirements.txt
```

```python
# smabo_program.py
"""A starting point for a program that connects to smabo's server."""
import asyncio
import json
import os
import traceback

import websockets

# If it cannot be found, set the environment variable SMABO_SERVER to ws://<phone's IP address>:9090
SERVER = os.environ.get("SMABO_SERVER", "ws://smabo-app.local:9090")
PROTOCOL = 8  # smabo-protocol's number
RETRY_S = 3  # when dropped, wait this many seconds and reconnect


class Program:
    name = "my-program"  # the name shown under "Connection" in smabo-web
    version = "0.1.0"
    subscribe = []       # topics to receive

    async def on_message(self, topic, msg):
        """Called each time a topic arrives. Split slow work off with asyncio.create_task."""

    async def run(self):
        """Called once each time it connects. Write what you send yourself here."""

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
                print(f"Protocol number differs: server {msg['protocol']}, mine {PROTOCOL}")
            if topic in self.subscribe:
                await self.on_message(topic, msg)

    async def _connected(self):
        for topic in {*self.subscribe, "/server/info"}:
            await self.ws.send(json.dumps({"op": "subscribe", "topic": topic}))
        await self.send("/hello", {"client": self.name, "version": self.version, "protocol": PROTOCOL})
        print("Connected")
        run = asyncio.create_task(self._run())
        try:
            await self._receive()  # continues until dropped
        finally:
            run.cancel()
            await asyncio.gather(run, return_exceptions=True)

    async def main(self, server=SERVER):
        while True:
            try:
                async with websockets.connect(server, max_size=2**24) as self.ws:
                    await self._connected()
            except (OSError, websockets.WebSocketException) as e:
                print("Cannot connect:", e)
            await asyncio.sleep(RETRY_S)
```

In your own program you write four things (@tbl-n14).

| What to write | Description |
|---|---|
| `name`, `version` | The name and version shown under "Connection" in smabo-web |
| `subscribe` | Topics to receive ([Topics and messages](/architecture/design/topics/#list)) |
| `on_message` | What to do when something arrives |
| `run` | What you send yourself. **It is called again every time it reconnects** |

: Template {#tbl-n14}

### Example 1: Driving

It drives 30 cm while watching its position on `/odom`, then stops.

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
        if self.started:  # do not drive again after reconnecting
            return
        while self.position is None:  # wait for the first position
            await asyncio.sleep(0.1)
        self.started = True
        start = self.position
        try:
            while math.dist(start, self.position) < 0.3:
                await self.drive(0.1)  # keep sending; if it stops, the robot stops itself
                await asyncio.sleep(0.1)
            print("Arrived")
        finally:
            await self.drive(0.0)  # stop even when ending partway


if __name__ == "__main__":
    asyncio.run(GoForward().main())
```

- Keep sending `/cmd_vel`. If it stops, the microcontroller stops the wheels after [`dc.cmd_timeout`](/architecture/design/mcu-config/).
- When finishing, and when stopping partway, send speed 0.
- It does not stop at obstacles. To stop, also receive `/scan` or `/range` and decide yourself.

### Example 2: Adding an LLM tool

Ask smabo "Is the living room hot?" and the LLM can call this tool. The same tool also appears in the MCP server.

```python
# temperature_tool.py
import asyncio
import json

from smabo_program import Program

TOOLS = [{
    "name": "get_room_temperature",
    "description": "Check a room's temperature. Use it when asked whether it is hot or cold.",
    "input_schema": json.dumps({"type": "object", "properties": {"room": {"type": "string"}}, "required": ["room"]}),
    "moves": False,  # True for tools that move the body. Left out, it is True
}]


class TemperatureTool(Program):
    name = "temperature"
    subscribe = ["/tools/status", "/tools/call", "/tools/cancel"]

    async def run(self):
        self.calls = {}
        await self.send("/tools/list", {"id": "1", "tools": TOOLS})

    async def on_message(self, topic, msg):
        if topic == "/tools/status":
            print("Accepted:", msg["accepted"], "Rejected:", msg["rejected"])
        elif topic == "/tools/call":
            self.calls[msg["id"]] = asyncio.create_task(self.answer(msg))
        elif msg["id"] in self.calls:  # /tools/cancel
            self.calls[msg["id"]].cancel()

    async def answer(self, call):
        try:
            args = json.loads(call["args"])
            text = f"The {args['room']} is 24.5 degrees"  # read a real sensor or the like here
            result = {"status": "succeeded", "content": text}
        except Exception as e:
            result = {"status": "aborted", "reason": str(e)}
        finally:
            self.calls.pop(call["id"], None)
        await self.send("/tools/result", {"id": call["id"], **result})


if __name__ == "__main__":
    asyncio.run(TemperatureTool().main())
```

- Send `/tools/list` every time it connects. When it drops, the server removes that program's tools.
- Answer `/tools/call` with `/tools/result` carrying the same `id`. The wait is 30 seconds by default (changeable with the tool's `timeout_s`).
- The server checks first whether the arguments fit the tool's `input_schema`.
- Set `"moves": True` for tools that move the body. They can be used only when "Move the robot" is allowed. When `/tools/cancel` arrives, stop the motion at once.

The flow diagram is in [Tools from external programs](/architecture/design/llm/#tools-from-external-programs).

### Example 3: Doing speech recognition

It receives the phone's recordings, turns them into text and returns it. Use it by setting where speech is recognized to "Send to an extension" in smabo-web's "Config" tab.

```python
# speech_to_text.py
import asyncio
import base64

from smabo_program import Program


def recognize(wav: bytes) -> str:
    """Turn the WAV into text. Call any speech recognition you like here."""
    return f"{len(wav)} bytes of audio"


class SpeechToText(Program):
    name = "speech-to-text"
    subscribe = ["/speech/audio"]

    async def on_message(self, topic, msg):
        if msg.get("id"):  # without an id it is not a recognition request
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

- `/speech/audio` contains `id` and `data` (a 16 kHz mono WAV in base64).
- Return `/speech_to_text` with the same `id`. Only one answer within 60 seconds is used.
- If it fails, leave `text` empty and put the reason in `error`.

### Topics of your own

You can decide on and use topics smabo does not have. No registration is needed; they reach the programs that subscribed.
Choose names that do not overlap those in [Topics and messages](/architecture/design/topics/#list).

```python
await self.send("/my_robot/battery", {"percent": 80})   # sender
subscribe = ["/my_robot/battery"]                        # receiver
```

- Putting your own name in front (`/my_robot/…`) keeps it from overlapping other programs.
- Topics of their own sent by sensors added to the microcontroller can be received the same way.
- smabo-web and smabo-app do not receive topics of your own.

## When smabo needs changes

@tbl-j13 lists when smabo needs changes.

| What you want to do | Changes to smabo |
|---|---|
| Connect a new program, use existing topics, exchange topics of your own | None |
| Add an LLM tool | None |
| Receive the values of a sensor added to the microcontroller in an external program | smabo-mcu only |
| Show topics of your own on smabo-web's screens, or use them in smabo-app | Add the topic to smabo-protocol, change smabo-web and smabo-app, and rebuild them |

: When smabo needs changes {#tbl-j13}

## Rules to follow

External programs follow these rules.

- **Follow the rules for names and topics.** Do not use the names of smabo's programs (`smabo-mcu` and so on) except for something that stands in for them. See [What is fixed and what is free](/architecture/design/connect/#what-is-fixed-and-what-is-free).
- **Commands have no priority.** If `/cmd_vel` or `/joint_trajectory` is sent at the same time as a person's operation or another program, both reach the device. Do not move it at the same time.
- **Decide what happens when it drops.** After reconnecting, do not start the same motion again (`started` in Example 1).
- **Do not block receiving.** Split slow work into another task. Otherwise, you will not notice cancellation or stop notices.
- **Use it within the same Wi-Fi.** There is no authentication ([Security](/architecture/design/security/)).
- **When making a screen a person drives from, send `{"op":"control","action":"join"}`.** Otherwise it is not covered by control, and it can drive at the same time as other browsers.
- When connecting from a browser page, only pages opened inside the LAN can be used.

## Without the robot

Running the server and simulator on a PC lets you try it without a phone or microcontroller. Set the environment variable `SMABO_SERVER` to `ws://localhost:9090` and run the template's programs.
For how to start them, see [smabo-sim's README](https://github.com/smabo-smartphone-robot/smabo-sim).

## When it does not work

@tbl-m98 lists what to check when it does not work.

| What happens | Where to look |
|---|---|
| It does not connect | Is it on the same Wi-Fi as the phone? Try setting the environment variable `SMABO_SERVER` to `ws://<phone's IP address>:9090` |
| Refused with 403 | Are you connecting from a web page opened outside the LAN? |
| Topics do not arrive | Did you put them in `subscribe`? Is the other side sending them (topics sent appear under "Connection" in smabo-web)? |
| Sending does not move it | Are driving or servos turned on in smabo-web's settings? |
| A tool is refused | The reason appears in `rejected` of `/tools/status` (`invalid`: a mistake in how it is written, `duplicate`: the same name exists) |

: When it does not work {#tbl-m98}
