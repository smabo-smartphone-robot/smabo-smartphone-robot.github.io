#!/bin/sh
# Draw the figure "a notice is a specification, not a permit" (design_robot_parts.webp).
#   N=24 ./make.sh   a quick look (N: samples; default 96)
set -e
cd "$(dirname "$0")"; HERE=$PWD; W=$HERE/.work; mkdir -p "$W"
FREECAD=${FREECAD:-/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd}
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
CHROME=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
[ -d "$W/step" ] || "$FREECAD" export_parts.py > "$W/export.log" 2>&1
N=${N:-96} "$BLENDER" -b --factory-startup -P render_parts.py -- "$W" > "$W/render.log" 2>&1
cd "$W"; SIZE=$(python3 ../layout_parts.py | tr ' ' ',')
"$CHROME" --headless --user-data-dir="$W/chrome" --force-device-scale-factor=2 --window-size="$SIZE" \
  --screenshot="$W/figure.png" "file://$W/p2.html" > /dev/null 2>&1
cwebp -quiet -q 88 figure.png -o "$HERE/../../astro/public/images/design_robot_parts.webp"
echo "astro/public/images/design_robot_parts.webp"
