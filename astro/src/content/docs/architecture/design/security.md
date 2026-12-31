---
title: "Security"
description: "Which attacks are considered, and how far they are defended against."
---

<div class="points">

**Summary**

- It is meant to be used on a Wi-Fi network used by people you trust. There is no authentication or encryption.
- Operation from other sites' pages is refused at every entry point.
- Moving the body, the camera and location are not usable even by the LLM until allowed.

</div>

<div class="tally">
<div class="st-ok"><b>10</b>Handled</div>
<div class="st-part"><b>9</b>Partly handled</div>
<div class="st-no"><b>8</b>Not handled</div>
<div class="st-na"><b>7</b>Not needed</div>
</div>

## Assumptions and how to read the tables

smabo is meant to run on **a Wi-Fi network used by people you trust**.
What is protected is control of the robot (driving, servos), the camera, microphone and location, the Wi-Fi password, and API keys.

The attack names are those used in [OWASP's list of attacks](https://owasp.org/www-community/attacks/), [OWASP IoT](https://owasp.org/www-project-internet-of-things/), [the ROS 2 threat model](https://design.ros2.org/articles/ros2_threat_model.html) and so on. Attacks without an established name are described by what they do (@tbl-g18).

| Status | Meaning |
|---|---|
| <span class="st st-ok">Handled</span> | There is processing that prevents it |
| <span class="st st-part">Partly handled</span> | Cases it cannot prevent remain |
| <span class="st st-no">Not handled</span> | There is no processing that prevents it. Avoided by the assumption (a trusted Wi-Fi network) |
| <span class="st st-na">Not needed</span> | smabo has nothing that is the target of the attack, or it is protected outside smabo |

: Assumptions and how to read the tables {#tbl-g18}

## Trust boundaries

The diagram shows what is checked where a boundary is crossed (@fig-h38).

![smabo-web and programs inside the home Wi-Fi get through without authentication, and traffic between the server and microcontroller is not encrypted. Pages from other sites on the internet are refused with 403 after checking Origin and Host. Traffic to the LLM service uses https (depending on the address in the settings). API keys are encrypted with the phone's Keystore or Keychain](/images/design/trust-boundary.drawio.svg)

: Trust boundaries {#fig-h38}

## Attacks on the web and APIs

<div class="attacks">

@tbl-j9 lists attacks on the web and APIs.

| Attack | Status | Description |
|---|---|---|
| [CSRF (cross-site request forgery)](/architecture/design/security-flows/#csrf) | <span class="st st-ok">Handled</span> | REST and MCP from other sites' pages get 403 after checking `Origin` |
| [CSWSH (cross-site WebSocket hijacking)](/architecture/design/security-flows/#cswsh) | <span class="st st-ok">Handled</span> | The server and smabo-ros's rosbridge check `Origin` for WebSocket too, and return 403 |
| [DNS rebinding](/architecture/design/security-flows/#dns-rebinding) | <span class="st st-ok">Handled</span> | 403 unless `Host` is an IP address or a name inside the LAN |
| [Path traversal](/architecture/design/security-flows/#path-traversal) | <span class="st st-ok">Handled</span> | Screen files, maps and robot models are never read or written outside their set folders |
| [Zip Slip, zip bombs](/architecture/design/security-flows/#zip-slip-zip-bombs) | <span class="st st-ok">Handled</span> | Robot package zips are checked for the paths inside, the number of files (up to 2000) and the extracted size (up to 64 MB) |
| [XXE (XML external entities), Billion Laughs](/architecture/design/security-flows/#xxe-billion-laughs) | <span class="st st-ok">Handled</span> | The XML parser that reads URDF and SRDF (expat) refuses them |
| [OS command injection](/architecture/design/security-flows/#os-command-injection) | <span class="st st-ok">Handled</span> | Outside programs are started with an argument array, not through a shell |
| [Insecure deserialization](/architecture/design/security-flows/#insecure-deserialization) | <span class="st st-ok">Handled</span> | Only JSON, and YAML read with `yaml.safe_load`, are accepted |
| [XSS (cross-site scripting)](/architecture/design/security-flows/#xss) | <span class="st st-ok">Handled</span> | smabo-web's and smabo-ros's screens show text as text with React, never inserted as HTML |
| [Clickjacking](/architecture/design/security-flows/#clickjacking) | <span class="st st-part">Partly handled</span> | Screens served by the server send `X-Frame-Options: SAMEORIGIN`. smabo-ros's screen (`:9091`) does not |
| [SSRF (server-side request forgery)](/architecture/design/security-flows/#ssrf) | <span class="st st-part">Partly handled</span> | The config relay only goes to the address of the peer connected to the server itself. The LLM and speech recognition addresses can be changed freely by devices on the same Wi-Fi |
| SQL injection | <span class="st st-na">Not needed</span> | No database is used |
| Brute force, credential stuffing | <span class="st st-na">Not needed</span> | There is no login and no password (see "Unauthorized access" below) |
| Session hijacking, session fixation | <span class="st st-na">Not needed</span> | No login state and no cookies are kept |

: Attacks on the web and APIs {#tbl-j9}

</div>

## Attacks on the network

<div class="attacks">

@tbl-m6 lists attacks on the network.

| Attack | Status | Description |
|---|---|---|
| [Unauthorized access (no authentication)](/architecture/design/security-flows/#unauthorized-access) | <span class="st st-no">Not handled</span> | Any device on the same Wi-Fi can operate it, change settings and use the LLM |
| [Spoofing](/architecture/design/security-flows/#spoofing) | <span class="st st-no">Not handled</span> | The name in `/hello`, device information such as `/joint_info`, and mDNS names are not checked for authenticity |
| [Eavesdropping (sniffing)](/architecture/design/security-flows/#eavesdropping) | <span class="st st-no">Not handled</span> | `http` and `ws` are not encrypted. API keys entered on the screens also travel through the Wi-Fi as they are. Traffic from the server to a cloud LLM is encrypted if the address in the settings is `https` |
| [Man-in-the-middle (MITM), replay attacks](/architecture/design/security-flows/#man-in-the-middle-replay-attacks) | <span class="st st-no">Not handled</span> | It cannot tell whether traffic was rewritten on the way or sent again |
| [DoS (denial of service), DDoS](/architecture/design/security-flows/#dos-ddos) | <span class="st st-no">Not handled</span> | The server and microcontroller have no limits on connections, size or rate. When commands stop, the watchdog stops the wheels |
| [Intruding into DDS (ROS 2)](/architecture/design/security-flows/#intruding-into-dds) | <span class="st st-no">Not handled</span> | smabo-ros does not use SROS 2 (DDS authentication and encryption) |
| Direct intrusion from the internet | <span class="st st-na">Not needed</span> | It is not exposed to the outside. Do not open ports on the router |
| Attacks on Wi-Fi (rogue access points, deauthentication, jamming) | <span class="st st-na">Not needed</span> | Protected by the router and OS. Use WPA2 / WPA3 and a hard-to-guess password |

: Attacks on the network {#tbl-m6}

</div>

## Attacks on the LLM and MCP

<div class="attacks">

@tbl-d75 lists attacks on the LLM and MCP.

| Attack | Status | Description |
|---|---|---|
| [Prompt injection](/architecture/design/security-flows/#prompt-injection) | <span class="st st-part">Partly handled</span> | Moving the body, the camera and location are not allowed at first. Once allowed, the LLM following instructions such as text seen by the camera cannot be fully prevented |
| [Excessive agency](/architecture/design/security-flows/#excessive-agency) | <span class="st st-ok">Handled</span> | Permissions are checked in the tool layer. Even on the LLM's instructions, driving and servos have limits, and driving stops before obstacles |
| [Unbounded consumption](/architecture/design/security-flows/#unbounded-consumption) | <span class="st st-part">Partly handled</span> | Tool round trips per utterance have a limit (`max_steps`). Conversation is up to 10 times a minute. There is no limit on total counts per day and so on, or on charges |
| [Tool poisoning](/architecture/design/security-flows/#tool-poisoning) | <span class="st st-no">Not handled</span> | Any device on the same Wi-Fi can register tools. Their descriptions go to the LLM as they are |
| [Stealing API keys](/architecture/design/security-flows/#stealing-the-api-key) | <span class="st st-part">Partly handled</span> | Reading returns only the last 4 characters, and changing the endpoint erases the key. Eavesdropping while entering it on the screen cannot be prevented |
| Training data poisoning, model theft | <span class="st st-na">Not needed</span> | smabo neither trains nor distributes models |

: Attacks on the LLM and MCP {#tbl-d75}

</div>

## Attacks on devices and distributed files

<div class="attacks">

@tbl-g23 lists attacks on devices and distributed files.

| Attack | Status | Description |
|---|---|---|
| [Overwriting with a fake app](/architecture/design/security-flows/#overwriting-with-a-fake-app) | <span class="st st-part">Partly handled</span> | APKs can be signed with a release key. Without the key, they are signed with a debug key and a warning is shown |
| [Supply chain attacks](/architecture/design/security-flows/#supply-chain-attacks) | <span class="st st-part">Partly handled</span> | The screens' dependencies are pinned in `package-lock.json` and installed with `npm ci`. There is no automatic vulnerability scanning |
| [Malicious robot packages](/architecture/design/security-flows/#malicious-robot-packages) | <span class="st st-part">Partly handled</span> | The zip's shape and the URDF are checked. Whether the xacro or settings are safe cannot be told, so use only packages from people you trust |
| [Rewriting settings over Bluetooth](/architecture/design/security-flows/#rewriting-settings-over-bluetooth) | <span class="st st-part">Partly handled</span> | Accepted only while it cannot join Wi-Fi at startup. Meanwhile, anyone nearby can set it. `improv.enabled: false` turns it off |
| [Physical attacks (reading from the device)](/architecture/design/security-flows/#physical-attacks) | <span class="st st-no">Not handled</span> | The Wi-Fi password in the microcontroller's `config.json` is not encrypted. Erase it when giving the device away |
| Hijacking OTA (over-the-air updates) | <span class="st st-na">Not needed</span> | The microcontroller has no OTA feature. Flashing is over USB only |

: Attacks on devices and distributed files {#tbl-g23}

</div>

The flow of each attack is in [Sequence diagrams for each attack](/architecture/design/security-flows/).
