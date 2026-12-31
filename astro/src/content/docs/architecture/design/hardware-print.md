---
title: "Material and printing"
description: "The parts' material, the print settings, and how the print orientation is chosen."
---

<div class="points">

**Summary**

- The material is PLA. Values sliced with fixed settings are the basis for material amounts and orientations.
- Parts are printed with supports, and putting the snap-fit pins sideways comes first.
- The orientation is chosen by slicing the six possible bottom faces and comparing the material.

</div>

## Material and settings

@tbl-hw10 lists the material and print settings.
These settings are the conditions used to calculate material amounts and orientations.
Change them to suit your printer.

| Item | Value | Basis |
|---|---|---|
| Material | PLA (Creality Hyper PLA, 1.75 mm diameter) | The material used for printing during development |
| Printer | Creality K1C, 0.4 mm nozzle | The printer used during development |
| Quality setting | 0.20mm Standard | One of Creality Print's settings for the K1C |
| Supports | On (automatic, 30° angle) | The guides' printing notes say to always turn supports on |
| Slicer | OrcaSlicer 2.5.4 | Creality Print 6.3.0 crashes when run from the command line, so the same settings were loaded |

: Material and print settings {#tbl-hw10}

## Print orientation

@tbl-hw11 lists how the print orientation is chosen.

| Decision | Reason | Basis |
|---|---|---|
| Putting the snap-fit pins sideways comes first | So the pins do not break between layers | The guides' printing notes |
| Try the six bottom faces, and drop those where a pin points down | Choose by the other conditions once the pins are sideways | Each part was sliced and compared |
| Of the remaining orientations, use the one with the least material (including supports) | Use less material | Compared by the slicer's values |
| The guide images are drawn in the chosen orientation | So readers just place the part as in the image | The guide images are drawn with `tools/print-images/` |

: How the print orientation is chosen {#tbl-hw11}

## Rules for reducing material

Hollowing out a part reduces the shape's volume.
But if supports fill the hollow, the material used for printing goes up instead.
@tbl-hw12 lists the rules for reducing material.

| Decision | Reason | Basis |
|---|---|---|
| Whether it went down is decided by the slicer's values | The shape's volume and the amount of support change a lot with orientation | Some shapes use more material because of supports even when their volume goes down |
| Do not use shapes that use more material in the slicer | Cutting gains nothing | Compared by the slicer's values |
| Parts with surfaces seen from outside are not cut so the inside shows | So the inside of the robot is not visible from outside | The rules of [3D-printed parts](/architecture/design/parts/) |

: Rules for reducing material {#tbl-hw12}
