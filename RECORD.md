# RECORD

Engineering notes for the goldfish aquarium build (Godot 4.3, Compatibility renderer, web export).
Numbers here were printed by a tool. Where something was not measured it says so.

Live: https://aeiouvcode.github.io/kin-living-pond/goldfish-godot-proc/ (the page shows its build tag top right)
Build at time of writing: 4d54ce4. The JS build in /goldfish/ is separate and untouched by this work.

## Frame diff method, and its measured noise floor
Two runs of the same build, same seed, same flags, same warp, same shot times:
0.000 mean absolute pixel difference, 0 differing pixels, on all four frames.

The floor is zero under these conditions: fixed seed, dt forced to 1/60, a fixed warp to a common
sim time, software GL. Remove any one of them (real dt, no warp, a different driver) and the floor has
to be re-measured before any diff means anything. An effect smaller than the floor is not measurable
by that method.

## Retired metric: "more than 20 deg of heading change in one frame"
Do not re-chase this. It measures projection, not motion.

Measured (fixed seed 7, native sim, 60 fps, 5 scenes x 92 s):
- 0-11 occurrences per 92 s per fish (0-7.2/min), sizes 20-71 deg
- every >20 deg step in scene 0 has |dir.z| = 1.00 and the fish pinned at a bound
  (|x| / bound = 1.00 to 2 dp across the event)
- |dir.z| > 0.7 in 26% of frames, > 0.9 in 8.1%, mean 0.46
- the 3D rotation stays under 4.8 deg/frame at those moments (a 5 rad/s cap on the 3D step never bound
  in any of the 5 scenes) while the projected heading moves 24-28 deg/frame

Cause: when the fish faces the camera axis, a small 3D turn swings the on-screen heading a long way.

## Cap canary: closed as a measured no-op
Capping the 3D heading step at 5 rad/s and the quaternion step at 6 rad/s produced state bit-identical
to the live build (5 scenes, 22,000 rows each, max |diff| over position, velocity and heading
0.000e+00), and a debug print inside the cap branch never fired in 2,400 frames spanning a flip.
The cap never binds because the 3D step is already small.

## Turn baseline (fixed seed, per 92 s, all 5 scenes)
- body yaw |w|: median 0.31-0.56 rad/s, p90 1.69-2.13, p99 2.9-7.2
- share of time above 0.3 rad/s: 51-66%; above 1.0 rad/s: 23-32%
- speed: median 0.53-1.07 BL/s, p90 0.83-2.09 BL/s (BL = measured nose-to-tail chord)
- turn events (|w| > 0.3 held 0.1 s or more): 31-68 per 92 s, median duration 0.69-1.87 s,
  median net rotation 21-116 deg, median radius at peak 0.41-0.64 BL
- articulation at peak, relative to the root: nose 0.09-0.46 rad/s, tail 0.88-3.31 rad/s;
  nose-vs-tail peak lag 0.000-0.033 s (0-2 frames). The tail carries most of the articulation,
  in phase with the rigid rotation.
- body curve vs turn direction: chord deviation from the nose tangent regressed on turn rate gives
  slope -0.5 to -4.7 deg per rad/s at R2 0.01-0.36

Attempted and reverted: a heading-history spine (the body lies along the heading the fish had
u*0.26 s ago, gain 2.5). Body deviation during turns rose from p90 12-18 deg to 21-31 deg but the
relation to the turn direction collapsed (R2 0.36 -> 0.02): curvature without following the turn.

## Swim-bound regression guard
Share of frames with the fish centre below -0.55 of the depth-scaled half-height:
0.0-3.9% across scenes, dark scene 2.2-3.1%. Keep new work inside this band.

## Harness
- native sim run: FT_SEED=7 FT_MODE=<0..4> FT_LOG=/tmp/x.csv Godot --headless --path . \
  --fixed-fps 60 --quit-after 5500   (about 3.5 s per 92 s of sim)
- real frames: FT_FIXED=1 FT_WARP=<frames> FT_SIZE=390x760 FT_SHOT=<dir> FT_SHOTS=<t,t,..> \
  xvfb-run -a -s "-screen 0 800x1000x24" Godot --path . --rendering-driver opengl3 \
  --fixed-fps 60 --quit-after <frames>   (about 1.4 fps at 540x960, so keep shoots short)
- scenes: 0 lavender, 1 blue, 2 lavender with balls, 3 bowl, 4 dark

## Open items that need a device check, not more headless work
- how the turn reads in motion (body follow-through)
- how a turn through a camera-facing pose looks against the glass

## Diagnosis of the composition (2026-12-11)

The tank has no restoring force. Three separate changes of a few percent each swung the
frame result across its whole range: a 28 px change to the escape guard moved the pair's
separation from 135-172 px down to 45-115 px; a 0.035 change to the central gap moved the
pass count from 2 of 8 to 4 of 8; replacing the lateral split with preference stations moved
it to 0 of 8. That is not a composition sitting near a threshold. It is a composition where
every value is as good as the one it replaced and none of them generalises, because nothing
pulls the pair back when a constraint is perturbed.

Judge every future pass on this tank by whether it ADDS a restoring force, not by whether it
moves the pass count. A pass that improves the count without adding one has bought a frame,
not a composition.

Two constraint lessons that produced this, both instances of the same error:
- constrain the thing that moves, not the thing that is convenient. The split was bounding
  the body origin while the silhouette's centre travels up to 150 px away from it as the fish
  turns; the near fish's width swings 182 to 497 px with its centre almost stationary.
- a bound that equals the touching point guarantees zero margin, so clamping to it always
  clips. The guard must be touch minus a stated margin (28 px was measured to work).
- a preference pull that fades to nothing as the fish arrives is not a restoring force: near
  its station the fish is free to wander straight back across the tank.
