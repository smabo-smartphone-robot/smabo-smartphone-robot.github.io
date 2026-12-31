---
title: "Parts, one by one"
description: "Shows the role and shape of each printed part in 3D."
---

<div class="points">

**Summary**

- Each part's role and use are described.
- Every part can be rotated in 3D in its printing orientation (the same as the guide images).
- Material amounts are measured in OrcaSlicer 2.5.4 in this orientation.

</div>

Parts are listed by the guide that uses them.
Each part has the following items.

- Description: the part's role and use.
- File: where the STL file is in smabo-hardware.
- Quantity: how many to print for that guide. Parts not used in a guide say "Only when needed".
- Material: the amount of filament used to print one part. In parentheses, how much of it is support.
- 3D view: the shape in its printing orientation (the same as the guide images). Drag to rotate, wheel to zoom. The grid is 10 mm.

Material amounts are values sliced in OrcaSlicer 2.5.4 under the conditions in [Material and printing](/architecture/design/hardware-print/).

## Base

The box, and the parts that hold the phone.

### base

A panel of the box.
Print 4 of the same part and fit them together into a box.

- File: `stl/base/base.stl`
- Quantity: 4
- Material: 20.31 g (support 1.74 g)

<p>
  <iframe src="/parts3d/view.html?p=base/base.stl" title="3D view of base"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_back_bread_board

The cover that closes the back of the box.

- File: `stl/base/cover_back_bread_board.stl`
- Quantity: 1
- Material: 43.0 g (support 19.45 g)

<p>
  <iframe src="/parts3d/view.html?p=base/cover_back_bread_board.stl" title="3D view of cover_back_bread_board"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_smartphone_base

The plate the phone sits on.

- File: `stl/smart_phone/cover_smartphone_base.stl`
- Quantity: 1
- Material: 44.19 g (support 7.1 g)

<p>
  <iframe src="/parts3d/view.html?p=smart_phone/cover_smartphone_base.stl" title="3D view of cover_smartphone_base"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### smartphone_long_width_75_height_11

Holds the phone's long side.
Resize it to fit your phone before printing.

- File: `stl/smart_phone/smartphone_long_width_75_height_11.stl`
- Quantity: 2
- Material: 6.75 g (support 0.72 g)

<p>
  <iframe src="/parts3d/view.html?p=smart_phone/smartphone_long_width_75_height_11.stl" title="3D view of smartphone_long_width_75_height_11"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### smartphone_short_width_37_height_11

Holds the phone's short side.
Resize it to fit your phone before printing.

- File: `stl/smart_phone/smartphone_short_width_37_height_11.stl`
- Quantity: 2
- Material: 2.96 g (support 0.28 g)

<p>
  <iframe src="/parts3d/view.html?p=smart_phone/smartphone_short_width_37_height_11.stl" title="3D view of smartphone_short_width_37_height_11"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### half_wall_plate

A plate that covers a hole in a face of the box.
Two of these cover one hole.
The second one is attached rotated 180 degrees.

- File: `stl/base/half_wall_plate.stl`
- Quantity: 6
- Material: 10.44 g (no support)

<p>
  <iframe src="/parts3d/view.html?p=base/half_wall_plate.stl" title="3D view of half_wall_plate"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## Microcontroller

Parts that attach the breadboard and the servo driver to the box.

### bread_board_stopper_bottom_l

Holds the breadboard in place.

- File: `stl/base/bread_board_stopper_bottom_l.stl`
- Quantity: 1
- Material: 0.88 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=base/bread_board_stopper_bottom_l.stl" title="3D view of bread_board_stopper_bottom_l"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### bread_board_stopper_bottom_r

Holds the breadboard in place.

- File: `stl/base/bread_board_stopper_bottom_r.stl`
- Quantity: 1
- Material: 0.88 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=base/bread_board_stopper_bottom_r.stl" title="3D view of bread_board_stopper_bottom_r"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### bread_board_stopper

Holds the breadboard in place.

- File: `stl/base/bread_board_stopper.stl`
- Quantity: 1
- Material: 0.35 g (support 0.01 g)

<p>
  <iframe src="/parts3d/view.html?p=base/bread_board_stopper.stl" title="3D view of bread_board_stopper"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mini_bread_board_stand

A stand for the mini breadboard.
The mini breadboard is stuck on with the adhesive tape on its back.

- File: `stl/base/mini_bread_board_stand.stl`
- Quantity: 1
- Material: 6.34 g (support 0.23 g)

<p>
  <iframe src="/parts3d/view.html?p=base/mini_bread_board_stand.stl" title="3D view of mini_bread_board_stand"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pca9685_stopper_l

Holds the servo driver (PCA9685) in place.
When building the arm, it is also used to move the PCA9685 to the top of the box.

- File: `stl/base/pca9685_stopper_l.stl`
- Quantity: 1
- Material: 2.37 g (support 0.14 g)

<p>
  <iframe src="/parts3d/view.html?p=base/pca9685_stopper_l.stl" title="3D view of pca9685_stopper_l"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pca9685_stopper_r_bottom

Holds the servo driver (PCA9685) in place.

- File: `stl/base/pca9685_stopper_r_bottom.stl`
- Quantity: 1
- Material: 0.55 g (support 0.09 g)

<p>
  <iframe src="/parts3d/view.html?p=base/pca9685_stopper_r_bottom.stl" title="3D view of pca9685_stopper_r_bottom"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pca9685_stopper_r_top

Holds the servo driver (PCA9685) in place.
When building the arm, two are used to move the PCA9685 to the top of the box.

- File: `stl/base/pca9685_stopper_r_top.stl`
- Quantity: 1
- Material: 0.63 g (support 0.1 g)

<p>
  <iframe src="/parts3d/view.html?p=base/pca9685_stopper_r_top.stl" title="3D view of pca9685_stopper_r_top"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### in_base_plate_wire_hole

A part that can be used as a divider inside the box.
You do not have to make it.

- File: `stl/base/in_base_plate_wire_hole.stl`
- Quantity: 1
- Material: 13.91 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=base/in_base_plate_wire_hole.stl" title="3D view of in_base_plate_wire_hole"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## Head rotation

Parts that turn the neck left and right (pan) and up and down (tilt). The servos are MG996R.

### pan_stand_left

Holds the pan MG996R in place.
It holds it together with `pan_stand_right`.

- File: `stl/neck/mg996r/pan_stand_left.stl`
- Quantity: 1
- Material: 46.81 g (support 7.09 g)

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/pan_stand_left.stl" title="3D view of pan_stand_left"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pan_stand_right

Holds the pan MG996R in place.
It holds it together with `pan_stand_left`.

- File: `stl/neck/mg996r/pan_stand_right.stl`
- Quantity: 1
- Material: 47.91 g (support 7.89 g)

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/pan_stand_right.stl" title="3D view of pan_stand_right"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### pan_plate_top

Fits over the pan MG996R from above and onto its horn.

- File: `stl/neck/mg996r/pan_plate_top.stl`
- Quantity: 1
- Material: 12.59 g (support 1.01 g)

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/pan_plate_top.stl" title="3D view of pan_plate_top"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_holder_top

Holds the tilt MG996R down from above.
Together with `tilt_holder_bottom`, it clamps the servo from above and below to set its position.

- File: `stl/neck/mg996r/tilt_holder_top.stl`
- Quantity: 1
- Material: 11.14 g (support 1.37 g)

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_holder_top.stl" title="3D view of tilt_holder_top"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_holder_bottom

Supports the tilt MG996R from below.

- File: `stl/neck/mg996r/tilt_holder_bottom.stl`
- Quantity: 1
- Material: 26.01 g (support 2.15 g)

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_holder_bottom.stl" title="3D view of tilt_holder_bottom"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_holder_side

A part beside the neck that carries the battery stand.

- File: `stl/neck/mg996r/tilt_holder_side.stl`
- Quantity: 1
- Material: 24.0 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_holder_side.stl" title="3D view of tilt_holder_side"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_post

Fits onto the tilt servo's horn and supports the neck.
It has a recess the horn fits into snugly.
There is also a post on the left, so the neck is supported on both sides.

- File: `stl/neck/mg996r/tilt_post.stl`
- Quantity: 1
- Material: 28.51 g (support 10.58 g)

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_post.stl" title="3D view of tilt_post"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tilt_horn_lid

A lid that closes the recess of `tilt_post` from above.
It keeps the horn from coming off upward.
Its three 5 mm pins fit into the holes of `tilt_post`.

- File: `stl/neck/mg996r/tilt_horn_lid.stl`
- Quantity: 1
- Material: 2.78 g (support 0.54 g)

<p>
  <iframe src="/parts3d/view.html?p=neck/mg996r/tilt_horn_lid.stl" title="3D view of tilt_horn_lid"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## Arm

Parts for an arm using 4 SG90s.

### sg90_1_L

Holds the base SG90 and attaches it to the box.

- File: `stl/arm/sg90/sg90_1_L.stl`
- Quantity: 1
- Material: 17.08 g (support 2.86 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_1_L.stl" title="3D view of sg90_1_L"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_1_R

Holds the base SG90 and attaches it to the box.

- File: `stl/arm/sg90/sg90_1_R.stl`
- Quantity: 1
- Material: 16.98 g (support 2.69 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_1_R.stl" title="3D view of sg90_1_R"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_2

Fits over the base SG90 from above and onto its horn.

- File: `stl/arm/sg90/sg90_2.stl`
- Quantity: 1
- Material: 8.99 g (support 0.3 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_2.stl" title="3D view of sg90_2"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_3_concave

Combined with `sg90_3_convex` to make the arm body.

- File: `stl/arm/sg90/sg90_3_concave.stl`
- Quantity: 1
- Material: 7.07 g (support 1.69 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_3_concave.stl" title="3D view of sg90_3_concave"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_3_convex

Combined with `sg90_3_concave` to make the arm body.

- File: `stl/arm/sg90/sg90_3_convex.stl`
- Quantity: 1
- Material: 7.31 g (support 1.76 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_3_convex.stl" title="3D view of sg90_3_convex"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_4_concave

Combined with `sg90_4_convex` to make the arm body.

- File: `stl/arm/sg90/sg90_4_concave.stl`
- Quantity: 1
- Material: 13.65 g (support 5.48 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_4_concave.stl" title="3D view of sg90_4_concave"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_4_convex

Combined with `sg90_4_concave` to make the arm body.

- File: `stl/arm/sg90/sg90_4_convex.stl`
- Quantity: 1
- Material: 7.87 g (support 0.09 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_4_convex.stl" title="3D view of sg90_4_convex"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_5_concave

Combined with `sg90_5_convex` to make the arm body.

- File: `stl/arm/sg90/sg90_5_concave.stl`
- Quantity: 1
- Material: 7.11 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_5_concave.stl" title="3D view of sg90_5_concave"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_5_convex

Combined with `sg90_5_concave` to make the arm body.

- File: `stl/arm/sg90/sg90_5_convex.stl`
- Quantity: 1
- Material: 14.79 g (support 4.76 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_5_convex.stl" title="3D view of sg90_5_convex"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_5_hand

A part attached after building the arm body.

- File: `stl/arm/sg90/sg90_5_hand.stl`
- Quantity: 1
- Material: 1.1 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=arm/sg90/sg90_5_hand.stl" title="3D view of sg90_5_hand"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## Hand

A hand moved by an SG90, one on each side.

### sg90_plate_1

Holds an SG90 and attaches it to the box.

- File: `stl/hand/sg90/sg90_plate_1.stl`
- Quantity: 2
- Material: 13.99 g (support 1.72 g)

<p>
  <iframe src="/parts3d/view.html?p=hand/sg90/sg90_plate_1.stl" title="3D view of sg90_plate_1"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_plate_2

Holds an SG90 and attaches it to the box.

- File: `stl/hand/sg90/sg90_plate_2.stl`
- Quantity: 2
- Material: 13.97 g (support 1.71 g)

<p>
  <iframe src="/parts3d/view.html?p=hand/sg90/sg90_plate_2.stl" title="3D view of sg90_plate_2"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### sg90_base

Fits over an SG90 from above and onto its horn.

- File: `stl/hand/sg90/sg90_base.stl`
- Quantity: 2
- Material: 8.99 g (support 0.3 g)

<p>
  <iframe src="/parts3d/view.html?p=hand/sg90/sg90_base.stl" title="3D view of sg90_base"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### arm_hand

The hand parts.
One is used for each of the left and right hands.

- File: `stl/hand/sg90/arm_hand.stl`
- Quantity: 2
- Material: 17.3 g (support 1.15 g)

<p>
  <iframe src="/parts3d/view.html?p=hand/sg90/arm_hand.stl" title="3D view of arm_hand"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## Mobile robot

Parts for a base driven by TT motors.

### dc_motor_caster

A part the caster is stuck to.
Also used in the encoder mobile robot.

- File: `stl/mobile_robot/dc_motor_caster.stl`
- Quantity: 1
- Material: 4.61 g (support 0.21 g)

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/dc_motor_caster.stl" title="3D view of dc_motor_caster"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tt_motor_bottom

The bottom plate the TT motors attach to.

- File: `stl/mobile_robot/tt_motor/tt_motor_bottom.stl`
- Quantity: 1
- Material: 30.3 g (support 11.0 g)

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/tt_motor/tt_motor_bottom.stl" title="3D view of tt_motor_bottom"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tt_motor_stopper1

Holds a TT motor to `tt_motor_bottom`.

- File: `stl/mobile_robot/tt_motor/tt_motor_stopper1.stl`
- Quantity: 2
- Material: 4.39 g (support 0.18 g)

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/tt_motor/tt_motor_stopper1.stl" title="3D view of tt_motor_stopper1"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### tt_motor_stopper2_LR

Holds a TT motor to `tt_motor_bottom`.

- File: `stl/mobile_robot/tt_motor/tt_motor_stopper2_LR.stl`
- Quantity: 1
- Material: 10.33 g (support 1.27 g)

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/tt_motor/tt_motor_stopper2_LR.stl" title="3D view of tt_motor_stopper2_LR"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## Encoder mobile robot

Parts for a base driven by motors with encoders (DG01D-E).

### DG1D-E_bottom

The bottom plate the DG01D-E motors attach to.

- File: `stl/mobile_robot/DG01D-E/DG1D-E_bottom.stl`
- Quantity: 1
- Material: 30.21 g (support 12.66 g)

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/DG01D-E/DG1D-E_bottom.stl" title="3D view of DG1D-E_bottom"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### DG01D-E_stopper1_L

Holds the left DG01D-E in place.

- File: `stl/mobile_robot/DG01D-E/DG01D-E_stopper1_L.stl`
- Quantity: 1
- Material: 2.85 g (support 0.07 g)

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/DG01D-E/DG01D-E_stopper1_L.stl" title="3D view of DG01D-E_stopper1_L"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### DG01D-E_stopper1_R

Holds the right DG01D-E in place.

- File: `stl/mobile_robot/DG01D-E/DG01D-E_stopper1_R.stl`
- Quantity: 1
- Material: 2.85 g (support 0.07 g)

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/DG01D-E/DG01D-E_stopper1_R.stl" title="3D view of DG01D-E_stopper1_R"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### DG01D-E_stopper2_LR

Holds the left and right DG01D-E in place.

- File: `stl/mobile_robot/DG01D-E/DG01D-E_stopper2_LR.stl`
- Quantity: 1
- Material: 7.62 g (support 0.22 g)

<p>
  <iframe src="/parts3d/view.html?p=mobile_robot/DG01D-E/DG01D-E_stopper2_LR.stl" title="3D view of DG01D-E_stopper2_LR"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## Navigation

A part that carries the LiDAR (LD19).

### ld19_base

The base for the LD19.

- File: `stl/lidar/ld19/ld19_base.stl`
- Quantity: 1
- Material: 28.92 g (support 3.74 g)

<p>
  <iframe src="/parts3d/view.html?p=lidar/ld19/ld19_base.stl" title="3D view of ld19_base"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### ld19_stopper1

Holds the LD19 in place.

- File: `stl/lidar/ld19/ld19_stopper1.stl`
- Quantity: 1
- Material: 3.82 g (support 0.97 g)

<p>
  <iframe src="/parts3d/view.html?p=lidar/ld19/ld19_stopper1.stl" title="3D view of ld19_stopper1"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### ld19_stopper2

Holds the LD19 in place.

- File: `stl/lidar/ld19/ld19_stopper2.stl`
- Quantity: 1
- Material: 1.35 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=lidar/ld19/ld19_stopper2.stl" title="3D view of ld19_stopper2"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## Parts not used in the guides

Parts listed in the README's parts list but not used in the guides.

### smabo_base

The shape as assembled.
It is here for checking the assembly, not for printing.

- File: `stl/assembly/smabo_base.stl`
- Quantity: Only when needed
- Material: 249.98 g (support 95.6 g)

<p>
  <iframe src="/parts3d/view.html?p=assembly/smabo_base.stl" title="3D view of smabo_base"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### base_old

The box panel before its shape was changed a lot.
Kept so that people who built the previous version can print the same part again.

- File: `stl/base/base_old.stl`
- Quantity: Only when needed
- Material: 160.9 g (support 76.54 g)

<p>
  <iframe src="/parts3d/view.html?p=base/base_old.stl" title="3D view of base_old"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### in_base_plate_template

The starting shape for making a new part that attaches inside the box.

- File: `stl/base/in_base_plate_template.stl`
- Quantity: Only when needed
- Material: 13.16 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=base/in_base_plate_template.stl" title="3D view of in_base_plate_template"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mobile_battery_case_partition

The divider of the mobile battery box.

- File: `stl/battery_box/mobile_battery_case_partition.stl`
- Quantity: Only when needed
- Material: 7.58 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=battery_box/mobile_battery_case_partition.stl" title="3D view of mobile_battery_case_partition"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mobile_battery_cover_template

The starting shape of the mobile battery box cover.

- File: `stl/battery_box/mobile_battery_cover_template.stl`
- Quantity: Only when needed
- Material: 16.44 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=battery_box/mobile_battery_cover_template.stl" title="3D view of mobile_battery_cover_template"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mobile_battery_cover_length_plus_7.5mm

The mobile battery box cover, 7.5 mm longer.

- File: `stl/battery_box/mobile_battery_cover_length_plus_7.5mm.stl`
- Quantity: Only when needed
- Material: 24.38 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=battery_box/mobile_battery_cover_length_plus_7.5mm.stl" title="3D view of mobile_battery_cover_length_plus_7.5mm"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### mobile_battery_cover_length_plus_15mm

The mobile battery box cover, 15 mm longer.

- File: `stl/battery_box/mobile_battery_cover_length_plus_15mm.stl`
- Quantity: Only when needed
- Material: 26.89 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=battery_box/mobile_battery_cover_length_plus_15mm.stl" title="3D view of mobile_battery_cover_length_plus_15mm"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_camera_stand_bottom

A stand for the Raspberry Pi camera module.

- File: `stl/camera/raspi_camera/raspi_camera_stand_bottom.stl`
- Quantity: Only when needed
- Material: 22.76 g (support 0.48 g)

<p>
  <iframe src="/parts3d/view.html?p=camera/raspi_camera/raspi_camera_stand_bottom.stl" title="3D view of raspi_camera_stand_bottom"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_camera_stand_front

A stand for the Raspberry Pi camera module.

- File: `stl/camera/raspi_camera/raspi_camera_stand_front.stl`
- Quantity: Only when needed
- Material: 29.84 g (support 6.79 g)

<p>
  <iframe src="/parts3d/view.html?p=camera/raspi_camera/raspi_camera_stand_front.stl" title="3D view of raspi_camera_stand_front"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### rp_lidar_a1_stand

A stand for a LiDAR (RPLIDAR A1M8).

- File: `stl/lidar/a1m8/rp_lidar_a1_stand.stl`
- Quantity: Only when needed
- Material: 38.69 g (support 8.22 g)

<p>
  <iframe src="/parts3d/view.html?p=lidar/a1m8/rp_lidar_a1_stand.stl" title="3D view of rp_lidar_a1_stand"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_magsage

A part for a MagSafe-compatible mount.

- File: `stl/magsafe/cover_magsage.stl`
- Quantity: Only when needed
- Material: 50.91 g (support 15.35 g)

<p>
  <iframe src="/parts3d/view.html?p=magsafe/cover_magsage.stl" title="3D view of cover_magsage"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_stand

A stand for the Raspberry Pi.

- File: `stl/raspi/raspi_stand.stl`
- Quantity: Only when needed
- Material: 43.61 g (support 7.75 g)

<p>
  <iframe src="/parts3d/view.html?p=raspi/raspi_stand.stl" title="3D view of raspi_stand"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_stopper1

Holds the Raspberry Pi in place.

- File: `stl/raspi/raspi_stopper1.stl`
- Quantity: Only when needed
- Material: 0.52 g (support 0.02 g)

<p>
  <iframe src="/parts3d/view.html?p=raspi/raspi_stopper1.stl" title="3D view of raspi_stopper1"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_stopper2

Holds the Raspberry Pi in place.

- File: `stl/raspi/raspi_stopper2.stl`
- Quantity: Only when needed
- Material: 0.61 g (support 0.03 g)

<p>
  <iframe src="/parts3d/view.html?p=raspi/raspi_stopper2.stl" title="3D view of raspi_stopper2"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### raspi_top_plate

The plate above the Raspberry Pi.

- File: `stl/raspi/raspi_top_plate.stl`
- Quantity: Only when needed
- Material: 20.71 g (support 0.21 g)

<p>
  <iframe src="/parts3d/view.html?p=raspi/raspi_top_plate.stl" title="3D view of raspi_top_plate"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### poll_25mm

A 25 mm post used for the Raspberry Pi parts.

- File: `stl/raspi/poll_25mm.stl`
- Quantity: Only when needed
- Material: 0.95 g (support 0.09 g)

<p>
  <iframe src="/parts3d/view.html?p=raspi/poll_25mm.stl" title="3D view of poll_25mm"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_template

The starting shape for making a new part that attaches to a face.
It has only the insert that fits the box's holes.

- File: `stl/template/cover_template.stl`
- Quantity: Only when needed
- Material: 37.9 g (support 0.0 g)

<p>
  <iframe src="/parts3d/view.html?p=template/cover_template.stl" title="3D view of cover_template"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_back_template

The starting shape for making a new part that attaches to the back.

- File: `stl/template/cover_back_template.stl`
- Quantity: Only when needed
- Material: 42.73 g (support 8.02 g)

<p>
  <iframe src="/parts3d/view.html?p=template/cover_back_template.stl" title="3D view of cover_back_template"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

### cover_back_depth_5_template

A 5 mm thick starting shape for parts that attach to the back.

- File: `stl/template/cover_back_depth_5_template.stl`
- Quantity: Only when needed
- Material: 53.06 g (support 11.65 g)

<p>
  <iframe src="/parts3d/view.html?p=template/cover_back_depth_5_template.stl" title="3D view of cover_back_depth_5_template"
          loading="lazy"
          style="width:100%; height:360px; max-height:70vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>
