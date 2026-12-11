# Lane notes - composition diagnosis (2026-12-11)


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

## Solid-body overlap gate: what it does and does not cover

Metric: each fish's solid body is a capsule along its own heading, from -0.48 to +0.16 in
model units (the body builder's own x extent), radius 0.19 (its maximum half-height). The
mesh hangs under a pivot scaled 3.8, so the world envelope is 0.524 long by 0.156 radius per
fish. Test: exact segment-to-segment distance between the two capsules against the sum of the
radii. Fins and tails are excluded by construction - a body crossing a translucent tail fan is
not a defect and must not be counted (that error produced a phantom 1.7 per cent of instants
and one 34-frame "merge" that was the pale fish passing in front of the moor's tail).

Result, three seeds, every frame from t 8.00 to 19.98, 720 frames each, 2160 total:
0 body-overlap frames, closest approach 2.63 to 2.65 world units, 0.0 per minute per seed.
Self-test: with both bodies at the same point the test returns -0.31, so a zero here is a
measurement and not a dead detector.

SCOPE, and this is the part to read before trusting the zero: the pair is held 2.9 world units
apart in z by the depth stations, so the bodies cannot approach until the depth springs fail.
The gate therefore covers the horizontal plane only. It says nothing about a scenario where
the depth axis is disturbed or a fish is displaced in z, and it does not protect a future
change to the steering that moves either fish's depth.
