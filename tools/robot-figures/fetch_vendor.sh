#!/bin/sh
# Makers' own 3D models of bought parts, into .work/vendor/ (not committed). Pinned to a commit.
#   Adafruit_CAD_Parts (MIT, Copyright (c) 2016 Adafruit Industries): PCA9685 board (815), TT motor (3777)
set -e
cd "$(dirname "$0")"; V=.work/vendor; mkdir -p "$V"
SHA=0be074c1c4855bdb660f1d18809d5897756d6f3c
get() { curl -fsSL "https://raw.githubusercontent.com/adafruit/Adafruit_CAD_Parts/$SHA/$(printf '%s' "$1" | sed 's/ /%20/g')" -o "$V/$2"; }
get "815 Servo Driver 16 Channel/815 Servo Driver 16 Channel.step" adafruit_815_pca9685.step
get "3777 TT Motor/3777 TT Motor.step" adafruit_3777_tt_motor.step
get "LICENSE" ADAFRUIT_LICENSE
ls -l "$V"
