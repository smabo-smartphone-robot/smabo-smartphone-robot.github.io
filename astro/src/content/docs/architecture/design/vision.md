---
title: "画像処理"
description: "カメラに写ったものを見つけ、目・首・車輪で追いかけるしくみです。"
---

<div class="points">

**要旨**

- 見つける（検出）と、動く（追従）を分けている。同じ検出結果を、目・首・車輪で使い回す。
- 処理は全部スマホの中で行う。
- 設定は1つのJSONにまとめ、変えたい項目だけを `/vision/config/set` で送ればよい。

</div>

## 全体像

画像処理は、検出と振る舞いの2段に分かれます。

1. **検出**: smabo-appが、自分のカメラの静止画を `capture_fps`（`/vision/config`、スマホでは最大10 fps）の頻度で取り出す。物体の**画像内位置**を算出して `vision_msgs/Detection2DArray` 互換で配信する。
2. **振る舞い**: behaviorは<strong>目（`/robot_face/look_at`）・首サーボ（`/joint_trajectory`）・走行（`/cmd_vel`）</strong>の3つ。それぞれが検出結果から「対象を向く／追従する」動きを生成する。

検出（知覚）と振る舞い（behavior）を分けているので、同じ検出結果を複数のアクチュエーターで使えます。

> 検出は OpenCV（dartcv4）を使い（`lib/core/vision/detectors.dart`）、設定・幾何変換・各 policy は
> `vision_logic.dart` にまとめています。
> 検出はバックグラウンドの isolate で動かし、顔や画面の描画を止めません。

## データの流れ

@fig-g12に、データの流れを示します。

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app
    participant web as smabo-web
    participant esp32 as smabo-esp32

    web-&gt;&gt;app: /vision/config/set（mode/color/speak/behaviors/capture_fps …）
    Note over app: カメラの静止画を取り出し、isolateで検出（aruco/color/face/qr）
    app-&gt;&gt;web: /vision/detections（Detection2DArray）・/vision/markers（String）
    Note over app: 最大面積の検出 → 方向に変換 → 各policy
    Note over app: 目を向ける（アプリの中で /robot_face/look_at）
    app-&gt;&gt;esp32: /joint_trajectory（首を向ける）
    app-&gt;&gt;esp32: /cmd_vel（台車で追従）
    Note over app: AR/QR文字列の発話（任意）
    app-&gt;&gt;web: カメラ映像（WebRTC、プレビューON時のみ）
</pre>

: データの流れ {#fig-g12}

## 見つけられるもの

@tbl-d91に、見つけられるものをまとめます。

| モード | 内容 | 文字列配信 |
|---|---|---|
| `off` | 無効 | — |
| `aruco` | ARマーカー検出（位置＋ID）。辞書は `aruco_dict`（`"ALL"` で全辞書走査） | マーカー番号 → `/vision/markers` |
| `color` | 指定色の物体の中心（HSVしきい値）。色はカラーパレットの任意RGB（`color_rgb`）または名前付きプリセット | — |
| `face` | 顔検出（OpenCV Haar） | — |
| `qr` | QRコード（位置＋内容） | 内容 → `/vision/markers` |

: 見つけられるもの {#tbl-d91}

> `speak=true` のとき、`aruco` の番号 / `qr` の内容を smabo-app が自分で読み上げます（`/speech/say` は通らず、結果も出ません）。
> 同じ文字列の連投は smabo-app 側で抑制（変化時のみ発話）します。

## 追いかけ方（画素 → 方向 → 指令）

最大面積（または指定AR ID）の検出を対象にします。画素位置と画角から**ロボット座標系の方向ベクトル**
`(x=前, y=左, z=上)` を求め（`bbox_to_direction`）、各behaviorに変換します（@fig-k32）。

<pre class="mermaid">
flowchart LR
    det["/vision/detections"] --&gt; pick["対象を選ぶ&lt;br/&gt;target_marker_idか 最大面積"]
    pick --&gt; dir["bbox_to_direction&lt;br/&gt;画素 + hfov →（x前, y左, z上）"]
    dir --&gt;|"behaviors.look_at"| g["gaze&lt;br/&gt;/robot_face/look_at"]
    dir --&gt;|"behaviors.servo"| n["neck PID&lt;br/&gt;/joint_trajectory"]
    dir --&gt;|"behaviors.drive"| d["drive PID&lt;br/&gt;/cmd_vel"]
    pick --&gt;|"見失った"| stop["lost_toleranceを超えたら&lt;br/&gt;PIDリセット・停止"]
</pre>

: 追いかけ方（画素 → 方向 → 指令）{#fig-k32}

- **gaze → 視線**：方向ベクトルを `/robot_face/look_at`（PoseStampedの `position`）と同じ形で顔に渡す
- **neck → `/joint_trajectory`**：誤差 `pan = atan2(y, x)`・`tilt = atan2(z, hypot(x, y))` をPIDに通す。符号は `pan_sign` / `tilt_sign` で決める。今の関節角に足した角度を送る
- **drive → `/cmd_vel`**：
  - 旋回：画像中心からの横ずれ `u_n`（−1〜1）を0にするPIDで `angular.z` を決める。
  - 前後：見かけの大きさ `sqrt(面積率)`（距離にほぼ反比例）を `sqrt(target_area_frac)` に近づけるPIDで `linear.x` を決める。不感帯 `deadzone` の中では止まる。
  - 対象が正面から大きく外れている（`|u_n| > 0.5`）間は前進しない。対象を見失ったら停止する。

PIDの積分と微分はフレームをまたいで保持し、`lost_tolerance` フレームを超えて見失うとリセットします。

> 手動操作との競合：vision 有効時のみ各 policy が出力します。gaze は smabo-web の Face タブの手動 GazePad と同じ `/robot_face/look_at` を共有するため、**vision の gaze が有効な間は Face タブの GazePad を無効化**して排他にします（「Vision is controlling gaze」と表示）。neck / drive も vision 有効時はその出力が優先されます。

## 処理の置き場所

@tbl-j59に、処理の置き場所をまとめます。

| 役割 | smabo-app |
|---|---|
| 検出 | カメラの静止画 → `detectors.dart`（isolate） → `/vision/detections`・`/vision/markers` を配信 |
| gaze policy | detections → 顔の視線（アプリの中） |
| neck policy | detections → `/joint_trajectory`（関節角度はサーバーが届ける `/joint_states`、どの関節があるかは関節の一覧 `/joint_info` を使う） |
| drive policy | detections → `/cmd_vel`（台車で追従） |
| 制御 | `/vision/config/set` を受けて設定を変え、`/vision/config` で今の設定を知らせる |

: 処理の置き場所 {#tbl-j59}

> 検出の前に、幅 640 px を超えるフレームは縮小します。検出中に次の静止画の時刻が来たら、その回は飛ばします。

## 制御メッセージ（/vision/config）

smabo-web → smabo-appは `/vision/config/set`、今の設定の知らせは `/vision/config` です。`std_msgs/String` の `data` に設定JSON（文字列）を入れます。

- **部分指定**でよく、smabo-appは現在値に **deep-merge** して保持します（`target_joints` / `behaviors` / `drive` はキー単位でマージ、スカラーは置換）。
- 更新後は、smabo-appが**正規化済みスナップショットを `/vision/config` で配信**する。
- サーバーは最後の値を控えて、あとから申し込んだ相手にも送る。

```json
{
  "enabled": true,
  "mode": "color",
  "color": "red",
  "color_rgb": "#1e90ff",
  "color_hue_tol": 12,
  "color_s_min": 70,
  "color_v_min": 60,
  "min_area_frac": 0.0008,
  "capture_fps": 30,
  "aruco_dict": "DICT_4X4_50",
  "speak": false,
  "hfov_deg": 60.0,
  "target_marker_id": null,
  "target_joints": {"pan": "head_pan", "tilt": "", "pan_sign": 1.0, "tilt_sign": 1.0,
                    "kp": 0.5, "ki": 0.0, "kd": 0.03, "lost_tolerance": 0},
  "behaviors": {"look_at": true, "servo": false, "drive": false},
  "drive": {"target_area_frac": 0.10,
            "kp_ang": 1.5, "ki_ang": 0.0, "kd_ang": 0.15,
            "kp_lin": 2.0, "ki_lin": 0.0, "kd_lin": 0.0,
            "max_ang": 1.0, "max_lin": 0.20, "deadzone": 0.02, "lost_tolerance": 0}
}
```

@tbl-k85に、制御メッセージ（/vision/config）をまとめます。

| キー | 説明 |
|---|---|
| `enabled` / `mode` | 有効無効 / 検出モード（off / aruco / color / face / qr） |
| `color` | 色モードの**名前付きプリセット**（red / orange / … / purple）。`color_rgb` が未設定のときに使う |
| `color_rgb` | 色モードの**任意の対象色**（カラーパレットから取得した `#RRGGBB` または `[r,g,b]`）。設定時は `color` より優先 |
| `color_hue_tol` | `color_rgb` の色相許容幅（OpenCV H 0–179の±半幅。大きいほど広く拾う） |
| `color_s_min` / `color_v_min` | 色モードの彩度・明度の下限（0–255）。下げるほど淡い/暗い色も拾う（誤検出増） |
| `min_area_frac` | 検出の最小サイズ（フレーム面積に対する割合）。これ未満の検出を全モードで除外（微小ノイズ・ALLの誤検出抑制） |
| `capture_fps` | 検出に回すフレームの頻度（1〜30 fps）。高いほど追従の反応が速く、CPUと帯域を使う |
| `aruco_dict` | ARモードの辞書（例 `DICT_4X4_50`）。印刷したマーカーと一致が必要。`"ALL"` で代表的な全辞書を走査（少し重く・誤検出増）。検出器はキャッシュ |
| `speak` | 検出文字列を読み上げるか |
| `hfov_deg` | カメラ水平画角（pixel → 角度の変換に使用） |
| `target_marker_id` | 追従を優先するAR ID（null＝最大面積） |
| `target_joints` | 首policyが動かす関節（`pan`、`tilt` は空なら動かさない）・符号・PIDゲイン・見失いを許すフレーム数 |
| `behaviors` | look_at / servo / driveの個別有効化 |
| `drive` | 追従の目標サイズ率・旋回と前後のPIDゲイン・上限速度・不感帯・見失いを許すフレーム数 |

: 制御メッセージ（/vision/config）{#tbl-k85}

## 最初の値と、設定の型を選んだ理由

**起動時初期値と保存**：smabo-appは画像処理の設定を端末に保存します（`shared_preferences` の `smabo_vision_config`）。

- 起動時に読み込み、`/vision/config/set` で変わるたびに保存する。保存が無ければ組み込み既定（`mode=off`・検出無効・`behaviors.look_at=true`・首は `head_pan` のみ・tiltなし）で起動する。

**型の選定（なぜ設定は String + JSON か）**：検出結果のような**データプレーンは標準型**で、相互運用性を確保します。標準型は `vision_msgs/Detection2DArray`・`geometry_msgs/PoseStamped` です。一方、**設定だけは `std_msgs/String`＋JSON** にしています（項目の決まった指令や結果は専用の型です）。理由は3つです。設定はmode/color/target_joints/behaviors/driveと異種・入れ子・追加が多く、合う標準ROSメッセージ型が無いこと。1トピックに集約でき、型を変えずにフィールドを足せること。rosbridge/Webから扱いやすいこと。

検出結果のJSONの例は、[トピックとメッセージ](/architecture/design/topics/#visiondetections)にあります。
