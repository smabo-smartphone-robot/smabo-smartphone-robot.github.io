#!/bin/bash
# Copy the finished movies from .work/ to one folder that is kept (default: smabo-movies/ next to the repositories),
# under names in the full movie's order, and write a list of them (README.md) with each one's captions and length.
#   tools/robot-figures/collect_movies.sh [folder]
#   SMABO_LANG=en tools/robot-figures/collect_movies.sh [folder]   the English movies (*_en.mp4) into <folder>/en/
# Movies that are not made yet are left out. Copying again overwrites the old file.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/.work
DST=${1:-$(cd "$HERE/../../../.." && pwd)/smabo-movies}
EN=; [ "${SMABO_LANG:-ja}" = en ] && { EN=1; DST=$DST/en; }
mkdir -p "$DST/parts"
# file in .work | name in the folder | captions (main / sub)
LIST=(
"clip_phone/clip_phone.mp4|01-phone.mp4|smabo の顔と題名（smabo / 手のひらサイズのスマホロボット）が最初のコマから出ている。まばたきして見回し、笑って跳ねて手を振る"
"teaser/smabo_teaser.mp4|02-teaser.mp4|機能の一覧（12 コマ）、右下に「smabo ってこんなロボット」"
"clip_size/clip_size.mp4|03-size.mp4|10 cm³ の手のひらサイズ"
"clip_build/clip_build.mp4|04-build.mp4|工具なしで組み立て可能 / パーツは、パチッとはめ込むだけ"
"clip_face/clip_face.mp4|05-face.mp4|smabo の顔 / Smile・Angry・Sad・Love・Dizzy・Wink"
"clip_llm/clip_llm.mp4|06-llm.mp4|LLM と連携 / LLM と連携して smabo を制御"
"intro/smabo_intro.mp4|07-transform.mp4|さまざまな形態に変形可能 / ハンド・首振り・移動ロボット・ロボットアーム（全体の動画では、この部分だけを使う）"
"clip_vision/clip_vision.mp4|08-vision.mp4|スマホのセンサーの活用 / マイク・カメラ・GPS・IMU"
"clip_extend/clip_extend.mp4|09-extend.mp4|さらなる機能拡張も / ナビゲーション → 動作計画"
"clip_ending/clip_ending.mp4|10-ending.mp4|smabo / 手のひらサイズの / スマホロボット（いちばんシンプルな形）"
"clip_ros_nav/clip_ros_nav.mp4|parts/ros-nav.mp4|さらなる機能拡張も / ナビゲーション（09 の中のナビゲーションだけ）"
"clip_ros_plan/clip_ros_plan.mp4|parts/ros-plan.mp4|さらなる機能拡張も / 動作計画（09 の中の動作計画だけ）"
"full/smabo_full.mp4|smabo-full.mp4|全体の動画（上の動画をつなげたもの）"
)
# the English movies: the same files with _en, and their captions
[ -n "$EN" ] && LIST=(
"clip_phone/clip_phone_en.mp4|01-phone.mp4|smabo's face and the title (smabo / A palm-sized smartphone robot) from the first frame; it blinks, looks about, then smiles with a hop and a wave"
"teaser/smabo_teaser_en.mp4|02-teaser.mp4|What it does (12 pictures), \"smabo at a glance\" at the bottom right"
"clip_size/clip_size_en.mp4|03-size.mp4|Palm-sized: a 10 cm cube"
"clip_build/clip_build_en.mp4|04-build.mp4|Builds without tools / The parts just snap into place"
"clip_face/clip_face_en.mp4|05-face.mp4|smabo's face / Smile, Angry, Sad, Love, Dizzy, Wink"
"clip_llm/clip_llm_en.mp4|06-llm.mp4|Works with LLMs / Control smabo through an LLM"
"intro/smabo_intro_en.mp4|07-transform.mp4|Transforms into many forms / Hand, Head rotation, Mobile robot, Robot arm (the full movie uses only this part)"
"clip_vision/clip_vision_en.mp4|08-vision.mp4|Uses your phone's sensors / Microphone, camera, GPS, IMU"
"clip_extend/clip_extend_en.mp4|09-extend.mp4|Extend it further / Navigation, then Motion planning"
"clip_ending/clip_ending_en.mp4|10-ending.mp4|smabo / A palm-sized / smartphone robot (the plainest form)"
"clip_ros_nav/clip_ros_nav_en.mp4|parts/ros-nav.mp4|Extend it further / Navigation (only the navigation in 09)"
"clip_ros_plan/clip_ros_plan_en.mp4|parts/ros-plan.mp4|Extend it further / Motion planning (only the motion planning in 09)"
"full/smabo_full_en.mp4|smabo-full.mp4|The full movie (the movies above joined)"
)
{
if [ -n "$EN" ]; then
echo "# smabo's movies (English)"
echo
echo "Made with tools/robot-figures/ in smabo-smartphone-robot.github.io (SMABO_LANG=en); its README.md tells how."
echo "The numbers are the order in the full movie."
echo
echo "| File | Captions | Length | Updated |"
else
echo "# smabo の動画"
echo
echo "smabo-smartphone-robot.github.io の tools/robot-figures/ で作った動画です。作り方は、そのフォルダの README.md にあります。"
echo "番号は、全体の動画での順番です。"
echo
echo "| ファイル | テロップ | 長さ | 更新 |"
fi
echo "|---|---|---|---|"
for e in "${LIST[@]}"; do
  IFS='|' read -r src name cap <<<"$e"
  [ -f "$W/$src" ] || continue
  cp -p "$W/$src" "$DST/$name"
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$DST/$name"); t=$(date -r "$DST/$name" '+%Y-%m-%d %H:%M')
  printf '| %s | %s | %.1f %s | %s |\n' "$name" "$cap" "$d" "$([ -n "$EN" ] && echo s || echo 秒)" "$t"
done
} > "$DST/README.md"
echo "copied to $DST"; ls -l "$DST"
