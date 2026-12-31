#!/bin/sh
# Each guide's finished smabo for the design doc: a picture and a 3D file per guide, copied into the site.
#   ./make_guides.sh                  all guides
#   GUIDES=hand,arm N=16 ./make_guides.sh   some guides, a quick look (N: samples; default 96)
#   BACK=1 NOGLB=1 ./make_guides.sh   also a view from the back (.work/g_<guide>_back.png) to check the boards; no copy
set -e
cd "$(dirname "$0")"; HERE=$PWD; W=$HERE/.work; mkdir -p "$W"
FREECAD=${FREECAD:-/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd}
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[ -d "$W/step" ] || "$FREECAD" export_parts.py > "$W/export.log" 2>&1        # the plates over the holes: .work/step/pad__half_wall_plate__1, __2 (see the README)
[ -d "$W/guides" ] || "$FREECAD" export_guides.py > "$W/export_guides.log" 2>&1
python3 neck_parts.py > "$W/neck_parts.log"                                   # the pan-tilt neck: no assembly STEP yet
[ -d "$W/vendor/adafruit_815_pca9685" ] || { ./fetch_vendor.sh && "$FREECAD" export_vendor.py > "$W/export_vendor.log" 2>&1; }   # makers' models
# two Blender runs at once, each with half of the guides
ALL=${GUIDES:-base,hand,neck,mobile,arm,encmobile,nav}
A=$(echo "$ALL" | tr , '\n' | awk 'NR%2==1' | paste -sd, -); B=$(echo "$ALL" | tr , '\n' | awk 'NR%2==0' | paste -sd, -)
N=${N:-96} GUIDES=$A "$BLENDER" -b --factory-startup -P render_guides.py -- "$W" > "$W/render_guides.log" 2>&1 &
[ -n "$B" ] && N=${N:-96} GUIDES=$B "$BLENDER" -b --factory-startup -P render_guides.py -- "$W" > "$W/render_guides_2.log" 2>&1 &
wait
[ -n "$NOGLB" ] && { ls "$W"/g_*.png; exit 0; }
SITE=$HERE/../../astro/public/images/design/robots; mkdir -p "$SITE"
for f in "$W"/g_*.glb; do
  g=$(basename "$f" .glb); g=${g#g_}
  cp "$f" "$SITE/$g.glb"; sips -Z 720 "$W/g_$g.png" --out "$SITE/$g.png" >/dev/null
done
ls -l "$SITE"
