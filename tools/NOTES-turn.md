# Turn / reversal notes (closed Dec 10 2026)

Live build at close: 4d54ce4 (repo 75e5d52). Nothing from this cycle deployed.

## RETIRED metric: ">20 deg heading flip in one frame"
Do not chase this again. It measures projection, not motion.

Measured (fixed seed 7, native sim, 60 fps, 5 scenes x 92 s):
- count: 0-11 per 92 s per fish (0-7.2/min), flip sizes 20-71 deg
- every >20 deg step in mode 0 has |dir.z| = 1.00 and the fish pinned at a bound
  (|x| / bound = 1.00 to 2 dp across the event; mode 0 pearl, t=34.083 s, 23.7 deg in one frame)
- |dir.z| > 0.7 in 26% of frames, > 0.9 in 8.1%, mean 0.46
- the 3D rotation at those frames is small: a 5 rad/s cap on the 3D step (4.8 deg/frame at
  60 fps) never bound in any scene, so the 3D turn stays under 4.8 deg/frame while the
  projected heading moves 24-28 deg/frame. (Earlier wording in a report said "~2 deg/frame";
  that figure was inferred, not measured. The measured bound is "under 4.8".)

## Cap canary: closed as a measured no-op
dir step capped at 5 rad/s + quat step capped at 6 rad/s -> state bit-identical to live
(5 scenes, 22,000 rows each, max |diff| over pos/vel/heading = 0.000e+00), and a debug
print inside the cap branch never fired in 2,400 frames spanning a flip. The cap never binds
because the 3D step is already small.

## |dir.z| clamp: NO GO (main, Dec 10)
Reason: a fish turning to face the viewer is one of the better moments in the reference.
Clamping the facing away from the camera axis would zero a metric at the cost of a behaviour.

## Parked (device judgement, not headless)
- whether the wall-pinned turn-through-camera reads badly on a phone
- the "turns flat" look (body follows the turn). Heading-history spine canary failed:
  body deviation p90 12-18 -> 21-31 deg but R2 vs turn direction 0.36 -> 0.02.
Both parked until the user is back.

## Baseline turn numbers (fixed seed, per 92 s, all 5 scenes)
- body yaw |w|: median 0.31-0.56 rad/s, p90 1.69-2.13, p99 2.9-7.2
- share of time above 0.3 rad/s: 51-66%; above 1.0 rad/s: 23-32%
- speed: median 0.53-1.07 BL/s, p90 0.83-2.09 BL/s (BL = measured nose-tail chord)
- turn events (|w|>0.3 held 0.1 s+): 31-68 per 92 s, median duration 0.69-1.87 s,
  median net rotation 21-116 deg, median radius at peak 0.41-0.64 BL
- station articulation at peak, relative to the root: nose 0.09-0.46 rad/s, tail 0.88-3.31 rad/s;
  nose-vs-tail peak lag 0.000-0.033 s (0-2 frames)
- chord deviation vs turn direction: slope -0.5 to -4.7 deg per rad/s at R2 0.01-0.36
- swim-bound guard (y / depth-scaled half-height below -0.55): 0.0-3.9%, dark 2.2-3.1%

## Harness (workspace box)
- ~/ryukin/ftpatch.py <dir> [canary] - copy of ~/godot/fishp with logger (+optional canary change)
- ~/ryukin/ftpatch2.py <dir> [pin] - same, logs dir.z, bend, pin_t and the bounds
- ~/ryukin/fan.py <tag>, flip.py <tag>, siman2.py <tag> - analysis over /tmp/<tag>_m<mode>.csv
- native run: FT_SEED=7 FT_MODE=<0..4> FT_LOG=/tmp/x.csv ../Godot_v4.3-stable_linux.x86_64
  --headless --path . --fixed-fps 60 --quit-after 5500   (~3.5 s per 92 s of sim)
- real frames: FT_FIXED=1 FT_WARP=<frames> FT_SIZE=390x760 FT_SHOT=<dir> FT_SHOTS=<t,t,..>
  xvfb-run -a -s "-screen 0 800x1000x24" ../Godot... --path . --rendering-driver opengl3
  --fixed-fps 60 --quit-after <frames>   (~1.4 fps at 540x960, so keep shoots short)
- gotcha: the store_string format string must have exactly as many placeholders as values,
  or the run silently writes an empty CSV.

## Standing rule from main (Dec 10): no number in a document before it is measured
Write "unmeasured" or "TBD" visibly where the number will go, never a plausible stand-in.
If a wrong figure has already shipped, put the correction in the section where a reader meets
it, not in a commit message.

## Run-to-run noise floor for the frame method (measured Dec 10)
Two runs of the same build, same seed, same flags, same warp, same shot times:
0.000 mean abs pixel diff, 0 differing pixels, on all 4 frames. The floor is zero, so the
before/after canary diff (mean abs 8.2-9.0/255, p99 ~150, 4 frames) is signal, not drift.
Why it is zero here: fixed seed + forced dt 1/60 + a fixed warp to the same sim time +
software GL, so the run is fully deterministic. Re-measure the floor for any config that
drops one of those (real dt, no warp, GPU driver changes).
Rule from main: if you diff two separate runs, measure the identical-configuration floor first;
an effect smaller than the floor is not measurable by that method.
