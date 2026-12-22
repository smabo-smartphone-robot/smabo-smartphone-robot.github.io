#!/bin/sh
# smabo's introduction movie: build the .blend, render the 3D frames in two runs at once, then the movie with captions.
#   ./make_intro.sh            all of it  -> .work/intro/smabo_intro.mp4 (and smabo_intro.blend to edit)
#   RES=50 ./make_intro.sh     half size, for a quick look
set -e
cd "$(dirname "$0")"; W=$PWD/.work; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[ -f "$W/g_nav.glb" ] || ./make_guides.sh
"$B" -b --factory-startup -P make_intro.py -- "$W" > "$W/intro.log" 2>&1
N=$("$B" -b "$W/intro/smabo_intro.blend" --python-expr "import bpy;print('END',bpy.data.scenes['3D'].frame_end)" 2>/dev/null | awk '/^END/{print $2}')
H=$((N/2))
X="import bpy;s=bpy.data.scenes['3D'];s.render.resolution_percentage=${RES:-100}"
"$B" -b "$W/intro/smabo_intro.blend" -S 3D --python-expr "$X" -s 1 -e $H -a > "$W/intro/r1.log" 2>&1 &
"$B" -b "$W/intro/smabo_intro.blend" -S 3D --python-expr "$X" -s $((H+1)) -e $N -a > "$W/intro/r2.log" 2>&1 &
wait
"$B" -b "$W/intro/smabo_intro.blend" -S 動画 --python-expr "import bpy;bpy.data.scenes['動画'].render.resolution_percentage=${RES:-100}" -a > "$W/intro/r3.log" 2>&1
ls -l "$W/intro/smabo_intro.mp4"
