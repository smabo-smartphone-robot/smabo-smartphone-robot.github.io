---
title: "Design principles"
description: "What is decided across all of smabo, and why."
---

<div class="points">

**Summary**

- The server lives in the phone, and the components connect only to the server.
- The safety rules are held by the server and the microcontroller.
- Why each choice was made over the alternatives is on the design decisions page.

</div>

@tbl-k46 lists what is decided and why.

| Decision | Reason |
|---|---|
| The server lives in the phone | It works with just a phone and a microcontroller, without a PC |
| Components connect only to the server | They need not know where the others are, and components can be added or removed one at a time |
| The safety rules are held by the server and the microcontroller | They apply the same way wherever a command comes from: a person, a screen, the LLM or an external program |
| The side that moves things does not read the microcontroller's settings directly | If the microcontroller is replaced by another device, the parts above work as they are ([Shared information](/architecture/design/robot-info/)) |
| smabo-ros is treated as one example of an external program | Other programs connect the same way |
| Topics and types are written in one place, and the copies in each repository are generated | CI can catch mismatches between components |
| It is used on a Wi-Fi network used by people you trust | There is no authentication. Connections from other sites' pages are refused ([Security](/architecture/design/security/)) |

: Decisions and reasons {#tbl-k46}

Why each was chosen over the alternatives is in [Design decisions](/architecture/design/decisions/).
