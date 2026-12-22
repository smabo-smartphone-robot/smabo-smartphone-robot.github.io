#!/bin/sh
# Draw smabo from its STEP for the design doc's figures. The words and lines live in the .drawio.svg files;
# this only redraws the robot pictures (.work/*.png) to paste into them.
#   N=24 ./make.sh   a quick look (N: samples; default 96)
#   VIEWS=top,armside ./make.sh   only some views
set -e
cd "$(dirname "$0")"; HERE=$PWD; W=$HERE/.work; mkdir -p "$W"
FREECAD=${FREECAD:-/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd}
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[ -d "$W/step" ] || "$FREECAD" export_parts.py > "$W/export.log" 2>&1
N=${N:-96} "$BLENDER" -b --factory-startup -P render_parts.py -- "$W" > "$W/render.log" 2>&1
ls "$W"/*.png
