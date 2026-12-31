---
title: "3D-printed parts"
description: "The thinking behind the shapes of the box, the face parts and the neck parts."
---

<div class="points">

**Summary**

- The box is made of four identical plates snapped together, and features are added with parts attached to its faces.
- Face parts seen from outside are shaped so the inside cannot be seen, and only the bottom parts have large cutouts.
- The neck tilt is made to work with the default plates as they are, by fitting the shapes of the inner parts.

</div>

## Box

The box is made by snapping together four plates of the same shape (`base.stl`).
@tbl-w01 lists the thinking behind the box's shape.

| Decision | Reason | Basis |
|---|---|---|
| The box is split into four plates rather than made in one piece | Just swapping plates rebuilds it into other robot shapes | The decision to put extensibility first |
| A 66×62 mm square hole in the middle of each plate | Uses less material and leaves room for the neck parts to pass | The assembly file confirmed the inner parts do not collide when the neck moves |
| A ring is kept around the 5 mm holes at the hole's four corners | So the holes for attaching outer parts are not lost | The corner holes are used to attach the face parts |

: Thinking behind the box's shape {#tbl-w01}

## Parts attached to the faces

Each face of the box gets a part for each feature.
Parts snap in with the pins on their back pushed into the plate's holes.
@tbl-w02 lists the thinking behind the face parts' shapes.

| Decision | Reason | Basis |
|---|---|---|
| Face parts seen from outside are shaped so the inside cannot be seen | So the inside of the robot is not visible from outside | Confirmed in the assembled shape that the inner parts cannot be seen from the top or sides |
| Bottom parts may have large holes | The bottom cannot be seen from outside, so material can be saved | `tt_motor_bottom` and `DG1D-E_bottom` have large square holes |
| Even with holes, keep the areas where other parts sit | So stoppers and casters do not float | Confirmed in every assembly that the stoppers and casters touch the plate |
| The insert of `padding_plate` is filled solid | It is a part for extension and the base for attaching other parts | The decision to put extensibility first |
| Faces with nothing attached are closed with two `half_wall_plate`s | One large plate for closing a face cracks | Plates 1 mm and 2 mm thick were printed and compared, and 2 mm was chosen |

: Thinking behind the face parts' shapes {#tbl-w02}

## Neck tilt

One MG996R servo tilts the neck up and down.
@tbl-w03 lists the thinking behind the neck parts' shapes.

| Decision | Reason | Basis |
|---|---|---|
| No special plate for the neck; the bottom also uses the default plate | Do not add kinds of plates, and use the same plate in every robot | The assembly file confirmed the inner parts do not collide up to ±10.5° |
| The neck and pan stands are tall enough that the pan plate does not hit the plate's edge | So the pan plate does not get into the plate's edge when the neck moves | The assembly file confirmed nothing collides within the range of motion |
| The plate and legs under `tilt_post` are shaped to avoid the plate's rim and the ribs of `tilt_holder_side` | So the neck can move | The assembly file confirmed nothing collides within the range of motion |
| The range of motion is ±10° | Kept within the range where the inner parts move without colliding | `tilt_post` collides at ±11° |
| The servo is held from above and below by `tilt_holder_top` and `tilt_holder_bottom` | Sets the servo's position | The assembly file confirmed both parts touch the servo |
| The bottom plate goes in by hooking the front edge first and then swinging the back up | The bottom can be closed even after all the inner parts are attached | Confirmed that tilting it 2–5° while fitting does not hit the inner parts |
| The plates of `tilt_holder_bottom` and `tilt_holder_side` are 79.7 mm tall | Both ends of the plate go into the grooves of the bottom and top plates | The assembly file confirmed both ends go into the grooves |
| A post is added on the left of `tilt_post` too, supporting the neck on both sides | So the neck does not lean to one side when the phone is attached | The assembly file confirmed nothing collides within the range of motion |
| The shaft hole in `tilt_holder_side` is a round hole 0.3 mm larger than the shaft of `tilt_post` (12.0 mm diameter) | The shaft does not wobble, and the neck turns around the shaft | The assembly file confirmed the shaft and hole do not collide even when the neck moves ±10.5° |
| The battery shelf of `tilt_holder_side` is 4 mm thick, with triangular braces at both ends of its base | So the shelf does not bend under the batteries' weight | The assembly file confirmed there are no other parts under the shelf |

: Thinking behind the neck parts' shapes {#tbl-w03}

## Fixing the horn

`tilt_post` is fixed by fitting it onto the servo's horn.
@tbl-w04 lists the thinking behind fixing the horn.

| Decision | Reason | Basis |
|---|---|---|
| `tilt_post` has a pocket the horn fits into exactly | The horn's turning force goes straight to the neck | A small test part was printed, and the horn fit just right |
| The top of the pocket is closed with a cover fitted from above (`tilt_horn_lid`) | So the horn does not come out upward | A test part was printed, with no problems |
| The cover fits into the holes of `tilt_post` with three 5 mm pins | The same snap fit as the other parts, so the cover does not come off easily | The pin diameter is the same as the snap-fit pins in [Dimensions and fits](/architecture/design/hardware-fit/) |
| The cover has a notch to clear the raised part of `tilt_post` | So the cover does not hit the round part on top of `tilt_post` | The assembly file confirmed the cover does not collide |

: Thinking behind fixing the horn {#tbl-w04}

## Print orientation

The guides' print images are drawn in the orientation for printing with supports.
For parts with snap-fit pins, putting the pins sideways comes first.
