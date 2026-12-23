#!/bin/sh
# smabo's short movies (make_clip.py): build each .blend, render its 3D frames, then the movie with the captions.
#   ./make_clip.sh face build llm      -> .work/clip_<name>/clip_<name>.mp4 (and clip_<name>.blend to edit)
#   RES=50 ./make_clip.sh face         half size, for a quick look
#   SMABO_LANG=en ./make_clip.sh face  the English movie (clip_<name>_en.mp4). Only llm, ros_nav and ros_plan (words in
#                                      the 3D) and build (the 「パチッ」 tags) render pictures of their own; the others reuse
#                                      the Japanese clip's 3D frames, so make the Japanese clip first.
# The clips render at the same time, one Blender each.
set -e
cd "$(dirname "$0")"; W=$PWD/.work; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[ -f "$W/g_nav.glb" ] || ./make_guides.sh
X=; [ "${SMABO_LANG:-ja}" = en ] && X=_en
one() {
  D="$W/clip_$1"; mkdir -p "$D"; F="$D/clip_$1$X.blend"
  "$B" -b --factory-startup -P make_clip.py -- "$W" "$1" > "$D/build$X.log" 2>&1
  case "$X:$1" in _en:llm|_en:ros_nav|_en:ros_plan|:*)
    "$B" -b "$F" -S 3D --python-expr "import bpy;bpy.data.scenes['3D'].render.resolution_percentage=${RES:-100}" -a > "$D/r3d$X.log" 2>&1
    [ "$1" = vision ] && "$B" -b "$F" -S スマホのカメラ -a > "$D/rcam.log" 2>&1 ;;   # the phone camera's window
  esac
  [ "$1" = build ] && "$B" -b "$F" -S パチッの層 -a > "$D/rsnap$X.log" 2>&1   # the 「パチッ」 tags, laid over the picture
  "$B" -b "$F" -S 動画 --python-expr "import bpy;bpy.data.scenes['動画'].render.resolution_percentage=${RES:-100}" -a > "$D/rmv$X.log" 2>&1
  ls -l "$D/clip_$1$X.mp4"
}
for c in "$@"; do one "$c" & done
wait
