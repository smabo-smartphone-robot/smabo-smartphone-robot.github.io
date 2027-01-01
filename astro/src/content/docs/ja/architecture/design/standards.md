---
title: "規格との関係"
description: "smaboが合わせている規格・仕様と、合わせていない主な規格（安全・セキュリティー・Web）の一覧です。"
---

<div class="points">

**要旨**

- 通信は、rosbridge v2.0・WebSocket・WebRTC・MCPなどの公開された仕様に合わせている。
- データの型・単位・座標の名前は、ROS 2の標準（標準メッセージ型・REP-103・REP-105）に合わせている。
- 安全とセキュリティーの規格には、今は合わせていない。認証も受けていない。

</div>

このページは、規格ごとに、smaboがどこで合わせているか、合わせていないかを書きます。

- **合わせている**: 仕様どおりに作っている。一部だけ使うものは、使う範囲を書く。
- **一部**: 考え方や名前だけを使っている。
- **合わせていない**: 今は対応していない。特に理由がないものは「理由は特になし」と書く。
- **対象外**: 規格が扱うものと、smaboの種類が違う。

## 合わせている規格・仕様

### 通信

@tbl-c39に、通信をまとめます。

| 規格・仕様 | 状態 | 使っているところ |
|---|---|---|
| [rosbridge v2.0プロトコル](https://github.com/RobotWebTools/rosbridge_suite/blob/ros2/ROSBRIDGE_PROTOCOL.md) | 合わせている | サーバーと全コンポーネントの間のメッセージ（`op` の `subscribe`・`publish` など）。[通信の決まり](/ja/architecture/design/communication/#通信の決まり) |
| [WebSocket（RFC 6455）](https://www.rfc-editor.org/rfc/rfc6455) | 合わせている | コンポーネントとサーバーの間の通信路 |
| [JSON（RFC 8259）](https://www.rfc-editor.org/rfc/rfc8259) | 合わせている | メッセージと設定の形 |
| HTTP（REST） | 合わせている | 機器の設定（`GET/POST /config` など）と、サーバーの中継（`/devices/…`）。[設定の中継](/ja/architecture/design/config-relay/) |
| [mDNS（RFC 6762）](https://www.rfc-editor.org/rfc/rfc6762) | 合わせている | スマホを `smabo-app.local` の名前で見つける |
| [WebRTC（W3C）](https://www.w3.org/TR/webrtc/) | 合わせている | カメラの映像。シグナリングだけサーバーを通る |
| [Improv Wi-Fi](https://www.improv-wifi.com/) | 合わせている | BluetoothでマイコンにWi-Fiの設定を送る |

: 通信 {#tbl-c39}

### ロボット

@tbl-c77に、ロボットをまとめます。

| 規格・仕様 | 状態 | 使っているところ |
|---|---|---|
| [ROS 2の標準メッセージ型（common_interfaces）](https://github.com/ros2/common_interfaces) | 合わせている | `sensor_msgs`・`geometry_msgs`・`nav_msgs`・`trajectory_msgs` の型を、そのままJSONにして使う。[トピックとメッセージ](/ja/architecture/design/topics/) |
| [vision_msgs](https://github.com/ros-perception/vision_msgs) | 合わせている | 画像処理の結果（`Detection2DArray` 互換） |
| [REP-103（単位と座標）](https://www.ros.org/reps/rep-0103.html) | 合わせている | m・rad・秒。xが前、yが左、zが上 |
| [REP-105（座標系の名前）](https://www.ros.org/reps/rep-0105.html) | 合わせている | `odom`・`base_link` の名前と、`odom → base_link` のつながり |
| [ROS 2のアクションの状態（GoalStatus）](https://github.com/ros2/rcl_interfaces/blob/rolling/action_msgs/msg/GoalStatus.msg) | 一部 | 結果の返る指令の `status` の名前（accepted・succeeded・aborted・rejected）。[結果の返る指令](/ja/architecture/design/routing/#結果の返る指令) |

: ロボット {#tbl-c77}

### LLM

@tbl-n30に、LLMをまとめます。

| 規格・仕様 | 状態 | 使っているところ |
|---|---|---|
| [Model Context Protocol（MCP）](https://modelcontextprotocol.io/specification/2025-06-18) | 一部 | 外のアプリ向けのMCPサーバー（`/mcp`）。版は2025-06-18・2025-03-26・2024-11-05。サーバーから知らせる流れ（`GET`）は使わない |
| [JSON-RPC 2.0](https://www.jsonrpc.org/specification) | 合わせている | MCPの中のメッセージ |
| [JSON Schema](https://json-schema.org/) | 一部 | ツールの引数の確かめ。`type`・`properties`・`required`・`enum`・`minimum`・`maximum` だけを使う |
| OpenAI互換のChat Completions・AnthropicのMessages API | 合わせている | LLMの呼び出し。公の規格ではなく、各社のAPIの形。[LLMとMCP](/ja/architecture/design/llm/) |

: LLM {#tbl-n30}

### 設計書

@tbl-e45に、設計書をまとめます。

| 規格・指針 | 状態 | 使っているところ |
|---|---|---|
| ISO/IEC/IEEE 42010・IEEE 1016 | 一部 | 読む人と関心ごとに章を分ける考え方。[この設計書の作り方](/ja/architecture/design/about-this-doc/) |
| ISO/IEC/IEEE 29119・IEEE 829 | 一部 | テスト方針の項目。[テスト方針](/ja/architecture/design/testing/) |
| [IPA非機能要求グレード](https://www.ipa.go.jp/archive/digital/iot-en-ci/jyouryuu/hikinou/ps6vr700000077he-att/000004622.pdf) | 一部 | 非機能要件の並び。[非機能要件](/ja/architecture/design/non-functional/) |
| [OWASPの攻撃の一覧](https://owasp.org/www-community/attacks/) | 一部 | 攻撃の名前。[セキュリティー](/ja/architecture/design/security/) |

: 設計書 {#tbl-e45}

## 合わせていない主な規格

### ロボットと機械の安全

@tbl-f55に、ロボットと機械の安全をまとめます。

| 規格 | 扱うもの | 状態 | 理由 |
|---|---|---|---|
| ISO 12100 | 機械のリスクアセスメントの進め方 | 合わせていない | 理由は特になし |
| ISO 13482 | 生活支援ロボット（人のそばで動く移動ロボットなど） | 合わせていない | 理由は特になし |
| ISO 10218-1・-2、ISO/TS 15066 | 産業用ロボット、協働ロボット | 対象外 | smaboは産業用ロボットではない |
| IEC 61508・ISO 13849 | 機能安全（止める仕組みの信頼性） | 合わせていない | 理由は特になし。止める仕組み（マイコンの指令のタイムアウト、STOP）はあるが、規格の手順で評価していない |

: ロボットと機械の安全 {#tbl-f55}

### セキュリティー

@tbl-j56に、セキュリティーをまとめます。

| 規格 | 扱うもの | 状態 | 理由 |
|---|---|---|---|
| [ETSI EN 303 645](https://www.etsi.org/deliver/etsi_en/303600_303699/303645/) | 消費者向けIoT機器のセキュリティー | 合わせていない | 信頼できるWi-Fiの中で使う前提で、認証と暗号化がない（[セキュリティー](/ja/architecture/design/security/)） |
| [JC-STAR（IPA）](https://www.ipa.go.jp/security/jc-star/) | 日本のIoT製品のセキュリティー適合性評価 | 合わせていない | 同上。評価も受けていない |
| [NIST IR 8259A](https://csrc.nist.gov/pubs/ir/8259/a/final) | IoT機器のセキュリティーの基本の機能 | 合わせていない | 同上 |
| IEC 62443 | 制御システムのセキュリティー | 合わせていない | 理由は特になし |
| [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) | Webアプリのセキュリティーの確かめ項目 | 合わせていない | 理由は特になし。攻撃の名前だけを使っている |
| TLS（`https`・`wss`） | 通信の暗号化 | 合わせていない | 信頼できるWi-Fiの中で使う前提。LLMのサービスへは、設定のアドレスが `https` なら暗号化される |
| SROS 2 | ROS 2（DDS）の認証と暗号化 | 合わせていない | 理由は特になし |

: セキュリティー {#tbl-j56}

### Web

@tbl-f81に、Webをまとめます。

| 規格 | 扱うもの | 状態 | 理由 |
|---|---|---|---|
| [WCAG 2.2](https://www.w3.org/TR/WCAG22/) | Webのアクセシビリティー | 合わせていない | 理由は特になし。確かめていない |

: Web {#tbl-f81}
