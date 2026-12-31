---
title: "Bill of materials"
description: "For each guide, the parts to print and the parts to buy, their quantities, and the amount of material."
---

<div class="points">

**Summary**

- Parts are kept per guide, split into parts to print and parts to buy, with quantities.
- Printing every part in the guides takes about 792 g including supports (about 0.79 of a 1 kg filament spool).
- Material amounts are values from the slicer, not the shapes' volumes.

</div>

## Parts to print

@tbl-hw05 lists the parts to print and the material for each guide.
The amounts include supports.
The neck includes the tilt.

| Guide | Parts (quantity) | Number of parts | Material | Basis |
|---|---|---|---|---|
| Base | `base` (4), `cover_back_bread_board`, `cover_smartphone_base`, `smartphone_long` (2), `smartphone_short` (2), `half_wall_plate` (6) | 16 | 249.7 g | Slicer values |
| Microcontroller | `bread_board_stopper_bottom_l`, `_r`, `bread_board_stopper`, `mini_bread_board_stand`, `pca9685_stopper_l`, `_r_bottom`, `_r_top` | 7 | 11.9 g | Slicer values |
| Head rotation | `tilt_holder_side`, `_top`, `_bottom`, `tilt_post`, `tilt_horn_lid`, `pan_plate_top`, `pan_stand_left`, `_right` | 8 | 199.8 g | Slicer values |
| Arm | `sg90_1_L`, `_R`, `sg90_2`, the male and female `sg90_3` to `sg90_5`, `sg90_5_hand`, `pca9685_stopper_l`, `pca9685_stopper_r_top` (2) | 13 | 93.5 g | Slicer values |
| Hand | `sg90_plate_1` (2), `sg90_plate_2` (2), `sg90_base` (2), `arm_hand` (2) | 8 | 105.2 g | Slicer values |
| Mobile robot | `dc_motor_caster`, `tt_motor_bottom`, `tt_motor_stopper1` (2), `tt_motor_stopper2_LR` | 5 | 54.0 g | Slicer values |
| Encoder mobile robot | `DG1D-E_bottom`, `DG01D-E_stopper1_L`, `_R`, `DG01D-E_stopper2_LR` | 4 | 43.5 g | Slicer values |
| Navigation | `ld19_base`, `ld19_stopper1`, `ld19_stopper2` | 3 | 34.1 g | Slicer values |
| Total | | 64 | 791.7 g | Sum of the rows |

: Parts to print for each guide {#tbl-hw05}

Build either the mobile robot or the encoder mobile robot.
`in_base_plate_wire_hole` (13.9 g) in the microcontroller guide is optional and not counted.

The material amounts are from slicing each part on its own in OrcaSlicer 2.5.4.
The settings are the conditions in [Material and printing](/architecture/design/hardware-print/).
The orientation is the one in the guide images.
Failed prints, brims and purges are not included.

The 1 kg filament spool is the de facto standard ([Fabbaloo](https://www.fabbaloo.com/2015/08/do-we-need-ultra-large-3d-printer-filament-spools)).
All the parts fit on one spool, with little left over.

## Parts to buy

@tbl-hw06 lists the parts to buy for each guide.
Shops and model numbers are in each guide's table.

| Guide | Parts (quantity) | Basis |
|---|---|---|
| Base | A smartphone (one you have) | The base guide's table |
| Microcontroller | ESP32-DevKitC, 6-hole breadboard (SAD101), jumper wires, battery box (4×AA) and battery snap, rechargeable AA batteries (4) and charger, PCA9685, mini breadboard, TB6612FNG | The microcontroller guide's table |
| Head rotation | MG996R (2) | The head rotation guide's table |
| Arm | SG90 (4) | The arm guide's table |
| Hand | SG90 (2) | The hand guide's table |
| Mobile robot | TT motor and tire, Dokodemo Caster S | The mobile robot guide's table |
| Encoder mobile robot | DG01D-E (2) | The encoder mobile robot guide's table |
| Navigation | LD19, breadboard and JST-ZHR cable | The navigation guide's table |

: Parts to buy for each guide {#tbl-hw06}

The PCA9685 is needed only for the guides that use servos, and the TB6612FNG only for the base-with-wheels guides.
Parts attach by snapping in, without tools (as the README says).
