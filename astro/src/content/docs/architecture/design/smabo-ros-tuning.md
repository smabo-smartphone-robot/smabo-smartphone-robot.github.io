---
title: "Tuning smabo-ros"
description: "Why the Nav2 values were changed, and the basis for how the LiDAR and IMU are handled."
---

<div class="points">

**Summary**

- The Nav2 values were changed to suit smabo's weight and motors.
- The LiDAR takes about 0.1 seconds per turn, so the distortion while turning is corrected using time.
- The phone's IMU has little noise but needs a scale correction.

</div>

## Tuning Nav2 (for smabo)

These are the values in `smabo_navigation/config/nav2_params.yaml` changed to suit smabo's weight and motors (@tbl-e85).

| Item | Value | Reason |
|---|---|---|
| `FollowPath.rotate_to_goal_heading` | `true` | RotationShim turns in place to face the goal heading after arriving (leaving it to DWB took long at near-stopped low speed) |
| `FollowPath.max_angular_accel` | `10.0` | RotationShim outputs at most "current speed + acceleration ÷ frequency", so with 2.0 it gave only 0.2 rad/s from a stop and did not turn |
| `acc_lim_theta` / `decel_lim_theta` | `8.0` / `-8.0` | So DWB's search range reaches the minimum turning speed |
| `min_speed_xy` / `min_speed_theta` | `0.05` / `0.75` | Commands that are too slow only make the motors whine without moving. Only trajectories that exceed either one are candidates (OR) |
| `always_send_full_costmap` | `true` (global / local) | So the costmap does not look shifted even in displays that do not use the differences (`costmap_updates`) |
| velocity_smoother `feedback` | `OPEN_LOOP` | Smooth the commands as they are, without being dragged by the measured speed |

: Tuning Nav2 (for smabo) {#tbl-e85}

## LiDAR scan timing and correcting distortion while turning

The LiDAR takes about 0.1 seconds to measure one turn. If the robot turns in place at 1 rad/s, its heading changes about 6° during one turn,
so a single scan gets "twisted". Cartographer treats the i-th ray as measured at `stamp + i × time_increment`. It then
places each ray again at the pose of that moment from odometry (and the IMU), removing the twist. Two things are lined up for this (@tbl-f3).

| Where | What |
|---|---|
| smabo-mcu (`lidar_ld06.py`) | Orders the rays **in the order measured** (from the start of the turn = the LiDAR's raw angle 0). For a clockwise LiDAR, `angle_increment` is negative. `stamp` is the start of the turn, `time_increment = scan_time / bins` |
| smabo-ros (`clock_sync.py` in `server_bridge`) | Converts the microcontroller's clock (ms since startup) to ROS time. The time of receipt is not used as is |

: Who handles timing and distortion correction {#tbl-f3}

@fig-d55 shows the timing of one scan turn.

<pre class="mermaid">
sequenceDiagram
    participant L as LiDAR (clockwise)
    participant E as smabo-mcu
    participant R as server_bridge (via smabo-app)
    participant C as Cartographer

    Note over L,E: One turn (about 0.1 s): measured in order of raw angle 0° → 359°
    L-&gt;&gt;E: Points (UART)
    E-&gt;&gt;E: ranges[i] = distance at raw angle i° (in the order measured)
    E-&gt;&gt;R: /scan (stamp = start of the turn [microcontroller clock], time_increment, scan_time)
    Note over E,R: Wi-Fi delay: usually a few ms, occasionally close to 1 s
    R-&gt;&gt;R: Clock offset = min over the last 30 s of (receipt time − (stamp + scan_time))
    R-&gt;&gt;C: /scan (stamp = microcontroller stamp + clock offset)
    C-&gt;&gt;C: Time of ray i = stamp + i × time_increment; interpolate the pose and place it again
</pre>

: Timing of one scan turn {#fig-d55}

- **Why the time of receipt is not used**: Measured scan delays had a median of a few ms, but scans sometimes arrive in bunches: 50 ms at the 90th percentile, and up to 1 second. Stamping with the time of receipt would mean the scan was "measured at a different heading".
- **How the clock offset is found** (`ClockSync`): The "receipt time − send time" of the fastest-arriving message in the last 30 seconds is the clock offset. Drift in the microcontroller clock's rate (tens of ppm) is followed by the 30-second window, and when the microcontroller restarts and its clock goes back to 0 (a jump of 5 seconds or more), the offset is estimated again. In measurements, the converted stamp joined the end of the previous scan within 0.2 ms.
- **Simulator**: smabo-sim's LiDAR measures every direction at once, so `time_increment = 0` (no correction).

## Evaluating the phone's IMU (measured 2026-11-22)

Whether smabo-app's `/imu/data` (acceleration, angular velocity) can be used for SLAM's rotation estimate was checked on the real robot.
The reference was LiDAR scan matching (comparing stationary scans before and after turning, with a match error of 4–5 mm) (@tbl-h15).

| Item | Result |
|---|---|
| Rate, delay | About 20 Hz. The phone's clock was about 0.13 seconds ahead of the host (it has to be restamped on the receiving side) |
| At rest | Gyro mean almost 0, spread 0.0005–0.0015 rad/s (already corrected by the OS) |
| Mounting | Sideways, screen facing forward. The phone's x axis points straight up (acceleration +9.76 m/s²). Which way it is mounted can be told from the direction of gravity |
| Amount of rotation (actual +370° / −365°) | Gyro +383° / −385° (**+4%**), odometry +353° / −351° (**−4%**) |
| Agreement of turning speed | Correlation between gyro and odometry 0.99, time offset 0.02 seconds |

: Evaluating the phone's IMU (measured 2026-11-22) {#tbl-h15}

@fig-c55 shows the evaluation of the phone's IMU (measured 2026-11-22).

![Angles measured over one turn in place. Turning left: gyro 383°, LiDAR 370°, odometry 353°. Turning right: gyro 385°, LiDAR 365°, odometry 351°](/images/design/imu-turn.drawio.svg)

: Evaluating the phone's IMU (measured 2026-11-22) {#fig-c55}

> From the top, the bars are gyro, LiDAR (actual) and odometry. The gyro reads high and odometry low, and both can be corrected by a constant factor (about 0.96 and about 1.045).

The conclusions are:

- The phone's IMU has little noise and is usable, but needs a scale correction.
- The error during one scan (about 0.1 seconds) is about 0.3°, which scan matching can correct, so it was not the main cause of the map shifting when turning.
- The main causes are the [scan twist](#lidar-scan-timing-and-correcting-distortion-while-turning) and the turning speed. Turning more slowly during SLAM (for example around 0.5 rad/s) is expected to help (not verified).
