---
title: "Appendix: algorithms and formulas"
description: "The algorithms and formulas used on the pages of the design document."
---

<div class="points">

**Summary**

- The other pages give only the names of the methods used; the formulas and rules are gathered here.
- It covers the calculations in smabo-app (the server), smabo-mcu and smabo-web.

</div>

## The phone IMU's orientation (complementary filter)

Used by `sensor_service.dart` in [smabo-app](/architecture/design/app/#the-phone-imus-orientation).

1. Add the gyro value × the time since the previous value to roll, pitch and yaw (nothing is added when more than 1 second has passed).
2. Find the direction of gravity from the acceleration. Roll = atan2(ay, az), pitch = atan2(−ax, √(ay² + az²)).
3. Blend roll and pitch at 0.98 of the value from the gyro and 0.02 of the direction of gravity.

Yaw has nothing to blend with, so the gyro is only added. It drifts slowly over time.

## Calculating distance traveled (odometry)

smabo-mcu's `odom.py` works it out from the left and right wheel speeds v<sub>L</sub>, v<sub>R</sub> and the measured time dt. The server does not calculate it; it delivers the `/odom` sent by the device ([smabo-app](/architecture/design/app/#distance-traveled-odometry)).

```text
dL = vL × dt,  dR = vR × dt
d  = (dL + dR) / 2               distance moved
dθ = (dR − dL) / wheel spacing   angle turned
x += d × cos(θ + dθ / 2)
y += d × sin(θ + dθ / 2)
θ  = θ + dθ, wrapped into −π to π
```

- The movement is added as if made in the heading halfway through the turn (θ + dθ / 2).
- The wheel spacing is `dc.wheel_separation` in the settings on smabo-mcu, and the value in `/mobile_robot_info` on smabo-ros, or 0.13 m if absent.
- smabo-ros multiplies the change in the wheel angles in `/joint_states` by the wheel radius and divides by the time difference to get vL and vR (`WheelAngles`).
- The speeds in `/odom` are d / dt and dθ / dt. The covariance is `encoder.covariance` in the settings (0.001 if absent), and directions not measured (z, roll, pitch, and sideways speed for bases that do not move sideways) are set to 10⁶.
- smabo-protocol's `odometry_cases.json` checks that smabo-mcu and smabo-ros (`odom_source:=ros`) give the same answer.

## Calculating how to move the arm's tip (inverse kinematics)

The LLM tool `move_arm` moves the tip by amounts like "5 cm forward", and `move_arm_to` moves it to a position seen from the robot. The server's `arm.dart` works out the joint angles from the shape the device announced in `arms` of `/joint_info`.
So the same tools move any arm. When no orientation is given, only the tip's position is solved (@fig-g17).

<pre class="mermaid">
flowchart TD
  A["Goal = current tip + amount to move"] --> B["Solve from the current angles"]
  B --> C{"Within 1 mm?"}
  C -- Yes --> F["Solve the path where the tip<br/>moves straight, every 5 mm"]
  C -- No --> D["Solve again from 24 random<br/>sets of angles; of those that reach,<br/>take the one closest to the current angles"]
  D --> E{"Within 1 cm?"}
  E -- No --> X["Refuse<br/>(return the nearest<br/>reachable point)"]
  E -- Yes --> F
  F --> G{"Every point solved,<br/>no big turn at once,<br/>not into the body?"}
  G -- Yes --> OK1["Move straight"]
  G -- No --> H["A path that moves every joint<br/>toward its goal angle at the same rate"]
  H --> I{"Into the body?"}
  I -- No --> OK2["Move along that path"]
  I -- Yes --> X2["Refuse"]
</pre>

: Flow of the calculation for moving the tip {#fig-g17}

@tbl-f48 lists the rules for calculating how to move the tip.

| Rule | Value |
|---|---|
| How it is solved | Find how the tip's position changes with each joint (the Jacobian J) by moving each a little, and correct the angles with (J Jᵀ + λI) y = e, Δq = Jᵀ y (damped least squares; λ = 10⁻⁵, e is the error to the goal) |
| One correction | The error to the goal is shrunk to at most 2 cm before use. Joints move at most 0.3 rad each time, within their range |
| When to stop | When closer than 0.1 mm, after 150 times, or after 15 times without improving |
| Straight path | Solve points every 5 mm in order, and give up on straight if the error exceeds 2 mm or one point turns more than 0.35 rad (because it would jump to another arm configuration) |
| Into the body | Whether the lines joining the joints enter the boxes in `keep_out` of `arms` (checked at points dividing each line into 8). If already inside, only moves that get out are allowed |
| Prismatic joints | When comparing how far things moved, 1 cm counts as 0.1 rad |

: Rules for calculating how to move the tip {#tbl-f48}

### Orientation of the tip

Whether the tip's orientation can be chosen depends on the number of arm joints (excluding the gripper) (@tbl-p26).

| Rule | Value | Basis |
|---|---|---|
| Orientation that can be chosen | None with 3 or fewer. With 4 or 5, the pointing direction (`point`); with 6 or more, also the twist around it (`twist_deg`) | 3 are used for position, and the remaining joints decide orientation |
| Pointing direction | `approach` in `arms` (the direction the fingers extend in the tip's coordinates). If absent, the direction of the last step's `xyz` | In many arms, the fingers extend in the direction of the last step |
| How it is solved | Add 3 rows for the pointing direction (and 3 rows for the side direction if twisted) to the 3 rows for position, and solve with the same damped least squares. For orientation, 1 rad counts as 0.1 m | Matches position and orientation at once |
| When to refuse | Solve from the current angles and 32 random sets of angles. Refuse if none is within 1 cm in position and 3° in orientation | With 4 or 5 axes, that orientation is impossible in some places |
| Path | Solve the straight path while turning the pointing direction a little at a time. If that fails, move the joints at the same rate | The same as for position only |

: Orientation of the tip {#tbl-p26}

## Wheel speeds and duty

Used by `WheelDrive` in [the microcontroller's driving control](/architecture/design/mcu-flows/#driving-control-cmd_vel).

```text
v_l = v − ω × wheel spacing / 2
v_r = v + ω × wheel spacing / 2
```

v is the forward speed (`linear.x`), and ω the turning speed (`angular.z`).
In open loop (`dc_drive`), v_l and v_r are divided by `_full_duty_speed()` to get the duty (with `min_duty` and `start_duty` applied).

`_full_duty_speed()` is the wheel speed that corresponds to duty 1.0 (`max_linear + max_angular × wheel_separation / 2`).
Both the conversion to duty in open loop and the feedforward of speed control use this value.

## Wheel speed control (PI control)

[The microcontroller's wheel speed control](/architecture/design/mcu-flows/#the-loop-sending-wheel-state-and-wheel-speed-control) decides the duty for each wheel from the measured wheel speed.

```text
duty = ff × target + kp × error + I
I   += ki × error × dt
```

@tbl-f98 lists wheel speed control (`encoder_drive` with `dc.speed_control`).

| Item | Description |
|---|---|
| Feedforward | `ff = 1 / _full_duty_speed()` (the same mapping as open loop). The integral only makes up for friction and battery voltage |
| Upper limit of the integral | `dc.speed_i_max`. Even if an encoder breaks, the wheel does not go full speed |
| Lower limit of the integral | It does not build up enough to cancel the feedforward (so it does not build up the wrong way and delay starting) |
| Lower limit of the output | It never turns against the target and never goes to 0 (minimum 0.01). Prevents repeated braking and kicking |
| Starting | A wheel that was stopped or reverses starts turning with feedforward + the friction learned last time, without waiting for the next measurement |
| Stopping | A wheel whose target is almost 0 (under 1e-4 m/s) brakes. The integral at that moment is remembered as friction |
| Not used | `min_duty`, `start_duty` and kicks are not used during speed control |
| Correcting left-right differences (`dc.trim`) | Corrects drifting to one side when going straight. During speed control it multiplies the measured left and right speeds (`v_l × (1 + trim)`, `v_r × (1 − trim)`). If the left is measured as faster, the control slows the left, so drifting right needs a positive value. In open loop it multiplies the duty (`v_l × (1 − trim)`, `v_r × (1 + trim)`) |

: Wheel speed control (`encoder_drive` with `dc.speed_control`) {#tbl-f98}

## Following with image processing (PID)

Used in how [image processing](/architecture/design/vision/) follows things.

- **neck → `/joint_trajectory`**: The errors `pan = atan2(y, x)` and `tilt = atan2(z, hypot(x, y))` go through PID. The signs are set by `pan_sign` / `tilt_sign`. The angle added to the current joint angle is sent
- **drive → `/cmd_vel`**:
  - Turning: a PID that drives the sideways offset from the image center `u_n` (−1 to 1) to 0 decides `angular.z`.
  - Forward and back: a PID that brings the apparent size `sqrt(area fraction)` (roughly inversely proportional to distance) toward `sqrt(target_area_frac)` decides `linear.x`. It stops inside the dead zone `deadzone`.
  - It does not go forward while the target is far off center (`|u_n| > 0.5`). It stops when the target is lost.

The PID's integral and derivative are kept across frames, and reset when the target is lost for more than `lost_tolerance` frames.

## How the joystick responds

[smabo-web](/architecture/design/web/#how-the-joystick-responds) turns how far the stick is pushed, s (−1 to 1), into a fraction of the speed.

```text
0                          when |s| ≤ 0.1
sign(s) × ((|s| − 0.1) / 0.9)²  otherwise
```

For example, pushing 30 % gives about 5 % of the top speed, and 50 % about 20 %.
