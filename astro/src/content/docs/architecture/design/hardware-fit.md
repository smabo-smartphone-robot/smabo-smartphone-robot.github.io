---
title: "Dimensions and fits"
description: "The box size, snap-fit dimensions, dimensions matched to bought parts, and how they were decided."
---

<div class="points">

**Summary**

- The box is 100 mm on a side. Face parts snap into the plate's holes with pins and an insert.
- Snap-fit dimensions are not set by clearance numbers but confirmed by printing and checking that they fit.
- Servos and motors are matched to the genuine parts' dimensions. Compatibles do not fit if their horn or shape differs.

</div>

## Box and face dimensions

@tbl-hw07 lists the main dimensions of the box and face parts.
The numbers were measured from smabo-hardware's STLs.

| Dimension | Value | Basis |
|---|---|---|
| Side of the box | 100 mm | The face parts (`padding_plate` and others) are 100×100 mm |
| Size and thickness of the plate (`base`) | 80×99.7 mm, 12 mm thick | Measured from `base.stl` |
| Hole in the middle of the plate | 66×62 mm | Measured from a section of `base.stl` |
| Insert of the face parts | 65×61 mm | Measured from a section of `padding_plate.stl` |
| Holes at the plate's four corners | 5 mm diameter, 3.5 mm deep | Measured from a section of `base.stl` |
| Snap-fit pins | 5 mm diameter, 3 mm long | Measured from sections of each part's STL |

: Box and face dimensions {#tbl-hw07}

The insert is 0.5 mm smaller than the hole on each side.
The pins have the same diameter as the holes.

## How fits are decided

@tbl-hw08 lists how fits are decided.

| Decision | Reason | Basis |
|---|---|---|
| Snap-fit dimensions are confirmed by printing and checking the fit | The finished dimensions of 3D prints vary with the printer and material | Tolerances are set by the manufacturing method and cost ([RPI Design Lab](https://designlab.eng.rpi.edu/edn/projects/capstone-support-dev/wiki/Diagrams_and_CAD)) |
| The insert is 0.5 mm smaller than the hole on each side | With zero clearance, printed parts do not fit | For 3D printing, at least 0.2 mm per side is recommended for parts attached and removed repeatedly ([CCI Digital Fabrication Lab](https://wiki.cci.arts.ac.uk/books/digital-fabrication-lab/page/design-the-clearance-and-tolerance)) |
| When a shape changes, keep the snap-fit bumps and recesses | They set the part's position and how hard it is to pull out | The decision that the bumps and recesses must not crush when attached and removed |
| Keep the base of the snap-fit pins thick | Force acts on them every time they are attached and removed, so they tend to break at the base | The decision that the bumps and recesses must not crush when attached and removed |
| Pins are printed sideways | Force along the layer stacking direction breaks them between layers | The guides' printing notes say it is to keep them from breaking at the base |

: How fits are decided {#tbl-hw08}

## Dimensions matched to bought parts

@tbl-hw09 lists how the dimensions matched to bought parts were decided.

| Part | Decision | Basis |
|---|---|---|
| MG996R | Fix the horn with a pocket matched to the genuine horn | The guide says compatibles with a different horn size do not fit |
| SG90 | Match the genuine horn and body | The same note is in the arm and hand guides |
| TT motor | Match the dimensions of a common TT motor | The guide says compatibles with very different dimensions cannot be attached |
| Breadboard | Match a 6-hole breadboard (SAD101) | The guide says 5 holes are too narrow for the ESP32 |
| Smartphone | Users change the dimensions of the holding parts to fit their own phone | In the guide, the STEP is loaded into Fusion and the lengths are changed |

: Dimensions matched to bought parts {#tbl-hw09}

## Not done yet

There are no drawings giving the tolerances of each part.
Mechanical drawings usually give the important dimensions, tolerances and material ([MISUMI](https://jp.misumi-ec.com/tech-info/work-knowledge/detailed-design/mech-detailed-design), [Japanese Standards Association](https://webdesk.jsa.or.jp/pdf/jsa/pdf_jsa_218.pdf), in Japanese).
For now, the shape confirmed to fit when printed is taken as the correct shape.
