#!/bin/sh
# THE SHIPPED-FRAME HASH CHECK. Run after EVERY edit in a geometry session, not once at the end: three times on this lane
# a later term erased an earlier one and the census and the ratios looked normal both times. One command, one hash.
#   sh tools/check.sh
set -e
SRC=${1:-$HOME/godot/fishp}
W=/tmp/chk$$
rm -rf $W && cp -r "$SRC" $W && rm -rf $W/.godot && mkdir -p $W/out
(cd $W && $HOME/godot/Godot_v4.3-stable_linux.x86_64 --headless --path $W --export-release Web out/index.html > $W/build.log 2>&1)
mkdir -p $W/shot
(cd $W && FT_SEED=7 FT_MODE=0 FT_WARP=903 FT_SHOTS=3 FT_SHOT=$W/shot timeout 90 xvfb-run -a -s "-screen 0 600x600x24" \
  $HOME/godot/Godot_v4.3-stable_linux.x86_64 --main-pack $W/out/index.pck --rendering-driver opengl3 --fixed-fps 60 \
  --resolution 412x915 > $W/run.log 2>&1)
H=$(md5sum $W/shot/f_15.10.png | cut -d' ' -f1)
echo "shipped frame md5 $H"
if [ "$H" = "0d514f0cafd8abfff25bcadef259e915" ]; then echo "MATCHES the recorded shipped frame"; else
  echo "DIFFERS from 0d514f0cafd8abfff25bcadef259e915 - a change reached the shipped build"; fi
rm -rf $W
