---
title: "Design files"
description: "The kinds of files in smabo-hardware and where they are kept, the license, and version control."
---

<div class="points">

**Summary**

- Each part has a STEP for editing and an STL for printing, with the same name.
- Folders are split by feature (neck, arm, base and so on), the same way for STEP, STL and images.
- The license is MIT. Files are version-controlled with git.
- Every part can be seen in a 3D view in its print orientation.
- Every part except the `_old` ones is shaped by a Python script that gives its dimensions as numbers.

</div>

## Kinds of files

smabo-hardware keeps three kinds of files for each part.
@tbl-hw02 lists the kinds of files and what they are for.

| Folder | Format | Used for | Basis |
|---|---|---|---|
| `step/` | STEP | Loading to change the shape | In the guide, the STEP of the phone-holding parts is loaded into Fusion and fitted to the phone's size |
| `stl/` | STL | Printing as is | The guides' parts lists all point to files in `stl/` |
| `images/` | JPEG, PNG, GIF | Showing the parts' shapes in the README | The README's parts list shows an image for each part |

: Kinds of files {#tbl-hw02}

STEP is a format for exchanging shapes between CAD tools.
STL holds only triangular faces, so it is not suited to changing dimensions.

## Viewing the parts' shapes

Every part's STL can be turned around in the 3D view below.
The parts sit on the floor in their print orientation (the same as in the guide images).
The material in the list was measured in OrcaSlicer 2.5.4 in this orientation.

<p>
  <iframe src="/parts3d/" title="3D view of smabo's parts"
          loading="lazy" allowfullscreen
          style="width:100%; height:640px; max-height:85vh; border:1px solid var(--line); border-radius:var(--radius-sm); background:#fbfaf8;"></iframe>
</p>

## How the folders are split

Folders are split by the feature the parts are attached for.
`step/`, `stl/` and `images/` use the same split and the same file names.
@tbl-hw03 lists the folders and the parts in them.

| Folder | Parts inside | Basis |
|---|---|---|
| `base/` | The box plates, back cover, breadboard and PCA9685 holders, plates that close faces | Used in the base and microcontroller guides |
| `smart_phone/` | The plate the phone sits on and the parts that hold the phone | Used in the base guide |
| `neck/mg996r/` | The neck's pan and tilt parts | Used in the head rotation guide |
| `arm/sg90/`, `hand/sg90/` | The arm and hand parts | Used in the arm and hand guides |
| `mobile_robot/` | The base's bottom plate, motor holders, caster | Used in the mobile robot guides |
| `lidar/` | The LiDAR stand and holders | Used in the navigation guide |
| `battery_box/`, `camera/`, `magsafe/`, `raspi/` | Extra parts not in the guides | Listed in the README's parts list |
| `template/` and the `*_template` parts | Starting shapes for making new parts | Have only the insert that fits the box's hole |
| `assembly/` | Assembled shapes | Assembled shapes for checking |
| `cad/` | Python scripts that make the shapes | The parts' shapes, with dimensions as numbers, are exported from here |

: Folders and the parts in them {#tbl-hw03}

## How the shapes are made

Except for parts named `_old`, every part is shaped by a Python script.
The `_old` parts keep the previous version as it was, so they have no script.

The scripts are in `cad/`, and `cad/build.py` exports the files in `step/` and `stl/`.
The scripts build shapes by adding and subtracting boxes, cylinders and prisms.
The bulging surface of `arm_hand` is a free-form surface, so the points that define it are written directly in the script.
@tbl-hw16 lists the rules for how shapes are made.

| Decision | Reason | Basis |
|---|---|---|
| Shapes are made by Python scripts | Dimensions are written as numbers, so you can read and change what was made how many mm | CadQuery is a library for making 3D shapes from dimensions in Python ([CadQuery](https://cadquery.readthedocs.io/en/latest/intro.html)) |
| CAD calculations use OCP, which uses Open CASCADE from Python | It can export STEP that holds cylinders as true cylindrical faces | CadQuery also uses Open CASCADE through OCP ([CadQuery](https://cadquery.readthedocs.io/en/latest/intro.html)) |
| Dimensions are gathered as named numbers at the top of the script | You can see which number to change to change which part of the shape | Each part's script starts with a list of dimensions |
| STEP and STL are exported together from one script | So the editing and printing shapes do not drift apart | The two formats are kept with the same name |

: How the shapes are made {#tbl-hw16}

## License and version control

@tbl-hw04 lists the rules for the license and version control.

| Decision | Reason | Basis |
|---|---|---|
| The license is MIT | Anyone can print, change and distribute the shapes | The repository's `LICENSE` |
| Files are managed with git, and changes are made on a branch | So it can be traced later which version was printed | OSHWA's recommendation to keep every file under version control ([Best Practices](https://oshwa.org/resources/sharing-best-practices/)) |
| Parts whose shape changed a lot keep the previous version under an `_old` name | So people who built with the previous version can reprint the same part | `base_old.stl` is kept |
| STL and STEP are fixed together in the same change | So the editing and printing shapes do not drift apart | The two formats are kept with the same name |

: License and version control {#tbl-hw04}

## Not done yet

The original CAD files (Fusion files) are not published.
OSHWA recommends publishing design files in their original format and not substituting exported files for them ([Best Practices](https://oshwa.org/resources/sharing-best-practices/)).
For now, STEP is published as the editable form.
