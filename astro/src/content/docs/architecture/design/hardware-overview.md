---
title: "Hardware overview"
description: "What the hardware chapter covers, and the list of its pages."
---

<div class="points">

**Summary**

- The design of the robot's body, built from smabo-hardware's 3D models (STEP, STL).
- It covers the design files, bill of materials, part shapes, dimensions and fits, material and printing, and how they are checked.
- The items covered follow those asked for in open-source hardware and mechanical design documentation.

</div>

## What this chapter covers

This chapter describes the design of smabo-hardware (the 3D-printed body).
The microcontroller's wiring and pin assignments are in [The microcontroller's hardware](/architecture/design/mcu-hardware/).

## Items covered

@tbl-hw01 lists the items this chapter covers and the basis for choosing them.

| Item | Page | Basis |
|---|---|---|
| Editable design files and where they are kept | [Design files](/architecture/design/hardware-files/) | Open-source hardware publishes the original design files ([OSHWA](https://oshwa.org/resources/sharing-best-practices/)) |
| License and version control | [Design files](/architecture/design/hardware-files/) | Put a license on the design files and keep every file under version control ([OSHWA](https://oshwa.org/resources/sharing-best-practices/), [certification items](https://certification.oshwa.org/process/documentation.html)) |
| Bill of materials (parts made and parts bought, and quantities) | [Bill of materials](/architecture/design/hardware-bom/) | The bill of materials is required documentation ([OSHWA certification](https://certification.oshwa.org/process/documentation.html)). A mechanical BOM lists parts, materials and quantities ([Seeed](https://wiki.seeedstudio.com/service_for_fusion_manufacturing_documents/)) |
| Part shapes and why they were chosen | [3D-printed parts](/architecture/design/parts/) | A design document gives the reasons for the design and for choosing parts ([DRDO template](https://drdo.gov.in/drdo/sites/default/files/inline-files/08HwDesignDocumenttemplate.pdf)) |
| Dimensions, tolerances, fits | [Dimensions and fits](/architecture/design/hardware-fit/) | A part's design elements are shape, dimensions and material, and drawings specify tolerances and fits ([MISUMI](https://jp.misumi-ec.com/tech-info/work-knowledge/detailed-design/mech-detailed-design), [Japanese Standards Association](https://webdesk.jsa.or.jp/pdf/jsa/pdf_jsa_218.pdf), in Japanese) |
| Material and how parts are made | [Material and printing](/architecture/design/hardware-print/) | Drawings give the material and notes, and manufacturing documents give the material and finish ([Seeed](https://wiki.seeedstudio.com/service_for_fusion_manufacturing_documents/)) |
| Assembly and how it is checked | [Assembly and checks](/architecture/design/hardware-verify/) | Documentation includes the assembly steps and inspection requirements ([Seeed](https://wiki.seeedstudio.com/service_for_fusion_manufacturing_documents/), [OSHWA certification](https://certification.oshwa.org/process/documentation.html)) |

: Items covered in this chapter {#tbl-hw01}

The assembly steps themselves are in the guides.
This chapter gives the rules and reasons behind those steps.

## List of pages

Get the whole picture from the design files and the bill of materials, then read the part shapes, dimensions, printing and checks in that order.
