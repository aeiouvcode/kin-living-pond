#!/bin/sh
# THE TWO-SIDED TEST FOR A REPAIRED BAND (Main, Dec 14 23:4x). A band that only passes the invariance side has been made so loose it
# measures nothing; a band that only passes the sensitivity side has just moved the contamination. This renders both sides and says
# which. It is a separate script from tools/check.sh because it costs five renders and belongs to instrument work, not to every edit.
#
#   INVARIANCE   a canopy-only change must not move the canopy-free frame. bspread 0.80, 1.50 and 2.00 with FT_NOBLOSSOM=1 must give
#                one md5, and that proves every fish field is invariant to a log-uniform canopy-size change by construction.
#   SENSITIVITY  a change in the thing a field names must move it outside its band. FT_SIZE=1.2 is a change to the FISH, and every fish
#                field must leave its band. bspread 1.50 is a change to the CANOPY, and fishCover must leave its band.
#
#   sh tools/twosided.sh
set -e
SRC=${1:-$HOME/godot/fishp}
W=/tmp/ts$$
rm -rf $W && cp -r "$SRC" $W && rm -rf $W/.godot && mkdir -p $W/out
(cd $W && $HOME/godot/Godot_v4.3-stable_linux.x86_64 --headless --path $W --export-release Web out/index.html > $W/build.log 2>&1)
if grep -q 'Parse Error' $W/build.log; then grep -m5 'Parse Error' $W/build.log; echo "MAIN.GD DID NOT PARSE"; rm -rf $W; exit 3; fi
shot() { mkdir -p $W/$1; rm -f $W/$1/*.png; (cd $W && env FT_SEED=7 FT_MODE=0 FT_WARP=903 FT_SHOTS=3 FT_SHOT=$W/$1 $2 \
  timeout 60 xvfb-run -a -s "-screen 0 600x600x24" $HOME/godot/Godot_v4.3-stable_linux.x86_64 --main-pack $W/out/index.pck \
  --rendering-driver opengl3 --fixed-fps 60 --resolution 412x915 > /dev/null 2>&1); }
shot clean080 "FT_NOBLOSSOM=1 FT_BSPREAD=0.80"
shot clean150 "FT_NOBLOSSOM=1 FT_BSPREAD=1.50"
shot clean200 "FT_NOBLOSSOM=1 FT_BSPREAD=2.00"
shot clean0   "FT_NOBLOSSOM=1"
shot sized    "FT_NOBLOSSOM=1 FT_SIZE=1.2"
shot canopy   "FT_BSPREAD=1.50"
A=$(md5sum $W/clean080/f_15.10.png | cut -d' ' -f1)
B=$(md5sum $W/clean150/f_15.10.png | cut -d' ' -f1)
C=$(md5sum $W/clean200/f_15.10.png | cut -d' ' -f1)
echo "== invariance: the canopy-free frame under a canopy-only change"
echo "   bspread 0.80 $A"
echo "   bspread 1.50 $B"
echo "   bspread 2.00 $C"
if [ "$A" = "$B" ] && [ "$B" = "$C" ]; then echo "   INVARIANT - one md5, so no fish field can respond to the canopy's size"; else echo "   NOT INVARIANT - the clean frame moves with the canopy, read the three hashes"; fi
D=$(md5sum $W/clean0/f_15.10.png | cut -d' ' -f1)
if [ "$D" != "$A" ]; then echo "   RESIDUAL: the flat draw (bspread 0) renders $D, so the field reaches the frame by a path other than its meshes"; fi
echo "== sensitivity: a change to the fish must leave the fish bands"
python3 "$SRC/tools/bands.py" $W/sized --clean $W/sized | tail -8
echo "== sensitivity: a change to the canopy must leave the canopy band"
python3 "$SRC/tools/bands.py" $W/canopy --clean $W/clean0 | tail -4
rm -rf $W
