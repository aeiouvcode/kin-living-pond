#!/bin/sh
# THE SHIPPED-FRAME HASH CHECK.
# RE-BASELINED AGAIN Dec 13 13:4x, d77bbb7e98df8c8607ce0f3a8f853a34 to 07254da9991daf13ef4667fb638a41c6, because the body's
# surface is broken up at two scales so its highlight varies instead of sweeping once. FT_HL=0 reproduces the previous frame.
# RE-BASELINED AGAIN Dec 13 13:0x, 13eda2440560fef9fd0078eb31f80b16 to 07254da9991daf13ef4667fb638a41c6, because the
# membrane scatter emission was cut to a quarter: on the corrected mask our fish's p90 lands on the reference's 0.213 and
# its p99 at 0.402 against 0.379. FT_SURF=0 reproduces the previous frame.
# RE-BASELINED AGAIN Dec 13 12:5x, 773a146b11c72935f4c69f588eab6dfd to 07254da9991daf13ef4667fb638a41c6, because unit A
# took the fish's scale to 1.38 and the body's depth to 1.18: fish share of the frame 0.0355 -> 0.0723 against the
# reference's 0.0753. FT_SIZE=1 and FT_DEPTH=1 reproduce the previous frame.
# RE-BASELINED AGAIN Dec 13 12:2x, 5002dd2a74c8e405231ea453a3f642ae to 07254da9991daf13ef4667fb638a41c6, because the
# free-edge fade narrowed from 0.72..1.0 to 0.94..1.0: the rim went from 6.00 to 3.53 per cent of body width against the
# reference's 3.02, and FT_RIM=0 still reproduces the previous frame.
# THE GUARD WAS RE-BASELINED ON PURPOSE ON Dec 13 11:5x, from 0d514f0cafd8abfff25bcadef259e915 to
# 07254da9991daf13ef4667fb638a41c6, because the ray softening became the default: it removes the bright gaps between the
# caudal's rays at a rim cost of 0.03 px, inside noise. The old frame is still reproducible with FT_SHADE=0. From here the
# guard protects the new frame; a hash guard that quietly re-baselines itself is worth nothing, so the change is named
# here and in LANE-RECORD rather than absorbed. Run after EVERY edit in a geometry session, not once at the end: three times on this lane
# a later term erased an earlier one and the census and the ratios looked normal both times. One command, one hash.
#   sh tools/check.sh
set -e
SRC=${1:-$HOME/godot/fishp}
W=/tmp/chk$$
rm -rf $W && cp -r "$SRC" $W && rm -rf $W/.godot && mkdir -p $W/out
(cd $W && $HOME/godot/Godot_v4.3-stable_linux.x86_64 --headless --path $W --export-release Web out/index.html > $W/build.log 2>&1)
# A PARSE ERROR MUST NOT LOOK LIKE A SLOW RENDER (Dec 14 23:2x). The export step exits 0 even when main.gd fails to parse - it packages a build with no
# script in it - and the render then hangs until the inner timeout kills it, so the whole check exits 124 with no output at all. That happened once on this
# lane today, on a duplicated loop variable, and the only symptom was ninety silent seconds. The build log is checked here, before the render, so a script
# error is named instead of timing out.
if grep -q 'Parse Error' $W/build.log; then grep -m5 'Parse Error' $W/build.log; echo "MAIN.GD DID NOT PARSE - the export succeeded with no script in it"; rm -rf $W; exit 3; fi
mkdir -p $W/shot
# DELETE THE EXPECTED OUTPUT BEFORE PRODUCING IT (Dec 14 13:0x). A render that fails and leaves the previous frame in place would
# let the hash pass on a stale artifact, and the hash is one of only two checks here. Absence has to be detectable, or a missing
# render and a stale one look the same. Same shape as the FrameForge lane's warm fixture directory.
rm -f $W/shot/*.png
(cd $W && FT_SEED=7 FT_MODE=0 FT_WARP=903 FT_SHOTS=3 FT_SHOT=$W/shot timeout 90 xvfb-run -a -s "-screen 0 600x600x24" \
  $HOME/godot/Godot_v4.3-stable_linux.x86_64 --main-pack $W/out/index.pck --rendering-driver opengl3 --fixed-fps 60 \
  --resolution 412x915 > $W/run.log 2>&1)
# CANON ITEM 86, "a run that could not measure needs its own answer, and no consumer may fold it into pass or fail": a missing
# frame exits 2, which is neither of the two answers a pass or a fail would give, so nothing downstream can read it as either.
if [ ! -f $W/shot/f_15.10.png ]; then echo "NO FRAME RENDERED - the check could not measure, which is not a pass"; rm -rf $W; exit 2; fi
# THE CANOPY-FREE FRAME (Dec 14 23:5x). The bands failed on a frame with no canopy in it, so three fish fields were responding to the
# canopy and could not certify it. The fish is now measured on a second render of the same pose with FT_NOBLOSSOM=1, which the canopy
# cannot touch at all - a canopy-only change leaves this frame bit-identical, which is proved in LANE-RECORD.
mkdir -p $W/shotnb
rm -f $W/shotnb/*.png
(cd $W && FT_SEED=7 FT_MODE=0 FT_WARP=903 FT_SHOTS=3 FT_NOBLOSSOM=1 FT_SHOT=$W/shotnb timeout 90 xvfb-run -a -s "-screen 0 600x600x24" \
  $HOME/godot/Godot_v4.3-stable_linux.x86_64 --main-pack $W/out/index.pck --rendering-driver opengl3 --fixed-fps 60 \
  --resolution 412x915 > $W/run_nb.log 2>&1)
if [ ! -f $W/shotnb/f_15.10.png ]; then echo "NO CANOPY-FREE FRAME RENDERED - the bands could not measure the fish"; rm -rf $W; exit 2; fi
H=$(md5sum $W/shot/f_15.10.png | cut -d' ' -f1)
echo "shipped frame md5 $H"
# RE-BASELINED Dec 13 15:3x, 07254da9 -> 28ac0bd8, because the scale lattice was broken rather than dimmed: the texture's
# lookup is warped and two lattices are averaged, the contrast is cut to 40 per cent and the normal halved. The reason it
# could not be reproduced by a flag is recorded in LANE-RECORD: the old frame depended on uScaleSoft being honoured in one
# place and IGNORED two lines later, and this unit made it honoured in both, so no single switch returns to it. Engine is
# pinned: Godot 4.3.stable, Compatibility renderer, opengl3, 412x915 from a 540x960 viewport. The renderer is
# bit-deterministic here - six renders across three build directories, identical md5 - so a differing hash is a code
# change, not noise. This hash is a TRIPWIRE: it proves a change reached the build, never that it was the intended one.
# Read tools/fingerprint.py beside it for that.
if [ "$H" = "28ac0bd826c8af1317cd9ad96d08122e" ]; then echo "MATCHES the recorded shipped frame"; else
  echo "DIFFERS from 28ac0bd826c8af1317cd9ad96d08122e - a change reached the shipped build"; fi
# THE SECOND CHECK: fingerprint fields against BANDS (Dec 14 13:0x). The hash above answers "did anything change" and fails on
# intended changes too; a band passes an intended change and fails an unintended one, which is the property the hash lacks. Read
# tools/bands.py's header for where each band came from and which two fields are pose-wide and why.
echo "== bands"
if python3 "$SRC/tools/bands.py" $W/shot --clean $W/shotnb; then echo "BANDS PASS"; else echo "BANDS FAIL - a field left its band, read the lines above"; fi
rm -rf $W
