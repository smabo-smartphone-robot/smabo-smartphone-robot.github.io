#!/bin/sh
# smabo's short movies (make_clip.py): build each .blend, render its 3D frames, then the movie with the captions.
#   ./make_clip.sh face build llm      -> .work/clip_<name>/clip_<name>.mp4 (and clip_<name>.blend to edit)
#   RES=50 ./make_clip.sh face         half size, for a quick look
# The clips render at the same time, one Blender each.
set -e
cd "$(dirname "$0")"; W=$PWD/.work; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[ -f "$W/g_nav.glb" ] || ./make_guides.sh
one() {
  D="$W/clip_$1"; mkdir -p "$D"
  "$B" -b --factory-startup -P make_clip.py -- "$W" "$1" > "$D/build.log" 2>&1
  "$B" -b "$D/clip_$1.blend" -S 3D --python-expr "import bpy;bpy.data.scenes['3D'].render.resolution_percentage=${RES:-100}" -a > "$D/r3d.log" 2>&1
  [ "$1" = vision ] && "$B" -b "$D/clip_$1.blend" -S スマホのカメラ -a > "$D/rcam.log" 2>&1   # the phone camera's window
  [ "$1" = build ] && "$B" -b "$D/clip_$1.blend" -S パチッの層 -a > "$D/rsnap.log" 2>&1   # the 「パチッ」 tags, laid over the picture
  "$B" -b "$D/clip_$1.blend" -S 動画 --python-expr "import bpy;bpy.data.scenes['動画'].render.resolution_percentage=${RES:-100}" -a > "$D/rmv.log" 2>&1
  ls -l "$D/clip_$1.mp4"
}
for c in "$@"; do one "$c" & done
wait
