---
title: "Image processing"
description: "How things in the camera image are found and followed with the eyes, neck and wheels."
---

<div class="points">

**Summary**

- Finding (detection) and moving (following) are separated. The same detection results are reused by the eyes, neck and wheels.
- All processing happens inside the phone.
- The settings are one JSON, and only the fields to change need to be sent on `/vision/config/set`.

</div>

## Overview

Image processing has two stages: detection and behavior.

1. **Detection**: smabo-app takes still images from its own camera at `capture_fps` (`/vision/config`, up to 10 fps on the phone). It works out each object's **position in the image** and delivers it in a form compatible with `vision_msgs/Detection2DArray`.
2. **Behavior**: There are three behaviors: <strong>eyes (`/robot_face/look_at`), neck servos (`/joint_trajectory`) and driving (`/cmd_vel`)</strong>. Each turns the detection results into motion that "faces / follows the target".

Because detection (perception) and behavior are separated, the same detection results can be used by several actuators.

> Detection uses OpenCV (dartcv4) (`lib/core/vision/detectors.dart`), and the settings, geometric conversions and each policy are
> in `vision_logic.dart`.
> Detection runs in a background isolate, so it does not hold up drawing the face or screen.

## Data flow

@fig-g12 shows the data flow.

<pre class="mermaid">
sequenceDiagram
    participant app as smabo-app
    participant web as smabo-web
    participant mcu as smabo-mcu

    web-&gt;&gt;app: /vision/config/set (mode/color/speak/behaviors/capture_fps …)
    Note over app: Take still images from the camera and detect in an isolate (aruco/color/face/qr)
    app-&gt;&gt;web: /vision/detections (Detection2DArray), /vision/markers (String)
    Note over app: Largest detection → convert to a direction → each policy
    Note over app: Turn the eyes (/robot_face/look_at inside the app)
    app-&gt;&gt;mcu: /joint_trajectory (turn the neck)
    app-&gt;&gt;mcu: /cmd_vel (follow with the base)
    Note over app: Speak the AR/QR string (optional)
    app-&gt;&gt;web: Camera video (WebRTC, only while preview is on)
</pre>

: Data flow {#fig-g12}

## What it can find

@tbl-d91 lists what it can find.

| Mode | What | String delivery |
|---|---|---|
| `off` | Disabled | — |
| `aruco` | AR marker detection (position + ID). The dictionary is `aruco_dict` (`"ALL"` scans every dictionary) | Marker number → `/vision/markers` |
| `color` | The center of an object of the given color (HSV thresholds). The color is any RGB from the palette (`color_rgb`) or a named preset | — |
| `face` | Face detection (OpenCV Haar) | — |
| `qr` | QR codes (position + content) | Content → `/vision/markers` |

: What it can find {#tbl-d91}

> When `speak=true`, smabo-app itself reads aloud the `aruco` number / `qr` content (it does not go through `/speech/say` and gives no result).
> smabo-app suppresses repeats of the same string (speaking only when it changes).

## How it follows (pixels → direction → command)

The target is the largest detection (or the given AR ID). From the pixel position and field of view it finds a **direction vector in the robot's frame**
`(x=forward, y=left, z=up)` (`bbox_to_direction`) and converts it for each behavior (@fig-k32).

<pre class="mermaid">
flowchart LR
    det["/vision/detections"] --&gt; pick["Pick the target&lt;br/&gt;target_marker_id or largest area"]
    pick --&gt; dir["bbox_to_direction&lt;br/&gt;pixels + hfov → (x forward, y left, z up)"]
    dir --&gt;|"behaviors.look_at"| g["gaze&lt;br/&gt;/robot_face/look_at"]
    dir --&gt;|"behaviors.servo"| n["neck PID&lt;br/&gt;/joint_trajectory"]
    dir --&gt;|"behaviors.drive"| d["drive PID&lt;br/&gt;/cmd_vel"]
    pick --&gt;|"Lost"| stop["Past lost_tolerance:&lt;br/&gt;reset PID, stop"]
</pre>

: How it follows (pixels → direction → command) {#fig-k32}

- **gaze → eyes**: The direction vector is passed to the face in the same form as `/robot_face/look_at` (`position` of a PoseStamped)
- **neck → `/joint_trajectory`**: The offset of the target's direction goes through PID to decide the neck angles. The signs are set by `pan_sign` / `tilt_sign`
- **drive → `/cmd_vel`**: The sideways offset and apparent size each go through PID to decide the turning and forward speeds. It stops when the target is lost

The PID formulas and rules are in [Calculations](/architecture/design/algorithms/#following-with-image-processing-pid).

> Conflict with manual operation: each policy outputs only while vision is enabled. Gaze shares the same `/robot_face/look_at` as the manual GazePad in smabo-web's Face tab, so **while vision gaze is enabled, the Face tab's GazePad is disabled** to keep them exclusive ("Vision is controlling gaze" is shown). For neck / drive too, vision's output takes priority while vision is enabled.

## Where processing happens

@tbl-j59 lists where processing happens.

| Role | smabo-app |
|---|---|
| Detection | Camera still images → `detectors.dart` (isolate) → delivers `/vision/detections` and `/vision/markers` |
| gaze policy | detections → the face's gaze (inside the app) |
| neck policy | detections → `/joint_trajectory` (joint angles from `/joint_states` delivered by the server; which joints exist from the joint list `/joint_info`) |
| drive policy | detections → `/cmd_vel` (follow with the base) |
| Control | Receives `/vision/config/set` to change the settings, and tells the current settings on `/vision/config` |

: Where processing happens {#tbl-j59}

> Before detection, frames wider than 640 px are scaled down. If the time for the next still image comes during detection, that round is skipped.

## Control message (/vision/config)

smabo-web → smabo-app is `/vision/config/set`, and the notice of the current settings is `/vision/config`. The settings JSON (as a string) goes in `data` of `std_msgs/String`.

- **Partial settings** are fine; smabo-app keeps them **deep-merged** into the current values (`target_joints` / `behaviors` / `drive` merge key by key; scalars are replaced).
- After an update, smabo-app **delivers a normalized snapshot on `/vision/config`**.
- The server keeps the last value and also sends it to those who subscribe later.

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
  "target_joints": {"pan": "head_pan", "tilt": "head_tilt", "pan_sign": 1.0, "tilt_sign": 1.0,
                    "kp": 0.5, "ki": 0.0, "kd": 0.03, "lost_tolerance": 0},
  "behaviors": {"look_at": true, "servo": false, "drive": false},
  "drive": {"target_area_frac": 0.10,
            "kp_ang": 1.5, "ki_ang": 0.0, "kd_ang": 0.15,
            "kp_lin": 2.0, "ki_lin": 0.0, "kd_lin": 0.0,
            "max_ang": 1.0, "max_lin": 0.20, "deadzone": 0.02, "lost_tolerance": 0}
}
```

@tbl-k85 lists the fields of the control message (/vision/config).

| Key | Description |
|---|---|
| `enabled` / `mode` | Enabled or not / detection mode (off / aruco / color / face / qr) |
| `color` | A **named preset** for color mode (red / orange / … / purple). Used when `color_rgb` is not set |
| `color_rgb` | **Any target color** for color mode (`#RRGGBB` or `[r,g,b]` from the palette). Takes priority over `color` when set |
| `color_hue_tol` | Hue tolerance for `color_rgb` (± half-width on OpenCV's H 0–179; larger picks up more) |
| `color_s_min` / `color_v_min` | Lower limits of saturation and value for color mode (0–255). Lower picks up paler / darker colors too (more false detections) |
| `min_area_frac` | The smallest detection size (as a fraction of the frame area). Detections below it are dropped in every mode (suppresses tiny noise and false detections with ALL) |
| `capture_fps` | How often frames go to detection (1–30 fps). Higher reacts faster when following, and uses more CPU and bandwidth |
| `aruco_dict` | The AR mode's dictionary (for example `DICT_4X4_50`). Must match the printed markers. `"ALL"` scans every common dictionary (a little heavier, more false detections). The detectors are cached |
| `speak` | Whether to read detected strings aloud |
| `hfov_deg` | The camera's horizontal field of view (used to convert pixels to angles) |
| `target_marker_id` | The AR ID to follow first (null = largest area) |
| `target_joints` | The joints the neck policy moves (`pan`; `tilt` is not moved if empty), signs, PID gains, and frames allowed while lost |
| `behaviors` | Enable look_at / servo / drive individually |
| `drive` | Target size fraction for following, turning and forward PID gains, speed limits, dead zone, frames allowed while lost |

: Control message (/vision/config) {#tbl-k85}

## Initial values, and why this settings type was chosen

**Initial values and saving**: smabo-app saves the image processing settings on the device (`smabo_vision_config` in `shared_preferences`).

- They are read at startup and saved every time `/vision/config/set` changes them. Without saved settings, it starts with the built-in defaults (`mode=off`, detection disabled, `behaviors.look_at=true`, neck `head_pan` and `head_tilt`). Joints the robot does not have are not moved.

**Choosing the type (why the settings are String + JSON)**: The **data plane**, such as detection results, uses **standard types** for interoperability. The standard types are `vision_msgs/Detection2DArray` and `geometry_msgs/PoseStamped`. Only **the settings use `std_msgs/String` + JSON** (commands and results with fixed fields have their own types). There are three reasons. The settings (mode/color/target_joints/behaviors/drive) are varied, nested and often added to, and no standard ROS message type fits. They fit in one topic, and fields can be added without changing the type. They are easy to handle from rosbridge and the web.

An example of the detection result JSON is in [Topics and messages](/architecture/design/topics/#visiondetections).
