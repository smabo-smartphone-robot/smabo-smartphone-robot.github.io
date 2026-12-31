---
title: "Config relay"
description: "How a browser reads and writes each device's settings knowing only the phone's address."
---

## Config relay

This mechanism exists **so that the browser only needs to know the phone's address**.
The microcontroller's IP address can change when it rejoins Wi-Fi. With the relay, nothing has to be set up again when it does (@tbl-j30).

| Situation | Without the relay | With the relay (as it is now) |
|---|---|---|
| First setup | Look up and enter the microcontroller's address in each browser | Not needed |
| The microcontroller's IP address changed | **Look it up again and re-enter it** | **Nothing to do** |
| Opened on another PC or tablet | Enter the microcontroller's address on that device too | Just open the phone's address |
| More devices with settings | Enter an address for each device | Pick them by name |
| The server (smabo-app) is stopped | Settings can be sent to the microcontroller directly | Cannot be used (switch to sending directly) |

: Without and with the relay {#tbl-j30}

@fig-g40 shows what happens without the relay.

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-web
    participant srv as Server (smabo-app)
    participant esp as smabo-mcu

    Note over web,esp: Without the relay
    web-&gt;&gt;esp: Send settings to the old address
    Note over esp: Rejoins and&lt;br/&gt;gets a new address
    web--xesp: Sending to the old address does not arrive
    Note over web: A person looks up&lt;br/&gt;and re-enters the address
    web-&gt;&gt;esp: Send settings to the new address

    Note over web,esp: With the relay
    web-&gt;&gt;srv: Settings for smabo-mcu
    srv-&gt;&gt;esp: Pass them to the old address
    Note over esp: Rejoins and&lt;br/&gt;gets a new address
    esp-&gt;&gt;srv: Connects by itself and introduces itself with /hello
    Note over srv: Remembers the new address
    web-&gt;&gt;srv: Settings for smabo-mcu (sent the same way)
    srv-&gt;&gt;esp: Pass them to the new address
</pre>

: What happens without the relay {#fig-g40}

- Even without the relay, a device can sometimes be found by a name like `something.local` (mDNS). But some devices and networks cannot look names up, so this is not relied on alone.
- The relay covers a change of the microcontroller's address. **The phone's address** is what both the browser and microcontroller connect to, so if it changes, both have to be updated. With `smabo-app.local`, nothing needs updating where names can be looked up.

The server remembers three things for each device. It does not know what the settings contain and returns the device's reply as it is (@tbl-j43).

| What it remembers | Example | How it knows |
|---|---|---|
| Name | `smabo-mcu` | `client` in `/hello` |
| Address | `192.0.2.10` | The address of the peer that connected |
| Settings port | `80` | `http_port` in `/hello` |

: What is remembered about a device {#tbl-j43}

Settings use REST rather than topics because each send needs a reply saying "was it saved" and "is the value valid".

smabo-web sends the microcontroller's and phone's settings (config / mode) to the server's
`/devices/smabo-mcu/…` and `/devices/smabo-app/…`. The server forwards them to the REST API of the device with that name
(microcontroller `:80`, phone `:8081`) (`gateway.dart` in `smabo_server`). It forwards to the address of the peer of the WebSocket
that device has open to the server (@tbl-c70).

| Item | Description |
|---|---|
| Where the device is | A device tells its REST port in `http_port` of `/hello`. If several share a name, the last one to connect wins |
| Change notices | When settings change, the device sends `/config` (microcontroller, without Wi-Fi) or `/phone/config` (phone). smabo-web sees it and reads them again over REST |
| Device not connected | When no device of that name is connected to the server, `504 device_offline`. The relay gives up after 5 seconds |
| Exception | Wi-Fi setup over Bluetooth (Improv) is sent by smabo-web straight to the device |

: Relay rules {#tbl-c70}

Each device's REST API can also be called directly from a browser, from a page opened inside the LAN.

@fig-k64 shows the flow when settings change.

<pre class="mermaid">
sequenceDiagram
    participant web as smabo-web
    participant srv as smabo-app (server)
    participant dev as Microcontroller / phone (REST)

    dev-&gt;&gt;srv: /hello (name and http_port)
    srv-&gt;&gt;web: /server/clients
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config (partial patch)
    srv-&gt;&gt;dev: POST /config (forwarded to the WebSocket peer's address)
    dev--&gt;&gt;srv: {"ok": true}
    srv--&gt;&gt;web: {"ok": true}
    dev-&gt;&gt;srv: /config, /phone/config (change notice)
    srv-&gt;&gt;web: Deliver
    web-&gt;&gt;srv: Read again with GET /devices/smabo-mcu/config
</pre>

: Flow when settings change {#fig-k64}
