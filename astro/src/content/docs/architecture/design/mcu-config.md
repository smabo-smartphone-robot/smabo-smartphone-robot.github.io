---
title: "The microcontroller's settings"
description: "A list of setting items and defaults, and when each takes effect after a change."
---

<div class="points">

**Summary**

- Usually changed from smabo-web's Config tab. This is the list for changing them by file (`config.json`) or REST.
- Most values take effect from the next action.
- Only pin and bus settings restart the microcontroller automatically after saving.
- The driver settings fields are made from the items the drivers announce (`SETTINGS`).

</div>

## Until a changed setting takes effect

What is sent with `POST /config` is first **saved at once** to `config.json` (`save_now()`), then applied by the following rules.
Finally `/config` is sent to the server (@fig-h84).

<pre class="mermaid">
flowchart TD
    p["POST /config (partial patch)"] --&gt; save["Save to config.json at once"]
    save --&gt; k{"Changed keys"}
    k --&gt;|"i2c, pca9685, wifi, dc.pins&lt;br/&gt;encoder.left / right&lt;br/&gt;driver of servos, dc, encoder"| reset["Send a notice, then after 500 ms&lt;br/&gt;machine.reset()"]
    k --&gt;|"servos, dc, encoder, lidar&lt;br/&gt;(other than pins)"| restart["Recreate that subsystem's tasks"]
    k --&gt;|"Values read every loop"| next["Takes effect from the next cycle"]
    k --&gt;|"server, http, improv"| boot["From the next startup"]
    restart --&gt; pub["Send /config to the server"]
    next --&gt; pub
    boot --&gt; pub
</pre>

: Until a changed setting takes effect {#fig-h84}

### Values re-read every loop

These values are read from Config each time by the code that uses them, so new values take effect from the next cycle (@tbl-m4).

| Setting | When it takes effect |
|---|---|
| `servos.behavior`, `interval` and `joints` in `servos.random_groups[*]`, tuning values | Each random group's next loop or next firing |
| `servos.joint_states_rate` | After the next `/joint_states` is sent |
| `dc.cmd_timeout` | The next watchdog check (within 100 ms) |
| Driving parameters such as `dc.max_linear`, speed control gains | The next `/cmd_vel` or next speed control step |
| `encoder.publish_rate` | After the next `/odom` is sent |
| `encoder.covariance.*`, frame names | Not used on the microcontroller (sent in `/mobile_robot_info` and used by the server) |

: Values re-read every loop {#tbl-m4}

### Subsystem restart

For changes other than pins, depending on the changed top-level key, that subsystem's tasks are canceled
and its instances recreated with the new settings. Nothing happens if the subsystem's mode is off (@tbl-k42).

| Changed key | Subsystem restarted | Example triggers |
|---|---|---|
| `servos.*` | `servo_follower`, `servo_persist`, all `random_*` tasks, `joint_states` | Changing servo channels or angle ranges, adding or removing groups, adding or removing arm joints |
| `dc.*` (other than `pins`) | `drive_wd`, `odom` (in `dc_drive` / `encoder_drive`) | Changing speed limits, inversion, speed control gains |
| `encoder.*` (other than pins) | `drive_wd`, `odom` (in `encoder_drive`) | Changing the CPR value |
| `lidar.*` | `scan` (also reopens the UART; in `lidar`) | UART pins, baud rate, angle direction |

: Subsystem restart {#tbl-k42}

> Servos start from `last_angle` even when recreated, so they keep their current angles. A change that sets `enabled` to `false`
> also saves the angle at that moment as `last_angle`.

### Forced restart (`machine.reset()`)

Pin assignments and bus parameters require reinitializing peripherals,
so the settings are saved and then the microcontroller is reset (@tbl-m14).

| Changed key | Why |
|---|---|
| `i2c.*` | `machine.I2C` must be recreated |
| `pca9685.*` | Devices on the I2C bus are reinitialized |
| `wifi.*` | `network.WLAN` reconnects |
| `dc.pins.*` | `machine.PWM` / `machine.Pin` must be recreated |
| `encoder.left.*` | `machine.Pin` + IRQ are set up again |
| `encoder.right.*` | Same as above |

: Forced restart (`machine.reset()`) {#tbl-m14}

**Restart flow:**
1. Save to `config.json` (`save_now()`)
2. Send `{"op":"notice","message":"Rebooting to apply pin/hw changes: ..."}`
3. `machine.reset()` after 500 ms
4. The new settings are loaded automatically after startup

### Other keys

`server.*`, `http.*` and `improv.*` are only saved, and used from the next startup. Modes are changed with `POST /mode`.

## Setting items

### Wi-Fi

@tbl-f79 lists the Wi-Fi settings.

| Key | Type | Default | Description |
|---|---|---|---|
| `wifi.ssid` | string | `"your-ssid"` | SSID to connect to |
| `wifi.password` | string | `"your-password"` | Password (`"****"` in `GET /config`) |
| `wifi.hostname` | string | `"smabo-mcu"` | Host name |

: Wi-Fi {#tbl-f79}

> Wi-Fi is set with Bluetooth Improv (smabo-web's Wi-Fi setup) or by editing `config.json` directly.
> Changing it over REST connects with the new settings after a restart, so a mistake drops it off the network (Improv can then set it again).

### Wi-Fi setup over Bluetooth (Improv)

@tbl-n86 lists the Wi-Fi setup over Bluetooth (Improv).

| Key | Type | Default | Description |
|---|---|---|---|
| `improv.enabled` | bool | `true` | Accept Wi-Fi settings over Bluetooth when Wi-Fi does not connect at startup |
| `improv.name` | string | `""` | Bluetooth display name (`"smabo-" + wifi.hostname` if empty) |

: Wi-Fi setup over Bluetooth (Improv) {#tbl-n86}

> Improv runs only while Wi-Fi is down, and stops as soon as setup is done. A robot connected to the network does not accept new credentials over the air.

### Server to connect to (WebSocket)

@tbl-m52 lists the server to connect to (WebSocket).

| Key | Type | Default | Description |
|---|---|---|---|
| `server.host` | string | `"192.168.1.100"` | Host / IP of the server (the phone running smabo-app). `"smabo-app.local"` in the `configs/` templates |
| `server.port` | int | `9090` | The server's listening port |

: Server to connect to (WebSocket) {#tbl-m52}

### REST API

@tbl-g67 lists the REST API settings.

| Key | Type | Default | Description |
|---|---|---|---|
| `http.port` | int | `80` | REST API port |

: REST API {#tbl-g67}

### Driver setting items (`/config/schema`)

smabo-web's Config tab makes the driver fields for each part from `GET /config/schema`.
Driver classes announce their items with `SETTINGS`, so the settings of drivers you added yourself can also be changed on screen (@tbl-c71).

| Rule | Value | Evidence |
|---|---|---|
| What it returns | For each part (`dc`, `encoder`, `lidar`, `servos`, the servo of each joint, `sensors.<name>`, `batteries.<name>`), the current driver, available drivers and items | The screen makes fields per part |
| Available drivers | The names of `<kind>_<name>.py` on the microcontroller. Drivers not selected are not loaded | Saves the microcontroller's memory |
| Item shape | `key`, `type` (`int`, `float`, `str`, `bool`, `pin`, `pins`), `min`, `max`, `unit`, `help`, `reboot` | The screen checks types and ranges |
| Per-joint items | Items with `"per": "joint"` are expanded per joint into `servos.joints.<joint>.<key>`. On screen they are columns of the servo table | Channels and such differ per joint |
| When the driver is changed | Except for `lidar`, the new items appear after a restart | New drivers are loaded on restart |
| When there is no `/config/schema` | The screen shows hard-coded fields (TB6612, PCA9685, LD06) | Settings can be changed even with old firmware |
| smabo-sim | Returns the same content. Tests check it matches the ESP32's `SETTINGS` | The screen can be checked with the simulator |

: Driver setting items {#tbl-c71}

### I2C / PCA9685

@tbl-m94 lists the I2C and PCA9685 settings.

| Key | Type | Default | Description |
|---|---|---|---|
| `i2c.sda` | int | `18` | SDA pin number |
| `i2c.scl` | int | `5` | SCL pin number |
| `i2c.freq` | int | `400000` | Clock frequency (Hz) |
| `pca9685.address` | int | `0x40` | I2C address |
| `pca9685.freq` | int | `50` | PWM frequency (Hz). 50 Hz is standard for servos |

: I2C / PCA9685 {#tbl-m94}

### Modes

@tbl-m98 lists the modes.

| Key | Type | Default | Description |
|---|---|---|---|
| `modes.servos` | bool | `true` | Servo control (all servos, including neck, hands and arm) |
| `modes.dc_drive` | bool | `false` | DC motor driving (open loop) |
| `modes.encoder_drive` | bool | `false` | Driving with encoders (wheel speed control, `/odom` and the wheels' `/joint_states`) |
| `modes.lidar` | bool | `false` | LiDAR → `/scan` |

: Modes {#tbl-m98}

> Several modes can be on at once. However, `dc_drive` and `encoder_drive` are exclusive (`encoder_drive` wins).

### Common servo spec

These are the fields each servo setting (`servos.joints.*`) has (@tbl-f83).

| Field | Type | Description |
|---|---|---|
| `channel` | int | PCA9685 channel number (0–15) |
| `min_angle` | float | The smallest angle it may move to (deg). 0° is the servo's center. Changed in the Servo tab |
| `max_angle` | float | The largest angle it may move to (deg) |
| `min_us` | int | Pulse width at one end of the servo (µs). Default `500` |
| `max_us` | int | Pulse width at the other end of the servo (µs). Default `2500` |
| `actuation_range` | float | The angle the servo turns from `min_us` to `max_us` (deg). 0° is its center. Default `180` |
| `init_angle` | float | Angle at startup when there is no `last_angle` (deg) |
| `max_speed` | float | Maximum angular speed (deg/s). `0` = move instantly |
| `enabled` | bool | `true` holds the angle, `false` goes limp (PWM off). Default `true` |
| `invert` | bool | Output the angle mirrored around the servo's center (0°) (to move the left and right hands symmetrically). Default `false` |
| `last_angle` | float | The last angle (deg). Saved automatically; at startup and when `enabled` is turned back on, it starts from this angle |

: Common servo spec {#tbl-f83}

The servo itself (`min_us`, `max_us`, `actuation_range`) and the joint's allowed range (`min_angle`, `max_angle`) are set separately. Changing the range does not change how angles map to pulse widths.

The servo itself is changed in the Config tab, and the joint's allowed range in the Servo tab. The range is saved in smabo-mcu, and every command is kept within it.

The range cannot exceed ±`actuation_range`/2. If a value beyond it is saved, smabo-mcu corrects it to that end value.

### Servos (`servos`)

All servos, including neck, hands and arm, are managed together (@tbl-k31).

| Key | Type | Default | Description |
|---|---|---|---|
| `servos.driver` | string | `"pca9685"` | Servo driver (`servo_<name>.py`). To change it per joint, `servos.joints.<name>.driver` |
| `servos.behavior` | string | `"random"` | `"manual"` / `"random"` |
| `servos.joints` | dict | @tbl-f71 | All servo definitions. `joint name → servo spec` |
| `servos.random_groups` | list | @tbl-g59 | Timing group definitions for random motion |
| `servos.joint_states_rate` | float | `20.0` | `/joint_states` sending rate (Hz). `0` turns it off |
| `servos.joints.<name>.mode` | string | None | `"velocity"` for a 360° servo. It turns at the speed in `/joint_command`, and the middle of the pulse range is stop. `max_speed` is the speed at the ends (deg/s) |

: Servos (`servos`) {#tbl-k31}

@tbl-f71 lists the default `servos.joints`.

| Key | Default |
|---|---|
| `servos.joints.left_hand` | ch=0, ±90°, max_speed=0 (instant) |
| `servos.joints.right_hand` | ch=1, ±90°, max_speed=0 (instant) |
| `servos.joints.head_pan` | ch=2, ±90°, max_speed=120 |
| `servos.joints.head_tilt` | ch=3, ±10°, max_speed=120 |
| `servos.joints.arm_joint_1` | ch=4, ±90°, max_speed=90 |
| `servos.joints.arm_joint_2` | ch=5, ±90°, max_speed=90 |
| `servos.joints.arm_joint_3` | ch=6, ±90°, max_speed=90 |
| `servos.joints.arm_joint_4` | ch=7, ±90°, max_speed=90 |

: Default `servos.joints` {#tbl-f71}

> The neck is pan (`head_pan`) and tilt (`head_tilt`). Beyond ±10° of tilt the neck parts hit each other, so the range is ±10°.
> To change the number of arm joints, add or remove `arm_joint_N` entries in `servos.joints`. Changing it with `POST /config` restarts the `servos` subsystem.

@tbl-g58 lists `servos.random_groups` (group definitions).

| Field | Type | Description |
|---|---|---|
| `name` | string | Group name (used in the task name `random_<name>`) |
| `joints` | list of string | Names of the servos in this group |
| `interval` | [float, float] | Range of waiting time between random firings (s). `[min, max]` |
| `saccade_prob` | float | Probability of a large, quick glance (saccade), 0–1 (default 0.18) |
| `drift` | float | Drift width (fraction of the range of motion, Gaussian step, default 0.07) |
| `center_pull` | float | Strength of the pull back to the neutral angle, 0–1 (default 0.12) |
| `drift_speed` | float | Drift speed (fraction of `max_speed`, default 0.4) |
| `long_pause_prob` | float | Probability of an occasional long rest (settle), 0–1 (default 0.22) |
| `saccade_spread` | float | Range looked at in saccades (fraction of the range of motion 0–1, centered on the neutral angle, default 0.76) |
| `step` | {joint name: [float, float]} | `[min, max]` of the angle moved at once (deg), per joint. Joints left out are not constrained |
| `main_sequence` | [float, float] | With `[a, b]`, the peak speed is a + b × angle (deg/s). It accelerates and then decelerates. Constant speed if omitted |
| `pause_on_command` | float | How long a joint that received an outside command (`/joint_trajectory`) rests after the last command (s). Default 3.0 |

: `servos.random_groups` (group definitions) {#tbl-g58}

@tbl-g59 lists the default `servos.random_groups`.

| Field | Value |
|---|---|
| `name` | `neck` |
| `joints` | `head_pan`, `head_tilt` |
| `interval` | `[1.0, 5.0]` |
| `step` | `head_pan`: `[3.0, 30.0]`, `head_tilt`: `[2.0, 6.0]` |
| `saccade_spread` | `0.4` |
| `drift` | `0.04` |
| `center_pull` | `0.15` |
| `main_sequence` | `[13.2, 1.27]` |

: Default `servos.random_groups` {#tbl-g59}

The neck's pan and tilt move together in the same group.

While the neck is moved by image-processing tracking or the Servo tab, random motion does not move those joints. `pause_on_command` seconds after the last command, it starts moving again from that position.

People turn their heads more left and right than up and down. So one move is 3–30° of pan and 2–6° of tilt. Tilt turns only ±10°, and moves smaller than 2° are hard to see.

Large looks around stay within 40% of the range around the neutral angle. Small moves are pulled back to the neutral angle. This keeps pan mostly within ±30°.

The speed matches how fast a head turns through the same angle (13.2 + 1.27 × angle, deg/s). It moves slowly at the start and just before stopping. The wait until the next move is 1–5 seconds.

> Items from `saccade_prob` on are for **tuning lifelike random motion** (all optional).
> Defaults apply when omitted. Saccades use the full `max_speed`, and drift uses `max_speed × drift_speed`.
> With `main_sequence`, it moves at that speed (times `drift_speed` when drifting), never exceeding `max_speed`.
> The neutral angle is `init_angle` (the center if outside the range of motion). Servos with `max_speed`=0 move smoothly at 120°/s in random mode.

**Example group setup**

```
neck  group: ["head_pan","head_tilt"]    — fires every 1.0–5.0 s
hands group: ["left_hand","right_hand"] — fires together every 2.0–5.0 s
```

> Servos not in any group move only by manual commands (`/joint_trajectory`).

### DC motors

> The defaults are for the **ESP32 (classic) DevKitC**. The 7 TB6612FNG control lines are assigned, **in the order printed on the board**,
> to the consecutive output-capable pads `32,33,25,26,27,14,12` on the left header,
> so a joined strip of jumper wires can be plugged in straight before being split. For the ESP32-S3, use the presets in `configs/`.

@tbl-h12 lists the DC motor settings.

| Key | Type | Default | Description |
|---|---|---|---|
| `dc.driver` | string | `"tb6612"` | Motor driver (`motor_<name>.py`) |
| `dc.pins.pwma` | int | `32` | Left motor PWM |
| `dc.pins.ain2` | int | `33` | Left motor IN2 |
| `dc.pins.ain1` | int | `25` | Left motor IN1 |
| `dc.pins.stby` | int | `26` | TB6612 STBY pin |
| `dc.pins.bin1` | int | `27` | Right motor IN1 |
| `dc.pins.bin2` | int | `14` | Right motor IN2 |
| `dc.pins.pwmb` | int | `12` | Right motor PWM |
| `dc.pwm_freq` | int | `1000` | PWM frequency (Hz) |
| `dc.drive` | str | `"diff"` | Kind of base (`drive_<name>.py`). Only `diff` (two wheels, left and right) exists now. Changing it restarts |
| `dc.max_linear` | float | `0.30` | Straight speed corresponding to duty 1.0 (m/s) |
| `dc.max_angular` | float | `1.50` | Turning speed corresponding to duty 1.0 (rad/s) |
| `dc.max_lateral` | float | `0.0` | Sideways speed limit (m/s). Only for bases that can move sideways (`LATERAL`). `0` means no sideways motion |
| `dc.min_turning_radius` | float | `0.0` | Radius of the smallest circle it can turn (m). Only for bases that cannot turn in place. `0` means it can turn in place |
| `dc.wheel_radius` | float | `0.030` | Wheel radius (m) |
| `dc.wheel_separation` | float | `0.130` | Distance between wheels (between tire centers, m) |
| `dc.trim` | float | `0.0` | Correction for left-right difference when going straight. Positive if it drifts right, negative if left (0.01 = 1 %). Rule of thumb: 0.13 × sideways offset (m) ÷ distance driven (m)². [Wheel speed control](/architecture/design/mcu-flows/#the-loop-sending-wheel-state-and-wheel-speed-control) |
| `dc.min_duty` | float | `0.0` | Lower limit of duty for a turning wheel (prevents stalling; `0` turns it off; open loop only) |
| `dc.start_duty` | float | `0.0` | Kick duty from a stop or when reversing (breaks static friction; `0` turns it off; open loop only) |
| `dc.kick_ms` | int | `150` | How long the kick lasts (ms) |
| `dc.speed_control` | bool | `true` | Use wheel speed control (PI) in `encoder_drive` |
| `dc.speed_kp` | float | `2.0` | Duty per 1 m/s of speed error |
| `dc.speed_ki` | float | `15.0` | Duty per 1 m of integrated error |
| `dc.speed_i_max` | float | `0.6` | Upper limit of the integral (the most duty it can output if an encoder fails) |
| `dc.brake` | bool | `true` | Stop with a short brake (`false` coasts to a stop) |
| `dc.invert_left` | bool | `false` | Reverse the left motor's direction |
| `dc.invert_right` | bool | `false` | Reverse the right motor's direction |
| `dc.cmd_timeout` | float | `0.5` | Dead-man timeout (s) |

: DC motors {#tbl-h12}

### Encoders / odometry

@tbl-e12 lists the encoder and odometry settings.

| Key | Type | Default | Description |
|---|---|---|---|
| `encoder.driver` | string | `"irq"` | Encoder driver (`encoder_<name>.py`) |
| `encoder.left.a` | int | `19` | Left encoder phase A pin |
| `encoder.left.b` | int | `21` | Left encoder phase B pin |
| `encoder.right.a` | int | `22` | Right encoder phase A pin |
| `encoder.right.b` | int | `23` | Right encoder phase B pin |
| `encoder.<wheel name>` | object | None | Per-wheel encoder (`a`, `b`) for bases that are not two-wheeled. The names are the base's `WHEELS`. The microcontroller sends `/odom` |
| `encoder.cpr` | int | `1440` | Counts per wheel revolution |
| `encoder.publish_rate` | float | `20.0` | Sending rate of `/odom` and the wheels' `/joint_states` (Hz). Also the speed control period |
| `encoder.odom_frame` | string | `"odom"` | odom's frame_id |
| `encoder.base_frame` | string | `"base_link"` | child_frame_id |
| `encoder.covariance.pose_xx` | float | `0.001` | x position variance (m²) |
| `encoder.covariance.pose_yy` | float | `0.001` | y position variance (m²) |
| `encoder.covariance.pose_aa` | float | `0.001` | yaw variance (rad²) |
| `encoder.covariance.twist_vv` | float | `0.001` | Linear velocity variance ((m/s)²) |
| `encoder.covariance.twist_ww` | float | `0.001` | Angular velocity variance ((rad/s)²) |

: Encoders / odometry {#tbl-e12}

> Items from `encoder.odom_frame` on are used in the `/odom` sent by the microcontroller (`odom.py`). They are also sent in `/mobile_robot_info`, and used by smabo-ros's `odom_source:=ros`.

### LiDAR

@tbl-m69 lists the LiDAR settings.

| Key | Type | Default | Description |
|---|---|---|---|
| `lidar.driver` | string | `"ld06"` | LiDAR driver (`lidar_<name>.py`) |
| `lidar.uart` | int | `2` | UART number |
| `lidar.rx` | int | `4` | The microcontroller's RX pin (connect the LiDAR's TX) |
| `lidar.tx` | int | `0` | The microcontroller's TX pin (not wired; set so the UART does not use its default TX pin) |
| `lidar.baud` | int | `230400` | Baud rate |
| `lidar.frame_id` | string | `"laser"` | frame_id of `/scan` (the same as the LiDAR frame in smabo_description) |
| `lidar.bins` | int | `360` | Number of `ranges` (1 bin ≈ 1°) |
| `lidar.range_min` | float | `0.05` | Minimum distance (m) |
| `lidar.range_max` | float | `12.0` | Maximum distance (m) |
| `lidar.clockwise` | bool | `true` | The LiDAR's angle is clockwise (LD06 / LD19 / YDLIDAR family) |
| `lidar.angle_offset` | float | `0.0` | Robot angle = (−raw angle if clockwise) + `angle_offset` (deg, counterclockwise positive). −90 if something in front shows up on the left (+90°) |
| `lidar.x`, `lidar.y` | float | None (0) | Position of the LiDAR seen from `base_link` (m). Written when mounted off center |
| `lidar.z` | float | None (0) | Height of the LiDAR above the floor (m) |
| `sensors.<name>` | object | None | Sensors you added (`driver`, `x`, `y`, `z`, `yaw_deg`, `pitch_deg`, `max_range` and so on). Items are in smabo-mcu's README |
| `batteries.<name>` | object | None | Batteries (`driver`, `pin`, `divider`, `full`, `empty`, `rate`). The name becomes `location` in `/battery_state` |
| `body` | object | None | Body size (`front`, `back`, `left`, `right`, in m from `base_link` to each edge). Written when changed |

: LiDAR {#tbl-m69}
