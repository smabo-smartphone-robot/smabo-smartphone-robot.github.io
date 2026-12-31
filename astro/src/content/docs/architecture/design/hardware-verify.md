---
title: "Assembly and checks"
description: "How the parts are assembled, and how a change of shape is checked."
---

<div class="points">

**Summary**

- The assembly steps are in the guides, and the assembly videos show the order and movement of the parts.
- When a shape changes, collisions, contact and visibility are checked by calculation on the assembly file.
- Whether it fits and does not break cannot be calculated, so it is checked by printing.

</div>

## Assembly documentation

@tbl-hw13 lists the assembly documentation.

| Document | What | Basis |
|---|---|---|
| Guides | Each guide's parts list, print orientations and assembly steps | Publish the parts list and assembly steps ([OSHWA certification](https://certification.oshwa.org/process/documentation.html)) |
| Assembly videos | For each guide, a 3D view of the order and direction in which parts fit | Kept in the site's `assembly_movie/` |
| Joint ranges | The neck, arm and hand joints moved to the ends of their range | The site's `*_joint_range.html` |

: Assembly documentation {#tbl-hw13}

## Checking a change of shape

When a shape changes, its relation to the other parts is checked by calculation on the assembly file.
@tbl-hw14 lists what is checked.

| What is checked | Method | Basis |
|---|---|---|
| Parts do not collide | Calculate the overlaps of the parts in the assembled shape. Move joints to the ends of their range | This method found that `tilt_post` collides when the neck tilts to ±11° |
| Parts do not float | Compare whether the faces that touched before the change still touch after it | This method confirms that the stopper and caster touch the bottom plate |
| The inside cannot be seen from outside | Cast rays at the assembled shape from six directions and find the first part each one hits | This method confirms that the inner parts cannot be seen from the top or sides |
| Surfaces are closed | Check the STL for open edges | A slicer may not read an STL with open edges correctly |
| Material goes down | Compare the material before and after the change in the slicer | The rules of [Material and printing](/architecture/design/hardware-print/) |

: Checking a change of shape {#tbl-hw14}

## What printing checks

@tbl-hw15 lists what cannot be known without printing.

| What is checked | Reason | Basis |
|---|---|---|
| Snap fits are neither too tight nor too loose | The finished dimensions vary with the printer and material | The rules of [Dimensions and fits](/architecture/design/hardware-fit/) |
| Pins do not break or crush when attached and removed | How forces act cannot be known from shape calculations alone | The pins of the horn cover have not been checked by printing yet |
| The horn and servo fit just right | The horn's fine shape may differ from the shape in the assembly file | A small test part was printed to check the pocket's shape |

: What printing checks {#tbl-hw15}

Before reprinting a large part, print a small part cut out around just the area to check.
This avoids wasting material.
