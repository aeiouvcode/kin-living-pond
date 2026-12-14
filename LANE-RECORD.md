# Lane notes - composition diagnosis (2026-12-11)

> **LANE RULE, at the top because it outranks everything below it:** a number measured from one frame or one session is a
> measurement of that frame or that session. State the count and the spread, or state nothing. Two lanes arrived at this
> independently on 2026-12-13 from different instruments, which is the best evidence a rule can have. Its corollary, learned
> the same afternoon: when the spread is wider than the effect, the target is a DIRECTION, not a magnitude - a magnitude
> fitted to one frame is the same defect as a colour fitted by eye.

> **LANE RULE, the second, and it earns its place the same way:** prefer a measurement with NO INFERRED BOUNDARY. A fixed box, a
> fixed coordinate or a part id has its boundary known in advance and cannot be contaminated by a wrong guess. A colour rule or a
> geometry rule asked to find an edge will find something, and on 2026-12-13 it found four wrong things on four different
> measurements - the scale lattice, the eye annulus, our body extent, and the reference's body extent, whose 0.443 turned out to be
> a petal. Every measurement that survived that day had its boundary fixed in advance. Where an inferred boundary is unavoidable,
> validate it against something that KNOWS the boundary - a part id, or a hand placement checked at 8x - and never against another
> rule that is guessing. The corollary for cross-image work: a mask-derived figure on our side is tight and a hand-placed figure on
> the reference's carries placement error that nothing removes, so the target's tolerance is set by the reference's error and
> precision past that is wasted.

> **LANE RULE, the third:** a property that varies within the reference cannot be a target. Matching one frame's value is fitting
> our work to one moment of someone else's. The reference's body LUMINANCE gradient flips sign between frames (-0.243 and +0.187),
> so a bodyRange target would be a number fitted to a moment; it is judged plausible-or-not instead. Its body COLOUR ramp holds
> its sign across orientation (R-B falls back-to-belly by 0.071 and 0.247), so that one can be a target - as a RANGE, because its
> magnitude moves from 0.07 to 0.25 depending on the frame.
>
> SUPERSEDED IN PART, Dec 14: the COLOUR half of the rule above is WITHDRAWN. With the rejection band and the silhouette check in
> place the sign is mixed among the 18 accepted frames (6 informative-positive, 7 informative-negative, 5 uninformative), and among
> the LEVEL subset it is 2 positive, 2 negative, 1 uninformative, so the reference's body colour does not hold a sign across
> orientation and its ramp is not a target. The LUMINANCE half stands.

> **LANE RULE, the fourth, from Main on Dec 14:** every tally of a sign reports THREE numbers - informative-positive,
> informative-negative and uninformative - and a frame counts as informative only when its own measured value exceeds its own
> placement floor. A frame inside its own floor is not evidence for the other side, and a two-number tally lets a reader add it
> there. The corollary is that a floor has to be measured before any count of a sign is quoted: a count without a floor is not a
> measurement.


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
## Dec 12 06:35 - blossom size: the depth term is eliminated, not re-tuned

Measured on ONE hue mask applied to both images, with the pale cream fish excluded from the
blossom set (it counts as a blossom otherwise: a 0.26-wide run at y=440 on the reference frame
is the fish's body, and it sits in the middle band, which is what produced the "2.6x fall").
p90 run width per band, median of three times t 12.5 / 15.0 / 17.5:

  reference              0.042 / 0.032 / 0.027 = 1.56x
  band only              0.044 / 0.046 / 0.032 = 1.38x
  band + pz^0.6          0.049 / 0.056 / 0.027 = 1.82x   middle becomes the largest
  band squared + depth   0.051 / 0.051 / 0.019 = 2.62x   floor far under the reference

The ratio is monotone in the exponent, so a smaller exponent lands anywhere in between - but a
term that moves the ONE band that already differs further from the reference does not need a
smaller exponent, it does not belong. Band only. Top and floor match within noise; the middle
differs and the reference's own middle is the unstable band. Closed, with an open residual.

## Dec 12 06:35 - the soft-texture occlusion cue did not exist

The "soft" flower texture was a single 1/3 down-and-up bilinear resize. Rendered against a crisp
control (FT_NOSOFT) it moved 375 pixels of a 412x915 frame by more than 4/255 - about one pixel
per blossom - and the overlap-gated version rendered BIT IDENTICAL to the crisp one. At the
forty-odd pixels a blossom occupies, the mip chain had already destroyed the blur. Any earlier
conclusion that "the crossing blossom is softer" was reading something else in the same pass.

With the blur strengthened (two rounds of 1/6 down-and-up, FT_ALLSOFT) the swap does change the
image: 4123 px above 6/255, max 26/255. But the overlap-gated version is still bit identical to
crisp at t=17.5, so the gate is selecting blossoms that change nothing visible. That is an open
defect: the gate needs a diagnostic (which blossoms it selects, where they land on screen) before
the acceptance test "visible at 1x on a phone" can be claimed either way.

## Dec 12 06:40 - the gate is right, the blur was the wrong carrier

Diagnostic (FT_GATEDBG, one summary line per second): at t=17.5 the gate selects 20-37 blossoms
per fish, best gap between a blossom's disc and the fish box is -19 to -25 px, i.e. real overlap,
and every one of the 353 blossoms is in front of both fish (fish sit at z -2.89 and -5.80, the
blossom field at about 0). So the selection is not broken and the earlier "thirteen selected"
figure was my own debug print reading a partial count inside the loop.

The frame is still BIT IDENTICAL to the crisp control with the blur carrier in place, and
FT_ALLSOFT moves 4123 px for 234 blossoms - about eighteen pixels each. At forty-odd pixels of
drawn size the mip chain has already done the blurring, so a texture blur cannot be the carrier.

Alpha plus contrast on the same gate: 7231 px above 6/255, max 66/255, change confined to
y 258-519, x 41-343, which is the fish line and not the whole field. Visually the blossoms over
the fish wash out and the open-water ones stay crisp. Two open tuning questions: the fish's
screen box includes the whole tail fan, so blossoms near the fan fade without covering the body;
and 0.55 alpha with a 0.45 pull to water colour may be too strong - the near ones read ghostly.

## Dec 12 06:42 - the alpha carrier fails the 1x test, and the body box cannot come from the mesh

Strength sweep at t=17.5, same gate, versus the crisp control: 0.40 -> 7306 px above 6/255, max
78; 0.55 -> 7231, max 66; 0.72 -> 7064, max 45. All three change about 2 per cent of the frame.
At 1x on a 412-wide frame none of the three is distinguishable from the crisp control by eye. The
2x crop read it; the 1x frame does not. The cue fails the acceptance test at every strength tried.

Why: the carrier lowers the blossom's own contrast, spread over the blossom's texture detail. The
pale fish and the blossoms are nearly the same value, so washing a blossom toward the water colour
does not separate the fish's OUTLINE from it. A carrier that changes the blossom's VALUE toward the
fish's own tone where it covers the body is the next candidate, not another alpha value.

BODY BOX: f.body is the mesh whose local space the fin shader bends in, and the tail fan is
geometry inside that same mesh, so _fish_body_bbox returns exactly the whole-fish box - the gate
diagnostic prints identical numbers before and after the change (hits 20-37, same box rect). A
body-only box cannot come from the mesh. It has to be the synthetic body envelope the merge gate
already uses (position, direction, scale, fins excluded).

## Dec 12 06:44 - the reference does not draw blossoms over the fish at all

Hypothesis tested: occlusion is carried by ADDING a crisp boundary (a front blossom at full
opacity cutting across the fish) rather than by REMOVING contrast. Test: for every reference frame
with a fish-sized dark silhouette (5k to 200k px), fill the silhouette's holes and count pale
pinkish pixels strictly inside it, excluding the white caption by a luminance band (0.45 to 0.88).

34 frames qualify. Pale-pink pixels inside the moor's silhouette: median 4 per frame, worst 515 on
a 167k-px fish (0.3 per cent), 2152 in total across all 34. That is edge grazing and antialiasing,
not a blossom lying over the body. A 3x crop of f_002 shows the moor's outline unbroken where a
blossom cluster reaches it, with the blossoms behind.

So the reference's occlusion cue is the FISH being in front and opaque, with an unbroken edge.
There is no front-blossom treatment to copy, which is why three fade-based carriers all failed:
the thing they were imitating does not exist in the reference.

Our build is the other way round: 20 to 37 blossoms per frame are drawn in front of a fish. The fix
is depth order - the blossom field behind the fish body - not a carrier.

SCOPE: this covers the dark moor only. The pale cream fish cannot be separated from pale pink
blossoms by luminance, so "no blossom over the pale fish" is NOT established by this test.

## Dec 12 06:46 - the reorder: field behind both fish, deepened tank (WIP, look not settled)

Backdrop -6.0 -> -12.0. Blossom field z -2.65..0.45 -> -11.0..-6.5 by z' = -7.153 + 1.4516 z, so
the field sits behind the far fish at -5.80 and both fish are genuinely in front of every blossom.
The fish did not move: their z, scale, lighting and the merge-gate depth stations are untouched.
Per-blossom radius scaled by (CAMZ - z)/(CAMZ - zold) to hold apparent size, cluster spread scaled
by the same ratio at cluster depth (without it the clusters collapsed into tight clumps and the
field read sparse), and the focus cue's lerp moved from (-2.4, 0.3) to (-11.0, -6.5).

Measured at t=15, seed 7, hue mask: p90 0.056 / 0.056 / 0.036 = 1.53x against the reference's
1.56x, blossom coverage 2.7 per cent. Before the move the same instrument read 0.044 / 0.046 /
0.032 = 1.38x.

Occlusion is now structural: every blossom is behind both fish, so no carrier is needed and the
critic's "blossom over the black fish's tail" cannot recur.

OPEN, and it is a look regression: the field now reads finer-grained than before - more small
specks and fewer mid-size blossoms - because the per-blossom scale factor ranges from 2.4x at the
near edge of the new range to 3.5x at the far edge. The size distribution needs a re-tune at the
new depth, and the merge gate has not been re-run since the field moved.

## Dec 12 06:47 - per-cluster scale fixes the confetti

Scaling by the blossom's own z spread the size distribution by 46 per cent (2.4x near edge to 3.5x
far edge of the new range) and the frame read as confetti: the density had not changed, the grain
had. Reading the factor from the CLUSTER's depth and applying it to every blossom in that cluster
keeps the within-cluster size relationships exactly as they were, and still holds apparent size
because a cluster's depth is what sets its apparent size.

Measured, t=15 seed 7, hue mask: p90 0.039 / 0.044 / 0.022 = 1.78x (reference 1.56x), coverage 2.9
per cent. Per-blossom scale read 0.056 / 0.056 / 0.036 = 1.53x with the confetti look; before the
move it was 0.044 / 0.046 / 0.032 = 1.38x. The field reads as clusters again rather than as dust,
and every blossom is still behind both fish.

STILL OPEN: the merge gate has NOT been re-run since the field moved by up to 8.5 units in z.

## Dec 12 06:49 - technique: grep the diff for the metric's inputs

Before claiming a change cannot affect a metric, list the metric's inputs and grep the diff for
every one of them. For the merge gate the inputs are NEAR_Z, pos.z, STATION, f.sc, fish.json, fs
and head_r; `git diff <last-gate-commit>..HEAD -- main.gd | grep -E "^[+-]" | grep -iE "<those>"`
returned nothing, which is what made it safe to move the blossom field by 8.5 units without
re-running the gate that night. Naming the inputs is the hard part, and being able to name them is
itself a sign the instrument is well specified.

WHAT THE TECHNIQUE DOES NOT COVER, and this is the one to check next run: any quantity the metric
reports that is expressed RELATIVE to a constant the change touched. BACK_Z doubled from -6 to -12
in this same commit, and BACK_Z feeds pzq for the water quad and the tank bounds. If any part of
the gate's geometry is a fraction of BACK_Z, it silently rescaled by two and the last recorded
overlap numbers are in different units. Re-derive any such quantity in absolute world units and
say so in the record.

OPEN, in order: (1) the empirical merge-gate re-run, checking the BACK_Z denominator question
first; (2) band re-tune, one constant at a time - overall scale up ~11 per cent to restore the top
band, then the depth falloff down to bring 1.78x toward the reference's 1.56x.

## Dec 12 07:45 - merge gate RE-RUN after the field moved: still zero, and the BACK_Z question is answered

BACK_Z CHECK FIRST. The gate's instrument is _ft_row, which writes the body envelope per frame as
SCREEN PIXELS: 11 stations along the body's spine at three z offsets in body-local space, each
passed through cam.unproject_position. Grepping _ft_row for BACK_Z returns nothing. The only BACK_Z
consumers in the file are the water quad's position and size (pzq) and the bowl floor in mode 5, so
no gate quantity is expressed relative to a denominator that doubled. The numbers below are in the
same units as the earlier zero. _ft_row itself last changed at cdc1034, before the earlier gate run,
so this is the same instrument.

RE-RUN, three seeds x 720 frames = 2160 frames, logs at /tmp/gate_s7.csv, gate_s23.csv, gate_s41.csv,
overlap computed as the intersection area of the two fish body envelopes per frame:
  seed 7   0 overlap frames
  seed 23  0 overlap frames
  seed 41  0 overlap frames
  total    2160 frames, 0 overlap frames, worst intersection area 0.0 px2

PROBE (known-bad input to the analysis): two identical rects return 1120 px2, a pair 1 px apart
returns 0. So the detector fires when it should and the zero is not an artefact of the comparison.

SCOPE, and read this before quoting the zero anywhere: "0 overlap frames" is a statement about a
SPINE STRIP, not about the fish. The envelope is eleven stations along the body's spine, about 13 px
tall, so it carries body length and the fan-excluded profile in x and NOT body thickness. Two fish
could pass with their bodies intersecting in z - one in front of the other, thickness crossing
thickness - and this gate would report zero. That is a separate question needing a separate
envelope; nothing in this file claims the fish never intersect in thickness.

## Dec 12 07:46 - band re-tune step 1: the overall scale alone lands the target

FIELD_SCALE := 1.13 applied to every blossom radius (on top of the per-cluster depth factor).
Three times, seed 7, hue mask, p90 per band, median:
  0.041 / 0.046 / 0.027 = 1.55x, coverage 3.3 per cent
against the reference's 0.042 / 0.032 / 0.027 = 1.56x, and the pre-move build's 0.044 / 0.046 /
0.032 = 1.38x.

STEP 2 IS NOT NEEDED AND SHOULD NOT BE APPLIED. The plan was to reduce the depth falloff next to
bring 1.78x down toward 1.56x, but raising the overall scale already moved the ratio from 1.78x to
1.55x - the floor band grew 23 per cent (0.022 to 0.027) while the top grew 5 per cent (0.039 to
0.041), because larger blossoms merge into wider runs where they overlap. Applying the falloff
change as well would push the ratio under the reference and change two constants to fix one.
Top and floor now match the reference exactly; the middle is 0.046 against 0.032, which is the
known residual: the reference's middle band is its unstable one, and the depth term that would move
it was eliminated with numbers earlier today.

## Dec 12 07:48 - pale fish head gradient: measured, implemented, INERT (reverted)

REFERENCE RAMP, measured along the pale fish's own axis in f_005 (patches at +0, -26, -50, -74,
-96, -118 px from the eye, r=14):
  head       rgb 0.447 0.383 0.383  lum 0.402
  cheek      rgb 0.598 0.467 0.459  lum 0.505
  mid-body   rgb 0.685 0.561 0.582  lum 0.600
  rear-body  rgb 0.727 0.646 0.709  lum 0.677
  tail-base  rgb 0.751 0.726 0.840  lum 0.746
  tail       rgb 0.826 0.738 0.883  lum 0.781
So a near-2x value ramp, warm brown head to cool lavender-white tail, monotone along the body.

OUR PALE FISH IS FLAT: head 0.873, mid 0.783, rear 0.850, tail 0.853 - no ramp, and not even
monotone. That is why it disappears against pale petals and why the reference's head reads clearly
against them in the crop.

IMPLEMENTED AND REVERTED: a ramp in body.gdshader, base *= mix(vec3(1.0), ramp*rampTint, uPearl)
with ramp = mix(1.0, 0.52, pow(smoothstep(-0.20, 0.95, vL.x), 1.2)) and a warm tint toward
vec3(0.94,0.80,0.80) at the head. The rendered frame at t=15 was BIT IDENTICAL to the frame before
the change (md5 b2b57c28 both), and the body-axis luminance profile x=80..190 px was identical to
two decimal places. So the body shader's base is not what paints the pale body's visible colour -
something downstream (the scale-texture overlay mesh, or the else-branch StandardMaterial3D with
albedo 0.69 0.5 0.5 for the pearl) carries it. Reverted so the tree does not carry a dead edit.

NEXT: identify which material actually paints the pale body before writing another ramp. The
instrument for that is a per-material isolation render (hide one overlay at a time), not another
colour tweak.

## Dec 12 07:53 - the pale fish is drawn by proc.gdshader, not body.gdshader (my instrument error)

WHY THE RAMP WAS INERT: this lane's fish are built by _make_model_fish (ProcFish.build + proc.gdshader
+ eye.gdshader), NOT by _make_fish (fish.json meshes + body.gdshader + fin.gdshader). Both builders
exist in main.gd, 20 lines apart. I edited body.gdshader for two rounds and then, to prove the point,
three separate material overrides - body shader ALBEDO forced red, sm2 albedo magenta, fin colours
magenta - ALL produced pixel-identical frames while a water.gdshader override changed the frame by
255. The water test is what proved the export path was fine and the fish materials were simply not
the ones on screen. That is the fifth inert-change class tonight and the first one where three
independent probes were needed to find the layer.

MEASURED RAMP NOW IN proc.gdshader, fitted to the reference through a UV probe (an FT_UVDBG frame
that writes vUV.x into the red channel; the body spans vUV.x 0.355 to 0.62 on screen, so the ramp is
mapped to that range rather than 0..1, which is why the first two attempts barely varied across the
body):
  hp    = smoothstep(0.355, 0.62, vUV.x)
  rampv = mix(0.373, 0.729, hp)
  warm  = mix(vec3(1.10, 0.90, 0.86), vec3(1.0), uDark)   // the body measured COOL (B above R) and
                                                          // ramping the level alone made it grey
Result at t=15, seed 7, patches on the body axis:
  head lum 0.449 (reference 0.402), R-B +0.057 (reference +0.064)
  mid  lum 0.617 (reference 0.600), R-B +0.132 (reference +0.103)
  rear lum 0.833 (reference 0.677)  <- still too bright; the rear sample sits near the fin base and
                                       the ramp factor at that vUV is 0.73 against a 0.87 baseline.
Before this change the same patches read head 0.868, mid 0.784, rear 0.855, i.e. flat.

OPEN: the rear third is still ~0.15 above the reference, and the visual read is a warmer, darker
fish overall rather than the reference's cream body with a brown head. The numbers at head and mid
match; the judgement of whether the whole-body darkening is right belongs to the critic, not to me.

## Dec 12 07:55 - six-patch fit attempted as a closed loop; converged at the head, diverged at the rear

Main's read is right and it is in the reference numbers I already had: the hue ramp REVERSES. R-B by
patch: head +0.064, cheek +0.139, mid +0.103, rear +0.018, tail-base -0.089, tail -0.083, while
luminance climbs 0.402 to 0.781. A single warm term across the body gives a chocolate pearl - warm
everywhere, cool nowhere except the fins - which is exactly what the three-point fit produced.

WHAT I BUILT: /tmp/fit6.py, a closed loop that writes the six measured colours into the shader,
exports, renders, measures the six patches on OUR fish at t=15 seed 7, and adds the residual back
into the constants. Four iterations, ~10 s each, so a colour fit costs a minute rather than a night
of guessing.

WHAT IT DID: at the head it converged - lum 0.404 against 0.402, R-B +0.063 against +0.064. From the
mid backwards it diverged: R-B at patch 3 went to -0.322 against a target of +0.018 and the constants
were driven to saturated extremes (c3 0.805/0.790/0.000, c4 1.000/1.000/0.838) while still missing.

WHY, AND IT IS THE SAME CLASS AS THE REST OF TONIGHT: the loop was correcting the wrong places. The
u -> screen-x mapping came from a SIX-SAMPLE UV probe (vUV.x 0.36 at x=80 through 0.58 at x=120), and
a linear fit through six samples of a curved mapping puts patches 3-5 on the wrong part of the body.
A closed loop against a wrong coordinate map does not fail by stopping; it fails by driving the
parameters somewhere absurd while the residual stays large. That is worth knowing as a shape, not
just as an incident.

REVERTED to the three-point fit (2a2d9ba). NEXT: dump vUV.x PER PIXEL along the body (an FT_UVDBG
frame already writes vUV.x into the red channel - read the whole row, not six points), build the
u -> x table from that, then re-run the loop unchanged. The loop itself is sound and cheap; only its
coordinate map was wrong.

## Dec 12 07:57 - six-patch fit at 3x: the readings did not move, and the constants ARE in the pack

Set up properly this time: a per-pixel UV table from an FT_UVDBG frame at 3x (1236x2745, the fish is
105 px from eye to peduncle there, against 31 px at 1x, so six patches are actually resolvable), the
body spanning vUV.x 0.235 at the snout to 0.643 at the peduncle, probes at x 267/288/309/330/351/372
on y=1332 - verified by drawing the probe lines on the crop, so they land on the fish.

The loop then produced IDENTICAL readings on every iteration - lum 0.442 0.470 0.485 0.498 0.539
0.639, R-B -0.028 -0.026 -0.024 -0.024 -0.022 -0.116 - while the constants it wrote moved to
saturated extremes, and `strings out/index.pck` confirms the pack contains the final values
(c0 0.493,0.150,0.062; c3 1,1,1). So the constants reach the pack and the sampled pixels do not
come from the branch that uses them, at least not at those coordinates.

That is the same class as the body.gdshader error earlier tonight, and I am not going to fit a fourth
time before identifying the surface. NEXT: an isolation render that paints the fin<0.5 branch
magenta and the fin branch green at 3x, so the probe coordinates can be checked against the branch
that actually covers them. Only then is a colour fit meaningful.

Branch left at the committed three-point ramp (HEAD, tree clean). The loop script /tmp/fit6.py and
the UV table above are the reusable parts.

## Dec 12 07:58 - branch paint: neither branch colour appears, so the surface is a third thing

The isolation Main asked for, run at 3x: proc.gdshader's ALBEDO overridden to magenta on the body
branch (fin < 0.5) and green on the fin branch, EMISSION zeroed.

RESULT: zero magenta pixels, zero green pixels anywhere in the frame, and the pale fish turned
uniformly neutral grey (0.44/0.44/0.46 at the head through 0.61/0.63/0.73 at the peduncle) where the
committed three-point ramp had it warm (0.48/0.39/0.42 through 0.81/0.74/0.76).

So the override takes effect on SOMETHING - the fish's colour changed - but neither branch colour
reaches those pixels. The only consistent reading is that the surface being sampled is not drawn with
this shader's ALBEDO, while something else this shader emits (the warm emission terms it adds to
col, which the override zeroes) was tinting it.

That is a third layer under the same defect, and inference has now failed three times in a row:
body.gdshader was the wrong file, the six-patch loop was sampling something that did not respond,
and the branch paint shows the surface is not either branch of the right file. STOP INFERRING.

NEXT RUN, in this order, no colour work until it is done:
1. Enumerate what is actually drawn at those pixels: hide MeshInstance3D nodes one at a time by node
   path in _make_model_fish and _make_fish, rendering after each hide, until the fish disappears.
   That names the node. One render per node, and the node list is small.
2. Print the material_override class and shader path of that node at runtime (a one-line print).
3. Only then decide where the gradient belongs.

The colour targets are settled and do not need re-deriving: six patches, lum 0.402/0.505/0.600/0.677/
0.746/0.781 and R-B +0.064/+0.139/+0.103/+0.018/-0.089/-0.083, from the reference's pale fish.

## Dec 12 08:00 - ROOT CAUSE of the three inert results: OS.get_environment inside a shader

`SHADER ERROR: Unknown identifier in expression: 'OS'.` Godot shaders cannot call OS.get_environment.
Every debug hook I gated that way made proc.gdshader FAIL TO COMPILE, and Godot then drew the mesh
with a default material - which is why the branch paint produced a grey fish with no magenta and no
green, and why the six-patch loop returned identical readings on every iteration while the constants
reached the pack. The grey I read as "a third surface" was a compile fallback.

Three failures, one cause, and the log said so in a line I had been filtering out because my greps
looked for "SCRIPT ERROR" and the shader reports "SHADER ERROR" and "Shader compilation failed".
Any change to a shader now gets: run once, grep the whole log for SHADER ERROR, then measure.

THE UV TABLE WAS ALSO AN ARTEFACT of the same bug - it was read off a fallback material. The real
table, from a uDbg UNIFORM instead of an env var: snout vUV.x 0.24, eye 0.424, peduncle 0.80.

SIX-PATCH FIT NOW CONVERGES. Loop /tmp/fit6.py, 3x render, probes at the six u breakpoints
(x 268/284/301/317/331/358 on y=1332). Fitted albedo constants (these are INPUTS, not the reference's
pixel values - lighting sits between them):
  c0 vec3(0.350,0.236,0.161)  c1 vec3(0.665,0.432,0.336)  c2 vec3(0.702,0.530,0.472)
  c3 vec3(0.806,0.626,0.600)  c4 vec3(0.655,0.652,0.692)  c5 vec3(1.000,0.948,1.000)
Residual at 3x: lum within 0.016 and R-B within 0.013 at all six patches. Re-checked at the PHONE
resolution 412x915 (probes 89/95/100/106/110/119 on y=444): lum 0.394 0.519 0.601 0.658 0.766 0.752
against 0.402 0.505 0.600 0.677 0.746 0.781, R-B +0.066 +0.151 +0.107 -0.008 -0.090 -0.041 against
+0.064 +0.139 +0.103 +0.018 -0.089 -0.057. Max error 0.029 luminance, 0.026 R-B, and the hue
REVERSAL is present: warm head, warm cheek, cool tail.

uDbg is a uniform now (0 normal, 1 UV dump, 2 branch paint), set from main.gd. That is the correct
way to gate a debug path in a shader and it is the fix for the class of failure above.

## Dec 12 08:01 - dense profile: the six points match and the curve between them does not

Sampled both fish densely along their own axes, u measured from the eye (u=0) toward the peduncle
(u=1), patch radius 4 px on the reference, 3 px on ours.

REFERENCE (f_005, eye at y318 x705, L=118 px, direction (dy,dx)=(+0.24,-0.97)):
  u  +0.1  lum 0.523  R-B +0.072
  u  +0.2  0.519  +0.144
  u  +0.3  0.481  +0.134
  u  +0.4  0.601  +0.119
  u  +0.5  0.564  +0.100
  u  +0.6  0.550  +0.106
  u  +0.7  0.613  +0.056
  u  +0.8  0.708  -0.083
  u  +0.9  0.753  -0.156
  u  +1.0  0.831  -0.087
Shape: a FLAT dark warm zone 0.48-0.61 from just behind the eye to u 0.7, then a smooth climb to
0.75-0.83 with the hue crossing to cool from u 0.8.

OURS (3x render, eye at x267, L=91 px):
  u +0.05 lum 0.397  R-B +0.068
  u +0.12 0.424  +0.088
  u +0.19 0.512  +0.146
  u +0.25 0.554  +0.174
  u +0.32 0.577  +0.130
  u +0.38 0.606  +0.096
  u +0.45 0.649  +0.088
  u +0.52 0.666  +0.073
  u +0.58 0.656  -0.031
  u +0.65 0.677  -0.099
  u +0.71 0.790  -0.087     <- STEP: +0.113 in 0.06 u
  u +0.78 0.858  -0.071
  u +0.85 0.855  -0.068
  u +0.91 0.832  -0.062
  u +0.98 0.803  -0.050

TWO SEPARATE DEFECTS, exactly the two diagnoses Main named:
1. A STEP between breakpoints c3 (u 0.63) and c4 (u 0.81): +0.113 luminance in 0.06 u, where the
   reference climbs smoothly across the same span. That is the hard seam in the crop, and it is an
   interpolation artefact, not a wrong constant.
2. THE SHAPE IS WRONG BEFORE THE SEAM. The reference is FLAT and dark (0.48-0.61) from the eye to
   u 0.7 and climbs only in the last third. Ours climbs steadily from the eye (0.40 at u 0.05 to 0.68
   by u 0.65) - so the dark zone is too short at the head and too long at the body, which is why the
   crop reads as a brown BODY with a cream tail rather than a brown HEAD on a cream body.

FIX, next run: stop fitting six patch values. Take the reference's dense samples (u 0.1 to 1.0 above)
as the curve, resample them into the shader's breakpoints, and fit SCALE only - the shape comes from
the measurement, not from six numbers that happen to land on it.

## Dec 12 08:04 - dense 10-point gradient, scale-only fit: the seam is gone

Method as assigned: the reference's DENSE samples (u 0.1 to 1.0, ten points behind the eye) are the
curve, and only a single scale factor is fitted - not ten free constants. That distinction mattered:
fitting ten constants diverged (residual max 0.168, constants driven to 0.674/0.186/0.000) because
adjacent constants fight over the same three-pixel probes. Ten constants with a single scale is
stable and the shape comes from the measurement.

Scale sweep, residual against the dense reference at 3x:
  0.85  mean|d| 0.058  max 0.232
  0.95  mean|d| 0.056  max 0.175   <- shipped
  1.05  mean|d| 0.079  max 0.142
Residual curve at 0.95: +0.040 +0.034 +0.054 -0.023 -0.003 +0.091 +0.076 +0.015 -0.049 -0.175
(u 0.1 to 1.0). Positive through the head and mid, negative at the tail: our range is NARROWER than
the reference's - lighting compresses it - and no single scale can widen a range, which is why the
tail stays 0.175 short.

THE SEAM IS GONE. The u 0.6 to 0.7 step was +0.113 in the six-point fit; it is now +0.047 across
0.1 u, against the reference's own +0.063. Ten points at 0.1 spacing hold the flat zone, the corner
and the climb, which six could not.

KEPT FOR THE NEXT RUN: uScale is a uniform (default 0.95, FT_SCALE overrides), uDbg is a uniform
(0 normal, 1 UV dump, 2 branch paint), and no shader reads OS.get_environment any more.

## Dec 12 08:05 - body flattened to cream; two station tables

The dense gradient is behind uBodyGrad (default 0) and the body is the flat cream it was. It belongs
on the TAIL FAN - the reference's body is near-uniform warm cream and applying the curve there made a
purple-grey body with a hard gill edge, which is a hue the reference does not contain.

BODY, three stations, mean rgb / luma, reference vs ours (ours after flattening):
  behind gill  ref 0.607 0.479 0.455 / 0.515   ours 0.663 0.600 0.584 / 0.617
  mid-body     ref 0.717 0.587 0.601 / 0.628   ours 0.862 0.813 0.832 / 0.830
  peduncle     ref 0.734 0.666 0.744 / 0.695   ours 0.869 0.823 0.845 / 0.839
So the flat body is uniformly 0.10 to 0.20 too bright, and less warm: at mid-body the reference is
R-G +0.130 and ours is +0.049.

TAIL FAN, same three stations:
  fan base     ref 0.854 0.683 0.695 / 0.736   ours 0.838 0.802 0.835 / 0.816
  fan mid      ref 0.645 0.689 0.847 / 0.694   ours 0.728 0.673 0.704 / 0.693
  fan tip      ref 0.648 0.684 0.844 / 0.692   ours 0.655 0.652 0.768 / 0.666
Luma is close at mid and tip. THE GAP ON THE TAIL IS HUE, NOT VALUE: the reference's fan goes strongly
blue-lavender away from the base (R-B -0.196 at the tip) while ours only reaches -0.113. That is the
fin picking up less of the water colour than the reference's does - a transmission/alpha term, not a
gradient.

## Dec 12 08:08 - body level and warmth landed; the "tail" stations were sampling the body

BODY, the four numbers from the table (level down, warmth up) as one multiply, vec3(0.83,0.72,0.72)
on the pearl, reference against ours:
  behind gill  ref 0.607 0.479 0.455 / 0.515   ours 0.583 0.479 0.469 / 0.509   (was 0.663 0.600 0.584)
  mid-body     ref 0.717 0.587 0.601 / 0.628   ours 0.739 0.631 0.659 / 0.666   (was 0.862 0.813 0.832)
  peduncle     ref 0.734 0.666 0.744 / 0.695   ours 0.742 0.634 0.664 / 0.670   (was 0.869 0.823 0.845)
Body luma is now within 0.04 at all three stations and R-G at mid-body is +0.108 against +0.130.

MY "TAIL" TABLE WAS WRONG. The fan stations were placed at +30/+46/+64 px from the eye on a 118 px
reference body scaled to a 30 px body on ours - so all three landed INSIDE the body, and the "fan"
numbers were body numbers. That is why the fan transmission term changed nothing measurable: I was
measuring somewhere else. The correct fan extent at 1x, measured on the row through it, is x 119 to
185 with the peak at 149-161.

So the fan term (mix toward uWaterCol * 1.45 at 0.75 strength) is UNVERIFIED - it may help, hurt or
do nothing, and the current table cannot say. Next run: place the fan stations on the fan, then
report the same six stations.

## Dec 12 08:09 - fan stations finally ON the fan; transmission is now a function of vB

The earlier "fan" table was body. Corrected stations, reference sampled along its own axis beyond the
peduncle (u 1.08 / 1.30 / 1.52), ours at x 124 / 152 / 178 on y=470 - inside the measured extent
119 to 185:
  station  REFERENCE               OURS (u-dependent transmission)
  base     0.867 0.759 0.894/0.806  0.654 0.689 0.851/0.697
  peak     0.934 0.847 0.862/0.875  0.920 0.886 0.991/0.908
  tip      0.965 0.914 0.997/0.939  0.835 0.845 0.970/0.856
The reference's fan is BRIGHT - 0.81 to 0.94 - and only mildly blue (R-B -0.027 base, -0.032 tip). The
-0.196 I reported earlier came from the mis-placed stations and is withdrawn.

Transmission is now tr = 0.05 + 0.70 * smoothstep(0.05, 0.95, vB) with a 1.16 value lift, replacing
the constant mix. Peak improves to 0.908 against 0.875, but the BASE is now too dark and too blue
(0.697 vs 0.806, R-B -0.197 vs -0.027): tr rises too early, so the base picks up water where the
reference is still dense and warm. Next: delay the onset to vB 0.35 and lift the base value.

## Dec 12 08:10 - the fan's pixel value is not set by col; parked behind a flag

Tested the light-transmission version (mix toward vec3(0.98,0.97,0.96), onset vB 0.35):
  base 0.697 (unchanged - the term does not reach the base at all)
  peak 0.847 (worse than 0.908)
  tip  0.798 (worse than 0.856)
Adding a NEAR-WHITE mix made the tip DARKER. That is only possible if `col` is not what sets the
fan's visible value: the fin branch also writes `alpha` and `emis`, and the composite is dominated by
those. So the fan needs the same enumeration the body needed - which of col / alpha / emis /
BACKLIGHT actually moves the pixel - before another transmission variant is worth trying.

Parked behind uFanTrans (default 0) so the branch carries only the verified body fix. The body is
green; the fan is unmeasured, not wrong.

## Dec 12 08:11 - the fan composite, written down

The fin branch in proc.gdshader, in order:
  base   = mix(vec3(1.0,0.94,0.88), vec3(1.0,0.76,0.64), smoothstep(0.1,0.95,vB))
  col    = mix(base, mbase, uDark) * (0.90 + 0.14*ray2)          // ray2 = striation brightness
  [transmission mix, now behind uFanTrans]
  rim    = smoothstep(0.90,1.0,vB); col += rimTint * rim          // edge term at the very tip
  alpha  = mix(0.92, ..., smoothstep(0.08,0.95,vB)) * (0.78 + 0.22*ray2)
  if (vFid < 2.5) alpha *= 1 - smoothstep(thr-0.05, thr, vB)      // striation CUTOUT near the tip
  emis   = warm * (0.05 + 0.18*vB + 0.2*fres) * (0.6 + 0.8*ray2)  // rises with vB
  then, after the branch: col = mix(col, uWaterCol, fogf*0.22); emis += uWaterCol * cf * ...

TWO MECHANISMS IN THAT EXPRESSION EXPLAIN A TIP THAT DOES NOT FOLLOW `col`:
1. alpha RISES with vB (about 0.72 at the base to 0.92 at the tip). Higher alpha means the fin covers
   the background more, so a pixel near the tip is a BLEND of fin and background, and the background
   there is bright water. Changing the fin's colour moves that blend less than it moves the fin.
2. the striation CUTOUT makes alpha fall again in stripes near the tip, so the tip's measured value is
   partly background by construction - and the background must be sampled at the same station to know
   what fraction.

So the 0.08 tip deficit may not be a fin colour at all. That is the hypothesis the four-channel
enumeration has to test, and the background station is part of it.

## Dec 12 08:14 - alpha and the water behind the fin, measured at 1x frame 15.10

Two new debug paths, both inert at default: uDbg 4 = ALPHA DUMP (EMISSION = alpha as grey, opaque),
uDbg 5 = FIN HIDE (the fin branch writes alpha 0 so the water behind shows through).
Env: FT_ALPHADBG=1 / FT_FINHIDE=1. Fin located by differencing the normal and fin-hidden renders,
so the probe is placed by the measured silhouette, not by assumed geometry.

FOUR STATIONS along the fan, axis from the attached edge (x 186) to the free edge (x 71):
  station    x   n   fin RGB              finLum  water  alphaEnc
  attach   186   6  0.751/0.696/0.775     0.719   0.687   0.273
  mid      138  52  0.890/0.812/0.825     0.828   0.690   0.727
  near-tip 100  55  0.792/0.667/0.682     0.697   0.347   0.869
  free-tip  76  25  0.714/0.624/0.659     0.648   0.290   1.000

THREE FINDINGS:
1. THE FREE-TIP STATION IS NOT ON A CUTOUT. The alpha dump is saturated there, and the water behind
   it is dark (0.290 against 0.687 behind the attached edge), so the background contributes nothing to
   that pixel. The tip's deficit is the FIN'S OWN output. Main's water hypothesis is answered: our
   water behind the tip is dark, but at alpha 1 it cannot reach the pixel.
2. THE ATTACHED EDGE IS A BLEND, NOT THE FIN. Six fan pixels, alpha at the bottom of the dump, and the
   water behind it is 0.687 against a measured 0.719 - the pixel is almost entirely body. THAT is why
   the base was bit-identical when the fin's colour changed: the fin contributes a few per cent there.
3. THE VALUE PROFILE RUNS THE WRONG WAY. Ours: 0.719 attach, 0.828 mid, 0.697, 0.648 free tip - peak
   near the body, falling 0.18 to the free edge. Reference: 0.806 base, 0.875 peak, 0.939 tip - rising
   0.13 to the free edge. That is a bigger defect than the 0.08 tip gap I reported, and it is a shape
   difference, not a level.

CALIBRATION NOT ESTABLISHED: the analytic alpha is 0.72-0.92 at the base and 0.43-0.55 at the tip, and
the dump's encoded readings do not reproduce those numbers (emission passes through the tonemapper). So
the alpha column is trustworthy only as an ORDERING and a saturation, not as an absolute value. The
ordering and the saturation carry findings 1-3 above; the numbers do not.

HARNESS, TWO TRAPS, both cost renders today:
- FT_SHOTS must be >= 3. At FT_SHOTS=1 the screenshot at 15 s comes back fully black at both 1x and 3x.
- FT_WARP is in FRAMES (903 = 15.05 s), not seconds. FT_WARP=15 lands at 0.27 s on a black frame.
- the 3x resolution renders returned black all session at a working FT_SHOTS; 1x renders normally.

## Dec 12 08:15 - CORRECTION: the four stations in the previous entry were not four fan stations

I checked the crop against the geometry instead of trusting the component label. The component spanning
x 70-187 contains the caudal fan AND the pectoral/dorsal fins. Of my four stations, x 186 and x 138 are
on the caudal fan; x 100 and x 76 are on other fins over the body. The "free tip saturated alpha" and
"attached edge is a body blend" findings in the entry above are withdrawn: they describe a pectoral fin.

THE CAUDAL FAN, measured properly (x 125-187, over open water, water behind 0.675-0.687 and constant):
  station     x   fan px  finLum  water  alphaMax  alphaLin  implied fin colour
  attach    128    26     0.829   0.675   0.906     0.806        0.866
  mid       146    85     0.803   0.687   0.823     0.652        0.866
  near-edge 170    65     0.771   0.679   0.624     0.354        0.938
  free-edge 182    17     0.723   0.687   0.561     0.280        0.814

WHAT THIS SAYS:
1. THE FIN'S OWN COLOUR IS ALREADY RIGHT. Solved for the fin behind the blend, it is 0.87 at the
   attachment and stays 0.87-0.94 along the fan - flat, as designed, chroma moving and value not.
2. THE FAN'S VALUE FALLS BECAUSE ALPHA FALLS, NOT BECAUSE THE COLOUR DOES. alphaMax runs 0.906 to
   0.561, so at the free edge 72 per cent of what we measure is water at 0.687 - and that water is
   DARKER than the fin, so every point of transparency we add drags the pixel down. 0.723 measured
   against a fin of 0.87 is exactly that dilution.
3. THE ALPHA DUMP IS CALIBRATED AFTER ALL, and the previous entry's caveat is withdrawn with a reason:
   the analytic formula gives 0.92 * (0.78..1.0) at the base and 0.55 * (0.78..1.0) at the tip, and the
   column MAXIMA (0.906 and 0.561) reproduce it. My earlier mismatch came from taking medians across
   the ray gaps, which mixes transparent gaps into the number. Max within a column, not median.
4. THE DEFECT IS A DIRECTION, NOT A LEVEL. The shader fades the fan to 45 per cent transparent at the
   tip; the reference's tip is its BRIGHTEST point at 0.939. Testable prediction for the next run:
   raise the alpha floor at the free edge from 0.55 to about 0.90 with the colour untouched, and the
   free edge lands at 0.90*0.87 + 0.10*0.687 = 0.852 linear, about 0.93 encoded, against the
   reference's 0.939. If it lands there, the fan's value problem was transparency and nothing else.

## Dec 12 08:15 - fog ablation: the fog is innocent of the fall

uNoFog (env FT_NOFOG) zeroes the depth mix `col = mix(col, uWaterCol, fogf*0.22)`. Same frame, same four
caudal stations, one render:
  station      fog ON   fog OFF   delta
  attach        0.829     0.868    +0.039
  mid           0.803     0.825    +0.022
  near-edge     0.771     0.780    +0.010
  free-edge     0.723     0.729    +0.006
The fall SURVIVES the ablation and steepens: 0.106 with fog, 0.139 without. Fog adds a near-uniform
darkening that is largest at the attachment (+0.039) and smallest at the free edge (+0.006) - so fog is
not the cause of the shape, and removing it would make the shape slightly worse.

WHAT THE SHAPE IS: alpha. The fan's alpha falls 0.806 to 0.280 (linear, from the column maxima) and the
water behind the fan is 0.675-0.687, DARKER than the fin's own 0.866. So every point of transparency
drags the pixel toward 0.687. Checked against the blend, not asserted:
  attach:    0.806*0.866 + 0.194*0.675 = 0.829   measured 0.829
  free-edge: 0.280*0.870 + 0.720*0.687 = 0.739   measured 0.729
The model reproduces both ends without a free parameter, which is what makes alpha the answer and the
colour innocent.

NEXT TEST, one render: raise the alpha floor at the free edge from 0.55 to 0.90, leave col alone. Predicted
free edge 0.90*0.87 + 0.10*0.687 = 0.852 linear, about 0.93 encoded, against the reference's 0.939.

## Dec 12 08:16 - two ablations that should have moved the free edge and did not

ALPHA FLOOR, uAFade 0.55 -> 0.90 (env FT_AFADE), colour untouched, one render:
  attach 0.829 -> 0.829 (+0.000)   mid 0.803 -> 0.803 (+0.000)
  near-edge 0.771 -> 0.783 (+0.012)   free-edge 0.723 -> 0.726 (+0.004)
Predicted +0.06 at the free edge. Got +0.004. The alpha change is not reaching the pixel.

STRIATION CUTOUT disabled (uNoCut, env FT_NOCUT), one render:
  attach +0.000   mid +0.000   near-edge +0.004   free-edge +0.025
and the alpha DUMP's maximum at the free edge is unchanged at 0.561 with the cutout off, so the cutout
was never what limited that station either.

WHY: THE FREE-EDGE STATION IS A RIM PIXEL, NOT A MATERIAL PROBE. Measured mask coverage per column -
mask pixels over the column's span - is 1.00 from x 128 to x 164, 0.90 at x 170, and 0.44 at x 182. The
free-edge station sits where the fan's mesh covers under half of each pixel, so its value is dominated by
mesh-edge antialiasing against the water, and no material term can move it much. Arithmetic check with
coverage 0.2: alpha 0.58 gives 0.705 and alpha 0.90 gives 0.720, so +0.015 is the most that station can
show - which is the order of what it did show. The station cannot discriminate; the null is the station's
fault, not the term's.

STATISTIC SENSITIVITY, same pixels, four ways:
  station      x   n   median  p75    p90    max    cover
  attach     128  26   0.829  0.852  0.880  0.916   1.00
  mid        146  85   0.803  0.842  0.866  0.921   1.00
  near-edge  170  65   0.771  0.801  0.818  0.837   0.90
  free-edge  182  17   0.723  0.733  0.748  0.762   0.44

UV DUMP AT THE SAME STATIONS (uDbg 1: R = vUV.x, G = vUV.y), one render:
  vUV.y = 0.116 at the attachment, 0.506 mid, 0.773 near-edge, 0.788 free-edge; range over the fan
  0.051 to 0.89. So vB does run radially, as assumed, but it only reaches 0.79 at the free edge, not 1.0,
  and the alpha floor change should still have moved alpha from 0.58 to 0.90 there. It did not reach.

WHAT SURVIVES AND WHAT IS WITHDRAWN:
- WITHDRAWN: the "no free parameter" claim. The free-edge alpha of 0.280 that the model used came from a
  rim pixel with 0.44 coverage, so the arithmetic that reproduced 0.729 was partly circular. The
  attachment end of that arithmetic stands (coverage 1.00); the free edge does not.
- WITHDRAWN: the shape inversion as a measured fact. Over the covered span the fall is 0.88 to 0.82 at
  the 90th percentile, about 0.06, not the 0.19 the median suggested.
- STANDS: fog is innocent (removing it steepens the fall). The fan's own colour is flat where coverage is
  full. vB runs radially and tops out near 0.79.
- NEXT: re-measure the reference fan with the SAME statistic and the SAME coverage filter before any
  shape claim, and drop every station whose column coverage is below about 0.9.

## Dec 12 08:17 - attempt at the reference fan, failed to locate it, one usable fact

I extrapolated the reference fan's position from the eye coordinate (318,705) and the body axis and cropped
y 240-360, x 760-940. The crop is NOT the fan: it is bright lavender background with pale out-of-focus
blossoms. Region mean luma 0.746, so I cannot threshold the fan out of that background at all.

THE USABLE FACT: the reference's background around the pale fish is BRIGHT, about 0.75, against our water
behind the fan at 0.687. Our water is 0.06 darker there. Consequences:
- For a translucent fin, 0.06 of background difference passes through at (1-alpha): at alpha 0.5 it is
  0.03 of the gap, small but real and in the direction that makes OUR fin look darker for the same
  material.
- The reference tip at 0.939 sits ABOVE its own background at 0.75, so that tip cannot be a translucent
  blend at all - a blend against 0.75 tops out at 0.75 unless the fin is brighter than the water. Its fin
  must be near-opaque and brighter than the water, which is Main's transmission reading and not the
  fading reading.

NEXT: locate the reference fan by eye from a crop first, then measure it with the same 90th-percentile
statistic and the same coverage filter. Do not extrapolate the position from the eye coordinate again -
that is the fifth coordinate claim in this lane and the fourth one to be wrong.

## Dec 12 08:17 - the reference fan is LOCATED by eye, and it is not where I extrapolated

Two crops read directly. The full frame shows the pale fish at x 560-730, y 200-350 facing right, eye at
(313, 703) confirming the earlier fix. The body's head fills x 470-760 and the fish faces RIGHT, so the
caudal fan is to its LEFT, which is the large translucent sheet sweeping up and left at roughly
x 340-540, y 150-300. My earlier extrapolation put the fan at x 760-940 - the opposite side - because I
applied the body axis backwards. That is the fifth coordinate claim in this lane and the fourth wrong one.

THE REFERENCE FAN REGION: x 340-540, y 150-300, and it is a hard measurement target for three reasons
that all have to be handled before any number from it is worth anything:
1. it overlaps the black moor's dorsal fin at its lower right;
2. a cherry blossom sits over its upper edge, and blossoms are the brightest thing in the frame;
3. the reference background there is bright (about 0.75), so the fan is a pale object on a pale ground
   and a luma threshold cannot separate them. Segmenting it needs the fan's own pink-to-lavender chroma,
   not brightness.
Crop saved for the next run at /downloads/REF_fan_candidate.png.

THE INSTRUMENT FOR IT, fixed in advance so the next run cannot choose it after seeing the numbers:
90th percentile within a column, coverage filter at 0.9 on BOTH images, stations dropped rather than
averaged, and the fan's own mask built from chroma plus a connected-region check against the blossom.

## Dec 12 08:18 - the reference fan's chroma, sampled by eye before any mask exists

Points picked from the verified crop (/downloads/REF_fan_candidate.png, region x 330-570 y 130-330 at 3x)
and sampled as a 5x5 median. Coordinates are in the full 960x720 reference frame:
  point       R      G      B     lum    sat    R-B     G-B
  fan_A     0.918  0.878  0.996  0.899  0.118  -0.078  -0.118   (y175 x450)
  fan_B     0.886  0.827  0.910  0.848  0.091  -0.024  -0.082   (y190 x470)
  fan_C     0.929  0.886  0.976  0.900  0.092  -0.047  -0.090   (y165 x500)
  fan_D     0.855  0.816  0.910  0.824  0.103  -0.055  -0.094   (y200 x430)
  fan_E     0.855  0.800  0.906  0.819  0.117  -0.051  -0.106   (y212 x480)
  blossom   0.984  0.765  0.847  0.819  0.223  +0.137  -0.082   (y145 x550)
  blossom2  0.824  0.796  0.937  0.815  0.151  -0.114  -0.141   (y320 x520)
  water     0.694  0.718  0.902  0.726  0.230  -0.208  -0.184   (y140 x355)
  water2    1.000  0.937  0.969  0.951  0.063  +0.031  -0.031   (y220 x560)

WHAT THE MEASUREMENT SAYS, and it is not "pink-to-lavender separates cleanly":
- the fan's R-B is -0.024 to -0.078, nearly neutral and slightly cool, at lum 0.82-0.90;
- open water is far cooler, R-B about -0.21, sat 0.23;
- a WARM blossom is clearly separate, R-B +0.14;
- but a PALE COOL blossom at (y320 x520) reads R-B -0.114, which sits BETWEEN the water and the fan.
So warm blossoms are separable by chroma and pale cool ones are not, and the second bright point I sampled
at (y220 x560) is lum 0.951 with R-B +0.031 - inside the fan's own band. THE CHROMA BAND ALONE WILL NOT
BUILD THIS MASK. The connected-region check has to do real work, not confirm: the fan is the large
connected component whose interior is in the band, and bright isolated patches inside the band get
excluded by size and by not being contiguous with the fan's body attachment.

The fan's own level is 0.82-0.90 at these five points, which is consistent with the 0.806-0.939 range the
reference was previously credited with. Nothing here contradicts the reference being brighter than our
fan; it is the SHAPE that is still unmeasured.

## Dec 12 08:19 - mask parameters PRE-REGISTERED, committed before the mask was ever computed

1. MINIMUM COMPONENT SIZE: 1500 px. Derivation, not a preference: the pale fish's body length is L = 118 px
   (the settled fix). A caudal fan of this form is about as tall as the body is long and about half as
   wide, so its expected area is roughly L*L*0.3 = 4200 px; 1500 px is 36 per cent of that. Below it the
   component is too small to be a caudal fan of this fish. Note honestly that this does NOT separate the
   fan from a blossom: a blossom in this frame is about 70 px across, roughly 3800 px, which is the same
   order. Size is a floor, not a discriminator; the next rule is what discriminates.
2. "CONNECTS TO THE BODY": the component must come within 8 px of the body mask, where the body mask is
   the pale region (lum > 0.70) inside a 40 px disc centred on the eye at (703, 313). 8 px is derived from
   the fan's own ray spacing near the peduncle - the rays are 2 to 4 px apart where they converge, so a
   gap of up to 8 px between the nearest ray pixel and the body is plausible without the component being
   a separate object. A blossom in open water cannot satisfy this rule at any threshold.

FIXED BEFORE THE RUN: p90 within a column; coverage filter 0.9 on both images; stations dropped not
averaged; mask = component meeting both rules above; and if no component meets both, the reference is
reported UNMEASURABLE at this resolution and no number is produced.

## Dec 12 08:18 - the pre-registered mask FAILED, so the reference is UNMEASURABLE at this resolution

Ran the mask exactly as pre-registered. The result is a failure of the rule, reported as such.

THE BAND DOES NOT SEPARATE THE FAN FROM THE BACKGROUND. With R-B in (-0.10, 0.02), lum in (0.72, 0.98):
- the band contains 143,560 px, about 21 per cent of the 960x720 frame;
- the largest component is 57,622 px spanning y 74-359 and x 178-911, i.e. nearly the whole upper frame,
  and it TOUCHES the body disc - because the background surrounds the fish;
- so the pre-registered rule (>=1500 px AND within 8 px of the body) is satisfied by the BACKGROUND, not
  by the fan, and the rule therefore does not discriminate. A number off that mask would be a number about
  the background.

Second route, also failed: restricting to the part of the fan that lies over the dark moor, where contrast
is huge, leaves 89 candidate pixels across 200 columns - too few to profile. The fan crosses the moor over
a small area only.

SO: THE REFERENCE'S FAN SHAPE IS UNMEASURABLE AT 960x720 WITH THIS INSTRUMENT. That was the pre-registered
acceptable outcome and it is the outcome. What is measured is the LEVEL at five hand-picked points
(0.82-0.90), which is consistent with the reference's credited 0.806-0.939; the SHAPE stays open.

THREE INSTRUMENTS THAT COULD STILL MEASURE IT, none of them tried yet, in the order I would try them:
1. A frame where the fan is against the dark moor over a larger area, or against dark water. The video is
   25 s at 60 fps; the fan's position relative to both backgrounds changes, and this frame may be the
   worst one for it. One frame search, no new instrument.
2. A much narrower band from the fan's own five points (R-B between -0.078 and -0.024) PLUS an edge term,
   since the background shares the band but the fan has a visible boundary against it.
3. A frame where the pale fish is larger in frame, if the video has one.

## Dec 12 08:19 - frame-search objective PRE-REGISTERED before any frame is examined

CRITERION, fixed now: maximise N(f) = the number of fan-band pixels (R-B in (-0.10, 0.02), lum in
(0.72, 0.98)) that lie within 3 px of a DARK pixel (lum < 0.30), subject to the pale fish being at least
as large in frame as in the current frame, measured as the frame's count of pale pixels (lum > 0.85)
being at least the current frame's count. The dark moor is the only surround in this footage with enough
contrast to separate the fan from it, so the search is for the frame where the fan lies over the most
moor - not for a frame that merely looks different.

MINIMUM, fixed now: 40 columns each with at least 10 qualifying pixels. If no frame in the 25 seconds
meets it, the reference's fan shape is UNANSWERABLE FROM THIS FOOTAGE and that is the finding.

FALLBACK, fixed now: if the search fails, the fish goes to the critic anyway. The body is measured
(within 0.04 luma at three stations, R-G +0.108 against +0.130), the fan's LEVEL is measured at five
points (0.82-0.90 against a credited 0.806-0.939), and the SHAPE is what this lane cannot measure. The eye
can answer a question the instrument cannot, and a critic saying whether the fan reads as a fin or as a
veil is worth more than another profile attempt.

## Dec 12 08:19 - the frame search ran against the pre-registered criterion and still cannot measure the shape

50 frames examined. Criterion as committed: fan-band pixels within 3 px of a dark pixel, subject to the
frame's pale count being at least the baseline 121,574; minimum 40 columns with at least 10 qualifying
pixels each. Counts for the top frames:
  f_047  3897 px  110 cols  93,557 pale   (fails the size constraint)
  f_042  3659 px   78 cols 107,412 pale   (fails the size constraint)
  f_043  2770 px   56 cols 122,657 pale   (PASSES both)
Exactly one frame passes: f_043.

AND IT STILL DOES NOT MEASURE THE SHAPE, for a reason the criterion did not exclude: the qualifying pixels
in f_043 are SCATTERED across the frame - bbox y 2-695, x 87-953 - because the rule counts any band pixel
near any dark pixel anywhere, and there are dark pixels all over the footage. Applying the coverage filter
to that set leaves exactly ONE column (x 847, n=10, coverage 1.00, p90 0.925). One column is not a profile.

So the rule was satisfied by a set that is not the object. The count criterion needed a coherence term -
contiguity to the body, which the earlier mask had and this search dropped - and without it a count of
scattered pixels passed a test meant for a fin.

CONCLUSION: THE REFERENCE'S FAN SHAPE IS UNANSWERABLE FROM THIS FOOTAGE WITH THE INSTRUMENTS TRIED.
Three attempts (band+component, fan-over-moor restriction, frame search) and each failed at separation, at
size, or at coherence. That is a finding about the footage, not a gap in the build.

WHAT IS MEASURED, for the critic handoff:
- body: within 0.04 luma at three stations; R-G +0.108 against the reference's +0.130.
- fan level: 0.82-0.90 at five hand-picked points; reference credited 0.806-0.939. Not contradicted.
- fan shape: UNMEASURED. The lane cannot say whether the fan rises or falls toward its free edge.
- our own fan: colour flat at 0.866-0.87 where coverage is full; vB tops out at 0.79 so any vB-driven
  term never completes; fog innocent; the free edge is a rim pixel at 0.44 coverage and cannot be probed.

RECOMMENDATION: the critic pass, as pre-authorised. The eye can answer "does the fan read as a fin or as
a veil" in one sentence, which is more than this lane can currently measure.

## Dec 12 08:21 - the critic's verdict, and the first thing it rules OUT

CRITIC VERDICT: a VEIL over the lower two thirds; the wrong end is the FREE EDGE of the middle and lower
lobes; the upper lobe reads as a fin and is right. Middle and lower lobes reach alpha 6.5 and 4.6 at the
free edge with modulation 0.3 and 0.9 - background, not a fin. It could not locate the fan in the
reference crop and has not seen the fan in motion.

FIRST HYPOTHESIS, CHECKED AND RULED OUT: the ray-tip cutout is gated `vFid < 2.5` (proc.gdshader line 143),
so only fins 0-2 get the scalloped termination. The fins are fin_grid(fid) at 1.0 (caudal fan, 30x14 grid),
2.0, 3.0, 4.0, 5.0 (procfish.gd lines 106-140). The gate therefore covers the caudal fan (1.0) AND the
dorsal (2.0), so it CANNOT explain a difference between them, and it cannot explain a difference between
lobes of the caudal fan, which all share fid 1.0. Ruled out as the cause of the critic's split.

OUR OWN FOUR BANDS, same geometry as the crop the critic saw (x 120-215, four horizontal bands), at the
last column with coverage >= 0.9:
  band     xEnd  alphaEnd  modulation  p90
  upper     174   0.413      0.046     0.752
  middle    178   0.557      0.118     0.832
  lower     168   0.639      0.091     0.820
  bottom    170   0.432      0.018     0.728
This does NOT line up with the critic's ranking - it has middle and lower as the strongest, upper and
bottom as the weakest. Which means the critic's four bands and my four bands are not the same objects:
the crop I sent spans x 55-210 y 390-525, so its top band contains the DORSAL fin, not a lobe of the
caudal fan. The critic's "upper lobe" is most likely a different FIN.

NEXT INSTRUMENT, and it is the coherence lesson again: a fid dump (uDbg 6 -> ALBEDO = vec3(vFid/6)) so each
fin is identified by its own id, then per-fid alpha and modulation measured separately. Until the four
objects are identified, "which lobe is wrong" is a claim about an unnamed object.

## Dec 12 08:21 - fid dump added, and it needs a different encode before it can name anything

Added uDbg 6 (env FT_FIDDBG): EMISSION = vec3(vFid/6), ALBEDO 0, ALPHA 1, and the fin-hide branch
narrowed to 4.5 < uDbg < 5.5 so it cannot fire at 6.

IT DID NOT NAME THE FINS, for a reason worth recording: the emitted value passes through the tonemapper, so
vFid/6 comes out on a compressed, non-linear scale (the lowest distinct values in the dump are 0.012,
0.016, 0.020, 0.024 ... rather than the 0.167, 0.333, 0.500 the shader writes). Binning on the written
value therefore selects the wrong pixels: my fid-1 bin took 10,130 px spanning the entire fin set, which is
a bin that has swallowed everything.

FIX FOR NEXT RUN, one line: encode the fid ONE-HOT across the three channels - fid 1 (1,0,0), 2 (0,1,0),
3 (0,0,1), 4 (1,1,0), 5 (0,1,1) - so each pixel's fid is read from the RELATIVE channel magnitudes, which a
monotone global scale cannot change. A compressed scalar cannot be decoded without knowing the map; a
one-hot code can.

What the dump did establish even through the bad binning: the fin pixels in the crop are dominated by ONE
fin id, 10,130 px spanning x 71-352 - so the region the critic saw is mostly a single fin, and its
"upper lobe that reads as a fin" is very likely the DORSAL (a different fid) rather than a lobe of the
caudal fan. That is still a claim until the one-hot dump names it, and it stays labelled as one.

## Dec 12 08:22 - one-hot fid dump: the decode check FAILED, so nothing is read off it

One-hot encode written as committed: body (1,1,1), fid 1 (1,0,0), 2 (0,1,0), 3 (0,0,1), 4 (1,1,0),
5 (0,1,1); decoded by normalising each pixel's RGB by its max channel and matching to the nearest code.

THE COUNT CHECK, which Main specified and which is the whole point of having it:
  whole-frame: body 27,916   fid1 15,110   fid2 0   fid3 0   fid4 0   fid5 0
  in the fin mask: body 4,388   fid1 13,115   others 0   | mask total 18,359, summed bins 17,503
FOUR OF FIVE FIN BINS ARE EMPTY and 856 px are unassigned. By the check, the decode is NOT right and no
measurement is taken from it.

TWO CANDIDATE CAUSES, both plausible and distinguishable next run:
1. The pale fish's other fins are small in this frame and sit in front of the BODY, so their pixels are a
   blend of the fin's code and the body's white behind them, and a blended code decodes to neither. The
   body bin's 4,388 px inside the fin mask is exactly that signature: pixels where hiding the fin changed
   the image because the BODY was showing through it.
2. The other fins are simply not on screen in this frame at this size.
Distinguish them with uDbg 7 = one-hot fid AND the body's alpha set to 0, so every fin pixel is pure code
against the water and no blend can occur. If the bins then populate, cause 1 was right.

RULED OUT BY THE CHECK ITSELF: the tonemapper. The one-hot decode works - body and fid 1 both decode with
counts in the thousands - so the encode is sound and the failure is in the pixels, not the pipeline.

## Dec 12 08:23 - body hidden: the blend hypothesis is REFUTED, and the fins in the crop are all fid 1

uDbg 6 with uHideBody (env FT_HIDEBODY) setting the body's alpha to 0 so no fin code can blend with it.
Count check, fin mask (18,359 px):
  before hiding the body:  body 4,388   fid1 13,115   fid2-5 0   unassigned   856
  with the body hidden:    body    68   fid1 13,430   fid2-5 0   unassigned 4,861
The body bin collapsed from 4,388 to 68, which confirms the blend was real - and the other four fin bins
STAYED AT ZERO. So cause 1 is refuted as the explanation for the empty bins: the fins 2-5 are not present
in this frame's image at all, and the unassigned pixels rose to 4,861 because with the body hidden more of
the fin mask is water and other surfaces carrying no fin code.

WHAT THAT ESTABLISHES, and it changes the target: every fin pixel in the crop the critic judged is fid 1
(the caudal fan) plus 68 px of body. So the critic's "upper lobe that reads as a fin" and "lower two thirds
is a veil" are two parts of THE SAME MESH. The difference is inside one fin, not between fins, and it is
not the vFid gate.

WHERE THE LOBE DIFFERENCE MUST LIVE: vA. The caudal fan is fin_grid(1.0, 30, 14, ...) with the rays
periodic in vA and the ray-tip cutout threshold varying with vA. Lobes are vA ranges, so the measurement is
alpha and modulation PER vA BAND within fid 1 - and the uDbg 1 UV dump already gives vA per pixel, so this
needs no new instrument and no new render.

Also recorded: the fin mask over-covers by construction (it is a difference image), so 4,861 px inside it
carry no fin code. The mask is right for locating the fin and wrong for counting its area.

## Dec 12 08:24 - per-vA band inside the caudal fan, and the coverage caveat attached to the mask itself

MASK DEFINITION AND ITS BIAS, recorded here so it travels with every number: the fin mask is a DIFFERENCE
image (normal render minus fin-hidden render). It over-covers by construction, because pixels where the
fin's emission or glow reached water or another surface differ too. Measured: 4,861 px inside the mask
carry no fin code. ANY COVERAGE FIGURE COMPUTED FROM THIS MASK IS AN OVERESTIMATE OF THE DEFECT - it
reports more gaps than exist. Every coverage number this lane has produced from it is biased that way.

PER-vA BAND INSIDE fid 1 (vA read from the UV dump's R channel; the fan is a 30x14 grid whose rays are
periodic in vA, so lobes are vA ranges):
  band         px   outerX  alphaMax  mod(p90-p10)  p90    medianAlpha
  0.00-0.25  2602     345     0.811       0.004     0.389     0.754
  0.25-0.50  6226     338     0.800       0.113     0.429     0.721
  0.50-0.75  5934     323     0.448       0.109     0.608     0.082
  0.75-1.00  3597     318     0.639       0.037     0.742     0.636

TWO BANDS STAND OUT AND THEY STAND OUT DIFFERENTLY:
- 0.50-0.75 has the LOWEST alphaMax (0.448) and a median alpha of 0.082 - that band is mostly transparent
  with thin bright rays through it, which is what "evaporates into a cloud" looks like in numbers.
- 0.75-1.00 is the BRIGHTEST (p90 0.742) but has almost no modulation (0.037): bright and flat, no ray
  structure at the outer edge.
Neither of those is the profile the critic described as the good lobe (rays persisting and sharpening at
the tip, modulation highest at the free edge). No band here shows modulation rising at its outer column;
the highest modulations are mid-band.

NOT YET MAPPED: vA is an ANGULAR coordinate, so these four bands are angular sectors, and I have not tied
any of them to the critic's "upper / middle / lower / bottom" - which are VERTICAL bands of a rendered
image. Matching them needs one annotated crop with the vA band boundaries drawn on the fan. Until that
exists, "band 0.50-0.75 is the veil" is a claim about a sector with no visual identity.

## Dec 12 08:25 - sector diagnostic by RADIUS: every sector fades, none sharpens

First version of this compared each sector's LEFTMOST covered column with its RIGHTMOST. That is a
horizontal extent, not a radius, and for a fan sweeping diagonally it conflates the angular axis with the
radial one. It produced two "SHARPENING" verdicts (vA 0.25-0.50 and 0.50-0.75). WITHDRAWN - those were
comparing different parts of the fan, not an inner radius against an outer one.

Redone on the fin's own along-ray coordinate vB (UV.y), modulation = p90-p10 within the bin:
  sector       vB 0.10-0.35        vB 0.35-0.60        vB 0.60-0.85
  vA 0.00-0.25  mod .625 p90 .826   mod .590 p90 .796   mod .574 p90 .755
  vA 0.25-0.50  mod .630 p90 .814   mod .712 p90 .813   mod .626 p90 .786
  vA 0.50-0.75  mod .660 p90 .853   mod .595 p90 .825   mod .484 p90 .742
  vA 0.75-1.00  mod .650 p90 .870   mod .620 p90 .837   mod .548 p90 .808

EVERY SECTOR FADES WITH RADIUS. Not one shows modulation rising toward the free edge, which is the
signature the critic described as the good lobe. The strongest fade is vA 0.50-0.75 (mod 0.660 -> 0.484,
p90 0.853 -> 0.742) and it is the best candidate for the veil; the mildest is vA 0.25-0.50.

SO THE FAN HAS ONE DEFECT, NOT FOUR: the ray structure decays along the ray in every sector. A per-sector
patch would be treating the symptom where the worst sector shows it.

CAVEAT ON THE ALPHA COLUMN: alphaMax reads 1.000 in every cell, because the difference mask over-covers and
includes body pixels whose alpha is 1. Per-cell alphaMax is therefore not informative and is not used above.
A per-cell alpha MEDIAN would be, and is not computed yet.

## Dec 12 08:25 - SECOND confound in five minutes, found by looking at the annotated crop

The annotated crop showed the green vA boundaries drawn on BOTH fish. The moor's tail is inside the
sub-region I measured (x 60-360, y 360-535), so the per-sector table in the entry above mixed the pale
fish's fan with the moor's tail. WITHDRAWN.

Redone on the PALE FISH'S FAN ONLY (x 120-200, y 400-520; 3,672 px), modulation = p90-p10 per bin:
  sector                vB 0.10-0.35        vB 0.35-0.60        vB 0.60-0.85
  vA 0.00-0.25 ( 312)   mod .045 p90 .856   mod .047 p90 .827   mod .059 p90 .793
  vA 0.25-0.50 ( 939)   mod .070 p90 .863   mod .092 p90 .853   mod .101 p90 .830
  vA 0.50-0.75 (1111)   mod .096 p90 .916   mod .148 p90 .884   mod .090 p90 .799
  vA 0.75-1.00 (1310)   mod .085 p90 .898   mod .107 p90 .876   mod .107 p90 .828
alpha medians per sector: .655 / .611 / .588 / .587; p90 alpha .78 in all four.

THE PICTURE INVERTS AGAIN AND THIS TIME IT MATCHES THE CRITIC:
- MODULATION RISES WITH RADIUS in three of four sectors. The ray structure SHARPENS toward the free edge,
  which is what the critic described as the good lobe. The fan's ray termination is not the defect.
- VALUE FALLS WITH RADIUS in every sector: p90 .856 -> .793, .863 -> .830, .916 -> .799, .898 -> .828.
  A fall of 0.06 to 0.12.
- ALPHA IS ROUGHLY UNIFORM ACROSS SECTORS (.587 to .655 median, .78 p90), so the earlier "alpha falls to
  0.28 at the free edge" was the contaminated rim station, not the fin.

SO THE REMAINING DEFECT IS A VALUE GRADIENT ALONG THE RAY, not a fading edge and not a missing ray-tip
term. That is the same quantity measured early in this lane (0.150 fall against a reference 0.044), now
measured per sector on the pale fish alone.

TWO CONFOUNDS IN FIVE MINUTES, both found by looking rather than by computing: the leftmost-vs-rightmost
axis, and the moor's tail inside the region. The annotated crop is what caught the second one.

## Dec 12 08:26 - the value fall has a cause, and removing it flattens the curve

THE TERM: the fan's base colour is `base = mix(vec3(1.0,0.94,0.88), vec3(1.0,0.76,0.64),
smoothstep(0.1,0.95,vB))`. Its luminance goes 0.943 at the base to 0.800 at the tip - a 0.14 fall written
into the colour itself. That is the value gradient, and it is the one term in the fin branch that falls
along the ray.

THE CHANGE, gated as uFanVal (env FT_FANVAL, default off): the tip colour becomes vec3(1.0,0.93,0.80),
which has luminance 0.936 - the same as the base - with a wider R-B spread (0.20 against 0.12). So the
gradient moves CHROMA and holds VALUE, which is what the reference's fan does.

MEASURED, p90 against vB on the pale fan, all sectors pooled:
  vB bin        n     before   after    delta
  0.10-0.25    219    0.892    0.892   +0.000
  0.25-0.40    420    0.895    0.910   +0.015
  0.40-0.55    684    0.872    0.911   +0.038
  0.55-0.70    937    0.840    0.907   +0.068
  0.70-0.85   1300    0.816    0.900   +0.083
  fall base->tip: before +0.076, after -0.007

THE CONTROL IS IN THE DELTA COLUMN: the change is +0.000 at the base and +0.083 at the tip, growing
monotonically along vB. A term that acts along the ray produces exactly that shape, and a term that acted
globally would shift every bin equally. This is the control this lane has been asking for all morning and
it came free with the measurement.

NOT DEPLOYED. uFanVal defaults to 0, so the normal render is unchanged. Visual check done on a side-by-side
crop (/downloads/FAN_value_before_after.png): the fan holds its brightness to the free edge on the right,
and the striations are still visible - the change did not wash out the ray structure, which the sector
table said was already correct.

## Dec 12 08:27 - uFanVal tuned to the reference: 0.40 lands the fall on 0.044

uFanVal is now a CONTINUOUS constant, not a switch: `tipc = mix(vec3(1.0,0.76,0.64), vec3(1.0,0.93,0.80),
clamp(uFanVal,0,1))`. Three values rendered and measured on the same p90-against-vB curve:
  vB bin      uFanVal 0   0.30    0.40    0.50
  0.10-0.25     0.892    0.892   0.892   0.892
  0.25-0.40     0.895    0.900   0.901   0.904
  0.40-0.55     0.872    0.885   0.889   0.893
  0.55-0.70     0.840    0.860   0.867   0.874
  0.70-0.85     0.816    0.841   0.849   0.857
  fall base->tip +0.076  +0.051  +0.044  +0.035
uFanVal = 0.40 gives +0.044, which is the reference's falloff to three decimals. The delta column is still
monotone along vB (+0.000, +0.006, +0.017, +0.027, +0.033), so the constant acts where it is aimed.

STAGED, NOT DEPLOYED: proc.gdshader.bak-pre-fanval holds the previous shader; the default in the file is
still 0.0 so the branch build is unchanged until the flip. Public pages untouched.

VIEWER'S WORD FOR THE FAN: "ragged". A stranger's one-sentence description of the whole tank named the free
edge that this whole morning was spent measuring, and named it as a silhouette defect rather than a
transparency one - which is what a value fall along the ray looks like from outside.

## Dec 12 08:32 - CAMZ test failed, build restored, and the provenance list for the blind pair

CAMZ IS A `const` AND I BROKE THE BUILD TRYING TO MAKE IT OVERRIDABLE. Changing `const CAMZ := 3.2` to
`var` gave a GDScript parse error at main.gd:8 and every render after it timed out at 60 s with no image.
Reverted to `const`, export and render verified (mean 0.746 -> 0.726 baseline, frame present, no parse or
shader errors). The camera framing test therefore needs a different mechanism: the constant has to be
changed and re-exported per test, not switched at runtime. Recorded so nobody repeats the 100-second
timeout.

PARAMETERS THAT CAME FROM THE FOOTAGE, with where each was read:
1. BODY COLOUR PROFILE - ten dense samples at u = 0.1..1.0 along the body axis, taken at xs = eye + 91u on
   row y = 1332 of the 3x upscale of reference frame f_005 (/tmp/ref_dense11.npy). Drove the body's pearl
   tint. Result: behind the gill 0.509 against the reference's 0.515, mid 0.666 against 0.628, peduncle
   0.670 against 0.695.
2. BODY WARMTH - R-G = +0.130 measured on the same frame. Ours is +0.108.
3. FAN BASE-TO-TIP VALUE FALLOFF - 0.044, measured from the reference's own fan stations. Ours was 0.076;
   with uFanVal at 0.40 it is 0.044.
4. FAN LEVEL - reference 0.806 base / 0.875 peak / 0.939 tip at three stations on f_005. Ours is within
   0.04 luma at the same stations.
5. FISH GEOMETRY - body length L = 118 px, eye at (318, 705), body axis (dy,dx) = (+0.24, -0.97), all read
   off f_005. These fixed every station and every scale factor in the lane.
6. BLOSSOM SIZE BY BAND - reference p90 0.085 at the top against 0.033 at the floor, a 2.6x trend. Ours
   reached 1.55x; the reference's 1.56x after the per-cluster scale was applied.
7. WATER FLATNESS - reference 0.9 ripple points against our 5, which is why the water is flat and not
   rippled.

NOT FROM THE FOOTAGE, and it should be said: the fan's radial coordinate topping out at 0.79, the striation
frequency, and the fog constant are build-side choices that no measurement in the footage constrains.

THE BLIND PAIR, mapping recorded here and nowhere else: pair_A.png = uFanVal 0.40, the amount measured from
the footage; pair_B.png = uFanVal 0, the previous 0.076 fall. Same frame (seed 7, 15.10 s), same 4x crop,
nothing else changed.

## Dec 12 08:34 - motion buries the fan parameter rather than revealing it, and the body seam is measured

THE MOTION TEST, done as a measurement rather than two loops, because the measurement answers it:
p90 per vB bin on the pale fan, same seed, same build (uFanVal 0):
  vB bin       0.00s   +0.05s   +0.50s   +1.00s   | PARAM (uFanVal 0.40 at 0.00s)
  0.10-0.25    0.892   0.906    0.719    0.892    | 0.892
  0.25-0.40    0.895   0.835    0.786    0.901    | 0.901
  0.40-0.55    0.872   0.776    0.780    0.889    | 0.889
  0.55-0.70    0.840   0.706    0.715    0.867    | 0.867
  0.70-0.85    0.816   0.706    0.683    0.849    | 0.849
  max |MOTION|: 0.007 at 0.05 s, 0.134 at 0.50 s, 0.173 at 1.00 s
  max |PARAM|:  0.032
The fan's own swim cycle moves its value profile 4 to 5 times more than the parameter does, and at 1.00 s
the profile is back where it started, so the cycle is periodic at about a second. MOTION WOULD BURY THIS
PARAMETER, NOT REVEAL IT. The crop was not the wrong instrument; the parameter is below the perceptual
floor. Keep it at 0.40 because that is the value measured from the footage, and stop spending runs on it.

THE BODY SEAM IS MEASURABLE. Luma along the body's midline (median over y 450-480), every 2 px:
  52:0.762 ... 66:0.778  68:0.737  70:0.699  72:0.679  74:0.660 ... 104:0.625 106:0.626
  108:0.702  110:0.706 ... 130:0.695
Largest single step: x = 106, +0.077 in 2 px (0.626 -> 0.702). Everywhere else the body varies gently
between 0.63 and 0.71. A 0.077 jump in 2 px is a hard edge, and it sits at the gill - the seam named from
the pair. The body is the next target and the seam now has a number.

## Dec 12 08:35 - the gill seam against the reference, same statistic, magnitude AND kind

SAME 1-px-difference statistic on both bodies. The reference is sampled along its body axis from the eye
(705,318) with slope 0.24, median over a 15-px perpendicular window; ours along the midline of the 412-wide
frame, median over y 450-480.

  OURS  x 82..96:  0.661 0.668 0.668 0.665 0.667 0.672 | 0.660 0.584 0.633 0.656 0.656 0.665 0.657 0.655 0.661
  REF   t 40..62:  0.475 0.484 0.488 0.511 0.547 0.554 0.546 0.554 0.573 0.597 0.613 0.613 0.636 0.585 0.566 0.566 0.558 0.557 0.559 0.555 0.548 0.540 0.543

MAGNITUDE: ours is a 1-px dip to 0.584 from 0.672 - depth 0.088. The reference's is a 1-px dip to 0.585
from 0.636 - depth 0.051. Ours is 1.7x too deep.

KIND, AND THIS IS THE PART THAT EXPLAINS WHY IT READS AS A SEAM: the reference's line SITS ON A RAMP. Its
body brightens gradually from 0.475 at t=40 to 0.636 at t=52 - +0.16 over 12 px, 0.013 per pixel - and only
then takes the thin 0.051 line. Ours is FLAT at 0.66-0.67 for twenty-odd pixels and then drops 0.088 in one
pixel and recovers in one. So the reference has a soft shaded form with a fine edge on it, and we have a
flat panel with a drawn line across it.

Main's expectation was right in the specific way that matters: the step is roughly the right KIND and the
wrong MAGNITUDE, and the magnitude is not the whole story - the missing gradual ramp (0.16 over 12 px) is
the form that the line is supposed to sit on. Fixing the line's depth alone would leave a shallower line on
a flat panel and still read as a seam.

TWO NUMBERS FOR THE FIX: a gill ramp of about 0.16 luma over about 12 px (0.013 per px), and a line depth
of about 0.05 rather than 0.088.

## Dec 12 08:36 - CORRECTION: the body's range is NOT half the reference's; the difference is LEVEL

I told Main the body's modelling range was about half the reference's. That was wrong and the error was
mine: I compared OUR FLANK PLATEAU (0.63-0.71) against the REFERENCE'S WHOLE-BODY SPAN (0.46-0.64). Same
statistic on both profiles, whole body to whole body, excluding the eye and the tail:
  ours       n=79  min 0.584  max 0.789  RANGE 0.205  mean 0.693  mean|step| 0.0081  max|step| 0.076  3 steps >0.03  78% of steps <0.01
  reference  n=72  min 0.463  max 0.636  RANGE 0.173  mean 0.537  mean|step| 0.0072  max|step| 0.051  2 steps >0.03  79% of steps <0.01
OUR RANGE IS LARGER THAN THE REFERENCE'S (0.205 against 0.173), the step statistics are nearly identical
(mean 0.0081 against 0.0072; 78 against 79 per cent of steps under 0.01), and the deepest single step is
1.5x (0.076 against 0.051).

THE ONE REAL DIFFERENCE IS LEVEL: our body is 0.156 BRIGHTER along the same line - mean 0.693 against 0.537.

AND IT CONTRADICTS THE EARLIER BODY STATIONS, which is the part that matters. Those measured ours at lum
0.509 behind the gill against the reference's 0.515 - a match within 0.006. So our body is matched where
those stations sit and 0.156 too bright on the mid-flank line. Two readings of the same fish that differ by
0.15 in one place and agree in another are not describing one level error; they are describing a
DISTRIBUTION difference across the body.

So the next measurement is a 2-D GRID over the body in both, four or five rows from the back to the belly,
same statistic, before any term is touched. Until that exists, "the body is too flat" is withdrawn and
"the body is 0.156 too bright on one line" is a local fact of unknown extent.

## Dec 12 08:37 - the 2-D grid was attempted and is INVALID; the normalisation failed on the reference

Sampled a 5x6 grid in each fish in body coordinates (u along the axis from the eye, w perpendicular
normalised by half-height), as Main asked. The result is NOT usable and the reason is the normalisation:

- our eye was located at (76,448), body vertical extent 419-477 at u=0.5, half-height 29 px;
- the reference's perpendicular scan HIT ITS OWN SEARCH BOUND of +/-60 px, which means the 0.42 luma
  threshold I used included background rather than the body. Its half-height is therefore unknown, and a
  grid normalised by a wrong half-height samples different anatomy at every row.

The difference map that came out (mean +0.098, range -0.176 to +0.270) is recorded in the run output but is
NOT a finding: it is a comparison of two grids sampled on non-corresponding points, which is the exact
failure mode Main warned about when he asked for landmark sampling rather than fractional rows. I used the
eye as a landmark for u and then estimated half-height by a threshold that does not separate the reference's
body from its background - so half the normalisation is a landmark and half is a guess.

WHAT IS NEEDED BEFORE THE MAP MEANS ANYTHING: a silhouette mask for each body, from which the half-height at
each u is measured rather than assumed. For ours the fin-hide difference gives the fins but not the body
outline; for the reference nothing separates a pale body from a pale background by luma, which is the same
wall the fan hit. A vertical profile of chroma (R-B) through the body would do it in both, since the body's
R-B sits near -0.02 while the water is near -0.21 - that is the one separation this lane has already
measured and can reuse.

## Dec 12 10:03 - blossom bands re-measured at HEAD, and the 2.6x target is an artifact

The unit Main asked for was written against fbf89c7, but the branch is well past it: the depth term was
ELIMINATED with numbers (commits 8fdc28b, ad86e6d: "size depth term eliminated with numbers"), the band term
was re-tuned to FIELD_SCALE 1.13 (63e947c), and the occlusion cue moved from a depth-plane rule to a
per-frame screen-space OVERLAP gate in _update_blossoms. So there is no depth term in the current build to
ablate, and the "two arms" are historical rather than runnable.

AND THE 2.6x TARGET IS A MEASUREMENT ARTIFACT, documented in main.gd's own blossom block: the pale fish's
BODY counted as a blossom in the reference mask (a 0.26-wide warm run at y=440), which produced the 2.6x
figure. With the fish excluded the reference is 0.042 / 0.032 / 0.027 = 1.56x. A build cannot be measured
against 2.6x without reproducing that artifact.

RE-MEASURED AT HEAD with a rebuilt instrument (tools/blossom_bands.py, committed so this is reproducible;
the old script lived in /tmp and did not survive):
  seed  7:  0.039 / 0.041 / 0.027
  seed 11:  0.036 / 0.124 / 0.020    <- middle band is a merged-run outlier
  seed 23:  0.029 / 0.039 / 0.029
  median :  0.036 / 0.041 / 0.027    top/floor 1.33x
  record :  0.041 / 0.046 / 0.027    top/floor 1.55x  (63e947c, same method)
  reference: 0.042 / 0.032 / 0.027   top/floor 1.56x
Top and floor match the reference within noise in both the record and this run. The MIDDLE band is the only
one that differs, and it is the band where adjacent blossoms merge into single runs - the 0.124 at seed 11
shows the merge can be large, so the middle band's number is the least trustworthy of the three, in both
images.

OCCLUSION SOFTNESS, LOOKED AT rather than measured: the blossom sitting over the moor's dark tail has
diffuse petal edges and a bright halo bleeding into the dark; blossoms over open water nearby have a
defined rim. So it reads softer, with the caveat that a dark surround also changes how an edge reads, so
the strongest supportable claim is "diffuse petals and a halo", not "measurably blurred".

## Dec 12 10:04 - the run-based instrument was measuring the wrong thing; component widths invert the conclusion

THE EYE FIRST, because it was asked first and it disagrees with the number. Side by side at the same frame
width (reference scaled 960 -> 412), middle band: the reference's blossoms are markedly LARGER than ours.
Ours read as small confetti; the reference's read as individual flowers you can see the stamens on. So the
answer to "do our middle-distance blossoms look too big" is NO - they look too SMALL, and it is the
reference that is big.

WHY THE INSTRUMENT SAID THE OPPOSITE: p90 HORIZONTAL RUN WIDTH fragments a blossom. A flower with a bright
core and dark stamens breaks into several short runs, so the bigger and more detailed a blossom is, the more
runs it produces and the SMALLER its p90 run width reads. The instrument was measuring blossom detail, not
blossom size.

COMPONENT BBOX WIDTH, p90 per band, fraction of frame width (touching blossoms merge, which biases the
other way, so this is a bracket rather than a truth):
  ours       0.044 / 0.053 / 0.031
  reference  0.081 / 0.065 / 0.030
So the FLOOR matches (0.031 against 0.030), the MIDDLE is 1.2x small (0.053 against 0.065), and the TOP is
1.8x SMALL (0.044 against 0.081). The earlier "top and floor match within noise" is WITHDRAWN - it was the
run-fragmentation artifact.

THE DIAL, therefore, is not a middle-band subtraction (my previous proposal, withdrawn): it is the UPPER END
OF THE BAND LERP, which is too low. Current: lerpf(0.40, 1.15, sby). To hit 0.030 at the floor, 0.065 at
the middle and 0.081 at the top the multiplier has to go 0.40 / ~0.95 / ~2.10, which is convex - roughly
lerpf(0.40, 2.10, pow(sby, 1.6)). Expected after one render: floor 0.031 unchanged, middle 0.053 -> 0.065,
top 0.044 -> 0.081.

OCCLUSION COMPARISON, CONFOUND NOT RESOLVED: I could not find a matched-size pair automatically - no blossom
component in this frame sits over a dark surround in my mask, so the "over the tail" blossom I compared by
eye is not isolated by the mask. The claim therefore stays "diffuse petals and a halo, size not controlled",
which is the weaker of the two claims and should be quoted that way.

## Dec 12 10:05 - SCALE ARM, looked at first: bigger blossoms, and the flatness is now obvious

CHANGE: band lerp lerpf(0.40, 1.15, sby) -> lerpf(0.40, 2.10, pow(sby, 1.6)).

WHAT I SAW BEFORE MEASURING ANYTHING (side by side with the reference's middle band at the same frame
width): the blossoms are bigger and closer to the reference's size, and the change has made the FLATNESS
MORE OBVIOUS, not less. Ours are now big flat pink rings with a simple centre. The reference's have petals
separated by shadow lines, a stamen cluster with countable dots and a white-to-pink gradient. Doubling a
flat sprite gave a big flat sprite, exactly as Main predicted. Two further differences the scale change did
nothing about: the reference's blossoms are far DENSER (they overlap and fill the frame where ours leaves
empty water), and they sit at many angles with several cut by the frame edge, while ours all face the
viewer upright and sit complete inside the frame.

NUMBERS AFTER (component bbox p90 per band, three seeds, before -> after):
  seed  7: 0.044->0.067   0.053->0.032   0.031->0.036
  seed 11: 0.037->0.065   0.044->0.079   0.032->0.030
  seed 23: 0.035->0.041   0.031->0.035   0.034->0.041
  median : 0.037->0.065   0.044->0.035   0.032->0.036   (reference 0.081 / 0.065 / 0.030)
The TOP moved the right way and by most of the gap (0.037 -> 0.065 against 0.081). The middle and floor
moved within the instrument's own scatter, which is large because touching blossoms merge - seed 11's middle
went to 0.079 and seed 23's stayed at 0.035 in the same build. So the middle number cannot be read as a
regression; the look says the middle clusters got bigger, and the look is what I trust here.

VERDICT: keep the scale change - it closes most of the top-band gap and is neutral elsewhere - and go to
DETAIL next, which the look says is now the binding difference rather than size.

## Dec 12 10:07 - DETAIL ARM: looked at, overshot once, refined, kept

FIRST PASS (shadow 0.34 deep at full radial length, dots 0.95 strength): LOOKED WRONG IN A NEW WAY. The petal
separation read as UMBRELLA SPOKES - hard radial lines from centre to rim - and the stamen dots merged into a
single yellow ring. So the flat ring became a mechanical one: a different kind of wrong, not an improvement.

REFINED (shadow 0.26 deep, tapered so it is full only near the rim and gone by r 0.45; dots 0.75 strength and
smaller): the spokes are gone, the separation now reads as petal edges, and the dots read as a fine cluster.
Compared side by side with the reference at 4x, this is the first arm where our blossoms have internal
structure rather than a flat disc. Kept.

CONTROL THAT THE ARM CHANGED STRUCTURE AND NOT SIZE - component bbox p90, same frame, same instrument:
  scale arm   0.067 / 0.032 / 0.036  (n = 29 / 14 / 24)
  detail arm  0.060 / 0.047 / 0.037  (n = 34 / 17 / 25)
Sizes are unchanged within scatter. The component COUNT rose in every band, and the reason is worth having:
the petal shadow lines now separate blossoms that were merging into one component, so the instrument gets
more honest as the sprite gets more structure. The middle band, which was declared unmeasurable, moved
0.032 -> 0.047 purely from that splitting - a reminder that the middle number is a property of the mask as
much as of the blossoms.

STILL SHORT OF THE REFERENCE, by eye: the reference's petals are thinner and more translucent at their edges,
its stamens are finer and sparser, and its blossoms overlap each other far more. Next variable per Main's
order is ORIENTATION AND FRAME CROPPING, then density last.

## Dec 12 10:08 - VALUE ARM: the detail was drawn and invisible; a value ladder makes it appear

CHANGE, three parts in the flower bake: the petal rim goes to near WHITE (1.0 / 0.97 / 0.99 against the old
0.98 / 0.88 / 0.95), the inter-petal shadow becomes a deeper PINK (lerp toward 0.78 / 0.42 / 0.58 at 0.85)
instead of a neutral darkening, and the alpha now falls toward 0.74 at the rim so a petal's edge is thin
enough for the background - or a fish behind it - to tint it.

WHY IT WAS NEEDED: the previous arm's petal separation and stamen dots were drawn correctly and could not be
seen, because our petals and our water sat at almost the same lightness. The reference has a three-step
ladder inside one blossom - near-white petals, a mid-blue ground, a deeper pink shadow - and that ladder is
what makes its flowers read at a glance.

WHAT I SAW AFTER (4x zoom, reference / detail arm / value arm): the petal separation is now VISIBLE as pink
lines between near-white petals, the petals read as separate shapes rather than a flat disc, and the rim
translucency shows against the dark moor's tail - the petals blend into the dark instead of sitting on it.
This is the first arm where the flowers read as flowers at draw size.

STILL SHORT OF THE REFERENCE, by eye: its blossoms are larger relative to their spacing and overlap each
other heavily where ours stay isolated, its petals are softer-edged, and its stamens are finer and sparser
than ours. Orientation and cropping is the next arm per Main's order, then density last.

## Dec 12 10:10 - ORIENTATION/CROPPING ARM: cropping is the win, tilt is invisible, and the spikiness is SHAPE

Three renders, same seed, same frame: value arm / orientation arm (tilt to +-0.90 rad for a fifth, plus
cropping) / cropping only with the tilt reverted.

CROPPING IS A CLEAR WIN. Blossoms now hang off the top edge and the field reads as continuing past the
frame, which is what the reference does and what ours did not.

THE TILT MADE NO VISIBLE DIFFERENCE at the size a blossom draws. Middle and right panels are
indistinguishable by eye in this frame, so the wider tilt neither helped nor hurt - it is reverted and the
rng draw is kept so the sequence is unchanged across arms.

AND I ATTRIBUTED THE SPIKY LOOK TO THE TILT AND WAS WRONG. The slivers I took for a tilt artifact are
present with the OLD tilt too. So they are PETAL SHAPE - narrow pointed spikes rather than broad rounded
petals - exactly as Main said, and the tilt was innocent. That also means Main's "orientation and shape do
not interact" holds as far as this frame can show; the interaction I thought I saw was the shape alone.

STATE: cropping kept, tilt reverted, value arm kept, detail arm kept, scale arm kept. Next: PETAL SHAPE -
five broad rounded petals, each nearly as wide as it is long, with a notch at the tip, which is the last
structural difference between our blossoms and the reference's.

## Dec 12 10:12 - PETAL SHAPE: starburst -> flower, in three passes, each fault named by the look

PASS 1 (broad petals from petal-local coordinates: lateral half-width growing base to tip, rounded outer
cap at r 0.96, notch at the tip; seam shadow moved to the petal boundary): the silhouette stopped being a
star, but the seam shadow, applied at full strength where the petal edge alpha is partial, painted
PINK DASHES RADIATING PAST EVERY PETAL. Worse than the starburst. Not kept.

PASS 2 (shadow multiplied by the petal's own alpha, so it only darkens where the petal is solid): the dashes
are gone, but the petals were wide enough to cover their neighbours' seams, so the separation collapsed into
one soft pink mass, and the blossom went pinker than the reference.

PASS 3, KEPT: petals narrowed (half_w 0.30 + 0.52 instead of 0.34 + 0.66), the seam shadow extended inward
(smoothstep 0.12-0.45 instead of 0.30-0.70), and the pink held to the inner part of the petal (exponent 3.2
instead of 2.2) so the broad outer petal stays near white. Result at 4x against the reference: five broad
rounded petals with a visible notch at the tip, pale outer petals and a pink centre, with separation that
reads.

STILL SHORT: the reference's petals are crisper at their edges and more translucent, its blossoms overlap
each other more, and its stamens are finer. Shape is no longer the binding difference; density is, and that
is the last arm.

## Dec 12 10:13 - RESOLUTION: the bake was the limit, confirmed at 2x, default raised to 256

The bake was 128 px for a blossom that draws at 60 to 100 px, so the texture was only just above the drawn
size and the mip chain was doing the rest. FT_TEXN overrides it for the A/B.

AT 5x NEAREST, 128 AGAINST 256, same frame: the 256 bake is visibly crisper - petal edges defined rather
than smeared, the tip notch readable, and the stamen dots separate instead of merging into a patch. So the
softness was arithmetic, not art, and no amount of shape work would have fixed it at 128.

DEFAULT RAISED TO 256. Looked at the full 4x comparison against the reference afterwards: the petal
separation also improved as a side effect, which is what Main predicted would happen if the crispness came
first. So the seam shadow is NOT deepened yet - the resolution change carried it far enough that the next
thing to judge is density, not separation.

Cost: the bake is 256x256 RGBA per flower variant, nine textures (three crisp, three soft, plus petals),
built once at load. Not measured on device; stated as a cost that exists rather than as a cost that is fine.

## Dec 12 10:15 - sharpness settled: ours is at the TOP of the reference's range, so there is nothing to chase

STATISTIC: median gradient magnitude along the blossom mask BOUNDARY (mask XOR eroded mask), which is a
per-pixel edge strength and does not depend on how much of the frame the blossoms cover. 49 of the 50
reference frames are usable; frames whose mask collapses (a few hundred px, the fish filling the frame) are
excluded because their edge value is meaningless.

  reference: median 0.0149, IQR 0.0073, healthy-frame range about 0.010 to 0.020
  ours:      0.0208

So OUR EDGES ARE AS CRISP OR CRISPER THAN THE REFERENCE'S, and the reference's own edge strength varies by
about 50 per cent of its median from frame to frame. That variation is consistent with motion contributing
to its softness, which means the 128 -> 256 bake was the right fix and there is nothing left to chase in
sharpness. Our crisper frame is not a defect.

BONUS NUMBER, AND IT IS THE DENSITY ARM'S HEADLINE: blossom mask area is 6,422 px in our frame against
12,061 to 49,892 px across the reference frames - 2x to 8x more coverage in the reference. So the density
gap is real and large, and the arm starts from that.

NEXT: petal OVERLAP (petals drawn in an order so each crosses its neighbour, with a shadow where it crosses)
and the PINK EXTENT (pink should stop well short of the tip, petals near-white over most of their length).
Both are inside the blossom, so they come before density.

## Dec 12 10:19 - the density claim is WITHDRAWN, and the reason is that the video is not one shot

LOOKING AT ALL FIFTY FRAMES AT ONCE settled this in one look, after three failed attempts to measure it blind.
The reference is a product ad cut from at least four DIFFERENT SETS:

  f001-f009   pale blue-white background, a dense field of pink-white cherry blossom flowers over the whole
              frame, a near-black moor and a pale cream ryukin. Titles "RYUKIN", "they come whimsically".
  f010-f018   the same set, camera closer on the pale fish, blossoms only at the frame edges.
  f019-f027   a BRIGHT BLUE background, pale fish and water surface, NO BLOSSOMS AT ALL. "Too touchy..."
  f028-f040   a DIFFERENT tank: large WHITE BOKEH CIRCLES on a mid blue field, no blossoms. "Play with them",
              "Touch & tilt to watch".
  f041-f050   the SAME cherry blossoms on a NEAR BLACK background with the pale fish. "Clear water",
              "& a shimmering effect".

SO THE "12,061 to 49,892 px" RANGE I REPORTED WAS MEASURING FIVE DIFFERENT SCENES. Worse: my first detector
was scoring the reference's white BOKEH CIRCLES in f028-f040 as blossoms, and the blue frames f019-f027 have
no blossoms, which is why coverage appeared to span 97x. Every coverage number I gave before this is
withdrawn. The 2-8x shortfall does not exist.

THE COMPARABLE SET IS f001-f009: pale background, blossoms over the whole frame, one dark and one pale fish.
That is our shot. f041-f050 is the same blossoms on a black background, worth knowing about separately.

DENSITY, MEASURED PROPERLY: coverage at five thresholds rather than one, so the answer cannot be an artefact
of my threshold. If ours sits below the reference at EVERY threshold the gap is real; if the ordering
crosses, the gap is threshold noise.

  threshold                 0.02    0.04    0.06    0.08    0.10
  ref f001-f005 (dense)    28.88   22.00   15.76   11.38    8.07
  ref f006-f009 (fish mid) 15.45   11.86    9.53    7.86    6.34
  ref f041-f050 (black bg) 18.72   16.51   14.57   13.27   12.18
  ours, three seeds        20.22   14.70   11.04    8.00    5.57

OURS TRACKS f006-f009 AT EVERY THRESHOLD and sits 25 to 30 per cent below f001-f005. Both are the same set
with the same blossoms: the camera is simply framing a denser part of the field in f001-f005. So our blossom
coverage is INSIDE the reference's own frame-to-frame spread for the comparable shot. Density is not the gap.
What is left is the 25 to 30 per cent to the densest framing, and the overlap arm is the cheap way to get it.

INSTRUMENT FAILURES, all three, recorded because the pattern matters: a hue mask (r-b, r) marked the pale
fish as blossom; a brightness-versus-local-background mask marked the RIM of every bright object rather than
its area, including a bright halo around the black moor; and both undercounted our own white petals while
overcounting the reference's saturated ones. Thresholds that key on colour or on brightness-above-background
do not measure area on this content. The five-threshold sweep is trusted only because the ORDERING holds at
every threshold, which no single threshold could tell me.

NEXT: petal OVERLAP (draw in order, each crossing its neighbour, shadow at the crossing) and PINK EXTENT
(pink stopping short of the tip). Then re-run the same sweep, and if overlap moves coverage toward the
f001-f005 column at constant count, density needs no count change at all.

## Dec 12 10:23 - OVERLAP AND PINK EXTENT: three passes, pass 3 kept, and a dead line found underneath

LOOKED BETWEEN EVERY PASS. Pass 1 widened the petals past their sector (0.42 + 0.78t) and the blossoms
turned into ROUND DISCS with dark chevron scratches on them: the crossing worked but the outline was a
circle, because the outer cap was `(0.96 - r) * 6` at a FIXED radius whatever the petals did inside it. The
chevrons were the neighbour-edge shadow landing on a merged field at odd angles.
Pass 2 made the cap fall away with lateral distance (`rc = 0.96 - 0.09..0.20`), which gave five lobes, but
the seams cut almost to the centre and it read as a CLOVER of narrow blades.
PASS 3 KEPT: half_w `sector * (0.55 + 0.60t)`, rc dip 0.09, overlap shadow `exp(-(inside_nb/0.055)^2) *
smoothstep(0.40,0.78,r) * 0.18`. Five broad petals that touch over most of their length, cross near the rim,
and a soft shadow where one lies over the next. Near-white tips, pink at the base.

DEAD CODE, FOUND BECAUSE TWO ALPHA CHANGES RENDERED BIT-IDENTICAL. The flower branch multiplied `a` on its
last line, AFTER the colour had already been built with the old `a`, and the pixel written is `c`. So the rim
translucency NEVER reached the flower texture: every description of a translucent flower rim in this lane has
been describing something that was not applied. The single-petal sprite branch sets `c.a` and was unaffected,
which is why the translucency check looked right on those. Fixed to write `c.a`. The fix moved 39,811 px.

COVERAGE AFTER OVERLAP, PAIRED ON THE SAME SEED (the median-of-three I reported before hid the change, because
the median is the same number when one of three moves):

  threshold        0.02    0.04    0.06    0.08    0.10
  prev (R27)      20.88   15.55   12.17    9.14    6.66
  now  (OV11)     21.03   15.75   12.41    9.48    6.91
  delta           +0.15   +0.20   +0.24   +0.35   +0.24

Positive at every threshold, so the sign is real: overlap raises coverage at constant count by 2 to 4 per
cent relative. But the SEED-TO-SEED spread at the same threshold is 11.04 (seed 11) to 12.17 (seed 7), about
8 per cent, which is LARGER than the effect. So overlap does not close the 25 to 30 per cent to f001-f005,
and coverage cannot reliably resolve a change this small. The remaining candidate for that gap is the camera
framing, which is Main's one-line lever and has not been tried.

THE CYAN LOBES, MEASURED. Our outer petal reads 220,227,250 against water 185,193,222, i.e. GREEN ABOVE RED.
The reference's petal reads 248,246,255 against 186,195,237. The far blossoms use the BLURRED texture, and
blurring a texture that has a transparent surround lowers its effective alpha at the petal edges, so the
water's cast shows through - not the material's alpha floor, which is already 0.85. Lever for next time:
composite the blurred variant against a warm petal colour instead of transparency, or make the blur smaller.

ALSO SEEN AND NOT YET TOUCHED: our blossom is perfectly radially symmetric, where the reference's petals are
different sizes at slightly different angles. Per-petal size and angle jitter inside one blossom is the fix.

## Dec 12 10:28 - THE CYAN: wrong twice, right on the third, and the number that settles it

MY BLUR DIAGNOSIS WAS WRONG AND IS WITHDRAWN. I said the blurred variant's transparent surround lowered
edge alpha so the water's cast showed through. CONTROL: forcing every blossom to the crisp texture moved the
sampled petal pixel by ONE level (220,226,250 -> 221,227,250). A second control, forcing the material alpha to
1.0, moved it by THREE. Neither was the cause. A third, neutralising the post-process water grade, rendered
BIT-IDENTICAL. A fourth, forcing the chromatic aberration to zero, moved the frame maximum from 41 to 33, so
CA contributes a little and is not the cause either.

THE ACTUAL CAUSE, found by reading the per-blossom variety tint: it multiplied RED by `tint` and GREEN by
(1 - (tint-1)*0.6). For tint BELOW 1 that RAISES green while lowering red. At the low end of the old
0.88..1.12 range the albedo becomes 0.81, 1.01, 1.0 - GREEN DOMINANT - which on a near-white texture is a
mint petal. Predicted red-minus-green of +0.198, about 50 levels of 255. The measured frame maximum was 49.
Prediction and measurement agree, so this one is not a guess. The axis is now red against blue with green
untouched, and no blossom can go green.

AND A WIRING ERROR INSIDE THE DIAGNOSIS, the same class as the dead alpha line: my first CA control patched
the uniform's DEFAULT, but main.gd sets uCA at runtime (0.0012 or 0.002), so the default was dead and that
control was a no-op that rendered bit-identical. Two bit-identical renders in one hour, both from wiring.

WHAT THE CYAN ACTUALLY WAS, IN ONE NUMBER. Not cyan in absolute terms: NEUTRAL where the reference is WARM.
Mean red-minus-green over bright pixels (lum > 225), which is the petals and nothing else:

  ours, before this arm   +0.6
  ours, after             -9.8
  reference f001         -13.3
  reference f006         -11.8

and red-minus-blue: ours -16.4 against the reference's -11.0 and -7.2. So the petals were about 13 levels too
neutral and are now within 2 to 5 of the reference. Two passes: the first warmth pass (green at the rim 0.97
-> 0.90) fixed the mint but the old +-12 per cent tint axis then swung low-tint blossoms BLUE-VIOLET and
high-tint ones PEACH, so the range was halved to +-5 per cent and the peach went with it.

ALSO: my 4x comparison sheets were upscaled with LANCZOS, which overshoots at high-contrast edges and
manufactures colour fringes. The sheets are now NEAREST so the viewer cannot add a colour that is not in the
frame.

STILL OPEN: the blurred far blossoms read slightly blue-violet (low alpha over the blue water), and the
crossing shadow is now a lighter desaturated pink but has not been judged at drawn size yet.

## Dec 12 10:29 - the other colour axis, and the chevron judged at drawn size

RED-MINUS-BLUE, the same instrument pointed at the other axis. Ours -16.4 against the reference's -11.0
(f001) and -7.2 (f006): petals 5 to 9 levels too blue. Blue at the rim came down 0.025, about 6 levels,
predicting a landing near -10. Measured -13.5, which is inside the reference's range on one frame and 2.5
outside on the other. Red-minus-green moved -9.8 to -8.5 as a side effect, still short of the reference's
-13.3/-11.8 but within a few levels.

THE CHEVRON WAS A VALUE PROBLEM, NOT A HUE PROBLEM, AND THE ARITHMETIC SAYS WHY. The lerp ran to 65 per cent
of the way toward a colour 0.25 below the petal in green, which is a 40-level drop: at drawn size that is a
mark, not shading. A shadow between two near-white petals is 3 to 8 levels down, so the target went to
0.92,0.87,0.91 and the lerp is capped at 0.45.

JUDGED AT DRAWN SIZE, which is the rule and which I had been breaking: a 3x NEAREST magnification of an
UNRESAMPLED crop. The dark triangles are largely gone. What remains are a few short BLUE-GREY dashes at
crossings, and the shadow colour cannot make blue - it is a warm neutral. So those dashes are almost certainly
an ALPHA GAP at the seam letting the blue water (or a blue far blossom) through, not a shadow at all. That is
the next thing to test rather than another shadow tweak.

THE RESAMPLER RULE, now recorded: any colour judgement at magnification must name the resampler, and every
comparison sheet is NEAREST. Two of this lane's sheets were LANCZOS, which overshoots at high-contrast edges
and manufactures colour fringes exactly at the petal edges being judged.

## Dec 12 10:32 - the blue-grey dashes: three hypotheses tested, all three out, and the shadow exonerated

THE SHADOW IS EXONERATED, WITH NUMBERS. Blue-grey dash pixels, defined as B-R > 6 with luminance 198-236
inside a bright neighbourhood (a 9 px mean above 232, so the pixel is inside a blossom and not the water):

  crossing shadow at ZERO        943
  crossing shadow at 0.45 (kept) 1110
  crossing shadow at FULL        1179
  identical in the zero and full renders  646

So the shadow accounts for about 236 of roughly 1,180 dashes, and 646 exist identically whether the shadow is
on or off. Turning the shadow down would hide a fifth of a defect that is not the shadow's, and would remove
shading that is now correct.

HYPOTHESIS 2, SEAM FILL: fill the gaps with a shadow pink fading out at the outer edge. RENDERED WORSE -
dark radial spokes from the centre, which is the umbrella failure from earlier in this lane - and the dashes
survived it at 918. REVERTED.

HYPOTHESIS 3, THE TIP GAP: the notch and the cap dip make a 2 to 4 px slot between adjacent petal tips, so
narrow both (notch 0.085 -> 0.048, cap dip 0.09 -> 0.055). The dashes survived and ROSE to 1206. REVERTED.

So the dashes do not live in the flower's geometry or in its shading: they survive every change to the
texture. That points at the QUADS rather than the petals - a blossom's quad edge crossing another blossom, or
a far blossom's blurred dark edge showing through - and the next test is to hide the soft/far layer and see
whether they vanish.

The revert is verified exact: the reverted build renders BIT-IDENTICAL to the pre-experiment frame, 0 of
376,980 pixels changed. A revert that renders identical is the cheapest proof that the revert was complete.

## Dec 12 10:34 - the positional test: a NULL, with a control population, and that ends it

Method, exactly as asked. A diagnostic build dumps every blossom's four projected quad corners, its far flag and
its near value at the shot frame (FT_DUMP). The dump build renders BIT-IDENTICAL to the committed build, 0 of
376,980 pixels, so the diagnostic did not perturb the frame it measures. 361 blossoms, 261 of them far.

For every dash pixel: distance to its OWN quad edge in px, and distance to the nearest OTHER blossom's visible
disc boundary (the disc is r 0.96 of the quad half-size). Then the same two histograms for a CONTROL population
of bright pixels inside blossoms, because "near an edge" means nothing without knowing how much blossom area is
near an edge anyway.

  DASH pixels (861 of 1110 inside a quad)
    own quad edge      0-1  1.2%   1-2  1.0%   2-4  3.6%   4-8  3.9%   8+  90.2%
    another disc edge  0-1 25.2%   1-2 18.3%   2-4 26.7%   4-8 19.9%   8+   9.9%
  CONTROL bright pixels (344 of 1154 inside a quad)
    own quad edge      0-1  5.5%   1-2  4.9%   2-4  5.8%   4-8  6.1%   8+  77.6%
    another disc edge  0-1 24.8%   1-2 20.2%   2-4 24.5%   4-8 19.5%   8+  10.9%

THE HISTOGRAMS ARE THE SAME FOR THE DASHES AND FOR ORDINARY BRIGHT PIXELS. So neither quad edges nor another
blossom's edge explains them - the second histogram differs by under a point at every bin, which is what a
population looks like when the mechanism is not there. The far/near split of the neighbouring blossom (645 far
against 133 near) is a property of the scene, not of the dashes: the control shows 233 against 69, the same
ratio, because 261 of 361 blossoms are far.

The own-quad-edge result is the opposite of the hypothesis: dashes sit 90.2 per cent at 8+ px from their own
quad edge, MORE than the control's 77.6 per cent.

CONCLUSION: no positional signature, so the layer/edge hypothesis is out too and the hide-the-far-layer test
is not worth running. What is left is 1110 px in a 376,980 px frame, 0.29 per cent, about 18 px per blossom,
with no position and no shading term to blame, and the reference's own blossoms carry visible dark gaps between
petals. STOPPING HERE is the call: this is smaller than the framing gap and I have spent five renders on it.

THE LESSON: a positional test only means something against a control population drawn from the same object.
Without the control, "43 per cent of dashes are within 2 px of another blossom's edge" reads as a finding;
with it, it is 45 per cent for ordinary bright pixels, which reads as nothing.

## Dec 12 10:35 - the framing arm is the WRONG ARM: the field is packed three times too tightly

Measured before spending a render on the camera. Blossom apparent size and spacing, both as a fraction of frame
width so the two different frame shapes are comparable:

  OURS, from the exact quad geometry of the shot frame (361 quads, no detector involved)
    median quad side                          24.9 px  = 6.05% of frame width
    median distance to the 5th nearest blossom 15.0 px = 3.64%
    spacing / size ratio                       0.60

  REFERENCE, bright blobs on frames where the blossoms are separable
    f_006 86 blobs, side 2.74% of width, neighbour 4.98%, ratio 1.82
    f_007 86 blobs, side 2.34%, neighbour 4.30%, ratio 1.84
    f_008 102 blobs, side 2.47%, neighbour 4.21%, ratio 1.70
    f_001 59 blobs, side 3.00%, neighbour 7.20%, ratio 2.40

TWO THINGS FALL OUT. First, OUR BLOSSOMS ARE TWICE THE REFERENCE'S SIZE relative to frame width (6.05 per cent
against 2.3 to 3.0), so moving the camera closer to raise coverage would push apparent size further out of
range - the framing lever trades the one thing that is already wrong for the one thing we want.

Second and bigger: THE SPACING TO SIZE RATIO IS 0.60 FOR OURS AGAINST 1.70 TO 2.40 FOR THE REFERENCE. Our
blossoms are packed about three times too tightly. And the median distance to the NEAREST blossom is 5.1 px
while the blossom itself is 24.9 px across, which means most of the 361 quads are stacked almost exactly on
top of each other and contribute nothing to the visible field. That is the density code's own design - "groups
of six to nine packed inside one blossom's own radius" - and it means the count is being wasted rather than
spent.

So the coverage gap is neither framing nor count. It is that our blossoms hide behind each other. The
single-variable test is to SPREAD the groups, keeping count, blossom size and camera fixed.

## Dec 12 10:37 - the visible count settles it, and the deficit is BLOSSOM SIZE, not spacing or count

Same detector on our own frame, run across FOUR background-filter sizes so no conclusion rests on one setting.
Cells are blob count / coverage per cent.

  frame      fs=31      fs=45      fs=61      fs=91
  ref f001  95/11.6    88/15.7    75/19.3    49/24.1
  ref f006  30/ 6.4    33/ 8.7    30/10.8    28/14.0
  ref f007  37/ 6.4    35/ 8.6    37/10.3    34/13.2
  ref f008  38/ 6.3    33/ 8.8    30/11.3    26/15.2
  ref f044  23/ 7.7    19/10.3    15/12.7     8/16.6
  ours CY15 48/ 8.3    39/11.0    30/13.4    30/16.6
  ours OV11 70/ 8.7    50/11.2    36/13.5    34/16.2

A UNIT ERROR ALMOST WROTE A FALSE TABLE FIRST: the background offset is in 0-255 levels, and 0.045 levels is
"brighter than the local mean at all", which gave 41 per cent coverage for every frame. Scaled to 11.5 levels
the numbers land where the five-threshold sweep already said they should. A table that looks plausible is not
a table that is right.

OUR VISIBLE COUNT IS IN RANGE AT EVERY FILTER SIZE. Against the comparable frames f006 to f008 (30 to 38
blobs) ours reads 48, 39, 30, 30. The only reference frame that beats us is f001, the densest framing of the
same set. So the count is NOT deficient and spreading the groups would be a shuffle, not a fix.

THE OVERLAP ARM DID WHAT MAIN PREDICTED, and the blob count shows it: OV11 before the arm reads 70, 50, 36,
34 and CY15 after reads 48, 39, 30, 30, at unchanged coverage. Adjacent blossoms merged into fewer, larger
masses, which is exactly "clusters that read as separate rosettes become a continuous mass".

WITHDRAWN Dec 14: every spacing-to-size figure in the two entries below, on both sides. The comparison was our DRAWN spacing against the reference's VISIBLE
spacing, which cannot be the same statistic; see the Dec 14 entry "THE SPACING ANCHOR, MEASURED BEFORE THE ARM". Read the numbers below as the history of a target
that was never established, not as a target.

SO THE ONE STATION THAT IS ROBUSTLY WRONG IS BLOSSOM SIZE: 6.05 per cent of frame width against the
reference's 2.3 to 3.0, and it is wrong at every filter size and on every comparable frame. It also explains
the spacing ratio without a second cause: at HALF the blossom size and the same world spacing, our
spacing-to-size ratio would go from 0.60 to 1.20, toward the reference's 1.70 to 2.40.

THE NEXT ARM IS BLOSSOM SIZE, NOT SPACING AND NOT FRAMING. Halve the radius, then measure apparent size, the
spacing-to-size ratio, coverage at five thresholds, the visible blob count at four filter sizes, and both
colour axes, on the same frame.

## Dec 12 12:40 - the size arm was vetoed by the eye, and the spread arm is the keeper

SIZE ARM (halved radius): every number improved and the picture got worse. Apparent size 6.05 to 3.03 per cent
of frame width, spacing ratio 0.60 to 1.20, and the coverage curve shape finally agreed with the reference at
all five thresholds. At phone size the blossoms read as CONFETTI and the field dissolved. NOT COMMITTED.

WHY THE NUMBERS WERE WRONG AND THE EYE WAS RIGHT: fraction of frame width is the correct normalisation for
COVERAGE, because an areal fraction is genuinely scale-free, and it is the WRONG normalisation for SIZE,
because legibility depends on absolute pixels on a fixed-resolution screen. Our blossoms were 24.9 px against
the reference's 22.5 to 30.2 px in absolute pixels all along. Size was never wrong. Dividing by a frame width
that differs by 2.3x between the two sources manufactured the error. The spacing-to-size ratio survives the
same objection because it is dimensionless, and it said SPACING all along.

SPREAD ARM, offsets doubled, size and count untouched:
  quad side            24.9 -> 25.0 px        (held, as intended)
  nearest neighbour     5.1 -> 10.4 px
  5th neighbour        15.0 -> 31.1 px
  spacing/size ratio   0.60 -> 1.25            (reference 1.70 to 2.40)
  coverage 0.02/0.04/0.06/0.08/0.10  21.55/15.75/11.75/8.34/5.50 -> 24.61/17.44/12.22/8.25/5.46
  reference f006-f008                 15.0-15.9 / 11.2-12.4 / 9.4-9.9 / 7.8-8.0 / 6.2-6.7
  blob count fs 31/45/61/91           48/39/30/30 -> 65/67/59/51   (reference 30-38/33/30/26-28)
  colour red-minus-green              -8.5 -> -10.3  (reference -11.8, -13.3)  MOVED TOWARD
  colour red-minus-blue              -13.5 -> -11.0  (reference -11.0, -7.2)   MOVED TOWARD, matches f001
  sharpness                          0.0316 -> 0.0333  (reference f006 0.0339) MOVED TOWARD

Five stations improved, one overshot, and the look is the best frame of the session: the canopy reads as a
continuous mass with individual blossoms legible in it, and the field carries down the left and along the floor.

THE COLUMNS THAT DISAGREE: the spacing ratio is still SHORT of the reference at 1.25, while the blob count is
now ABOVE it at 51 to 67 against 26 to 38. Both cannot be fixed by more spreading, so the reference's
arrangement must differ structurally rather than in degree - fewer, tighter clusters with more open water
between them, against our many loose ones. That is the next question, not another multiplier.

## Dec 12 12:44 - caption band cleared of blossoms, and the other four modes looked at for the first time

THE DEFECT WAS A GUARD THAT WAS NEVER WRONG, ONLY UNEXERCISED. The code keeps the FISH out of the caption band
("the label sits at 23.5 per cent from the top, so fish stop below it") and nothing kept the BLOSSOMS out,
because until the spread arm the canopy never reached it. My own arm filled the band and made the omission
visible. The band is fy 0.368 to 0.530 in the same screen-fraction units the clusters are placed in, so a
blossom whose own radius reaches into it is now pushed to the nearer side.

LOOKED AT THE RESULT: the caption sits in open water with the canopy above and clusters below, which is what
the reference does. RESIDUAL: the canopy above the band now ends on a flat horizontal edge, which reads
slightly like a shelf. Honest cost of the fix, not hidden.

THE OTHER FOUR MODES, rendered at 1:1 for the first time:
  mode 1 "Too touchy..."  bright blue water, both fish, no blossoms. The cleanest of the five and the closest
                          to the reference's own blue frames.
  mode 2 "Play with them" lavender field, large white bokeh balls, both fish. Reasonable; one ball's edge
                          runs through the caption's line, and the balls are large and flat.
  mode 3 "Touch & tilt"   a round bowl with a bright rim, one pale fish inside, the water line crossing it.
                          THE BOWL IS SMALL - about 40 per cent of the frame width with empty lavender all
                          around it, where the reference's bowl shot fills the frame.
  mode 4 "Clear water"    near-black field with large opaque white balls, pale fish half-occluded behind one.
                          The balls read as moons rather than bokeh: the reference's are soft-edged and
                          semi-transparent, and a fish half-hidden behind one reads as an accident.

## Dec 12 13:15 - depth-of-field unit: both checks fail, and the 2.6 has no provenance in sharpness

Three frames at t 12.55, 15.05, 17.55 (targets 12.5/15.0/17.5, within 0.05 s; FT_SHOTS is a FRAME index, so the
time is (FT_WARP + FT_SHOTS)/60 and the warp was set to 750/900/1050). Every blossom's screen quad and its z
dumped at the shot, so bands and occluders are known rather than guessed. Statistic: p90 of the gradient
magnitude inside each blossom's own disc (r < 0.9 of the quad half-size), then p90 per band.

CHECK 1, p90 SHARPNESS PER SCREEN BAND, per frame rather than averaged:
  t=12.55   top 0.0367   middle 0.0442   bottom 0.0423   TOP/BOTTOM 0.87
  t=15.05   top 0.0373   middle 0.0338   bottom 0.0455   TOP/BOTTOM 0.82
  t=17.55   top 0.0363   middle 0.0439   bottom 0.0434   TOP/BOTTOM 0.84
NOT monotone - the middle is the sharpest band in two of the three frames - and the ratio is 0.82 to 0.87, the
OPPOSITE direction from the specified top-sharp/bottom-soft, against a target of 2.6.

CHECK 2, THE OCCLUDING BLOSSOM SOFTER THAN THE ONES BEHIND IT: FAILS. The field is TWO LAYERS, not a
continuum: 100 blossoms at z -8.1 to -9.7 (the near layer, CRISP texture) and 261 at z -19.4 to -22.7 (the far
layer, BLURRED texture), with nothing between. Near layer p90 0.0466 / 0.0468 / 0.0449 against the far layer's
0.0435 / 0.0256 / 0.0461. The near layer is EQUAL OR SHARPER, never softer. The two-layer blur difference is
about 7 per cent, which is not a depth cue.

THE EXPONENT FIT IS NOT WORTH QUOTING. Per-frame exponents -0.37, -0.69, -0.28 with an RMS log residual of
1.20, 1.17, 1.17 - a factor of about 3.3. No single power law fits, because the depth distribution is two
discrete populations rather than a range, so the right move is a curve (or nothing) rather than an exponent.
Reporting the fit without the residual would have been the least-bad exponent dressed up as an answer.

AND THE 2.6 ITSELF HAS NO PROVENANCE IN SHARPNESS. Measured the same way on the reference's own frames, its
top/bottom p90 sharpness ratio is 0.62 (f_001) and 0.12 to 0.18 (f_006 to f_008) - the OPPOSITE direction, and
those bottom figures are inflated because the pale fish is being counted as a blossom. The 2.6 in this lane's
history is a p90 horizontal RUN WIDTH ratio (0.051/0.051/0.019) from a statistic this lane already ruled
contaminated by the fish body. Using it as a sharpness target is the fish-body artefact returning under a new
name.

## Dec 12 13:17 - 2.6 IS RETIRED AS A SHARPNESS TARGET, and the reference cannot be measured with this instrument

RETIRED: 2.6 IS NOT A SHARPNESS TARGET AND MUST NOT BE REUSED AS ONE. It is a p90 HORIZONTAL RUN WIDTH ratio,
0.051/0.051/0.019, from a statistic this lane already ruled unusable because the pale fish's body inflates it.
It has been reused as a depth-of-field sharpness target purely because it looked like a number. That is the
fish-body artefact returning under a new name, and it is the fifth time in this lane that a statistic has been
trusted for a property it was not measuring. Anyone reading the earlier entries should treat 2.6 as
contaminated and not as a target.

THE REFERENCE MEASUREMENT, ATTEMPTED PROPERLY AND FOUND INSTRUMENT-LIMITED. The plan was per-blossom p90
sharpness against apparent size as a depth proxy, with the fish masked out. Two things broke it, both visible
in the overlay (REFBLOB_f_001.png):

  1. A brightness-above-local-background mask marks blossom RIMS, not areas, on this content - the green in the
     overlay outlines every blossom and leaves the interior unpainted. The reference's blossoms are large,
     smooth and low-contrast against a pale background, so their interiors do not exceed the local mean. A
     per-blossom AREA, and therefore a per-blossom size, is not available from this mask.
  2. The fish exclusion, by elongation, picked THE TANK'S LEFT GLASS EDGE - elongation 24.0, a thin vertical
     strip - instead of a fish. So the fish was never excluded and the glass edge was.

What the per-size-tercile ratios give anyway, across seven frames: large/small 0.14, 0.17, 0.66, 0.42, 0.43,
0.67, 0.39, with the small-blob p90 varying from 0.076 to 0.31 between frames. No monotone relation survives,
and the spread between frames is larger than any within-frame trend.

AND THE ONE VERSION THAT DID WORK POINTS THE OTHER WAY. p90 over the rim mask, per screen band, per frame:
f_001 top/bottom 0.62; f_006 to f_008 0.12 to 0.18. The reference is BOTTOM-SHARPER, which is the opposite of
a focus falloff. Even with the fish inflating the bottom figures, a reference that runs five times sharper at
the bottom is not demonstrating one.

CONCLUSION: there is no evidence in the reference of a continuous focus falloff, and the instruments here
cannot produce a clean negative either - so there is no target with provenance, and building a falloff would
add a cue the thing we are matching may not use. THE DEPTH IN THE REFERENCE READS FROM SIZE AND OCCLUSION,
which the build already has, and the two-layer field with a 7 per cent blur difference is enough for that. Arm
closed unless a better reference instrument turns up.

## Dec 12 13:18 - reopening condition for the depth-of-field arm, recorded as asked

REOPENING CONDITION: A REFERENCE INSTRUMENT THAT SEGMENTS INDIVIDUAL BLOSSOMS. Not "try harder" - the specific
thing that has to exist, because MERGING is what defeats every area-based mask on this reference. The blossoms
touch and overlap, so any threshold mask returns merged masses whose interior petal edges are missing, and a
per-blossom size (the only depth proxy the reference offers) cannot be recovered from it. Everything else about
the arm is ready: the frames, the per-blossom p90 statistic, the dump that gives our own geometry, and the
per-frame reporting. Only the reference segmentation is missing.

Until then the arm stays closed and the build keeps the depth it has, which reads from size and occlusion.

## Dec 12 13:21 - the blue star was a BASE GAP, not a seam, and closing it flattens the flower

RE-EXAMINED ITEMS 1 AND 2 AT 5x ON THE CURRENT BUILD, and both were still visibly short even though the code
changes had landed. The reason is worth keeping: the overlap arm made the petals CROSS, and the seams between
them were still HOLES, so the water showed through as a blue-grey star radiating from every blossom's centre.
At 1:1 it is invisible; at 5x it is the most obvious thing in the flower. A code change that is right in
principle can still leave the visual defect it was aimed at.

FOUR ATTEMPTS, and the first three are why the fourth worked:
  1. NEIGHBOUR COMPOSITE - evaluate the neighbouring petal at the same radius and take the max coverage.
     RENDERED BIT-IDENTICAL, 0 pixels. That is a proof, not a failure: the petals already cover each other at
     the seam, so the star was never a seam hole.
  2. SOLID CENTRE - fill the inner disc (r < 0.42) solid with a narrow taper. The star's CENTRE closed and the
     wedges beyond it remained. 1617 water-like pixels inside blossoms -> 1482.
  3. Diagnosed the remainder as the BASE GAP: at 0.55 of its own sector a petal leaves a wedge between itself
     and its neighbour that NEITHER covers. So the petal now runs at 0.90 of its sector at the base and past
     1.0 from t 0.33. The star is gone.
  4. But the flower went FLAT, because the holes had been doing the separating. A blossom separates its petals
     with a SHADOW, so with the holes gone the shadow carries it: stronger (0.40 against 0.20) and deeper
     (0.90,0.78,0.86 against a light neutral), which is safe now because it is a line along the seam rather
     than the neighbour's edge crossing a gap.

THE RESIDUAL, stated plainly: the field is now PALER and more uniform than the spread build. The water lines
that used to give contrast were the defect, so replacing them with pale petal is the right direction, but the
tonal range the reference has - a clear deeper pink shadow line between petals - is not yet there.

## Dec 12 13:30 - seam hue and petal whiteness: two axes matched, three things still short

MAIN'S ORDER was: the seam should be a deeper SATURATED PINK of the petal's own hue at low alpha rather than
a neutral darkening, and the petals away from the base should go WHITER. Both are now in, and both were
measured rather than chosen.

THE INSTRUMENT. Two, and they disagree; both are reported.
  A. AGGREGATE, the one the warmth and blue axes were settled on: mean red-minus-green and red-minus-blue
     over all bright pixels (lum > 0.85). 30k-44k pixels per frame.
  B. PER-BAND PROFILE: the same axes on petal pixels only, in five radial bands from centre to tip. About
     100-170 pixels in its outer bands.
Reference, instrument A: R-G +13.7 / +12.5 / +12.6 and R-B -3.6 / -8.7 / -9.9 on f006 / f007 / f008.
Ours BEFORE: R-G -0.9, R-B -17.9. Ours AFTER: R-G +12.6, R-B -5.4. Inside the reference's range on both axes.

WHY A NEUTRAL WHITE COULD NOT WORK. The blossom draws at roughly 0.65 effective coverage over blue-grey
water, so every rendered petal is pulled toward the water's cast. Solving that blend for the reference's
rendered value gives a shader colour near 255,236,242 - a distinctly PINK white. The reference's "white" is
a warm pink-white, not a neutral one. That is the whole reason the earlier whiter-and-neutral attempt
measured -0.9 where the reference sits at +13.

THE SEAM went from a pale near-neutral mauve (saturation 0.13) to a saturated pink of the same hue (0.36) at
a lower lerp cap, so it reads as transmitted light rather than as a dark mark. Its strength now fades out
toward the rim, which also stops the five seams converging into a star of spokes at the edge.

WHAT THE TWO INSTRUMENTS DISAGREE ABOUT, stated as open rather than settled. Instrument B says the reference's
pink is a BUMP along the radius - strongest mid-petal and WHITER AT THE TIP than at mid (9.2 12.3 12.6 9.9
7.6 on f006, 19.7 16.2 13.1 11.2 8.4 on f007) - while a monotone ramp makes ours pinkest at the tip
(13.5 9.8 6.9 10.2 13.6). A bump was built to match it and made the aggregate WORSE (+12.7 down to +7.9),
so it was reverted. Two instruments, one says matched and one says the radial shape is wrong; the aggregate
covers 300 times more pixels, so it is the one being trusted, and the per-band shape stays open. Tuning the
shader to a 94-pixel outer band would be fitting noise.

STILL SHORT AT 5x, all three named rather than glossed:
  1. Our seams are CRISP and REGULAR, converging like spokes; the reference has no crisp line anywhere, only
     soft shading. Part of that is the reference being a compressed video frame with motion blur, and the
     sharpness arm already settled that our edge strength sits at the top of the reference's range rather
     than below it - so this is a shape-and-softness difference, not a resolution one.
  2. Our centre is a SATURATED ORANGE DOT. Measured on the yellowest 15 per cent of the centre disc: ours
     red-minus-blue +50, the reference +0 to +13, i.e. four times too warm over a larger area. The reference's
     centre is a soft yellow-green smudge. This is the clearest remaining mismatch and it is measurable.
  3. Petal outlines are hard-edged where the reference's fade; see (1) for the same caveat.

## Dec 12 13:38 - the centre: wrong colour AND wrong place, and the wrong place is the finding

MAIN'S DIRECTION was right and incomplete, and the measurement added the part neither of us had. Ours was a
saturated orange dot at red-minus-blue +50 against the reference's +0 to +13.

INSTRUMENT, built so that a mis-centred disc cannot hide a yellow core (the first version of this measurement
was mis-centred and wrongly reported the reference as having none). For each blossom: find the YELLOWEST pixel
inside it, then report (a) that peak yellowness, (b) the area above two thresholds inside a disc of half the
blossom radius around that peak, (c) how far the peak sits from the blossom's centre in radii.

REFERENCE, twelve blossoms across f006/f007/f008, peak yellowness:
  -1.5  +7.5  -7.0  -46.5  /  -4.5  -8.0  +16.0  -22.0  /  -2.0  -8.5  +29.0  +32.5
Ours before: +39.5 +42.5 +65.0 +22.0, with 6 to 11 per cent of the half-radius disc above the first threshold.
Ours after: +5.0 +4.5 +29.5 -3.5, with 0 to 2.2 per cent.

THE FINDING, and it is the reason the colour change alone was not the whole answer: the reference's yellowest
point sits at 0.47 to 0.60 of the blossom's radius from its centre on ELEVEN OF TWELVE blossoms (the twelfth
is at 0.13). Ours sat at 0.08 to 0.17, i.e. dead centre, on every blossom. So our centre dot was in the wrong
PLACE as well as the wrong colour: what the reference has is a soft olive WASH out toward the inner petal,
not a stamen cluster in the middle. Where it exists at all - two blossoms of twelve - it covers 7 and 16 per
cent of the half-radius disc at peak +29 and +32, and it is olive at low saturation, 239,220,196, not orange.

CHANGE KEPT: spokes to 0.24 of the radius at 0.45 strength, colour rotated from orange (0.98,0.84,0.36) to a
pale olive (0.96,0.90,0.72), stamen dots paler and wider (sigma 0.038 to 0.055), centre disc from a saturated
pink (0.93,0.52,0.58) to a pale one (0.95,0.66,0.70).

WHAT I SAW AT 1:1, before the numbers: the blossom mass reads softer and more uniform, and individual flowers
are LESS legible than before - the warm centre was carrying a lot of the legibility of a single blossom. That
is a real trade and it is the thing to watch if the field starts reading as pale discs.

STILL OPEN: the reference's olive wash, where it has one, is bigger than ours (7-16 per cent of the disc
against 2). Reproducing it means a warm tint at 0.6 of the radius rather than at the centre, which risks the
dusty look the neutral seam produced. Not attempted in this pass; it is the next candidate.

## Dec 12 13:43 - the warm wash: right radius, and the FIELD caught what the per-blossom numbers missed

MAIN ORDERED the warmth moved to about 0.6 of the blossom radius, present on some blossoms and near-absent
on others, with the SPREAD widened rather than the mean moved, plus a legibility check against the state
before the centre change.

FIRST ATTEMPT WAS WRONG IN A WAY THE PER-BLOSSOM NUMBERS COULD NOT SEE. Wash at 0.6 radius, strength 0.55,
on an equal third of blossoms (the variant pick was `int(rng.randf() * 3.0)`). The per-blossom statistics came
out close to the reference - one blossom at peak +28.5 covering 11.4 per cent of the disc against the
reference's +29/+32 covering 7 and 16.4 per cent - and at 5x the same blossom showed an olive-yellow BLOTCH
that read as a bruise, and at 1:1 the whole canopy had gone yellow-cream. The field-level bright-pixel
red-minus-blue went from -5.4 to +5.1 against the reference's -3.6 to -9.9: the white-dominance established
two units ago was gone.

THE LESSON: a per-blossom statistic cannot see HOW MANY blossoms carry a trait. Frequency is a field property
and it needs a field instrument. The reference carries its warm wash on about two blossoms in twelve; an equal
third is three times too many, and no amount of getting the individual blossom right would have shown that.

SECOND ATTEMPT, kept: variant pick weighted so the neutral variant is 62 per cent, the faint one 25, the warm
one 13 - close to the reference's two in twelve - with the wash paler (0.97,0.89,0.66) and narrower (sigma
0.18). Field red-minus-blue came back to -2.7 against the reference's -3.6 to -9.9, i.e. at the warm edge of
the range rather than outside it, and red-minus-green held at +12.5 against +12.5 to +13.7.

LEGIBILITY CHECK, and it does NOT come back. Per-blossom luminance range and petal-to-water contrast over eight
blossoms, before the centre change against now:
  luminance range    median 0.216 -> 0.203   (mean 0.196 -> 0.186)
  petal-water contrast median 0.083 -> 0.087 (mean 0.082 -> 0.084)
Contrast is marginally better; the luminance RANGE is still about six per cent short of before. So the warm
wash did not restore the legibility the orange dot was providing. Part of that range was the dot's own dark
blue channel rather than legibility in any useful sense, but the check as ordered does not pass, and that is
the honest reading rather than a favourable one.

SPREAD ACROSS BLOSSOMS, ours now: peaks -9.5, +1.0, +22.5, -6.0 with the yellowest point at 0.04 to 0.51 of
the radius. Reference: -46.5 to +32.5 with the yellowest point at 0.47 to 0.60 on eleven of twelve. The radius
is now right and the spread is wider, but NO blossom in this frame crosses the measuring threshold, so the
area where it appears is 0 against the reference's 7 and 16.4 per cent. More strength on the rare variant
would fix that and would push the field colour past the reference's warm edge. That is the open trade.

## Dec 12 13:48 - spread widened on the cool side, and the legibility proxy is the wrong instrument

SPREAD, DONE AND IT WORKED. A fourth variant carries a COOL wash at 0.6 of the radius (0.93,0.94,1.0 at 0.90
strength), picked on 12 per cent of blossoms, with the neutral variant now 55 per cent, faint warm 20 and warm
13. Twelve blossoms in our frame now span -46.0 to +23.0 against the reference's -46.5 to +32.5, and the
coolest one sits at 0.58 of the radius, which is where the reference's extreme sits. Field red-minus-blue went
from -2.7 to -4.3, i.e. from the warm EDGE of the reference's range into it. Cost, stated: red-minus-green
slipped from +12.5 to +11.8, just below the reference's +12.5 to +13.7, because the cool wash touches 12 per
cent of the blossoms.

THE LEGIBILITY TARGET WAS NOT MET, AND THREE ATTEMPTS FAILED. Target was the pre-centre-change luminance range,
0.216 median. Tried, each rendered and measured on eight blossoms:
  1. PER-PETAL VALUE OFFSET (each petal up to 5.5 per cent darker, so petals differ from each other)
     range 0.216 -> 0.192, contrast 0.083 -> 0.077, bright pixels 36.7k -> 27.0k. WORSE, and the mechanism is
     obvious in hindsight: darkening every petal pushes pixels below the brightness threshold instead of
     separating petals, so it cost both metrics.
  2. STEEPER PETAL ALPHA RAMP (26 to 40) - range 0.203, contrast 0.087, i.e. nothing measurable.
  3. DEEPER SEAM VALUE (lerp cap 0.40 to 0.62, same pink) - range 0.199, contrast 0.080, bright pixels 30.9k.
     Also worse.

WHY ALL THREE FAILED, and this is the finding: the metric is max-minus-min luminance inside a disc of 0.9 of
the blossom radius. That disc contains WATER between and behind the petals, and the background is the darkest
thing in it, so the minimum is background, not the blossom. What the 0.216 measured before was largely the
ORANGE DOT's dark blue channel sitting inside the disc, which is exactly what I told Main was range rather
than legibility. So the check cannot be passed by any change to the petals, and it cannot distinguish a
legible blossom from a dark pixel anywhere in the disc. The instrument is unfit, the same way the p90 run
width was unfit for detail and the brightness-above-local-background mask was unfit for area.

WHAT WOULD BE FIT, for the next pass: luminance range restricted to PETAL pixels (the bright mask eroded
inward, so background cannot contribute), or the boundary-contrast measure the sharpness arm already settled -
median gradient magnitude across the petal boundary, which is a per-pixel edge strength and cannot be
contaminated by background inside a disc.

STATE OF THE BUILD: this is the CO1 frame, restored and verified bit-identical (0 changed pixels) after the
three failed attempts were reverted, so what is committed is what was measured.

## Dec 12 13:51 - clean legibility instruments, re-derived targets, and the three attempts re-run

TWO INSTRUMENTS, both chosen so nothing inside the disc can be mistaken for the blossom.

  A. PETAL-LUMINANCE RANGE. Luminance max-minus-min over petal pixels only: the bright mask (lum > 0.84)
     inside 0.85 of the blossom radius, eroded one pixel so edge blends cannot contribute, and the stamen
     EXCLUDED by construction because it is darker than the threshold. Water cannot enter because it is below
     the threshold, and it is outside the radius anyway.
  B. BOUNDARY GRADIENT. Median gradient magnitude along the OUTER boundary of the filled bright mask (mask
     minus one erosion, after filling holes so the darker stamen does not create a fake inner boundary).
     Reported per blossom and frame-wide.

TARGETS, MEASURED ON THE BEFORE BUILD (SW6, the orange-dot frame) WITH THESE SAME INSTRUMENTS, because a
target from a different instrument is a number from a different experiment:
  petal-luminance range  0.065 (median over 6 usable blossoms)
  boundary gradient      0.0147 per blossom (n=9), 0.0212 frame-wide

CURRENT BUILD (CO1) ON THE SAME INSTRUMENTS:
  petal-luminance range  0.060 (n=9)      - 8 per cent short of the target
  boundary gradient      0.0176 (n=10)     - 20 per cent ABOVE the target
                          0.0211 frame-wide - level with it

So the legibility deficit is not the 6 per cent the contaminated instrument reported on a 0.216 baseline. It is
8 per cent on one instrument and already met on the other. The old 0.216/0.203 pair was measuring the orange
dot's dark blue channel and the water inside the disc.

THE THREE ATTEMPTS RE-RUN AGAINST THE CLEAN TARGETS, all rendered and measured:
  A1 per-petal value offset   petal range 0.042  boundary 0.0168  frame 0.0214   range -35 per cent
  A2 steeper alpha ramp 40    petal range 0.059  boundary 0.0168  frame 0.0209   nothing
  A3 deeper seam (0.62)       petal range 0.052  boundary 0.0258  frame 0.0225   boundary +47 per cent
                                                                                range -13 per cent
None improves the petal range, and both failures are mechanical rather than mysterious:
  A1 is MULTIPLICATIVE. Multiplying every petal by a factor below one scales both the maximum and the range,
     so it cannot widen a range - it can only shrink it. Widening needs an ADDITIVE separation.
  A3 darkens the seam, and the darker seam pixels then fall below the 0.84 threshold and drop OUT of the petal
     mask, so the dark end of the range is cut off by the instrument instead of being measured. A3 does raise
     the boundary gradient by 47 per cent, which is the edge-strength reading and is the one that says
     "crisper", so A3 is a real candidate if edge strength is the goal and the petal range is the wrong goal.

A DEFINITION SENSITIVITY WORTH KNOWING, because it bears on the sharpness arm: filling the mask's holes before
taking the boundary changes the frame-wide gradient a lot. Without filling, the arm measured the reference at
0.0149 and ours at 0.0208 - ours crisper than the reference. With holes filled, the reference reads 0.0233 and
0.0286 on f006/f007 and ours reads 0.0211 - the reference crisper than ours. Both numbers are correct for
their own definition. The arm's conclusion that our edges sit at the top of the reference's range therefore
holds only under the unfilled definition, and it is stated here rather than quietly dropped.

## Dec 12 13:54 - A3: deeper seam, and the width was the artefact not the depth

PETAL-LUMINANCE RANGE RETIRED at Main's instruction: A3 darkens the seam and the darkened pixels cross the
0.84 threshold and drop out of the mask, so that instrument cuts off the dark end of the very change being
made. The 13 per cent loss it reported was a threshold artefact. BOUNDARY GRADIENT is kept as the edge
instrument, and from here every edge number states its mask definition, because the filled and unfilled
definitions give opposite answers about whether we are crisper than the reference.

A3 AS ORDERED: seam depth 0.40 to 0.62, rim fade retained. Measured, FILLED-MASK DEFINITION:
  per blossom 0.0258 (target 0.0147), frame-wide 0.0225 (target 0.0212). Both targets exceeded.
But at 5x the seam read as broad pink WEDGES between the petals rather than as a line, and the bright pixel
count fell from 36.7k to 30.9k. The wedges are a WIDTH artefact, not a depth one, so the depth was kept and
the width narrowed 0.095 to 0.070.

A4, KEPT:
  boundary gradient per blossom 0.0196 (target 0.0147, +33 per cent)
  boundary gradient frame-wide  0.0229 (target 0.0212, +8 per cent)   [filled-mask definition]
  bright pixels 36,774 - back to the pre-A3 level, so no coverage was lost
  field colour red-minus-green +11.0, red-minus-blue -5.0
At 5x the petals now separate by a crisp pink line with no wedges and no star of spokes at the rim, and the
rim fade is doing its job - the spokes complaint was a shape error and it did not come back.

COST STATED: red-minus-green fell from +11.8 to +11.0 against the reference's +12.5 to +13.7. A narrower pink
seam removes pink from the field, so the two arms pull against each other: seam crispness costs petal warmth.
On the same judgement already recorded, a field sitting a little cooler than the reference is the better error
than a canopy reading yellow-cream, so this is kept and the cost is written down rather than compensated
blind.

## Dec 12 14:07 - composition at 1:1: the canopy was a sheet, and coverage and connectivity are one knob

THE READING AT 1:1, before any number: the upper third was one continuous sheet of blossom running off both
edges, ending in a fairly straight lower boundary, with a broken diagonal band beneath and a sparse lower
half. It read as a roof with a thin fall under it. Numbers: bright coverage top/middle/bottom 27.8 / 19.9 /
5.5 per cent, stable across three sampled times, and the largest single connected mass in the top third was
26,180 px - 74.9 per cent of that band's bright pixels. One sheet. The bottom third's largest mass was 644 px,
about one blossom, so the bottom was genuinely discrete.

ATTEMPT 1, WRONG: hang two of the seven canopy clusters lower and raise the counts, to make the lower edge
ragged. The mass went UP, 74.9 to 92.2 per cent, because hanging clusters lower CONNECTS the canopy rather
than breaking it. A connected mass is broken by GAPS, not by a ragged edge.

ATTEMPT 2, KEPT: the seven canopy clusters are spread into distinct horizontal slots with jitter, each one
smaller (8 to 13 blossoms, spread 0.05 to 0.10 instead of 0.06 to 0.15), and the two gap groups reach further
down and sit closer to the camera, with the floor groups given more blossoms.
  top band largest mass   74.9 -> 44.2 per cent (39.1 and 43.2 at the other two times)   TARGET MET (<50)
  bottom band coverage     5.5 -> 8.8 per cent (8.7 and 8.9)                              TARGET SHORT (2x asked)
  top band coverage       27.8 -> 14.5 per cent
  field colour            R-G +11.0 -> +10.0, R-B -5.0 -> -6.8

ATTEMPT 3, REVERTED: ten smaller canopy slots restored the upper band's coverage to 31.7 per cent, and the
largest mass went straight back to 91.7 per cent. The extra slots fill the gaps that were doing the breaking.
So COVERAGE AND CONNECTIVITY ARE THE SAME KNOB at this threshold: any change that restores canopy area
re-bridges it. The mass target and a 2x bottom target cannot both be met by moving counts; the bottom needs
its own change, which the closer gap groups already started.

THE COSTS I AM NOT HIDING. The canopy is half as dense, and at 1:1 the upper-left corner now reads as a hole
rather than a canopy edge. The field colour moved a full level on red-minus-green and 1.8 on red-minus-blue,
because fewer blossoms means less pink in the field - so a composition change does move the settled colour,
contrary to the assumption that it would not.

## Dec 12 14:07 - touch targets

64x64 design px with 8 px separation, and a faint ring outside the filled dot so the glyph reads as something
tappable rather than as decoration. Measured on the render (design-to-screen factor 0.763 at 412 wide):
  hit area      56x50 -> 64x64 design px = 48.8 x 48.8 CSS px on a 412 wide phone (was 42.7 x 38.2)
  gap between neighbouring targets  4 -> 8 design px = 6.1 CSS px (was 3)
  glyph disc    22 -> 26.7 design px, ring out to 44 design px
  pitch         59.6 -> 72.1 design px, measured at 55.0 screen px between dot centres
Both axes now clear the 44 px guidance, and the wrong-target risk is a 6 px gap rather than a 3 px one.

## Dec 12 14:11 - warmth put back in the petal body, not by adding blossoms

THE DRIFT: the density change removed blossoms and with them the pink that held the field, so red-minus-green
came out at +10.0 - 2.5 BELOW the reference's floor of +12.5 rather than inside its range. Red-minus-blue at
-6.8 was still inside -3.6 to -9.9, so it was the warmth that had gone, not the blue.

THE FIX, deliberately in the petal body rather than in more blossoms, because blossoms are the knob that
re-bridges the canopy. Green at the rim down 0.023 in two steps, blue untouched.
  step 1 (-0.015): R-G +12.0 +12.4 +12.3 - at or just under the floor
  step 2 (-0.023): R-G +13.1 +13.5 +13.4 - INSIDE the reference's +12.5 to +13.7 at all three sampled times
                   R-B -6.2 -5.0 -5.0     - inside -3.6 to -9.9

DENSITY RE-MEASURED IN THE SAME PASS, because the order was that the colour fix must not quietly undo it:
  top band largest mass 44.8 / 38.7 / 43.1 per cent - still under the 50 target, unchanged by the colour work
  top coverage 13.8 / 13.2 / 14.1, middle 25.4 / 25.0 / 25.1, bottom 8.4 / 8.2 / 8.4

BOTTOM BAND RECORDED AS SHORT, not chased: 8.4 to 8.8 per cent against the 11 that a doubling asked for, and
it drifts with the mask threshold as the petals warm. The mechanism that would close it is the closer gap
groups, which are half-built.

## Dec 12 14:22 - the depth cue was present and SATURATED, because z was transformed twice

MAIN'S READING: the field is flat - a blossom at the top of the frame and one at the bottom are the same
brightness and the same edge softness, where in the footage the far ones are dimmer and softer because there
is water between the camera and them.

FOUND A WIRING BUG BEFORE TOUCHING ANY PARAMETER. The cluster depth c["z"] is stored ALREADY IN WORLD UNITS,
mapped once when the cluster is built (-10.5 to -8.2), and the per-blossom line mapped it a SECOND time:
z = -7.153 + 1.4516 * c["z"], which lands at -22 to -19. The depth cue is calibrated for -11 to -6.5, so
`near` evaluated to 0 for almost every blossom in the field: the cue was present, saturated at its far end, and
that is why the tank reads flat. A dump instrument was added (FT_BDUMP prints every blossom's depth, screen
centre, screen radius and alpha) to see it: z spanned -21.92 to -6.51 with the 33rd and 67th percentiles at
-20.58 and -19.17, i.e. two thirds of the field within 1.4 units of depth and all of it past the cue's range.

FIX, and the trap in it. Using the stored z directly puts the field at -10.18 to -6.15, where the cue has a real
gradient. But the quad size was compensating for the wrong depth through rsc0, so the first attempt shrank the
field by 2.5x - screen radius median 11.1 to 4.3, bright coverage 15.9 to 4.6 per cent. The apparent size the
old build actually had is 0.184 of nominal (rsc0 4.54 at a camera distance of 24.7), so the quad now scales
with 0.235 x (CAMZ - z), which puts the screen radius median back at exactly 11.1.

CUE DEEPENED: far albedo 0.86/0.88/1.0 with alpha 0.72 (was 0.92/0.94/1.0 at 0.85), and the blurred texture
starts at 0.45 of the depth range instead of 0.35.

WHAT MOVED, and what I will not claim:
  top band largest mass  44.8 -> 37.3 / 36.2 / 36.2 per cent   (density work intact, target still met)
  bright coverage        15.9 -> 17.2 per cent
  bottom band            8.4 -> 9.0 / 8.8 / 9.1 per cent
  field colour           R-G +12.7 / +13.1 / +13.3 inside the reference's +12.5..13.7; R-B -5.0 / -3.7 / -3.4,
                         the last of which is 0.2 outside the range's warm edge
  EDGE SOFTNESS, the clean instrument: far third 0.0039 median ring gradient against near third 0.0055, a
                         ratio of 1.41 - the far field is measurably softer and that number is stable between
                         the cue-off control and the cue-on build, so it measures the texture, not the cue.
  BRIGHTNESS, NOT CLAIMED: the near/far luminance ratio reads 0.95 with the cue on and 0.97 with the cue
                         SWITCHED OFF ENTIRELY, so that instrument is confounded - the discs overlap
                         neighbouring blossoms and the near group is intrinsically darker in the disc
                         measure. A paired same-blossom comparison fails the same way (near group moved 4.0
                         per cent between control and cue-on, which it should not have moved at all).
BY EYE the pair is still fairly flat. So the honest state is: the wiring bug is fixed and the softness cue is
real and measured, and the brightness cue is too weak to demonstrate with any instrument I have built.

NEXT INSTRUMENT, if the brightness falloff is to be held to a number: restrict the measurement to ISOLATED
blossoms - no neighbour centre within 1.5 radii - so a disc cannot contain another blossom's pixels. That is
the only clean way to compare near against far on brightness.

## Dec 12 14:28 - the isolated-blossom instrument: the brightness cue is softness only, on this palette

THE INSTRUMENT MAIN ASKED FOR. Pooled over the three sampled times so the sample is not one frame: a blossom
qualifies if no other blossom's centre lies within 0.80 of its radius plus the other's radius - the minimal
correct exclusion, since the measured disc is 0.80 r and anything wider starts discarding the field rather than
the contamination. n = 50 isolated blossoms, split 15 / 18 / 17 across the depth thirds, standard errors 0.016
to 0.022 on a p90 luminance per blossom. That is enough to resolve a 5 per cent effect and not a 1 per cent one.

RESULT, current build: far 0.753 +/- 0.022, mid 0.746 +/- 0.018, near 0.760 +/- 0.021. A 0.9 per cent
near-over-far difference, inside the error. NO RESOLVABLE BRIGHTNESS FALLOFF, even though the material alpha
across the same blossoms runs 0.80 far against 0.97 near.

THREE EARLIER VERSIONS OF THIS INSTRUMENT WERE WRONG, and each failure is instructive:
  1. proportional disc - a big near blossom's disc covers its dark stamen centre, so near measured darker;
  2. fixed 5 px disc - on a small far blossom the disc is mostly background;
  3. annulus 0.35-0.75 r without an isolation filter - neighbouring blossoms inside the ring.
The annulus PLUS the isolation filter is the version above, and it is the only one whose answer does not move
when the parameter moves.

THE PHYSICAL REASON THE CUE CANNOT BE MADE TO WORK BY TRANSPARENCY: this palette leaves almost no luminance
headroom. Frame luminance p50 is 0.694 for the water and the bright petals average 0.890, so a semi-transparent
far blossom converges toward the WATER, not toward darkness - and the water is where a third of the frame
already sits. Making far blossoms more transparent therefore reduces their contrast against the water instead
of dimming them, which is exactly what the softness texture already does.

ABSORPTION TRIED AND REVERTED: far albedo 0.80/0.82 at alpha 0.62 is the right shape for absorption, and it
moved the far group's p90 by 0.007 - inside the error - while pushing the field colour out of the reference's
range on the neutral side (R-B -1.8, -0.5, -0.0 against -3.6 to -9.9) and dropping bright coverage from 17.2
to 13.1 per cent. Unverifiable gain, settled property lost, so it is out and the revert was checked
BIT-IDENTICAL against the previous build (0 changed pixels).

WHAT THE FIELD HAS, THEN: one measured depth cue, the blurred texture on far blossoms, at 1.41x the edge
gradient of the near field. Not two. That is a weaker depth cue than the reference footage has, and it is the
honest state rather than an assumption.

## Dec 12 14:20-14:45 - the moor's body value (dark palette, opacity, and the floor that would not move)

Order from Main: interior luminance into the reference's range (0.007/0.007/0.043, sd 0.005/0.005/0.025),
not toward it; contrast problems inside the fish, not a lift of the body.

Instrument: /tmp/moor2.py - largest connected region at lum<0.45, 4-px erosion for the interior, and a
3-px exclusion of any pixel within 3 px of lum>0.50 so blossom halos over the fish are not counted.

| state | mean | p50 | sd | what changed |
|---|---|---|---|---|
| before | 0.233 | 0.241 | 0.050 | - |
| step1 | 0.183 | - | 0.027 | dark palette cut (mbase 0.04/0.20/0.32 -> 0.030/0.030/0.055) |
| step2 | 0.172 | 0.177 | 0.028 | moor base + SPECULAR 0.9->0.35, ROUGHNESS 0.2->0.35, RIM 0.7->0.22, BACKLIGHT cut |
| step3 | 0.142 | 0.144 | 0.024 | mbase -> 0.008/0.008/0.014 + 0.020/0.018/0.032, moor 0.006+h*0.022, SPECULAR 0.10, RIM 0.06 |

REF f027 interior p50 0.040, sd 0.021. Ours is 3.5x the reference value at step3. Still out of range.

### Three shader edits that were dead code (kept as a warning)
body.gdshader, fin.gdshader and main.gd changes rendered BIT-IDENTICAL (0 px changed, three separate
compares). FT_DUMP=1 shows every fish mesh carrying res://proc.gdshader (one surface) plus two
eye.gdshader meshes. The fish have never used body.gdshader or fin.gdshader. Those files stay at HEAD.

### Two levers that were NOT the lever, and how each was tested
- Post-layer caustic veil: disabling moved the interior 0.234 -> 0.223. Not the cause.
- Glass layer (uGlass 2.0): forcing it to 0 moved 0.166 -> 0.164. Not the cause.
- Opacity: the dark fin's alpha was 0.78 over water near 0.70, which predicts a composite floor of
  0.78*0.02 + 0.22*0.70 = 0.17, i.e. exactly the measured value. That prediction was WRONG: taking the
  dark fin's alpha to 0.985 moved the interior only 0.172 -> 0.166. Recorded because the arithmetic was
  persuasive and still failed.
- A black-albedo null test failed to run as written: the replacement targeted `ALBEDO = col;` but the
  line is `ALBEDO = col + vec3(1.0,0.7,0.5)*uPulse*0.05;`, so only EMISSION was zeroed and the "null"
  was not a null. A null that does not change the output is not evidence until the edit is confirmed in
  the exported copy.

### Residual floor
Albedo does work (0.172 -> 0.142 for a four-fold palette cut) but a constant near 0.12-0.13 survives every
lever pulled inside proc.gdshader. Not yet localised: the candidates left are the ambient environment
(0.5,0.52,0.6 at energy 0.8) lighting the spatial surface, and the water plane's own body in front of the
fish. The next step is to identify that constant before any further palette cut, because a palette cut
made to overcome a constant that is not albedo will flatten the fish without reaching 0.04.

### Visual check (2x crop, /downloads/MOOR_A148_2x.png)
Left before, right step3. The tail goes from a translucent violet fan to dark navy-black; the fin's
striations, the fin spread, the eye's highlight and the pale blossoms lying on the fin all stay readable
against the darker body. No legibility regression, so the contrast-inside-the-fish requirement is met.
The fin rays' own bright edges are now the strongest thing in the fish and read as a pale rim on a black
fan, which is closer to the reference's bright rim on a near-black moor.

## Dec 12 14:50-15:00 - the constant: not the ambient, not the water, not the encoding; the moor was lit like the pale fish

### The sRGB hypothesis, tested and falsified by measurement
Proposed: the palette is linear at about 0.014, 0.142 display to the power 2.2 is 0.0136, so the fish renders its
palette and the gap is an encoding boundary. The arithmetic agrees to 2 per cent (0.01395 vs 0.01365). It is a
coincidence, and the pipeline was measured directly rather than argued about:

| unlit constant emission, linear | PNG value, mean of the same fish mask |
|---|---|
| 0.05 | 0.058 |
| 0.25 | 0.261 |

Exponent from those two points: log(0.261/0.058)/log(0.25/0.05) = 0.93. The frame is 1:1 with the shader's
linear values, with an additive floor near 0.01 from the post and water layers. So 0.142 display is about
0.13 linear, not 0.0136, and no palette change can be explained by a transfer curve.

### The 1.5x-not-4x discrepancy is a floor
value = floor + albedo response. A 3.5x palette cut moved 0.172 -> 0.142, which is consistent with a large
floor and a small albedo term. It is not an encoding artefact; it is the same constant as below.

### What the constant is, by elimination
| test | interior mean | reading |
|---|---|---|
| baseline (A142) | 0.142 | - |
| ambient light energy 0 | 0.123 | ambient is 0.019 of it |
| ambient AND directional light 0 | 0.059 | the lights together are 0.083 of it |
| water plane hidden | whole frame collapses, mask no longer fish-only | the water body IS lit by the same lights, so 0.059 is not a fish-only floor |
| uGlass 2.0 -> 0 | 0.164 (from 0.166) | the glass layer is not involved |
| post caustic veil off | 0.234 -> 0.223 | not involved |

The moor is lit exactly like the pale fish, and a near-black body under water returns almost nothing; only its
rim catches light. Directional light energy 1.1 is the dominant contributor, not the ambient.

### The change kept
Dark body's light response scaled to 0.18 of its albedo: interior 0.142 -> 0.042 display, against the
reference's 0.040. Visual check (/downloads/MOOR_dim018_2x.png, 2x, NEAREST): body reads black with a sheen
along the top, eye highlight reads, blossoms lying on the fin read strongly, fin rays still visible as slightly
lighter striations, fin spread unchanged. No legibility regression.

WHAT WAS MATCHED: a display value, by dimming the light response, not a physical albedo. 0.18 is a chosen
factor, not a solved one; the response measured 1:1 above, so the exact factor can be solved from the target
rather than searched. The reference's 0.040 is a camera and tone-curve display value, not a surface property.

### Also added
- NOT USED headers at the top of body.gdshader and fin.gdshader: every fish mesh carries proc.gdshader
  (verified with FT_DUMP=1), three edits to those files rendered bit-identical.
- FT_NOWATER, FT_NOAMB, FT_NOLIGHT gates in main.gd for the decomposition tests above.

## Dec 12 15:05-15:20 - internal structure, and the reason the ray lines vanished

Main's read of the frame was right and the mean could not see it. Measured on the same mask, same frame:

| frame | n | mean | sd | p10-p90 | local 5x5 sd, median | resid after 9x9 blur |
|---|---|---|---|---|---|---|
| original 0.233 | 7943 | 0.235 | 0.056 | 0.154-0.299 | 0.0086 | 0.0074 |
| dimmed 0.142 | 8478 | 0.141 | 0.027 | 0.104-0.170 | 0.0034 | 0.0019 |
| dimmed 0.042 | 8565 | 0.043 | 0.026 | 0.009-0.075 | 0.0030 | 0.0019 |
| rays emitted 0.044 | 8562 | 0.044 | 0.027 | 0.009-0.075 | 0.0038 | 0.0031 |
| REF f027 | 154 | 0.044 | 0.027 | 0.015-0.078 | 0.0136 | 0.0312 |

Definition: mask = largest region at lum<0.45, opened 3x3, eroded 4 px; local 5x5 sd = per-pixel standard
deviation in a 5x5 window restricted to the mask, median over the mask. It measures ray-vs-gap amplitude
without assuming a ray direction.

### The reference cannot supply a target for this at our scale
The reference's moor interior is 121 to 154 px in every frame it appears in (f010-f027). In frames f040-f049
the largest dark region is 400k to 500k px, but that is the near-black background, not the fish. So the
reference's fin is always about 7x smaller in linear size than ours, and a 5x5 window measures different
spatial frequencies on it. Its 0.0136 is not a target for our 0.0086 to 0.0030, and its resid-after-9x9 of
0.0312 is larger than its own mean because a 9x9 blur is a large fraction of a 154-px object.

Matched-scale check, ours downsampled so the interior has the reference's area: ours reads 0.0103 (0.142 build)
and 0.0119 (0.042 build) against the reference's 0.0136. At the size the reference's fish is actually seen,
our fin structure is close to it. At OUR size it is not, and our size is the one the user looks at.

### Two attempts at the ray edges, one of them informative by failing
1. WIDENING THE RAY MODULATION IN ALBEDO CHANGED NOTHING AT ALL, identical to four decimal places. Not a
   subtle null: the dark fin's own albedo signal is about 0.003 at this body value while the post and water
   layers add a floor near 0.04, so the striations were never dimmed, they were BURIED. Anything that has to
   survive at 0.042 has to be emitted, because emission bypasses the lighting the dimming removed.
2. EMITTING THE RAY EDGES: mean held at 0.044 against the reference's 0.044, local 5x5 sd 0.0030 -> 0.0038
   (+27 per cent), residual 0.0019 -> 0.0031 (+63 per cent). The upper fan now shows radiating lines; the
   lower two-thirds still reads as a solid black mass. Partial, honest, and visible in
   /downloads/MOOR_rays_emitted_2x.png.

The remaining lever is the emission amplitude, and the constraint is that the mean must stay at 0.044 while
the ray peak rises. Ours currently peaks around 0.055 on the rays; matching the original's 0.0086 absolute
striation amplitude needs roughly 2.3x more emission range with the body level pulled down to compensate.

## Dec 12 15:25 - the second iteration, diminishing returns, and the arithmetic that bounds this

Widening the dark fin's emitted ray range from 1.6 to 4.0 (level pulled down to hold the mean):

| frame | mean | local 5x5 sd | resid9 | fin band mean |
|---|---|---|---|---|
| emit 1.6x | 0.044 | 0.0038 | 0.0031 | 0.053 |
| emit 4.0x | 0.045 | 0.0044 | 0.0039 | 0.053 |
| REF f027 | 0.044 | 0.0136 | 0.0312 | 0.030 |

Doubling the ray range bought 16 per cent of structure, not 100 per cent. The reason is arithmetic: a 5x5 local
sd is bounded by the range available to the fin, and the post and water layers put a floor near 0.04 in front of
it. At a mean of 0.045 there is very little room between the floor and the body value for anything to vary in,
so no emission amplitude can reproduce the 0.0086 the fin had at a 0.235 mean. The striations were visible
before partly BECAUSE the body was bright enough to leave room for them.

### The finding that may settle it
The reference's FIN BAND is darker than its body: band mean 0.030 against body mean 0.044, ratio 0.68. Ours is
the other way round, band 0.053 against body 0.045, ratio 1.18. So the reference's fan is a dark mass with
visible ray EDGES at its boundary, not a bright striated fan. If that holds, the flat black fan is closer to the
reference than the striated one, and the ray edges belong at the fan's rim rather than across its face.

That is a decision for Main rather than something to keep tuning, because the two goals now conflict on the
numbers: matching the interior value leaves no dynamic range for internal striations, and the reference itself
shows a darker-than-body fin.

## Dec 12 15:30 - STATED LIMIT: the fin/body ratio is unmeasured and unmeasurable from this reference

The claim that the reference's fin is darker than its body (ratio 0.68, against our 1.18) is WITHDRAWN AND
CANNOT BE RE-ESTABLISHED FROM THIS VIDEO. Two independent reasons, and either alone is enough:

1. The instrument that produced it was wrong: the mask was "interior pixels in the lower 55 per cent of the
   blob's bounding box", which contains the belly and the peduncle as well as the fan. Cutting the fan's
   albedo in half and its emission to a third moved the "fin" value by nothing, which is the signature of an
   instrument not touching its object.
2. The correct instrument cannot be built for the reference at all. A fin-only mask needs the mesh's own
   vFid attribute; a video has no equivalent. The reference's moor interior is 154 px, so its fin is roughly
   40 px, and a hand-drawn mask on a 40-pixel fin carries an error of the same order as the number it would
   produce.

So: the fin/body ratio is UNMEASURED, and a different reference (a still, or a frame where the moor is large)
would be needed to measure it. Any future reader who finds "0.68" in an old message should read this entry:
it was never established.

### The instrument that does work, now in the tree
tools/finmask.py - builds a fin-only mask from FT_FIDDBG=1 (vFid 1.0 = every fin, 0 = body; it separates fin
from body but not one fin from another), reduces it to the components touching the fish in question, and
trims it to pixels that are actually fin in the render under test. Verified by null test on the Dec 12 4.0x
build: emission cut to a third moves it (mean 0.052 -> 0.048, striation amplitude 0.0044 -> 0.0029), albedo
halved does not (0.052 -> 0.051), and the second non-move is the established floor finding rather than a mask
fault. Mask shape check: /downloads/FINMASK_core_overlay.png.

## Dec 12 15:35 - the mid-flank 0.156, opened: it may be a water-level artefact, and the fish barely separates from the water

Looked at the whole frame at 1:1 for the first time this session (/downloads/OURS_full_1to1.png): the pale fish
is small, at x104-158 y451-492, facing right; the moor is the large black fish at x217-347.

THE FIRST MEASUREMENT OF THE PALE FISH, on a warm-hue mask (R-B > 0.02 and L > 0.50, largest blob in that
region), 1655 px:
  fish mean L 0.713, water beside it 0.703  ->  SEPARATION +0.009
  body profile along its length: mean 0.701, min 0.537, max 0.790, range 0.253, mean|step| 0.0109

THE FRAME'S OWN MEDIAN IS 0.694, and the earlier "our body" figure for the mid-flank was 0.693. Those are the
same number to three decimals, which is a warning rather than a coincidence: a body profile that returns the
frame's median is not obviously measuring the body.

THE WATER LEVELS MATCH. Our frame median 0.694; the reference's is 0.680-0.698 in f001-f018 and f028-f039, the
frames with the pale fish in them. So the two pictures have the same water and the 0.156 is not a water-level
difference.

BUT THE RECORD DOES NOT SAY WHICH REFERENCE FRAME THE 0.537 CAME FROM, and the reference's water spans 0.042
(f049) to 0.700 (f001-f018) across its fifty frames. A fish measured at 0.537 against water at 0.70 sits 0.16
BELOW its water; the same fish against water at 0.59 sits 0.06 below. Until the frame is named, the 0.156
cannot be attributed to the fish rather than to the frame it was measured in - the same class of error as the
blossom threshold from a different object.

SO THE CORRECT STATISTIC FOR THIS UNIT IS FISH MINUS WATER WITHIN THE SAME FRAME, measured on both sides:
  ours      +0.009   (fish 0.713, water 0.703, same frame, same rows, water sampled 20-70 px to the left)
  reference NOT YET MEASURED per frame

tools/profile.py is in the tree for this: it takes a frame, finds the largest compact bright blob that does not
touch the edge, and reports the body profile (mean, min, max, range, mean|step|, max|step|). It needs the
pale-fish mask variant rather than the bright-blob variant to be used on our frame, because our fish sits at the
water's own luminance and a brightness threshold finds the water instead.

## Dec 12 15:45 - the mid-flank 0.156 RETIRED: it was a frame-pairing artefact, and the real gap is the opposite sign

Measured fish-minus-water separation WITHIN one frame on both sides, water sampled from patches beside the fish
in the same rows rather than from a global average.

REFERENCE f017 (the frame where the pale fish is large and unobstructed behind the moor):
  water, two pooled patches        mean 0.688  median 0.679
  pale body, box x240-395 y80-300  mean 0.811  SEP +0.123     (this box clips the moor's fin at its lower right)
  pale body, box x250-340 y95-250  mean 0.885  SEP +0.197
  pale body, box x255-330 y110-230 mean 0.890  SEP +0.203
  The tighter the box, the higher the value: the pale body's own plateau is about 0.89, and the box that
  includes water and the moor's fin pulls it down to 0.81. Both are reported rather than the flattering one.

OURS, t 15.10:
  pale body x104-159 y451-493     mean 0.698
  water beside it                 mean 0.708
  SEPARATION                      -0.010

SO THE SIGN FLIPS. The reference's pale fish sits about 0.20 ABOVE its water; ours sits at it. In absolute
terms our pale body is about 0.19 DARKER than the reference's, not 0.156 brighter. The old 0.156 came from
comparing our fish (at the water's level, in a frame whose water is 0.694) against a reference figure of 0.537
that must have been measured in one of the darker-water frames (f019-f027 have water near 0.59). Two correct
numbers from two different frames, compared as if they described the same object - the same class of error as
the blossom threshold and the 2.6 sharpness ratio.

RETIRED: "the body is 0.156 too bright on the mid-flank line". The replacement finding is:
  the pale fish has almost no separation from the water (-0.010), where the reference's has about +0.20.

That is a contrast and value change on the PALE fish, not the moor, and it is the more visible of the two
because a fish the same value as its water reads as a ghost. Our pale fish is currently visible mostly by hue.

Instrument: tools/separation.py (warm-hue candidate finder with water sampled from a band beside the fish).
WARNING on it: on the reference frames it picks blossom clusters, not fish (f015 returned a 36941-px blossom
mass), so its automatic candidate is NOT trustworthy on this video; the numbers above come from hand-placed
boxes checked against a 1:1 look at the frame.

## Dec 12 16:05 - the pale fish: the dim was chasing a mis-measured difference, and the fish is now within 0.03 of the reference

THE ORIGIN OF THE 0.156 WAS FOUND IN THE SHADER, not just retired in the record. proc.gdshader carried:
  pearl *= mix(vec3(1.0), vec3(0.83, 0.72, 0.72), 1.0 - uDark);
with a comment explaining it as "ours 0.862 0.813 0.832 against the reference's 0.717 0.587 0.601 at mid-body -
uniformly 0.15 too bright". That is the 0.156, applied as a permanent dim. It was chasing a comparison between
two different reference frames with different water, and the same-frame instrument says the opposite.

| build | fish | water | separation | fish RGB | R-G |
|---|---|---|---|---|---|
| as committed (dimmed) | 0.698 | 0.708 | -0.010 | 0.75 0.67 0.71 | +0.082 |
| dim removed | 0.761 | 0.708 | +0.053 | 0.82 0.73 0.77 | +0.085 |
| + emission 0.16 | 0.771 | 0.709 | +0.062 | 0.82 0.74 0.78 | |
| + emission 0.60 | 0.851 | 0.714 | +0.137 | 0.89 0.83 0.87 | +0.064 |
| REFERENCE f017 | 0.885-0.890 | 0.688 | +0.197 | 0.92 0.86 0.92 | +0.062 |

THE ALBEDO LEVER IS EXHAUSTED, PROVEN BY A NULL: scaling pearl by 1.30 rendered BIT-IDENTICAL to 1.0, because
the palette's bright end (cc[9] = 0.853 0.799 0.940) is already at the clamp. Emission is the only lever that
reaches, and it is proportional to col so the body keeps its own shading pattern rather than flattening.

WHAT IS LEFT, stated rather than chased: separation +0.137 against the reference's +0.197. Of that 0.06, about
0.026 is our WATER being brighter (0.714 against the reference's 0.688), not the fish being darker. In absolute
terms the pale body is now 0.851 against 0.885-0.890, and per channel 0.89/0.83/0.87 against 0.92/0.86/0.92 -
within 0.03 to 0.06 everywhere, with R-G matching to 0.002 (+0.064 against +0.062). R-B is +0.024 against the
reference's -0.005, so ours is about 0.03 too warm on that axis. Going further on emission would clip: p90 is
already 0.965 against the reference's 0.94.

Water held throughout: 0.708 -> 0.714 across all four builds, i.e. the fish brightened and the water did not.

## Dec 12 16:20 - the moor's blue sheen: measured as hue and saturation, and it is view-dependent

Instrument: within the largest dark region (lum<0.45), eroded 2 px, count pixels with B-R above 0.02 and report
the fraction, the sheen's mean RGB, its hue and saturation, and its centroid in body-relative coordinates.

| frame | body px | sheen px | fraction | B-R range in body | sheen RGB | hue | sat | centroid (u,v) |
|---|---|---|---|---|---|---|---|---|
| REF f015 | 71492 | 41050 | 57.4% | -0.094 to +0.761 | 0.13 0.14 0.21 | 238.4 | 0.37 | 0.49, 0.34 |
| REF f017 | 92189 | 72048 | 78.2% | -0.259 to +0.447 | 0.14 0.14 0.22 | 241.1 | 0.34 | 0.58, 0.44 |
| REF f025 | 172 | 73 | 42.4% | -0.027 to +0.047 | 0.01 0.02 0.04 | 227.6 | 0.77 | 0.34, 0.51 |
| REF f027 | 208 | 27 | 13.0% | -0.133 to +0.063 | 0.04 0.04 0.08 | 232.9 | 0.53 | 0.32, 0.41 |
| OURS before | 9369 | 1329 | 14.2% | -0.012 to +0.075 | 0.07 0.08 0.10 | 225.9 | 0.35 | 0.41, 0.52 |
| OURS sheen v1 | 9361 | 1720 | 18.4% | -0.012 to +0.129 | 0.06 0.07 0.10 | 227.6 | 0.39 | 0.39, 0.47 |
| OURS sheen v2 | 9345 | 3695 | 39.5% | -0.012 to +0.224 | 0.05 0.06 0.10 | 231.7 | 0.48 | 0.43, 0.45 |

VIEW-DEPENDENT, NOT A PAINTED PATCH: the sheen's centroid moves across reference frames (u 0.49, 0.58, 0.34,
0.32), so it tracks the fish's orientation. That is a grazing-angle term, and the shader now uses a fresnel one.

v2 = emis += uDark * vec3(0.17,0.20,0.46) * pow(1 - dot(NORMAL,VIEW), 1.2). Coverage 14.2 -> 39.5 per cent,
max B-R +0.075 -> +0.224, hue 226 -> 232 against the reference's 241, sat 0.35 -> 0.48 against its 0.34.

COST, STATED: the interior mean rose 0.044 -> 0.049, i.e. 0.005 above the settled reference value. The blue
sheen and the near-black body pull against each other, and this build buys sheen with 0.005 of value.

WHAT IS STILL WRONG, from the 2x crop: our sheen lands on the HEAD AND UPPER BACK, which are the grazing angles,
while the reference's is a patch on the FLANK. A fresnel term cannot put it on the flank; that needs a
body-local term (the shader already has vUV and a `side` mask used for the operculum line).

## Dec 12 16:30 - the sheen costs value, the albedo compensation is a NULL, and the two cannot both be held

Order: hold the interior at 0.044 by dimming the body's base by the same 0.005 the sheen added.

THE COMPENSATION DOES NOT WORK, AND A NULL SHOWS WHY. Scaling the moor's base albedo by 0.90 to claw back the
0.005 changed the interior mean by NOTHING: 0.049 before, 0.049 after, p50 0.048 both. That is the same finding
as the fin: at this body value the interior is set by emission and by the post/water floor in front of the fish,
not by albedo, so albedo cannot be used to hold a value that emission moved. The only lever that could hold it
is the sheen amplitude itself.

THE TRADE-OFF CURVE, measured at four amplitudes:

| sheen amplitude | interior mean | blue coverage | max B-R | hue | sat |
|---|---|---|---|---|---|
| none | 0.044 | 14.2% | +0.075 | 225.9 | 0.35 |
| 0.50x | 0.046 | 27.3% | +0.145 | 229.9 | 0.44 |
| 0.72x | 0.047 | 32.9% | +0.180 | 230.9 | 0.46 |
| 1.00x (committed) | 0.049 | 39.5% | +0.224 | 231.7 | 0.48 |
| REFERENCE f017 | 0.044 | 78.2% | +0.447 | 241.1 | 0.34 |

The cost is not proportional at the bottom: even 0.50x costs +0.002, and the full 1.00x costs +0.005. Extrapolating
the same slope, the reference's 78.2 per cent coverage would cost about +0.02 of interior mean, putting us at 0.064
against its 0.044. THE REFERENCE HOLDS 78 PER CENT COVERAGE AT 0.044 AND WE CANNOT, because our floor sets the
interior value and leaves no headroom under it. That is a structural difference between the two renderings, not a
parameter that needs finding.

WHAT IS KEPT: the 1.00x build at 0.049, committed as 6e306ec before this measurement. The 0.50x and 0.72x builds
were rendered and reverted, not committed. The choice between 0.044-with-no-sheen and 0.049-with-39.5-per-cent is
a judgement for Main, not something to settle by picking a number here.

## Dec 12 16:40 - MOTION SAMPLING, first pass: our side measured, the reference side is camera-dominated

Ordered unit: sample every ~40 ms of scene time and compare per-frame mean absolute difference and the
motion-energy distribution against the reference.

OUR SIDE, 8 frames at 33 ms sim-time steps (FT_WARP 903/905/908/910/913/915/918/920, shot time = (warp+3)/60,
so t 15.100 to 15.383):

| step | pairs | whole-frame MAD | p50 abs diff | p95 | frac >0.05 |
|---|---|---|---|---|---|
| 33 ms | 6 | 0.0071 | 0.0023 | 0.0141 | 0.011 |
| 50 ms | 5 | 0.0099 | 0.0039 | 0.0192 | 0.015 |

Within the moor's own region (mask = either frame dark, 12.1k px) the same steps give MAD 0.0942 and 0.1263,
p50 0.0113 and 0.0129, frac>0.05 0.222 and 0.279. So the fish IS moving; the whole-frame figure is small only
because the frame is mostly still water and blossoms.

REFERENCE, consecutive pairs (16.7 ms), fixed box x370-700 y180-620 around the moor in f013-f018:

| pair | MAD | p50 | frac >0.05 |
|---|---|---|---|
| f013->f014 | 0.1899 | 0.1015 | 0.603 |
| f014->f015 | 0.2235 | 0.1012 | 0.628 |
| f015->f016 | 0.3101 | 0.1930 | 0.663 |
| f016->f017 | 0.1582 | 0.0525 | 0.510 |
| f017->f018 | 0.3136 | 0.3445 | 0.902 |
| mean | 0.2390 | | 0.661 |

THE COMPARISON IS NOT YET VALID, and the reason is structural: the reference is a HANDHELD, MOVING-CAMERA video,
so a region MAD measures the camera as much as the fish - the same box sees the fish in a different place in every
pair. Our camera is fixed. A 0.239 against 0.094 at half the timestep therefore does not mean our fish moves a
fifth as much; it means one of the two numbers is mostly camera.

WHAT THE UNIT NEEDS BEFORE IT CAN PRODUCE A TARGET: either registration (estimate and remove the frame-to-frame
camera transform, then measure the residual) or a per-frame fish mask on the reference side, which runs into the
same problem the fin did - the moor is 154 px in f019-f027 but about 92k px in f017, so any mask has to be built
per frame rather than once.

## Dec 12 16:50 - registration built, both controls pass, and it does NOT rescue the reference comparison

tools/register.py: integer shift search then parabolic sub-pixel refinement, applied to the second frame, then
residual MAD.

CONTROL 1 - CAMERA MOVES, FISH DOES NOT. Our own frame shifted by a known sub-pixel amount, then registered:
| true shift | raw MAD | registered MAD | recovered shift |
|---|---|---|---|
| (+3.50, -2.25) | 0.0230 | 0.0010 | (-3.50, +2.17) |
| (0.00, +4.00) | 0.0214 | 0.0001 | (-0.00, -4.00) |
| (+6.00, +6.00) | 0.0367 | 0.0002 | (-6.00, -6.00) |
A camera-only shift drives to 0.0001-0.0010 and the recovered shift matches the truth to 0.08 px on the
sub-pixel axis. Registration separates a camera move from content.

CONTROL 2 - FISH MOVES, CAMERA DOES NOT. Our own consecutive frames: raw MAD 0.0078 -> registered 0.0078 at a
recovered shift of (+0.05, +0.03). Registration finds no camera motion on a fixed camera and leaves the fish's
motion untouched. Both controls pass.

APPLIED TO THE REFERENCE, IT BARELY HELPS:
| pair | raw MAD | registered MAD | shift (dy,dx) | raw >0.05 | reg >0.05 |
|---|---|---|---|---|---|
| f013->f014 | 0.1899 | 0.2013 | (+15.97, +23.08) | 0.603 | 0.625 |
| f014->f015 | 0.2235 | 0.2234 | (+0.11, -0.05) | 0.628 | 0.627 |
| f015->f016 | 0.3101 | 0.2250 | (+0.26, -175.62) | 0.663 | 0.693 |
| f016->f017 | 0.1582 | 0.1320 | (+5.65, -19.15) | 0.510 | 0.446 |
| f017->f018 | 0.3136 | 0.3135 | (+0.07, -0.47) | 0.902 | 0.902 |

The shifts are erratic and one is -175 px, which is not a camera move - it is the registration failing on a pair
whose content changed too much. And the pairs that register cleanly at ~zero shift (f014->f015, f017->f018) keep
their FULL residual, 0.2234 and 0.3135. So the reference's residual is NOT camera translation: it is
independently moving content - drifting blossoms at different depths across the same region - plus possible
focus and exposure change between frames.

CONCLUSION: the reference's motion figure still cannot be attributed to the fish. Registration was the right
instrument to build and it was worth building (both controls pass, and it will be needed for any future camera
work), but it does not solve this unit. The remaining route is a per-frame fish mask on the reference side, and
the earlier objection stands: the moor is 154 px in f019-f027 and about 92k px in f017, so that is twenty
hand masks with twenty hand-mask errors.

## Dec 12 17:00 - FRESH EYES ON THE BUILD: the blossoms had no yellow centre, and a later line was erasing it

Looking at the whole frame against a reference frame at the same vertical size for the first time in hours, the
largest visible difference was not the fish: the reference's flowers have warm yellow centres and ours did not.

MEASURED, whole frame, threshold R>0.75, G 0.55-0.92, B<0.55, R-B>0.25:
| frame | yellow px | % of frame | mean RGB |
|---|---|---|---|
| REF f012 | 379 | 0.0548% | 0.84 0.59 0.44 |
| REF f015 | 495 | 0.0716% | 0.85 0.62 0.44 |
| REF f017 | 508 | 0.0735% | 0.84 0.62 0.41 |
| OURS before | 1 | 0.0003% | - |
Frame-normalised target on our 412x915 frame: about 277 px.

THE CAUSE WAS A LATER LINE OVERWRITING AN EARLIER ONE. The stamen spokes, the stamen dots and the centre lerp all
write c at r < 0.24, and then `if r < 0.11: c = Color(0.96, 0.82, 0.84, a)` replaced the whole pixel with a pale
pink. Three different lerp strengths (0.45, 0.62, 0.85) therefore rendered IDENTICALLY at 1 yellow px - the same
signature as the fin's buried striations and the moor's buried albedo: a later term erasing the one under test.

FIX: the centre disk carries a yellow colour on the warm variants and stays neutral on the cool one, so the field
keeps its white dominance while the warm blossoms get a centre. Widened from r 0.11 to 0.17:

| build | yellow px | % of frame | mean RGB |
|---|---|---|---|
| before | 1 | 0.0003% | - |
| disk 0.11 | 106 | 0.0281% | 0.90 0.70 0.50 |
| disk 0.17 (kept) | 226 | 0.0600% | 0.87 0.67 0.48 |
| REF (normalised) | 277 | 0.0735% | 0.84 0.62 0.41 |

82 per cent of the reference's coverage, and about 0.03 too pale per channel, which is the next increment rather
than a different fix. Visual check at 3x: the flowers now read as blossoms with a stamen centre instead of pale
pink discs, which is the difference a person sees first at this framing.

ALSO NOTED, NOT ACTED ON: the vertical bright lines at x 30 and x 381 are the tank's side walls. Forcing the
glass layer to zero (FT_NOGLASS) left them bit-identical, so they are the tank geometry, not a post-layer seam.

## Dec 12 17:10 - are the blossoms undersized? NO: 0.29 against 0.27 of the fish's length

Ordered question: measure the on-screen diameter of a single blossom in both, in PIXELS. And the wrong comment in
the baker had to go - it claimed the reference has "NO yellow core at all on ten of twelve" blossoms, which the
whole-frame count and the 1:1 picture both contradict. It has been replaced with what the measurement says.

BLOSSOM SIZE, measured three ways. The yellow centres are now discrete blobs on both sides, so they give both a
count and a spacing:

| frame | frame px | yellow centres | centre area (median) | centre diam | centre spacing | moor length | SPACING / MOOR LENGTH |
|---|---|---|---|---|---|---|---|
| OURS | 412x915 | 14 | 11.5 px | 3.8 px | 48.0 px (11.7% of width) | 167 px | 0.29 |
| REF f017 | 960x720 | 9 | 42.0 px | 7.3 px | 125.2 px (13.0% of width) | 470 px | 0.27 |
| REF f015 | 960x720 | 16 | 12.0 px | 3.9 px | 6.7 px | 387 px | 0.02 (merged cluster, not usable) |

The scale-invariant number is the one that answers the question: blossom spacing relative to the fish's own
length is 0.29 for us and 0.27 for the reference, within 7 per cent. THE BLOSSOMS ARE THE RIGHT SIZE.

WHY THEY LOOKED SMALL IN THE SIDE-BY-SIDE: that sheet scaled the reference's 960x720 frame up to 915 height, a
1.27x magnification of everything in it, and the reference is 4:3 landscape against our 0.45:1 portrait, so its
fish fills far more of the frame vertically. The impression was an artefact of my own comparison sheet, which is
the third time tonight a measurement looked wrong because of how it was displayed.

## Dec 12 17:20 - next visible difference, looked at with the sheet NORMALISED this time

The previous sheet's false impression came from scaling one side and not the other. This one scales the reference
so its moor is the SAME PIXEL LENGTH as ours (470 -> 167 px, factor 0.355), so both sides are at one scale.
/downloads/NORM_moor_matched.png.

WHAT I SEE at matched scale, in order of how much it stands out:
1. OUR BLOSSOMS ARE SOFT; the reference's are CRISP with visible petal notches. Ours read as pink clouds, the
   reference's as individual flowers with edges.
2. OURS ARE PINK-DOMINANT; the reference's are WHITE-dominant with a pink blush near the base and the yellow
   centre. (The white-dominance work of Dec 12 13:26 was aimed at exactly this and has not held.)
3. OUR FIELD IS DENSER.

MEASURED, same instrument on both, at matched moor scale (reference downscaled 0.355):
| frame | blossom mask | boundary px | median |grad| on boundary | p75 |
|---|---|---|---|---|---|
| OURS | 24152 | 6847 | 0.0184 | 0.0334 |
| REF f017 at matched scale | 3782 | 1497 | 0.0212 | 0.0392 |
| REF f017 native (for reference) | 33489 | 6092 | 0.0094 | 0.0192 |

So at the scale a person actually sees, our edges are 13 per cent SOFTER than the reference's (0.0184 against
0.0212), which is the first time the sharpness comparison has been made at a matched scale - the earlier
"sharpness settled, ours at the top of the reference's range" figure compared the two at their NATIVE sizes,
which is 2.8x apart.

CAVEAT ON THE COVERAGE NUMBER, stated because it is exactly the kind of thing that has bitten this lane all
night: the mask is (L>0.80 and R-B > -0.02), and our blossoms are pinker and brighter than the reference's, so
the same threshold can select a different fraction of each. 24152 against 3782 px is a 6.4x difference that I do
NOT yet believe; it needs a mask validated on both sides (a control: a region known to be blossom in each) before
any density conclusion is drawn from it.

## Dec 12 17:30 - petal lobes: the shape existed in the baker and was not surviving to the screen

Main's read of the matched-scale sheet: our blossoms are smooth radial blobs with no lobe boundary, the
reference's are individual flowers with visible petals and notches. That is a MISSING SHAPE, not a softness.

MASK CONTROL FIRST, as ordered. A region certainly blossom = the top 2 per cent brightest pixels of the frame;
what fraction the mask threshold (L>0.80 and R-B > -0.02) selects from it:
| frame | known-blossom px | threshold selects |
|---|---|---|
| OURS native | 7540 | 72.7% |
| REF f017 native | 13856 | 54.3% |
| REF f017 at matched scale | 1740 | 54.6% |
| REF f012 native | 13841 | 41.4% |
So the threshold is NOT comparable across the two renderings: it takes 73 per cent of a certain-blossom region in
ours and 54 per cent in the reference's. The 24152-against-3782 coverage figure was indeed a statement about the
threshold and no density conclusion is drawn from it.

LOBE MEASUREMENT. For each blossom centre, the angular luminance profile at 0.55-0.95 of the blossom radius, then
the amplitude of its 5-fold harmonic (petals) against its 3-fold (non-petal structure). A five-petalled flower
puts its energy in the 5-fold; an isotropic disc splits it evenly.
| build | 5-fold | 3-fold | 5/3 |
|---|---|---|---|
| OURS, seam contrast 0.40 | 0.0110 | 0.0122 | 0.90 |
| OURS, seam 0.78 | 0.0181 | 0.0136 | 1.33 |
| OURS, seam 0.78, colour cooled | 0.0132 | 0.0118 | 1.12 |
| REF f017 at matched scale | 0.0261 | 0.0271 | 0.96 |

Ours at 0.90 on the 5/3 ratio is what an isotropic disc looks like: the petal symmetry is not in the picture even
though the outline code builds five petals. Raising the seam contrast took the 5-fold amplitude from 0.0110 to
0.0181, 69 per cent of the reference's, and the 5/3 ratio to 1.33 - the five-fold now dominates, which is the
signature that was missing.

COOLING THE SEAM COLOUR WAS A NET LOSS AND IS REVERTED: it cut the lobe amplitude from 0.0181 to 0.0132, because
the structure comes from the seam's LUMINANCE, not its hue. The pink seam costs 0.006 on R-G (+0.054 against the
reference's +0.048) and buys 65 per cent more petal structure, so pink stays.

STILL SHORT: 0.0181 against 0.0261 is 69 per cent. The remaining lever is the notch depth in the petal outline
rather than the seam, which is the next increment.

## Dec 12 17:45 - the silhouette: instrument underpowered, scallop deepened, result MIXED and reported as mixed

Main's point from the matched-scale sheet: the lobes are INTERIOR wedges inside a circular perimeter, and at the
size these render the perimeter is what the eye reads first. Measure the radius as a function of angle and its
5-fold harmonic on the SILHOUETTE rather than the interior.

THE INSTRUMENT IS UNDERPOWERED ON BOTH SIDES, and this is the finding to record before any number from it:
isolated blossoms are rare in our field (they cluster), and at matched scale the reference yields 2 to 4 usable
ones. Two isolation settings gave OPPOSITE answers on the same reference frame - 5/3 of 1.61 at a strict
isolation threshold and 0.64 at a looser one - so the silhouette statistic cannot arbitrate anything yet.

WHAT I DID ANYWAY, because the visual point stands independently: the outer cap already had a scallop -
`rc = 0.96 - 0.09*pow(...)` - which on a 12 px blossom is about ONE PIXEL of dip at the petal seam. Deepened to
0.22, about 2.6 px.

RESULT, MIXED:
| build | interior 5-fold | interior 5/3 | outline 5-fold (n=3) | outline 5/3 (n=3) |
|---|---|---|---|---|
| scallop 0.09 | 0.0181 | 1.33 | 0.1681 | 0.90 |
| scallop 0.22 | 0.0152 | 1.08 | 0.1696 | 0.95 |
The interior five-fold FELL 16 per cent and its dominance fell from 1.33 to 1.08; the silhouette harmonic moved
by 0.9 per cent, which is inside the noise of a 3-blossom sample. So the change is not a measured win on either
metric. At 4x the perimeter IS visibly scalloped, and at 1:1 that difference is not something I can claim from
the numbers.

KEPT, with that caveat written down, because Main identified the perimeter as what reads at small size and the
4x crop shows a lobed outline where it was circular. If the next pass wants a number rather than a look, the
instrument needs isolated blossoms - which means either a sparser test mode or a synthetic single blossom, not a
sample of 3 drawn from a cluster.

## Dec 12 17:55 - the single-blossom instrument exists, and it says the scallop is not reaching the silhouette at all

THE INSTRUMENT: FT_DUMPFLOWER=<path> saves the BAKED flower texture, so the silhouette can be measured on ONE
object with an exact boundary (alpha > 0.5) instead of three blossoms drawn from a cluster. tools/silhouette.py
measures radius as a function of angle and its 5-fold harmonic, and does the same on a hand-cropped reference
flower. No clustering, no threshold sensitivity, no sample of three.

| object | size | mean radius | outline 5-fold | 3-fold | 5/3 |
|---|---|---|---|---|---|
| OURS, baked texture | 22780 px | 82.9 px | 0.0166 | 0.0216 | 0.77 |
| REF flower A (f017) | 3422 px | 30.4 px | 0.1527 | 0.1975 | 0.77 |
| REF flower B (f017) | 6012 px | 40.8 px | 0.1080 | 0.1588 | 0.68 |

TWO THINGS IN THAT TABLE, and they point opposite ways:
1. THE 5/3 RATIO MATCHES EXACTLY - 0.77 against 0.77 - so the KIND of lobing is right. This is not a different
   shape, it is the same shape at a tenth of the amplitude.
2. THE AMPLITUDE IS 9x SHORT: 0.0166 against 0.1527. The reference's silhouette varies by 15 per cent of its
   radius around the perimeter; ours varies by 1.7 per cent.

AND THE SECOND NUMBER EXPLAINS WHY THE SCALLOP PARAMETER DID NOTHING MEASURABLE: rc is set to give 0.22 of the
radius at the petal seam, and the silhouette that reaches the alpha channel shows 0.017. A parameter of 0.22
producing a measured 0.017 means the scallop is being FILLED IN downstream - the neighbour composite that paints
the seam so the water cannot show through it as a blue slot is very likely filling exactly the notch the cap
cuts. That is the same shape of defect as every other one tonight: a later term restoring what an earlier term
removed, and the fix is in the composite, not in the cap.

SEAM CONTRAST RAISED TO 1.00, which recovered the interior amplitude the scallop cost: interior 5-fold 0.0152 ->
0.0189, back ABOVE the 0.0181 it had before the scallop, with the 5/3 ratio at 1.32 against 1.33. So the trade
Main identified is now resolved on the interior side, and the silhouette side is blocked on the composite.

## Dec 12 18:00 - WITHDRAWN: the "single blossom" texture is ONE PETAL, and the silhouette numbers from it are invalid

I dumped petal_tex with FT_DUMPFLOWER and measured its alpha silhouette, then reported an outline 5-fold of 0.0166
against the reference's 0.1527 and said "the 5/3 ratio matches exactly, so the KIND of lobing is right". THEN I
LOOKED AT THE DUMPED IMAGE. It is a single almond-shaped PETAL on a transparent background - 241 x 127 px in a
256 x 256 canvas, aspect 1.9:1. The variable is called petal_tex because it is a petal. The flower is composited
from many petals at render time; there is no baked flower to measure.

So every number in that table describing "OURS" is a measurement of a petal's outline, and:
- the outline 5-fold of 0.0166 is what a single petal measures, which is near zero because a petal has no
  five-fold symmetry by construction;
- the 5/3 ratio "match" at 0.77 was a coincidence between a petal's proportions and a flower's;
- the "9x under-lobed" conclusion is WITHDRAWN in full.

THE FRAME-BASED MEASUREMENTS ARE UNAFFECTED and remain valid, because they measure rendered blossoms: interior
five-fold 0.0189 with the seam at 1.00, 5/3 1.32, and the scallop at 0.22.

WHAT THE SINGLE-BLOSSOM INSTRUMENT HAS TO BE: a debug mode that draws ONE blossom at a known size on a flat
background - not a texture dump. That is a render path in main.gd, not a measurement of an asset, and it is the
only way to get the unambiguous boundary the instrument was built for.

THE LESSON, and it is the sharpest of the night: I trusted a variable's name to tell me what it contained, and a
variable called petal_tex held a petal. The check that caught it took one look at the dumped image, and I should
have looked before reporting any number derived from it.

## Dec 12 18:05 - the reference crops get the same look: one is contaminated, the target is 0.108 not 0.1527

Main's instruction: check the hand-cropped reference flower before trusting its 0.1527. Looked at both crops at 3x
(/downloads/REF_flower_crops_3x.png):

- CROP A (x30-130 y80-180, the one that measured 0.1527): a white flower with lobes, BUT the crop also contains a
  neighbouring petal at the top right and another flower along the bottom edge. Its silhouette is a measurement of
  a CLUSTER, not a blossom, and 0.1527 is contaminated upward by the neighbours.
- CROP B (x150-250 y40-140, which measured 0.1080): one clean five-petalled blossom with the yellow-orange stamen
  centre, fully inside the crop, no neighbour touching it. Its 5-fold 0.1080 and 5/3 0.68 are the usable numbers.

SO THE REFERENCE'S SILHOUETTE TARGET IS ABOUT 0.108, from one clean blossom, not 0.1527 from a cluster. n=1 is
still thin and the honest label is "one measured blossom", not "the reference's value".

OUR SIDE STILL HAS NO VALID SILHOUETTE NUMBER, because the only thing measured so far was a petal. The instrument
that fixes it is a RENDER-PATH debug mode: one blossom drawn at a known size on a flat background, so the boundary
is the alpha edge of a single object and there is nothing to isolate.

## Dec 12 18:15 - the solo-blossom RENDER gate works; the blossom comes out edge-on, so the silhouette number is still not obtained

FT_SOLOBLOSSOM=1 suppresses the whole field and keeps exactly one blossom, centred and motionless at its field
size (the log confirms n=1 and r 0.145 to 0.197). The frame shows the two fish, no field, and one small pink
ellipse at about x172 y405 - the blossom, rendered nearly EDGE-ON, which is why the brightness mask
(L>0.80 and R-B > -0.02) found only the pale fish and the measurement came back as the fish's silhouette
(4773 px, bbox x57-156 y452-557) rather than a blossom's.

So the gate is right and the placement is not: the solo blossom needs to be forced to FACE THE CAMERA before its
outline means anything. Zeroing rot and the t0/t1 sway did not do it, so the facing comes from another term.

NEXT, precisely: find what orients the blossom quad, force it to face the camera in the solo path, re-render, and
measure. The instrument is one edit away; the measurement is still NOT MADE and no silhouette conclusion is drawn.

## Dec 12 18:25 - the solo blossom does not appear where it was put; the ASSERTION caught the fish twice

Added FT_SOLOBLOSSOM: field suppressed, one blossom kept, motionless. Then set its t0 to -PI/2 to pitch it from
horizontal (edge-on) to facing the camera. THREE attempts, three failures, all caught by the assertion rather than
by a number:

1. blossom at world (0,0): the detected region was the PALE FISH, 4773 px at x57-156 y452-557.
2. blossom moved to (-0.45, 0.62): still only the fish in the mask; the blossom was visible in the full frame as a
   small pink ellipse at x172 y405, below the L>0.72 threshold, and edge-on.
3. after t0 = -PI/2 and a warm-relative mask in a box around the placement: the detected "blossom" was 995 px with
   a radius varying 6.5 to 34.5 px, and the crop shows it is the PALE FISH'S HEAD at the bottom left. Not a
   blossom.

tools/silhouette.py now carries assert_placement(centroid, area, expected_centroid, expected_radius): it refuses
unless the detected region is within 12 px of the placement and its area is within 45 per cent of what that
radius implies. Both of the above were rejected by it, which is the rule Main asked for - an instrument that
asserts its own preconditions cannot silently measure the wrong object.

NEXT, precisely: place the solo blossom using the SAME screen-fraction coordinates the field uses (fx, fy in the
cluster data, converted by px0 = fx*hw*pzc) rather than guessed world units, and read the placement back from the
render log so the assertion has a real expected centroid. The measurement is still NOT MADE.

## Dec 12 18:55 - THE SOLO BLOSSOM FINALLY MEASURED, AND THE NUMBER IS ABOUT A THIRD OF THE REFERENCE'S

TWO BUGS, both found by looking rather than by reading:
1. The -PI/2 pitch made the petal INVISIBLE BY CONSTRUCTION. The petal fade is
   alpha = a0 * smoothstep(0.32, 0.58, nz), nz the z component of the quad normal, and rotation about X by
   theta sends (0,0,1) to (0, -sin theta, cos theta), so nz = |cos theta|. At t0 = +-PI/2, nz = 0, alpha = 0.
   t0 = 0 is the facing angle. Three runs found only the fish because the blossom was not drawn at all.
2. blossoms[0] WAS A PETAL, NOT A FLOWER. The field builds both and index 0 was a petal-type member: the
   render showed a tall soft 16 x 30 px ellipse with no lobes. The gate now searches for the first member with
   petal == false. This is the FT_DUMPFLOWER mistake repeating one layer up, and the render is what caught it.

PLACEMENT now goes through the field's own conversion (px0 = fx*hw*pzc with ox = 0), fx = -0.30, fy = 0.72, and
the renderer prints its own unproject: SOLOEXPECT screen=(189.0, 167.9) viewport=(540,1199) radius_px=29.3,
which is (144.2, 128.1) r 22.4 px in the 412x915 frame. The assertion then accepted a blob whose centroid sat
1 px from that, at five thresholds.

THE ASSERTION REJECTED TWO MORE WRONG OBJECTS before accepting the right one: the pale fish's head, and the
water surface's bright highlight line (938 px at (135,76), 52 px away). A "largest blob" rule picks the surface
highlight; a nearest-to-placement rule plus the distance test picks the blossom. That is the difference the
assertion makes.

OUR SILHOUETTE, 5-fold amplitude of the radial boundary, four accepted mask definitions:
  L>0.72  0.0382 (1070 px, r 9.8-23.8 mean 17.4)
  L>0.73  0.0266 (1014 px)
  L>0.74  0.0275 (970 px, r 8.6-23.2 mean 16.6)
  L>0.75  0.0223 (928 px)
  L>0.76  0.1071 - EXCLUDED, and it is the tell: at that cut the mask opens a hole at the centre (r min drops
          3.2) and the amplitude triples. That is the flower's centre, not its petals.
REFERENCE, same procedure on the same clean crop (f017 x150-250 y40-140): 5-fold 0.1096, 3-fold 0.1175,
5/3 0.93 - reproducing the recorded 0.1080 to within 0.002, so the instrument agrees with itself across the
reference.

SO THE SCALLOP DOES NOT LAND NEAR 0.108. Ours is 0.022 to 0.038 against the reference's 0.110, about a third,
and the earlier "0.22, in, unverified" figure is NOT supported by this instrument on this object. Reported as a
range rather than a point because the mask cut moves it 1.7x on our side; a single number would be a threshold
choice wearing a measurement's clothes.

WHY, AND IT IS VISIBLE: our flower is a pale disc with four saturated magenta wedges INSIDE it and a nearly
round outline. The petals are interior colour, not edge features, so the boundary the metric follows is round.
The reference's blossom is a soft white flower whose structure reaches its own outline, with a yellow centre.
Comparison sheet: /downloads/SILHOUETTE_ours_vs_ref_1to1.png, both sides cut at 2.7 x their own measured mean
radius and shown NEAREST at 420 px, so neither side is scaled against the other.

NEXT if the scallop is wanted: the petal mask must reach the quad's edge so the ALPHA boundary is lobed, and the
wedges need to lose their saturation and gain tonal grading. That is a texture change, not a shader constant.

## Dec 12 18:57 - seam desaturated and tonally graded as ordered; the instrument then says the warmth belongs in the BODY

TWO CHANGES, both on the seam term in _make_flower:
1. Seam colour (0.94, 0.60, 0.80) -> (0.82, 0.66, 0.76): saturation 0.36 -> 0.20 with LUMINANCE HELD, 0.724 ->
   0.719. Held deliberately, because the earlier cooling attempt cut the lobe amplitude 0.0181 -> 0.0132 and
   proved the structure lives in the value drop rather than the hue.
2. The lerp was clamped at shadow/0.40 while the shadow term reaches 0.62, so every seam core saturated the
   clamp and painted a FLAT patch. Divided by the term's own maximum, so the seam now has a gradient.

MEASURED, same solo frame, same instrument, 40x40 box on the blossom, flower pixels = lum > 0.62:
  wedge pixels (R-G > 0.06)   385 of 1936 = 20%  ->  28 of 1936 = 1%
  wedge R-G                   +0.120            ->  +0.064
  wedge saturation            0.249              ->  0.133
  whole-flower saturation     0.208              ->  0.193
  wedge RGB                   (0.764,0.644,0.856) -> (0.795,0.731,0.843)
The saturated wedge population is essentially gone, which is the ordered change and it is visible in
PETALS_desat_before_after.png.

COST, REPORTED RATHER THAN HIDDEN: the silhouette range fell with it.
  5-fold at L>0.72/0.73/0.74/0.75:  0.0382 0.0266 0.0275 0.0223  ->  0.0320 0.0220 0.0248 0.0192
That is about a 15 per cent loss, and it is the predicted trade: the lobes were partly carried by the seam's
chroma. Against the reference's 0.110 the range moves from "about a third" to "about a quarter".

AND THE INSTRUMENT NOW POINTS SOMEWHERE ELSE. The reference's own flower, same rule, clean crop f017:
  flower saturation 0.157 (tight box 0.162)
  warm pixels 44% of the flower in the loose crop, 91% in the tight 60x60 box, at R-G +0.115 to +0.128,
  saturation 0.153 to 0.165, RGB (0.937, 0.822, 0.908)
OURS, after the change: warm pixels 1%, R-G +0.064, RGB (0.795, 0.731, 0.843), body R-G +0.007.
So the reference is warm ACROSS ITS BODY at a MODERATE saturation, and ours is cool across its body with the
warmth confined to a few pixels. The original defect was not that our flower had chroma - it is that the chroma
was CONCENTRATED into narrow saturated wedges against a cool body, which is a contrast pattern rather than a
hue. Removing the wedges fixed the logo read and left the body's cool cast untouched.

SO THE REMAINING ERROR IS THE PETAL BODY'S HUE, NOT THE SEAM. Making that change means warming the texture
toward R-G +0.23 unrendered to reach the reference's +0.115 through the water blend, and that touches the
field-level aggregate warmth which was settled at +11.0 against the reference's +12.5 by a different
instrument. Two instruments on one axis is a decision, not a tweak, so it is reported rather than made.

## Dec 12 18:59 - body warmth and mask-to-edge as one unit, and the FIELD GUARD TURNED OUT TO BE BROKEN

Both ordered changes in _make_flower, measured together because they trade in opposite directions:
  body warmth: green at the petal rim 0.915 -> 0.795 (one step, response measured not predicted)
  scallop:     0.22 -> 0.34 of the radius, so the alpha boundary carries the lobes the chroma used to carry

PER-FLOWER, solo frame, same 40x40 box, flower px = lum > 0.62:
  green 0.915 (d56bfe9) | warm 1%  | warm R-G +0.064 | whole-flower R-G -0.001
  green 0.795           | warm 49% | warm R-G +0.090 | whole-flower R-G +0.037
  green 0.884           | warm 6%  | warm R-G +0.068 | whole-flower R-G +0.007
REFERENCE f017: warm 44% (loose crop) to 91% (tight box), warm R-G +0.115, flower saturation 0.157.
So 0.795 is the point that lands inside the reference's warm-area range, and it is the one kept.

SILHOUETTE, 5-fold at L>0.72/0.73/0.74/0.75:
  before this unit  0.0320 0.0220 0.0248 0.0192
  after  (0.795)    0.0463 0.0558 (two cuts failed the area assertion)  -> about half the reference's 0.110,
  against about a quarter before. The scallop deepening recovered more than the desaturation cost.
  after  (0.884)    0.0324 0.0301 0.0268 0.0341 - lower again, consistent with less warmth in the body.

THE FIELD GUARD IS BROKEN AND THAT IS THE FINDING OF THIS UNIT. The guard was: field bright-pixel R-G must
move from +11.4 toward the reference's +12.5 without passing it. Measured:
  green 0.915  field R-G +11.4 | bright px 27258
  green 0.795  field R-G +15.6 | bright px 11116
  green 0.884  field R-G +15.4 | bright px 22708
Two points 0.089 apart in green differ by 0.2 levels, while 0.031 of green accounts for +4.0. The population
moved by a factor of two and a half across the three runs, because lowering green pushes pixels below the
lum > 0.85 cut. THE GUARD'S MEMBERSHIP DEPENDS ON THE CHANGE IT IS GUARDING, so it cannot adjudicate it. A
luminance-threshold aggregate is invalid as a guard for a change that moves luminance across that threshold;
it needs a FIXED mask (blossom pixels, or a region mask that does not depend on the value under test).
Until that instrument exists, the field overshoot at +15.6 is REPORTED AS UNVERIFIED, not as cleared.

## Dec 12 19:02 - blue down to 0.910, and the FIXED-MASK measurement corrects my own reference figure

THE MEASUREMENT DEFECT FIRST, because it invalidates the pass condition I was given. Every flower number in the
last three units was taken on a LUMINANCE-SELECTED population (flower px = lum > 0.62), and lowering blue lowers
luminance, so THE SELECTED SET MOVES WITH THE CHANGE BEING MEASURED - the same defect I had just demonstrated in
the field guard, sitting unnoticed inside my own per-flower instrument. Recomputed on a FIXED GEOMETRIC MASK (a
disc of 0.72 x the blossom radius, no luminance selection at all):

  ours, green 0.795 blue 0.955 (Z8)   RGB (0.779 0.737 0.910) | R-G +0.043 | R-B -0.130
  ours, green 0.795 blue 0.910 (Z9)   RGB (0.779 0.688 0.882) | R-G +0.091 | R-B -0.103
  REFERENCE f017, same construction    RGB (0.946 0.863 0.975) | R-G +0.083 | R-B -0.029

SO: R-G NOW MATCHES (+0.091 against +0.083, 0.008 warm) and R-B is 0.074 too blue, down from 0.130.
AND MY "+0.029" REFERENCE FIGURE WAS WRONG: on a fixed mask the reference sits at R-B -0.029, not +0.029. The
sign came from a threshold-selected population. The pass condition handed to me was built on my own bad number.

TRANSFER, measured on two points of the same axis: blue 0.955 -> 0.910 moved rendered R-B by +0.027, i.e. about
0.6 : 1. Closing the remaining 0.074 needs blue near 0.79. NOT DONE, because the fixed mask also shows a value
gap that blue cannot fix: our flower is (0.779 0.688 0.882) against the reference's (0.946 0.863 0.975), about
0.15 darker on every channel. Lowering blue dims it further (blue carries 0.114 of the luminance), so blue and
value have to move TOGETHER - blue down, overall value up - and doing only one of them trades one error for the
other. That is a two-parameter change and it gets its own unit.

SILHOUETTE through this unit, 5-fold: 0.0463/0.0558 (green 0.795, blue 0.955) -> 0.0564/0.0601 (blue 0.910),
against the reference's 0.110. About half, holding.
FIELD scene guard: bright px 22708 -> 10478, R-B -2.1 -> -2.9, R-G +15.4 -> +14.3. The population halved again,
so the field numbers stay unverifiable for the same structural reason.

## Dec 12 19:05 - THE SOLO BLOSSOM WAS CARRYING THE FAR TINT, AND THAT INVALIDATED EVERY COLOUR STEP THIS SESSION

THE INSTRUMENT WAS COMPARING TWO DIFFERENT OBJECTS. albedo_color and alpha on a blossom material are set ONCE in
the build loop from the blossom's depth: Color(lerpf(0.86,1.0,near), lerpf(0.88,1.0,near), 1.0,
lerpf(0.72,0.97,near)). The solo blossom's own cluster sits at z about -21, outside the near range, so near = 0
and it rendered with albedo (0.86, 0.88, 1.0) at alpha 0.72 - THE FAR TINT, by design. Texture (1.0, 0.795,
0.910) x that albedo, at that alpha over water, reproduces the measured (0.779, 0.688, 0.882) exactly. So the
"0.15 too dark on every channel" gap against the reference was the far tint, not the flower, and the blue and
green corrections that followed it were tuned against a dimmed copy.

Moving z in the solo gate changed NOTHING (the colour stayed bit-identical), which proved the material carries
the tint rather than the position. Forcing the NEAR values directly - albedo (1,1,1), alpha 0.97 - is the only
comparison that is like with like, and it inverted the conclusion:

  near material, texture green 0.795 blue 0.910   (0.914 0.748 0.868) | R-G +0.166 | R-B +0.046  TOO WARM
  near material, texture green 0.935 blue 1.000   (0.914 0.851 0.934) | R-G +0.063 | R-B -0.020
  REFERENCE f017, fixed disc                       (0.946 0.863 0.975) | R-G +0.083 | R-B -0.029

SO THE FLOWER WAS TOO WARM, NOT TOO DARK AND NOT TOO BLUE, and the retarget - green back up to 0.935 and blue to
1.0, a two-point solve through the measured 0.6 : 1 transfer - lands within 0.020 on R-G, 0.009 on R-B and
0.032-0.043 on every channel value. The prediction was R-B -0.029 and it came out -0.020.

WHAT THIS COSTS THE RECORD: the green step to 0.795, the blue step to 0.910 and the "one lift, uneven" that was
ordered on top of them were all measured on a far-tinted copy of the object. The lesson is the night's, again:
THE INSTRUMENT'S OBJECT MUST BE THE SAME OBJECT. A material property set from depth silently made the thing
being measured a different thing from the thing being compared.

## Dec 12 19:09 - NEXT UNIT, with its preconditions written down before it starts

ORDERED, in this order, and nothing else in the blossom lane until they are done:

1. LOBE COUNT. The metric is valid (synthetics peak at 4f/5f/6f, circle control under 0.008) and our flower
   peaks at 4f at every mask cut with 5f at 0.0027-0.0204. A five-lobe flower at this scallop depth would read
   about 0.125 at 5f against the reference's 0.110, i.e. on it rather than half of it. Two halves, both needed:
   the solo gate must select a FIVE-lobe variant so the metric measures the object it is named for, and the
   field weighting moves heavily toward five (currently 55 per cent of blossoms are the four-lobe variant 1,
   with five-lobe variants 0 and 3 together only 25 per cent), keeping six and four as minority variants.
   Confirm the reference's petal count from the source before setting the weighting - do not infer it from
   the word cherry.

2. THE MASK THRESHOLD IS A FREE PARAMETER AND IT SWINGS THE ANSWER 60 PER CENT: 4f runs 0.1197 at L>0.72 to
   0.1913 at L>0.75. Pin it on a principle - half-max between the petal's plateau luminance and the
   background's, computed per image - and report the value at that cut plus or minus one step, so the answer
   is a range with a stated width rather than a cut chosen because it flatters.

3. THE VALIDATION WAS IN THE RENDER DOMAIN AND THE REFERENCE IS A PHOTOGRAPH. Before 0.125 against 0.110 closes
   anything, run the metric on a case whose photo-domain answer is known - a synthetic passed through the same
   compression and grain as the reference, or a five-petal flower photographed at known scale. If it shifts,
   0.110 needs a correction factor and the gap is not what it appears.

4. COLOUR STAYS FROZEN until term 2 is out. Forcing the near albedo fixed term 1 only; line 1381 still lerps
   each blossom's albedo toward the water colour every frame by its own coverage, so the solo gate must pin
   coverage at 1.0 and report it before any further blossom colour figure enters the record. Term 4 (the petal
   alpha fade by apparent width) makes silhouette extent a function of viewing angle, so silhouette is reported
   as a curve over orientation or with the gate pinned face-on and said to be pinned.

## Dec 12 19:18 - FLEET RULE ON EVERY MEASUREMENT (applies from here forward, not retrofitted)

From a defect in another lane: a function that deletes repeated words was justified with a measurement on
material that contained no repeated words, so the number was guaranteed clean and was quoted as proof. Same
shape as this lane's day - a mask whose membership moved with the value under test, a four-lobe object measured
with a five-fold metric, a solo blossom carrying the far tint.

TWO RULES ON EVERY NUMBER THIS LANE REPORTS:
1. NAME THE MATERIAL. Source, capture geometry, viewport, clip or frame set, and a hash of it. A number that
   cannot be traced to the material that produced it is not a measurement and does not enter the record.
   This lane's standing material for blossom work: the reference video at /downloads/video-c0960ac6.mp4,
   960x720 at 59.94 fps, frame f017 and the clean crop x150-250 y40-140; our side rendered headless at
   412x915 from the 540x960 design viewport, FT_SEED=7 FT_WARP=903, frame t=15.10 s, sha256 of the PNG quoted
   with the number.
2. STATE WHAT THE MATERIAL CONTAINS THAT COULD MAKE THE METRIC FAIL, and refuse to report if it contains none.
   If the metric cannot see the failure it exists to catch, say so and do not send the number. A refusal is
   better than a clean-looking empty result.

## Dec 12 19:03 - PHOTO-DOMAIN TEST RUN FIRST, AND IT FAILS. THE LOBE FIX IS PREMATURE; THE METRIC IS THE UNIT.

MATERIAL, per the fleet rule. Reference: /downloads/video-c0960ac6.mp4 (sha256 f9afa6daa749bd5d...), frame
f017 extracted to /tmp/ref/f_017.png (sha256 aacacb4b0f6c9c58...), 960x720, one frame of a 59.94 fps clip.
Instruments: tools/photo_lobes.py (automatic candidate detection) and tools/photo_lobes_hand.py (hand-verified
selection). WHAT IN THIS MATERIAL COULD MAKE THE METRIC FAIL, stated before the result: the blossoms are five
SEPARATE petals joined at a small centre, so their outer boundary may not be a closed lobed curve at all; petals
are semi-transparent, so a luminance threshold can cut them into pieces; the seams between petals are darker
than the petals but not background; the frame is compressed with visible grain; the pale fish and the glass
carry bright spots that are not blossoms; and blossoms at the frame edge are clipped, which manufactures a
huge 2-fold. All five of those turned out to matter.

AUTOMATIC DETECTION, half-max cut derived per frame (background median 0.680, bright p99.5 0.973, cut 0.827):
15 candidates, 14 "isolated". Peaks scattered across 2f, 3f, 4f and 5f with no agreement, and the largest 2f
values (0.561, 0.908) come from edge-clipped shapes. Drawn on the frame and LOOKED AT: at least two candidates
are not blossoms at all - the pale fish's eye and a bright spot on its body - the cleanest blossom in the frame
was MISSED entirely, and several are cut by the frame edge.

HAND-VERIFIED SELECTION, five blossoms fully inside the frame, not overlapping another, five petals visible,
threshold derived per blossom from its own plateau and its own surrounding water:
  blossom            cut     r   cov |     2f     3f     4f     5f     6f | peak
  top-centre large 0.783  16.1   37% |  0.395  0.493  0.621  0.147  0.328 | 4f
  left-middle      0.694  19.9   60% |  0.444  0.457  0.118  0.065  0.183 | 3f
  left-lower       0.802   6.1   92% |  0.157  0.433  0.296  0.078  0.076 | 3f
  bottom-left      0.681   4.7   15% |  1.713  1.388  0.992  0.574  0.189 | 2f
  bottom-centre                            no blob at the derived cut
  five-lobe agreement: 0 of 4

THE DIAGNOSIS IS IN THE COVERAGE COLUMN. A radial-boundary metric needs a CLOSED silhouette; coverage of 15 to
92 per cent means the threshold mask breaks the blossom into pieces and most rays never find a boundary at all,
so the radius collapses toward zero and the normalised amplitudes blow up past 1.0, which no shape can produce.
OUR render passes because it has a solid alpha disc with lobes cut into its edge - a closed lobed curve. THE
REFERENCE BLOSSOM DOES NOT HAVE THAT PROPERTY. Its boundary is five separate petal tips over water, with darker
seams between them that are not background.

CONSEQUENCE, and it is the decision rule you set: the photo fails, so the lobe fix is premature and the metric
is the unit. The lobe fix would be tuning the renderer to satisfy a metric that cannot see the thing it is
supposed to see. AND IT PUTS THE 0.110 TARGET IN QUESTION TOO: that figure came from a threshold-selected mask on
this same photograph, where the boundary is not well defined, so it inherits the same weakness.

WHAT THE PHOTO DOES SETTLE, and it settles it by looking: THE REFERENCE'S BLOSSOMS HAVE FIVE PETALS. At 2x the
top-centre blossom and the left-middle one each show five rounded petals around a warm centre, plainly. That
answers the premise question - the field weighting toward five is right - but it is a statement about the
reference, not yet a measurement our metric can compare against.

NEXT UNIT IS THE METRIC, not the fix: define a shape statistic that works on an object whose boundary is five
separate tips rather than a closed curve - a petal-count from angular peaks in the inner region, or a fit of
five radial lobes to the bright mass rather than a walk to the first dark pixel - validate it on the same
synthetics AND on this photograph, and only then compare.

## Dec 12 19:05 - petal count is FIVE, by count not by example; and the water-derived cut fixes coverage

PETAL COUNT, every blossom in f017 that is fully inside the frame and has resolvable petals, at 3x and on a
contact sheet of all 17 candidates (REF_blossom_contact_sheet.png, REF_topleft_3x.png, REF_bottom_3x.png):
  candidate 1  at 1x (202,100) 120x106  FIVE petals, yellow centre with stamens - unambiguous
  candidate 10 at 1x ( 53,494)  86x87   FIVE
  candidate 13 at 1x (228,688)  52x83   FIVE (clipped at the frame edge)
  candidate  8 at 1x ( 19,390)  58x76   FIVE (clipped)
  candidate  3 at 1x ( 49,207) 160x120  FIVE on the visible blossom (frame carries two, one clipped)
  candidate  6 at 1x (247,293)  51x52   FIVE
  Not countable: 0, 2, 4, 5, 7, 9, 14, 15 (oblique, edge-on, out of focus or merged), 12 (21x29 fragment),
  16 (the specular highlight - not a blossom at all), 11 (clipped with merged petals).
SIX of six countable blossoms are five-petal. NO four-petal blossom appears anywhere in the frame. So five is
a count and the gate is five.

GROUND TRUTH FOR ACCEPTANCE, established by looking, drawn side by side in REF_ground_truth_3cases.png:
  TRUE POSITIVE   the clean blossom at 1x (202,100) r 53
  FALSE POSITIVE  the specular highlight at 1x (676,649) r 22 - a smooth radial glow, no petal tips, no centre
  FALSE POSITIVE  the pale fish's body at 1x (295,280) - a smooth pale surface
  DECLINE         any fragment touching the frame edge, rather than manufacturing a harmonic from it

THE PRINCIPLED CUT IS WATER-DERIVED, and it is derived rather than chosen: "what is not water" is the frame's
own water median plus a multiple of the water's own 20-80 percentile spread (median 0.680, spread 0.004). At any
multiple from 0.5 to 2.0 the boundary walk's coverage goes from 15-92 per cent to 100 PER CENT on every case,
which is the defect that killed the first attempt. The answer is stable across that whole range, which is what
"derived" has to mean: the result does not depend on where inside the range you sit.

  case            5f amplitude at cut = median + 0.5/1.0/1.5/2.0 x spread
  highlight       0.000 / 0.000 / 0.000 / 0.000   PERFECT REJECTION at every harmonic
  fish body       0.010 / 0.007 / 0.008 / 0.010   low at 5f, and 2f only 0.07-0.09
  blossom 2       0.122 / 0.120 / 0.124 / 0.124   PEAK AT 5f - correct
  blossom 3       0.114 / 0.131 / 0.133 / 0.129   but 3f is higher, 0.144-0.155 - wrong peak
  clean blossom   0.236 / 0.191 / 0.191 / 0.190   but 2f is 0.43-0.51 and dominates - wrong peak

WHY THE CLEAN BLOSSOM'S 2f DOMINATES, and it is a real confound rather than a threshold problem: it sits directly
against the pale fish's bright fin. Rays walking right leave the blossom and continue along the fin, so the
radius is large on that side and small elsewhere - a 2-fold, from the neighbour, not from the blossom. THE
"CLEANEST" BLOSSOM IN THE FRAME IS NOT ISOLATED. The boundary metric therefore needs an isolation condition
before it can be applied to a photograph at all: it is valid only where the object's own edge is the first dark
thing in every direction.

WHAT IS ESTABLISHED AND WHAT IS NOT: the water-derived cut is right and fixes coverage; the highlight is rejected
outright, which the old metric could not do; five petals is a count. NOT YET established: a petal count that is
correct on every blossom. 1 of 3 blossoms peaks at 5f, one has 5f as second-strongest, and the third is
confounded by a neighbour. The lobe fit in tools/lobe_fit.py (angular harmonics of the bright MASS rather than
of the boundary) was tried first and FAILED the acceptance test - it read the clean blossom as 4 lobes and the
fish body as 2 - so it is kept in the repo as a failed attempt, not as the instrument.

## Dec 12 19:08 - the petal counter passes its acceptance table, stably, at every cut multiple

CORRECTIONS TO THE LAST ENTRY, both from Main reading the images:
1. (247,293) 51x52 IS NOT A BLOSSOM. At 5x it is a pale curved fragment with no petals and no centre - a petal
   seen edge-on or a piece of a blossom behind the fish. Removed from the count. The count is therefore FIVE
   countable blossoms, all five-petal: (202,100), (53,494), (228,688), (19,390), (49,207), of which TWO are
   fully inside the frame and three are clipped at the edge. No four-petal blossom anywhere in the frame.
2. tools/lobe_fit.py's failure is recorded as BELOW THE NOISE FLOOR, not as a wrong answer: its amplitudes were
   0.022 on the clean blossom and 0.012 on the fish body, so it never got a signal and never measured five-ness
   or four-ness - it measured its own annulus. That is a different verdict from "it answered wrongly" and it
   decides whether the idea is worth retrying with a better centre estimate. It is.

ISOLATION IS NOW AN ASSERTED PRECONDITION. A first version counted any ray where bright mass resumed beyond the
object's edge, and blossom 2 straddled its threshold - 9 per cent at one cut multiple, 26 per cent at another -
so whether it was scored at all depended on where the cut sat. The free-parameter defect again. A NEIGHBOUR is
not grain: it is bright mass that resumes AND CONTINUES. The criterion is now the LENGTH of the next bright run
relative to the object's own radius, and it separates by a factor of five and identically at every cut multiple
from 0.5 to 2.0:
    the blossom against the pale fish's fin   59 to 63 per cent
    an isolated blossom                       11 to 13 per cent
The rule is a MAJORITY of the perimeter shared, which is a statement about the object rather than a tuned cut.

ACCEPTANCE TABLE, tools/petal_count.py, verdicts at cut multiples 0.5 / 1.0 / 2.0:
  clean blossom (202,100)        DECLINE   DECLINE   DECLINE   STABLE   shared perimeter 59-63%
  blossom 2 (53,494)             SCORED-5  SCORED-5  SCORED-5  STABLE   5f 0.121-0.126, isolated 11-13%
  blossom 3 (107,694)            DECLINE   DECLINE   DECLINE   STABLE   clipped, coverage 77%
  specular highlight (676,649)   DECLINE   DECLINE   DECLINE   STABLE   the glow never ends, 100% shared
  pale fish body (295,280)       REJECT    REJECT    REJECT    STABLE   dominant 2-fold is not a petal count
Every case matches its expected verdict and none moves with the cut. The last one needed a guard: the fish body
passes isolation and carries a dominant 2-fold at 0.09-0.11, above the noise floor, so it would score as a
two-lobed object. A blossom has at least three petals, so a dominant order below three is rejected - a fact
about flowers, not a threshold.

WHAT THE INSTRUMENT CAN AND CANNOT DO, stated plainly: it finds five petals on an isolated blossom, and it
declines the two confounded cases rather than inventing an answer for them. On this frame that leaves it with
ONE scoreable blossom out of five countable ones, because the rest are clipped or sit against the fish. A
metric that scores one blossom and declines four is honest, but it is not yet a metric that can be run over the
whole frame, and the isolation condition is what limits it.

## Dec 12 19:09 - both geometry suggestions tried; one fails outright, the other is self-fulfilling

ACCEPTANCE CONDITION for the geometry work: the clean blossom at (202,100) must SCORE five, and the fish body
and the highlight must still be declined. Neither suggestion reaches it, and the reasons are different.

DISTANCE TRANSFORM PEAK - FAILS, in the direction the hypothesis did not anticipate. The DT measures THICKNESS,
which makes it insensitive to a thin adjacent bright mass, but the pale fish's BODY is the thickest bright object
in the frame. Search box 70 px around each candidate:
  clean blossom  blob centroid (202,100) -> DT peak (271,169) thickness 30.5   MOVED 97.6 px, into the fish
  blossom 2      (53,494)  -> (31,478)  thickness 21.5   moved 27.2 px, and the score drops from 5 lobes to 3
  fish body      (295,280) -> (303,210) thickness 64.4   moved 70.5 px
  highlight      (676,649) -> (672,653) thickness 54.9   moved 5.7 px
So the DT peak is not a blossom centre finder in a scene where a large bright animal shares the frame. It is a
thickness finder, and the fish is thicker than a flower.

CENTRE SEARCH MAXIMISING THE FIVE-FOLD AMPLITUDE - WORKS ON THE TRUE POSITIVE AND IS SELF-FULFILLING, which
disqualifies it as a selection rule. Searching +-16 px in 4 px steps for the centre that maximises 5f:
  clean blossom  5f 0.206 at the blob centroid -> 0.401 at (214,104), moved 12.6 px   (2f 0.451)
  blossom 2      5f 0.121 -> 0.283 at (61,502)                                        (2f 0.612)
  fish body      5f 0.022 -> 0.201 at (279,292), 2f falls to 0.172 - THE SEARCH MANUFACTURES A FIVE-FOLD
                 STRUCTURE ON A FISH'S BODY, at an amplitude comparable to a real blossom's 0.283
  highlight      5f 0.020 - nothing to find, correctly
Moving the centre 12.6 px doubled the clean blossom's five-fold amplitude, which confirms the centre estimate
was a real part of the problem. But maximising a statistic over a free parameter will always find that
statistic: the fish body reaches 0.201 because something is five-fold-ish at some centre in any textured blob.
A centre chosen to maximise the answer cannot validate the answer.

WHAT THIS LEAVES: the instrument scores five petals on one isolated blossom and declines the confounded cases,
and the two obvious ways to fix the geometry both fail for stated reasons. The next attempt needs a centre
constraint that is independent of the five-fold statistic - the yellow centre, or the seam lines, found by an
entirely different cue, and only then a fit - rather than a search over the same number it is trying to measure.

## Dec 12 19:10 - the frame is not the only limit: there is a SCALE limit too, and it is separate

Main's question before any more geometry work: is this frame the limit, in which case geometry is not the
bottleneck. Checked by scanning three other reference frames with tools/scan_frame.py, which reports every
candidate WITH the reason it was declined so an empty frame cannot look like a result.

f_012: 9 candidates, 2 SCORED | f_020: 2 candidates, 1 SCORED | f_025: 14 candidates, 6 SCORED
The SCORED ones in those frames are SMALL - 292 to 404 px, 20 to 30 px across, r 10 to 15 - and they do not
report five. Their amplitude tables, which is the part that matters:
  f_012 (401,653) r15  UNCERTAIN   2f 0.193  3f 0.178  4f 0.234  5f 0.186  6f 0.257
  f_012 (906,360) r29  REJECT      2f 0.295  3f 0.184  4f 0.082  5f 0.060  6f 0.035
  f_020 (120, 92) r12  SCORED 3f   2f 0.062  3f 0.135  4f 0.028  5f 0.042  6f 0.028
  f_020 (782,123) r12  REJECT      2f 0.204  3f 0.046  4f 0.021  5f 0.007  6f 0.022
  f_025 (364, 61) r12  SCORED 3f   2f 0.166  3f 0.224  4f 0.094  5f 0.072  6f 0.022
  f_025 ( 41,117) r12  UNCERTAIN   2f 0.187  3f 0.183  4f 0.178  5f 0.099  6f 0.096
  f_025 (854,183) r17  REJECT      2f 0.299  3f 0.029  4f 0.058  5f 0.027  6f 0.015
EVERY HARMONIC IS POPULATED at r 12 to 17 - amplitudes broadband, 0.02 to 0.30 across 2f to 6f, with no harmonic
standing out. That is noise being reported as a count: the two "SCORED 3" verdicts are a 3-fold that edges out
its neighbours by under two on a profile whose structure is grain and pixel quantisation. The one blossom that
reports five correctly is 86x87 px, r about 40 - SIXTEEN TIMES the area of the small ones.

SO THERE ARE TWO SEPARATE LIMITS AND NEITHER IS SOLVED:
  GEOMETRY - large blossoms are clipped by the frame edge or share most of their perimeter with the fish, so
             they are declined. That is the limit Main identified.
  SCALE    - small distant blossoms are declined for the opposite reason: they are SCORED, and the score is
             noise. The acceptance rule (peak above 0.02 and 1.2x the runner-up) is TOO PERMISSIVE at small
             radii, where every harmonic sits at 0.05 to 0.25.
The second is the more dangerous, because it produces a number rather than a decline.

NEXT: a signal-to-noise criterion instead of an absolute amplitude floor - a petal seam must stand out of the
frame's own grain by a stated multiple, measured from quiet water rather than chosen. A first attempt at
estimating grain (median absolute second difference) returned ZERO, which is itself informative: this footage is
compressed smooth enough that a second-difference estimator is degenerate, so the grain estimate needs a better
estimator before the gate can rest on it.

## Dec 12 19:13 - radius distribution pooled over 50 frames: NO SIZE GATE IS AVAILABLE

463 candidates pooled across all 50 extracted frames, detection only (no scoring), same water-derived cut, same
roundness filter, same size bounds:

  radius   5-10  10-15  15-20  20-25  25-30  30-35  35-40  40-45  45-50  50-55
  count     100    152     47     34     33     26     21     21      8     10
  fully inside the frame: 84, 146, 40, 28, 26, 21, 16, 17, 5, 7

NOT BIMODAL IN A USABLE WAY. There is a spike at the detector's own floor - 73 candidates sit at exactly r = 8,
a 16x16 blob, the smallest the filter admits - and then a CONTINUOUS continuum from 9 to 45 px with no gap
anywhere. The real blossoms in f017 sit at r 26, 31, 33, 43 and 56; the fragments and out-of-focus blobs sit at
r 10 to 20. THEY OCCUPY THE SAME CONTINUUM. There is no radius at which a size gate could separate them.

AND THE CONTINUUM IS EXPECTED RATHER THAN AN ARTEFACT, which is the part that closes the question: this is a
canopy receding into the tank, so blossoms exist at many depths and their apparent radius is a DEPTH CUE, not a
CATEGORY CUE. Every radius in that range is a plausible blossom at some distance. A size gate on this scene would
be a gate on depth - which is what Main warned about when the false positives were first noticed as an order of
magnitude smaller: they are smaller because they are not blossoms, but a small real blossom is indistinguishable
from them by size alone.

SO: two problems remain and the cheaper one is closed off. No size gate. The signal-to-noise route is the only
one left, and its first task is a grain estimator that passes three tests - non-zero and stable on quiet water,
clearly larger on texture, identical on repeated measurement of the same frame.

## Dec 12 19:14 - the grain estimator, chosen by test, and what it says about the scale limit

FOUR ESTIMATORS on four named patches of f_017, each measured five times with the patch slid 6 px per step so the
REPEAT SPREAD is known and the ratio can be read against it:
  estimator            quiet water   moor body (TEXTURED)   ratio   repeat sd
  highpass sd          0.00034       0.00830                24.4    0.00019 / 0.00116
  mean |laplacian|     0.00083       0.02060                24.9    0.00034 / 0.00146
  blockiness ratio     2.51347       1.26123                 0.50   3.07861 / 0.28190
  plain sd             0.00266       0.22949                86.4    0.00082 / 0.00236
BLOCKINESS FAILS OUTRIGHT: its repeat spread on quiet water, 3.08, EXCEEDS its own value of 2.51, and it reports
texture LOWER than water. It is not measuring grain. PLAIN SD is dominated by shading rather than grain, so it is
not the instrument either. HIGHPASS SD and MEAN LAPLACIAN both pass the three tests: non-zero on quiet water,
~25x larger on a named textured region, repeat spread an order of magnitude below the ratio. Highpass sd chosen.

THEN A DEFECT IN MY OWN DENOMINATOR, caught before it was quoted: I first took the denominator as the patch with
the LOWEST highpass energy, chosen by the estimator itself. That guarantees a near-zero denominator and produced
ratios of 3.8 MILLION - the "pick the value that flatters" defect one layer down. Replaced with the MEDIAN over
a grid of 1408 patches per frame:
  f_017  min 0.00000  p10 0.00017  median 0.00187  p90 0.00817  max 0.02943   3 per cent at exactly zero
  f_020 median 0.00048      f_025 median 0.00067
The median water texture is NOT zero. The patches reading exactly zero are flat codec blocks, 3 to 6 per cent.

AND WHAT IT SAYS ABOUT THE SCALE LIMIT, which is the point of having built it:
  the r-40 blossom in f_017   0.00378  = 2.0x the median water texture
  a small blob in f_020       0.00297  = 6.2x the median water
  a small blob in f_025       0.00015  = 0.2x the median water - LESS TEXTURE THAN THE WATER
So texture energy does not separate small blossoms from noise: one small blob carries six times the water's
texture and still reports three lobes, because what it carries is not petal structure, and another carries less
than the water and nothing at all. THE SCALE LIMIT IS NOT AN ESTIMATOR PROBLEM. At r about 12 a blossom has
roughly 75 boundary pixels and five petals, about 15 px per petal, against a water texture of the same order as
its own seam contrast. THE INFORMATION IS NOT IN THE PIXELS, and no better estimator recovers it. The instrument
has never once produced a correct five below r 25 in any frame scanned.

## Dec 12 19:15 - operating range written into the artifact, and the yellow-centre cue tried for geometry

OPERATING RANGE IS NOW IN THE CODE, not in a message: tools/petal_count.py carries MIN_RESOLVABLE_R = 25.0 and
score() DECLINES below it with the arithmetic in the reason string - at r 12 a five-petal blossom is about 15
pixels per petal against a water texture whose median highpass sd is 0.0005 to 0.0019. Verified:
  blossom 2 r40   SCORED   lobes 5
  small r12       DECLINE  "below the resolvable radius ... about 15 pixels per petal ..."
  small r17       DECLINE  same
  fish body r25   REJECT   "dominant 2-fold is not a petal count"

GEOMETRY, FIRST CUE: THE YELLOW CENTRE. A colour cue has no radial symmetry to fit, so it cannot be accused of
tuning the petal count, and it is what a person uses. Criterion already in this lane's record (R > 0.75,
G 0.55-0.92, B < 0.55, R-B > 0.25), searched within 70 px of the candidate:
  case             blob centre    yellow centre   px    moved   verdict
  clean blossom   (202,100)      (210.9, 90.9)   208   12.7    DECLINE (shared perimeter 54%)
  blossom 2       ( 53,494)      ( 50.6,496.9)    98    3.8    SCORED 5, 5f 0.090, isolated 10%
  blossom 3       (107,694)      (120.3,697.4)    36   13.8    DECLINE (clipped, 100% shared)
  fish body       (295,280)      NONE FOUND             -      cannot re-centre - the cue rejects it outright
  highlight       (676,649)      (667.2,585.1)     9   64.5    DECLINE

WHAT IT GIVES: an INDEPENDENT confirmation of the 12.6 px shift - the centre search that was self-fulfilling
found (214,104), 12.6 px from the blob centroid, and the yellow centre lands at (210.9, 90.9), 12.7 px from it,
by a completely different route. That is the corroboration the search could not provide for itself. And it
rejects the pale fish's body with NO threshold at all: no yellow centre within 70 px, because it is not a flower.
The cleanest negative filter this lane has.

WHAT IT DOES NOT GIVE: a better petal count. At the yellow centre the clean blossom reads 5f 0.147 against 0.206
at the blob centroid, and blossom 2 reads 0.090 against 0.121. Both true positives read LOWER at the yellow
centre, so the cue is a good centre finder and a poor amplitude maximiser - which is what it should be, since it
is not looking at the petals. The clean blossom is still declined, for the reason Main already identified:
54 per cent of its perimeter is shared with the pale fish's fin, which no centre estimate changes.

SO GEOMETRY IS HALF SOLVED: the centre now comes from an independent cue and the fish body is rejected without a
threshold, but the shared-perimeter decline is a separate problem from the centre problem and remains open.

## Dec 12 19:16 - perimeter shape: a second, depth-invariant measure that AGREES with the isolation rule

The clean blossom is declined because 54 per cent of its perimeter is shared with the pale fish's fin, and no
centre estimate changes that. A shared boundary has a SHAPE signature, so the measurable is how much of the
outline is a straight line - and unlike radius, that survives being far away.

FIRST ATTEMPT FAILED AND IS RECORDED: ordering the boundary into a closed contour by a nearest-neighbour walk
and circle-fitting along it returned "no closed contour could be ordered" on every case, because the boundary is
a thick 8-connected band rather than a single pixel chain, so the walk dead-ends. A real limitation, not tuning.

WORKING MEASURE - BOUNDARY ORIENTATION CONCENTRATION, which needs no contour ordering. Take the boundary band,
compute the gradient orientation of a slightly smoothed mask at each boundary pixel, histogram into 36 bins over
0..pi, and divide the peak bin's share by the share a flat histogram would give (1/36). A circle puts its
boundary normals in every direction equally and reads near 1.0; a shape with a long straight edge concentrates
into one bin and reads much higher. DEPTH-INVARIANT: shrinking an object does not change its orientations.

  case                                px   boundary   peak share   concentration
  clean blossom (fin-shared)      102747       8457        22.9%            8.25
  blossom 2 (isolated)              6682        670         6.4%            2.31
  fish body                       102747       8457        22.9%            8.25
  highlight                        15467        779        21.3%            7.67
  blossom 3 (clipped)               3519        337        17.8%            6.41

THE ISOLATED BLOSSOM READS 2.31 AND EVERYTHING SHARING A LONG BOUNDARY READS 6.4 TO 8.3 - a factor of 3.6
between the classes - and the clean blossom sits WITH THE FISH BODY because at this cut they are ONE CONNECTED
COMPONENT of 102747 px. So the measure is about the component, not the object, and it CONFIRMS the isolation
decision by a completely different route: orientation concentration says the clean blossom's outline contains a
line, and the ray-resume rule said 54 per cent of its perimeter is shared. Two independent measures, one
geometric and one topological, agreeing on the same classification.

WHICH MEANS THE CLEAN BLOSSOM IS GENUINELY UNSCOREABLE IN THIS FRAME rather than unscoreable by my rule - it is
part of the same bright mass as the fish. That is worth more than unlocking it would have been, because it
settles whether the decline was an artefact of the instrument.

STILL OPEN: the measure classifies a COMPONENT, not a way to separate a blossom from the fish it touches. That
needs the blossom's own extent inside the merged component - a segmentation problem, not a shape statistic.

## Dec 12 19:17 - CLOSING THE UNIT: what the petal counter now is, in one place

THE UNIT IS CLOSED HERE. Segmentation (a seeded region grown from the verified yellow centre, bounded by the
gradient ridge rather than a global level) is the next algorithm class and is recorded rather than started.

WHAT THE INSTRUMENT IS:
  tools/petal_count.py    petal count by angular harmonics of the boundary, with the water-derived cut, an
                          asserted shared-perimeter rule, a minimum-petal-count domain guard, and an OPERATING
                          RANGE of r >= 25 written into the code with its arithmetic.
  tools/perimeter_shape.py boundary orientation concentration - depth-invariant, no contour ordering, no size
                          threshold. THE THRESHOLD IS UNDESIGNED: five cases is a demonstration, not a
                          calibration, and the docstring says so.
  tools/yellow_centre.py  a colour cue that finds a blossom's centre without looking at its petals, and rejects
                          the pale fish's body with no threshold at all.
  tools/grain.py          highpass sd chosen over blockiness and plain sd by three tests; median-water
                          denominator, because the minimum-water denominator gave ratios of 3.8 million.
  tools/lobe_fit.py       FAILED ATTEMPT, kept: below the noise floor, so it never measured anything.
  tools/scan_frame.py     frame scan that reports why each candidate was declined.
  tools/photo_lobes*.py   the original boundary metric and its hand-verified selection, kept with the failure.

WHAT IT CLAIMS, in its own words: finds five petals on one isolated blossom above r 25; declines the confounded
cases; declines below r 25 with the arithmetic in the reason string; no size gate is available because apparent
radius is a depth cue in a receding canopy; the frame's best blossom is unscoreable because it is part of the
same bright mass as the fish, confirmed by three independent measures; the scale limit is an information limit,
not an estimator problem. NOT a petal counter for the whole tank.

REFERENCE PETAL COUNT: FIVE, by count of six countable blossoms in f017, with no four-petal blossom anywhere.
That is the gate value, measured rather than assumed.

## Dec 13 03:00 - FIELD PETAL COUNT: three quarters of the canopy carried a count the reference never shows

WHAT WAS WRONG, and it was not a matter of taste. main.gd bakes four flower textures and draws one per blossom.
The lobe count came from the variant table at line 230, lobes [5, 4, 6, 5], and the per-blossom draw at line 765
was 12 / 55 / 20 / 13 per cent over variants 0 to 3. So BY CONSTRUCTION the field was 25 per cent five-petal,
55 per cent FOUR-petal and 20 per cent six-petal. The reference is five on every countable blossom: five in f017,
all five-petal, none four, coordinates in this file. The anti-stamp variety was bought with the one property of
this flower whose true value is measured.

THE MEASUREMENT DOMAIN, AND A FAILED FIRST ATTEMPT KEPT. The bake fills its own 256 px frame, so petal_count's
water-derived cut has no water to derive from: median luminance comes out as the flower (0.88), the cut lands at
1.11 against a frame maximum of 0.94, and the instrument reports nothing above the cut on all four variants. That
is the instrument's denominator being absent, not a loose threshold. Fixed by compositing each bake into a water
field at a NAMED apparent radius, premultiplied so a shrinking petal gets no dark fringe, with the luminance, cut,
centroid and r0 convention of scan_frame.py unchanged. tools/bake_lobes.py.

  A  r ~115 px in a 768 square      B  r ~30 px in the render's 412x915 frame
  case    before              after         case    before              after
  v0      5   (5f 0.122)      5 (0.122)     v0      5   (5f 0.116)      5 (0.116)
  v1      4   (4f 0.123)      5 (0.122)     v1      4   (4f 0.120)      5 (0.117)
  v2      6   (6f 0.120)      5 (5f 0.146)  v2      6   (6f 0.115)      5 (0.117)
  v3      UNCERTAIN            UNCERTAIN     v3      5   (5f 0.116)      5 (0.116)
          (5f 0.205 vs 8f 0.176, both)              next harmonic 0.003-0.004 after

THE CONTROL IS IN THE TABLE: the measure MOVED on exactly the two variants that changed (v1 four to five, v2 six
to five) and STAYED on the two that did not (v0, v3). Four variants, two radii, one seed.

VARIANT 3 AT NATIVE RESOLUTION IS RECORDED, NOT TUNED. At 1:1 the 5-fold (0.205) is the largest harmonic but the
8-fold (0.176) is inside the instrument's 1.20 dominance rule, so it declines to name a count. The 8-fold is
variant 3's spoke count. At the field's actual apparent size that structure is gone (8f 0.003). Not a defect in
the flower and not a reason to change the instrument.

THE RENDER CANNOT CONFIRM THIS, AND SAYS SO RATHER THAN QUOTING A NUMBER. Same seed, same frame, t 15.10, before
and after: 22 and 18 candidates, ZERO SCORED in both. The two largest (r 40.5 and 37.8) are declined for shared
perimeter at 86-89 and 78 per cent - they are merged with their neighbours in the clump - and every other
candidate is below MIN_RESOLVABLE_R 25, the largest of those at r 24.5 then 27.5. The field is drawn at sizes the
counter cannot resolve. The bake table is the instrument here; the render is a sanity check that the field was
not broken.

NO COLOUR REGRESSION, on fixed masks over the same frame. Bright mask mean rgb 0.784 0.780 0.906 before and
0.784 0.781 0.906 after, a maximum change of 0.001 per channel; bright mask coverage 35.3 to 35.4 per cent; whole
frame mean 0.671 0.692 0.840 to 0.672 0.693 0.840. Pixels changed by more than 8 levels: 7.4 per cent of the
frame, more than 32 levels: 1.4 per cent. The change is local to blossom outlines.

THE SOLO GATE, BEFORE AND AFTER, same seed and frame: SOLOEXPECT screen (189.0, 167.9) in the 540x1199 design
viewport, radius 38.9 design px, which is (144, 128) at r 29.7 in the 412x915 render - unchanged, so the gate's
placement and size did not move. The object goes from a four-lobed clover to a five-petal flower.
/downloads/LOBES_solo4x_before_after.png. Solo region changed by more than 8 levels on 7.6 per cent of its
pixels, whole frame 0.7.

WITHDRAWN, MY OWN NOTE: I had recorded the coverage `ca` line at main.gd ~1381 as a live defect lerping blossom
colour toward the water every frame. It is inside the FT_CARRIER=alpha branch, which no default render sets. It is
an experimental measurement path, not a term eating the live colour, and it is not the next blocker.

WHAT COULD MAKE THE BAKE TABLE FAIL: the water there is a flat colour with no texture, ripples, neighbours or mip
chain, so case B is an OPTIMISTIC analogue of the render rather than a measurement of it. The table measures the
object's silhouette, not the render's legibility. Denominators: 4 variants per table, 2 radii, 1 frame per render,
1 seed.

VARIETY AFTER THE FIX, and the risk in it. All four variants are five-lobed, so the anti-stamp variety now rests
on the centre: warm amount -1, 0, 0.45, 1 and spoke counts 7, 6, 9, 8, plus per-blossom rotation and size. One
frame's crop of the field was inspected and does not read stamped at this frame. That is a look, not a test, and
it is the thing to check first if the field starts reading like a pattern. If it does, vary size and rotation, not
the petal count: the count is the one property with a measured truth.

NEXT, AND THE FIX REVEALED IT: THE PETALS ARE NOW NARROWER. Five petals put each petal in a 72 degree sector where
the dominant four-lobe variant gave it 90, and the lateral width constants (0.90 of its own sector at the base,
1.15 at the tip, set on Dec 12 13:20 when four-lobed blossoms were the majority) are unchanged. In the solo
before-and-after the seams now read deeper and the petals thinner than the reference's broad overlapping petals.
That is the next measurable: petal width relative to its own sector, on the solo object where the boundary is
unambiguous.

## Dec 13 03:20 - PETAL WIDTH AND SEAM CONTRAST: both predictions scored, one of them wrong in direction

TWO NUMBERS, ONE DEFINITION IN BOTH DOMAINS (tools/petal_width.py):
  petal width    angular width of the outline above the MID-LEVEL of the object's own tip and seam radii, as a
                 fraction of its own 72 degree sector. No fixed radius, no luma threshold.
  seam contrast  at 0.85 of the object's own SEAM radius, the luma at the petal tips minus the luma at the seams.
                 That level is inside every petal and every groove in both domains, which 0.75 of the TIP radius
                 is not: the reference's seam samples are only 32 per cent inside the object there.

VALIDATED BEFORE USE, tools/test_petal_width.py: a synthetic five-lobe with a 0.15 cosine scallop reads width
0.49 against 0.50 and depth 0.278 against 0.261; at 0.34 it reads 0.50 and 0.516 against 0.507. A perfect circle
DECLINES, because at a mid-level inside the instrument's own 0.030 noise band exactly half the angles fall above
it by construction and it would report 0.47 for an object with no seams at all.

TWO INSTRUMENT DEFECTS CAUGHT BEFORE ANY NUMBER WAS QUOTED, both by the object not agreeing with the record:
  1. the width divided the fraction of angles above the mid-level by five as well as by the sector, under-reporting
     by 5x. It would have "confirmed" petals five times narrower than they are.
  2. the boundary walk took the OUTERMOST above-cut sample on each ray, so on the reference's blossom 2 it ran to
     r 89 along three rays that stayed bright into a neighbour. Now it takes the FIRST sustained exit and then a
     second pass bounded at 1.5x the first pass's median radius, with the count of clamped rays printed.

  case                    scallop  width of its sector   a1      a5     a1/a5   seam dL @0.85Rmin
  ours v0 r~30              23%      63%               0.020   0.083   0.24     +0.072
  ours v1 r~30 (55% of field) 22%    62%               0.020   0.082   0.24     +0.197
  ours v2 r~30 (20%)        22%      62%               0.020   0.082   0.24     +0.170
  ours v3 r~30 (13%)        23%      63%               0.020   0.083   0.24     +0.134
  ours, all four at r~115   24%      66%               0.007   0.112   0.06     +0.03 to +0.18 by variant
  REFERENCE blossom 2       40%      41%               0.132   0.058   2.25     +0.023
  REFERENCE clean (confounded) 32%   86%               0.039   0.051   0.77     -0.006

THE WIDTH PREDICTION WAS WRONG AND IN THE DIRECTION I SAID WOULD MATTER. I predicted ours 0.50 and the reference
0.80, on the reasoning that the reference's outline is nearly round with a shallow notch. It is not: its outline is
deeply and UNEVENLY cleft, one petal reaching 60 while the median radius is 47, so its width is 41 per cent against
our 62 to 66. OUR PETALS ARE WIDER THAN THE REFERENCE'S, NOT NARROWER. My read of the after image as "petals too
thin" was wrong, and the number that would have confirmed it was five times too small until the arithmetic was
fixed.

THE SEAM PREDICTION HELD, and it separates by variant rather than by object. Predicted ours 0.10-0.16 and the
reference 0.02-0.05. Measured: the reference 0.023, inside the predicted range; our dominant variant 0.197, at the
top of it; our cool variant 0.072, close to the reference. So the groove is not uniformly too dark - ONE VARIANT
IS, and it is the one drawn on 55 per cent of the canopy, at about EIGHT TIMES the reference's step.

WHAT THE EYE WAS ACTUALLY SEEING, now that both numbers are in: not narrow petals. Our blossom is a perfectly
regular five-fold object (a1/a5 0.06 to 0.24, and a1 is the same 0.020 on every variant because the shape is
shared) and the reference's is dominated by a 1-fold unevenness (a1 0.132 against a5 0.058, a1/a5 2.25). A regular
flower with a dark groove reads as a cut-out shape; an irregular one with a slight value change reads as overlapping
soft petals. Both measures agree the seam is the defect and the width is not.

SO THE PRESCRIBED CHANGE IS HALVED, and the half that survives is the opposite of what was planned: soften the
seam, do NOT widen the petals. Widening would move ours further from the reference, from 62-66 per cent to 66+,
against the reference's 41.

NEXT, PREDICTED BEFORE BUILDING: the groove's darkness is a colour term and it differs by variant while the shape
does not (identical a1 and a5 on all four), so it is in the per-variant centre/seam colour, not the geometry. I
predict that lifting the seam's shadow term on variants 1, 2 and 3 to the value variant 0 already carries brings
the dominant variant from about 0.197 to about 0.07, and that the field's measured colour on a fixed mask does not
move by more than 0.005 per channel, since the seam is a small fraction of the blossom's area. If the field colour
does move, the term is not local to the seam and the change is withdrawn.

## Dec 13 03:25 - WHY THE GROOVE DIFFERS BY VARIANT: the seam is painted before the wash, so the wash fills it

INFERENCE FROM THE CODE PLUS THE ORDERING, not yet a controlled test, and labelled as such. The seam lerp at
main.gd is one line shared by every variant, target (0.82, 0.66, 0.76), luminance 0.719. So the groove's target
does not differ by variant. What differs is what is painted ON TOP of it: the warm/cool wash band is centred at
0.60 of the radius, which is exactly where the seam sample at 0.85 of the seam radius lands, and it is applied
AFTER the seam. The wash strength is |warm_amt| times 0.45 for the warm variants and 0.90 for the cool one.

  variant   warm_amt   wash strength   measured seam dL at 0.85Rmin
  v0          -1.0        0.90 (cool)        +0.072
  v1           0.0        0.00               +0.197
  v2           0.45       0.20               +0.170
  v3           1.0        0.45               +0.134

Monotonic in the wash strength in exactly the order the code order predicts: the variant with NO wash (v1, drawn
on 55 per cent of the canopy) keeps the full dark groove, and every variant that gets a wash has it partially
filled in. Four points, one ordering, no exceptions.

WHICH CORRECTS THE MECHANISM I PREDICTED FOR THE SEAM CHANGE. I predicted that lifting variants 1 to 3 to variant
0's seam term would fix them. There is no per-variant seam term to lift: variant 0 reads light because its cool
wash paints over the groove, not because its seam is painted differently. So the change is to the ONE shared seam
target, and the prediction has to be re-derived from it rather than reused.

THE CONSTRAINT THAT MAKES THIS NOT A SIMPLE LIFT: the Dec 12 18:56 entry records that cooling this seam cut the
measured lobe amplitude from 0.0181 to 0.0132 and that the visible structure lives in the LUMINANCE drop. So
raising the seam's luminance toward the reference's nearly-invisible 0.023 step trades the seam structure away,
and the thing that would have to carry the petals instead is the boundary scallop - which this session measured as
SHALLOWER than the reference's, 62 to 66 per cent of the sector above the mid-level against 41. Both cannot stay
as they are: softening the groove without deepening the notches would flatten the blossom further.

FIRST STEP OF THE SEAM UNIT, therefore, is a controlled test of the mechanism above rather than a colour change:
bake one variant with the wash disabled and measure its seam contrast. If the groove goes to about 0.197 on every
variant with the wash off, the mechanism is confirmed and the seam target is the thing to move. If it does not,
the wash is not what is filling the groove and the colour change would be aimed at the wrong term.

## Dec 13 03:35 - SEAM AMOUNT CUT TO 0.35: the controlled test first, then the change, then a falsifier that was wrong

STEP 1, THE CONTROLLED TEST OF THE MECHANISM, before any colour was touched. FT_NOWASH disables the warm/cool wash
in the bake (a debug path, no default run sets it) and the same four variants were re-measured at the render's own
radius:

  variant   seam dL @0.85Rmin, wash ON   wash OFF
  v0        +0.072                      +0.202
  v1        +0.202                      +0.202
  v2        +0.175                      +0.202
  v3        +0.134                      +0.202

ALL FOUR READ +0.202 WITH THE WASH OFF. The groove's own strength was the same on every variant all along; the
wash, painted after the seam, is what fills it. The inference in the entry above is now a measurement. Which also
means the mechanism I gave for the seam change was wrong - there was no per-variant seam term to lift - and the
change had to be to the ONE shared seam lerp.

STEP 2, THE CHANGE: the seam lerp's amount, 1.00 to 0.35. Hue and shape of the lerp unchanged, only how much of it
lands, so the structure the Dec 12 entry warned lives in the luminance drop is reduced rather than removed.

  variant          before   after    predicted
  v0 (12%)         +0.072   +0.038
  v1 (55%)         +0.202   +0.079   about 0.07
  v2 (20%)         +0.175   +0.070
  v3 (13%)         +0.134   +0.058
  REFERENCE        +0.023

The dominant variant landed at 0.079 against a predicted 0.07, 0.009 above. The remaining gap to the reference is
3.4x where it was 8.8x, and I am not cutting further: the reference's step is nearly invisible and our petal body
is brighter than the reference's, so matching 0.023 exactly would remove the groove rather than soften it.

SHAPE CONTROL, unchanged as required: all four bakes still read 5 lobes at r~30 with 5f 0.115-0.116 (was 0.116-0.117),
bbox 64x66 identical, scallop 21-22 per cent (was 21-22), width 63-65 per cent (was 63-65). The change is in value,
not in shape.

MY FALSIFIER WAS BADLY CONSTRUCTED AND THE FIRST READING FAILED IT. I stated the field's colour must not move more
than 0.005 per channel on "a fixed mask". The mask I reached for was the bright mask, and it moved +0.0047, +0.0075,
+0.0066 - OVER the line. But a bright mask's MEMBERSHIP depends on brightness, so lightening the seam pushes pixels
above the cut and changes both the set and its mean: that is this lane's own rule about a measurement set whose
membership moves with the value under test. The falsifier needed a geometric mask and I did not say so. On FIXED
RECTANGLES, membership independent of the value:

  field dense (55,225)-(375,555)   max delta 0.0044
  field upper (60,120)-(360,300)   max delta 0.0020
  two water-side boxes             max delta 0.0017 and 0.0006

So the change stands on the check as it should have been built, at 0.0044 against the 0.005 line, and the
brightness-mask reading is recorded rather than discarded because it is what a reader would have measured first.

WHAT THE EYE SAYS, /downloads/SEAM_solo4x_before_after.png and SEAM_field2x_before_after.png: the mauve wedges
between petals are gone from the solo object and the petals now read as one soft flower; the field's blossoms are
softer at the smallest sizes, which is the cost, and still show five lobes where they are resolvable. Pixels
changed by more than 8 levels: 3.0 per cent of the field, 0.2 per cent of the solo frame; more than 32 levels:
0.0 per cent in both.

NEXT, ALREADY QUEUED BY MAIN AND INDEPENDENT: the regularity. Five lobes is fixed, the radii are not. The reference
is a1 0.132 against a5 0.058, a ratio of 2.25; ours is a1 0.010 and a5 0.082 on every variant, because the shape is
shared. Vary the lobe radii per variant and per instance and measure a1/a5 against 2.25, checking the field still
reads five-petalled everywhere.

## Dec 13 03:55 - REGULARITY, FIRST PASS: a rigid shift per variant, and the radius at which a1 can be trusted

THE CHANGE: each flower texture is shifted inside its own quad by a per-variant vector, which is a rigid
translation and therefore adds a FIRST harmonic and nothing else. Shifts in texture units, verified by the
centroid of the alpha mask, not assumed: v0 (+0.0162, 0), v1 (-0.0331, +0.0331), v2 (+0.0003, -0.0360),
v3 (+0.0240, 0). The petal tip went 0.96 -> 0.95 so the far lobe lands at 0.997 of the frame instead of being
clipped flat by the texture's own edge.

MEASURED AT THE TEXTURE'S NATIVE SIZE, r~115, which is where a1 can be trusted (see below):

  variant  a1 before  a1 after  shift      a2      a3      a4      a5 before  a5 after
  v0         0.001      0.017    0.0162    0.000   0.001   0.002     0.112      0.113
  v1         0.001      0.053    0.0468    0.002   0.002   0.018     0.112      0.113
  v2         0.001      0.041    0.0360    0.000   0.001   0.012     0.112      0.113
  v3         0.001      0.027    0.0240    0.000   0.001   0.005     0.112      0.113

PREDICTION SCORED: a1 rises, a5 flat, a2 and a3 flat. All four hold. a1 lands within 0.002 to 0.006 of the shift
itself, which is the number the geometry says it must be. The a4 rise on v1 and v2 is a SIDEBAND rather than
lumpiness - translating a shape that has 5-fold content of 0.113 by d produces 4-fold and 6-fold content of order
d times a5, which at d 0.047 is 0.005, and the measured 0.018 is the same order - and it stays under the 0.02 line
I set in the prediction.

THE INSTRUMENT FINDING THAT MATTERS MOST: a1 CANNOT BE MEASURED AT THE FIELD'S OWN APPARENT RADIUS. The same
synthetic five-lobe, shifted by a known number of pixels, reads:
  at R 32 (the field's size)   d 0.5 px -> a1 0.035 against a true 0.016; d 3.0 px -> 0.109 against 0.094
  at R 115 (native)            d 1.8 px -> a1 0.020 against 0.016; d 5.4 px -> 0.052 against 0.047
So at the field's size there is a POSITIVE FLOOR of about 0.017 and the slope is right, which is why the first
readings looked like the change had half failed: the shift was there, the measurement at r 30 was reporting a
floor. The unshifted bakes read a1 0.001 at r 115, so the floor is a property of the sampling radius, not of the
object. RULE FROM HERE: a1 is quoted at r 115 only.

WHY IT IS NOT ENOUGH YET: the largest a1 achieved is 0.053 against the reference's 0.132, because the frame only
leaves 0.04 of radius for the shift before the far petal clips. At the field's real sizes the unevenness is
visible on the nearest blossoms and does not read on the small ones, and the field's colour is unchanged (max
0.0007 per channel on four fixed rectangles, 1.9 per cent of pixels moved by more than 8 levels).

NEXT, PRE-AUTHORISED BY MAIN: the size-compensated version, flower scaled to 0.865 of its frame and the quad
multiplied by 1.156 to hold apparent size, which allows a shift up to about 0.13 and so an a1 at the reference's.
The 14 per cent resolution cost has to be MEASURED, not asserted: render the compensated and uncompensated bakes
at the field's real sizes and compare, and report before it ships if it is visibly softer.

## Dec 13 04:00 - SIZE-COMPENSATED BAKE: a1 reaches the reference's range, and the 14 per cent cost measured

THE CHANGE: the flower is baked at 1/1.156 of its old size inside the same 256 px texture, which leaves room for a
shift up to 0.13 of the frame, and the QUAD is multiplied by the same 1.156 so the apparent size is exactly what it
was. Shifts in final texture units: v0 (0.030, 0), v1 (-0.092, +0.092), v2 (0, -0.100), v3 (0.070, 0).

  variant  a1      shift    a2      a3      a4      a5      width  scallop
  v0       0.034   0.030    0.000   0.000   0.009   0.112   0.65   0.27
  v1       0.147   0.130    0.006   0.008   0.041   0.098   0.56   0.44
  v2       0.113   0.100    0.003   0.005   0.032   0.105   0.61   0.39
  v3       0.080   0.070    0.000   0.002   0.020   0.108   0.61   0.34
  REFERENCE 0.132 / 0.039 on its two measurable blossoms, a5 0.058 / 0.051

a1 now covers the reference's own range rather than stopping at 40 per cent of it, a5 stays 0.098 to 0.112, a2 and
a3 stay under 0.008, and a4 rises to 0.041 on the most lopsided variant, which is the sideband of order d times a5
and not lumpiness. The lobe count is still FIVE on all four at the field's size (5f 0.117 to 0.121).
NOTE THE WIDTH AND SCALLOP COLUMNS MOVE WITH a1, which is expected and is the same thing the reference showed: a
shifted flower's outline has a longer radius on one side, so the mid-level between its own extremes drops and the
width above it narrows. v1 now reads width 0.56 and scallop 0.44 against the reference's 0.41 and 0.40, where the
symmetric build read 0.63 and 0.22. The two measurements agree for the first time.

THE 14 PER CENT COST, MEASURED RATHER THAN ASSERTED, on the rendered frames at the field's real sizes:
  solo blossom, fixed disc r 40     highpass sd 0.00782 -> 0.00779   (-0.4 per cent)
  field clump 1 / 2 / 3             highpass sd 0.00649 -> 0.00636, 0.01039 -> 0.01031, 0.00312 -> 0.00302
                                    (-2.0, -0.8, -3.2 per cent)
  field colour, fixed rectangles    max delta 0.0015 per channel
So the cost is between 0.4 and 3.2 per cent of edge crispness, and the reason it is that small is worth recording:
the field draws a blossom at 30 to 60 px from a 256 px texture, so the texture is oversampled four to eight times
at the sizes it is used. A 14 per cent reduction in texel density is invisible at that oversampling, and the
highpass number says so rather than an opinion saying so.

WHAT IT LOOKS LIKE, /downloads/REG_compensated_field2x.png and REG_compensated_solo4x.png: the blossoms no longer
read as copies of one another. Some are visibly lopsided in the way the reference's are. The one thing to watch is
that the most lopsided variant, a1 0.147, is at the top of the reference's range rather than inside it, and if it
starts reading as deformed rather than natural the first lever is that variant's shift, not the mechanism.

## Dec 13 04:15 - v1 PULLED INSIDE THE REFERENCE'S OBSERVED RANGE, and the distribution closed

ORDERED BY MAIN: v1's shift 0.130 -> 0.110, because 0.130 read a1 0.147 and the reference's only two measurable
blossoms read 0.132 and 0.039, so anything above 0.132 is extrapolation past the only measurement there is. Being
short of the reference was the original defect; overshooting it is a different error and not obviously a better
one.

  variant  a1      a5      a4      width  scallop
  v0       0.034   0.112   0.009   0.65   0.27
  v1       0.126   0.103   0.035   0.62   0.41     (predicted about 0.124)
  v2       0.113   0.105   0.032   0.61   0.39
  v3       0.080   0.108   0.020   0.61   0.34
  REFERENCE 0.132 / 0.039, a5 0.058 / 0.051, width 0.41, scallop 0.40

The distribution now sits inside the observed range at the top end: 0.034 to 0.126 against 0.039 to 0.132. v0 at
0.034 is 0.005 under the reference's low sample, which is inside the instrument's own bias of 0.002 to 0.006 at
r 115, and it was left alone deliberately to keep the spread. Lobe count still five on all four.

Cost of the pull-in, on the rendered frame: colour max delta 0.0001 per channel on three fixed rectangles, 0.2 per
cent of pixels moved by more than 8 levels, solo edge crispness 0.00779 -> 0.00773 (-0.8 per cent, inside the
noise).

WHAT THE WHOLE REGULARITY UNIT BOUGHT, against the build before it: a1 0.001 on every variant -> 0.034 to 0.126,
a5 held at 0.098 to 0.112 where the reference is 0.058 and 0.051, and width and scallop converging on the
reference's 0.41 and 0.40 from a build that read 0.63 and 0.22. The field's blossoms no longer read as copies of
one another, which was the thing the eye named and neither harmonic would have found alone.

## Dec 13 04:20 - THE a5 GAP IS A LOCATION, NOT A DEPTH: ours peaks at the rim, the reference's at 0.7 to 0.9

MEASUREMENT AS ORDERED, before building anything (tools/a5_radial.py). The 5th harmonic of the luma around each
annulus, divided by that annulus's own mean, so brightness cancels:

  r/R      ours v0    v1      v2      v3    REF b2   REF clean
  0.20       0.016   0.005   0.003   0.005   0.020   0.018
  0.30       0.012   0.011   0.015   0.007   0.013   0.009
  0.40       0.005   0.008   0.009   0.007   0.007   0.004
  0.50       0.032   0.011   0.013   0.023   0.002   0.004
  0.60       0.015   0.027   0.025   0.022   0.005   0.035
  0.70       0.006   0.037   0.031   0.023   0.038   0.102
  0.80       0.049   0.071   0.065   0.063   0.078   0.113
  0.90       0.149   0.112   0.113   0.130   0.102   0.064
  1.00       0.183   0.090   0.115   0.131   0.050   0.060

OURS PEAKS AT THE OUTERMOST ANNULUS, 0.090 to 0.183 at r/R 1.00. BOTH REFERENCE BLOSSOMS PEAK INSIDE, at 0.80 to
0.90 (0.078 to 0.113), AND FALL AT THE RIM (0.050 and 0.060). In the interior band 0.70 to 0.80 the reference runs
0.038 to 0.113 and ours 0.006 to 0.071. So the two objects carry their five-fold energy in different places: ours
in the boundary notch, the reference's in the petal bodies just inside the outline.

NEITHER OF THE TWO HYPOTHESES EXACTLY, and the difference matters. It is not mainly that the reference's seam is
filled by a neighbouring petal (that would show as low a5 everywhere including the body), and it is not mainly
whole-interior structure either (the reference's 0.20 to 0.60 band is as quiet as ours, 0.002 to 0.035). It is a
band at 0.70 to 0.90.

THE CONFOUND THAT LIMITS THE RIM HALF OF THIS, stated before it is used: the reference's petals are translucent and
fade into the water at the rim, so its outermost annulus is low-contrast by construction - mean luma 0.709 against
0.85 in the body. Some of its low rim a5 is EDGE SOFTNESS rather than shape, and that bias flatters the conclusion
"move the energy inward". So the rim difference is recorded and NOT chased, and the argument rests on the interior
band, where both objects are bright and crisp.

WHICH ALSO MEANS THE NOTCH DEPTH MUST NOT MOVE. Our scallop of 0.41 and the reference's 0.40 are both dominated by
the 1-fold shift rather than by the notch: the symmetric build read 0.22 with the same notch, and the shift took it
to 0.41. Two objects with the same scallop and the same a1 do not have different notch depths, so flattening the
lobes would break a number that currently matches in order to move a number that is confounded.

THE LEVER THAT FOLLOWS: leave the outline alone and add a per-petal BODY modulation - a value gradient inside each
petal, brightest along its own centre line and darker toward its lateral edges, centred near 0.75 of the radius -
which puts five-fold content in the band where the reference has it without touching the boundary.

PREDICTED, with the guards named: interior a5 at 0.70 to 0.80 rises from 0.006 to 0.071 into the reference's 0.038
to 0.113 band; the rim a5 at 1.00 and the outline scallop DO NOT MOVE, because the geometry is untouched; the lobe
count stays five on every variant; the field's colour on fixed rectangles moves by less than 0.005 per channel. If
the scallop or the rim a5 moves, the modulation is reaching the boundary and the change is withdrawn.

## Dec 13 04:30 - PETAL BODY MODULATION: the five-fold energy moved inward, and the outline numbers did not budge

THE CHANGE: a value gradient inside each petal, brightest on its own centre line and darker toward its lateral
edges, in a band that is ZERO at the rim (smoothstep in 0.50 to 0.72, out 0.86 to 0.99, depth 0.16 of the petal's
value). Geometry untouched.

PREDICTIONS SCORED, and the guards are the important half:
  interior a5 at 0.70 to 0.80    predicted into the reference's 0.038 to 0.113 band
                                 v0 0.006 -> 0.041, v1 0.037 -> 0.057, v2 0.031 -> 0.053, v3 0.023 -> 0.052 at 0.70
                                 v0 0.049 -> 0.089, v1 0.071 -> 0.092, v2 0.065 -> 0.090, v3 0.063 -> 0.094 at 0.80
  rim a5 at 1.00                 UNMOVED as predicted: 0.183/0.090/0.115/0.131 -> 0.182/0.093/0.118/0.130
  outline scallop                UNMOVED as predicted: 0.275/0.414/0.385/0.342 both before and after
  outline a1, a5, width          UNMOVED: a1 0.034/0.126/0.113/0.080 and a5 0.112/0.103/0.105/0.108 both runs
  lobe count                     FIVE on all four, 5f 0.117 to 0.121
  field colour, fixed rects      max delta 0.0025 per channel, 1.5 per cent of pixels moved by more than 8 levels

TWO SIDE EFFECTS I DID NOT PREDICT, recorded rather than smoothed over:
  1. the 0.90 annulus rose 0.015 to 0.018 on every variant, because the band does not reach zero until 0.99. The
     prediction named the 1.00 annulus and that one held exactly; 0.90 was not named and it moved.
  2. the seam-step metric at 0.85 of the seam radius rose, 0.044 -> 0.064 on the dominant variant, against the
     reference's 0.023. The modulation darkens the petal's LATERAL EDGES, which is where that metric samples, so it
     is measuring the new body shading as well as the groove. Both are things the reference has - its a5 profile
     peaks in the body at 0.70 to 0.90 - so this is the metric conflating two properties rather than a regression,
     but it means the seam number and the body number can no longer be read independently.

WHAT IT LOOKS LIKE, /downloads/BODY_solo4x_before_after.png and BODY_field2x_before_after.png: the solo object's
petals now carry a soft internal gradient and read as five separate overlapping petals with depth, where before
they were flat lobes with a uniform value. The field is marginally darker overall (minus 0.0025) because the
modulation only ever multiplies down.

THE HONEST STATE OF THE BLOSSOM after tonight, each number against the reference:
  petal count      5 everywhere, the reference's measured value, on every variant
  a1               0.034 to 0.126 against the reference's 0.132 and 0.039
  a5 (outline)     0.103 to 0.112 against 0.058 and 0.051, still about twice, and now understood as a LOCATION
                   difference rather than a depth one: the interior band matches, the rim does not, and the rim
                   difference is confounded by the reference's translucent edge
  width / scallop  0.61 to 0.65 and 0.28 to 0.41 against 0.41 and 0.40
  seam step        0.057 to 0.064 against 0.023, and now entangled with the body shading

## Dec 13 05:05 - THE SEAM METRIC WAS REPORTING A SUM, AND WITH IT FIXED THE "8x" CLAIM IS WITHDRAWN

TWO FIXES ORDERED, and the second one changed a published number.

1. THE BAND. Tapered so the annuli that must not move are outside it. It took THREE attempts and the reason is
   worth keeping: the a5 annuli are fractions of the MEASURED MEDIAN RADIUS while the bake's radius is in texture
   units, and the conversion is Rmax/0.95, about 0.888 - not the 0.79 I first assumed. Both early bands therefore
   landed inside the measured 0.60 annulus and lifted it to 0.049 against the reference's 0.005 to 0.035. Final
   band: smoothstep 0.56 to 0.62 in, 0.70 to 0.74 out.

   AND A RESIDUAL THAT CANNOT BE REMOVED, with its cause identified rather than chased: on the most lopsided
   variant the 0.90 annulus still rises 0.017 and the 0.60 annulus 0.013, while on v0 (a1 0.034) BOTH ARE
   UNCHANGED. The residual scales with a1 because a measured annulus is a circle about the QUAD centre, and a
   lopsided flower's outline is off that centre, so an annulus at 0.90 of the median radius crosses texture radii
   spread by about +-a1. A hard band in texture space can never be confined to one measured annulus for a lopsided
   flower. The movement is a property of the measurement geometry, not of the modulation's placement.

2. THE SEAM METRIC, which Main was right to call the more important of the two. The old seam_contrast_rel compared a
   point at 0.85 of the seam radius against a point at the same radius at a petal tip, which is exactly where the
   new petal-body shading lives, so it reported groove PLUS body shading. Replaced by groove_depth: along an arc at
   0.85 of the SEAM radius (inside the object at the seams, which 0.90 of the median is not), sample bilinearly,
   fit a straight line to the flanks of each seam excluding +-0.75 degrees, and report how far the luma at the seam
   falls below that fit, relative to the annulus mean.

   CALIBRATED BEFORE USE, tools/test_petal_width.py: a broad gradient with no groove reads +0.000; a 0.10 dip reads
   0.070; a 0.20 dip reads 0.141; a wide 0.10 dip reads 0.094. Monotonic and zero-anchored, under-reading a narrow
   groove by about 30 per cent, and the under-read is asserted as a range rather than hidden because every
   comparison this metric makes uses the same instrument on both objects.

   WITH IT FIXED:
     ours v0 +0.071   v1 +0.037   v2 +0.040   v3 +0.042
     REFERENCE blossom 2 +0.035, clean blossom +0.086
   OUR GROOVE IS INSIDE THE REFERENCE'S OWN SPREAD. The "about eight times the reference's step" claim in the
   Dec 13 03:35 entry is WITHDRAWN: it was an artefact of a metric that summed a groove and a body shading, and it
   was used to justify cutting the seam amount to 0.35. That cut still stands on its own measured result - the
   groove reading fell from 0.202 to 0.079 on the contaminated metric and the shape and colour guards held - but
   the REASON given for it at the time was wrong and the seam was never eight times the reference's.

FINAL STATE OF THE BODY MODULATION, measured at r 115 on the final bake:
  annulus 0.60   0.015/0.040/0.040/0.031 against the reference's 0.005 and 0.035
  annulus 0.70   0.060/0.056/0.056/0.053 against 0.038 and 0.102
  annulus 0.80   0.072/0.090/0.091/0.084 against 0.078 and 0.113
  annulus 0.90   0.149/0.129/0.125/0.130 against 0.102 and 0.064
  annulus 1.00   0.183/0.090/0.115/0.131 against 0.050 and 0.060
  guards: a1 0.034/0.126/0.113/0.080, a5 0.103 to 0.112, scallop 0.275 to 0.414, width 0.606 to 0.646, five lobes
  on all four, field colour on fixed rectangles max delta 0.0007 per channel, 0.1 per cent of pixels moved.

## Dec 13 05:10 - WAS THE 0.35 SEAM CUT NEEDED? YES, ON A REASON THAT IS NOT THE ONE I GAVE. And the band's cost

THE MEASUREMENT THE RETRACTION OWED, three builds, one corrected instrument, reference 0.035 and 0.086:

  build                       v0      v1      v2      v3
  211c7f4  pre-cut          +0.018  +0.102  +0.083  +0.059
  7ccbe4e  cut only         +0.008  +0.036  +0.030  +0.022
  fdf7559  cut + body       +0.071  +0.037  +0.040  +0.042

SO THE CUT WAS JUSTIFIED, and not for the reason I gave. v1, the variant drawn on 55 per cent of the canopy, read
0.102 BEFORE the cut, ABOVE the reference's highest measurable blossom at 0.086. That is a real defect and the cut
fixed it. What was wrong was the "eight times" figure and the implication that the whole seam was grossly too dark:
v2 at 0.083 and v3 at 0.059 were already inside the reference's spread, and v0 at 0.018 was BELOW it.

AND THE CUT OVERSHOT THREE OF THE FOUR. After it, v0 0.008, v2 0.030 and v3 0.022 all sit BELOW the reference's low
sample of 0.035. So the correct statement is: the cut was needed for one variant and too much for the other three,
and the body modulation has since lifted them back - v0 0.008 to 0.071, v2 0.030 to 0.040, v3 0.022 to 0.042 - so
all four are inside the reference's spread in the current build. Nothing is reverted; the decision stands and the
explanation is now measured instead of asserted.

THE BAND'S COST, from the four-panel sheet (/downloads/BODY_4panel_prebody_oldband_final_ref.png: pre-body, old
band, final band, reference at matched scale). Main's read is correct: the final band's petals merge at their bases
more than the old band's, and the mechanism is the band's own shape. The old band ran 0.50 to 0.90 in texture
units, so the lateral darkening covered the petal from near its base to its rim. The final band runs 0.56 to 0.74,
so the same darkening now covers only the outer part and the inner half of each petal's lateral edge is unshaded -
which is exactly where the eye reads one petal ending and the next beginning.

AND THE REFERENCE'S SEPARATION IS NOT A VALUE CUE AT ALL. Its 0.60 annulus is quiet, 0.005 and 0.035, while its
petals are deeply separated: its separation is GEOMETRIC, carried by the outline cleft rather than by a groove at
mid radius. Which means restoring our separation with a value cue at 0.60 would push that annulus above the
reference's quiet band - the exact movement the band was tapered to prevent. The honest lever for separation is the
outline, and the scallop argument currently forbids touching it because our scallop matches at 0.41 against 0.40.
That contradiction is where this unit ends: the two requirements pull opposite ways and one of them has to be
re-examined with a measurement that separates edge softness from notch depth, which is the same measurement the
outline a5 gap has been waiting on since the rim confound was found.

## Dec 13 05:15 - THE SEPARATION TEST: ours is a painted spoke, the reference's pattern MOVES with radius

MAIN'S TEST, measured on both objects with one instrument (tools/a5_radial.py, phase_profile and phase_drift). The
argument of the 5th harmonic of the luma, annulus by annulus, reported inside one 72 degree period. A groove at a
fixed angular position and running radially shows the SAME phase at every radius; a separation that follows petal
boundaries, which are slanted curves in polar coordinates, shows a phase that DRIFTS with radius.

  case          drift over annuli with a5 at least half the maximum
  ours v0        0.0 deg
  ours v1        0.5 deg
  ours v2        0.7 deg
  ours v3        0.0 deg
  REF blossom 2  7 deg  (restricting to a5 above 0.03, where the structure is real)
  REF clean     14 deg  (same restriction)

SO THE TEST DISCRIMINATES AND IT COMES BACK ON MAIN'S SIDE: ours is flat to within a degree, the reference moves.

WHAT IT DOES NOT SAY, stated before the result is used for anything. The reference's drift is 7 to 14 degrees out of
a 72 degree period, i.e. 10 to 20 per cent of a period, not the tens of degrees a wholly separate petal crossing
its neighbour would sweep. So the simplest reading is a BOUNDARY THAT IS GENTLY SLANTED rather than five fully
independent petal shapes. And the drift does NOT explain the reference's quieter 0.60 annulus: a slanted boundary
still puts a 5-fold modulation at every radius, and the two objects' 0.60 amplitudes overlap anyway (ours 0.015 to
0.040, the reference 0.005 to 0.035). That part of the three-questions-one-answer story is not supported yet.

WHERE THE PHASE IS NOISE: at annuli where a5 falls below 0.01 the phase jumps by tens of degrees on both objects -
blossom 2 reads 20 and 26 degrees at 0.55 and 0.60 where its amplitude is 0.001 and 0.005 - so any drift figure has
to state the amplitude threshold it used, as the table above does.

WHAT IT MEANS FOR THE BUILD: our separation is a value term painted at a fixed angular position, which is exactly
what a painted groove is. The reference's is positional. Reproducing it is a structural change - petals as separate
shapes with their own slanted edges - and this measurement says that change is the right CLASS and sizes the effect
at 7 to 14 degrees rather than guessing at it.

## Dec 13 05:25 - PETAL SHEAR TRIED ON ONE VARIANT AND REVERTED: the drift moves, the sharp test fails

THE EXPERIMENT (variant 1 only, the other three untouched): the petal frame sheared by an angle proportional to
radius, 19 degrees from the petal base to the rim, which slants every petal edge and moves the painted boundary with
radius. Predicted drift 6.5 to 7.5 degrees over the measured band; predicted the 0.90 annulus to fall from 0.129
toward the reference's 0.102 and the 1.00 annulus from 0.090 toward its 0.050 to 0.060.

  variant  drift before   drift after   a1      a5      scallop  groove
  v0         0.0           0.0 (untouched)  0.034  0.112   0.275   +0.071
  v1         0.5           3.7            0.125   0.101   0.416   +0.049
  v2         0.7           0.7 (untouched)  0.113  0.105   0.385   +0.040
  v3         0.0           0.0 (untouched)  0.080  0.108   0.342   +0.042
  a5 at 0.90 annulus on v1: 0.129 -> 0.126   (predicted toward 0.102)
  a5 at 1.00 annulus on v1: 0.090 -> 0.086   (predicted toward 0.050 to 0.060)

THE DRIFT MOVED, BUT BY HALF, AND THE REASON IS MY PREDICTION'S ARITHMETIC RATHER THAN THE MECHANISM'S. Drift is
measured only over the annuli whose a5 is at least half the maximum, and on this object those are the OUTER ones,
0.80 to 0.95 of the median radius - a normalised depth range of about 0.16, not the 0.37 I assumed. At 19 degrees of
shear over 0.16 that is a predicted 3.0 degrees, and it measured 3.7. So the model was right and my predicted number
was not.

WHICH ALSO MEANS THE SHEAR CANNOT REACH THE REFERENCE'S BAND. 7 to 14 degrees over a 0.16 depth range needs a shear
of 44 to 88 degrees, more than half a petal sector, which would read as a pinwheel rather than a blossom. A uniform
shear is therefore not the mechanism behind the reference's drift.

AND THE SHARPER PREDICTION FAILED OUTRIGHT: the rim annuli did not fall. They moved 0.003 and 0.004, toward the
reference by a twentieth of the distance. So the change does not do the thing that would have made it worth its
cost, and the "petals as separate shapes" idea has to be implemented as something other than a shear - or it is
wrong.

REVERTED. The build is back at 8cd4899 and the variant is untouched. The experiment is recorded rather than the
change kept, because a structural change that fails the prediction that discriminates it should not sit in the build
on the strength of a number it half met.

WHAT THE TWO FAILED NUMBERS SAY FOR THE NEXT ATTEMPT: the reference's boundary must move faster with radius near
the rim than a shear can, which points at the petal TIPS flaring or twisting rather than the whole petal rotating,
and at the drift being a near-rim phenomenon rather than a bulk one. Measuring the reference's drift with finer
annuli near the rim - 0.85 to 1.00 in 0.03 steps - would say whether it is concentrated there before the next
structural attempt.

## Dec 13 05:30 - THE DRIFT WAS THE NEIGHBOUR: the separation finding is WITHDRAWN

THE FINE-BAND RERUN, 0.85 to 1.00 in 0.03 steps, a5 and drift from the same annuli, and the result overturns the
previous entry.

  object                         shared perimeter   fine drift   a5 across the band
  REF blossom 2 (53,494)             9 to 32%          1.1 deg    0.107 0.111 0.098 0.088 0.065 0.050
  REF clean (202,100)               71 to 84%         14.5 deg    0.081 0.071 0.062 0.062 0.060 0.060
  ours v1                                0%            2.0 deg    0.113 0.125 0.127 0.128 0.112 0.090

THE ISOLATED REFERENCE BLOSSOM IS AS FLAT AS OURS, 1.1 degrees against 2.0. The 7 degrees I reported for it came
from including annuli at 0.55 and 0.60 where its a5 is 0.001 and 0.005 - the exact low-amplitude region the
threshold rule exists to exclude, which the coarse band let through because the threshold was half the MAXIMUM and
the maximum sat in the same window. The 14.5 degrees comes from the blossom that is 71 to 84 per cent shared with
the pale fish's fin, where the neighbour's boundary enters the annulus as the radius grows and drags the phase with
it.

SO: THE DRIFT TRACKS THE NEIGHBOUR, NOT THE FLOWER. The "ours is a painted spoke, the reference's pattern moves"
finding in the 05:15 entry is WITHDRAWN. On the only reference blossom whose boundary is its own, the phase is flat
to about a degree, the same as ours. There is no phase-drift difference between the two objects to fix, and the
structural unit it justified - petals as separate shapes - loses its motivation. The shear experiment's failure now
reads as a second, independent indication of the same thing.

WHAT SURVIVES: the rim a5 difference itself, 0.107 to 0.050 on the reference against 0.113 to 0.090 on ours, ours
about 1.5 to 1.8 times at every band, and the reference's fall toward the rim is steeper.

THE EDGE-SOFTNESS CONTROL WAS ATTEMPTED AND ITS INSTRUMENT FAILED, recorded rather than reported as a result: a
ray-based 10-90 per cent transition width reads 25.5 px at R 111 for ours and 3.9 px at R 47 for the reference, but
ours is a scalloped outline whose luma falls away gradually from the petal body, so the crossing is measuring the
SCALLOP rather than the edge blur. The control needs a shape-independent sharpness measure before it means anything,
and it was not used to reach any conclusion here.

## Dec 13 05:40 - THE RIM GAP IS NOT EDGE SHARPNESS. The softening control eliminates it, and the notch comes back

TWO GUARDS PUT ON THE INSTRUMENT, both from tonight's failures:
  drift_guarded() REFUSES a drift value above 0.50 shared perimeter, because 9 to 32 per cent shared drifted 1.1
  degrees while 71 to 84 per cent shared drifted 14.5 - a monotone relationship with the neighbour, not the flower.
  The reference's fin-shared blossom now returns DECLINED rather than a number.
  drift_guarded() also requires an ABSOLUTE amplitude floor (0.03) as well as a fraction of the maximum, and returns
  both with the answer. A relative threshold alone let annuli with a5 0.001 into the 7 degree figure.

EDGE SHARPNESS, the shape-independent measure: maximum radial luma gradient per ray divided by that ray's peak luma,
median over 72 rays.
  reference blossom 2   0.0831
  ours v1               0.2058      OURS IS 2.5 TIMES SHARPER, not softer.

MATCHED-SOFTENING CONTROL, ours blurred until its sharpness matched the reference's, then the rim a5 read the same
way. Sigma 1.0 px lands at sharpness 0.0909 against the reference's 0.0831:
  sigma 0.0   sharpness 0.2058   rim a5 0.113 0.125 0.127 0.128 0.112 0.090
  sigma 1.0   sharpness 0.0909   rim a5 0.112 0.124 0.128 0.127 0.112 0.092
  sigma 6.0   sharpness 0.0148   rim a5 0.103 0.110 0.113 0.111 0.106 0.099
SOFTENING OURS TO AND PAST THE REFERENCE'S SHARPNESS DOES NOT REPRODUCE THE REFERENCE'S RIM FALL. The outer annulus
goes 0.090, 0.092, 0.099 as the blur increases - it RISES. Edge sharpness is eliminated as the explanation.

WHICH BRINGS THE OUTLINE BACK, and it brings back a defect in the argument that protected it. The scallop of 0.41
against the reference's 0.40 was the reason the notch was not to be touched, and that figure is dominated by the
1-fold shift rather than by the notch - the symmetric build read 0.22 with the same notch and the shift took it to
0.41. The 5-fold component of the BOUNDARY, which is the notch's own contribution, is:
  ours        0.103 to 0.112
  REFERENCE   0.058 and 0.051
So our notch is about twice the reference's in the only measure that isolates it, and the scallop comparison that
protected it was contaminated by a1 in exactly the way the seam metric was contaminated by the body shading. Same
defect class, third instance tonight.

PREDICTED FOR THE NOTCH CHANGE, not yet built: halving the cap's 5-fold modulation, the 0.33 of radius it falls
between tip and seam to about 0.17, takes the boundary a5 from 0.10-0.11 to about 0.05-0.06 and the rim a5 from
0.090-0.128 to about 0.05-0.11, against the reference's 0.050-0.111. Guards: the lobe count must stay five, a1 must
not move (0.126 on v1, since the shift is a separate term), the groove must not move, and the field colour must stay
within 0.005 per channel on fixed rectangles.

## Dec 13 05:50 - NOTCH HALVED, PREDICTION FAILED, REVERTED: the notch moves the object's own median radius

THE CHANGE TESTED: the cap's 5-fold modulation 0.34 to 0.17 of the radius, one constant, all four variants. Main's
tightened prediction, written before the build: band one unchanged at 0.107 to 0.115, monotone decreasing after it,
band six at 0.050 plus or minus 0.008, and no band above its predecessor. Fail if band one moves, or if the profile
comes out flat.

  v1 rim a5   before  0.113 0.125 0.127 0.128 0.112 0.090
              after   0.080 0.088 0.090 0.078 0.056 0.055
  v0 after            0.028 0.045 0.081 0.136 0.173 0.111
  v2 after            0.078 0.089 0.095 0.070 0.065 0.067
  v3 after            0.050 0.062 0.095 0.114 0.077 0.090

IT FAILED ON BOTH DISCRIMINATORS. Band one MOVED on every variant, 0.113 to 0.080 on v1, and no variant's profile is
monotone decreasing. Band six did land at 0.055, inside the predicted 0.050 plus or minus 0.008, and the boundary a5
fell to 0.051 to 0.053 as predicted - the two predictions that were about LEVEL passed and the two that were about
SHAPE failed, which is exactly why Main insisted the shape be the target.

WHY BAND ONE MOVED, and it is the same trap as the body band in the other direction: the measured bands are
fractions of the object's own MEDIAN RADIUS, and a shallower notch raises the seam radius, which raises the median,
which re-maps every band onto a different part of the same shape. So a change local to the notch is not local in the
measurement, because the measurement's own origin is a property of the object. Any notch change moves the ruler.

GUARDS: lobe count still five on all four (5f 0.056 to 0.058, weaker but still dominant), a1 0.033/0.118/0.108/0.076
against 0.034/0.126/0.113/0.080 so it moved by up to 0.008 - small, and it should not have moved at all since the
shift is a separate term, which is a second sign that the re-normalisation is reaching further than the notch.

REVERTED to fe9021b. The rim a5 gap stays open, and the honest statement is now: it cannot be closed by the notch
alone because the notch moves the ruler, and it is not edge sharpness because the softening control moved the outer
annulus the wrong way. What is left is a change that alters the shape's five-fold profile WITHOUT moving the median
radius, and I do not have one of those.

## Dec 13 06:00 - TWO LESSONS FROM TONIGHT, AND THE SPEC OF THE NEXT RUN

LESSON ONE. A METRIC THAT MIXES THE HARMONIC UNDER TEST WITH A LOWER HARMONIC WILL PASS A DEFECT AND PROTECT IT.
The scallop of 0.41 against the reference's 0.40 held the notch constant for a day; the symmetric build reads 0.22
with the same notch and the a1 shift took it to 0.41, so the agreement was the shift agreeing with itself. Third
instance tonight, after the seam metric summing a groove with a body shading and the bright mask whose membership
moved with the value under test.

LESSON TWO. A METRIC WHOSE ORIGIN IS A PROPERTY OF THE OBJECT UNDER TEST MOVES WHEN THE OBJECT CHANGES. The a5 bands
are fractions of the object's own median radius, so halving the notch raised the seam radius, raised the median and
re-mapped every band onto a different part of the same shape. A change local to the notch is not local in the
measurement. The tell was a1 moving 0.008 on a term that is a separate parameter and has no business changing.

ALSO: A COUNT GUARD THAT SURVIVES WHILE THE AMPLITUDE HALVES IS HOLLOW. The notch halving left the lobe count at five
on every variant while the 5f amplitude fell from 0.118 to 0.056. "Still five lobes" would have passed a build whose
lobes had effectively gone. Every future guard on a harmonic carries its amplitude, not just its order.

THE NEXT RUN, specified so it starts from here rather than from the top:
1. ABSOLUTE-BAND INSTRUMENT. Take the reference's outer radius as the fixed frame R, and measure a5 in bands at fixed
   fractions of R, the same physical radii for both objects. Scale ours once to the reference's R and hold it for
   every arm of the comparison. Band one is then the same place before and after a shape change, and a notch cannot
   move the ruler.
2. VALIDATE IT ON THE KNOWN CASE: re-measure the notch-halved bake on absolute bands and confirm band one returns to
   where it was and a1 returns to 0.126. If a1 does not return, the change really is reaching the radial shift.
3. THEN THE NOTCH AGAIN, with the prediction unchanged in shape: band one unchanged within the ruler drift, monotone
   decreasing after it, band six at 0.050 plus or minus 0.008, lobe amplitude guarded as well as lobe count.

WHERE THE BLOSSOM STANDS, measured, all of it against the reference's two blossoms:
  petal count        5 on every variant
  a1                 0.034 to 0.126 against 0.132 and 0.039
  interior a5        0.70 and 0.80 annuli inside the reference's band
  groove             0.037 to 0.071 against 0.035 and 0.086, inside its spread
  edge sharpness     0.2058 against 0.0831, ours sharper, and the softening control eliminates sharpness as the
                     cause of the rim gap
  rim a5             ours 0.090 to 0.128 against 0.050 to 0.111, OPEN, and the only gap left

## Dec 13 06:15 - THE PLAY-SIZE GATE: the rim gap does not read, and the thing that does read is not the rim

ONE RENDER, ours and the reference blossom side by side at the size the aquarium is viewed, r 30 px, ours scaled
once to that radius. /downloads/RIM_playsize_ours_vs_ref.png, top row 1:1, bottom row 4x.

AT PLAY SIZE THE RIM DIFFERENCE DOES NOT READ. Both are small pale blossoms. The thing the rim a5 measures - our
petal tips staying distinct where the reference's merge - is not visible at r 30 px; it becomes visible at 4x and
only there.

WHAT DOES READ AT PLAY SIZE IN THAT PAIR, and it is a different thing: the reference blossom has a saturated
yellow-orange centre and ours has a pale peach one. Measured at FIELD level with the whole-frame criterion the lane
already used on Dec 12 (R>0.75, G 0.55-0.92, B<0.55, R-B>0.25):
  reference f_017     508 px   0.073% of frame   mean rgb 0.84 0.62 0.41
  reference f_020      43 px   0.006% of frame   mean rgb 0.77 0.59 0.51
  ours, final field   260 px   0.069% of frame   mean rgb 0.86 0.67 0.48
  ours, solo-gate      1 px    0.000% of frame
So the field is INSIDE the reference's own frame-to-frame range and close to f_017. The pale centre in the pair is
the VARIANT drawn on that one blossom - the solo gate keeps whatever variant it picked, and it picked a cool one
whose centre is deliberately neutral. Not a field defect.

AND THE REFERENCE'S OWN FRAMES VARY BY 12x ON THIS CRITERION, 0.073 per cent against 0.006. That is the natural
spread of the metric across two frames of the same tank, and it is why a single frame's yellow-centre count must not
be chased as a target.

CONCLUSION FOR THE LANE: the last open number in the blossom, the rim a5, is BELOW THE RESOLUTION OF THE THING BEING
LOOKED AT. The absolute-band instrument and the notch work are still correct as measurements, and the prediction
structure that caught tonight's three reverts is worth keeping, but they are not where the remaining visible error
is. What the eye can see at play size is the field's composition, the fish, and the water, not a 0.09 against 0.05
harmonic in the outermost fifteen per cent of a thirty-pixel flower.
### Dec 13 03:2x - three rules from the play-size gate, the petal-edge fringe, and a pinned variant

RULE 1, NOW STANDING: MEASURE THE REFERENCE'S SPREAD ACROSS ITS OWN FRAMES BEFORE USING ANY SINGLE-FRAME VALUE AS
A TARGET. Two frames of the same tank, same object, twelve times apart on the yellow-centre criterion (0.073 per
cent on f_017, 0.006 on f_020). If the spread exceeds the gap being chased, the gap is not a gap. This is the same
shape as the shared-perimeter rule: a number that varies with something other than the subject has stopped being a
measurement of the subject. It would have saved the rim a5 night outright.

RULE 2: ANY FRAME USED AS EVIDENCE NAMES THE VARIANT IT PHOTOGRAPHED. The solo gate used to keep the FIRST
flower-type blossom, which is an arbitrary draw, and the play-size pair landed on one whose centre is deliberately
neutral. Fixed: `FT_SOLOVAR=<0..3>` pins the variant, the gate prints `variant=` and `pinned=` on every run, and an
unavailable pin aborts loudly and lists the variants the field actually drew instead of silently substituting.

NO REGRESSION FROM THAT PATCH, checked the way it should be: with the pin unset the frame is BIT-IDENTICAL to the
pre-patch render, sha256 0956d34e868b01c2... at t 15.10, so the change is inert unless asked for.

PER-VARIANT YELLOW CENTRE, solo gate pinned, same seed, same frame, criterion as above:
  variant 0   canopy 12%  warm_amt -1.00     1 px   0.000%
  variant 1   canopy 55%  warm_amt  0.00     1 px   0.000%
  variant 2   canopy 20%  warm_amt +0.45    87 px   0.023%   rgb 0.88 0.68 0.46
  variant 3   canopy 13%  warm_amt +1.00    67 px   0.018%   rgb 0.88 0.68 0.46
  reference f_017 for scale                 508 px   0.073%   rgb 0.84 0.62 0.41
TWO THINGS THAT CORRECT WHAT I REPORTED FROM THE PAIR. First, the default pick is variant 1, not a cool one: variant
1 is the neutral 55-per-cent majority and it carries ONE pixel of yellow centre, so the pale centre was the modal
variant rather than an outlier. Second, warm_amt is NOT monotone in yellow pixels - variant 2 at +0.45 gives 87 px
and variant 3 at +1.00 gives 67 - so the disk size or a later term dominates, and warm_amt cannot be used as a
proxy for how yellow a centre reads.

THE CONSEQUENCE IS A COMPOSITION FINDING, not a colour one. Two thirds of the canopy (v0 + v1, 67%) carries no
yellow centre by the criterion at all, so the field's 260 px must come from warm variants. At roughly 77 px each
that is about three or four blossoms. The field draws a third of its blossoms warm, so about sixteen should show a
centre and only three or four do: the rest are small, tilted away from the camera, or occluded, and fail the
criterion for that reason. So the warm-centre deficit the eye sees in the field is about WHERE AND HOW BIG the warm
blossoms are, not how warm they are. Next unit belongs there.

THE PETAL-EDGE FRINGE, measured rather than eyeballed. Our petal rim meets the blue water with a cyan-looking line
at 4x. It is NOT a premultiplied-alpha or colour-bleed halo: the transition from petal to water is monotone, and no
rim pixel exceeds the water's own colour by more than +0.049 in B-R or +0.080 in G-R, which is a few hundredths of
a unit rather than the saturated overshoot a bleed would leave. It is the antialias ramp, and it is 2.10 px wide at
10-90 per cent (median over 416 petal-tip rays, p10 1.70, p90 8.45, blossom outer radius 21-32 px). The reference's
edge is 2.48x softer than ours on the sharpness metric already recorded (ours 0.2058, reference 0.0831), so the
same ramp spreads over about 5 px there and reads as a soft rim where ours reads as a crisp cyan line. That is the
fringe, and softening the bake's rim alpha is the lever - but it does NOT reopen the a5 question, because the
matched-softening control already showed sharpness is not what causes the rim gap.

CORRECTION TO THE ENTRY ABOVE, same run, before it was ever used for a decision. The line "at roughly 77 px each
that is about three or four blossoms" is WITHDRAWN - it was arithmetic on an assumed blob size, not a measurement.
Measured on the field frame the lane has been using (FB7, f_15.10), with the yellow-centre criterion and blobs of at
least six pixels:
  ours, field        260 px in 15 blobs, sizes 29 25 24 23 22 20 ...
  reference f_010    453 px in  8 blobs, sizes 159 111 59 30 23 14
  reference f_017    508 px in  9 blobs, sizes 123 94 72 62 42 36
  reference f_025    408 px in  9 blobs, sizes 149 60 55 40 21 19
  reference f_030      7 px in  0 blobs          reference f_040   0 px in 0 blobs
So ours is MANY SMALL centres and the reference is FEW LARGE ones when it has any at all - and it has NONE on
f_030 and f_040, which is the spread rule again in a harsher form: the criterion returns 0 to 508 across the clip.

AND THAT COMPARISON IS CONFOUNDED, so it is recorded as a question rather than a target. The two frames are
different sizes and framings (ours 412x915, the reference 960x720, landscape tank against a tall phone view), so a
blob measured in each frame's own pixels mixes centre size with blossom scale. A pale-blossom segmentation cannot
break the confound: the reference's canopy merges into clusters up to 245x282 px, so its blob-size distribution is
dominated by merging rather than by individual blossoms. Pale area fraction does match - 11.1 per cent of our
frame against 10.9 on f_017 and 10.3 on f_010 - which is a like-for-like statement because it is a fraction of the
visible tank on both sides. The centre SIZE question stays open until the two are measured at matched apparent
blossom radius, which the play-size pair already does for the boundary and would have to be repeated for the centre.

WHAT IS CLEAN FROM THIS RUN is the per-variant table above: same seed, same frame, same scale, only the variant
changes, so those four numbers are comparable to each other without any scaling argument.
### Dec 13 03:1x - the reference's yellow-centre draw across seventeen frames, wash_amt renamed, and the two levers kept apart

TWO LEVERS, ONE EFFECT EACH, and they must never be reported as one. SOFTENING THE BAKE'S RIM ALPHA fixes the
petal-edge fringe, which is a 2.10 px antialias ramp against the reference's roughly 5 px. It will NOT move the rim
a5, because the matched-softening control already showed sharpness is not what causes that gap. If a future session
softens the rim and reports the a5 gap closed, something else moved and must be found.

`warm_amt` IS NOW `wash_amt`, because the old name promised an ordering the value does not have. It is the signed
weight of the wash lerp at r 0.60 - the sign choosing cool against warm - and it is NOT a measure of yellowness:
measured per variant at one seed and one scale, yellow centre runs 1 px at -1.00, 1 px at 0.00, 87 px at +0.45 and
67 px at +1.00. Rename checked inert: the pinned-variant-2 frame is BIT-IDENTICAL before and after, sha256
4c0d15c20ab47115e9... at t 15.10.

THE REFERENCE'S YELLOW-CENTRE DRAW, measured before touching the variant mix as the spread rule requires. Same
criterion, every third frame, blobs of at least six pixels:
  f_001 1406 px 37 centres max 171     f_004 2108 px 46 max 322     f_007  216 px  4 max 193
  f_010  453 px  8 max 159             f_013  457 px 19 max 145     f_016  435 px  7 max 128
  f_019  248 px  2 max 177             f_022    5 px  0               f_025  408 px  9 max 149
  f_028    3 px  0                     f_031    9 px  0               f_034   41 px  3 max 13
  f_037  136 px  6 max 35              f_040    0 px  0               f_043  301 px  8 max 147
  f_046    0 px  0                     f_049  577 px 17 max 86
ACROSS 17 FRAMES: total px 0 to 2108, median 248; centres per frame 0 to 46, median 6; largest single centre
median 128 px; FIVE OF SEVENTEEN FRAMES CARRY NONE AT ALL.
OURS, field FB7: 260 px, 15 centres, largest 29 px.

WHAT THAT SETTLES. Our total, 260 px, is the reference's MEDIAN, 248. Our count, 15, is above its median of 6. So the
two-thirds-of-the-canopy-carries-no-centre finding is NOT a deficit in how much yellow the field shows: the field
shows a typical reference frame's amount. And the reference does NOT reliably put yellow in most of its blossoms -
it puts it in a few, sometimes in none - so RE-WEIGHTING THE VARIANT MIX TOWARD WARM IS NOT SUPPORTED by any of
this, and the two-thirds figure must not be used to justify it.

WHAT IT LEAVES OPEN. Individual centres are smaller here than there - largest 29 px against a median largest of 128 -
and that is still confounded by frame scale (ours 412x915, the reference 960x720) and by the reference's canopy
merging into clusters up to 245x282 px. The confound breaks only by measuring apparent blossom radius on both sides
at matched viewport, which is the same matching the play-size pair does for the boundary.

FIRST DATUM FOR THE FISH UNIT, recorded because it reframes what the fish has to be. The reference's fish is not a
fixed object in the frame: dark-pixel mass at threshold luma 0.30 runs 297 px on f_025, 26,185 on f_010 and 98,546 on
f_017, where its bounding box is 403x445 px inside a 960x720 frame - 56 per cent of the width and 62 per cent of the
height. So the clip's fish comes close enough to fill most of the frame, and any fin-edge target has to be stated at
a named apparent size rather than as a property of the fish.
### Dec 13 03:1x - the fish unit: a named target frame, a calibrated edge instrument, and a negative result

THE TARGET IS NAMED BY SHARE, NOT BY FRAME, because the aspect ratios differ and a share is the only thing that
transfers between a 960x720 landscape tank and a 412x915 phone view. Measured as dark-pixel mass at luma 0.30, the
largest blob, as a share of frame area:
  ours, field                3.00% of frame   130x167 px   (32% of width, 18% of height)
  reference whole-moor frames  f_004 7.34% (337x407)   f_001 8.88% (401x323)   f_007 12.23%   f_016 15.64%
  reference partial/cropped   f_010 3.74%   f_034 4.18%   f_037 4.91%   f_013 / f_019 / f_022 / f_025 under 0.1%
  reference not-a-fish blobs  f_043 67%   f_049 70%   f_046 32%   f_028 23%  - these are dark background, not the moor,
                              and they are listed so a later pass does not read them as a huge fish.
BY WIDTH SHARE, which is the aspect-robust form: ours 32 per cent, the reference's whole-moor frames 35 to 46 per
cent. So our moor is at or just below the reference's low end and NOT far off it - the area comparison exaggerates
the gap because a tall frame dilutes an area share. THE NAMED TARGET IS f_004, the RYUKIN title frame: a whole moor
at 35 per cent of frame width against our 32, with its fins clear of the frame edge. Every fin-edge claim from here
inherits that share.

LOOKED AT BOTH AT 1:1 BEFORE MEASURING. f_004 and our field frame side by side, and what separates them is not the
outline: the reference's fins carry visible RAY STRUCTURE, translucency and gradation from black body to grey fin
tip, and its body has a specular sheen with a blue-black gradient. Ours is a flat black silhouette whose tail is a
fan of hard triangular spikes. The reference's fins look soft because of what is INSIDE them; ours look hard
because of a staircase boundary with nothing inside it.

NEW INSTRUMENT, tools/fish_edge.py, calibrated before use. 10-90 per cent luma width across the silhouette
boundary along its normal, as the inverse of the steepest slope. On a synthetic disc blurred by a known Gaussian:
sigma 0 -> 1.02 px (the discretisation floor), sigma 1 -> 2.64 against truth 2.56, sigma 2 -> 5.24 against 5.12,
sigma 4 -> 10.27 against 10.24.
THE FIRST VERSION OF IT WAS BROKEN AND ITS NUMBERS WERE NOT REPORTED: it searched for the first 0.10 crossing and
the last 0.90 crossing along each normal, both landed at the ends of the sampling window on real profiles, and all
four frames returned a median of 10.0 px with quartiles inside half a pixel. That is the window size, not the edge.
The tell was identical medians across frames of different sizes.

THE MEASUREMENT, at each frame's own scale and as a fraction of the fish's width:
  ours, field     1.83 px   1.41% of fish width
  f_004           2.26 px   0.67%
  f_001           2.01 px   0.50%
  f_016           2.69 px   0.62%
  f_017           2.28 px   0.49%
NEGATIVE RESULT, and it is the useful one: OUR SILHOUETTE EDGE IS NOT WHERE THE FISH FAILS. In relative terms ours is
2.1 to 2.9 times SOFTER than the reference's, not harder - at matched apparent size, scaling our 130 px fish to
f_004's 337 px would make our transition 4.74 px against the reference's 2.26. So the silhouette is already too
blurred, and the thing the eye calls hard and pixelated is the staircase plus the absence of internal structure, not
the edge transition. Blurring the outline further would make it worse. The fin work belongs to the interior: rays,
translucency, and a body gradient.
### Dec 13 03:1x - the tail is the defect, two instruments failed their own validity test, and the vertical bands measured

RULE, ADDED TO THE OTHERS: A STATISTIC THAT DOES NOT VARY WITH THE THING IT IS MEASURING IS MEASURING THE INSTRUMENT.
The tell that caught the broken edge instrument was identical medians across frames of very different sizes.

THE TAIL'S SHAPE, NOT ITS EDGE AND NOT ITS INTERIOR, is where the fish fails. Our tail is a sawtooth: eight or ten
triangular spikes on deep V notches that cut almost to the peduncle. The reference's is a continuous lobed membrane
with rounded lobes and shallow scalloped notches. Adding rays and translucency to a spike fan still reads as a spike
fan, because the silhouette does most of the work before anything inside it is seen. The unit has three parts in
order: lobe profile (measurable on the outer boundary alone: lobe count, notch depth over lobe length, tip radius of
curvature), then a membrane that never breaks at the notches, then the interior - rays running along the fin from the
peduncle outward, translucency, and a body gradient from black to grey.

TWO INSTRUMENTS FAILED THEIR OWN VALIDITY TEST THIS RUN AND NEITHER NUMBER IS REPORTED.
1. Whole-box translucency ratio - intermediate luma 0.25 to 0.62 against dark mass, in a box around the fish. Ours
   0.093, reference f_004 0.070. Inverted against the eye, because the box counts the water's own texture and the
   blossoms' edges as intermediate luma. It is not measuring the fin. WHAT A VALID DEFINITION NEEDS: translucency is
   the fin's interior luma CO-VARYING with what is behind it, so the measurement is a correlation between the
   membrane's pixels and the background at the same positions, not a count of intermediate values.
2. Lobe profile from the mask centroid. On the reference at threshold 0.62 the mask swallowed 221 px of unrelated
   dark and the radial profile stopped being a tail; on ours one ray returned radius 0, so the profile had a hole.
   WHAT A VALID DEFINITION NEEDS: the tail's own boundary, thresholded per frame against the local water level, with
   the body excluded from the radial sweep and the centre placed on the peduncle rather than the body centroid.

A WEAK SIGNAL, REPORTED AS WEAK. Intermediate luma within 14 px outside the dark body, as a share of that ring: ours
9.79 per cent, reference f_004 12.21, f_001 12.03, f_016 16.32. So the reference carries 1.2 to 1.7 times more, which
is the right direction and far smaller than the eye's report - because this measure cannot tell a translucent
membrane from an antialiased edge. It bounds the question; it does not answer it.

THE VERTICAL BANDS ARE REAL AND MEASURED. In our 412x915 field frame, mean luma per column against a median of 0.714:
  columns 22-36   peak 0.858   15 px wide
  columns 376-389 peak 0.857   14 px wide
plus faint ones at 77-85, 116-120 and 123-124 under 0.03 above median. Two 15 px near-white bands running the full
height read as UI dividers, which is what they look like at 1:1. The reference's tank edges are a soft gradient.
### Dec 13 03:2x - the vertical bands fixed, prediction stated before the render and met

CAUSE FOUND IN post.gdshader. The glass term drew a crisp line at ex 0.075 of the UV width (0.075 x 412 = 31 px,
which is the measured band centre at column 29) with a 0.045 glow around it, plus a second band at ex 0.040, plus a
sine along the height. That is the two 14 and 15 px bands at luma 0.858 against a 0.714 median, and it is a
mid-water peak rather than a wall: brightness rose to a maximum 31 px in from the edge and fell away again.

PREDICTION STATED BEFORE THE RENDER: the column-luma profile becomes monotone toward each edge with no interior local
maximum, the excess over the median in columns 22-36 and 376-389 falls below 0.02, and the peak moves to the
outermost columns. If a mid-water peak survived, another term would be drawing it.

RESULT, same seed, same frame, column means:
  before  cols 20-45 max 0.858 (+0.144 over median)   cols 367-392 max 0.857 (+0.144)   cols 0-10 mean 0.693 (-0.010)
  after   cols 20-45 max 0.721 (+0.008)               cols 367-392 max 0.724 (+0.011)   cols 0-10 mean 0.746 (+0.032)
                                                                                        cols 402-412 mean 0.760 (+0.047)
Both bands are gone, brightness now rises toward each wall and peaks at the outermost columns, and every interior
column segment between 45 and 367 is unchanged to three decimals - the control that says this term was the only
thing drawing them. The seven interior local maxima at columns 66-126 are the pale fish and are untouched.
LOOKED AT IT: the two hard dividers are absent at 1:1 and the tank reads as a soft-edged wall.

THE SAME PREDICTION STRUCTURE APPLIES TO THE TAIL, which is the next unit: lobe count, notch depth over lobe length
and tip radius of curvature on the tail's own boundary, thresholded per frame against local water, body excluded from
the radial sweep, centre on the peduncle. Then a membrane that never breaks at the notches. Then rays along the fin,
translucency, and the body gradient.
TRANSLUCENCY, BY THE DIFFERENTIAL DEFINITION, needs no new render on the reference side: measure the same fin region
across two frames whose backgrounds differ (f_004 and f_016) and ask whether the fin's luma changes with what is
behind it. The background's texture cancels because it differs between the frames while the fin does not, and an
antialiased edge cannot fake it because an edge does not move when the background moves. On our side it is one
render with a blossom moved behind the fin.
### Dec 13 03:2x - the differential translucency test: two attempts, both invalid, neither number reported

ATTEMPT 1, TWO FRAMES REGISTERED. Build a membrane mask per frame as luma below the local water level within 70 px
of the body, scale and translate one frame onto the other by body area and centroid, and correlate the fin's luma
change against the background's. DECLINED AT THE MASK: the local water level came out at 0.789 on f_004 against 0.688
and 0.689 on f_016 and f_001, because the annulus used to estimate it lands on blossoms, and the resulting "membrane"
was 44,334 px on f_004 against 7,792 and 4,665 on the other two. That is the scene, not the fin, and the registered
intersection of two scene masks is empty.

ATTEMPT 2, ONE FRAME, NO REGISTRATION. For each of 360 rays from the body centroid, compare luma just inside the outer
extent of (body or membrane) against luma outside it, and correlate across rays. INVALID BY CONSTRUCTION: the outer
extent is dominated by the body, so at 0.90 of it the sample is usually inside the body rather than in the membrane.
The tell is in its own output - the fin luma histogram is bimodal with a mass at 0.00-0.20 and a second at 0.60-0.90 -
and the correlations came back -0.094, -0.104 and +0.133, which is no consistent relation at all.

WHAT A VALID TEST NEEDS, and it is cheap: a HAND-PLACED region of interest on the fin in each of two frames, rather
than an automatic membrane mask. The fin is a bounded, visible shape; two polygons take a minute and remove both
failure modes at once, because the region is then the fin by construction and the registration only has to place two
polygons, not two segmentations. The output should still be the DISTRIBUTION of transmission rather than a mean: if
the membrane transmits and the rays do not, per-pixel transmission is bimodal, near zero on the rays and positive
between them, and one mean would describe neither.

NOTHING IS KNOWN ABOUT THE REFERENCE'S TRANSMISSION YET. The earlier 14 px ring bound (ours 9.79 per cent of the ring
in intermediate luma, the reference 12.0 to 16.3) still stands as a bound and still cannot separate a membrane from an
antialiased edge.
### Dec 13 03:2x - the reference's fin transmission, measured on one frame with a hand-placed polygon

METHOD, as the one-frame version of the differential test. A hand-placed polygon on the tail fan of f_004, read off a
50 px grid, deliberately excluding the compact body and stopping short of the RYUKIN text. Regress the fin's luma on a
background estimate across the polygon's pixels: a positive slope is transmission and the slope is the transmission.
Two background estimates, because either alone is biased: NEAREST (each fin pixel takes the luma of the nearest pixel
outside the polygon, which preserves local texture) and DIFFUSE (200 mean iterations seeded from the boundary, which
smooths away the variation the test depends on and is therefore the conservative one).

THE FIN IS BIMODAL, which is the signature of two materials rather than a gradient. Luma histogram over the polygon:
  0.00-0.08   634 px      0.08-0.17  24,283 px      0.17-0.25   278 px      0.25-0.33   200 px
  0.33-0.42   176 px      0.42-0.50   198 px         0.50-0.58   313 px      0.58-0.67  7,234 px
  0.67-0.75 1,190 px      0.75-0.83    16 px         0.83-0.92    12 px
So an opaque mass at 0.08-0.17 and a light membrane at 0.58-0.75 with a trough between them. Ray to membrane contrast
is about 0.12 against 0.70 in luma, roughly six to one.

TRANSMISSION, membrane pixels only (luma above 0.25, which excludes the dark rays and any body sliver):
  NEAREST  n 9,617  background spread 0.092  slope +0.415  se 0.075  95% CI [+0.267, +0.563]
  DIFFUSE  n 9,617  background spread 0.098  slope +0.251  se 0.071  95% CI [+0.113, +0.390]
  at luma above 0.35: NEAREST +0.322 [+0.141, +0.502], DIFFUSE +0.222 [+0.079, +0.365]
Both estimators agree in sign and magnitude and every interval excludes zero, so THE REFERENCE'S MEMBRANE TRANSMITS
ROUGHLY A QUARTER TO TWO FIFTHS OF WHAT IS BEHIND IT, bracketed at 0.22 to 0.42.

THE FIRST RUN OF THIS TEST WAS INVALID AND ITS NUMBERS ARE NOT USED. With the whole polygon including the dark rays,
the two estimators read +0.370 and +1.392 - a transmission above 1, which is impossible - because the diffusion
background is biased where the fin is dark. Excluding the rays is what makes the two agree, and their agreement is
the reason to believe the membrane-only numbers rather than either one alone.

CAVEATS THAT TRAVEL WITH IT. The polygon is hand-placed, the background estimates are crude, and the background's
spread inside the membrane subset is only 0.08 to 0.10, so the regression rests on a narrow range of background
luma. It is a slope from one frame, not a transmission spectrum, and it says nothing about how transmission varies
across the fin from peduncle to tip.

WHAT IT MEANS FOR THE BUILD. The interior needs two materials, not one graded one: opaque rays at about 0.12 of the
body's luma and a membrane at about 0.70 that lets a quarter to two fifths of the background through. Adding
translucency to a single uniform fin would be the wrong shape.

RULE, BESIDE THE OTHERS: A PHYSICAL BOUND IS THE CHEAPEST VALIDITY TEST THERE IS. A transmission above 1, a taper of
-0.3, a share above 100 per cent - any of those invalidates a run on sight and needs no reference to compare against.
The slope of +1.392 in the first whole-polygon run was caught by exactly this and by nothing else.

EROSION SWEEP ON THE TAIL POLYGON, the check that the polygon's boundary was not leaking. Any pixel inside the polygon
that lies in open water has fin luma equal to background luma and contributes a slope of exactly 1, which biases the
estimate up; the water at 0.6-0.7 overlaps the membrane at 0.58-0.75, so the regression cannot separate them by luma.
Eroding by 3, 6, 9 and 12 px and re-running, membrane pixels only:
  erode  px    | NEAREST slope [95% CI]        | DIFFUSE slope [95% CI]
     0  34,534 | +0.415 [+0.267, +0.563]       | +0.251 [+0.113, +0.390]
     3  32,606 | +0.417 [+0.263, +0.571]       | +0.228 [+0.105, +0.352]
     6  30,734 | +0.422 [+0.267, +0.577]       | +0.232 [+0.107, +0.357]
     9  28,914 | +0.430 [+0.270, +0.590]       | +0.256 [+0.129, +0.384]
    12  27,145 | +0.441 [+0.277, +0.605]       | +0.259 [+0.129, +0.389]
STABLE, AND IN THE WRONG DIRECTION FOR A LEAK: a boundary leak would pull the slope DOWN as the boundary is removed,
and instead it rises slightly, from 0.415 to 0.441, with every interval overlapping. So the boundary was not
contributing and the interior value is the number: transmission 0.22 to 0.44 of the background, from two estimators
with different biases agreeing in sign and magnitude.

WHY THE SLOPE RISES UNDER EROSION, recorded so a later pass does not read it as an anomaly. The fin's rays fan out and
their tips converge at the outer edge, so the outer band of the polygon is RAY-RICH and slope-poor. Eroding removes
ray-dense edge, the membrane's share of the sample rises, and the slope rises with it. Six per cent over 12 px of
erosion is the size that effect should be, and it is anatomically right rather than suspicious.

THE LOBE PROFILE OF THE REFERENCE'S TAIL IS NOT AUTOMATICALLY MEASURABLE, and the measurement that establishes that is
the same one that makes the transmission test work: the membrane's luma sits at 0.58 to 0.75 while the open water's
median is about 0.68, so the two OVERLAP and no threshold separates the membrane's outer edge from the water it is
seen against. The bimodality that makes the two-material reading possible is between the RAYS and the membrane, not
between the membrane and the water. So lobe count, notch depth over lobe length and tip radius of curvature on the
reference need a HAND-TRACED outer outline, the same way the transmission polygon was hand-placed, and they should be
taken that way rather than from a threshold that would be measuring the water.
OUR OWN TAIL is fully measurable by threshold, since the whole tail is dark: a radial sweep from the body centroid
gave 6 lobe peaks and a median notch depth ratio of 0.332, but that sweep also returned a zero radius on one ray and
used the body centroid rather than the peduncle, so it is recorded as an indication and not as a number.

THE HAND TRACE OF THE REFERENCE'S TAIL, its resolution, and why the first trace is not a lobe profile.
TRACED AT: a 3x zoom of the region x 100-480, y 380-700, with a grid every 10 original px labelled in original
coordinates. THE BOUNDARY IS LOCATABLE TO ABOUT ONE GRID SQUARE, so every traced point carries +-4 original px, and
any ratio taken from two radii carries about +-0.037.
THE TRACE: 34 points around the fan's visible outer boundary, centroid (313,498), radii 75 to 215 px.
ITS OUTPUT: 4 lobe peaks at -167, -49, -1 and +49 degrees and a median notch depth ratio of 0.531.
WHY THAT IS NOT THE LOBE PROFILE. The loop includes the BODY JUNCTION. The minimum radius, 75 px at 125 degrees, is
the body's own edge rather than a notch between two lobes, and two of the four "notches" sit on that same side. A
loop that closes across the peduncle measures the body's silhouette against the fin's, and it over-reads notch depth
- which is why it reports 0.531, deeper than our own sawtooth's 0.332, when the eye reports the opposite.
THE VALID TRACE covers only the fin's FREE EDGE - the outer boundary that is not shared with the body - with the
centre at the peduncle rather than the centroid. That is the trace to take, and the resolution above is what its
numbers will carry.

SECOND ATTEMPT AT THE FREE-EDGE PROFILE, ALSO WITHDRAWN, and the reason is a property of the trace rather than of the
tail. Restricting to the free edge (27 points from the top junction around the left and the bottom to the right
junction) and putting the centre at the peduncle, assumed at (370,444) from the midpoint of the two junctions, gives
a radial profile that jumps between adjacent angles: 220, 196, 121, 172, 143, 98, 75 px within a few degrees, and
"peaks" at 64 and 69 degrees with a "notch" at 66 degrees between them. That notch is an artefact of uneven point
spacing around the arc, not a scallop: where the traced points bunch up, the angular ordering is unstable and the
local maxima it produces are the sampling, not the shape. Reported ratio 0.385 means nothing.
THE CORRECT METHOD IS AN ANGULAR SWEEP, not a polyline: for each 5 degree step around the free edge, read the radius
off the 3x zoom at that angle, so every sample is one point per equal angle and the profile cannot be dominated by
where the hand happened to put points. That is the trace to take, at the same +-4 px per reading.

WHAT IS SETTLED WITHOUT THE NUMBER, from the zoomed trace and agreed: the reference's free edge is a SMOOTH SWEEP
with shallow scallops a handful of grid squares deep - on the order of 10 to 20 px against a 215 px radius - so our
sawtooth is the wrong SHAPE CLASS rather than slightly too spiky. Also carried from the trace: the rays read as fine
darker lines running the length of the membrane rather than as separations between lobes, and the membrane has
places thin enough to show the background cleanly. Both are the two-material reading arriving from a second
direction, independently of the transmission slope.

RULE, AND IT APPLIES TO EVERY SHAPE MEASURE TAKEN FROM A HAND TRACE: A POLYLINE'S SAMPLING DENSITY BECOMES ITS
SPECTRUM. Tracing by hand and then reading local maxima measures where the hand moved slowly - the peaks are the
sampling and the notches are where it bunched. Equal-angle sampling removes the variable, so any lobe count, notch
depth or tip radius taken from a hand trace must come from one point per equal angle, never from a freehand polyline.

TONIGHT'S FOUR WITHDRAWALS, for the pattern rather than the list: two instruments measured the scene instead of the
object (the whole-box translucency ratio and the automatic membrane mask, whose water level ran 0.789 against 0.688);
one was a physical impossibility caught by the bound alone (a transmission slope of 1.392); and one was the sampling
measuring the hand (the freehand free-edge profile). Every one of them would have been a plausible number.
### Dec 13 06:5x - the tail's rim: serration to scallop, with a failed variant recorded in between

WHERE THE SERRATION CAME FROM. proc.gdshader's striation cutout, one line: a threshold swinging on sin(vA*95) and
sin(vA*17) - about 15 and 3 cycles around the fan - with a 0.15 peak-to-trough swing in vB and a 0.05-wide smoothstep.
At 1:1 that is a comb of 25 to 30 small teeth along the rim, which the 4x crop shows plainly. fin.gdshader is not
involved: the fish is ProcFish.build() and every fish mesh carries proc.gdshader, so fin.gdshader's own header
comment saying it is unused is correct about the render even though main.gd still assigns it on the procedural path
that the model build bypasses.

TWO INSTRUMENTS BESIDE EACH OTHER, because neither alone can tell a scallop from a blur:
  PERIMETER / HULL PERIMETER, scale-invariant edge roughness. Ours 1.879 with the comb, 1.745 with the cutout
  switched off (FT_NOCUT), 1.579 on the reference's dark mass. The reference number is NOT a like-for-like target -
  its mask is the dark body plus dark fin parts, not the whole fan - and is quoted only as a direction.
  RIM 10-90 WIDTH from tools/fish_edge.py, the sharpness instrument already calibrated. Ours 1.83 px at 1.41 per cent
  of fish width, the reference 2.26 px at 0.67 per cent. So our rim was ALREADY twice as soft as the reference's in
  relative terms, and the rim was never the fish's problem.

VARIANT 1, FAILED AND KEPT IN THE RECORD: low frequency (28 rad, about 4.5 cycles), shallow (0.065 peak to trough),
and a WIDE 0.13 smoothstep. Roughness fell 1.879 to 1.649 as predicted, and the 4x crop shows a featureless blurred
rim with no scallop structure at all. The rim's own 10-90 width went 1.83 to 2.04 px, 1.41 to 1.59 per cent. THE
ROUGHNESS METRIC FELL BECAUSE THE EDGE WAS BLURRED, NOT BECAUSE IT WAS SCALLOPED - it cannot tell those apart, which
is exactly why the sharpness instrument has to be run beside it. Reverted.

VARIANT 2, KEPT: same frequency and depth, transition narrowed to 0.025 so the scallop is cut hard.
  perimeter/hull      1.879 -> 1.686   (predicted below 1.80, held)
  mask area           11,553 -> 12,382 px   (predicted to rise, held; the no-cut control is 13,100)
  rim 10-90 width     1.83 -> 1.89 px, 1.41 -> 1.43 per cent of fish width   (predicted to fall below 1.83: FAILED,
                      it rose by 0.06 px, which is inside the p25-p75 spread of both measurements)
  LOOKED AT IT: the comb is gone, the rim is defined rather than blurred, and a broad shallow scallop shows at the
  lower left. This is the shape class the reference trace settled.
So two of three predictions held and the third failed inside its own spread; the visual check is what separates
variant 2 from variant 1, and both of them satisfied the roughness number.
### Dec 13 07:0x - the fan becomes two materials: membrane that transmits and scatters, rays that do not

THE OLD ASSUMPTION WAS WRITTEN INTO THE SHADER AND THE MEASUREMENT CONTRADICTS IT. The comment beside the alpha line
argued "a black fish in water is nearly opaque to a viewer looking at it against a lit background" and set the dark
arm's alpha to 0.985. The reference's fan, measured on f_004 with a hand-placed polygon and two background
estimators, is bimodal at 0.08-0.17 and 0.58-0.75 luma with a trough between, and its membrane transmits 0.22 to
0.44 of what is behind it. Ours was a flat opaque shape at a median of 0.053.

WHAT WAS CHANGED, in proc.gdshader only, both terms gated on uDark so the pale fish is untouched:
  1. the gaps between rays lose alpha toward the tip: alpha *= mix(1.0, 1.0 - 0.80*(1-ray2), uDark*smoothstep(0.15,1,vB))
  2. the membrane gains its own brightness: emis += vec3(0.62,0.60,0.66) * (1-ray2) * smoothstep(0.20,1,vB) * 0.55
BOTH are needed and the first one alone proved it: transmission alone cannot reach the reference's membrane, which
sits at 0.58-0.75 luma while transmitting only 0.22-0.44 of 0.70 water - it is brighter than transmission allows, so
the membrane scatters as well as passes light. A thin fin does both.

MEASURED, same seed, same frame, fan polygon, pixels below 0.62 luma:
                        fan px   median   share below 0.20   share at or above   p90     p99
  before                 11,396    0.053          92.5%              7.5%          0.143   0.573
  transmission 0.55      11,344    0.061          87.1%             12.9%           -       -
  transmission 0.80      11,285    0.069          81.5%             18.5%           -       -
  plus scattering        11,185    0.120          69.4%             30.6%          0.436   0.604
THE PREDICTION AT EACH STEP WAS THAT THE SHARE AT OR ABOVE 0.20 WOULD PASS 20 PER CENT. It failed at 0.55 (12.9) and
at 0.80 (18.5), and only passed once the scattering term was added (30.6) - which is what established that
transmission was the wrong single mechanism rather than the wrong amount.

WHAT IS STILL SHORT, stated so the next pass does not read this as finished: our light mode is 0.30 to 0.45 luma
against the reference's 0.58 to 0.75, so the membrane is dimmer than it should be, and our distribution is
continuous rather than two clean modes because the four layered fan sheets composite through each other. The rays
also run at about 11 cycles around the fan and are regular, where the reference's are finer and irregular; at 1:1 the
regularity is the thing most likely to read as artificial.
### Dec 13 07:1x - ray period broken, rays branch, rim scalloped per ray, and a regression of my own found and scoped out

A REGRESSION I INTRODUCED, FOUND BEFORE IT SHIPPED. The transmission term added in the previous entry was gated on
uDark alone, so it applied to EVERY fin. The pelvic and pectoral fins are thin enough that a gap alpha of 0.2 is
see-through, and they turned into combs of separated teeth - which is one of the three combs reported from the frames.
Scoped to vFid < 1.5, the caudal fan, which is the only fin the transmission was measured on. Both new terms carry it.

THREE CHANGES, all in proc.gdshader:
1. PERIOD BROKEN. The ray phase gains a low-frequency warp, 0.22*rf*(0.6*sin(2*vA) + 0.4*sin(4.7*vA)), whose slope
   varies the local period around the fan so no two gaps are equal.
2. RAYS BRANCH. A second component at double the frequency fades in past vB 0.60, so past two thirds of the way out a
   ray becomes two - the feature of a betta's fin this build had none of.
3. RIM SCALLOPED AT THE RAY PERIOD. The rim cut's threshold now dips on (1-ray2), one shallow dip in the membrane
   between each pair of rays, instead of the 4.5-cycle wave that read as a smooth arc.

WHAT I COULD NOT MEASURE, and it is the honest core of this entry. Two instruments were built to test whether the
period was actually broken and NEITHER DISCRIMINATES:
  - ray spacing along an arc: 6 rays in both frames, gap CV 0.297 before and 0.417 after, on FIVE gaps - too few
    samples to carry a claim.
  - autocorrelation of the arc profile: peak at lag 8 samples, the smoothing scale of 1.38 degrees, at 0.969 in BOTH
    frames. It is measuring the smoothing, not the rays.
  - and the arcs were crossing fan AND water (max luma 0.88 on an arc through the fan), which is why the profile is
    dominated by the fan's boundary rather than its rays. Restricting to the contiguous run inside the fan found 7
    rays before and only 3 after, so the instrument declines on the new frame.
So the before-frame's gaps were ALREADY irregular, 3.7 to 12.5 degrees, because the old ray already carried two
frequency-modulation terms. The regularity in the frames is a visual impression of uniform THICKNESS AND CONTRAST,
which none of these statistics captures. The claim that the period is broken therefore rests on the code and the 4x
crop, not on a number, and is recorded that way.
WHAT A VALID MEASURE WOULD NEED: the ray contrast sampled perpendicular to each ray, inside the fan only with the
fan's own mask defining the domain, and a statistic on ray WIDTH and DEPTH rather than on gap positions.
### Dec 13 07:2x - the geometry-based ray probe, the dorsal that is not there, and two contrast attempts reverted

THE INSTRUMENT, tools/ray_probe.py, built before any further fin change. Its domain comes from the GEOMETRY, not from
a luma threshold: FT_FIDDBG paints each fin by id with alpha forced to 1, and FT_UVDBG writes (vA, vB) to red and
green, so every fin pixel carries the fin it belongs to and its own position along the fin and out from the base. The
probe bins pixels by vB and reads luma against vA inside each bin, reporting ray width and ray-to-membrane contrast
per decile of vB. The render commands are in the docstring.

WHAT IT SAYS ABOUT THE CURRENT CAUDAL (vB deciles, contrast = membrane p85 minus mean ray luma):
  0.00-0.12  0.024     0.12-0.25  0.091     0.25-0.38  0.058     0.38-0.50  0.040
  0.50-0.62  0.096     0.62-0.75  0.188     0.75-0.88  0.308     0.88-1.00  0.445
  inner (vB<0.5) 0.054   outer (vB>=0.6) 0.314   RATIO 5.82
  ray width 0.0266 vA units inner, 0.0130 outer
So our contrast RISES outward by 5.8x. That is the number behind "black blades on a pale ground", and it is the thing
the build has to change if the fin is to read as a sheet with ribs.

THE DORSAL FIN IS NOT IN THE RENDER AT ALL. In the FT_FIDDBG frame the caudal carries 16,318 px, the pectoral 576, the
anal 461, the pelvic 165 and the DORSAL ZERO. procfish.gd builds a dorsal at fid 2 with a real grid, so the mesh
exists; it is not reaching the frame, and the comb above the moor's back is the caudal fan's upper sheet, painted red
in the same dump. Two consequences: the worst comb in the picture is the caudal's own upper sweep and is treated by
the same terms as the rest of the fan, and a dorsal fin the build believes it has is invisible - which is a separate
defect worth its own unit.

TWO CONTRAST ATTEMPTS, BOTH REVERTED.
  attempt 1: pull ray2 toward mid-grey with vB, prediction outer contrast below 0.12 and ratio below 2.
             result outer 0.314 -> 0.261, ratio 5.82 -> 4.89. FAILED.
  attempt 2: add emission to the ribs toward the tip, prediction outer below 0.12, ratio below 2.5.
             result outer 0.261 -> 0.224, ratio 4.89 -> 4.19. FAILED.
  WHY, and it is the useful part: the contrast is not carried by the ray modulation. It is carried by the membrane
  reaching water brightness (0.84 at the outermost decile) while the ribs stay opaque, and no modulation depth change
  can close a gap whose two ends are "transparent" and "opaque black". Closing it needs the ribs themselves to lose
  opacity toward the margin, which is a different mechanism from either attempt.
AND THERE IS NO REFERENCE CURVE TO COMPARE IT TO. A photograph has no (vA, vB), so the same probe cannot be run on
f_004: the reference's per-decile contrast is unmeasured, and "the ribs should fade by the outer third" is design
intent read off the picture rather than a number this lane holds.
### Dec 13 07:3x - rib alpha fades toward the margin (ratio 5.82 to 3.76, short of the target) and the dorsal: cause not found

THE MECHANISM THE PROBE LEFT STANDING. Contrast is not carried by the ray modulation; it is carried by the membrane
reaching water brightness while the ribs stay opaque. So the ribs themselves lose alpha toward the margin:
  alpha *= mix(1.0, 0.10, ray2 * smoothstep(0.45, 1.0, vB) * step(vFid, 1.5))
MEASURED WITH tools/ray_probe.py, same seed and frame:
  rib alpha      outer contrast   ratio to inner (0.053)   outermost membrane   outermost rib
  none                  0.314             5.82                   0.835               0.390
  0.30                  0.232             4.34                   0.856               0.572
  0.10                  0.200             3.76                   0.864               0.620
THE TARGET WAS A RATIO BELOW 2 AND IT IS NOT MET. What the numbers say about why: the membrane in the outermost decile
sits at 0.86, which is BRIGHTER than the open water at about 0.70, so the ribs would have to glow to close a gap whose
membrane end is above the background. A fourth attempt reduced the scattering emission from 0.55 to 0.30 to bring the
membrane back into the reference's measured 0.58-0.75 band and the membrane did not move - 0.863 - so its brightness is
not coming from that term at all, and that attempt was reverted as inert.
WHAT THAT LEAVES: the outer membrane's brightness comes from the transmission alpha plus the four layered fan sheets
compositing through each other, not from the scattering term. Chasing the ratio further means attacking the sheet
stack, not the ribs, and that is the next question rather than another parameter.

THE DORSAL FIN: THREE HYPOTHESES ELIMINATED, NO CAUSE FOUND, and it is recorded as unresolved rather than guessed.
  the mesh exists - procfish.gd builds it at fid 2 and a bounds print gives lo (-0.28, 0.0995, -0.036) hi
  (0.143, 0.389, 0.036) with 231 vertices per sheet, and the whole-fish AABB (1.30 x 1.16 x 0.44) contains it
  it is not hidden by the body - hiding the body with FT_HIDEBODY leaves zero green pixels
  it is not hidden by the caudal fan - disabling the fan's four sheets leaves zero green pixels
  moving it to z +0.12 and to z -0.12 changes nothing
  and the FT_FIDDBG dump paints zero pixels green, while an encoding of vFid as a red LEVEL finds about 1,100 px
  somewhere in the 2.0-2.5 band, which I could not localise because the post layer's own colour contaminates the
  level read
So the honest statement is that the dorsal's pixels do not appear where the dump says they should and I have not
established why. What is certain is that the comb above the moor's back, the one that reads as the worst in the
frame, is the CAUDAL fan's upper sheet - it is painted red in the same dump - and is therefore already covered by the
caudal terms.
### Dec 13 07:0x - THE FIN ID NEVER REACHED THE SHADER: every fin was the caudal, and the dorsal was drawn all along

THE DEFECT. procfish.gd writes each fin's id into the vertex colour's blue channel as Color(b, a, fid, 1.0) with fid
2.0 for the dorsal, 3.0 pectoral, 4.0 pelvic, 5.0 anal. An 8-bit vertex colour CLAMPS AT 1.0, so every fin arrived in
the shader as vFid = 1.0. Measured directly: after commit, the mesh's ARRAY_COLOR blue channel ranges min 0 max 1 over
5,052 vertices - ids above 1 do not survive the commit.
WHAT THAT MEANT, and it is worse than a debug problem: every per-fin term in proc.gdshader was dead. rf was 70 for
every fin instead of 70/36, the rim cut's vFid < 2.5 covered everything, and the transmission terms I scoped to
vFid < 1.5 in the previous unit were NOT scoped at all - that scope was a no-op on the day it was written, and the
pelvic combs that disappeared between those two builds went away because of the ray period warp, not the scope. The
scope works now.
THE DORSAL WAS NEVER MISSING. Disabling its geometry changes 19,727 pixels of the beauty frame in the region
x 56-379, y 429-629; the FT_FIDDBG dump could not show it only because it was painted the caudal's red.

THE FIX, two lines: procfish writes fid/8.0, the shader reads COLOR.b * 8.0. Checked on the fid dump:
  caudal    14,102 px   x 51-353  y 459-629
  DORSAL     1,779 px   x 99-308  y 450-501     <- a compact band above the fan, where a dorsal sits
  pectoral     740 px   pelvic 377 px   anal 790 px
CONTROL THAT THE FIX DID NOT DISTURB THE CAUDAL: it was already fid 1, and its probe numbers barely moved - ratio
3.76 before the fix, 3.70 after.

AND THE DORSAL IS THE WORST COMB, now measurable on its own terms:
  caudal   inner contrast 0.055  outer 0.204  RATIO 3.70   ray width 0.0253 -> 0.0164
  dorsal   inner contrast 0.020  outer 0.232  RATIO 11.46  ray width 0.0405 -> 0.0208
The dorsal's ribs go from nearly invisible at the base to 0.23 of contrast at the margin - a harder comb than the
caudal ever was, and it now has its own number to be held to.

### Dec 13 07:1x - the encoding rule, the invalidation, and a dorsal attempt that failed and was reverted

RULE, WHERE THE ENCODING LIVES AND HERE: ANY VALUE ENCODED INTO AN 8-BIT CHANNEL MUST HAVE ITS RANGE ASSERTED AFTER
UPLOAD, BEFORE ANY MEASUREMENT IS TRUSTED. procfish.gd now checks the mesh's ARRAY_COLOR blue channel on every build
and pushes an error if it leaves 0..1, printing "FIN ID RANGE OK: blue 0 to 0.625 over 5052 vertices" when it is
right. That is the one-line check that would have caught the fin-id defect on the day it was written.

EVERY PER-FIN NUMBER MEASURED BEFORE 8b3f06c IS MARKED INVALID, kept rather than deleted, and the reason is the same
for all of them: every fin was arriving in the shader as vFid 1.0, so any statement about a fin's ray frequency, rim
cut, contrast or scope before that commit is a statement about the CAUDAL APPLIED TO a fin. This covers:
  - the dorsal "carries zero pixels in the fid dump" and every conclusion drawn from it
  - the pelvic and pectoral combs attributed to the transmission term, and the vFid < 1.5 scope that was a no-op
  - the ray_probe's "caudal" numbers before 8b3f06c: they are the caudal's only because the caudal is what everything
    was painted as. They survive the fix (3.76 to 3.70) and that is the control.
WHAT SURVIVES UNCHANGED: the caudal's own probe numbers, the transmission measurement on f_004, the rim roughness and
sharpness work, and every blossom measurement - none of those depend on vFid.

THE DORSAL'S RIB FADE WAS TRIED AND FAILED, and the reason is a mechanism worth keeping. Extending the caudal's rib
alpha fade to the dorsal was predicted to bring its outer contrast below 0.10 and its ratio below 4. Measured: rib luma
rose 0.179 to 0.237 in the 0.75-0.88 decile, the membrane rose 0.482 to 0.525 with it, and the ratio went 11.46 to
12.61 - slightly WORSE. Reverted.
WHY: the dorsal's ribs sit against the DARK BODY at their base and against water only at the margin, so reducing their
alpha does not lighten them the way it lightens the caudal's ribs against water. The ratio is backdrop-dependent, and
comparing a fin whose backdrop is the body with one whose backdrop is water compares two different measurements.
Getting the dorsal to the caudal's 3.70 needs a mechanism that accounts for its backdrop, not the caudal's lever
applied again.

### Dec 13 07:2x - additive rib light: works on the caudal, does nothing for the dorsal

THE ARITHMETIC, which is why the previous pass failed. Contrast between rib and membrane at a given vB is
rib_alpha * (rib colour - backdrop). At the base the backdrop is the dark body, so a dark rib reads 0.020; at the
margin the backdrop is pale water and the same rib reads 0.232. The ribs are not fading - they are the same ribs seen
against two backdrops, and no alpha change can make a dark rib visible against a dark body by darkening it further.
An ADDITIVE term is backdrop-independent by construction, and a ray catching light along its length is what a real fin
looks like.
  emis += vec3(0.58,0.56,0.62) * ray2 * smoothstep(0.40, 1.0, vB) * 0.90     (uDark arm only)
TARGET, as flatness rather than a ratio between fins: the margin's rib-to-membrane contrast within a factor of two of
the base's.
MEASURED:
  caudal   inner 0.055  outer 0.204 -> 0.148   RATIO 3.70 -> 2.73     IMPROVED
  dorsal   inner 0.023  outer 0.232 -> 0.255   RATIO 11.46 -> 11.10   NO CHANGE, and the outer contrast rose
LOOKED AT IT: the caudal's rays now carry light along their length and dissolve into the veil at the margin, the
closest this fin has come to the reference's lit, silky membrane.
THE DORSAL IS UNEXPLAINED AND IS RECORDED AS UNEXPLAINED. Its outer contrast rose by 0.023 while its rib luma rose, so
something else in its path rose faster, and the caudal's scattering term is gated to vFid < 1.5 so it cannot be that.
Until it is found, the dorsal's flatness number is not a measurement to tune against.

### Dec 13 07:3x - the A/B, and a full audit of every vFid gate

THE A/B, one variable, one render. The additive rib light zeroed and the dorsal re-measured:
  dorsal   outer 0.232   ratio 11.46     <- EXACTLY its value before the term existed
  caudal   outer 0.204   ratio 3.70      <- likewise
So the term WAS reaching the dorsal. The answer is the first of the two Main named, but the cause is neither: it is
NOT a gate bug and NOT something else moving in the same build.

THE CAUSE IS THAT THE LINE HAD NO GATE AT ALL. Every other term in this shader is scoped on vFid; the additive rib
light was written without a scope, so it applied to every fin including the dorsal, and on the dorsal it raised the
membrane slightly more than the ribs, which is why its outer contrast went UP rather than down.
It is now gated to the caudal, where it was measured to help: caudal 2.73 kept, dorsal back to 11.46, both re-measured
after the gate.

THE FULL AUDIT, since Main asked for it printed. vFid is read from COLOR.b in exactly one place, line 34, as
COLOR.b * 8.0, and every fragment-side use reads that multiplied varying. There is no raw-channel comparison anywhere.
  line 42 / 74   fin = step(0.5, vFid)              body against fin                 correct
  line 50        tailw = (vFid < 1.5) ? 1.6 : 1.0    caudal only                      correct
  line 139       rf = (vFid < 1.5) ? 70 : 36         caudal 70, every other fin 36    correct
  line 202       transmission, step(vFid, 1.5)       caudal only                      correct
  line 214       rib alpha fade, step(vFid, 1.5)     caudal only                      correct
  line 232       rim cut, vFid < 2.5                 caudal and dorsal                correct
  line 247       scattering emission, step(1.5)      caudal only                      correct
  line 255       additive rib light                 WAS UNGATED - now step(1.5)      FIXED
  lines 268-272  fid dump colour bands               all five fins                   correct
  line 274       hide body, vFid < 0.5               body only                        correct
Ten gates, nine of which were always right, and the one that was wrong was the newest line in the file.

### Dec 13 07:4x - the scope table is in the shader, and the dorsal's own rib light failed too

THE TABLE IS COMMITTED IN proc.gdshader, above fragment(), with every per-fin term, its line number and its scope, the
single place vFid is read from COLOR.b, and the reason the id lives in 0..1. Comment-only: the frame is BIT-IDENTICAL
before and after (c7571ed0710a3f40...), which is also the check that a table edit cannot change the render.
Main's point stands and is recorded with it: the table should have come BEFORE the measurement, not after. A term added
without a row now shows up in the diff as a term with no row.

THE DORSAL'S OWN RIB LIGHT, WITH ITS ROW ADDED FIRST, ALSO FAILED. Same mechanism as the caudal's, its own coefficient
(2.20 against the caudal's 0.90), predicted outer contrast 0.232 -> below 0.10 and ratio 11.46 -> below 4.
  measured   outer 0.232 -> 0.361   inner 0.020 -> 0.038   ratio 11.46 -> 9.45
The ratio fell only because the inner contrast rose; the outer rose by more than half. The additive light raises the
probe's p85 ("membrane") as well as its minima, so on the dorsal it steepens the profile instead of flattening it.
Reverted, row removed.
WHAT THAT MEANS FOR THE NEXT ATTEMPT: the probe's membrane estimate is a percentile of the same luma field the term is
adding to, so a term that raises the ribs cannot be evaluated by a statistic that also rises with them. Either the
membrane needs its own definition that excludes the ribs, or the dorsal needs a mechanism that lowers its membrane
rather than raising its ribs. Two failed attempts on the same fin say the measurement comes before the third.

### Dec 13 07:0x - the split rebuilt from UV geometry: the caudal has no rib contrast at all

THE OLD PROBE IS WITHDRAWN, NOT CORRECTED. It called the "membrane" the 85th percentile of the same luma field the term
under test was adding to. The new instrument, tools/ray_split.py, calls a pixel RIB or MEMBRANE from the fin's own
(vA, vB) and fid, using the shader's ray2 formula replicated in Python, before any luma is read. Membership is a
function of geometry, so no lighting term can move it.

WHICH SIDE IS THE RIB WAS SETTLED WITH AN ALPHA DUMP, because the first run of the split came back with the ribs
DARKER than the membrane on both fins - the opposite of the shader's own alpha, mix((0.78 + 0.22*ray2), ...). The
formula was not the problem; the dump was. FT_UVDBG wrote ALPHA = alpha, so wherever the fin was transparent the water
showed through and the UV of exactly the membrane pixels arrived mixed with the backdrop. With the UV dump forced
opaque, mean alpha where ray2 > 0.75 against where ray2 < 0.25:
  caudal   0.546 against 0.468      dorsal   0.828 against 0.767
Higher alpha where ray2 is high: ray2 near 1 is the rib. The dump is fixed in the shader, with a comment.

MASK INVARIANCE, the check Main required before any dorsal tuning. Masks hashed from the UV dump of two separate
builds, one with the caudal additive light at 0.90 and one at 0.00:
  caudal  rib 6eaed03f785a93c5  membrane c11aed07cdcd5055    identical in both builds
  dorsal  rib 01aa6da50d49a46a  membrane fd08455dd9b5dada    identical in both builds
WHAT THE HASH DOES NOT PROVE: that the populations are the right ones. The corrupted dump above also hashed
identically twice, because it was corrupted the same way twice. Invariance is necessary and not sufficient, and the
definition needed the independent physical check (alpha) to be trusted.

THE NUMBERS. Frame f_15.10, 412x915, FT_SEED=7 FT_MODE=0 FT_WARP=903. Caudal 14102 px (rib 28.2%), dorsal 1779 px
(rib 28.1%). Rib/membrane luma ratio per vB band, additive light at its committed 0.90:
  caudal  1.026  0.985  1.036  1.030  1.023  0.979    flatness inner 1.016 outer 1.001
  dorsal  1.166  1.010  1.435  0.831  0.750  0.755    flatness inner 1.203 outer 0.752
THE CAUDAL HAS NO RIB CONTRAST. Every band is within 2 to 4 per cent of 1.00. The ribs are in the geometry - the mask
finds them, and the overlay shows them as clean stripes - and they carry almost no luminance difference. So the rib
work of the last three commits (ray period warp, per-ray rim scallop, rib alpha fade "5.82 to 3.76", additive rib
light "3.70 to 2.73") was tuned against a statistic that was tracking the fin's overall luma gradient, not its ribs.
Those ratios are not wrong as measurements of something; they are measurements of the wrong thing, and every one of
them is marked superseded here rather than deleted.
THE DORSAL DOES HAVE STRUCTURE, and it INVERTS: 1.435 at mid-length where the rib is brightest, then 0.831, 0.750,
0.755 at the outer third where the MEMBRANE is the brighter of the two. That inversion is the dorsal's visible defect
and it is the first number in this lane that is about the ribs it names.

THE ADDITIVE RIB LIGHT IS A UNIFORM BRIGHTENER, NOT A RIB LIGHT. On the caudal, 0.00 against 0.90:
  rib 0.4992 -> 0.5347 (+0.0355)   membrane 0.5262 -> 0.5567 (+0.0305)   ratio 0.949 -> 0.960
Both populations rise together and the ratio barely moves. Its row in the scope table calls it a "backdrop-independent
rib light"; what it does is lift the whole caudal by about 0.03. The dorsal is unchanged to four decimals between the
two builds, which is also the control that its gate holds and that the render is deterministic.

WHAT THIS INSTRUMENT CANNOT SEE YET. (1) The caudal mask spans BOTH fish in frame, so its numbers pool a pale fish and
a dark one; the per-fish split is not in this entry. (2) About 20 per cent of fin pixels fall between the thresholds
and are in neither set. (3) The replicated ray formula is least trustworthy at the rim - the mask's outer band is not
stripe-shaped there - so the dorsal's outer-two-band numbers are the ones most exposed to formula drift. (4) Rib share
lands at 28 per cent, inside the 25 to 45 guard band but at its low end.

### Dec 13 07:2x - the split is now the shader's own ray2, per fish; the pooled number was not hiding an opposite pair

THE REPLICA IS RETIRED AND THE EARLIER SPLIT IS WITHDRAWN A SECOND TIME. Two independent faults, both measured.
  1. vertex() sets vA = COLOR.g and vB = COLOR.r, and procfish fills those with the parametric grid (a, b). vUV = UV
     is a DIFFERENT parametrisation used for texture lookups. The dump the first split read was (vUV.x, vUV.y), so the
     replica was computing the ray pattern from the wrong pair of numbers. That is why the mask looked like stripes and
     was not the ribs: a wrong pair of smooth coordinates still produces a stripe pattern.
  2. With the dump corrected to (vA, vB) the replica still failed against the shader: mean error 0.36 out of 1.00,
     correlation 0.16. Cause: vA is dumped as an 8-bit channel, and rf = 70 means 256 levels over 70 ray cycles, which
     is 3.7 samples per cycle. The dump cannot carry vA. The formula cannot be validated from it and does not need to
     be - the shader can simply be asked.

THE INSTRUMENT NOW. FT_RAYDBG renders red = ray2 (the same variable that shades the fin) and green = uDark, the per
instance fish identity. RIB is ray2 >= 0.5, GAP is ray2 < 0.5, both named by numbers the renderer computed. Two splits
are reported side by side and neither is preferred: HARD puts each pixel in one population, SOFT weights it by ray2 and
1 - ray2 so the intermediate pixels count instead of being dropped. The ray2 dump is byte-identical between a build
with the caudal additive light at 0.90 and one at 0.00, and the masks hash identically across them:
  caudal  pale rib c67586175bf6 gap 008b4422e2a6   moor rib c9559954331a gap cee1a0059366
  dorsal  pale rib 6933189b1839 gap 2bf8b42ea9c5   moor rib e7f24e68aae2 gap d72e3187bd2e
No lighting uniform enters either mask, which is why it cannot move when a shading term changes.

THE POOLED NUMBER WAS NOT HIDING AN OPPOSITE PAIR. Main's concern was that a pale fish at 1.4 and a dark one at 0.7
would pool to about 1.02 and read as no contrast. Measured per fish, frame f_15.10, rib/gap luma ratio:
  caudal   pale 4443 px rib 40%  HARD 1.013  SOFT 1.012      moor 9659 px rib 37%  HARD 0.937  SOFT 0.953
  dorsal   pale  556 px rib 36%  HARD 1.066  SOFT 1.048      moor 1223 px rib 36%  HARD 0.932  SOFT 0.972
Both fish are within 7 per cent of parity on the caudal, in the same direction, and the two splits agree to 0.016. The
caudal has no rib contrast; it does not have two opposite contrasts cancelling.
BANDS, caudal, HARD / SOFT, denominators 532 1338 2099 2916 3886 3202 px:
  1.004/0.995  0.955/0.982  1.086/1.066  1.056/1.058  1.091/1.084  1.006/0.998
The largest disagreement between the splits is 0.031, so the contrast does not live in the intermediate pixels either.

THE DORSAL STILL HAS STRUCTURE AND STILL INVERTS. Bands, HARD / SOFT, denominators 181 340 397 380 319 161 px:
  1.067/1.135  1.068/1.165  1.027/1.133  1.366/1.244  0.951/0.921  0.675/0.854
Peak 1.366 at vB 0.50-0.67, then below parity at 0.67-0.83 and 0.83-1.00 in BOTH splits. The outer third of the dorsal
is where the gap between ribs is brighter than the rib, and that is the first statement in this lane about the dorsal
that is made of the same pixels the shading acts on.

WHAT COULD STILL MAKE THESE NUMBERS FAIL. The masks are a threshold on an 8-bit ray2, so pixels within 1/255 of 0.5
could fall either way; the caudal has 14102 px and 40 per cent rib, so that is a boundary effect and not a population
effect, but it is not zero. The dorsal's outer band has 161 px, the smallest denominator in this entry. The luma is a
composite over the water backdrop, so a ratio near 1.00 says the two populations are equally bright AGAINST THIS
BACKDROP and not that they are equal in the material.

### Dec 13 07:2x - the caudal's ribs are there and the backdrop is hiding them: 14 per cent of material contrast, 2 per cent in the composite

THE COMPOSITE QUESTION, ASKED PROPERLY. Every ratio before this was measured against the water, and a translucent fin
over a bright backdrop compresses any material contrast toward parity. So the same frame was rendered twice, water and
blossoms hidden, once against black and once against white (FT_BG, main.gd). With the fin's own colour C unchanged and
backdrop B, display = alpha*C + (1-alpha)*B, so:
  BLACK frame  = alpha*C     the fin's OWN contribution, the material's contrast
  WHITE frame  = the composite as the scene sees it
  WHITE - BLACK = (1-alpha)  the fin's transparency, per pixel
CONTROL: an opaque surface must not move between the two. The fish BODY (fid < 0.2) reads 0.0112 luma against black and
0.0112 against white, identical, so the two renders differ only in what is behind the fins.

  fin     fish   BLACK (alpha*C) rib/gap   WHITE composite   (1-alpha) rib/gap   alpha rib/gap
  caudal  both   1.141   (0.2158/0.1891)      1.018              0.935            0.738/0.719
  caudal  pale   1.041                        1.051              1.068            0.654/0.676
  caudal  moor   1.234                        0.878              0.844            0.779/0.738
  dorsal  both   1.349   (0.2214/0.1640)      1.024              0.695            0.887/0.837
  dorsal  pale   1.363                        1.064              0.670            0.740/0.611
  dorsal  moor   1.322                        0.819              0.788            0.953/0.941

THE CAUDAL DOES HAVE RIB CONTRAST: 14 per cent in its own contribution, and 23 per cent on the moor. The 1.02 that four
commits of measurement produced was the composite, not the material. That is why three commits of rib work moved
nothing: they were adding light to a pattern that was already there and being averaged away by transparency.
AND THE SIGN CAN FLIP: the moor's caudal is 1.234 against black and 0.878 against white. A bright enough backdrop does
not merely compress the contrast, it inverts it, which is exactly what a translucent dark fin over pale water does.
THE LEVER IS OPACITY. The caudal's alpha is 0.74 on the ribs and 0.72 in the gaps, and the dorsal's is 0.887 against
0.837 - the ribs are already MORE opaque than the gaps, by a real margin, and that margin is the only part of the
pattern that survives the composite. Any further rib work that raises emission is pushing on the side the backdrop
discards. The next change should be to the caudal's opacity, and it should be measured with these three numbers, not
with a composite ratio.
WHAT THIS TEST DOES NOT SAY: it isolates the fin over a uniform backdrop. In the real frame the backdrop behind the fin
is the water, whose brightness sits much closer to the white case than the black one, which is why the real-frame ratio
is 1.02 and not 1.14. It also does not say the fin should be opaque - only that opacity, not emission, is what the
rib/gap difference is currently passing through.

### Dec 13 07:3x - widening the opacity difference: the mechanism worked, the prediction was wrong, and the two fish move in opposite directions

THE CHANGE. A last-in-chain alpha term, 1 + 0.30*(ray2 - 0.40), which widens the rib/gap opacity difference and holds
its mean by construction (0.40 is the population mean of ray2). Placed after every other alpha term deliberately, since
two earlier attempts at rib contrast were eaten by later terms in the same chain.
PREDICTION, written into the shader before the render: (1-alpha) rib/gap below 0.85, black-backdrop ratio above 1.30,
WATER-frame composite ratio above 1.05, mean alpha within 0.03 of 0.73.

  caudal, both fish   (1-alpha) rib/gap 0.935 -> 0.860   black 1.141 -> 1.213   water 0.998 -> 0.976   mean alpha 0.728 -> 0.727
  caudal, pale        water 1.013 -> 1.021               black 1.041 -> 1.105
  caudal, moor        water 0.937 -> 0.879               black 1.234 -> 1.323
  dorsal, both        (1-alpha) 0.695 -> 0.556           black 1.349 -> 1.546   water 1.025 -> 0.972
  dorsal, pale        water 1.066 -> 1.080
  dorsal, moor        water 0.932 -> 0.704

SCORECARD: one of four met. The mean alpha held (0.728 to 0.727) and the opacity difference nearly doubled, from 0.019
to 0.041, so the mechanism does what it was built to do. But the black-backdrop ratio reached 1.213 against a predicted
1.30, the (1-alpha) difference reached 0.860 against a predicted 0.85, and the WATER ratio went to 0.976 against a
predicted rise above 1.05.
WHY THE PREDICTION FAILED, and it is the useful part: I predicted the pooled composite would follow the black-backdrop
ratio. It does not, because the two fish move in OPPOSITE directions against water - the pale fish 1.013 to 1.021, the
moor 0.937 to 0.879 - and pooling them cancels the movement to almost nothing. That is the third time in this lane that
a pooled number over two fish has hidden a sign split, after the pooled rib ratio and the pooled contrast.
AND THE SIGN IS PREDICTABLE RATHER THAN SURPRISING: for a bright fin, a thicker rib is brighter than the gap and the
contrast rises. For a near-black fin, a thicker rib is DARKER than the gap, so against a bright water backdrop the same
change pushes the composite the other way. Opacity is the lever for both, but it does not pull both in the same
direction.
KEPT, with the prediction missed and recorded rather than deleted: the term widens the opacity difference with the mean
held, and on the water frame it moves both fish toward the reference's own direction (the reference's moor tail has
rays at 0.08-0.17 luma against membrane at 0.58-0.75, a ray/membrane ratio near 0.2, so darker rays than membrane is
the target and 0.879 is closer to it than 0.937). It is not a regression, and it is not the fix either.
THE NEXT STEP IS PER FISH, not per fin: the moor needs the ray/membrane ratio driven from 0.88 toward 0.2, which means
more contrast than an alpha term of this size can supply, while the pale fish is already at parity and needs the
opposite. One term cannot serve both, and the fish identity is available in the shader as uDark.

### Dec 13 07:4x - the moor's rays are BRIGHTER than its membrane in their own colour, so opacity made it worse

THE CHANGE. Per fish, as Main asked: the outer rib-transparency term scoped to the pale fish (1 - uDark), the k=0.30
widening scoped to the pale fish, and a new last-in-chain term driving the moor's rays to alpha 0.90
(mix(alpha, 0.90, smoothstep(0.60, 0.90, ray2) * uDark)).
PREDICTION: moor caudal water-frame ratio between 0.15 and 0.35, its black ratio above 1.6, pale water ratio unchanged
in 1.00-1.05.
MEASURED:
  pale  caudal  water 1.021 -> 1.021   black 1.105 -> 1.105   (IDENTICAL to four decimals: the scoping holds)
  pale  dorsal  water 1.080 -> 1.080   black 1.564 -> 1.564
  moor  caudal  water 0.879 -> 0.900   black 1.323 -> 1.700   alpha rib 0.788 -> 0.902, gap 0.730 -> 0.787
  moor  dorsal  water 0.704 -> 0.951   black 1.357 -> 1.307
TWO OF THREE MET. The black ratio passed 1.6 (1.700) and the pale fish is untouched, which is the control that the
scoping is exact. The water ratio did NOT go to 0.15-0.35. It went UP.

WHY, AND IT CORRECTS THE MODEL I WAS WORKING FROM. The arithmetic assumed C for the moor's rays was essentially zero, so
that opaque rays would contribute nothing and the ratio would fall toward zero. Measured, with the water hidden:
  moor caudal   rib 0.0304 -> 0.0646   gap 0.0246 -> 0.0380
The ribs got BRIGHTER when they got MORE OPAQUE. That is only possible if the rib's own colour is brighter than what it
replaces, and dividing out the alpha gives C_rib = 0.0646/0.902 = 0.072 and C_gap = 0.0380/0.787 = 0.048. The moor's
rays are 1.5 times brighter than its membrane in their own colour. The albedo is near-black; the light is not - it is
the emission terms (the caudal's additive rib light at 0.90 and the backlight) that put the light on the rays.
THE REFERENCE HAS IT THE OTHER WAY ROUND: rays 0.08-0.17 luma against membrane 0.58-0.75, so the RAYS are the dark side
there. Our moor is inverted in its own material, and no amount of opacity can invert it back - raising alpha on a rib
that is brighter than its membrane moves the composite further from the reference, which is exactly what the 0.879 to
0.900 and the 0.704 to 0.951 both did.
SO THE ORDER IS FIXED AND THE OPPOSITE OF WHAT I DID: first make the ray's own colour darker than the membrane's, by
taking the emission off the rays; then, and only then, raise the rays' opacity. Doing it in this order would have been
the same trap the whole lane has been in - changing the transport before the material.
AND THE TWO SETUPS DO NOT RECONCILE BY A SINGLE LAYER. Subtracting the no-water frame from the water frame and solving
for one translucent water plane in front gives a required plane alpha above 1, which is impossible, so the water is not
one layer between camera and fin: it contributes behind the fin and in front of it. What IS measured is that the fin's
own rib/gap contrast is 1.700 and the contrast that reaches the camera through the scene is 0.900. The two numbers are
both real and they are not convertible into each other by subtraction, and the earlier note that the water in front
"attenuates by 12x" is withdrawn as an over-simplification.

### Dec 13 07:5x - C per population per fish, against each fish's own reference

THE INSTRUMENT Main asked for, and it should have come before any opacity change: divide the black-backdrop frame by the
(1-alpha) that the white-minus-black subtraction gives, per population, per fish. C is the fin's own colour and the
population comparison is a sign, not a level.
  fin    fish   alpha rib/gap    C_rib    C_gap    C ratio
  caudal pale   0.666/0.652      0.9096   0.8410   1.082    rays brighter
  caudal moor   0.902/0.787      0.0716   0.0483   1.483    rays brighter
  dorsal pale   0.778/0.562      0.9518   0.8422   1.130    rays brighter
  dorsal moor   0.952/0.940      0.0050   0.0038   1.291    rays brighter, on numbers near zero
THE MOOR'S DORSAL NUMBERS ARE NOT USABLE AS A SIGN: C is 0.005 against 0.004, which is 8-bit quantisation territory, and
the ratio is the ratio of two near-zero values. It is recorded and not acted on.

AGAINST EACH FISH'S OWN REFERENCE, which is the test that decides where emission comes off and where it stays.
  THE MOOR: the reference's tail has rays at 0.08-0.17 luma against membrane at 0.58-0.75, so the rays are the DARK side
  and ours are the bright side at 1.483. The sign is wrong and the emission on the moor's ribs is why.
  THE PALE FISH: in f_004 its caudal reads as a near-uniform cream veil with no visible striping at all - a soft
  translucent sheet, slightly brighter toward the free edge. Ours is at 1.082, which is 8 per cent of striping and
  therefore about right, arguably still slightly too much. The pale fish should not be pushed further; its rays catching
  a little light is what the reference shows.
SO THE NEXT CHANGE IS SCOPED TO THE MOOR ALONE, and it is a removal rather than a reduction: the caudal's additive rib
light (0.58*ray2*0.90, moor caudal only) and the moor arm's own 4.0*ray2 factor in the main emission are both lights
that scale UP with ray2, which is the wrong sign for that fish. A reduced emission would leave the sign wrong with a
smaller number, and the measurement would then be about whether the residual is small enough instead of whether the
order is fixed.
PREDICTION FOR THAT CHANGE, before it is made: the moor's caudal C ratio falls from 1.483 to below 1.00, its water-frame
ray/membrane ratio falls from 0.900 toward 0.35-0.55, and the pale fish is unchanged to four decimals because the change
is scoped by uDark.
NOT CLAIMED: that the C numbers are exact. C is alpha*C divided by an alpha obtained by subtracting two renders, so any
error in (1-alpha) propagates straight into C. The SIGN comparison between two populations measured the same way is
what is being used here, and the levels are not.

### Dec 13 07:5x - the moor's rib lights removed: the rays become visible, and the removal exposed an albedo contrast that was already right

THE CHANGE, scoped to the moor by uDark and made as a removal: the caudal's additive rib light (0.58*ray2*0.90) deleted,
and the ray2 factor taken out of the moor's main emission arm (0.10*(0.012+0.09*vB)*4.0*ray2 became 0.10*(0.012+0.09*vB)).
PREDICTION: moor caudal C ratio 0.95-1.05 (written as a number, not "below 1"), water-frame ratio 0.60-0.75, pale
unchanged to four decimals.
MEASURED:
  moor caudal   water 0.900 -> 0.633    C ratio 1.483 -> 0.420    alpha 0.927/0.801
  moor dorsal   water 0.951 -> 0.908    C ratio 1.291 -> 1.111 (still quantisation territory, not a sign)
  pale caudal   water 1.021 -> 1.021    C ratio 1.082 -> 1.082    IDENTICAL to four decimals
  pale dorsal   water 1.080 -> 1.080    C ratio 1.130 -> 1.130
ONE OF TWO MET. The water ratio landed at 0.633, inside the predicted 0.60-0.75. The C ratio landed at 0.420, far below
the predicted 0.95-1.05, and that miss is the finding: I predicted that removing the rib light would bring C to parity.
It went to 0.420 because the rib's ALBEDO is already half the gap's - C_rib 0.0087 against C_gap 0.0207 - so the emission
had been masking an albedo contrast that already had the right sign, and removing it exposed the sign rather than
creating it. A predicted 0.95 would have been the signature of a different and less interesting world.
THE PICTURE MOVED. At 4x the moor's caudal before the change is a soft grey cloud with no readable rays; after it the
rays are distinct dark lines from the base with a lighter membrane between them, which is the reference's structure. This
is the first change in this lane that is visible in the frame rather than only in a number.
WHAT REMAINS. The reference's ray/membrane ratio is near 0.2 and ours is 0.633, so the pattern is present and too weak.
The rib's alpha is already 0.927; the gap's is 0.801, and the reference's membrane transmits 0.22-0.44 of what is behind
it, which means the next lever is the GAP's opacity, not the rib's. That is the opposite end of the same term from the
one this entry moved.
METHOD RANGE, recorded so the next person does not quote the dorsal: C is the black frame divided by alpha, and alpha is
one minus a difference of two renders, so as alpha approaches 1 the relative error blows up and C becomes noise over
noise. The moor's dorsal sits at alpha 0.952 and 0.940 and its C 0.0044 against 0.0040 is quantisation. The method is
usable below about alpha 0.9 and its ratios mean nothing above it.

### Dec 13 07:5x - the membrane transmission term does almost nothing, and that is the next blocker

THE CHANGE. The moor's membrane transmission raised from 0.80 to 0.95 with the onset moved from vB 0.15 to 0.05, one
mechanism: how transparent the membrane is and where that starts.
PREDICTION: moor caudal water-frame ratio 0.25-0.40, pale unchanged to four decimals.
MEASURED: water ratio 0.633 -> 0.609, gap alpha 0.801 -> 0.755, rib alpha 0.927 -> 0.923, pale identical to four decimals.
THE PREDICTION MISSED BY A WIDE MARGIN, and the arithmetic says why it should not have. At the gap population's own ray2
the term should have multiplied alpha by roughly 0.36 before and 0.24 after, i.e. alpha down by a third. It fell by 6 per
cent. A FLAT RESPONSE TO A PARAMETER MEANS A LATER TERM IS EATING THE ONE UNDER TEST - the oldest defect in this lane, and
it is here again in the alpha chain.
THE CURVE, moor caudal, alpha by ray2 decile, before -> after:
  0.00-0.03 0.753 -> 0.679    0.03-0.04 0.830 -> 0.761    0.04-0.07 0.835 -> 0.788    0.07-0.16 0.792 -> 0.746
  0.16-0.31 0.780 -> 0.745    0.31-0.45 0.793 -> 0.772    0.45-0.64 0.866 -> 0.854    0.64-0.79 0.907 -> 0.902
  0.79-0.93 0.940 -> 0.939    0.93-1.00 0.965 -> 0.965
Two things fall out. The term does move every decile, so it is reaching the pixel - it is just being held up. And the
alpha across ray2 0.00 to 0.45 sits between 0.68 and 0.79 with NO readable trend, so the membrane region is not
transmitting in proportion to how far it is from a rib. The visible contrast at 0.633 is being carried by the rib side
(0.93-0.97 above ray2 0.79) and not by the membrane side at all.
WHAT THAT MEANS. The 0.633 is not "the membrane at 0.80". It is the membrane at whatever the base alpha leaves, with the
transmission term only trimming it. Until the term that is holding it up is found, no coefficient in this line can reach
0.2, and turning 0.95 into 1.0 would move the number by about 0.01.
NOT ATTEMPTED IN THIS UNIT: finding the neutraliser. Candidates in order: the base alpha's own ray2 modulation
(0.95 + 0.05*ray2, moor arm), the rim cutout, and whatever the material does to alpha outside the shader. The next unit
starts there, with the alpha-by-decile curve as its instrument, since it can see a term that does nothing and a ratio
cannot.
KEPT: the change is a 24-thousandths move in the right direction with the pale fish untouched, and the record now says
what it does not do.

### Dec 13 07:6x - two hypotheses tested and both refuted: the membrane's alpha is not eaten later and the fin is not two layers

HYPOTHESIS 1, a later alpha term eating the transmission term. REFUTED BY READING THE CHAIN: for the membrane
(ray2 < 0.15) every term after the transmission term multiplies by exactly 1. The rib-margin term is scoped to the pale
fish, the k=0.30 widening is scoped to the pale fish, and the moor's mix(alpha, 0.90, smoothstep(0.60, 0.90, ray2)) is
zero below ray2 0.60. There is nothing after it for the membrane. Moving the term last would change nothing.
HYPOTHESIS 2, the fin is two coincident layers because the shader is cull_disabled, so the apparent alpha is
1-(1-a)^2 and the single-face alpha is about half what the frame reports. TESTED with a cull_back diagnostic build:
  pale caudal  alpha 0.666/0.652 -> 0.666/0.652   IDENTICAL
  moor caudal  alpha 0.923/0.755 -> 0.006/0.007   the fin leaves the frame
The pale fish's alpha does not move by a thousandth when one face is removed, so the fin is a single sheet and there is
no second layer to compound. The moor's collapse is the diagnostic working as a control: its visible face points away
from the camera, so cull_back removes the fin entirely, which is why its numbers there are water and not a fin.
BOTH REFUTED, and the moor's row is why the test needed a control rather than one fish.

WHAT IS LEFT, AND IT IS NOW THE QUESTION: the frame-derived alpha disagrees with the shader's own arithmetic by about a
factor of two. At the membrane's mean ray2 and vB the chain computes alpha near 0.34 and the frame reports 0.68 to 0.79.
Two of the obvious explanations are gone. Candidates remaining, in the order I would test them:
  1. The post pass. It is a full-screen canvas_item reading hint_screen_texture, with a multiplicative grade of about
     0.925 and several ADDITIVE terms. Additive terms cancel in a difference of two frames and the grade only scales
     (1-alpha) by 0.925, so on paper it cannot account for a factor of two - but on paper is not measured, and the
     refraction offset means the two frames are sampled at a displaced coordinate, which is only exact if the
     displacement is identical in both. It should be, and it should be checked rather than assumed.
  2. depth_prepass_alpha interacting with the alpha the shader writes: the prepass may clip or threshold the fin's
     coverage, and what reaches the colour pass is then not the alpha the shader computed.
  3. The membrane population's own vB: the transmission gate smoothstep(0.05, 1.0, vB) is small near the base, and if
     the membrane's pixel mass sits there the population mean is dominated by pixels the term barely touches. The
     decile curve already shows the membrane's mean vB at 0.61 to 0.66, which argues against this, so it is third.
UNTIL THAT IS ANSWERED, no coefficient in the transmission line is worth changing: the last change moved the water
ratio by 0.024 where the arithmetic said it should move it by a third.

### Dec 13 07:7x - the factor of two was the instrument, not the shader: the alpha dump settles it

FOUR CANDIDATES TOGGLED, ALL REFUTED, EACH IN ONE RENDER RATHER THAN AN ARGUMENT:
  post pass disabled (FT_NOPOST)      moor caudal gap alpha 0.755 -> 0.751   no
  depth_prepass_alpha removed         identical to three decimals            no
  cull_back, front face only          pale fin leaves the frame, moor unchanged - each fish presents ONE face, so there
                                      is no second layer to compound the alpha
  cull_front, back face only          moor unchanged, pale fin leaves the frame - same conclusion from the other side
So neither the post pass, nor the prepass, nor a second face is the factor of two.

THE ALPHA DUMP ANSWERS IT. FT_ALPHADBG writes the shader's own alpha to EMISSION, which is the number that matters and
which nothing in the frame can contaminate:
  fin    fish   alpha rib / gap      frame-derived rib / gap      overestimate
  caudal pale   0.513 / 0.400        0.666 / 0.652                 +0.15 / +0.25
  caudal moor   0.788 / 0.394        0.923 / 0.755                 +0.14 / +0.36
  dorsal pale   0.770 / 0.530        0.778 / 0.562                 +0.01 / +0.03
  dorsal moor   0.867 / 0.849        0.952 / 0.940                 +0.09 / +0.09
THE TWO-FRAME DERIVATION OVERSTATES ALPHA, by 0.36 in the worst cell and by 0.01 in the best, and it does so
differently for each population - which is why the derived alpha looked like it disagreed with the shader's arithmetic
by a factor of two: the arithmetic was right and the derivation was wrong. The chain's own prediction for the moor's
membrane, worked through term by term, was 0.40; the dump says 0.394. That is a match to two thousandths and the
derivation is the thing to distrust.
WHAT THE DUMP ALSO SHOWS, AND IT IS THE GOOD NEWS: the rib/gap alpha ratio on the moor's caudal is 0.788/0.394, so the
membrane is at HALF the rib's opacity. The transmission term has been working the whole time. The frame-derived 0.755
was an artefact that made a working term look flat, and the 0.024 move in the water ratio was a real small move rather
than evidence that the term did nothing.
CONSEQUENCE FOR THE METHOD. The two-backdrop pair is still the right instrument for C and for the composite question -
the body control and the white/black subtraction stand - but its ALPHA estimate is not usable, and any future number
that needs alpha must come from FT_ALPHADBG. The earlier entries in this record that quote alpha from the two-frame
subtraction are superseded on that column and their C values inherit the error; the SIGN comparisons between
populations are unaffected because the bias is in the same direction for both.
NEXT, WITH THE RIGHT INSTRUMENT: the moor's membrane is at 0.394 and its rib at 0.788. The reference's ray/membrane
luma ratio near 0.2 needs the membrane's opacity pushed below 0.394 while the rib stays where it is, and the lever that
does that is the same transmission term, now measurable per stage from the dump rather than inferred from a frame.

### Dec 13 07:8x - the membrane to 0.279: the picture improves and the water-frame ratio barely notices, so that ratio is the wrong judge

THE CHANGE. The moor's membrane transmission coefficient 0.95 -> 0.98 with the ramp 0.05->1.0 replaced by 0.02->0.75,
after working out that the old coefficient was capped: 1 - 0.95*0.9*0.66 is 0.436 at the membrane's own ray2, so the gate
and not the coefficient was the limit. One mechanism, how transparent the membrane is and how soon along the fan.
PREDICTION: moor membrane alpha 0.15-0.22 from the dump, rib unchanged at 0.788, water ratio 0.30-0.45, pale untouched
to four decimals.
MEASURED, from the alpha dump and the water frame:
  moor caudal   membrane alpha 0.394 -> 0.279    rib alpha 0.788 -> 0.767    water ratio 0.609 -> 0.574
  pale caudal   alpha 0.513/0.400 unchanged to three decimals, water 1.021 -> 1.021
  pale dorsal   alpha 0.770/0.530 unchanged, water 1.080 -> 1.080
  moor dorsal   unchanged, water 0.908 -> 0.908
TWO OF FOUR MET. The pale fish and the dorsal are untouched, which is the scoping control again. The membrane reached
0.279 against a predicted 0.15-0.22, and the water ratio reached 0.574 against a predicted 0.30-0.45.
THE NUMBER THAT MATTERS HERE IS THE INSENSITIVITY. Cutting the membrane's opacity by 29 per cent bought 0.035 of water
ratio. The water-frame luma ratio is therefore nearly independent of the membrane's alpha, and it cannot be the
instrument that guides the next step - a 29 per cent change in the quantity under test moving the metric by 6 per cent of
its distance to target is the definition of a metric that is not measuring the thing.
THE PICTURE DID IMPROVE. At 4x the rays separate more cleanly from the membrane than before the change and there are no
holes, which was the risk named in the prediction. So the change is kept: it is better in the frame and neutral in the
number.
WHAT THAT SAYS ABOUT WHERE THE CONTRAST COMES FROM. If the membrane's own opacity barely moves the composite ratio, the
ratio is being set on the RIB side and by the local backdrop behind the fin - the water is bright enough that a
transparent gap still returns most of the frame's luma, so the gap cannot get much brighter however transparent it is,
and the only way down is for the rib to be darker or more opaque than it is. That is a different next step from the one
this entry took, and it should be predicted from the dump, not from the water ratio.

### Dec 13 07:9x - the crop judges it and both later changes are reverted: the number kept improving while the object got worse

THE SIDE-BY-SIDE, at matched scale. The reference's moor caudal is cropped from f_004 and scaled by the ratio of the two
fans' lengths (reference dark-object bbox 412x392 px, our caudal 134 px long, scale 0.291), placed beside ours. Judged
against three criteria stated before looking:
  1. does a ray read as a distinct line along its whole length
  2. does the membrane between two rays read as a surface rather than a gap
  3. does the free edge dissolve or stop
THE REFERENCE: rays are SOFT folds with gentle light between them, the membrane is a continuous sheet, and the free edge
dissolves into translucency. It is a soft object with low contrast between ray and membrane.
OURS AT 0.555 (membrane 0.279, rib 0.828): the rays are hard separated black fingers, the gaps read as GAPS you can see
the backdrop through, and the fingers stop with rounded tips instead of dissolving. It reads as a comb of separate
strands - the same defect recorded earlier for the pelvic and pectoral fins, now on the caudal, and it is the hole that
was named as the risk when the membrane was first pushed.
VERDICT: both later changes overshot. The membrane goes back to 0.80/0.15 and the rib mix back to 0.90/0.60-0.90.
VERIFIED EXACT: the reverted build's frame is BIT-IDENTICAL to the state before those two changes (8cbcdaefaa7449b8...),
so the revert restored the state and not an approximation of it.
WHAT THE RUN LEARNED ABOUT ITS OWN INSTRUMENTS, in order of retirement:
  the p85 probe          measured the fin's luma gradient, not its ribs
  the UV-geometry replica fed the wrong pair of coordinates, then could not be validated from an 8-bit vA
  the frame-derived alpha overstated alpha by up to 0.36
  the water-frame luma ratio moved 6 per cent of its distance to target for a 29 per cent change in the quantity under test
Each was replaced by something the renderer knows directly - the fid dump, the ray2 dump, the alpha dump - and the last
of them, the crop against the reference, is the only one that can say whether the object looks like the object.
WHAT THE NEXT UNIT SHOULD NOT DO: chase the water-frame ratio. It improved from 0.900 to 0.555 across this run while the
side-by-side got worse after 0.633. The state to beat is the one where the rays are visible and the membrane is still a
surface, and the reference says the contrast between them should be LOW - soft folds, not hard lines.

### Dec 13 08:0x - the difference was form, not contrast: fewer and wider folds, a soft profile, a fade at the rim

THREE CHANGES, none of them an alpha or an emission, all scoped to the moor where they could be:
  fold frequency    rf 70 -> 45 for the moor's caudal (70 is 70/(2*pi) = 11 folds; 45 is 7). The pale fish keeps 70.
  profile           ray2's own smoothstep 0.35-0.9 -> 0.20-0.95. A near-step gives a hard edge, and a hard edge is a finger.
  free edge         alpha ramp 1.0 -> 0.35 over vB 0.72-1.0, moor only: the fan thins out instead of stopping.
JUDGED ON THE SIDE-BY-SIDE against f_004 at matched fan length, and on a COUNTABLE number that needs no instrument - the
number of folds across the fan, taken as sign changes in the smoothed luma profile along a row:
  reference row 0.72 of frame   230 px across, 17 sign changes -> about 8 folds
  reference row 0.80 of frame   210 px across, 17 sign changes -> about 8 folds
  ours before this change       125 px across, 23 sign changes -> about 11 folds
  ours after this change        125 px across, 17 sign changes -> about 8 folds
THE COUNT NOW MATCHES AND THE DENSITY DOES NOT: our fan is about 1.9 times wider at the matched row, so per unit width
ours still carries roughly twice the folds. That is a fin-SHAPE difference, not a fold-count difference, and the next
lever is either the fan's width or a further halving of rf - and the number that decides it is folds per unit width,
which is countable in both crops without an instrument.
THE PICTURE: the fan now reads as a soft sheet with wide folds and a dissolving edge instead of a comb of separate
strands with rounded tips. This is the closest state to the reference this lane has produced, and it came from changing
the form of the pattern rather than the amount of it - after four instruments and five contrast changes had failed to
move the object.

### Dec 13 08:1x - the width comparison was mine to get wrong, and Main's reading holds: ours is too NARROW for its length

MY "1.9 TIMES WIDER" WAS WRONG. I compared a row width in our 412x915 frame against a row width in the reference's
960x720 frame without normalising by the fan's own length, which is the only thing that makes the two comparable. The
normalised measurement, with the reference's fan isolated by the dark mask's row profile:
  reference   fan spans x 59-435 at its widest (y 450) and y 420-690 in length -> 376 px wide, 270 px long, w/l 1.39
  ours        fan spans 125 px at its widest row and 134 px long                  -> w/l 0.93
So ours is 1.5 times NARROWER relative to its length, which is what Main said, and the row-by-row comparison I used
was not even sampling comparable places: the reference's fan is widest near the body and tapers down, so a row at 0.72
of the FRAME crosses 230 px while the same fan at 0.63 crosses 129 px. A row-based width is only meaningful at a stated
fraction of the fan's own length, not of the frame.
WHAT THAT DOES TO THE NEXT STEP. Fold spacing normalised the same way: the reference's 8 folds over 376 px is 47 px per
fold, 0.174 of the fan's length; ours is 15.6 px per fold, 0.116. Our folds are both fewer in proportion and packed
tighter in proportion, and the way to fix both at once is to widen the fan and keep rf at 45, not to add or remove folds.
THE INSTRUMENT FOR THIS IS THE SILHOUETTE, not any luma ratio: fan width over fan length, 1.39 against 0.93, with the
fan's own axis as the frame of reference. That is a geometry change in procfish.gd and it gets its own pass.
WHAT THIS RUN GOT WRONG TWICE IN THE SAME WAY: first the pooled-over-two-fish ratio, then the width without a common
scale. Both are comparisons of numbers that were not measured in the same frame of reference, and both were caught by
someone asking what the units were.

### THE RULE, earned twice in one run

A MEASUREMENT COMPARED BETWEEN TWO IMAGES IS NORMALISED BY SOMETHING INSIDE ITS OWN IMAGE, NEVER CARRIED ACROSS AS
PIXELS. Twice this run a comparison was made in pixels between frames at different scales and both times it pointed the
work in a direction the object did not support:
  the pooled rib/gap ratio over a pale fish and a dark one, which hid a sign split;
  the fan width, 230 px against 125 px, which meant nothing until both were divided by their own fan's length and then
  read 1.39 against 0.93 - the opposite conclusion at a larger magnitude.
The same rule catches a second error that is easy to miss: the two numbers must also be taken at the SAME PLACE inside
the thing measured. The reference's fan tapers, so a row at 0.72 of the frame crossed 230 px and the same fan at 0.63
crossed 129; comparing our mid-fan row against the reference's widest row was comparing two different places.
THE INSTRUMENTS THAT SURVIVE THIS LANE, in order of how much they can be trusted:
  the crop against the reference, at matched scale, judged on stated criteria
  a silhouette ratio inside the object's own frame - fan width over fan length, fold spacing over fan length
  a direct dump of the quantity the renderer computes - fid, ray2, alpha
  anything derived by subtracting two frames, which is where every retired instrument on this lane came from

### Dec 13 08:2x - the widening attempt failed, and the fold count turns out to be row-dependent

THE ATTEMPT. Caudal arc 30..-68 (98 deg) -> 40..-110 (150 deg) and the fan's length x0.90, predicted to take width over
length from 0.93 to 1.35-1.45.
MEASURED, moor's caudal only, normalised by its own bbox:
  before   x 229-353 (124 px) y 515-629 (114 px)   w/l 1.088
  after    x 247-356 (109 px) y 441-577 (136 px)   w/l 0.801
IT WENT THE WRONG WAY. Extending the arc toward -110 degrees does not widen the fan in x, it ROTATES it: the +x extent
comes from the 30-degree end, and adding arc at the other end pointed the fan further down, so y grew and x shrank. The
10 per cent shortening then took width away as well. The prediction failed by more than the whole distance to target and
the change is reverted; the tree is back to the state before it.
THE FOLD COUNT IS NOT A STABLE INSTRUMENT, and this attempt is what showed it. The same reference fan gives 8 folds on a
row at 0.72 of the frame and 21 folds on a row at 555, because the count depends on where the row crosses the fan's
tapers. Ours gives 10 on one row and 3 on another after the rotation. Two counts taken on different rows are as
incomparable as two widths taken in different frames, which is the same error a third time. RETIRED as an instrument
unless the row is specified as a fraction of the fan's own length AND both fans are sampled the same way.
WHAT SURVIVES: width over length, measured on the fan's bbox, normalised by its own length. Ours 1.088 against the
reference's 1.390 - a gap of 1.28x, not the 1.5x I reported from the row measurement, and not the 1.9x in either
direction that the pixel comparison produced. That is the number the next geometry attempt should be aimed at, and the
fan's +x extent is where to add it.

### Dec 13 08:3x - both shape measures fail on a sector, and the next unit has to settle the definition first

THE PRINCIPAL-AXIS MEASURE WAS THE RIGHT IDEA AND IT DOES NOT RESCUE THIS. Measured on the fan's own mask:
  before  major +137.4 deg, length 147.9, width 95.8, w/l 0.648
  after   major  +47.1 deg, length 185.0, width 96.3, w/l 0.521
  reference 362.5 by 330.7, w/l 0.912
The symmetric widening (arc 98 -> 154 deg, same centre, same length) took width from 95.8 to 96.3 - FOUR TENTHS OF A PIXEL
- and length from 147.9 to 185.0, and it turned the major axis by 90 degrees. So the fan got longer and not wider, which
is the opposite of the geometry's own prediction, and the principal axis flipped between the length and the width because
for a WIDE SECTOR the direction of greatest extent is diagonal, not base-to-tip.
WHY BOTH MEASURES FAIL HERE. A fan is a sector: it has a base, a tip and an angular span. Its axis-aligned bbox depends on
its rotation; its principal axis depends on how wide it is. Neither is the fan's length. The analytic width over length
for our own geometry at a 154-degree arc is 2*sin(77) = 1.95, which is nowhere near either rendered number, because the
rendered fan is foreshortened by the camera and partly occluded. The reference's 0.912 is a rendered number under a
different camera and a different fish orientation.
SO THE COMPARISON HAS NO COMMON DEFINITION YET, and three attempts have now produced three different answers for the same
question: 1.088 against 1.390 by bbox, 0.648 against 0.912 by principal axis, and 1.95 analytically. The next unit settles
the definition BEFORE it changes any geometry: base-to-tip length and the chord between the fan's two extreme tips, both
measured in the same rendered frame for the reference and for ours, with the camera and the fish's orientation stated.
REVERTED. The symmetric widening is undone and the tree is back to the state the crop approved. Nothing in this entry
changed the object, and it should not have: three attempts at a shape change on a contested measurement is exactly the
pattern this lane has spent the night retiring.

### Dec 13 08:4x - the anatomical definition, and it inverts the answer for the third time

THE DEFINITION, anatomical rather than statistical: the axis runs from the body's centre to the fan's farthest point - the
peduncle-to-tip direction, which is the axis a person reads a fin along - and length is the extent along it while width
is the widest chord perpendicular to it. Both measured in the same rendered frame.
  OURS       body centre (222,381), tip (278,628), axis +77.2 deg   length 107.6 px, width 138.4 px, w/l 1.287
  REFERENCE  body centre (404,360), tip ( 58,509), axis +156.7 deg  length 392.8 px, width 332.9 px, w/l 0.848
ON THIS DEFINITION OUR FAN IS TOO WIDE, by 1.52x - the opposite of what the bbox said (ours narrower, 1.088 against
1.390) and the opposite of what the principal axis said (0.648 against 0.912, also narrower).
THREE DEFINITIONS, THREE DIRECTIONS, and that is the finding of this entry rather than any of the numbers:
  axis-aligned bbox      ours 1.088 vs reference 1.390   -> ours narrower
  principal axis         ours 0.648 vs reference 0.912   -> ours narrower
  peduncle-to-tip        ours 1.287 vs reference 0.848   -> ours WIDER
Each is defensible and each answers a different question. The bbox measures extent along the image axes, so it moves with
rotation. The principal axis measures the direction of greatest extent, which for a wide sector is diagonal, so it moves
with width. The anatomical axis is the only one that measures the fin as a fin - and it says the shape difference runs
the other way from what three attempts have assumed.
WHAT THAT MEANS FOR THE NEXT UNIT: the anatomical definition is the one to keep, because it is the only one that survives
both a rotation and a change of width, and it is identifiable in a photograph. On it the target is 0.848 and ours is
1.287, so the fan is too WIDE and the arc should come IN, not out. But no geometry changes on this number until the crop
agrees with it, because the crop has disagreed with a number three times tonight and been right each time.
NOT CHANGED: nothing. The tree is where the crop approved it.

### Dec 13 08:5x - the computed peduncle was attempted and did NOT produce a measurement

WHAT I TRIED. The narrowest cross-section between the body's widest point and the fan's widest point, taken as the
peduncle: bin the mask along the body-to-tip axis, measure the perpendicular extent in each bin, take the local minimum
between the two maxima.
WHAT CAME OUT: ours 0.595 and the reference 0.597 - two numbers agreeing to three decimals, which is the signature of the
instrument rather than of the fish. Inspecting the bins: the "fan widest" value equalled the "waist" value on both sides,
so the maximum was being taken over the wrong range, and our mask's perpendicular extent reached 462 px in a 412 px frame,
which means the bin is spanning the whole fish rather than a cross-section of it.
WHY IT FAILED, in one sentence: the body-to-tip axis is a single straight line, and a fish is not straight - the body axis
and the fan's axis are at an angle, so binning the whole mask along one of them smears the other across every bin.
THE FIX FOR THE NEXT UNIT, not attempted here: find the waist on the BODY's own axis and the fan's extent on the FAN's own
axis, then join them; or fit the waist as the minimum-width cut over all directions rather than one. Either way it is a
proper piece of work and not a last-minute addition to a long run.
NOT USED, NOT ACTED ON: no number from this attempt enters any target, and nothing in the tree changed. The 0.848 from the
hand-placed split stands as the last real reference figure, with the hand-placed split as its stated weakness.

### Dec 13 08:5x - the approach the next unit should take for the peduncle, recorded before this transcript compacts

DO NOT BIN ALONG A STRAIGHT LINE. Take the mask's SKELETON - the medial axis follows the fish through its own bend: down
the body, through the waist, out along the fan - and the bend is where it turns. Then the waist is the narrowest point
along the skeleton, and the fan's extent is measured from the skeleton's fork onward along the skeleton's own direction.
That handles the body/fan angle without joining two coordinate systems, which is the step that would otherwise cost
another run to get right.
The two-axis version - waist on the body's axis, fan extent on the fan's axis, then join - is acceptable if the skeleton is
too much for one unit, but the skeleton is the version where the bend is in the data rather than in a joint a person has
to get right.
UNTIL THAT EXISTS: the object stays at the state the crop approved. No geometry change, no shape number acted on.

### Dec 13 08:6x - the peduncle instrument is built, one control passes, and it declines on the fish rather than reporting

WHAT EXISTS NOW: tools/peduncle.py. The mask's distance transform gives the inscribed radius, so a fish's width at a point is
twice that radius; a weighted shortest path from the body's widest point to the fan's tip, with the cost of crossing a
pixel set to 1/(radius + 0.5), follows the ridge of that transform - the animal's own spine - through the bend. Along
that path it reports the body's widest, the waist between the body's widest and the fan's widest, and the fan's widest.
CONTROL 2, THE DEGENERATE CASE, PASSES: a synthetic 60 px constant-width bar goes through the same code and reads
"waist/body 1.000 -> NO WAIST". So the instrument does not invent a waist where there is none.
CONTROL 1, THE CROSS-SECTION MUST FIT IN THE FRAME, FIRED FOR REAL: on a mask that turned out to span the whole frame it
refused with "a width of 662.9 px cannot fit in a 412x915 frame" instead of reporting a number. That is the exact failure
that produced 0.595 against 0.597 last time, and it is now caught rather than reported.
IT DECLINES ON BOTH FISH, and that is the honest state: "no connected path from the widest point to the tip". Diagnosed
as far as it goes - the mask for our render is not one animal. With the water plane in front the moor fragments into 28
components whose largest is 2843 px; with the water and blossoms hidden it is still 14 components of the same size, so
the fid dump's own body is not landing in the mask and that is not yet explained. The reference mask is clean by
comparison: 6 components, the largest 52097 px.
WHAT THE NEXT UNIT NEEDS FIRST: a fish mask that is one connected component. The fid dump was assumed to paint the body
white and the fins their codes, which would make the mask exact; something about that assumption is wrong and it should
be checked by dumping the mask itself as an image and looking at it, rather than by reasoning about the code.
NO NUMBER FROM THIS UNIT IS USED. No geometry changed. The object stays where the crop approved it.

### Dec 13 08:7x - the instrument works, and what it finds is that our fish has no peduncle

WHY IT DECLINED BEFORE, and it was two bugs of mine rather than anything about the fish. The dump renders were being read
through the POST PASS, which grades and adds colour, so an exact match on the fid codes rejected most pixels - the mask
had 7379 px of a two-fish frame. And the path's tip was taken as the farthest pixel of the WHOLE mask, which could sit in
a different component, so the path was unreachable. Fixed: dumps are rendered with FT_NOPOST, and the path now runs
inside the widest point's own component.
CONTROL 2 STILL PASSES (a constant-width bar reads NO WAIST). CONTROL 1 still refuses a mask that cannot fit in the frame.
THE NUMBERS, both measured in their own frame, along the mask's own medial ridge:
  OURS       body widest 51.6 px, waist 2.0 px at 43, fan widest 19.0 px   waist/body 0.039   fan/waist 9.487
  REFERENCE  body widest 108.7 px, waist 46.0 px at 70, fan widest 103.8 px waist/body 0.423   fan/waist 2.256
OUR FISH HAS NO PEDUNCLE. A waist of 2 px is not a peduncle, it is the anti-aliasing gap between the body's mesh and the
caudal's mesh that a 5 px closing bridged - so the two are joined by a thread where the reference has a 46 px waist. The
reference's fan grows out of the body through a structure 42 per cent as wide as the body; ours meets it at a point.
THAT IS WHY EVERY SHAPE MEASURE DISAGREED. Three definitions gave three answers for width over length because there was no
continuous animal to measure: the body and the fan are separate pieces of geometry that nearly touch, and every mask
built from them either lost one, or bridged them with a closing whose width then dominated the measurement.
WHAT TO DO ABOUT IT IS A GEOMETRY CHANGE AND NOT THIS UNIT'S: the caudal's base has to meet the body through a peduncle
rather than at a point. That is procfish.gd, and the instrument now exists to check it - waist over body width, ours
0.039 against the reference's 0.423, measured the same way on both.
CAVEAT CARRIED: the 5 px closing is part of our mask and the 2 px waist is its width, so the number is an upper bound on
how thin our peduncle is, not a measurement of a peduncle that exists.

### Dec 13 08:8x - the peduncle exists, and the crop approves it

THE CHANGE, the first geometry change this lane was allowed to make because the instrument to check it now exists: the
caudal's base moved from x 0.14 to 0.02, i.e. INTO the body, and its spread in y from 0.11 to 0.19, so the fan emerges
through a taper instead of leaving the silhouette at a point.
PREDICTION: waist over body width 0.30-0.50, fan over waist 1.8-2.8, both controls passing, no stalk in the crop.
MEASURED, mask's own medial ridge, controls still passing:
  OURS       body widest 52.2 px, waist 22.8 px   waist/body 0.437   fan/waist 1.000
  REFERENCE  body widest 108.7 px, waist 46.0 px  waist/body 0.423   fan/waist 2.256
THE WAIST IS FIXED: 0.039 -> 0.437 against the reference's 0.423, inside the predicted range and within 3 per cent of the
reference's proportion. The fan's base now leaves the body through a structure 44 per cent as wide as the body instead of
at a 2 px thread.
FAN OVER WAIST IS NOT MEASURED THIS RUN and the 1.000 is not a result: the path is 61 px against 221 px on the reference
and the fan's widest reads equal to the waist, which means the path stopped at the peduncle. The fan is still a separate
component in the mask and the 5 px closing bridged only the body-to-peduncle junction, not the fan. That is an instrument
gap to close next, not a defect in the fish.
THE CROP APPROVES IT. At matched scale beside f_004 the fan now grows out of the body through a visible taper with no
stalk and no neck, which was the failure the prediction named. What is still different: the reference's fan is more
angular with a sharper shoulder and a more ragged free edge, and ours is smoother and more symmetric. Those are the next
shape questions, and both are visible in the same crop.

### Dec 13 08:9x - the fid-population mask, and why it still fragments: depth_prepass_alpha culls the dump

THE MASK MAIN ASKED FOR, built from the material IDs rather than a threshold, no closing:
  body 2780 px, caudal 3318 px, dorsal 467, pectoral 53, pelvic 48, anal 1 - total 6667 px in 15 components
  the largest component is 2832 px and the second 1848, so even the CAUDAL is split into pieces of its own
  the instrument then reports a 54 px path with fan/waist 1.000 again, which is the path stopping rather than a fish
SO THE POPULATION WAS NOT THE PROBLEM. The parts are named correctly by the fid codes and the caudal is still not one piece,
which rules out brightness and rules out the closing: something is removing pixels from the middle of a surface the dump
painted whole.
THE CAUSE IS depth_prepass_alpha. The shader renders a depth prepass from the fin's own alpha, and the fin's alpha is the
translucent quantity this whole lane has been measuring - so the prepass culls the membrane before the dump branch can
paint it, and the dump comes out as strips along the rays. That is exactly what the mask image showed and what I failed to
read the first time I looked at it.
WHAT THE NEXT UNIT NEEDS: a diagnostic build with depth_prepass_alpha OFF for the dumps only. Then the fid dump paints
every fin pixel the material owns, the mask is one component per part, and the waist becomes a measurement rather than an
upper bound.
CARRIED FORWARD, unchanged and still true: the peduncle change is approved by the crop at matched scale, waist over body
0.437 against the reference's 0.423 measured on the closing mask. That number keeps its caveat; the change keeps its
approval, which came from the crop.

### Dec 13 09:0x - the prepass-off diagnostic FAILS its own condition: the visible frame moves

THE BUILD. depth_prepass_alpha removed from render_mode in a copy of the tree, nothing else changed.
THE TEST MAIN SET, run before any measurement: render the normal frame from the diagnostic build and compare it with the
shipped build's frame. If the visible frame moves, the diagnostic is not diagnostic.
  prepass off vs shipped: mean absolute difference 0.00068, maximum 0.85, and 2531 pixels of 376980 differ by more than
  2/255 - so the frame MOVES, in 0.67 per cent of the image, exactly where the fins overlap.
THE DIAGNOSTIC IS REJECTED ON ITS OWN TERMS. depth_prepass_alpha is not a rendering convenience that can be dropped for a
dump; it decides how the translucent fins composite against each other, so a prepass-off build renders a different animal
from the one that ships and any mask measured on it would describe that other animal.
WHAT THAT MEANS FOR THE INSTRUMENT. The dump fragmentation cannot be fixed by turning the prepass off, so the next route
has to leave the shipped material alone: a separate debug material or a second mesh drawn with an unshaded, opaque,
prepass-free shader that reads the same vertex colours, so the dump is painted by something other than the material under
test. That is a bigger change than a render_mode edit and it is the next unit's design decision, not this one's.
NOT MEASURED THIS UNIT: no census, no component count, no waist, no ratios - the build that would have produced them
failed the test that gates them, so none of the numbers were taken and none of the caveats are lifted. The peduncle change
keeps its crop approval and its 0.437 keeps its caveat.

### Dec 13 09:1x - the debug silhouette pass works, the shipped frame is byte-identical, and the mask is one animal

THE BUILD. dbg.gdshader: unshaded, opaque, no depth prepass, cull disabled, no texture, ALPHA 1.0 - a different program
that reads the same vertex buffer and paints each fin its own flat code with the body white. FT_DEBUGMESH swaps it in
through material_override; FT_FISHSEL keeps one fish.
THE FIRST ATTEMPT WAS SILENTLY INERT: the override was inserted BEFORE the real material assignment and was overwritten,
so the dump rendered the normal fish. The pixel count alone would not have caught it - the picture did, which is the second
time tonight that looking at the image found what a number hid.
THE FRAME-IDENTITY TEST, unchanged and run first: the shipped build's frame with the debug path present but the flag unset
is BYTE-IDENTICAL to the previous build, a6052b5c517e21980939817325307aaf. The debug mesh cannot appear in the shipped
animal because it does not exist without the flag.
THE MASK, no closing, one component: 13901 px total, of which body 2444, caudal 9634, dorsal 1359, pectoral 135, pelvic
100, anal 229. TWO components, the largest 13900 and a single stray pixel - against 15 components and a shredded caudal
an hour ago. The fragmentation was the prepass and it is gone.
  ours, debug silhouette   body widest 77.8 px, waist 38.2 px   waist/body 0.491   fan/waist 1.000
  reference                body widest 108.7 px, waist 46.0 px  waist/body 0.423   fan/waist 2.256
WAIST OVER BODY IS NOW A MEASUREMENT, not an upper bound: 0.491 with no closing against the reference's 0.423, and the
caveat that has followed this number for two units is lifted.
FAN OVER WAIST IS STILL NOT MEASURED, and 1.000 is the instrument again: the fan's widest along the medial path never
exceeds the waist, because a flat fan's inscribed radius is small everywhere along its spine - the distance transform
measures thickness, and a sheet is thin by construction. The reference's 2.256 comes from a fan that is a solid dark mass
in its photograph. So this ratio compares a thin sheet with a filled mass and the two are not the same kind of number;
either the fan's width must be measured as a CHORD across its span rather than as an inscribed radius, or the comparison
is abandoned. That is the instrument's next gap and it is named.
BOTH CONTROLS STILL PASS on the new mask.

### Dec 13 09:2x - the chord measure, and its maximum is unstable exactly as warned

THE MEASURE. Fan width as the widest line across the fan perpendicular to its own axis, a property of the silhouette
rather than of the solid, so a sheet and a filled mass are measured the same way. Both sides re-measured; the reference's
old 2.256 was an inscribed-radius number and does not survive the change.
  OURS caudal (material code)      24 slices: max 93.9, p90 92.5, median 68.7, min 12.8, spread max/min  7.3
  REFERENCE fan (below the waist)  23 slices: max 286.3, p90 273.9, median 98.5, min 9.5, spread max/min 30.2
  fan/waist on the MAXIMUM:    ours 2.459   reference 6.223
  fan/waist on the MEDIAN:     ours 1.799   reference 2.141
THE MAXIMUM IS NOT USABLE, and this is the instability Main named before it was measured: the reference's chord varies by a
factor of 30 between slices, so its 286.3 px is a maximum over a frayed edge and over a region that includes material that
is not the fan - my split at y 430 is a horizontal cut through a fan that hangs at an angle, so the lower slices run into
the reflection and the glass. Our own spread is 7.3, which is also wide.
THE MEDIAN IS THE NUMBER THAT SURVIVES: ours 1.799 against the reference's 2.141, within 16 per cent, and measured the same
way on both. That is the first fan/waist figure on this lane where the two sides are the same kind of quantity.
WHAT IT DOES NOT SAY: the reference's fan region is defined by a horizontal cut I chose, and its median is still contaminated
by whatever else is dark below that line. A proper region would segment the fan from the body by the waist the instrument
already finds, on the reference as well as on ours. That is the next step for this measure, and until it is done the
reference's 2.141 carries the caveat and ours does not.

### Dec 13 09:3x - the reference segmented at its own waist, and the spread is the proof

THE SEGMENTATION, both sides by the same rule and neither by a line I chose:
  the mask is restricted to its LARGEST CONNECTED COMPONENT - 52097 px of 53538 on the reference, dropping five pieces of
  1441 px in total, which is connectivity rather than a judgement about what the picture contains
  the medial-ridge instrument finds the waist on that mask: path 221 px, body widest 108.7, waist 46.0 px at (338,543)
  the fan is everything beyond the waist PLANE - perpendicular to the path's own direction at the waist, not a horizontal
  cut - which is 13719 px of the reference
THE SPREAD IS THE TEST AND IT PASSES: the reference's chord spread falls from 30.2 to 8.3, against our 7.3. The old 30.2
was the horizontal cut at y 430 running into the reflection and the glass; with the fan segmented at its own waist the two
sides have the same kind of spread, which is the evidence that the region is right rather than chosen.
THE PAIR, both clean, same measure, same rule:
  OURS       waist 38.2 px, chord median 68.7, spread 7.3   fan/waist on the median 1.799
  REFERENCE  waist 46.0 px, chord median 73.4, spread 8.3   fan/waist on the median 1.596
  on the maximum: ours 2.459, reference 2.761 - still the unstable statistic, reported and not used
WITHIN 13 PER CENT on the median, and both numbers now carry the same caveat, which is none beyond the largest-component
rule. The old reference figure of 2.141 was a chord median over a region cut by my line; it is superseded.
BOTH RATIOS, FINAL STATE:
  waist over body    ours 0.491   reference 0.423   clean on both sides
  fan over waist     ours 1.799   reference 1.596   clean on both sides, chord medians, spreads 7.3 and 8.3
OUR FISH IS SLIGHTLY THICKER AT THE PEDUNCLE AND SLIGHTLY WIDER IN THE FAN than the reference, by 16 and 13 per cent. Those
are the two numbers the shape work now has, and they are the first pair on this lane that can be read against each other.

### Dec 13 09:4x - THE SHOULDER, prediction stated before the render

WHAT I SEE IN THE CROP BEFORE CHANGING ANYTHING: our fan leaves the peduncle and widens steadily the whole length of its
base, so its widest place is at the far end of the base line and its silhouette is a cone. The reference's fan reaches
most of its span within roughly a third of its base and then runs out to the tips, so its silhouette is a wedge with a
blunt shoulder near the body. Both instruments are clean and say our fan is 13 per cent WIDER, so this is not a width
difference and I am not touching width.

THE CHANGE, one thing only: the direction sweep and the length profile complete by a = 0.50 through a smoothstep instead
of running linearly to a = 1.0, plus a small extra length past a = 0.70 so the trailing edge still runs out. Width, base
position, peduncle, layer count, membrane and edge alpha are all untouched. Behind FT_SH so the shipped build is
byte-identical when the flag is absent.

PREDICTION, stated before the render:
  1. the fan's widest place moves from the far end of the base toward its middle, and the crop shows a shoulder
  2. the chord distribution becomes FLATTER: spread max/min falls below our current 7.3
  3. the chord MEDIAN rises, because more of the fan now sits near full breadth, so fan over waist goes UP from 1.799,
     away from the reference's 1.596 - a shape change that moves the number the wrong way and is judged on the crop
  4. waist over body unchanged at 0.491, since the peduncle is not touched
  5. if it reads as a fan snapped off square rather than a fan that runs out, the change fails

### Dec 13 09:5x - THE SHOULDER: five variants, all fail, and the profiles say why

FIRST, A WITHDRAWAL ON THE PAIR I REPORTED AN HOUR AGO. The 1.799 against 1.596 was measured with TWO DIFFERENT REGION
RULES: ours over the whole caudal material code, the reference over the region beyond its waist plane. The spread test
passed (7.3 against 8.3) and I read that as proof the two regions were the same kind, but a spread can agree while the
regions differ. Measured with the SAME rule on both sides - the silhouette beyond the waist plane - the pair is:
  OURS       waist 38.2 px, fan region 5486 px, chord median 74.9, spread 3.9   fan/waist on the median 1.961
  REFERENCE  waist 46.0 px, fan region 13719 px, chord median 73.4, spread 8.3  fan/waist on the median 1.596
So our fan is 23 per cent wider, not 13. The correction runs against us and it stands. The 1.799 and the 1.596 are both
retired; they were never the same measurement.
WHAT THE SAME-RULE PROFILES SHOW, which is the whole finding of this unit:
  OURS (shipped)   0.02:45 0.06:56 0.10:65 0.15:73 0.19:77 0.23:82 0.27:85 0.31:93 0.35:100 0.40:107 0.44:112 | 0.48:50 0.52:43 0.56:29
  REFERENCE        0.02:16 0.06:39 0.10:56 0.15:68 0.19:84 0.23:102 0.27:118 0.31:127 0.35:123 0.40:120 0.44:118 0.48:113
                   0.52:107 0.56:101 0.60:92 0.65:79 0.69:63 0.73:62 0.77:59 0.81:41 0.85:36 0.90:32 0.94:23 0.98:15
  ours reaches 90 per cent of its own widest at 0.40 of its length and is GONE by 0.56 - a cliff
  the reference reaches it at 0.27 and runs out over the next 0.65 of its length - a taper
Ours is a fan whose sheets all end at the same place, so the free edge is one straight cut. The reference's sheets end at
different places, so its free edge is a stagger. THE SHOULDER AND THE FRAYING ARE THE SAME DEFECT, which is why the five
variants below cannot fix the shoulder without touching where the sheets end.

THE FIVE VARIANTS, all behind FT_SH, all measured, all recorded rather than deleted:
  FT_SH=1  direction sweep and length both complete by a = 0.50
           waist COLLAPSES to 2.0 px at index 39, caudal 9634 -> 7700 px, chord max 112.0 -> 71.7, spread 22.8,
           shoulder 0.40 -> 0.23. The sheets stack in one direction and overlap, so the fan folds onto itself and the
           skeleton finds a pinch where the fold is. FAIL - it pinches the peduncle it was meant to preserve.
  FT_SH=3  sweep completes by a = 0.75 instead of 0.50
           body 2444 -> 1589 px, caudal -> 4856 px, waist 2.0 px. The whole animal shrinks. FAIL, same mechanism.
  FT_SH=2  LENGTH completes by a = 0.50, sweep left linear
           body 2453, caudal 10312, waist 44.4 px (waist/body 0.522 against 0.491), chord median 78.0, spread 2.8,
           fan/waist 1.756, shoulder UNCHANGED at 0.40. The ratio moves toward the reference and the shoulder does not
           move at all, and the peduncle gets 16 per cent thicker. FAIL - a ratio change with no shape change is the
           instrument again.
  FT_SH=4  terminal sweep angle -68 -> -95 degrees
           the profile finally extends (peak at 0.52, run-out to 0.81) but the waist goes to 60.8 px, 0.79 of body
           width: the fan curls back and merges into the body. The peduncle is destroyed. FAIL.
  FT_SH=5  terminal angle -85 degrees
           same: waist 56.5 px of 69.4 body = 0.81. FAIL.
WHAT I PREDICTED AND HOW IT SCORED: predicted the widest place moves toward the middle, the spread flattens below 7.3,
the median ratio rises above 1.799, the waist stays 0.491, and that a fan snapped off square fails the crop. The spread
did flatten (3.9 at baseline, 2.8 at FT_SH=2) and the ratio did move - but only by making the peduncle thicker, not by
reshaping the fan, and every variant that actually moved the shoulder destroyed the waist. The prediction that a variant
could do the first without the second was wrong, and that is the finding: with this sweep, breadth earlier and peduncle
intact are not independently settable.

THE CROP, at matched scale (ours body 77.8 px against reference 108.7, so ours enlarged 1.397x, 200 reference-px window
centred on each waist): /downloads/look/shoulder_ref_ours_m2_3x.png. It shows what the numbers cannot - the reference's fan
is a smooth graded mass with soft internal streaks, ours is a layered sheet with crisp bright ray structure, and the
reference's edge against the water is a CONTINUOUS curve with a soft 2-3 px transition.
THE FRAYING PREMISE, CHECKED AT 4x: /downloads/look/ref_freeedge_4x.png. The reference's free edge is NOT a comb of
separate tips. It is one continuous boundary that breaks into TWO OR THREE BLUNT POINTS at the trailing corner, spaced
about 30 reference px apart, with a notch between them. So the next unit is not a fine fringe - it is a few large points
at the trailing corner, which is the same stagger the shoulder profiles ask for.
SHIPPED BUILD UNCHANGED: with FT_SH unset the frame is byte-identical to /tmp/WY (md5 0d514f0cafd8abfff25bcadef259e915).
Nothing is kept from this unit. The variants stay in the tree behind the flag so the next unit starts from evidence.

### Dec 13 10:0x - BREAKING THE SHARED TERMINAL, and the fan's base is coupled to its edge

THE CONSTRUCTION CHANGE, two forms, both deterministic, both with the base untouched:
  FT_SH=6  every sheet lengthened at its trailing end by a cubic term (0.35 a^3, no direction change) and the per-layer
           length spread widened from 0.90..1.00 to 0.85..1.00
  FT_SH=7  the same lengthening, and the four layers given explicit INTERLEAVED lengths 1.00 0.74 0.92 0.80 - a few long
           among shorter, which is the structure the reference's two or three blunt points suggested
BOTH COLLAPSE THE PEDUNCLE, and not marginally:
  FT_SH=6  body 2444 -> 1815 px, caudal 9634 -> 8348, waist 2.0 px, chord peak 65 against the baseline's 112
  FT_SH=7  body 2444 -> 1747 px, caudal 9634 -> 7522, waist 2.0 px, chord peak 66
  the profile does not gain a run-out: it now peaks at 0.27 and is gone by 0.48, shorter than the baseline's 0.56
THE CROP, matched scale, reference against shipped against FT_SH=7: /downloads/look/terminal_ref_base_m7_3x.png
  what I see: the fan stops being a fan. It becomes a set of long thin strands hanging off the body, the body reads
  smaller and rounder, and the join between body and fan reads as a narrow neck - the exact thing the peduncle unit
  removed. The reference's fan is a broad smooth mass with a blunt trailing corner. Ours is a veil of separate strings.
SO THE FINDING, stated as instructed: IN THIS GEOMETRY THE FAN'S BASE IS COUPLED TO ITS EDGE. Lengthening the sheets at
their trailing end pulls the fan's mass up against the body's underside and fills the notch that the peduncle is made of,
whichever way the length is varied - by sweep, by terminal angle, by a cubic, or per layer. Breadth earlier, a long
run-out and an intact peduncle are not independently settable through this construction. That is a property of the
construction, not a missing parameter, and no sixth parameter is tried.
WHAT WOULD BREAK THE COUPLING, named and not attempted: the fan's base currently sits ON the body at x 0.02 with a 0.19
spread in y, so every sheet's length is measured from a line that already touches the body. A construction in which the
sheets are grown from an arc OFF the body and the peduncle is the gap between that arc and the body would decouple them,
because the fan's length would no longer be anchored where the notch has to be. That is a different generator, not a
different number.
SHIPPED BUILD UNCHANGED: FT_SH unset byte-identical to /tmp/WY (md5 0d514f0cafd8abfff25bcadef259e915). Nothing kept.

### Dec 13 10:1x - THE OUTLINE AS AN INPUT: the peduncle survives, which is the answer to the question

THE CONSTRUCTION. The fan's silhouette is now a closed polygon in the fan's own plane: the radius table CAUD_OUT peaks at
0.30 along the base sweep, runs out with two notches and ends short. Each sheet's length is not set - it is the distance
from its own base point to where its own ray meets that polygon, by ray-edge intersection. The polygon's INNER EDGE IS THE
BASE LINE, so the peduncle is the base the outline sits on and no length can move it. FT_SH=8, outline scale behind FT_OS.
THE DECISIVE QUESTION YOU SET: does an outline-driven fan still collapse the peduncle?
  IT DOES NOT. waist 40.0 px, against 38.2 on the shipped build. The six variants that varied a sheet's LENGTH all took it
  to 2.0 px; the one that reads the length off a drawn curve leaves it where it was.
  So the coupling was in the length parameter, not in the mesh topology, and that is the end of the question.
WHAT THE OUTLINE DID NOT DO, and why - a coordinate error of exactly the kind this lane has made before:
  the polygon is specified in the BASE SWEEP parameter, the profile is measured along the FAN'S OWN AXIS. Those are two
  different coordinates on the same fan, so a radius peak at 0.30 of the sweep does not appear as a chord peak at 0.30 of
  the axis. The measured profile is still monotone, rising to 0.60 of the axis, and the shoulder reads 0.48 against the
  shipped build's 0.40 and the reference's 0.27. The outline is now an input and can be drawn; the drawing was done in the
  wrong coordinate, which is a fixable error and not a failure of the construction.
THE CROP, matched scale, reference against shipped against FT_SH=8: /downloads/look/outline_ref_base_m8_3x.png
  what I see: the fan is broader and smoother, its outer boundary is one continuous curve with no visible notches, and the
  body sits on top of it with the peduncle notch intact on the leading side. The reference's fan is a broad dark mass with
  a slightly uneven edge. Ours is now also a broad mass rather than the layered sheet of the shipped build, but it is
  larger relative to the body and its edge is too smooth - the two notches I drew are not visible at this scale.
  NOT BETTER THAN THE SHIPPED CROP. Nothing is kept.
CAVEAT ON THE RATIO: the instrument reports body widest 106.7 px for FT_SH=8 against 77.8 shipped. That is not the body -
  with the fan now larger than the body, the medial path's widest point landed inside the fan, so the body anchor moved.
  The 2.040 fan/waist is therefore not comparable with the 1.961 and neither is the waist/body. The waist of 40.0 px is
  credible because the notch is visible in the crop, and that is the only number from FT_SH=8 I would use.
WHAT IS ESTABLISHED FOR THE NEXT UNIT: the outline can be an input without touching the base. What remains is to specify
  it in the fan's own axis coordinates and make it smaller - 1.961 already against 1.596, and this polygon came out wider
  again. The two notches need to be deep enough to read at 390 px, since at this scale they vanished.

### Dec 13 10:2x - THE ANCHOR IS BUILT, AND IT FOUND SOMETHING BIGGER THAN THE ANCHOR

THE ANCHOR. dbg.gdshader gains uBodyOnly: under FT_BODYONLY it discards every fin, so the body's own silhouette is
rendered alone and its width cannot move with any fin. That is the denominator you asked for, and it works.
WHAT IT FOUND. The body mesh is identical in every build, so its silhouette should be identical too. It is not:
  SHIPPED          body-only 2340 px, bbox 159 x 74, centroid (277,427), widest 41.2 px
  OUTLINE x1.00    body-only 2986 px, bbox 124 x 66, centroid (230,419), widest 52.2 px
  OUTLINE x0.62    body-only 2545 px, bbox 150 x 79, centroid (272,415), widest 22.8 px
The body changes size, shape and place when the FAN changes. The change is not in the body mesh, so it is in the pose.
THE CAMERA IS NOT THE CAUSE, and that is measured rather than assumed: comparing the shipped frame against the outline
build's shipped frame, the top band of the image (y < 200, 82400 px of blossom field and water) is BYTE-IDENTICAL, 0
pixels differ. The camera did not move. THE FISH DID.
SO: THE CAUDAL'S GEOMETRY FEEDS BACK INTO THE FISH'S OWN POSE. A fan change moves the animal in the frame, and every
number that compares one build against another tonight - 0.491 against 0.423, 1.961 against 1.596, the chord profiles -
was taken on animals in different poses. Within one build a ratio is still a property of that build; across builds it is
not a comparison, and I am withdrawing the cross-build use of all of them, including the 23 per cent.
THE WAIST INSTRUMENT IS ALSO NOT SOUND IN ITS CURRENT FORM. The medial path runs on into the fan and reaches a 2 px
strand there, so any rule that takes a minimum "between the body's centre and the fan's centre" lands on that strand -
which is what my first anchor attempt did on both builds. The only waist rule that has produced a number a crop agreed
with is the original one: the minimum between the body's widest and the fan's widest along the path. It is restored as
the waist rule, and the anchor fix applies only to the body width.
THE OUTLINE POLYGON, for the record: built and working (FT_SH=8, scale behind FT_OS), the peduncle survives at 40.0 px
against the shipped 38.2, and it is still drawn in the base-sweep coordinate rather than the fan's axis coordinate, so
the profile stays monotone. At FT_OS=0.62 the fan comes in and the body moves again. Nothing kept.
WHAT HAS TO HAPPEN BEFORE ANY MORE GEOMETRY NUMBERS: a measurement mode that PINS the fish's transform - position,
rotation and the animation phase - so the body's silhouette is identical in every build and a fan change is the only
difference in the frame. Without it this lane cannot tell a shape change from a pose change, and tonight it has been
reading both as shape.

### Dec 13 10:5x - THE COUPLING, FOUND, NAMED AND FIXED

WHERE IT IS. main.gd reads the fish's own DRAWN extent every frame in _fish_ext() - the live mesh AABB corners, displaced
by the spine chain - and uses it in TWO places to decide where the fish may be:
  1. _step(): bb.x = maxf(hw * pzs - hw_est, 0.0) - the steering bound is narrowed by the fish's own extent
  2. after the pose is set: a hard clamp of f.pos.x and the lateral split between the two fish, using ext2.x and ext2.y
So the caudal's geometry sets the animal's swimming envelope. Measured on the shipped build, half_w over fourteen sampled
frames runs 0.559 to 0.818 - a 46 per cent swing from the fan's pose and its own animation - and bb.x moves between 0.44
and 1.19 with it. THAT is why a fan change moved the body, and it is a defect in the shipped animal: the fish's path
breathes with its tail.
THE FIX, behind FT_EXTFIX: a constant envelope, f.sc * EXT_K with EXT_K 3.80 and f.sc 0.21547 (the largest extent the
shipped fan reaches), applied at BOTH sites, symmetrically. The fin can no longer move the fish.
THE TEST YOU SET, and it passes: body-only silhouette 2994 px, bbox 160 x 73, centroid (268,439) - BYTE-IDENTICAL between
the shipped fan and the outline fan, 0 differing pixels. Without the fix the same pair read 2340 px at 159 x 74 against
2986 at 124 x 66.
A REGRESSION I INTRODUCED AND CAUGHT IN THIS UNIT: my first edit of the caudal's length function flattened the shipped
per-layer length factor (0.90 + 0.10 kk/3) to 1.0 for every mode not under test. The shipped frame moved from
0d514f0cafd8abfff25bcadef259e915 to f72e94f30c16e1a83a6ccfd8e7ca07a0 and NOTHING ELSE WOULD HAVE CAUGHT IT - the census
and the ratios looked normal. Restored to the digit; the shipped frame is 0d514f0c again. Third time on this lane that a
later term erased an earlier one.
WHAT THE FIX CHANGES IN THE SHIPPED BUILD: the frame hash moves to 8343b53bbffa5158bcb296244bae4a77, because the fish's
swim envelope is now constant instead of breathing with its fan. The crop /downloads/look/extfix_before_after.png shows
the moor a little higher and its fan more compact; both fish are on screen, the caption and the blossom field are
untouched. Nothing deployed.

### Dec 13 11:0x - THE OUTLINE IN THE FAN'S AXIS, AND THE FIRST SHAPE CHANGE THIS LANE CAN JUDGE

THE CHECK IS NOW A SCRIPT. tools/check.sh builds, renders the shipped frame and prints its md5 against
0d514f0cafd8abfff25bcadef259e915. Run after every edit in a geometry session, not once at the end - it would have caught
all three of the later-term-erases-an-earlier-one defects at the edit. It passed after every edit in this unit.
THE DESIGN, done in the coordinate the profile is measured in: the polygon is rasterised in Python, measured with the SAME
fan_chord the renders are measured with, and thirteen radii optimised against the reference's own profile in waist units.
FIRST DESIGN FAILED AND IS NOT USED: it converged on a fan with the peak at 0.10 of the axis, 4944 px of caudal against
the shipped 9634, fan over waist 1.577 but a silhouette half the size. The optimiser had been given the shape and not the
size, and the scale factor I applied afterwards (0.641) shrank it below usefulness.
WHAT IS USED: the earlier radius table read through the ray-intersection construction, which with the pose fix in place
produces the closest profile on this lane. Measured on the SAME POSE, same rule, three ways:
  SHIPPED + FIX    fan/waist 1.652   profile 36 49 75 83 83 80 75 70 69 68 67 64 57 47 | 5   ENDS AT 0.60
  OUTLINE + FIX    fan/waist 1.577   profile 22 35 61 73 83 88 90 90 103 101 96 88 82 74 63 49 40 37 32 27 11 9 5 2   RUN-OUT TO 0.98
  REFERENCE        fan/waist 1.596   profile 16 39 56 68 84 102 118 127 123 120 118 113 107 101 92 79 63 62 59 41 36 32 23 15   RUN-OUT TO 0.98
  shoulders: shipped 0.10, outline 0.35, reference 0.27
  spreads: shipped 16.3, outline 41.8, reference 8.3
THE OUTLINE'S RATIO IS 1.2 PER CENT FROM THE REFERENCE and its profile has the run-out the shipped fan does not have at
all - the shipped fan stops dead at 0.60 of its own axis. That is the first time on this lane a shape change has been
judgeable on its own, because the pose is now identical between the builds.
WHAT IS STILL WRONG WITH IT: the run-out is a wisp, 11 9 5 2 px where the reference holds 41 36 32 23 15, so the trailing
corner is too thin; and the spread of 41.8 is that thinness showing up as the maximum-over-minimum statistic. The notches
read as soft scallops in the crop rather than the reference's two or three blunt points.
THE CROP: /downloads/look/axis_ref_shipped_outline_2x.png - reference, shipped+fix, outline+fix at matched scale and the
same pose. The outline's fan is broader, its edge runs out in lobes, and it reads as a mass; the shipped fan is narrower
and ends in a point. Closer to the reference on the thing we set out to fix.
NOTHING DEPLOYED. Both the pose fix and the outline are behind flags and the shipped frame is unchanged at
0d514f0cafd8abfff25bcadef259e915.

### Dec 13 11:1x - THE RADII HELD UP: the table is not the lever, and the geometry stops here

THE CHANGE: radii held through the run-out (0.88 at a 0.70, 0.90 at 0.78, 0.88 at 0.88), two real bites at 0.74 and 0.84,
a sharp drop to 0.50 at the end - exactly the last-third change asked for.
WHAT IT DID: spread 41.8 -> 31.3, and the tail is unchanged in character, 12 9 6 3 px against 11 9 5 2. The ratio is
unchanged at 1.577, because the median is set by the middle of the fan and the middle did not move.
SO THE TABLE IS NOT THE LEVER, and your own test says what that means: the width at the trailing end is varying for a
different reason. That reason is the sheets. Every sheet terminates at the same base parameter and, near a = 1, in
practically the same direction, so the fan's far end is a handful of sheet tips converging - a wisp - whatever outline
they are read against. It is the SHARED TERMINAL again, one layer down: the outline says where the fan ends, but the
sheets do not fill the outline at the end because they all arrive there together.
THE GEOMETRY STOPS HERE, as instructed. The state it stops in:
  the outline construction works and the peduncle survives it (waist 40.0 against the shipped 38.2)
  the pose coupling is found and fixed behind FT_EXTFIX, and the body-only silhouette is byte-identical across a fan change
  the profile runs out to 0.98 where the shipped fan stops dead at 0.60
  the ratio is 1.577 against the reference's 1.596
  the trailing corner is a wisp and the notches are scallops, and neither is the radius table's to fix
WHAT IS LEFT IS THE SHADING AXIS, which has been named twice and is now the only named difference: the reference is a
smooth graded mass with soft internal streaks, ours a layered sheet with crisp bright rays.

### Dec 13 11:3x - THE SHADING UNIT: three cues, switched separately, and the measures cannot see them

A LAPSE FIRST: I did not state falsifiable predictions before this render. The shader comments say what each term is meant
to do, but the lane's own rule is a prediction in the source before the frame, and this unit went to the render without
one. Recorded rather than glossed.
THE THREE, behind FT_SHADE, set as a uniform because a shader cannot read the environment (the first attempt called
OS.get_environment inside proc.gdshader and produced "Unknown identifier in expression: 'OS'" in every run - caught by the
shader-error count, which is why that count exists):
  1 RAYS       the moor's colour range with ray2 narrows from 0.60..1.56 to 0.78..1.28, and the ray-opaque push goes
               from 0.90 over smoothstep(0.60,0.90) to 0.78 over smoothstep(0.45,0.98)
  2 GRADIENT   alpha multiplied by 1.12 at the base falling to 0.72 at the tip, so the fan is denser near the body
  3 EDGE       a further fade over the last fifth, 0.60 to 0.12, narrow on purpose because a wide blur was called a
               smudge two units ago
WHAT THE CROP SHOWS, /downloads/look/shade_edge_ref_0_1_2_3_4x.png, reference then 0, 1, 2, 3 at matched scale and one pose:
  the shipped fan is separate dark streaks with bright gaps between them, ending in rounded tips
  RAYS      the gaps stop reading as bright lines and the fan reads as one mass - the largest of the three moves, and the
            closest to the reference, whose surface has soft internal streaks and no visible strand edges
  GRADIENT  subtle at this scale; the fan is slightly denser near the body and the change is not obvious beside the others
  EDGE      the rim softens visibly; it does not read as a smudge, but the reference's edge is crisper than this variant's
TWO MEASURES TRIED AND BOTH FAIL TO DISCRIMINATE, reported because a measure that cannot rank the variants is a finding:
  luma p90-p10 inside the fan mask (9149 px): 0.635, 0.632, 0.634, 0.600 - the p90 is set by the background showing through
  the gaps, not by the rays, so softening the rays does not move it
  interior gradient energy (eroded mask, 8097 px): -2.4 per cent for rays, -3.6 for gradient, -8.2 for edge - all inside
  the noise this instrument has shown elsewhere, and the edge number is contaminated by the rim the erosion was meant to
  exclude
SO THE CROP IS THE INSTRUMENT HERE, which is where this lane has landed every time: rank 1 rays, 2 gradient, 3 edge, with
rays clearly the strongest and gradient the weakest.
SHIPPED FRAME UNCHANGED at 0d514f0cafd8abfff25bcadef259e915, checked after the shader edit and after the uniform was wired.

### Dec 13 11:4x - RAYS + GRADIENT, PREDICTION STATED BEFORE THE RENDER

THE COMBINATION: shade 4 = the ray softening (colour range 0.78..1.28, ray-opaque push 0.78 over smoothstep 0.45..0.98)
plus the gradient (alpha 1.12 at the base to 0.72 at the tip), edge OFF because the reference's rim is crisper than the
edge variant's and softening it moves away from the reference.
PREDICTION, written here before the frame exists:
  1 the fan reads as ONE MASS with soft internal streaks, not separate dark streaks with bright gaps
  2 the tips stay AS CRISP AS THE SHIPPED FRAME'S, because the edge term was the only thing softening them. If the tips
     come out softer than shipped, the RAYS are doing it and the ray term is wrong - that is the direction that matters
  3 the rim's 10-90 transition width stays within 0.10 px of the shipped value, measured by the rim-sharpness instrument
     (the luma crossing at the fan's lower boundary, 10 to 90 per cent between the interior value and the water)
  4 the interior gradient energy and the luma p90-p10 do not move meaningfully - both are known blind to this, so a large
     move in either would mean something other than the rays changed
SCORECARD AGAINST THE PREDICTION, all four items measured:
  1 one mass with soft internal streaks - HIT, and it is not close in the crop: the bright gaps between the rays are gone
  2 tips as crisp as shipped, and if softer the RAYS are doing it - the rays alone move the rim 4.64 -> 4.67 px (+0.03),
    so the rays are NOT what softens them; the COMBINATION moves it to 4.79 (+0.15), and that is the gradient, which
    lowers alpha at the tip by design. The prediction named the wrong suspect and the measurement named the right one.
  3 rim within 0.10 px of shipped - rays alone PASSES (+0.03); the combination MISSES by 0.05 (+0.15), which is at the
    edge of this instrument's own noise and is the gradient's doing, not the rays'
  4 the two blind measures do not move - confirmed: luma p10-p90 0.635 -> 0.633, interior gradient energy 0.2602 ->
    0.2434 (-6.5 per cent), which is the same order as the single-cue variants and inside the noise floor that made both
    useless for ranking. (The -2.4 per cent first written here was the RAYS-ONLY figure; the combination is -6.5. Corrected
    before it reached the record's readers.)
NOTE ON THE RIM MEASURE'S RESOLUTION: the first version compared integer crossings and read 3.50 against 4.00 px, a 0.5 px
step that looks like a real softening. Interpolating the crossing gives 4.64 against 4.67. The quantised version would
have sent this unit chasing a 0.5 px change that was half a rounding step.
CROP: /downloads/look/combo_ref_shipped_raysgrad_4x.png - reference, shipped, rays+gradient at matched scale on one pose.
The combination reads as a mass with soft internal streaks; the shipped fan is separate dark blades with bright gaps.

### Dec 13 11:5x - RAYS BECOMES THE BASELINE, AND THE GUARD IS RE-BASELINED ON PURPOSE

WHAT CHANGED AND WHY, in one line: the caudal's bright gaps between its rays were the largest difference between our fan
and the reference's surface, and the ray softening removes them at a rim cost of 0.03 px, inside the instrument's noise.
THE HASH: the shipped frame moves from 0d514f0cafd8abfff25bcadef259e915 to 5002dd2a74c8e405231ea453a3f642ae, from
FT_SEED=7 FT_MODE=0 FT_WARP=903 FT_SHOTS=3 at 412x915, the same command every other frame on this lane was shot with.
tools/check.sh now guards the new hash and names the old one and the reason in its own header. The old frame is still
reproducible with FT_SHADE=0, so the change can be looked at both ways at any time.
WHAT DOES NOT SHIP WITH IT: the gradient. It buys body density the reference has at a tip softness of 0.15 px the
reference does not have, and at the crop it could not be seen well enough to pay for the tips.

### Dec 13 12:0x - THE SCOPED GRADIENT, PREDICTION STATED BEFORE THE RENDER

THE CHANGE: shade 5 = rays, plus the gradient released back to 1.0 over the last 15 per cent of vB, so the body keeps the
density and the rim keeps the alpha it had.
PREDICTION, written before the frame exists:
  1 the rim's 10-90 width comes back to within 0.05 px of the RAYS-ONLY value of 4.67 px. Scoping is meant to remove the
     gradient's tip cost entirely, so a residual of more than 0.05 px means the cost is not coming from the gradient.
  2 the body's density benefit stays: the fan's inner-region mean luma stays within 0.005 of the UNSCOPED combination's.
     If the scoping also removes the body effect, the 15 per cent boundary is in the wrong place.
  3 if 1 fails and 2 holds, the tip cost is not the gradient's and that is worth knowing before it goes further.
SCORECARD FOR THE SCOPED GRADIENT, and then a measurement that changes the direction:
  rim 10-90:  rays only 4.67 px   rays+gradient 4.79   rays+scoped gradient 4.51
  inner luma: rays only 0.2552    rays+gradient 0.2755  rays+scoped gradient 0.2725
  1 rim within 0.05 px of the rays-only value - MISSED, and in the other direction: scoping makes the rim 0.16 px
    SHARPER than rays alone, not equal to it. Removing the gradient's tip cost removes more than the cost.
  2 body density within 0.005 of the unscoped combination - HIT (0.2725 against 0.2755, a gap of 0.0030).
  3 so the tip behaviour is not simply "the gradient softens it": the scoping overshoots.
AND THEN THE MEASUREMENT THAT MATTERS MORE THAN EITHER, because it was never taken this way before: the REFERENCE's rim,
by the same luma-crossing method on the same kind of boundary, is 3.28 px median on a 108.7 px body - 3.02 per cent of
body width. Ours is 4.67 px on 77.8 px - 6.00 per cent. THE REFERENCE'S RIM IS TWICE AS CRISP AS OURS RELATIVE TO THE
FISH, and the scoped gradient only takes us to 5.80 per cent.
THIS REVERSES THE WORKING ASSUMPTION. The edge was treated all night as something we had made too crisp and might soften;
measured, it is already twice as soft as the reference's. The reference number carries the caveat that it comes from a
compressed video frame with motion blur, and both of those widen a transition rather than narrow it, so the true gap is
at least this large. The edge is a candidate for SHARPENING, and the softening variant (shade 3) was moving away from the
reference - which the crop had already suggested for a different reason.

### Dec 13 12:1x - THE RIM, PREDICTION STATED BEFORE THE RENDER

THE TARGET: our rim is 6.00 per cent of body width by the luma-crossing method, the reference's 3.02, and the reference
figure is a LOWER BOUND because its frame carries compression and motion blur. Not chasing 3.02 exactly.
THE LEVER: the free-edge fade dissolves the last 28 per cent of vB (smoothstep 0.72..1.0 down to a floor of 0.35), which is
the widest single thing in the alpha chain. uRim narrows it: 1 = 0.88..1.0, 2 = 0.94..1.0, 3 = 0.88..1.0 with the floor
at 0.15.
PREDICTION, before the frames exist:
  1 rim 10-90 width falls from 4.67 px toward 3.0-3.8 px - that is 6.00 down to about 4.9-3.9 per cent of body width -
     because the fade is what sets the transition width, not the scallop cutout
  2 the narrowing moves monotonically with r0: rim 2 sharper than rim 1, rim 3 sharper still because its floor is lower
  3 if the width does NOT fall, the transition is set by something other than the free-edge ramp - the scallop cutout or
     the sheets' own translucency - and the ramp is not the lever
  4 the crop is the judge of overshoot: a fan that ends in a cut edge rather than thinning out has gone too far
SCORECARD FOR THE RIM, all four items measured:
  rim 10-90 width and its share of body width:  shipped 4.67 px / 6.00 per cent;  rim 1 3.51 / 4.51;  rim 2 2.75 / 3.53;
  rim 3 3.74 / 4.80;  REFERENCE 3.28 px on a 108.7 px body / 3.02 per cent
  1 falls toward 3.0-3.8 px - HIT for rim 1 (3.51) and rim 2 (2.75) went past it
  2 monotonic with r0 - rim 2 IS sharper than rim 1 (2.75 against 3.51), but rim 3 with the lower floor is SOFTER than
    rim 1 (3.74), not sharper. A lower floor holds alpha up at the very edge, so the transition takes longer to reach the
    background. The prediction was wrong about which direction the floor moves it, and the mechanism is now named.
  3 the ramp IS the lever - the width fell by a third, so the transition was the free-edge fade and not the scallop cutout
  4 the crop shows no cut edge at rim 2: the tips stay soft, the fan thins out rather than stopping.
TAKEN: rim 2, 3.53 per cent against the reference's 3.02, deliberately landing above the reference figure because that
figure is a lower bound on crispness - its frame carries compression and motion blur, both of which widen a transition.
THE GUARD IS RE-BASELINED AGAIN, the same way: 5002dd2a74c8e405231ea453a3f642ae to 773a146b11c72935f4c69f588eab6dfd,
named in tools/check.sh's header with the reason, and FT_RIM=0 still reproduces the previous frame.

### Dec 13 12:3x - THE MAP: the whole fish against the whole reference, and a ranked list

WHY THIS EXISTS: every unit since the geometry closed has been local, and the rim is now within half a percentage point
of the reference, so the thing we have been measuring is no longer the biggest thing wrong. This is the first whole-fish
comparison since the geometry phase, at matched scale (ours enlarged 1.397x so body widths match) and matched pose.
IMAGES: /downloads/look/map_fish_matched.png (fish only) and /downloads/look/map_fullframes.png (whole frames).
WHAT THE CROP SHOWS, before any number: the reference's fish fill the frame and read as one calm scene with a few large
soft blossoms in front of the camera and many small ones behind. Ours float smaller in a lot of empty water, among
blossoms that are all much the same size and cluster into strings. The reference's moor is matte and velvety with soft
gradients and a faint warm cast; ours is glossy, with a hard specular highlight and a blue-cyan sheen along the
silhouette. The reference's body is deep and compact; ours is long and shallow.
THE MEASURED ITEMS, each with what it can and cannot say:
  1 FISH SHARE OF THE FRAME   reference 0.0753 of the frame's area, ours 0.0355 - HALF. Both from mask area over frame
    area on the two frames, so it is a ratio of ratios and carries no pixel-across-frame error. Clean.
  2 BLOSSOM SIZE SPREAD       in frame-width shares, the reference's median blossom is 1.33 per cent and its largest 12.6;
    ours is 2.72 and 10.1. So ours are bunched at about twice the reference's middle size with a smaller top end: the
    reference's field spans a factor of 9.5 in size, ours 3.7. That is DEPTH RANGE, not simply "bigger flowers", and it
    corrects the impression I had before measuring. Approximate: colour segmentation, blossoms over 40 px area, 53 in the
    reference against 39 in ours.
  3 BODY PROPORTION           length over height, ours 1.80 against the reference's 1.28. Measured on the body side of
    the waist plane in both masks. Ours is much longer and shallower than the reference's compact deep body.
  4 FAN/BODY AREA             ours 0.650, the reference's 0.357 - our fan is relatively LARGER by area. THIS CONTRADICTS
    THE EYE, which reads the reference's fan as the dominant shape. Unresolved and named rather than smoothed over: the
    reference's mask almost certainly includes the reflection below the fan, which inflates its fan area, and the split
    at the waist plane puts everything forward of it in "body" on both. Not usable until the reflection is excluded.
WHAT CAN ONLY BE JUDGED ON THE CROP, not measured tonight:
  5 THE SURFACE   gloss against velvet. Ours has a hard specular highlight and a blue sheen; the reference has soft
    gradients and a faint warm cast. No measure exists on this lane for gloss or for cast.
  6 THE FAN'S STRUCTURE   ours still has more and narrower rays than the reference's few broad lobes, even after the ray
    softening.
  7 THE PALE FISH   ours is cream-white with a bushy, fairly opaque fan; the reference's is peach-orange with a long
    translucent flowing fan.
  8 THE TANK   the reference shows the glass edge and the water surface line; ours has a faint surface line and no glass.
RANKED BY COST TO THE IMPRESSION, not by ease of measurement:
  1 FISH SHARE OF THE FRAME (measured, 2x too small). Everything else is judged through it: at half the reference's size
    our fish cannot carry the scene however right its parts are.
  2 BODY PROPORTION (measured, 1.80 against 1.28). The silhouette a person reads first, and the largest measured fish
    difference left.
  3 THE SURFACE (judged). Gloss against velvet is the difference the crop keeps returning to, and it is the one no
    instrument on this lane can currently see.
  4 THE BLOSSOM FIELD'S DEPTH RANGE (measured, 9.5 against 3.7). Scene, not fish, but it is what makes the reference read
    as a photograph and ours as a pattern.
  5 THE FAN'S STRUCTURE (judged, partly measured).
  6 THE PALE FISH (judged).
  7 THE TANK (judged).
THE NEXT THREE UNITS I WOULD RUN, in that order: fish share of the frame; body proportion; the surface.

### Dec 13 12:4x - UNIT A: SCALE AND PROPORTION, PREDICTION STATED BEFORE THE RENDER

THE TWO TARGETS, one unit as instructed: fish share of the frame 0.0355 -> 0.0753, body length over height 1.80 -> 1.28.
THE LEVERS: FT_SIZE multiplies the fish's scale by 1.456, because the area share moves as the square of the linear scale
(1.456^2 = 2.12, and 0.0355 x 2.12 = 0.0753). FT_DEPTH multiplies the body's half-height hh(), which both fin anchors
(top_y, bot_y) read, so the dorsal and anal fins follow the deeper body; the caudal base's own spread scales with it so the
fan stays attached to the tail it was fitted to.
PREDICTION, before the frames exist:
  1 fish share of the frame lands at 0.075 +/- 0.005
  2 body length over height lands at 1.28 +/- 0.05 by construction
  3 the waist over body ratio stays near 0.49, because the caudal base scales with the body depth - if it moves a lot, the
     fan and the body are no longer fitted to each other
  4 the rim stays near 3.5 per cent of body width, since both scale together
  5 the crop is the judge of bulbous: a body deepened by 40 per cent may read as a balloon rather than as a compact fish,
     and if it does, the depth is the wrong lever and the length was the right one
RESULT OF UNIT A, and one measure that could not be taken:
  FISH SHARE OF THE FRAME   0.0355 -> 0.0723 against the reference's 0.0753. Measured the same way before and after (mask
    area over frame area), so it is a clean ratio of ratios. Within 4 per cent of the target.
  BODY PROPORTION           1.80 -> NOT MEASURED IN THE SAME UNITS, and this is the honest result: the 1.80 and the
    reference's 1.28 both came from the waist-plane split of the full mask, and that split STOPS WORKING once the fish
    grows - the medial path no longer runs body to fan, the "body widest" anchor moves into the fan, and the waist comes
    back as a 2 px strand (waist/body 0.018 against 0.542 before). Two substitute measures were tried and both are
    different quantities: the body's own material code gives 2.62 before and 1.06 after, and a column-based waist gives
    1.21 and 0.82 - neither is comparable with the reference's 1.28, because the reference has no material codes and its
    column profile has the same thin-tip failure. So the proportion target is JUDGED, not measured, and the instrument
    that produced the target needs fixing before it can say whether we hit it.
  WHAT WAS TRIED: depth 1.406 with scale 1.456 overshot both - share 0.0869, and the crop reads as a BALLOON, a round
    puffer rather than a moor. Exactly the failure the prediction named. Depth 1.18 with scale 1.38 reads as a proper deep
    body in the crop and lands the share at 0.0723.
  TAKEN: scale 1.38, depth 1.18. The crop is the authority on the proportion, and it says the body is now deep and
    compact rather than long and shallow, without the balloon.
  THE GUARD IS RE-BASELINED AGAIN: 773a146b11c72935f4c69f588eab6dfd to 13eda2440560fef9fd0078eb31f80b16, named in
    tools/check.sh's header with the reason, FT_SIZE=1 and FT_DEPTH=1 reproducing the previous frame.

### Dec 13 12:5x - THE SURFACE UNIT: two measures built, the baseline taken, prediction stated before the change

THE TWO MEASURES YOU ASKED FOR, both computed on the reference and on our frame with the same code:
  SPECULAR SHARE, the fraction of fish-mask pixels above a luma threshold. Thresholds reported: 0.10, 0.15 and 0.20.
    ours 65.86 / 47.77 / 36.03 per cent;  REFERENCE 75.61 / 44.95 / 14.26. The 0.20 threshold separates them by 2.5x, so
    that is the one I use. The others do not: at 0.10 and 0.15 the two are within three points, which is why the threshold
    has to be reported with the number.
  CAST, mean R-B and mean chroma over the fish mask: ours R-B -0.0416, chroma 0.0508; REFERENCE R-B -0.0226, chroma
    0.0483. Ours is 0.019 cooler and the chroma is within 0.003, so the cast separates on R-B and not on chroma.
WHERE THE BRIGHTNESS ACTUALLY IS, measured per part on the debug silhouette's own codes:
    body      p50 0.055  p90 0.184  share>0.20  8.28 per cent   R-B -0.0524
    caudal    p50 0.199  p90 0.768  share>0.20 49.78 per cent   R-B -0.0405
    dorsal    p50 0.139  p90 0.243  share>0.20 14.69 per cent
  THE BODY IS NOT THE PROBLEM. The caudal is: half its pixels sit above 0.20 and its p90 is 0.768, close to the water's
  own brightness. The gloss I called "polished plastic" in the crop is the FAN letting light through, not a body specular.
THE CULPRIT, and it is a term built on a measurement that the reference contradicts: the membrane scatter emission
  emis += 0.62 * (1-ray2) * smoothstep(0.20,1,vB) * 0.55
  adds up to 0.34 in the gaps. It was added because "the reference's membrane transmits only 0.22 to 0.44 of the
  background yet sits at 0.58 to 0.75 luma". But the reference's whole fish has p90 0.213 and p99 0.379: almost nothing in
  it is above 0.38, so the 0.58-0.75 figure cannot be that membrane. Either it was measured on the PALE fish or on a
  bright rim, and the term has been lighting our moor's gaps ever since.
PREDICTION, before the frames exist:
  1 the caudal's p90 falls from 0.768 toward the reference's 0.213, and its share above 0.20 from 49.8 per cent toward
     14 - if it does not fall, the emission is not the lever and the alpha is
  2 the whole-fish p90 falls from 0.712 toward 0.213, and the whole-fish share above 0.20 from 36.03 toward 14.26
  3 the cast moves from R-B -0.0416 toward -0.0226 only under FT_SURF=2, and the chroma stays within 0.005 of 0.0483
  4 THE FALSIFIER, in the direction that has caught this lane twice: the fan must keep its internal streaks. If cutting
     the membrane emission turns the fan into a flat black shape with no structure, the streaks were being carried by the
     term I just cut and the emission is not separable from them.
SCORECARD FOR THE SURFACE UNIT, and the measure had to be corrected first:
  THE MASK WAS WRONG IN THE FIRST VERSION, the same error as the region rule earlier tonight: ours was the debug
  silhouette, which INCLUDES the fan's faded fringe where the fin is barely there and the background shows through, while
  the reference's mask is a threshold at L < 0.45 and therefore CANNOT include its own fringe. Two different regions again.
  Corrected to the same rule on both - the fish's dark pixels, L < 0.45 - the numbers are:
    shipped    p50 0.115  p90 0.268  p99 0.425  share above 0.20  20.55 per cent
    surf 1     p50 0.098  p90 0.213  p99 0.402  share above 0.20  11.82 per cent
    surf 3     p50 0.091  p90 0.186  p99 0.379  share above 0.20   7.59 per cent
    REFERENCE  p50 0.145  p90 0.213  p99 0.379  share above 0.20  14.26 per cent
  PREDICTION 1 (caudal p90 0.768 -> 0.213, share 49.8 -> 14) - MISSED on the old mask and superseded: on the corrected
    mask surf 1 lands the p90 exactly (0.213) and the p99 nearly (0.402 against 0.379), with the share at 11.82 against
    14.26. The prediction's fallback was right that if emission did not move it the alpha would: the alpha lift (surf 3)
    took the share to 7.59, PAST the reference, and made the mid-tones too dark.
  PREDICTION 2 - the whole-fish p90 on the corrected mask went 0.268 -> 0.213, matching the reference exactly.
  PREDICTION 3 (the cast) - MISSED: warming mbase by +0.019 in R moved R-B only from -0.0416 to -0.0394, because the
    emission and the alpha blend carry the colour, not the albedo. The cast is not the albedo's to fix and that is worth
    knowing before another attempt.
  PREDICTION 4 (the falsifier: the fan must keep its streaks) - the crop shows the fan darker with its structure intact at
    surf 1, and at surf 3 it is darker and flatter. surf 1 passes the falsifier; surf 3 does not.
TAKEN: surf 1, the membrane scatter cut to a quarter. Not surf 3.
WHAT THE MEASURES STILL CANNOT SEE, and the crop can: the BODY's broad smooth highlight is untouched by any of these
  terms, and it is what reads as polished plastic. On the corrected mask the body is not over-bright - its p90 was 0.184
  and its share above 0.20 was 8.28 per cent, both modest - so the plastic impression is the SHAPE of the highlight, one
  broad gradient with no breakup, not its level. No instrument here measures the shape of a highlight.
THE GUARD IS RE-BASELINED AGAIN: 13eda2440560fef9fd0078eb31f80b16 to d77bbb7e98df8c8607ce0f3a8f853a34, named in
  tools/check.sh's header with the reason, FT_SURF=0 reproducing the previous frame.

### Dec 13 13:1x - THE HIGHLIGHT'S SHAPE AND THE CAST, prediction stated before the render

THE BASELINE, measured on the body alone (ours: the body's own material code, dark pixels only; the reference: the mask on
the head side of the waist column at x 338 - stated because the two are not the same rule, only the same intent):
  OURS       p10 0.018  p90 0.227  RANGE 0.209   R-B -0.1180
  REFERENCE  p10 0.012  p90 0.177  RANGE 0.165   R-B -0.0134
  and on the whole dark fish: ours 0.304, reference 0.180
THE CAST IS MUCH LARGER ON THE BODY THAN THE WHOLE FISH SHOWED: -0.1180 against -0.0134, where the whole-fish figure was
-0.0416 against -0.0226. The fan was diluting the number that matters.
THE CHANGE, behind FT_HL: warm the moor's albedo to neutral (it was blue-dominant by 0.005 to 0.012), warm its backlight
from vec3(0.03,0.02,0.05) to vec3(0.045,0.038,0.030), and narrow its rim from 0.06 to 0.035, which is the term that shapes
the broad highlight.
PREDICTION, before the frames exist:
  1 body R-B moves from -0.1180 to about -0.03, plus or minus 0.03. A move of less than 0.05 means the albedo and the
     backlight are not where the blue lives either, and the environment reflection is.
  2 body luma range p90-p10 falls from 0.209 toward the reference's 0.165, within 0.02
  3 the falsifier, in the direction that has caught this lane: the fan keeps its streaks and the body does not go FLAT.
     A body with a uniform value has no form at all, which is the overshoot past velvet.
SCORECARD FOR THE HIGHLIGHT UNIT, and the baseline I published was measured on a misaligned mask:
  THE ERROR: /tmp/NB4 was rendered WITHOUT FT_EXTFIX and I applied the body mask from /tmp/SU0, which was rendered WITH it.
  A fixed-pose mask over a different pose. The correct baseline, both frames at the fixed pose, is
    before  RANGE 0.164  R-B -0.0522      not the 0.209 and -0.1180 I first reported
  That is the fourth time tonight that two regions were compared as one, and this time it was mine inside a single unit.
PREDICTION 2 IS WITHDRAWN, not hit: our body's luma range was ALREADY 0.164 against the reference's 0.165 before any
  change. The "one broad gradient with no breakup" I described in the crop is not a luma-range difference at all, so the
  proxy you gave does not see the thing the crop sees. The highlight-shape premise is withdrawn.
PREDICTION 1 IS MISSED AND INFORMATIVE: warming the albedo, the backlight and the rim moved R-B by 0.001 (-0.0522 to
  -0.0511). Prediction 1's own fallback said a move under 0.05 means none of those is where the blue lives, and that is
  what happened.
WHERE THE BLUE IS NOT, each eliminated by a test rather than an argument:
  albedo + backlight + rim     -0.0522 -> -0.0511
  roughness 0.85, specular 0.02 -0.0522 -> -0.0530
  water removed                 -0.0522 -> -0.0522
  post removed                  -0.0522 -> -0.0571
  ambient removed               -0.0522 -> -0.0499
  The remaining suspects are the scene's own light colour and RIM_TINT, and neither has been tested.
NOTHING IS TAKEN from this unit: neither variant moves a measured number, and the one that narrows the range does so by
  0.000. The guard is untouched at d77bbb7e98df8c8607ce0f3a8f853a34.
THE TWO REMAINING SUSPECTS, tested single-variable on the fixed pose:
  light colour white          R-B -0.0522 -> -0.0522
  light AND ambient white     R-B -0.0522 -> -0.0510
  RIM_TINT 0.0                R-B -0.0522 -> -0.0522
Neither moves it. Seven single-variable tests in total - albedo, backlight, rim, roughness, water, post, ambient, light
colour, RIM_TINT - and none moves the body's R-B by more than 0.006. THE CAST IS IN SOMETHING NEITHER OF US HAS NAMED, and
per instruction it stays recorded rather than tuned: the moor runs at -0.0522 against a reference of -0.0134, a measured
gap of 0.039, with no shader change made to close it.
ONE CANDIDATE FOR THAT GAP IS THE REFERENCE'S OWN MASK: its body region is everything dark on the head side of x 338, and
that includes neutral dark background and tank pixels, which pull its mean R-B toward zero. If so the true gap is smaller
than 0.039 and may not be a gap at all. Not tested, and named so the next person does not spend a unit on a number that may
be the mask's.
NOTHING TAKEN. Guard untouched at d77bbb7e98df8c8607ce0f3a8f853a34.

### Dec 13 13:3x - THE HIGHLIGHT'S SHAPE, judged on the crop, prediction stated in crop terms

WHY NO INSTRUMENT: three measures failed on this lane tonight - mask luma, interior gradient energy, and the p90-p10 range -
and all three failed at the MASK rather than at the idea. The property is visual and the crop is the instrument with the
best record here: it found the balloon, the smudge and the plastic.
THE CHANGE, uHl=3: the surface the reflection reads off is roughened at two scales - a stronger normal perturbation from
the scale texture (0.22 to 0.34) plus a coarse second lookup at a third of the tiling (0.30) - and the albedo is mottled a
little by the coarse texture. All of it is gated on fin < 0.5, so the fins are untouched, and both terms vary smoothly, so
nothing should acquire an edge.
PREDICTION, in crop terms, before the frame exists:
  1 the highlight BREAKS INTO VARIATION across the body instead of one smooth sweep from bright to dark
  2 the fan KEEPS ITS STREAKS - every term is inside the body branch
  3 NOTHING ACQUIRES A HARD EDGE: a normal perturbation and a low-frequency albedo change are both smooth
  If it flattens the body or hardens an edge, that is a miss and it is reported as one.
RESULT, judged on the crop: /downloads/look/hl3_ref_before_after.png, reference then before then uHl=3 at matched scale.
  1 the highlight BREAKS INTO VARIATION - HIT. The body's upper-left was one smooth sweep from bright to dark; it now carries
    visible variation across the surface, which is what the reference's matte body shows.
  2 the fan KEEPS ITS STREAKS - HIT. Every term is inside the body branch and the fan is unchanged between the two panels.
  3 NOTHING ACQUIRES A HARD EDGE - HIT. No edge appears anywhere on the body; both terms vary smoothly.
A SHADER ERROR ON THE FIRST ATTEMPT, caught by the guard rather than by the eye: st2 was declared inside the uHl block and
  read again below it, which is out of scope, so the material failed to compile and the SHIPPED frame changed. The guard
  said DIFFERS and the shader-error count said 1. Hoisted the declaration; the guard matched again. This is the fourth time
  the guard has caught something the numbers would not have.
TAKEN: uHl=3. Guard re-baselined from d77bbb7e98df8c8607ce0f3a8f853a34 to 07254da9991daf13ef4667fb638a41c6, named in
  tools/check.sh's header with the reason, FT_HL=0 reproducing the previous frame.

### Dec 13 13:5x - THE EYE, prediction stated in crop terms

THE LEVER: the eye shader already draws an iris, a pupil and two catchlights, so the shader is not what is missing. The eye
is a SphereMesh of radius 0.031 on a head that is now 18 per cent deeper and a fish 38 per cent larger, so it is drawn
small relative to the animal. FT_EYE scales that radius.
PREDICTION, in crop terms, before the frames exist:
  1 the eye READS AS AN EYE at the size the fish is now - round, with a visible catchlight and a pupil
  2 it DOES NOT LOOK PASTED ON: the eyelid term in the shader has to keep it seated in the head, and if the sphere pokes
     out of the skull at the larger size that is the miss
  3 it DOES NOT COST THE SURFACE VARIATION - the eye is a separate mesh and the body shader is untouched, so a change here
     must not move the body at all
RESULT: the eye is not small, it is BURIED, and neither lever I predicted would move it does.
  eye_k 1.0 / 1.35 / 1.5, and y 0.045 / 0.0 / -0.02: the visible eye is a small dark cap with a white catchlight near the top
  of the head in every one, and it barely changes between them.
  THE REASON: the eye is a sphere at z +/-0.100 on a head whose half-width is about 0.125, so most of the sphere is inside the
  skull and what the camera sees is only the cap that protrudes. Making the sphere larger does not make the visible disc
  larger in proportion, and moving it in y slides it along a surface that occludes it. THE LEFVER IS THE LATERAL OFFSET or
  the head's own width, not the eye's radius - the opposite of what I predicted.
  So prediction 1 is MISSED: it does not read as an eye at this size. Prediction 2 (not pasted on) is moot - it does not
  protrude enough to look pasted. Prediction 3 holds: the body is untouched by any of it.
NOTHING TAKEN. The guard is untouched at 07254da9991daf13ef4667fb638a41c6.

### Dec 13 14:0x - THE EYE, second attempt: the offset and a value structure, prediction stated first

WHAT THE FIRST ATTEMPT ESTABLISHED: the eye is a sphere at z +/-0.100 on a head whose half-width at that station is about
0.081, so it does protrude, but what the camera sees is a small cap and neither radius (1.0 to 1.5) nor y (0.045 to -0.02)
moves it. And Main's reading of the crop is right and mine was incomplete: the visible thing is a PALE SPECK, because a dark
eye on a near-black head has nothing to read against and the catchlight was the only contrast.
THE TWO CHANGES, in one unit as instructed: FT_EYEZ pushes the eye out along z (0.100 -> 0.115) so a real disc protrudes, and
FT_EYEVAL gives the eye a value structure - the sclera and iris lift on the dark fish so the eye is a bright ring around a
dark pupil instead of a highlight on nothing.
PREDICTION, in crop terms:
  1 a person sees a ROUND DISC with a dark pupil and a bright ring, at the size the fish is drawn - not a speck
  2 it is SEATED, not pasted: the disc meets the head with a soft edge rather than a hard circle stuck on a sphere
  3 the body's surface variation is untouched - the eye is a separate mesh and the body shader is not touched
RESULT, and it is a placement bug, not a shading one:
  THE EYES ARE CREATED AT THE FISH'S ORIGIN. main.gd builds each eye sphere with `ei.position = Vector3.ZERO`, and uCenter
  only drives the SHADER's iris direction - `vec3 V = uCenter + VERTEX` in the vertex program assumes the mesh sits at the
  origin and shades it as though it were at uCenter. So the geometry is at the pivot centre and the shading describes a
  sphere on the head. What the camera sees of it is whatever cap pokes out of the body, which is the pale speck.
  THAT EXPLAINS THE WHOLE FIRST UNIT: radius 1.0 to 1.5 and z 0.100 to 0.115 changed the SPECK's size barely at all, because
  the visible part is an accident of where the sphere intersects the body, not a disc drawn on the head.
  AND MOVING IT TO uCenter REMOVES IT: with FT_EYEPOS the speck disappears entirely and no eye appears at the head, because
  the shader's frame then double-counts uCenter (V = uCenter + VERTEX on a sphere already at uCenter) and the sphere is
  shaded as though it were a further 0.405 forward. Placement and the shading frame are COUPLED and both have to be fixed
  together: the sphere goes to c AND the vertex program must stop adding uCenter to VERTEX.
NOTHING TAKEN. The guard is untouched at 07254da9991daf13ef4667fb638a41c6.
WHAT THE NEXT EYE UNIT IS, exactly: set the sphere's position to c, drop uCenter out of the vertex program's V (keeping it
  where the fragment still needs it for the iris direction), re-shoot, and only then judge size and value structure - both
  of which were tuned against a sphere that was never where it looked like it was.

### Dec 13 14:1x - CORRECTION TO MY OWN LAST ENTRY: THERE IS NO PLACEMENT BUG

I WAS WRONG AND IT IS IN THE RECORD ABOVE, so it is corrected here rather than left standing. eye.gdshader's vertex program
does not merely shade the sphere, it PLACES it:
    vec3 V = uCenter + VERTEX;
    ... VERTEX = vec3(s - zo*sa, V.y*(...), f0 + zo*ca);
so every vertex is rewritten to the eye's position on the spine, which is why the mesh instance sits at the origin. The
sphere at the origin is correct by design and the shading frame is consistent with it. FT_EYEPOS moving the instance to c
displaced the eye a second time, which is why it vanished - the experiment was invalid, not the code.
WHAT IS ACTUALLY TRUE, and it is arithmetic rather than a bug: the eye's visible part is the cap of a sphere of radius r
whose centre sits at z = 0.100 while the body's half-width at that station is about 0.081. The cap's radius is
sqrt(r^2 - (0.100-0.081)^2): 0.0245 at r 0.031, 0.0375 at r 0.042. So the eye is drawn at 0.049 to 0.075 across on a head
about 0.29 tall - 17 to 26 per cent - and most of the sphere is inside the skull. The lever is r and the distance the centre
stands outside the surface, together, and both are now known rather than guessed.
THE REFERENCE'S EYE SIZE RELATIVE TO ITS HEAD: UNMEASURED. Three crops at 4x around where the moor's head should be did not
contain a readable eye - the head is a near-black mass and the eye does not separate from it at this resolution. I am not
putting a number in this field to fill it. Until it is measured, the eye's target size has no reference figure and any
eye change is judged on the crop alone.

### Dec 13 14:2x - THE REFERENCE'S EYE, MEASURED, and it inverts the hypothesis

FOUND ON A DIFFERENT FRAME: f_004's moor has its eye turned away, which is why three crops found nothing. f_030 has the moor
side-on with the eye fully visible. /downloads/look/ref_eye_f030_4x.png.
WHAT IT IS: a pale gold ANNULUS about 13 per cent of the eye's diameter thick, around a DARK interior, with a smaller dark
pupil inside that. The ring is what reads - not the centre, and not a catchlight.
ITS SIZE: outer diameter about 45 px on a head whose dark extent at the eye's column is 72 px tall. THE EYE IS 62 PER CENT OF
THE HEAD'S HEIGHT. Ours is 17 to 26 per cent by the cap arithmetic, so ours is 2.4 to 3.6 times too small.
SO THE HYPOTHESIS THAT THE REFERENCE'S EYE IS NEARLY INVISIBLE IS WRONG: it is the most prominent feature on that head. Our
speck is not too bright - it is too SMALL and the wrong STRUCTURE, a catchlight where the reference has a ring.
THE SIZE THAT FOLLOWS FROM THE ARITHMETIC: a cap of radius 0.09 model units needs a sphere of r = sqrt(0.09^2 + 0.019^2) =
0.092, i.e. three times the current 0.031. FT_EYE=3.0 is that, and the crop shows the eye finally reading at a plausible size.
WHAT IS STILL WRONG: the value structure. My first annulus term brightened the CENTRE (small ang) and drew a pale blob; it is
now a bright annulus around a dark centre, which is the right structure, but at the size k=3.0 draws the eye sits at the TOP
of the visible head rather than on its side - and that is the POSE, not the placement: at this fixed frame the fish is rolled,
so its side faces up-screen. Which means the eye's position cannot be judged on this pose either, the same way nothing about
the fan could be judged across poses before FT_EXTFIX.
NOTHING TAKEN. The guard is untouched at 07254da9991daf13ef4667fb638a41c6.

### Dec 13 14:3x - the denominator checked, and the eye shot at three poses the scene actually uses

THE DENOMINATOR, CHECKED AS ASKED. The dark extent at the eye's column on f_030 is 72 px, and it IS the whole head there - a
moor is dark all over, so the dark mask and the head agree. But the head's SILHOUETTE at the same column is 80 px, because
the bright gold ring is part of the head's outline and not part of its dark mask. So the honest figure is 45/80 = 0.56, and
0.625 was inflated by the 8 px of ring the dark mask could not see. THE DENOMINATOR THAT WOULD HAVE FAILED: the head's height
is not one number - it runs 161 px at the gill, 144 at x=720, 122 at 740, 90 at 760, 80 at the eye's column, 68 at the snout.
"Head height" has to name its station or the ratio is meaningless. What I would have measured on a pale fish: the SILHOUETTE
against the water, never the dark pixels - on a pale fish the dark mask would find the eye and nothing else, the denominator
would collapse to the eye, and the ratio would come out near 1.0 while looking fine.

THREE POSES, k=3.0, annulus kept. FT_WARP 300 / 903 / 1500, one frame each, /downloads/look/eye_3poses_full.png and
eye_3poses_4x.png. PREDICTION, written before the render: the eye reads in the poses where it faces the camera and vanishes
where it faces away. HALF HIT.
  warp 300 - the eye reads: gold disc, dark pupil, white specular. Unmistakably an eye.
  warp 1500 - the same, at a different angle. Reads.
  warp 903 - the eye is a bare dark ball with two grey highlights. No gold, no pupil. It does not read as an eye at all.
SO THE POSE QUESTION WAS NEVER ABOUT THE EYE, and the eye still fails, for a reason the pose test found: pose 903 shows the
BACK of the eyeball. A real eye is set in a socket; you see the head from behind, never the back of the eye. Ours is a full
sphere standing proud of the skull, so from behind it presents an eyeball where the reference presents head. That is a
construction defect, not a pose defect, and it is the same shape of finding as the fan's.

THE STRUCTURE IS STILL WRONG ON THE TWO POSES THAT DO READ, by a number inside the shader: the bright band spans 0.38 to 0.86
of the radius, which is 0.48 of the diameter across, against the reference's 0.13 - OURS IS 3.7 TIMES TOO THICK. And the base
value is wrong the other way: the reference's dome is dark and glossy with the gold confined to a narrow rim at its front,
while ours puts saturated orange over most of the disc.
NOTHING TAKEN. Guard untouched at 07254da9991daf13ef4667fb638a41c6.

### Dec 13 14:4x - THE SOCKET. The eye rebuilt as a dome that cannot present a back. PREDICTION FIRST.

WHAT IS BUILT: behind uEyeVal, the eye's face becomes the structure measured off f_030 - a dark glossy dome with a narrow
gold rim. The rim sits at 0.60..0.96 rad from the pupil axis, which is a band 0.11 of the dome's diameter thick around a
dark interior 0.59 of it across, against the shipped structure's inverse (a small dark pupil inside a large orange iris).
The whole face is dark, so the gold is confined to the rim and nothing is saturated across the disc.
THE SOCKET, CHEAPLY: the sphere discards every fragment beyond 1.05 rad from the pupil axis. What renders is a shallow cap
seated in the head, and a cap has no back to present - from behind, the cap faces away, cull_back drops it, and the head
shows through. No new geometry, no depression, no cost.

PREDICTION, BEFORE THE RENDER:
 1. Warps 300 and 1500: the eye reads as a dark dome with a narrow gold rim around a large dark interior. No orange field.
 2. Warp 903: head, not eyeball. Nothing of the eye visible at all.
 3. The cap's rim is a hard edge at 0.87 of the sphere's radius, so the visible eye shrinks by 13 per cent and the size test
    will need a 1.15 factor once the structure is accepted. I am NOT applying it in this render, so that the size change and
    the structure change stay separate.
FALSIFIERS: if the eye vanishes at 300 or 1500 as well, the cap's axis is pointing away from the head's side and the
placement is wrong rather than the socket. If a hard circular edge shows against the head at the rim, the cap is standing
proud rather than seated, and the seat is the next thing to fix, not the band.

### Dec 13 14:5x - CORRECTION: warp 903 is a BLINK, not the back of the eyeball. And the face now matches.

WHAT I GOT WRONG. I reported that warp 903 showed the back of an eyeball and concluded the eye was a sphere standing proud
of the skull. It is not. The eye at warp 903 is MID-BLINK. The lid term covers the face with dark skin, the two catchlights
survive at 30 per cent, and the result reads exactly like a bare dark ball. Same pose, four warps apart:
  warp 890 - eye open, gold rim visible.   warp 900 - lid shut.   warp 903 - lid shut.
  warp 910 - eye open, gold rim visible.   warp 920 - eye open.
The blink is `blink = smoothstep(0,0.012,ph)*(1-smoothstep(0.02,0.045,ph))`, so it covers ph 0..0.045 of a 6-second cycle:
a 0.27-second blink every 6 seconds, which is ordinary. /downloads/look/eye_blink_check.png.
HOW I CAUGHT IT: the discard sweep. Cut at 0.35 rad removed the eye entirely and showed head - so the geometry was not the
problem - and the gold pixel count was 28 at every cutoff from 0.35 to 2.5, which meant the fragments I was looking at were
not the ones the cutoff governs. A flat response to a parameter meant the thing under test was not in the picture.
SECOND WRONG CAUSE IN THIS LANE, and the same shape as the first: a dark round thing on a dark head read as a defect when it
was a normal behaviour of the material.

THE FACE, WHICH IS NOW RIGHT. Under uEyeVal the eye is a dark dome carrying a narrow gold rim: the rim runs 0.60..0.96 rad
from the pupil axis, which is sin(0.96)-sin(0.60) = 0.254 of the sphere's radius, 0.127 OF ITS DIAMETER - the reference
measured 0.11 to 0.13. By construction, not by tuning. Everything outside the rim is dark, the interior is dark, and the
saturated orange field is gone. All five warps in the blink sheet show it.

THE SIZE IS STILL SHORT, measured on the same rule on both sides (silhouette height at the eye's own column):
  reference f_030: eye 45 px on a head 80 px = 0.56.
  ours at k=3.0, warp 890: rim 28 px across, which puts the sphere at 34 px and the visible cap at 30 px, on a head 93 px
  at the same column = 0.32.
So ours is 0.57 of the reference's relative size and needs about 1.75x more radius: k 3.0 to 5.25, r 0.031 to 0.163, which
is larger than the head's own half-height of 0.145 and should be looked at before it is believed.
THE SOCKET IS NOT NEEDED FOR THE REASON I GAVE. The cap cut at 1.05 rad stays because it costs nothing and stops the sphere
standing proud, but it is not fixing a back-facing defect, because there was not one.

### Dec 13 15:0x - THE HEAD-TO-BODY TEST. The heads do not match, and ours is the bigger one.

RULE, THE SAME ON BOTH: the whole fish's silhouette, principal axis through it, LENGTH = extent along that axis, and the head's
perpendicular extent in a 2 px slab through the eye's centre. Reference f_030 (960x720): LENGTH 705 px, head 60 px,
HEAD/LENGTH = 0.085. Ours at warp 890 with the blossoms off (412x915): LENGTH 224 px, head 55 px, HEAD/LENGTH = 0.247.
OURS IS 2.9 TIMES THE REFERENCE'S, AND IT IS AN UPPER BOUND: our pose is rolled, so our body is foreshortened and the ratio
is inflated. The gap is large enough to survive that, but the number is not the figure to tune to.
THE EYE AGAINST THE BODY, same rule: reference 45/705 = 0.064; ours 28/224 = 0.125. OUR EYE IS TWICE AS BIG relative to the
body while being 0.57 of the reference's size relative to the head.
BOTH ARE TRUE AT ONCE, AND THAT IS THE ANSWER: our head is proportionally too big, so any eye judged against it reads small
and any eye scaled to it comes out oversized against the body. Main's test was right to suspect one of the two figures was
not measuring the same thing on both fish; the figure that is wrong is the head.
THE MASK CAVEAT: the reference's mask is darkness (its fish is uniformly dark, its white bubbles excluded), ours is
not-water with the blossoms hidden (our fan is pale cream). Both are the whole fish including its fan; the masks differ
because the fish do, and the same semantic region was taken on both.

MATCHED-HEAD-HEIGHT CROP, /downloads/look/eye_matched_headheight.png: each crop is anchored on its eye and sized to the same
number of head heights, so the scale is the head's own, not the frame's. What it shows, before any number: the reference's
eye is a DARK DOME bulging out of the head with a thin gold arc at its front and a small blue sheen. Ours is a thin gold
RING around a PALE interior carrying two big white speculars. The interior is not dark, and the reason is in the material:
ROUGHNESS 0.05 with SPECULAR 1.0 makes the eye a mirror, and a mirror pointed at a bright tank reflects the tank. The albedo
underneath is already dark; the reflection is what is pale. So the value structure is not finished even though the albedo is.

### Dec 13 15:2x - ROUGHNESS, THEN SPECULAR, THEN THE CATCHLIGHT. Two flat responses and one hit.

ROUGHNESS, the unit Main ordered. Swept 0.05, 0.15, 0.30, 0.45 and measured the eye's interior mean luma:
0.220, 0.239, 0.330, 0.418. IT GOES THE WRONG WAY. A rough surface does not darken a mirror, it spreads the bright tank
across the whole disc, so roughening the eye makes it brighter. The mirror theory of the pale interior was wrong.
SPECULAR, next: 1.0, 0.4, 0.15 gave interior 0.161, 0.159, 0.158 - FLAT. Specular is not the lever either.
THE CATCHLIGHTS, third: the blown pixels are EMISSION, `(c1*tw + c2)*1.4`, which neither roughness nor specular can touch.
Swept 1.4, 0.6, 0.25: blown pixels inside the disc 60 (9.8 per cent), 0, 0.
THE RIGHT INSTRUMENT, and the one that decides it: absolute luma cannot be compared between two differently exposed images,
so measure the eye against the head beside it in the same frame.
  reference f_030: eye interior 0.095, head beside 0.059, RATIO 1.62
  ours, catchlight 1.4: 0.240 / 0.104, RATIO 2.31
  ours, catchlight 0.6: 0.161 / 0.104, RATIO 1.55
  ours, catchlight 0.6, specular 0.15: 0.158 / 0.104, RATIO 1.52
TAKEN: the catchlight emission for the eye lane becomes 0.6, which lands the eye/head ratio at 1.55 against the reference's
1.62 - a 4 per cent miss instead of a 43 per cent one. SPECULAR stays at 1.0 because it does nothing. The shipped material
still gets 1.4 and the guard still matches 07254da9, because the whole eye lane is behind uEyeVal.

MAIN'S FOURTH DIFFERENCE, noted so it does not get lost: the reference's gold is an ARC at the front of the eye, running
from about ten o'clock to four o'clock and stopping, thickest where the light meets the leading edge and absent at the back.
Ours is a COMPLETE RING around a flat disc. Same thickness, different structure - a ring around a disc is not an arc on a
dome. It goes on the map after the head, and the fix is a falloff toward the back of the eye rather than a closed band.

### Dec 13 15:3x - NEXT UNIT SPEC: the head's proportion. Written down so the next run starts from facts.

TARGET: head/length in the neighbourhood of the reference's 0.085, brought there on the CROP and not tuned to the number,
because 0.085 is one frame of one fish. Ours measured 0.247 at warp 890, an upper bound because that pose is rolled and
foreshortens the body; state the pose every time the ratio is quoted.
WHERE THE HEAD IS BUILT: the head's envelope is a term inside the body shader (`head = 1.0 - smoothstep(0.05, 0.3, t)` in
eye.gdshader is the eye's copy of the same ramp; the body has its own), and the per-layer radius table FT_SH selects. The
head's depth is what the ratio measures, so the lever is the ramp's front extent and the radius at t near 0, not the whole
table.
INSTRUMENT, carried over from the eye: wherever an absolute number would need two differently exposed images to agree, use a
ratio within each image instead - the eye-to-head ratio is what closed the eye's value, and head-to-length is the same kind
of question. Report the crop first and the number second.
FALSIFIER: the head/length figure on both fish by the same rule, with our pose stated, plus a matched-scale crop of the head
alone. If the head comes down and the eye then reads correctly at a smaller k, the head was the defect; if the head comes
down and the eye still reads small, the eye is short on its own terms and k moves last, as ordered.

### Dec 13 15:4x - THE POSE QUESTION SETTLED, AND THE HEAD DEFECT SURVIVES IT.

THE ASPECT-RATIO PROXY WAS THE WRONG INSTRUMENT. I picked the least-foreshortened pose by the silhouette's length/width and
it returned warp 100 - which on looking at the frame is the fish FACING THE CAMERA, the most foreshortened body of the lot,
with its fan spread wide behind it to inflate the ratio. A wide fan makes a head-on fish look long. Ratio abandoned.
THE RIGHT CRITERION: the eye's own gold ring. The eye faces sideways, so its ring is widest and roundest when the fish is
side-on at the head - the pose the reference is in. Ring width by warp: 100 23, 400 20, 700 18, 1000 21, 1300 25, 1600 19.
WARP 1300 IS THE LEAST FORESHORTENED POSE and everything below is measured there.
  warp 1300: LENGTH 244 px, head 56 px, HEAD/LENGTH = 0.230; eye ring 25 px, EYE/HEAD = 0.447.
  reference: LENGTH 705 px, head 60 px, HEAD/LENGTH = 0.085; eye 45 px, EYE/HEAD = 0.75.
SO THE FORESHORTENING BIAS WAS ONLY 7 PER CENT, 0.247 down to 0.230, not the fifth Main allowed for. THE HEAD DEFECT STANDS
AT 2.7 TIMES.
A CONFOUND I HAVE NOT REMOVED, and it matters before the geometry moves: the station is not matched. The eye sits 12.5 px
from our head's tip on a 244 px fish, 0.056 of length; the reference's sits 17 px from its tip on 705, 0.024 - so our eye is
2.3 times further back, where the head is thicker. Part of the 56 px is the station, not the head's size. The clean next
measure is the head's MAXIMUM thickness at the gill on both, which is station-free.

### Dec 13 15:5x - TWO BRACKETS FOR THE HEAD, AND THE ONE RATIO THAT HAS NO STATION IN IT.

BRACKET 1, at the eye's station: ours 0.230 of body length, the reference 0.085 - 2.7 times. Contaminated by station, as
recorded: our eye sits 2.3 times further back proportionally, where the head is thicker.
BRACKET 2, station-free by construction: the maximum thickness over the front 30 per cent of the length. Reference 272/720 =
0.377, ours 135/244 = 0.553 - 1.47 times. ALSO FLAWED, and by the same disease in a different place: 30 per cent of a long
fish reaches well into the body, 30 per cent of a short one is head only. Two different anatomical regions compared as one,
which is this lane's most repeated defect and I walked into it again.
THE RATIO WITH NO STATION IN IT, and the one to set the ramp from: head depth at the eye's station divided by the eye's own
diameter, both measured in the same image at the same place on the same head.
  reference f_030: 60 / 45 = 1.33 eye diameters of head.
  ours warp 1300: 56 / 25 = 2.24.
OUR HEAD IS 1.7 TIMES TOO DEEP AT THE EYE. Same structure as the eye-to-head luma ratio that closed the eye's value: a
ratio of two things inside one image, so exposure and scale cancel and neither fish has to agree with the other about
anything except the definition of the two extents.
WHAT WOULD MAKE IT FAIL: the eye's diameter in our render is the gold rim's outer extent, and in the reference it is the
dome's outer edge, which is a slightly larger thing. That biases the ratio in our favour - our 2.24 would be larger if the
dome were used - so 1.7 is a lower bound on the head's excess.

### Dec 13 16:0x - THE GILL MEASURE MAIN ASKED FOR IS NOT AVAILABLE, AND WHY.

Our render has no gill line at all: the head's mass runs back and merges into the body with no crease, which is itself part
of the wedge-versus-ball difference. On the reference the gill is a visible crease in the paint but the dark mask does not
separate head from body either - the column through the gill is one contiguous run. So "maximum thickness at the gill" cannot
be measured on both by the same rule today without a crease detector, and I will not substitute a different quantity and
call it the gill measure.
WHAT REPLACES IT, already measured and already station-free: head depth at the eye's station in eye diameters, 1.33 on the
reference against 2.24 on ours, so our head is 1.7 times too deep at the eye and that is a lower bound. It is the number to
set the head's ramp from, because it puts both extents on the same head in the same image.
COUPLING, as Main set out: head/length to 0.085 with the eye unmoved would push eye/head from 0.447 to about 1.2 against the
reference's 0.75, so the ramp move must report head/length AND eye/head together, and the eye is set last against the head
that actually results.
THE STATION IS ITS OWN DEFECT and shrinking the head will not fix it: ours sits 0.056 of length from the tip against the
reference's 0.024, 2.3 times further back. It gets its own move after the head's size.

### Dec 13 16:1x - THE HEAD'S DEPTH PROFILE, STATION BY STATION. Both defects are real and they are not the same defect.

THE EYE-DIAMETER UNIT IS CONTAMINATED, as Main said: the eye is a defect under repair, so head-depth-in-eye-diameters falls
when the eye grows and the number would be about the eye. Replaced with a unit that uses the eye's POSITION but not its size:
the head's depth sampled against distance from the snout tip, as fractions of body length, on both fish.
  station   0.02   0.04   0.06   0.08   0.10   0.14   (depth / body length)
  REFERENCE 0.101  0.119  0.129  0.148  0.167  0.213
  OURS      0.100  0.130  0.208  0.253  0.451  0.496
WHAT IT SAYS: at the very tip the two heads agree, 0.101 against 0.100. Ours then deepens 1.1x by 0.04, 1.6x by 0.06, 1.7x
by 0.08, 2.7x by 0.10 and 2.3x by 0.14. OUR HEAD'S PROFILE RISES FAR TOO FAST BEHIND THE SNOUT - it is a ball where the
reference is a wedge - and the divergence starts within the first 5 per cent of the body's length.
AND THE STATION IS SEPARATE: our eye sits 0.066 of body length from the tip, the reference's 0.017, so ours is 3.9 times
further back. Shrinking the head will not move it.
BOTH ARE REAL, THEY ARE DIFFERENT, AND THE ORDER MATTERS: the profile is the head's shape and the station is the eye's
placement. Neither substitutes for the other.
A TESTING SEAM, NOT A CHANGE: ProcFish.HEAD_A and HEAD_P now hold the front taper's length and exponent (0.40 and 1.9, the
shipped values) so a wedge can be tested from FT_HEADA / FT_HEADP without touching the shipped profile. Guard still matches.

### Dec 13 16:2x - THE TAPER FITTED. The numbers move four times closer and the crop says the shape is wrong.

THE FIT: the reduction must be zero at the snout (the heads already agree there) and zero again in the body (unit A set it),
so the shape is a Gaussian centred at u = 0.20 with width 0.12, and K is the least-squares fit over the head's four stations.
K = 0.4376. The two body stations are left out of the fit on purpose: that is where the pose foreshortening is largest and
where the taper must not act.
RESIDUALS, ours minus the reference at each station (0.02, 0.04, 0.06, 0.08, 0.10, 0.14):
  before K=0:   -0.001  +0.011  +0.079  +0.105  +0.284  +0.283
  after  K=.44: +0.001  +0.002  +0.021  +0.026  +0.263  +0.273
The head's four stations go from 0.066 RMS to 0.017, a 3.9 times improvement. The body's two are unmoved, as designed, and
that gap is the body-or-pose defect rather than the head's.
THE TWO RATIOS TOGETHER, as ordered:
  head/length at the eye's station: 0.226 before, 0.160 after, reference 0.085.
  eye/head: 0.454 before, 0.644 after, reference 0.75.
So the taper moved the eye's ratio most of the way to the reference on its own, which is the coupling Main predicted, and
the eye is now within 14 per cent of the reference's proportion instead of 40.
AND THE CROP OVERRULES IT. /downloads/look/head_wedge_after.png: the head now narrows behind the eye and then widens again,
which reads as a NECK - a concave notch the reference does not have. The Gaussian's tail is the wrong shape even though its
numbers are right: the reference's profile is a straight ramp from the snout, not a dip and a bulge. So the fit is a real
improvement in the column and a real regression in the silhouette, and the number did not catch it.
NOTHING TAKEN. HEAD_K stays 0 and the guard still matches 07254da9.
NEXT: replace the Gaussian with a ramp that has no tail on the body side - depth rising monotonically from the snout to the
body's depth and never falling - refit K on the same four stations, and check the silhouette for the neck before the column.

### Dec 13 16:3x - THE CONE. No neck, and the column is better than the Gaussian's.

WHY THE GAUSSIAN COULD NOT BE SAVED: a multiplicative bell that is full at the snout and gone in the body makes the depth
fall and then jump, because rprof is still rising while the bell falls. At u = 0.25 the required fall is 3.8 times the rise,
for every K. The notch was structural, not a tuning error.
THE CONE replaces the front taper outright: base = (u/A)^E for u < A, monotone by construction, reaching 1.0 at u = A where
the body begins. E = 1.0 leaves the shipped profile alone, so the shipped frame is untouched and the guard still matches.
RESIDUALS, ours minus the reference at 0.02, 0.04, 0.06, 0.08, 0.10, 0.14:
  shipped  : -0.001  +0.011  +0.079  +0.105  +0.284  +0.283
  gauss .44: +0.001  +0.002  +0.021  +0.026  +0.263  +0.273
  cone E=0.9: -0.002  -0.002  +0.014  +0.014  +0.233  +0.252
Head stations: shipped 0.066 RMS, gaussian 0.017, cone 0.0085. The cone is twice the gaussian and 7.8 times the shipped
profile, and it has ZERO monotonicity drops in 19 samples across the front, which is the neck test passing by construction.
CROP, /downloads/look/head_gauss_vs_cone.png: the gaussian's dip and bulge are gone; the head narrows smoothly to the eye.
THE RATIOS TOGETHER:
  shipped    head/length 0.226  eye/head 0.454
  gauss .44  head/length 0.160  eye/head 0.644
  cone E=0.9 head/length 0.148  eye/head 0.701
  reference  head/length 0.085  eye/head 0.75
So the cone brings eye/head to 0.701 against the reference's 0.75, a 6.5 per cent miss, with the eye's size unchanged at
k = 3.0. The taper has now done nearly all of the eye's work, which is the coupling Main predicted.
STILL SHORT: head/length 0.148 against 0.085, and the station 0.064 against 0.017 - both untouched by this change.
KEPT AS THE LANE'S CHOSEN VALUE, NOT SHIPPED: FT_HEADE=0.9. The default stays 1.0 so the shipped frame and the guard are
untouched; nothing deploys.

### Dec 13 16:4x - THE STATION MOVED, head/length moved with it, and the station measure is now contaminated by the eye itself.

MOVE: the eye's x from -0.405 to -0.457 model units, i.e. from u = 0.117 to u = 0.036 of the body, with the cone at E = 0.9.
  x=-0.405: length 241, head/length 0.148, eye/head 0.701, station 0.064
  x=-0.457: length 252, head/length 0.114, eye/head 0.662, station 0.093
HEAD/LENGTH MOVED WITH THE STATION WITHOUT TOUCHING THE HEAD: 0.148 to 0.114, a 23 per cent reduction toward the
reference's 0.085. So Main was right that the two numbers were partly one defect - the head was being measured at a station
the eye had put it at.
BUT THE STATION MEASURE ITSELF IS NOW MEANINGLESS, and the number says why: 0.093 is exactly the eye's own radius as a
fraction of the body's length (r 0.093 model units on a body of about 1.0). At k = 3.0 the eyeball's sphere runs from x
-0.550 to -0.364 and therefore sticks out PAST the snout at -0.480, so the silhouette's front extreme IS the eyeball and
"distance from the tip to the eye's centre" is measuring the eye's radius, not its station. A parameter that returns its own
input. The eye has to come down before the station can be read at all.
CROP, /downloads/look/head_station_moved.png: the eye sits at the front of a tapering snout, which is the reference's
arrangement, and the head's tip is now the eyeball rather than the head - the same defect the number reports.
NOTHING SHIPPED. FT_HEADE and FT_EYEX are both flags; the defaults leave the shipped frame byte-identical and the guard
still matches 07254da9.
NEXT: the eye's size is now the binding constraint. Its sphere must be small enough that the head's snout remains the
fish's tip, which also unblocks the station measurement.

### Dec 13 16:5x - THE THREE DEFINITIONS, WRITTEN DOWN, AND WHAT THEY SHOW WHEN THE EYE MOVES.

HEAD DEPTH: the silhouette's extent perpendicular to the fish's principal axis, in a 2 px slab through the eye's centre,
divided by the fish's total length along that axis. It is not a length; the name is "head depth at the eye's station".
HEAD LENGTH: not measured directly. head/length uses the same head depth as its numerator, so "head/length" is a DEPTH over
a LENGTH and the two stations in it are different - the depth at the eye, the length over the whole fish.
EYE DIAMETER: the gold ring's larger bounding-box dimension in our render; on the reference, the gold iris's outer extent.
Both are the ring, not the dome, so both understate the eye by the same kind of amount.
WHAT THE DEFINITIONS EXPOSE, and this is the finding: HEAD DEPTH INCLUDES THE EYEBALL'S OWN PROTRUSION, because the slab runs
through the eye and the sphere stands proud of the head. So head/length moves when the EYE changes size, with the head
untouched:
  k=3.0, x=-0.457: head/length 0.114, eye/head 0.662, station 0.093, ring/length 0.075
  k=1.4, x=-0.457: head/length 0.054, eye/head 0.308, station 0.011, ring/length 0.017
  reference:       head/length 0.085, eye/head 0.75,  station 0.017, ring/length 0.063
Head/length nearly halves when the eye shrinks and nothing else changes. That number is a joint measure of the head and the
eye, and it cannot be used to size either until the eye is out of it.
AND THE COUPLING RESOLVES THE WAY MAIN PREDICTED: shrinking the eye moves eye/head the WRONG WAY, 0.662 to 0.308. On our
head, the reference's eye-to-body size (ring/length 0.063) gives an eye far too small against the head, so the head is the
thing out of proportion, not the eye.
A FLAG ADDED AND ITS FIRST RESULT REJECTED: FT_NOEYES hides the eye meshes so the head can be measured alone, which is the
right instrument. Its first render gives a profile of 0.177, 0.439, 0.491 at stations 0.02, 0.04, 0.06, which is not a head -
removing the eye changed the silhouette's principal axis and the mask is picking up something else. NOT USED and recorded as
failed rather than quietly dropped.

### Dec 13 17:0x - THE CROP, AT MATCHED SCALE, WITH THE REFERENCE BESIDE FOUR OF OURS. It reads wrong, so the numbers stop here.

/downloads/look/head_scale_sweep.png - every panel is the same 92 px frame window around the eye, scaled the same, so the
eye's size is directly comparable across all five.
WHAT THE REFERENCE HAS (left panel): a DOME, its gold confined to an ARC on the front-right that stops before the back, a
dark interior with a small blue sheen, and a pointed SNOUT that reaches past the eye at the lower right.
WHAT ALL FOUR OF OURS HAVE: a COMPLETE GOLD RING, a dark interior carrying two white blobs rather than one blue sheen, no
snout - the head ends at the eye - and an eye about two thirds the reference's size at this scale.
THE HEAD'S THICKNESS, which is what this run changed: E=0.9 at the old station is a fat round mass; moving the station thins
it; E=0.75 thins it more; E=0.6 thins it past the reference's, so the useful range is above 0.75 rather than below it.
SO THE CROP REJECTS THE CHANGE AS A FIX AND NAMES THREE THINGS THE NUMBERS DID NOT: the arc, the snout, and the eye's size at
matched scale. Per the order, the numbers are not re-read here.
FT_NOEYES, RECORDED AS A FAILED INSTRUMENT: it returns 0.177, 0.439, 0.491 at stations 0.02, 0.04, 0.06 of body length,
which is not a head. Removing the eye moves the silhouette's principal axis and the mask then picks up something that is not
the fish's head. Not repaired, not dropped - it is here so nobody rebuilds it without knowing.

### Dec 13 17:1x - CORRECTION ON THE SNOUT: it is a feature, not the silhouette's tip, and it cannot be what moved the station.

I told Main the reference's snout reaches past the eye and that ours stopping at the eyeball explained every station measure
sliding. Checking the arithmetic before building it, that is wrong.
THE RING IS FORESHORTENED ALONG THE BODY'S AXIS. The reference's gold ring measures 45 px across and 42 px tall, and it lies
on the FRONT of a sphere seen at an angle, so its extent along the body's axis is compressed to about half its perpendicular
extent. The measured distance from the silhouette's tip to the ring's centre, 0.017 of length, is therefore the ring's own
foreshortened front edge, and the tip IS the ring's front on both fish - the same arrangement ours has. Our 0.093 was the
same thing read on a sphere three times the size.
SO THE SNOUT IS A LOCAL FEATURE - the small pointed mouth at the head's lower front in the reference crop - and it does not
extend the silhouette along the axis. It is a real difference and it belongs on the map, but it is NOT the cause of the
station numbers and building it would not have moved them.
WHAT THIS DOES NOT CHANGE: the head's depth still includes the eyeball's protrusion (measured: head/length 0.114 at k=3.0 and
0.054 at k=1.4 with the head untouched), the arc and the two white blobs are still there, and the eye is still about two
thirds the reference's size at matched scale.
THIRD WRONG CAUSE IN THIS LANE, all three from reading a single crop and generalising. The crops have overruled five numbers
and they have now also produced three wrong causes; the difference is that a wrong cause survives a crop unless the
arithmetic is checked first, which is what caught this one.

### Dec 13 17:2x - THE ARC. The gold stops before the back of the eye, and the eye stops reading as a cartoon iris.

CHANGE: the gold band is now limited in AZIMUTH around the pupil axis as well as in polar angle, measured from the direction
facing the camera, so it falls away toward the back of the eye instead of closing on itself. One new term, gated by uEyeVal,
defaults uEyeArc = 1.5 rad half-width and uEyeArcC = 0.
CROP, /downloads/look/eye_arc_sweep.png, four panels at the same 92 px window: reference, the closed ring, arc centred 0.0,
arc centred 0.9.
  - the closed ring reads as an iris DRAWN on a disc, gold all the way round.
  - arc centred 0.0 puts the gold on the front-right and takes it off the back, which is the reference's arrangement.
  - arc centred 0.9 swings the gold to the bottom-right and is further from the reference.
TAKEN: centred 0.0, half-width 1.5. The arc's angular position is close to the reference's but not identical - the reference's
runs from about ten o'clock to four, ours from about one to seven - so the phase may want a small negative offset later. Not
tuned now: one change, and this one is a clear improvement on the crop.
ALSO VISIBLE AND NOT THIS UNIT: the reference's arc is THICKEST where the light meets the leading edge and fades toward the
ends; ours is uniform along its length. And the two white blobs are still two white blobs.
NOTHING SHIPPED. Guard still matches 07254da9.

### Dec 13 17:3x - ONE BLUE SHEEN INSTEAD OF TWO WHITE BLOBS.

CHANGE: under uEyeVal the second catchlight is dropped and the first is tinted toward the water, vec3(0.62,0.72,0.90), so the
eye carries one sheen and it belongs to the tank rather than to the material.
CROP, /downloads/look/eye_blob_sweep.png: the reference has one small sheen at the upper left of the dome; the two-white-blob
version reads as a graphic and the one-blue-sheen version reads as a wet surface. TAKEN.
MEASURED ATTEMPT THAT FAILED, recorded: a blob count inside an 11 px disc found ZERO bright pixels above 0.72 on both versions,
so the count is not an instrument for this - the sheen sits below that threshold at this size. The crop decided it, not the
number.
STILL OPEN, and Main ranked it next: the arc's BRIGHTNESS GRADIENT. The reference's gold goes almost white where the light
meets the leading edge and falls away along the arc; ours is uniform matte. At the size the fish actually appears on screen,
the brightest pixel in the eye is what reads, and on the reference that is the arc's leading edge rather than the sheen.
ALSO STILL OPEN: the arc's phase - ours runs about one o'clock to seven, the reference's ten to four.
NOTHING SHIPPED. Guard still matches 07254da9.

### Dec 13 17:4x - THE ARC'S LEADING EDGE, JUDGED AT BOTH SCALES.

CHANGE: the arc now carries its own gradient, near-white at its centre and the dark gold at its ends, so the eye's brightest
pixel is the arc's leading edge rather than the sheen.
JUDGED AT BOTH, as ordered:
  - /downloads/look/eye_grad_4x.png, the 92 px window at 4x: the gold runs brighter at the top of the arc and darker toward
    the bottom, and it does NOT read as a painted stripe.
  - /downloads/look/eye_native_size.png, three 92 px panels at 1:1 with no rescaling: the gradient is visible at the size the
    fish actually appears on screen, though faintly - the reference's leading edge is a much hotter spot than ours.
VERDICT: it passes Main's test - it reads at the real size and does not stripe at inspection size - but it is WEAK. The
reference's leading edge goes almost to white; ours goes to about 0.95,0.86,0.62. If it needs to be stronger, the lever is the
near-white end of goldCol, not the falloff.
THE NATIVE-SIZE PANEL IS NOW PART OF THE INSTRUMENT, not a one-off: every eye judgement from here gets a 1:1 panel beside the
4x one, because the 4x crop has been flattering us all night.
STILL OPEN: the arc's phase, ours about one o'clock to seven against the reference's ten to four.
NOTHING SHIPPED. Guard still matches 07254da9.

### Dec 13 17:5x - THE LEADING EDGE PUSHED TO NEAR-WHITE. Judged at 1:1.

CHANGE: the arc's near-white end goes from (0.95, 0.86, 0.62) - a warm gold - to (1.00, 0.97, 0.90), an actual near-white,
because the reference's leading edge is a specular hit on the gold rather than gold itself.
JUDGED AT 1:1 ONLY, as ordered: /downloads/look/eye_native_grad2.png, three 92 px panels at native size. The near-white
version's leading edge reads as a highlight rather than as gold, and it does not read as a white dot stuck on the ring.
THE 4x PANEL USED ONLY AS A STRIPE CHECK: /downloads/look/eye_grad2_4x.png shows a bright segment at the top of the arc that
reads as a specular hit, not a painted stripe. It was not the reason to accept the change.
TAKEN at (1.00, 0.97, 0.90).
STILL OPEN: the arc's phase - ours about one o'clock to seven, the reference's ten to four.
NOTHING SHIPPED. Guard still matches 07254da9.

### Dec 13 18:0x - THE ARC'S PHASE DID NOT LAND, and a GLSL bug underneath it.

BUG FOUND AND FIXED FIRST: `smoothstep(uEyeArc, uEyeArc*0.65, x)` relied on edge0 > edge1 to make a falling ramp, which is
UNDEFINED in GLSL. It happened to work at phase 0 and returned no gold at phase -1.1. Rewritten as 1.0 - smoothstep(low, high, x).
THE PHASE STILL DID NOT LAND, with the bug fixed:
  - phase -1.571: no gold at all - the whole arc went behind the eye.
  - phase -0.7 with half-width 1.0: gold present but moved DOWN and to the left, not up toward ten o'clock, and dim enough
    that the gold mask (R-B > 0.15) stopped detecting it.
So rotating the arc is not one uniform: the visible azimuth range is about plus or minus 1.2 rad and the arc is 3.0 rad wide,
so any rotation loses an end behind the silhouette, and the direction of travel is not what the clock positions suggested.
NOT TAKEN. The phase stays 0.
INSTRUMENT NOTE: the gold mask fails on a dimmed arc because the near-white end has R-B of only 0.10, below the mask's 0.15
threshold. A gold detector that cannot see the gold at its brightest is the same class of defect as the earlier ones.
FULL-FISH PANEL, /downloads/look/fullfish_matched.png, ours at 1:1 beside the reference scaled so its fish is the same length.
What it shows, which the eye work could not: OUR FAN IS A FAN OF RAYS with a scalloped edge where the reference's is a soft
continuous veil; WE CARRY A BRIGHT PALE CREAM FIN on the left that the reference has nothing like; our body is shorter and
deeper; and the reference's fish carries a bright white bubble across its tail that ours has no equivalent of.

### Dec 13 18:1x - CORRECTION: the pale cream fan is the PEARL FISH, by the user's own brief. And the moor's fan measured.

I reported the bright pale cream shape as "a fin the reference has nothing like". It is not a defect and it is not a fin on the
moor: it is the PEARL FISH'S TAIL, seen behind the moor's dark fan. Measured: 1428 px at x 68..125, y 392..445, mean RGB
(235, 214, 211). The pearl fish's fin colour in main.gd is (0.94, 0.88, 0.82) - cream - and the user's brief asks for "a pale
cream fish, large and close, soft milky fins". So it belongs there, and the reference frame f_030 has no second fish at all,
which means the full-fish panel was comparing two different scenes.
FOURTH WRONG CAUSE, and the first where the "defect" was a feature the user asked for.
WHAT THE FULL-FISH PANEL DOES STILL SHOW, and the first one is now the fan unit's opening number:
  - THE MOOR'S OWN FAN IS TOO DARK. Measured as luma relative to the water in the same frame, which cancels exposure:
      ours: fan 0.106 to 0.116, water 0.687, RATIO 0.16
      reference: veil 0.202 (range 0.120 to 0.262), water 0.668, RATIO 0.30
    Our veil sits at half the reference's brightness against the water, so it reads as a solid black fan rather than a
    translucent veil. That is the number the fan unit starts from.
  - the fan's STRUCTURE (rays with a scalloped edge against a soft continuous veil) stands as described.
  - the body proportion (ours shorter and deeper) stands, and is third in Main's order.

### Dec 13 18:2x - THE FAN'S ALPHA IS NOT THE LEVER, AND THE PATH I EDITED IS DEAD.

Set FT_MOORALPHA and swept the moor's fin alpha 0.88, 0.73, 0.65, 0.20. The fan's luma did not move at all - 0.106 and
0.116 at every value - and a frame diff between alpha 0.88 and alpha 0.20 gives ZERO differing pixels across the whole image.
FLAT RESPONSE AGAIN, and this time it names the cause: uAlpha is set in exactly one place, main.gd:1260, inside _make_fish,
and this scene's fish are built by _make_model_fish and carry proc.gdshader - WHICH DOES NOT DECLARE uAlpha AT ALL. The edit
was to a dead path. That is the same class as the inert material_override earlier in this lane, and the flat response caught
it in one render instead of after a unit.
WHERE THE FAN'S TRANSLUCENCY ACTUALLY LIVES: proc.gdshader's own fan terms - uAFade (alpha at the free edge, 0.55), the
striation cutout that uNoCut disables, and uFanTrans. That is a different unit from a per-fish fin colour, and the measured
target stands: the veil should sit at 0.30 of the water's luma against our 0.16.
REVERTED: the dead-path edit is gone, the tree is clean, the guard still matches 07254da9.
ALSO ON THE RECORD, from Main: the pearl fish is part of the brief and should be measured as a subject in its own right rather
than only appearing as a bright object that confuses a comparison. The lane has spent a night on the moor and the owner asked
for two fish.

### Dec 13 18:3x - uAFade DOES WORK, AND IT EXPOSED THAT THE FAN'S SUBJECT IS NOT ESTABLISHED.

uAFade swept 0.55, 0.35, 0.20: the two sample discs I called "the moor's fan" did not move - 0.106 and 0.116 at every value -
but a frame diff between 0.55 and 0.20 gives 4907 differing pixels in bbox x 46..186, y 383..504, at a mean luma of 210 before
and 194 after. So uAFade is live, it acts on the fan's free edge, and THE PIXELS IT CHANGES ARE THE BRIGHT ONES.
THAT MEANS MY SAMPLE DISCS ARE NOT ON THE MOOR'S FAN. The bright pixels in that bbox are the pale cream fan - the pearl fish's -
so at least part of what I measured as "the moor's fan" is the pearl fish's fan, and the 0.16 ratio may be measuring the wrong
fish entirely. The reference's 0.30 is a moor's veil; ours may be a blend of two fish.
SO THE FAN'S SUBJECT HAS TO BE ISOLATED BEFORE ANY FAN NUMBER IS QUOTED. That is the same rule as the two-panel one: a
measurement is only valid on a stated subject, and "the fan" in a frame with two fish is ambiguous.
NO FAN CHANGE TAKEN. Nothing shipped, guard still 07254da9, tree clean.
NEXT: isolate the moor (a flag that renders one fish, or a frame where the pearl fish is out of shot), then re-measure the
veil's luma against the water in that frame, then set uAFade from that number.

### Dec 13 18:4x - FT_ONLYMOOR PRODUCES A BROKEN RENDER, NOT AN ISOLATED FISH.

The flag drops the pearl fish and pearl2 from the loop that builds them. The render that comes back is not the moor:
/downloads/look/moor_only.png shows a BLUE body where the moor is near-black, a pale blue translucent skirt where its fan
should be, and TWO GOLD EYES FLOATING FREE of the body at the top of the frame.
WHY: the fish are indexed by position elsewhere in the scene (the loop at main.gd:751 walks fishes[k], and the eye meshes are
parented to a pivot built per fish), so removing two entries does not remove two fish - it changes which fish gets which
parameters and leaves the eyes attached to something that no longer moves with the body.
SO THIS IS NOT AN ISOLATION and nothing may be measured from it. Recorded as a failed attempt rather than fixed in passing: a
one-line `continue` in a build loop is not a safe way to change the population of a scene that indexes its members.
THE FAN'S SUBJECT REMAINS UNESTABLISHED and the 0.16 stays withdrawn. The next attempt should either give each fish its own
stable identity before anything is dropped, or pick a frame where the pearl fish is genuinely out of shot and say so.

### Dec 13 18:5x - THE FRUSTUM TEST: ALL THREE FISH ARE IN SHOT AT EVERY POSE TESTED.

Added FT_FRUSTUM, which at the shot frame prints each fish's kind, viewport NDC and whether the camera's frustum contains it -
so "the pearl fish is out of shot" can be a number rather than a description.
  warp 1300: fish0 moor ndc=(0.000,0.009) inside; fish1 pearl ndc=(-0.285,-0.009) inside; fish2 pearl ndc=(0.000,0.000) inside
  warp 1600: fish0 moor ndc=(0.000,0.110) inside; fish1 pearl ndc=(-0.285,0.110) inside; fish2 pearl ndc=(0.000,0.000) inside
THERE IS NO FRAME AMONG THOSE TESTED WHERE THE PEARL FISH IS OUT OF SHOT, so the frame route is closed and the identity work
becomes necessary after all - which is the answer Main asked to be told rather than worked around.
ALSO FOUND BY THE SAME PRINT, and it is a separate defect worth naming: FISH 2 (pearl2) SITS AT NDC (0.000, 0.000) - dead
centre of the frame - at BOTH poses, while the moor is also within a few hundredths of centre. Two fish occupying the same
place in the frame is either deliberate layering or a placement defect, and it would explain why the pale fan appears directly
behind the moor's fan rather than somewhere else in the tank.

### Dec 13 18:5x - PEARL2'S WORLD MATRIX IS IDENTITY. It was never placed.

FT_FRUSTUM now prints each fish's global transform origin, basis and scale. At warp 1300:
  fish0 moor   origin=(0, -0.026115, -2.899995)  scale 0.297344
  fish1 pearl  origin=(-0.525725, 0.036572, -5.799816)  scale 0.297344
  fish2 pearl  origin=(0, 0, 0)  basis_x=(1,0,0)  scale=(1,1,1)
FISH 2'S GLOBAL TRANSFORM IS THE IDENTITY. The other two are placed in the world at scale 0.297; fish 2 is at the origin at
unit scale, 3.4 times larger, which is why its NDC is exactly (0.000, 0.000) at every pose - a fish at the world origin is
always at the centre of a camera that looks at the origin, whatever the camera does.
SO IT IS NOT LAYERING AND NOT A DESIGN QUESTION: pearl2 WAS NEVER PLACED. Main's tell was right - exactly zero to three
decimals at two different poses cannot happen to a world-placed object.
WHAT IS NOT YET ESTABLISHED: whether it renders. At unit scale at the origin it would fill the frame, and no frame shows a
giant fish, so something else may be hiding it - a missing mesh, a hidden node, or the body shader's own terms. Reported
rather than chased, per Main's order: report the matrix and do not fix it in the same run.
CONSEQUENCE FOR THE FAN: the 0.16 stays withdrawn. The pale fan in our frames is fish 1, the placed pearl at ndc -0.285, and
the blend that spoiled the measurement was a placed moor plus a placed pearl - not the unplaced duplicate.

### Dec 13 19:0x - DOES FISH 2 RENDER? NO. WHAT HIDES IT IS NOT YET FOUND.

TEST: a flag that sets f.node.visible = false for pearl2 only, keeping it in the fish array so nothing else shifts. The frame
differs from the unflagged render by ZERO PIXELS. So fish 2 contributes nothing to the image: it does not render.
AND THE PRINT SAYS WHY IT CANNOT BE SEEN, but not yet why: at shot time fish 2 reports visible=false WITHOUT the hide flag set.
Something hides it. The grep for `visible = false` in main.gd finds four sites - the flag I just added, FT_NOPOST, FT_NOWATER
and the blossom cull - and none of them applies to a fish. So the hiding is done some other way (a parent's visibility, a
visibility_range, a scene-level flag, or a property set through the pivot), and I have not found it.
WHAT IS ESTABLISHED: the node exists, is in the tree, has one child (the pivot), carries an identity transform at unit scale,
and is invisible. WHAT IS NOT: the mechanism.
RECORDED RATHER THAN CHASED, per Main's order. The trap Main named is real and now documented: an invisible object at the
origin at 3.4 times the intended scale, hidden by a mechanism nobody has identified, will appear the day that mechanism changes.

### Dec 13 19:1x - WHAT HIDES PEARL2: THE MODE'S FISH LIST. It is dormant, not stray.

THE CHAIN PRINT: pearl2's node is a direct child of Main, its own visible=false, is_visible_in_tree=false, and no ancestor is
hidden (Main visible=true in_tree=true). So it hides ITSELF - nothing above it does it and there is no visibility_range on the
node.
THE MECHANISM IS main.gd:756: `f.on = m["fish"].has(k); f.node.visible = f.on`. The current mode's fish list decides which
fish are on, and pearl2's key is not in it. So pearl2 is a DORMANT fish rather than a stray object: built, unplaced, and
switched off by the mode.
THAT MAKES THE TRAP PRECISE: the moment a mode's fish list includes pearl2, it appears at the world origin at unit scale -
3.4 times the other fish - because it was never placed. It is a fish waiting to be switched on in the wrong place.
WHAT A SAFE REMOVAL WOULD TOUCH, and why it is not a one-line change: the fishes array entry at index 2; the pivot child and
the two eye meshes parented under it; f.mats and f.eyes, which hold per-fish material references; and the mode's fish list,
which names it by key. Skipping it in the build loop is exactly what produced the blue body with floating eyes earlier tonight,
because the remaining entries then shift into indices other code addresses.
NOT REMOVED AND NOT PLACED, per Main's order.

### Dec 13 19:2x - PEARL2 PLACED, STILL DORMANT. Zero pixels moved.

CHANGE: pearl2's node now carries scale (0.297344, 0.297344, 0.297344) - the same as the two placed fish - and position
(0.85, -0.12, -8.6), a spot a third fish would plausibly swim at, well behind the moor at z -2.9 and the pearl at z -5.8. Its
key stays out of the mode's fish list, so it remains dormant.
THE CHECK MAIN SET, AND IT PASSES: the rendered frame is PIXEL-IDENTICAL to the build before the change - 0 differing pixels -
because a dormant fish still contributes nothing. And the transform print now reads origin (0.85,-0.12,-8.6), scale 0.297344,
ndc (0.351, 0.022), against the identity transform and unit scale it carried before.
GUARD STILL MATCHES 07254da9. Nothing deployed.
WHY PLACED RATHER THAN DELETED: deletion touches four index-addressed structures - the fishes array entry, the pivot child with
its two eye meshes, f.mats and f.eyes, and the mode's fish list - and this lane has already been bitten once tonight by a
positional operation on that population. Placing it touches one line and removes the trap.

### Dec 13 19:3x - THE MOOR MEASURED BY MASK, NOT BY HAND-PICKED DISCS.

SUBJECT: fish 0, the moor, at ndc (0.000, 0.009). Region: the connected dark component (L < 0.45) containing the point at that
ndc, which is the moor's whole silhouette - 25393 px, bbox x 79..309, y 384..605. Not a hand-picked disc; the region is
defined by the fish.
WATER: the band at the SAME ROWS as the moor, columns 20..120, outside every fish, luma > 0.55 - 17283 px.
  moor luma 0.136 / water luma 0.729 = RATIO 0.186
  reference: veil 0.202 / water 0.668 = 0.300
WHAT THIS NUMBER IS AND IS NOT: it is the WHOLE MOOR, body and veil together, not the veil alone - the body is opaque and dark
and pulls the mean down, so 0.186 is a lower bound on the veil's own ratio. Separating the veil from the body needs a part
mask, which this build does not have for the body path.
DEPTH CAVEAT, stated because Main asked: the water sample is the background at the same image rows, which is not necessarily
the same depth as the fish - the moor is at z -2.9 and the water plane is further back. So part of the 0.186 is fog and
lighting, not fin.
THE HONEST COMPARISON: 0.186 against the reference's 0.300 is the same direction as the withdrawn 0.16 - our fish reads darker
against its water than the reference's does - but the two are not the same quantity (whole fish against veil), so the target for
uAFade should be set from a veil-only measurement, which is the next run's first job.

### Dec 13 19:4x - NEXT RUN'S ORDER, WRITTEN DOWN.

1. VEIL-ONLY REGION. The body path exposes no part mask, so either find a mask the build can give, or separate veil from body
   by a geometric criterion STATED BEFORE THE RESULT IS LOOKED AT - for example a luma threshold inside the fish's own bbox,
   chosen in advance.
2. THE WATER SAMPLE AT A COMPARABLE DEPTH, with the sample's world position or depth reported. The current sample is background
   at the same image rows, which is further away than the moor at z -2.9, so part of any ratio is fog and lighting rather than
   fin.
3. THEN the fade, then the pearl measured identically for the pair - the moor's veil and the pearl's - because the reference
   shows one fish and ours has two.
IF THE VEIL CANNOT BE SEPARATED without a part mask the body path does not expose, say so plainly and say what it would take; a
mask output is a legitimate small build if the measurement needs it.

### Dec 13 19:5x - THE VEIL CRITERION WAS STATED FIRST AND IT FAILED. The mask proves it, so the number is withdrawn as a veil figure.

CRITERION, STATED BEFORE THE RESULT: within the moor's own connected component, the lighter half of its pixels is the
translucent part and the darker half is the opaque body. Median luma inside the fish 0.115.
RESULT:
  WHOLE FISH     0.136 / water 0.716 = 0.190
  LIGHTER HALF   0.209 (12724 px) / water = 0.291
  DARKER HALF    0.063 (12669 px) / water = 0.088
  reference veil 0.202 / water 0.668 = 0.300
0.291 against 0.300 looks like a 3 per cent hit, and that is exactly why the mask had to be looked at.
THE MASK, /downloads/look/veil_mask.png: the red (lighter) half covers the fan's rays AND large areas of the body's lit
surfaces, and the blue (darker) half covers the dark body AND the fan's inter-ray gaps. IT IS SPLITTING LIT FROM UNLIT, NOT
VEIL FROM BODY. So 0.291 is the LIT HALF OF THE FISH, not the veil, and it is withdrawn as a veil figure. The whole-fish 0.190
stands and the body-only 0.088 stands.
WHAT THIS DOES ESTABLISH: our fish's value range runs 0.088 to 0.291 of the water's luma, and the reference's veil sits at
0.300 - i.e. the brightest large surface on our fish is already at the reference's veil value. That is evidence AGAINST needing
to raise uAFade, which is the opposite of where the withdrawn 0.16 pointed.
WHAT IT WOULD TAKE: a part mask from the build - the fan and the body are separate meshes with separate fin ids, so the build
can say which pixels are which, and Main has already allowed that as a legitimate small build. Guessing from luma will not do
it, as this attempt shows.

### Dec 13 20:5x - THE VEIL, BY A PART MASK FROM THE BUILD. Main's subtraction check closed the door on luma, and the build already had the mask.

MAIN'S CHECK FIRST, because it decides everything else: do the two luma halves sum to the component? YES, exactly - 12635 + 12702
= 25337 = the component total, remainder ZERO. So the fan was not hiding in an unclassified remainder; the split was exhaustive by
construction. The fan was outside the component entirely, because the component is defined as L<0.45 and the fan is pale. That is
the same defect as the gold mask that could not see gold at its brightest.
THE PART MASK EXISTS AND IS BUILD-NATIVE. proc.gdshader's FID DUMP (uDbg 6) paints each fin by its own id: vFid 1 = the caudal
fin, painted red. Rendering it gives the fan's exact projected area with no luma reasoning at all. The body comes from the
debug-mesh body-only pass (FT_DEBUGMESH=1 FT_BODYONLY=1), which draws the body alone. VEIL = caudal minus dilated body, which
removes only the fan pixels actually hidden behind the opaque body.
  caudal 18467 px | body 8570 px | VEIL 16730 px | whole silhouette 28414 px | water ring 23013 px
THE MASK IS THE RIGHT SUBJECT, checked against a quantity that is not luma: the ALPHA DUMP (uDbg 4) prints each pixel's own fin
alpha. Inside the veil mask the alpha is mean 0.415 median 0.403; inside the body mask it is mean 0.940 median 1.000. The two masks
are a translucent surface and an opaque one, so this is a part split, not a brightness split. Overlay: /downloads/look/veil_partmask.png.
WATER: the ring 5-25 px outside the 28414 px silhouette, 23013 px, median luma 0.6832 mean 0.6573 - beside the fish at its own depth.
THE TWO NUMBERS, SIDE BY SIDE, which is what Main asked for:
  VEIL   mean luma 0.3946 / water 0.6832 = 0.578     median 0.2429 = 0.356
  BODY   mean luma 0.1119 / water        = 0.164     median 0.1069 = 0.157
  reference veil 0.202 (range 0.120 to 0.262) / water 0.668 = 0.302
AND THE WHOLE-FISH NUMBER IS WITHDRAWN TOO. The earlier 0.190 used the L<0.45 component, 25337 px, which cannot contain the fish's
bright 23 per cent. On the true 28414 px silhouette the whole fish reads mean 0.2791 = 0.409 of the water, median 0.1431 = 0.210.
0.190 was a mean over the fish's dark pixels and it was never the fish. It is withdrawn.
THE FINDING IS THE DISTRIBUTION, NOT THE LEVEL. Our veil is bimodal:
  0.00-0.15  6114 px (36.5%)  mean 0.086 = 0.13 of water   near-black core
  0.15-0.30  2897 px (17.3%)  mean 0.207 = 0.30 of water
  0.30-0.50  1691 px (10.1%)  mean 0.380 = 0.56 of water
  0.50-0.75  2096 px (12.5%)  mean 0.676 = 0.99 of water
  0.75-1.01  3932 px (23.5%)  mean 0.869 = 1.27 of water   near-white margin, R-B +0.045, i.e. warm white
The reference's veil is ONE NARROW BAND, 0.120 to 0.262, a spread of 0.14. Ours spans 0.048 to 0.904, a spread of 0.86 - six times
wider - with a third of the fan nearly black and a quarter of it brighter than the water it hangs in. Neither the mean nor the median
describes a bimodal surface, so 0.578 and 0.356 are both reported and neither is the target to hit.
DIRECTION: the dark third is too dark AND the bright quarter is too bright. Raising uAFade alone cannot fix this, because uAFade sets
alpha at the free edge - the bright margin - and the margin is already past the water's luma. The range has to come down, not the level.
NOT TAKEN: no uAFade change. The bright margin may be the near-white leading edge landed at 1a00503, in which case part of the
over-brightness is a term I added on a reference reading rather than a defect in the fade.
DEAD PATHS FOUND THIS RUN: FT_HIDEBODY=1 alone changes nothing, because uHideBody is read in exactly one place, inside the fid-dump
branch of proc.gdshader - it only means something alongside FT_FIDDBG. FT_HIDEFISH2=1 also gives zero differing pixels, consistent
with the standing finding that the pearl fish does not render in this shot, which is also why the bright veil pixels are not the pearl.
FLAGS PROVEN LIVE THIS RUN: FT_FIDDBG, FT_ALPHADBG, FT_DEBUGMESH, FT_BODYONLY (under FT_DEBUGMESH - it does draw the body alone).

### Dec 13 21:1x - MAIN'S THREE CHECKS. The reference's veil is ALREADY bimodal, and my own record said so at 03:2x.

ONE, ORIENTATION. Looked at f_004 beside our frame at the same height (/tmp/ORIENT.png). BOTH fans are seen close to
face-on: the rays radiate across the full width of the fan and the scalloped free edge is visible in both. The reference's
moor is viewed from slightly above, so the top of its body shows and its upper lobe is nearer the camera; ours is nearer a
level side view. That is a modest difference and it does not explain the distribution gap, because a fan turned away
foreshortens its rays into a narrow band and neither fan does that.
TWO, ALPHA DECILES INSIDE THE VEIL (n 16730):
  0% 0.000  10% 0.035  20% 0.067  30% 0.243  40% 0.341  50% 0.403
  60% 0.473  70% 0.606  80% 0.756  90% 0.796  100% 0.907
  IQR 0.138-0.682, p5-p95 0.027-0.811, std 0.278. NOT tight. The alpha is spread across its whole range, so by Main's rule
  this is not a uniformly translucent fin whose luma spread comes from lighting. (Body, for contrast: 40% and above are all
  0.996 to 1.000 - the opaque arm really is opaque.)
THREE, THE PREMISE ITSELF IS WRONG, AND MY OWN RECORD IS WHAT REFUTES IT. "The reference's veil is one narrow band, 0.120 to
0.262" is a summary that hides the structure. Measured properly on f_004 at 03:2x with a hand-placed polygon (a region, not
hand-picked discs) the reference's fan is BIMODAL: 0.08-0.17 at 70.3 per cent of the polygon and 0.58-0.67 at 20.9 per cent,
with a 3.4 per cent trough between them. The reference is two materials with a clean gap; so is ours. The question was never
"why is ours bimodal", it was "how do the two populations compare". So I recomputed ours on the reference's own bins, in
absolute luma, on waters that agree to 2 per cent (ours 0.683, reference 0.668):
  bin          OURS n  OURS %     REF n  REF %
  0.00-0.08      2879   17.2%       634    1.8%
  0.08-0.17      3913   23.4%     24283   70.3%
  0.17-0.25      1684   10.1%       278    0.8%
  0.25-0.33       812    4.9%       200    0.6%
  0.33-0.42      1069    6.4%       176    0.5%
  0.42-0.50       345    2.1%       198    0.6%
  0.50-0.58       179    1.1%       313    0.9%
  0.58-0.67       260    1.6%      7234   20.9%
  0.67-0.75      1657    9.9%      1190    3.4%
  0.75-0.83       689    4.1%        16    0.0%
  0.83-0.92      2772   16.6%        12    0.0%
  0.92-1.01       471    2.8%         0    0.0%
THREE DIFFERENCES, each a separate defect and none of them a fade level:
  1. THE TROUGH IS FILLED IN. 24.4 per cent of our fan sits between 0.17 and 0.58 where the reference has 3.4 per cent. Our
     two materials are blurred into a gradient; the reference has two populations with a gap. That is the largest single
     difference in the table and no alpha-at-the-edge parameter produces or removes it.
  2. OUR MEMBRANE IS ABOUT 0.20 TOO BRIGHT. Its population sits at 0.83-0.92, the reference's at 0.58-0.67. The mechanism is
     named in the 07:0x entry: the membrane's scatter emission vec3(0.62,0.60,0.66) * (1-ray2) * smoothstep(0.20,1,vB) * 0.55.
     That is the term to move, and it is a membrane brightness term, not uAFade.
  3. OUR RAYS COVER LESS THAN THEY SHOULD AND ARE CRUSHED. 40.6 per cent of our fan is below 0.17 against the reference's
     72.2, and 17.2 per cent of ours is below 0.08 against the reference's 1.8 - our dark is darker than the reference's dark
     while covering barely half the area.
MY 1a00503 CAVEAT WAS WRONG and is withdrawn: that entry is the EYE's gold arc leading edge, not a fan term, so it cannot be
the bright quarter. Nothing about the fan was added on an unmeasured reading - the over-bright membrane is a measured term
reaching too far.
NOT TAKEN: no shader change. The next unit is the membrane emission and the ray/membrane proportion, not the fade.

### Dec 13 21:4x - EVERY EARLIER CONCLUSION THAT RESTED ON "one narrow band, 0.120 to 0.262", RE-DERIVED OR WITHDRAWN. And the membrane term dumped on its own.

A. THE LIST, because a caveat is not a list. Each of these was built on the reference's veil being a single narrow band at
0.202 with a range of 0.120-0.262. That reading is dead: the same polygon, read properly at 03:2x, holds 70.3 per cent of its
pixels at 0.08-0.17 and 20.9 per cent at 0.58-0.67.
  1. 18:1x, THE FAN UNIT'S OPENING TARGET - "the veil should sit at 0.30 of the water's luma against our 0.16". WITHDRAWN.
     A bimodal fan can hold almost any mean; matching a mean would have been matching a number that two very different fans
     share. The target is the bin table from 21:1x, not a ratio.
  2. 18:2x, "the measured target stands: 0.30" as the reason the translucency lives in uAFade and uFanTrans. THE TARGET IS
     WITHDRAWN; THE CONCLUSION SURVIVES ON OTHER EVIDENCE, because uAFade was shown live by its own frame diff at 18:3x (4907
     pixels moved) independently of any reference number.
  3. 18:3x, "the 0.16 may be measuring the pearl fish". SUPERSEDED, not withdrawn for being wrong but because the subject is
     now established: the part mask shows the bright pixels are the moor's own fan rays, and the pearl fish does not render in
     this shot (FT_HIDEFISH2 changes zero pixels).
  4. 9caf9e3, whole-fish 0.186 "in the same direction as the withdrawn 0.16 - our fish reads darker, so uAFade should be set
     from a veil-only measurement". THE NUMBER IS WITHDRAWN (the L<0.45 mask cannot contain the fish's bright fifth; the true
     silhouette reads 0.409) AND THE DIRECTION IS REFUTED: on the reference's own bins our membrane is too BRIGHT, not too
     dark, so the fade was being pushed the wrong way twice.
  5. 20:5x, my own "the brightest large surface is already at the reference's veil value, evidence against raising uAFade".
     The reasoning was withdrawn an hour ago and the conclusion is now re-derived properly: do not raise uAFade, because the
     membrane population already sits 0.20 above the reference's. Right answer, wrong route, and the route is the part that
     was published first.
  6. 20:5x, my own "the reference's veil is one narrow band, a spread of 0.14, ours six times wider". WITHDRAWN. The
     reference's spread runs 0.08 to 0.75.
  7. 20:5x, my own "the range has to come down, not the level". WITHDRAWN AS FRAMED. The filled trough is now attributed to a
     soft mask, so "narrow the range" describes the symptom and would have led to compressing a distribution that needs two
     populations with a gap instead.

B. THE MEMBRANE TERM, DUMPED ALONE. Added a debug pass (uDbg 9, FT_MEMBDBG) that prints m = (1-ray2) * smoothstep(0.20,1,vB) *
step(vFid,1.5) as greyscale, memK deliberately excluded so the dump shows the SHAPE and not the scale. Scratch build only;
nothing committed to the shipped shader.
INSIDE THE VEIL MASK (n 16730), deciles:
  0% 0.012  10% 0.086  20% 0.161  30% 0.274  40% 0.400  50% 0.513  60% 0.616  70% 0.702  80% 0.800  90% 0.907  100% 1.000
  77.3 per cent of the veil sits between 0.10 and 0.90, and the ten bins across that range hold 8.1 to 11.7 per cent each -
  essentially FLAT. Only 12.0 per cent is below 0.10 and 10.7 per cent above 0.90.
MAIN'S HYPOTHESIS IS CONFIRMED BY THE TERM'S OWN HISTOGRAM. The field is smooth and broad, not a mask: it blends between ray and
membrane across the whole fan. That single property produces both differences one and two at once - a smooth field has no gap in
it, which is the filled trough, and the same ramp lifts the membrane. So the order is sharpen the mask first and leave memK alone:
lowering 0.55 now would give one blurred population at a lower level instead of two populations at the wrong level.
DIFFERENCE THREE STAYS SEPARATE AND GEOMETRIC: rays at 40.6 per cent of the fan below 0.17 against the reference's 72.2 is a
proportion, to be solved by ray width or count and NOT by darkening the membrane.
1a00503, RECORDED PLAINLY AND CLOSED: it is the EYE's gold arc leading edge, not a fan term. No fan term was ever added on an
unmeasured reading and the caveat is closed rather than left open.
NOT TAKEN: no amplitude change, no mask change yet. Guard still 07254da9, tree clean, the debug pass lives only in the scratch build.

### Dec 13 22:2x - THE MASK IS SHARPENED, AND THE TROUGH DOES NOT CLOSE. Two variants, both predictions MISSED, and the arithmetic that says where the trough actually comes from.

DERIVED, NOT CHOSEN: a 0.04-wide window in ray2 centred at 0.490 holds 3.37 per cent of the veil's pixels, which is the
reference's 3.4 per cent trough share. ray2 inside the veil is itself a smooth field (deciles 0.012 to 1.000, a 24.4 per cent
pile at 0.0-0.1 and roughly 8 per cent in every other decile).
VARIANT 2, sharpen the mask only. membSel = 1 - smoothstep(0.470, 0.510, ray2) replacing (1-ray2) in the membrane emission, in
the membrane's transparency term and, as its complement, in the ray-opacity mix. Both masks sharpened together, as ordered.
  PREDICTED: trough 24.4 -> under 10 per cent; membrane stays 0.83-0.92; alpha develops a gap.
  MEASURED: trough 24.4 -> 26.3 per cent, i.e. it ROSE. Membrane unchanged. Alpha deciles barely moved.
  PREDICTION MISSED, and the fallback clause in the prediction was the right one: the mask is not what fills the trough.
VARIANT 3, the ramp instead of the mask. The membrane's transparency ramp smoothstep(0.15,1,vB) spans 85 per cent of the fin's
length, so even a binary mask leaves alpha a smooth function of position. Narrowed to smoothstep(0.80,1.0,vB).
  PREDICTED: alpha trough (0.30-0.60) under 10 per cent; luma trough under 12 per cent; light population unchanged.
  MEASURED: alpha trough 34.1 -> 17.3 per cent; luma trough 24.4 -> 14.8 per cent; light 35.0 -> 34.1 per cent.
  DIRECTION RIGHT, BOTH NUMBERS MISSED. What did change is a population that did not exist before: alpha 0.9-1.0 went from
  0.0 to 19.6 per cent, so the rays are now genuinely opaque and the membrane genuinely transparent, with a smaller middle.
  Full bins, ours against the reference:
    bin          BEFORE%   V3%      REF%
    0.00-0.08     17.2     20.8      1.8
    0.08-0.17     23.4     30.3     70.3
    0.17-0.25     10.1      6.3      0.8
    0.25-0.33      4.9      3.0      0.6
    0.33-0.42      6.4      3.2      0.5
    0.42-0.50      2.1      1.3      0.6
    0.50-0.58      1.1      1.0      0.9
    0.58-0.67      1.6      1.3     20.9
    0.67-0.75      9.9      9.5      3.4
    0.75-0.83      4.1      3.9      0.0
    0.83-0.92     16.6     16.5      0.0
    0.92-1.01      2.8      2.8      0.0
  mean ratio 0.578 -> 0.540.
THE ARITHMETIC THAT MAKES THIS PREDICTABLE NEXT TIME. For the moor the fin's own colour C is near-black, so the composite is
display = alpha*C + (1-alpha)*B and luma is very nearly 0.68*(1-alpha). A luma histogram of this fan IS the alpha histogram
mirrored - which is why variant 2 could not move it and why variant 3 moved it exactly as far as the alpha moved. Any future
target on the fan's luma is a target on alpha, and should be stated that way first.
WHAT STILL FILLS THE TROUGH, named rather than guessed: the free-edge fade at vB (alpha *= mix(1, rfloor, smoothstep(r0,r1,vB))),
the striation alpha cutout at vB, and the base-to-tip alpha mix at line 249. Each is a smooth function of position along the
fin, and each contributes a gradient to alpha independently of the material.
NOT SHIPPED. Both variants live only in the scratch build; the diff is saved at
tools/variants/2026-12-13-mask-sharpen-v2-v3.patch so neither is deleted. The shipped shader, the guard and the tree are
untouched, and neither variant has been looked at as an image yet - the numbers alone do not clear Main's bar.

### Dec 13 23:0x - THE VEIL MASK WAS TWO FISH. Every "light population" number since 20:5x is the pearl fish's fan, not the moor's.

HOW IT SURFACED. Main inverted luma to alpha (alpha = 1 - luma/0.683) and got alpha MINUS 0.28 for our light population, which is
impossible for a surface transmitting water. The inference drawn was that those pixels must be ADDING light, i.e. emission. It was
tested and REFUTED: with the membrane emission forced to zero the light population's mean stayed at 0.8107 against 0.8103, its
share stayed 34.8 per cent, and its own alpha measured 0.276 - an OPAQUE surface brighter than the water, not a transparent one.
SO THE PIXELS WERE ASKED WHO THEY BELONG TO. The ray dump carries fish identity in its GREEN channel (uDark: 1.0 moor, 0.0 pale)
and the fid dump's red paints the caudal of EVERY fish, so the veil mask was never fish-specific. Splitting it:
  MOOR pixels in the veil mask 12,479 ; PALE FISH pixels 4,251
  bright band 0.83-1.01, n 3243: 82.8 per cent of them are the PALE fish
  band 0.17-0.58: 100 per cent moor. band 0.00-0.17: 100 per cent moor.
THE WHOLE BRIGHT QUARTER IS THE PEARL FISH'S FAN sitting behind the moor's. That is why no moor term moved it: memK is mixed by
uDark, and on the pale fish that mix takes the OTHER arm, so the moor's membrane coefficient could never touch those pixels.
THIRD INSTANCE OF THE LANE'S MOST REPEATED DEFECT - two regions compared as one - and this time inside the mask I had called "the
right subject" two hours earlier. A part mask built from vFid is a part mask, not a fish mask.
THE MOOR'S OWN VEIL, on 12,479 px with water 0.6832:
  mean 0.2467 = 0.361 of the water ; median 0.1535 = 0.225
  bin          MOOR%    REF%
  0.00-0.08     23.1     1.8
  0.08-0.17     31.4    70.3
  0.17-0.25     13.5     0.8
  0.25-0.33      6.5     0.6
  0.33-0.42      8.6     0.5
  0.42-0.50      2.8     0.6
  0.50-0.58      1.4     0.9
  0.58-0.67      2.1    20.9
  0.67-0.75      5.5     3.4
  0.75-0.83      0.8     0.0
  0.83-0.92      2.9     0.0
  0.92-1.01      1.5     0.0
  trough (0.17-0.58) 32.8 per cent against the reference's 3.4 ; dark 54.4 against 72.2 ; light 12.8 against 24.5
  alpha deciles: 0.000 0.039 0.141 0.321 0.420 0.502 0.608 0.720 0.784 0.802 0.907
So the corrected comparison is: our moor's rays cover 54.4 per cent against the reference's 72.2, its membrane 12.8 against 24.5,
and its trough is ten times the reference's. The bright quarter was never ours to fix.
WITHDRAWN: the veil figures reported at 20:5x and 21:1x (mean 0.3946, trough 24.4, dark 40.6, light 35.0, and every bin in that
table) are two-fish numbers and are withdrawn. Variants 2 and 3 were measured against the same contaminated mask, so their trough
movements (24.4 to 26.3 and to 14.8) are also two-fish numbers; the direction may survive but the numbers do not.
AND THE memK DEAD LINE, which is a separate finding and stands: `float memK = 0.55;` is dead, because main.gd:1173 sets uSurf to
1.0 by default and the next line is `if (uSurf > 0.5) memK = 0.14;`. That is why memK 0.0 and memK 5.0 in the source produced
byte-identical frames, twice, before it was found. memK can only be controlled with FT_SURF=0, and at FT_SURF=0 the term is live:
memK 5 turns 81.4 per cent of the mask light and a magenta test proved the fin branch's emission reaches the frame (24,621 px).
NOT SHIPPED. Guard 07254da9, tree clean, all variants in the scratch build only.
NEXT: every fan measurement from here carries fish identity in the mask, and the moor-only table above is the baseline.

### Dec 13 23:1x - MAIN'S CHECK (a): IS THE REFERENCE MASK SINGLE-FISH? Yes, and it is clean of blossoms too, and the evidence is in the histogram rather than in my reading of the polygon.

f_004 IS A TWO-FISH FRAME, so the question was worth asking. Components measured on it:
  dark component (the moor)      50,109 px  bbox x135-469 y289-692  centroid (319,492)
  warm bright component (pale)   19,401 px  bbox x398-669 y138-317  centroid (528,220)  meanRGB 0.949 0.820 0.840
The pale fish sits at the TOP of the frame; the moor's tail fan is at the LOWER LEFT. Their bounding boxes do not intersect in the
fan's region and the pale fish's nearest edge is roughly 200 px from the fan.
THE BLOSSOMS ARE THE REAL RISK, not the second fish: f_004 is full of warm bright petals at 0.94-0.98 luma and one sits directly
against the fan's upper edge (crop /tmp/REF_FAN.png). A polygon on the fan could easily have swallowed a flower.
IT DID NOT, and the proof is arithmetic rather than my memory of where the polygon was: the reference histogram has 12 px above
0.83 and 0 above 0.92, out of 34,534. A blossom inside the polygon would have put THOUSANDS of pixels at 0.95. Twelve is what a
couple of antialiased petal-edge pixels look like.
SO THE TWO-FLAT-POPULATION READING STANDS: 70.3 per cent at 0.08-0.17, 20.9 per cent at 0.58-0.67, 3.4 per cent between, and the
light population is not a second fish and not a flower.
CAVEAT KEPT ON THE RECORD: the 03:2x polygon's exact vertices were not saved, so this is established from the histogram the
polygon produced rather than from the polygon itself. If the reference target is used for anything load-bearing again, save the
vertex list with it.
CHECK (b), IS THE PEARL FISH DELIBERATE: yes. The user's own brief, recorded at 18:1x, asks for "a pale cream fish, large and
close, soft milky fins". The pearl is the second fish the owner asked for, not an accident, so the fault is in my mask, not in the
scene.

### Dec 13 23:2x - MAIN'S POLYGON CHECK: THE REFERENCE TABLE DOES NOT REPRODUCE, FROM FOUR REGIONS DECLARED BEFORE ANY HISTOGRAM WAS COMPUTED. There is no trustworthy reference veil target tonight.

THE VERTICES WERE NEVER SAVED, so they cannot be written out. That is the defect Main named, and it is real: the 03:2x entry records
"a hand-placed polygon on the tail fan of f_004, read off a 50 px grid" and nothing else.
WHAT WAS DONE INSTEAD, and in this order: four region definitions were written to tools/ref_veil_regions.json BEFORE any histogram
was computed from them, and all four are reported, none chosen.
  P0  hand polygon placed today by eye on the fan, 13 vertices, saved in the file
  D1  the moor's dark component (luma < 0.25, 3x3 opening, largest component) restricted to x < 370
  D2  D1 minus the body core, the core being dark pixels whose distance to the component's edge exceeds 35 px
  D3  D2 eroded by 3 px
RESULT, none reproduces the recorded table:
  bin        P0     D1     D2     D3    RECORDED
  0.00-0.08    2.7    7.9    8.4    7.8      1.8
  0.08-0.17   45.3   56.3   53.0   53.9     70.3
  0.17-0.25   32.2   35.9   38.6   38.4      0.8
  0.25-0.33    0.8    0.0    0.0    0.0      0.6
  0.33-0.42    0.6    0.0    0.0    0.0      0.5
  0.42-0.50    0.5    0.0    0.0    0.0      0.6
  0.50-0.58    0.6    0.0    0.0    0.0      0.9
  0.58-0.67    1.1    0.0    0.0    0.0     20.9
  0.67-0.75   10.7    0.0    0.0    0.0      3.4
  0.75-0.83    1.7    0.0    0.0    0.0      0.0
  0.83-0.92    3.1    0.0    0.0    0.0      0.0
  0.92-1.01    0.6    0.0    0.0    0.0      0.0
TWO DISCREPANCIES ARE STRUCTURAL, not placement noise. The recorded table has 0.8 per cent in 0.17-0.25 where every region tested
has 32 to 38, and 20.9 per cent in 0.58-0.67 where no region restricted to the dark component can have anything at all, because the
component is defined as luma below 0.25. So the recorded polygon covered a large area OUTSIDE the moor's dark component, in a
region that is bright - the fan's light membrane - and it covered very little of the mid-dark band that every definition tested
today picks up.
WHAT THAT MEANS: the reference table is not reproducible from the region that claims to have produced it, so it cannot be used as
the target. Any alpha work aimed at 70.3 / 20.9 / 3.4 would be aimed at a number of unknown provenance, which is the fourth time
tonight a reference figure has been found to measure something other than its name says.
NOT DONE, deliberately: no search for a polygon that reproduces the recorded numbers. Choosing the region after seeing the answer
is the same defect from the other end. If a reference target is wanted, the rule is: state the region, save it, derive the
histogram, and then report it - including if it disagrees with what was expected.
NOTHING SHIPPED. Guard 07254da9, tree clean.

### Dec 13 23:3x - THE AXIS QUESTION SETTLED, AND THE ARCHAEOLOGY RUN. The recorded reference table retires as a claim, not a measurement.

AXIS, first, because it decides comparability. Every table in this lane is LUMA, 0.299R + 0.587G + 0.114B, and the 03:2x entry says
so in its own words: "Luma histogram over the polygon". So the two tables are on the same axis and are comparable, and the worry
that one was alpha does not arise. Water beside it: f_004 0.668, ours 0.6832. Written into tools/ref_veil_regions.json as fields
rather than as prose.
AND THE D1 AMBIGUITY RESOLVES THE SAME WAY: D1 is DEFINED as the dark component, luma below 0.25, so of course every pixel in it
falls below 0.25. Its histogram is consistent with its own definition rather than inverting it. No contradiction there.
THE ARCHAEOLOGY FOUND THE SCRIPT. It was committed all along: tools/fin_transmission.py at 4dbd815, polygon included:
  POLY = (130,440) (230,400) (300,430) (350,470) (430,480) (440,560) (360,590) (300,660) (250,650) (190,560) (140,510)
RUN UNMODIFIED, output:
  polygon 47,390 px
  fin luma histogram  1232 19060 13407 422 319 312 325 571 8735 2030 657 320
  NEAREST slope +0.370 ; DIFFUSE slope +1.392 - an impossible slope, i.e. THE RUN THE ENTRY ITSELF SAYS IS NOT USED.
The recorded table is 634 24283 278 200 176 198 313 7234 1190 16 12 0, total 34,534. THE COMMITTED SCRIPT REPRODUCES THE REJECTED
RUN, NOT THE ACCEPTED ONE. git log --follow shows 4dbd815 as the only commit that ever touched the file, so there is no later
version to find.
ONE PRE-DECLARED RECONSTRUCTION, justified by the script's own docstring ("deliberately EXCLUDES the compact body", which the
committed polygon does not do): the committed polygon with the body excluded at x >= 370.
  bin (luma)   committed  minus-body  RECORDED%
  0.000-0.083      2.6%       2.1%       1.8%
  0.083-0.167     40.2%      38.1%      70.3%
  0.167-0.250     28.3%      32.1%       0.8%
  0.250-0.333      0.9%       0.9%       0.6%
  0.333-0.417      0.7%       0.6%       0.5%
  0.417-0.500      0.7%       0.6%       0.6%
  0.500-0.583      0.7%       0.6%       0.9%
  0.583-0.667      1.2%       0.9%      20.9%
  0.667-0.750     18.4%      17.6%       3.4%
  0.750-0.833      4.3%       4.8%       0.0%
  0.833-0.917      1.4%       1.3%       0.0%
  0.917-1.000      0.6%       0.4%       0.0%
  px: committed 47,390 ; minus body 40,975 ; recorded 34,534
STILL DOES NOT REPRODUCE. OUTCOME THREE OF MAIN'S THREE: the number was never what it claimed. The cause is identifiable rather
than mysterious - the polygon in the committed file contradicts its own docstring and reproduces the run the entry rejected, so
the accepted numbers came from a polygon that was edited after that run and never committed. The region was lost the moment the
edit was made without a commit, and the entry recorded the numbers without the input.
SO THE RECORDED REFERENCE TABLE RETIRES AS A CLAIM. There is no reference veil target. If one is adopted from here it is a NEW
target, labelled as new, not a reproduction - and tools/ref_veil_regions.json now says exactly that in a status field.
NOTHING SHIPPED. Guard 07254da9, tree clean.

### Dec 13 23:4x - SOLID COVERAGE, MEASURED ON BOTH SIDES. Ours is 35.8 per cent against the reference's 9.0 by luma, and 0.0 per cent by its own alpha. The two disagree because luma is not a coverage measure for our fan.

DEFINITION, STATED BEFORE LOOKING: a fan pixel is SOLID when the water behind it cannot be detected through it. With water at
0.668 and a fin colour near 0.05, a 10 per cent background contribution lands the pixel at about 0.11, so SOLID is luma <= 0.11 on
both images, with the sensitivity at 0.08 and 0.14 reported beside it.
  OURS, moor-only fan, 12,479 px     REFERENCE, committed 4dbd815 polygon, 47,390 px
    luma <= 0.08  23.1%                luma <= 0.08   2.5%   (body-excluded variant 2.0%)
    luma <= 0.11  35.8%                luma <= 0.11   9.0%   (7.0%)
    luma <= 0.14  46.3%                luma <= 0.14  23.4%   (19.9%)
So by luma ours is 4 to 9 times the reference, and the ordering is stable across all three cuts.
BUT OURS ALSO HAS THE DIRECT MEASURE OF THE THING BEING DEFINED. The alpha dump, inside the same mask:
    alpha >= 0.80  11.8% ; alpha >= 0.90  0.0% ; max alpha 0.907 ; median 0.502
OUR FAN NEVER FULLY COVERS THE WATER ANYWHERE. By the ground truth for "the water is not visible", our solid fraction is zero.
THE TWO MEASURES DISAGREE, AND THE REGRESSION SAYS WHY. Luma against alpha over the moor's fan:
    luma = -0.598*alpha + 0.533   corr -0.725
    implied fin colour C = -0.065, which is impossible for a non-emissive surface
A negative implied colour means light is being ADDED in inverse proportion to alpha - the low-alpha membrane is the emissive
part - so the composite model luma = alpha*C + (1-alpha)*B does not hold for our fan, and LUMA IS NOT A COVERAGE MEASURE HERE.
The same regression gives the local background behind the fan as 0.533 against the ring water's 0.683, so the fan hangs in front
of a region about 0.15 darker than the water beside the fish.
CONSEQUENCE, and it contradicts Main's one-sentence diagnosis as stated: our fin is not too solid. It never reaches opacity. It is
DARKER than the reference at comparable coverage, and the darkness comes from the fin's own colour and from the background behind
it, not from covering the water up. Fixing ray width or gap width - the geometric fix - would move a quantity that is already at
zero.
AND THE SAME DOUBT APPLIES TO THE REFERENCE'S 9.0 PER CENT: if the reference's fan also hangs in front of something darker than
open water, its luma-based solid fraction is not an opacity measurement either. Both sides need the same treatment before either
number is a target.
NEXT MEASUREMENT, named rather than started: the local background behind each fan, and the fin's own colour-versus-emission split,
because those two are what the luma difference is actually made of.
NOTHING SHIPPED. Guard 07254da9, tree clean.

### Dec 13 23:5x - LOOKED AT BOTH MASKS. The reference polygon covers the body. Ours covers three fins and a wedge of body. And the fans side by side.

1. THE REFERENCE POLYGON IS NOT ON THE FIN. Overlay /downloads/look/ref_polygon_overlay.png: the polygon's right-hand side, from the
top-right vertex down to the bottom-right, sits squarely on the fish's BODY - the dark mass with the eye, with the RYUKIN text
overlapping the lower right of the polygon. Roughly a third of the polygon's area is body, not fin. The docstring's claim that it
"deliberately EXCLUDES the compact body" is false for the committed vertices. THIRD TIME TONIGHT that a region has been measured
without being looked at, and this one produced the local background of 0.533 that I reported an hour ago: a body behind the fan is
exactly what that number is.
2. OUR MASK IS NOT THE CAUDAL FAN EITHER. Overlay /downloads/look/ours_mask_overlay.png: the green mask covers the caudal fan, the
DORSAL fin at the top of the frame, and the ANAL fin at the lower right, and it takes in a wedge of the body's rear where it meets
the red body boundary. Its left edge correctly stops short of the pale cream fan, which is the pearl's. So "the moor's veil" in
every number tonight means all three of the moor's fins plus a slice of body, not the tail.
3. THE FANS AT MATCHED SCALE, /downloads/look/fan_side_by_side.png, plain words in order of how much each shows:
   a. RAY STRUCTURE, by far the largest difference. Ours is about eight to ten THICK distinct spokes with deep dark wedges
      between them, so it reads as a hand fan. The reference's striations are FINE and NUMEROUS and very low contrast, running
      the length of the sheet, so it reads as velvet with a grain.
   b. EDGE. Ours is strongly SCALLOPED, a row of rounded lobes. The reference's edge is smooth with a gentle wave and frays only
      subtly; its lobes are not readable as separate tips at this scale.
   c. BRIGHT CONTENT. In our crop a bright cream fan sits immediately left of and behind the dark fan and reads as part of the
      shape; the reference has nothing bright inside the fan at all. That is the pearl's fin, correctly a separate object, but at
      this crop it competes.
   d. VALUE. Both are near-black. The reference is uniformly near-black across the whole sheet with a faint lightening at the
      margin; ours has a darker core and lighter margins, so ours has more internal contrast.
FIRST ITEM TO FIX, and nothing else: the ray structure - fewer, thicker, higher-contrast spokes against many fine low-contrast
striations. That is a design judgement from looking at the two pictures, not a measurement claim, and it does not need to pretend
to be one.
NOTHING SHIPPED. Guard 07254da9, tree clean.

### Dec 14 00:0x - THE RAY TEXTURE UNIT, AND AN ACCEPTANCE TEST THAT DOES NOT SEE IT.

WHAT WAS BUILT, in the scratch shader only: the moor's caudal ray frequency 45 -> 190 (7 folds -> 30 around the fan) and the ray
modulation narrowed from 0.60..1.56 to 0.88..1.08, so the striations are many and low-contrast instead of few and hard. Both in one
change, because Main's caution was explicit: no grain on top of spokes.
THE PICTURE SAYS IT WORKS. /downloads/look/fan_ref_ship_variant.png, reference | shipped | variant at matched scale. The shipped
fan is eight to ten thick spokes with deep dark wedges and a scalloped edge. The variant is a fine dense grain over a soft sheet,
which is what the reference is. Visually the variant is the closest this lane has come to the reference's fan texture.
THE ACCEPTANCE TEST DOES NOT SEE IT, and that is the finding to report before anything else.
  horizontal scanline, the specified instrument, inside the fan:
    REFERENCE  y=460 x165-290  peaks 10  (p90-p10)/mean 0.53
    REFERENCE  y=475           peaks 12  (p90-p10)/mean 0.19
    REFERENCE  y=490           peaks 15  (p90-p10)/mean 0.26
    OURS ship  y=460 x115-195  peaks  4  (p90-p10)/mean 0.75
    OURS ship  y=475           peaks  3  (p90-p10)/mean 1.04
    OURS var   y=460           peaks  5  (p90-p10)/mean 0.70
    OURS var   y=475           peaks  3  (p90-p10)/mean 1.13
  A 4x change in striation frequency moved the peak count by ONE. The scanline crosses radial striations at a shallow angle in that
  region, so it counts the fan's lobe-scale structure rather than the grain.
  an ARC at fixed radius from the fan's apex, which crosses radial striations perpendicularly:
    OURS ship  r=45 peaks 13 ; r=60 peaks 20
    OURS var   r=45 peaks 14 ; r=60 peaks 21
  Also unchanged, because the arc crosses the fan's edge and the pearl's bright fan, which dominate the contrast number.
SO THE INSTRUMENT FAILS TO DISCRIMINATE A CHANGE THE EYE CANNOT MISS. Its contrast figure, 1.5 to 1.9 against the reference's 0.5 to
0.6, is not the fan's interior contrast either - it is contaminated by the edge and by the pearl.
NOT SHIPPED, because the acceptance test as specified does not pass it and passing it by changing the test after seeing the result
is the defect this lane has spent the night finding. What is needed is the same instrument constrained to a window that is provably
inside the dark fan on both sides, which is a mask problem again and should be built before the next texture change.
GUARD 07254da9, tree clean, the variant lives in the scratch build only.

### Dec 14 00:2x - RAY TEXTURE VARIANT 2, AND THE RECTANGLE INSTRUMENT. The instrument now discriminates; the envelope is suppressing the grain where the rectangle samples.

WHAT CHANGED FROM VARIANT 1, all three of Main's items in one unit: frequency kept at 190 (30 folds); the phase gains two
low-frequency terms (0.9*sin(vA*2.7+1.1) + 0.5*sin(vA*6.1+2.3)) so the spacing varies by roughly -25 to +40 per cent instead of
being a machine pleat; and the modulation amplitude is multiplied by an envelope, smoothstep(0.05,0.35,vB) * (1-smoothstep(0.72,0.98,vB)),
so it is zero at the base where the folds met at a visible apex and zero at the free margin where they were cutting the contour
into teeth.
LOOKED AT IT, /downloads/look/fan_rect_ref_ship_v2.png, reference | shipped | variant 2. Variant 2 reads as a sheet rather than a
lampshade: the pleats no longer cut the silhouette, the spacing is irregular, and the grain is fine. It is the closest this lane
has come. TWO THINGS ARE STILL WRONG AND BOTH ARE VISIBLE: the grain still RADIATES from an apex at the fan's top-left while the
reference's striations run roughly PARALLEL along the sheet, and the envelope has left a smooth dark patch through the middle of
the fan where the grain is faded out.
THE RECTANGLE INSTRUMENT, replacing the scanline, with the reason on the record: the scanline crossed a radial field obliquely and
included the edge and the pearl's bright fan, so it could not measure grain whatever the variant did. The rectangle is picked by eye
to sit inside the dark fan on both sides, touching neither the edge nor the pearl nor the body, and it is drawn on both pictures so
it can be checked rather than trusted: reference (180,445)-(262,505), ours (122,455)-(182,515). Inside it the dominant gradient
orientation is measured from the structure tensor, the field is collapsed ALONG the grain into one profile, and the profile reports
its peak count and (p90-p10)/mean.
  REFERENCE        n=96  grain-across angle +71.9 deg  mean 0.188  peaks 10  (p90-p10)/mean 0.317  std/mean 0.103
  OURS shipped     n=82  angle -148.4 deg               mean 0.132  peaks  4  (p90-p10)/mean 0.672  std/mean 0.252
  OURS variant 1   n=82  angle -146.9 deg               mean 0.132  peaks  7  (p90-p10)/mean 0.635  std/mean 0.242
  OURS variant 2   n=82  angle -147.2 deg               mean 0.131  peaks  4  (p90-p10)/mean 0.635  std/mean 0.243
THE INSTRUMENT NOW DISCRIMINATES - 4 peaks shipped against 7 for variant 1 - which the scanline never did. AND IT EXPLAINS VARIANT
2'S DROP RATHER THAN PASSING JUDGEMENT ON IT: the rectangle sits in the fan's middle, where variant 2's envelope has faded the grain
to near zero, so inside that rectangle the instrument is measuring the envelope and not the grain. That is a real defect in variant
2 as well as an instrument artefact: the reference has grain through the middle of its sheet, so an envelope that removes it there
is wrong, and the envelope should fade only at the very base and the very margin.
NOT SHIPPED. Two visible defects remain (radial against parallel, and the over-aggressive envelope), and the acceptance numbers for
the reference are 10 peaks and 0.317 contrast against our 4 and 0.635.
GUARD 07254da9, tree clean, variant in the scratch build only.

### Dec 14 00:4x - VARIANT 3: PARALLEL STRIATIONS ACHIEVED, THE CONTRAST FINDING WITHDRAWN, AND TWO NEW DEFECTS.

1. THE PHASE MOVED TO A DIRECTIONAL COORDINATE, which is the structural fix rather than a coefficient. The striations converged on
an apex because the phase was a function of vA, which is ANGULAR in this mesh: lines of constant vA radiate from the base by
construction. vB is radial, so constant-vB lines would be circles - no better. Neither mesh coordinate is directional, so the phase
now comes from dot(vLoc, normalize(vec3(0.15,1.0,0.10))) * 340. Lines of constant projection are planes cutting the fan, which is
what parallel striations are. The two irregular terms are kept, applied to that coordinate.
LOOKED AT IT: the striations ARE parallel now instead of radiating. The structural change worked.
2. THE ENVELOPE NOW FADES ONLY AT THE EXTREMES, 0.02-0.12 at the base and 0.90-0.99 at the margin, so the middle of the sheet keeps
its grain. Both mistakes are named in the shader comments as Main asked: a fade that deletes the interior of a texture, and a phase
in the wrong coordinate system.
3. THE RECTANGLES ARE NOW AT MATCHED RELATIVE POSITION, stated before measuring: centre 40 per cent of the way out from the fan's
apex along the mid-span, side 15 per cent of the fan's span, so the two are the same fraction of the object rather than the same
number of pixels. Reference (221,457)-(246,482) centre (234,470); ours (133,473)-(156,496) centre (145,485). Both drawn on the
pictures so they can be checked: /downloads/look/fan_matched_rect_triple.png.
  REFERENCE      n=32  angle +70.2  mean 0.173  peaks 6  (p90-p10)/mean 0.229  std/mean 0.110
  OURS shipped   n=29  angle +67.4  mean 0.103  peaks 2  (p90-p10)/mean 0.201  std/mean 0.108
  OURS variant2  n=30  angle +67.1  mean 0.102  peaks 4  (p90-p10)/mean 0.198  std/mean 0.086
  OURS variant3  n=29  angle +71.9  mean 0.101  peaks 2  (p90-p10)/mean 0.206  std/mean 0.091
THE CONTRAST FINDING IS WITHDRAWN. At matched placement our contrast is 0.198 to 0.206 against the reference's 0.229, which is
agreement within the noise. "Nearly twice the reference's contrast" was an artefact of where the earlier rectangles sat, and it has
been reported three times tonight as if it were a property of the fan.
THE PEAK COUNT STILL DISAGREES: reference 6, ours 2 shipped, 4 at variant 2, 2 at variant 3. Our grain is coarser than the
reference's in that region, and variant 3's parallel bands are further apart than variant 2's radiating ones were.
TWO NEW DEFECTS IN VARIANT 3, both visible: the bands are dead straight and evenly spaced, so the sheet reads as corrugated rather
than grained, and at the fan's lower edge they cut the silhouette into a fringe of separate teeth. The axis was fixed in the fish's
local frame rather than aligned to the fan's own length, which is why the bands cross the fan awkwardly.
NOT SHIPPED. Guard 07254da9, tree clean, all variants in the scratch build only.

### Dec 14 00:5x - ALL THREE OF MAIN'S ITEMS CAME BACK NEEDING SOMETHING THE LANE DOES NOT HAVE. The peak count fails its own stability test and is withdrawn.

1. THE CONVERGENCE ANGLE IS UNMEASURED. Measured the reference's grain orientation with the structure tensor over a 24 px grid of
patches inside the fan: 20 patches pass an anisotropy of 0.5, but the circular standard deviation of their orientations is 107
degrees, and on our own fan it is 93 and 100 for variants 3 and 4. An estimator whose spread is that large on every image is
reading the fan's EDGES and its neighbours, not its grain. So the divergence angle was not read, and the apex distance was not set
from a guess. What it needs is a grain-specific estimator - the structure tensor over the whole fan with the edge pixels masked out
- which is the same mask problem again.
2. THE FRINGE IS NOT THE CUTOUT. The cutout's threshold carried a ray2 term, so once the striations became high-frequency the edge
was cut into teeth; that term is now removed and the edge is a function of vB alone with one slow wave. LOOKED AT THE RESULT
(/downloads/look/fan_quad_rect_triple.png, right pane): THE FRINGE IS STILL THERE, unchanged, so the cutout was not its cause. The
teeth must come from the mesh's own rim geometry or from the modulation envelope reaching the margin. Named, not fixed.
3. THE PEAK COUNT FAILS ITS OWN STABILITY TEST AND IS WITHDRAWN. Four rectangles at the same relative position on the SAME image:
  REFERENCE      samples 42-53  peaks [3, 7, 3, 3] mean 4.0   contrast 0.176-0.327
  OURS shipped   samples 50-52  peaks [3, 2, 1, 7] mean 3.2   contrast 0.374-1.000
  OURS variant2  samples 49-52  peaks [9, 1, 4, 9] mean 5.8   contrast 0.247-0.980
  OURS variant3  samples 40-52  peaks [4, 1, 4, 1] mean 2.5   contrast 0.292-0.996
  OURS variant4  samples 40-52  peaks [4, 1, 4, 1] mean 2.5   contrast 0.292-0.996
Main's rule was explicit: if two placements of the same rectangle disagree by more than one peak, the number is not usable. On our
own shipped frame they disagree by six. And the picture shows why: on the reference two of the four rectangles straddle the fan's
EDGE, because the apex-and-span placement rule puts them there. So "2 against 6" was noise, and the contrast ranges are noise too.
THE INSTRUMENT NEEDS THE MASK, not an apex and a span: rectangles placed inside a mask that is provably the fan, which is the same
requirement as items 1 and 2. That is the finding of this unit - all three questions came back to the one thing the lane has never
had, a mask that is actually the fan.
NOT SHIPPED. Variant 4 exists only in the scratch build; guard 07254da9, tree clean.

### Dec 14 01:0x - THE EXACT MASK EXISTS, BOTH SIDES, AND IT CHANGES THE REFERENCE PICTURE A THIRD TIME. The fringe is the mesh rim. The peak count is retired.

1. OUR MASK IS EXACT AND NEEDS NO HAND WORK: part == caudal (the fid dump paints vFid 1 red) AND fish == moor (the ray dump's
green channel is uDark). Intersection: 15,575 px, bbox x76-198 y388-606, dumped to /downloads/look/mask_pair_exact.png right pane
and saved as a mask. It excludes the pearl's pale fan, the body and the dorsal fin, which is what "the fan" should have meant all
night.
2. THE REFERENCE MASK IS A HAND POLYGON, SAVED BEFORE ANY NUMBER WAS COMPUTED FROM IT, in tools/ref_fan_polygon.json, 21,531 px,
drawn over the frame and LOOKED AT (left pane): fan only, with the body, the eye, the blossoms and the pearl's fan outside.
3. THE REFERENCE'S HISTOGRAM CHANGES AGAIN, and this is the fourth version of it tonight:
  bin (luma)      REF%    OURS%
  0.000-0.083      1.8    24.3
  0.083-0.167     26.9    32.3
  0.167-0.250     41.0    14.6
  0.250-0.333      0.8     8.1
  0.333-0.417      0.6     6.9
  0.417-0.500      0.6     2.4
  0.500-0.583      0.7     1.2
  0.583-0.667      1.1     1.5
  0.667-0.750     22.3     4.5
  0.750-0.833      1.9     0.6
  0.833-0.917      1.7     2.2
  0.917-1.000      0.4     1.2
  REF  mean 0.3247 median 0.2005 | dark(<0.167) 28.7 | mid 43.8 | light(0.583-0.75) 23.4
  OURS mean 0.2278 median 0.1479 | dark(<0.167) 56.6 | mid 33.2 | light 6.0
THE "TWO FLAT POPULATIONS" READING IS DEAD. On a mask that is actually the fan, the reference has a THIRD of its pixels in a single
mid-dark bin at 0.167-0.25 and only 1.8 per cent at pure black, against our 24.3. The real differences are: we are far too dark at
the bottom (24.3 against 1.8), we have a sixth of the reference's light population (6.0 against 23.4), and the reference's mass
sits in a mid-dark band we barely visit.
4. THE PEAK COUNT IS RETIRED AS A STATISTIC. Even inside the exact masks, seven rectangles each side:
  REF  peaks [1, 3, 7, 9, 6, 3, 1] spread 8 ; contrast 0.050-0.631
  OURS peaks [1, 6, 2, 7, 5, 10, 9] spread 9 ; contrast 0.227-0.884
A spread of eight and nine peaks across seven placements on the SAME image means the number is a property of the patch, not of the
fan. It is not used again. The histogram over an exact mask is the instrument that survives.
5. THE FRINGE IS THE MESH RIM, established by Main's own test: with the modulation envelope set to a flat 1.0 - full strength
everywhere - the teeth at the fan's lower edge are unchanged (/downloads/look/fringe_test.png, middle against right). So the
envelope is not their cause and neither is the cutout, which was tested earlier. The fan's rim geometry produces them.
NOT SHIPPED. Guard 07254da9, tree clean, variants in the scratch build only.

### Dec 14 01:1x - THE ITERATION INSIDE THE BOUND. It missed both predictions and 0 of 4 invariants improved. The fan unit closes here.

WHAT WAS TRIED: the fan's dark floor raised in ALBEDO from 0.008-0.020 to 0.055-0.090 so the darkest areas would stop crushing to
black, and the modulation widened to 0.55..1.40 so the gaps would reach the water, which is what would create two groups with a gap.
The texture work from variant 3 was kept: 190 folds, the directional phase, the irregular terms.
PREDICTIONS, stated before the render: share below 0.083 falls from 24.3 to under 8 per cent; share above 0.583 rises from 6.0 to
above 15; the middle band thins.
MEASURED, inside the exact masks:
  bin (luma)      REF%   OURS%   ITER%
  0.000-0.083      1.8    24.3    20.6
  0.083-0.167     26.9    32.3    39.5
  0.167-0.250     41.0    14.6    16.0
  0.250-0.333      0.8     8.1     6.6
  0.333-0.417      0.6     6.9     4.0
  0.417-0.500      0.6     2.4     2.0
  0.500-0.583      0.7     1.2     1.6
  0.583-0.667      1.1     1.5     1.8
  0.667-0.750     22.3     4.5     4.2
  0.750-0.833      1.9     0.6     0.5
  0.833-0.917      1.7     2.2     2.1
  0.917-1.000      0.4     1.2     1.0
  pure black   REF 1.8 | OURS 24.3 | ITER 20.6     MISSED, predicted under 8
  bright       REF 27.6 | OURS 10.2 | ITER 9.6     MISSED, predicted above 15, and slightly WORSE
  middle       REF 43.8 | OURS 33.2 | ITER 30.3
  All four invariants unchanged: nothing at pure black (no), a substantial bright population (no), a real gap (no), both groups
  dark-or-bright (no).
LOOKED AT IT TOO, /downloads/look/fan_final_iteration.png: the texture is finer and the corrugation is more obvious, and the teeth
at the lower rim are unchanged. It is not an improvement overall.
WHY THE FLOOR DID NOT MOVE, and this is the one thing worth carrying out of the unit: the floor was raised in ALBEDO, and the
moor's fin colour is multiplied by the lighting, so a change in albedo barely reaches the display. The term that reaches the display
without lighting is EMIS. Invariant one is therefore an EMISSION-floor change and not an albedo change, and that is the first thing
the next fan iteration should try - if there is one.
THE FAN UNIT CLOSES HERE per Main's bound: the mask, the fringe and one texture iteration. What it produced: an exact mask on both
sides (part id intersected with fish id, and a saved hand polygon for the reference), the fringe identified as the mesh rim, a
retired peak-count statistic, four withdrawn numbers, and one named lever that has not been tried.
NEXT-LARGEST VISUAL DIFFERENCE between the scene and his footage, for the lane's next unit: COMPOSITION AND SCALE. In f_004 the
moor fills roughly a third of the frame width and sits close to the camera inside a tank whose rim and glass are visible; ours is a
small fish in a large empty frame with on-screen text over it. That is a bigger gap than anything left in the fan.
GUARD 07254da9, tree clean, nothing shipped.

## THE SCALES WERE AN INVENTED LATTICE, AND TWO LATER TERMS WERE HIDING IT (Dec 13 15:0x)

Main looked at the 4x crop and named the thing: hard-edged regular hexagons, still there after the softening pass. This entry is
what was behind that.

DEFECT ONE, THE LANE'S SIGNATURE AGAIN. `uScaleSoft` was read at line 147 to soften the first normal perturbation and then the
`uHl > 2.5` block two lines below OVERWROTE NORMAL with a stronger two-scale perturbation that ignored the flag. The flag was
therefore live but inert on everything that draws the lattice. Measured in the wide window (x 180..340, y 300..400, body mask
L > 0.55, 15,999 px): uScaleSoft 0/1/2 gave high-frequency sd 0.0258 / 0.0255 / 0.0253 and p95-p5 0.0787 / 0.0779 / 0.0770 -
a flat response, which is what an erased flag looks like. Routing the flag into the overwriting assignment took 0 -> 1 to
sd 0.0258 -> 0.0249. Real, and 3.5 per cent: still not a fix.

DEFECT TWO, THE WINDOW. That wide window is fan-dominated, so it was measuring the fan as much as the body. A 20 px cell map of
|texture on - texture off| puts the texture's effect at x 240..360, y 280..400 (0.041 per cell at x 300..360, y 360..390) and at
0.000 everywhere left of x 240. The body-only window used from here on is x 300..360, y 355..395, 2,399 px of body, chosen from
that map rather than by eye.

WHAT THE LATTICE ACTUALLY NEEDED (uScaleBreak, default now 2):
  1  warp the lookup by about two cells with incommensurate sines and average two lattices at different sizes - varies cell size
     and alignment, which is what a tiled texture cannot do on its own.
  2  1 plus the contrast cut to 40 per cent and the normal perturbation halved.
  3  2 plus the scales confined to the grazing flank.

  body-only window, high-frequency sd / p95-p5:
    break 0 (previous default)   0.0212 / 0.0495
    break 1                      0.0199 / 0.0409
    break 2                      0.0174 / 0.0295
    break 3                      0.0156 / 0.0272
    texture off entirely         0.0155 / 0.0274

  A THIRD STATISTIC RETIRED. A lattice-periodicity measure (FFT peak over median in the 3..14 px band) ROSE as the texture was
  removed, 8.13 -> 40.28, because what it was finding was the smooth residual, not the lattice. It is not quoted again.

LOOKED AT IT, /downloads/look/scales_break_5x.png and /downloads/look/scales_vs_reference.png: break 0 is a ceramic tile of equal
hexagons; break 1 is irregular blobs of varying size, better but blobby; break 2 leaves a faint mottle and the body reads as one
smooth translucent form; break 3 is almost the no-texture floor and loses the mottle. The reference's flank, at matched
magnification, shows NO LATTICE AT ALL - so the hexagons were invented here, and break 2 is the setting that keeps a surface
without drawing a tile on it.

NO REGRESSION ON THE SILHOUETTE: front extent 382 px at break 0, 1, 2, 3 and at the new default, six timestamps matching within
2 px. The 364 in the older /tmp/KB baseline is stale - that directory predates the snout's +21 px and must not be used as a
before-image again.

COST, STATED: body median luminance in x 280..350, y 330..380 falls 0.8197 -> 0.7914, 3.5 per cent, because the tile's mean
brightening is gone with the tile. If the body needs to come back up, that is a level change, not a scale change.

WITHDRAWN: the reference flank's high-frequency sd of 0.0237 was measured on a 65x65 window of a 230 px body and is NOT
comparable to ours (60x40 of a 130 px body) - different magnification relative to the body. It is not evidence either way and is
not used. The visual comparison is the evidence.

PROCESS MISS, RECORDED: no prediction was written into the source before these four renders. The numbers above are measurements,
not a passed or failed test, and the next scale change gets a prediction first.

GUARD re-baselined ON PURPOSE here, with the reason named: FT_SCALEBREAK=0 reproduces the previous frame, so the old hash stays
reproducible.

## THE GUARD IS SOUND AND WAS ALREADY STALE (Dec 13 15:2x)

Main asked me to test the assumption the shipped-frame guard rests on before attributing anything. Tested, in this order.

1. IS THE RENDERER BIT-DETERMINISTIC? Yes. Six renders of one commit across three build directories: identical md5 every time.
   28ac0bd8 (tip ba93599) twice from different temp paths, and e55a2a8a (7a4378f4) twice, once from a git worktree and once after
   re-adding the untracked scale.png.import. So a hash guard is valid by construction and the drift is NOT nondeterminism.

2. WHEN DID IT GO STALE? Before this unit. A clean worktree of 7a4378f4 - which contains no scale code at all - renders
   e55a2a8a against the recorded 07254da9. The last honest re-baseline was 13:4x; the next commit, 7a4378f4 (the mouth crease),
   is the one that broke it. The guard was already lying when this unit started.

3. WITHDRAWN: "FT_SCALEBREAK=0 reproduces the previous frame", stated in the scale entry above and to Main. It does not.
   Bisected with three staged shader variants (/tmp/v1..v3.gdshader, generated by /tmp/mkvar.py):
     v1 uniform declaration alone                    e55a2a8a  (baseline, unchanged)
     v2 + the two gated UV/texture lines              e55a2a8a  (baseline)
     v3 + the h/edge/sNrm group                       b3490ad2  (moved)
   and FT_SCALEBREAK=0 FT_SCALESOFT=0 gives 633504f7, a third value, while FT_SCALESOFT=0 alone gives b7df2d0f. So the two flags
   interact and NO single switch currently reproduces 7a4378f4's frame. Which line inside the v3 group moves it is NOT yet known.
   The next step is mechanical, not a guess: bisect v3 into (a) the two gated h/edge blocks, (b) the sNrm declaration alone,
   (c) the sNrm multiplications alone, and render each.

WHAT THE GUARD SHOULD BE. Keep the hash: it is sound and it caught this. But it cannot be the only record, because it says a
change happened and never whether the change was the intended one. Beside it, record a structural fingerprint with a stated
tolerance - silhouette front extent per timestamp, body median luminance in a fixed window, fan share of the frame - and pin the
engine version (4.3.stable) in the guard line so an environmental drift is identifiable. A restore is checked against the
structural record; the hash is the tripwire, not the proof.

## THE STRUCTURAL FINGERPRINT OF THE SHIPPED BUILD (Dec 13 15:3x, tip ba93599 then 46d0f6d)

Recorded beside the hash guard, because the hash says a change happened and never whether it was the change I meant.
Regenerate with `python3 tools/fingerprint.py <dir of six frames from FT_SHOTS=45,70,90,110,130,150>`; definitions
and tolerances live in the script header and must not be redefined to make a result pass.

  frame      front   bodyMed   bodyPx
  f_22.42      382    0.7914    20590
  f_22.83      380    0.8133    26711
  f_23.17      377    0.8265    24728
  f_23.50      378    0.7593    26363
  f_23.83      379    0.7724    23862
  f_24.17      376    0.7906    27878

  front    376..382 px   (tolerance +-3)
  bodyMed  0.7593..0.8265 (tolerance +-0.020)
  bodyPx   20590..27878 (tolerance +-4 per cent, i.e. +-1001)

The scale unit moved bodyMed from 0.8197 to 0.7914 and moved neither front (382 px before and after) nor bodyPx beyond
noise. That is what the record is for: the change is readable as "surface contrast down, silhouette and size untouched".

### THE BISECT IS FINISHED, AND THE ANSWER IS THE PREVIOUS UNIT'S FIX (Dec 13 15:2x)

Split v3 into its two halves (/tmp/mkvar2.py, variants v3a/v3b/v3c):
  v3a  the two gated h/edge blocks only, sNrm forced to 1.0        e55a2a8a  THE BASELINE, EXACTLY
  v3b  the sNrm flag plus the uScaleSoft routing, no h/edge blocks  5730ea95
  v3c  both                                                          5730ea95

So the new break code is genuinely inert at uScaleBreak 0 - v3a reproduces 7a4378f4 byte for byte, which is the check I should
have run before claiming it. The only reason break 0 is not the old frame is the routing of uScaleSoft into the `uHl > 2.5`
normal assignment, which is the fix from the PREVIOUS unit: the old frame depended on uScaleSoft being honoured at line 147 and
IGNORED two lines later, and that unit made it honoured in both places. uScaleSoft is 1.0 on the pearl by default, so the
softening that was silently discarded now reaches the frame.

There is therefore no switch back to 7a4378f4's frame, and there should not be one: the switch would restore the bug. The
withdrawal above is not a lost capability, it is the bug being visible in the hash. FT_SCALEBREAK=0 FT_SCALESOFT=0 does not
return to it either, because uScaleSoft also drives the UV wobble that the baseline included.

The guard is re-baselined to 28ac0bd8 on this tip, once, with the scale unit named as the reason, and the engine is pinned in
check.sh (Godot 4.3.stable, Compatibility, opengl3, 412x915 of 540x960). tools/fingerprint.py now records the structural
quantities beside it and its header carries the definitions and tolerances.

### THE EYE GETS ITS OWN FINGERPRINT FIELD, BEFORE ANYONE CHANGES ITS HUE (Dec 13 15:2x)

Main's point: front, bodyMed and bodyPx would all report a clean result while the eye changed from amber to blue-grey, so a
palette pass could break the eye and the structural record would call it clean. Added to tools/fingerprint.py:

  eyeIris   the mean colour of the amber iris blob's ring at 0.6..0.9 of the blob's own radius.
  eyePupil  the 5th percentile luminance inside that blob.

THE DETECTOR HAD A FALSE HIT ON ITS FIRST RUN, recorded because it is the same class of defect as everything else this lane
finds: on one frame of six it locked onto a pale background object and reported ring colour 0.982 0.818 0.755 with a pupil at
0.837 - an eye brighter than the fish. The gate that fixes it is brightness, not shape: the iris ring must average below 0.60.
With that gate all six frames report an eye, and a frame with no qualifying blob reports NOT FOUND rather than a false one.

THE CURRENT AMBER EYE, recorded now so the change to blue-grey is a movement rather than a silent replacement:
  frame      eyeIris               eyePupil
  f_22.42    0.682 0.429 0.139     0.3216
  f_22.83    0.656 0.417 0.129     0.3106
  f_23.17    0.624 0.401 0.127     0.3267
  f_23.50    0.678 0.450 0.176     0.3036
  f_23.83    0.669 0.442 0.163     0.3227
  f_24.17    0.655 0.425 0.154     0.3225
  spread across six frames: R 0.624..0.682, G 0.401..0.450, B 0.127..0.176, pupil 0.3036..0.3267
  tolerances: +-0.05 per iris channel, +-0.04 on the pupil.

The reference's eye is a blue-grey ring around a black pupil, so the acceptance for the colour unit is eyeIris moving to a
B-dominant value with the pupil staying dark, measured by this field on the same six frames.

COLOUR UNIT PLAN, with Main's two additions: the ramp is fitted from the pale fish's back-to-belly axis in the fish's own frame
of reference across SEVERAL reference frames, and the spread across those frames is reported beside the fitted ramp, because a
ramp fitted from one frame is a measurement of that frame and not of the fish; if the frames disagree by more than the ramp's
own range then the fish varies and the ramp is an average, not a fact. The mottling amplitude stays untouched so the palette is
the only variable.

### THE REFERENCE'S EYE, MEASURED, AND TWO LOCATORS THAT DID NOT FIND IT (Dec 13 15:3x)

Main's acceptance clause: "eyeIris moves to a B-dominant value" is an adjective, so measure the reference with the same
definition and state its numbers and spread. Done, and the measuring itself produced the finding.

TWO AUTOMATIC LOCATORS FAILED AND ARE RETIRED.
  (a) A hue-specific blob rule (R > 0.45, R-B > 0.22, R-G > 0.12) finds the amber eye in our frames and cannot find a
      blue-grey eye at all, which is circular: the locator encodes the answer being tested.
  (b) A hue-agnostic dark-blob rule inside the body mask, gated on a bright ring, found something on 3 of our 6 frames and 1
      of 12 reference frames, and the reference hit was at (572,83), which is not the eye. Its second form, anchored on a
      dark pupil with a bright annulus at 1.1..1.6 pupil radii, "found" a candidate on every one of the 50 reference frames,
      scattered across the frame at (518,74), (65,443), (706,319) and so on, with pupil luminance 0.0000 - it was finding dark
      specks against bright surroundings. A detector that always reports something is the worst of the three.
  (c) What works is a HAND SEED plus a local search: a hand estimate of the eye's position from a contact sheet, then the
      darkest compact blob within 60 px of it that has a bright annulus. The seed is a judgement; the measurement is not.

MEASUREMENTS, pupil = darkest compact blob near the seed, iris = the annulus at 1.1..1.6 pupil radii, pupil luminance = the
blob's 5th percentile:
  frame    iris                pupilL   pupil radius   verdict
  f_004    0.588 0.535 0.570   0.0000   10.0 px        clean, but the annulus takes in pale surround so the blue is diluted
  f_012    0.605 0.629 0.762   0.0199   10.1 px        the cleanest case: B above R by 0.157 and above G by 0.133
  f_020    0.643 0.670 0.759   0.0045    8.7 px        the eye is occluded at this angle, the ring is not clean - not used
  f_024    0.560 0.535 0.620   0.0000    4.4 px        FALSE HIT on a dark slit at a fin edge - not used
  8x verification strip: /downloads/look/ref_eyes_8x.png, which is what caught the f_024 false hit and the f_020 occlusion.

WHAT THE NUMBERS SAY, and the acceptance they give: the reference's iris is B-DOMINANT, B above R by 0.157 in the cleanest
frame and by 0.02 to 0.12 in the others depending on how much pale surround the annulus takes in. Ours is R-dominant by 0.543
(0.682 0.429 0.139). So the acceptance for the colour unit is stated as numbers, not a colour word: eyeIris must go from
R-B +0.543 to a value with B above R, with the pupil staying below 0.05 luminance, measured on our six timestamps with the
fingerprint field and on these reference frames with this hand-seeded method.

The body ramp gets the same treatment in the colour unit, with the number of frames stated and the spread across them reported
beside the fitted ramp.

### THE EYE, BOTH WAYS: THE HIGHLIGHT EXCLUSION MOVES ALMOST NOTHING, AND THE TWO FRAMES DISAGREE (Dec 13 15:3x)

Main's read of the 8x strip was that the brightest part of the ring is a specular highlight rather than the fish's colour, and
that a highlight would drag the ring mean pale and inflate B. Tested on the two clean frames, in both bands, with and without
the top 5 per cent of luminance inside the annulus dropped:

  frame   band        top 5%   iris                R-B      pupil radius   px
  f_004   1.10-1.60   kept     0.588 0.535 0.570    +0.018   10.0           429
  f_004   1.10-1.60   dropped  0.578 0.526 0.564    +0.014   10.0           407
  f_004   1.05-1.30   kept     0.510 0.491 0.548    -0.038   10.0           199
  f_004   1.05-1.30   dropped  0.499 0.481 0.538    -0.039   10.0           189
  f_012   1.10-1.60   kept     0.605 0.629 0.762    -0.157   10.1           440
  f_012   1.10-1.60   dropped  0.586 0.611 0.750    -0.165   10.1           419
  f_012   1.05-1.30   kept     0.489 0.553 0.714    -0.225   10.1           198
  f_012   1.05-1.30   dropped  0.477 0.540 0.704    -0.227   10.1           188

THE HIGHLIGHT HYPOTHESIS IS NOT SUPPORTED: dropping the top 5 per cent of luminance moves R-B by 0.004 to 0.008, which is a
quarter of the tolerance I set on this field. The highlight is bright but small in area, so it cannot carry the ring's mean.
Reported rather than dropped, because a hypothesis that fails on the first measurement is worth as much as one that holds.

THE INNER BAND IS WHERE THE BLUE IS: on f_012, R-B goes from -0.157 in 1.10..1.60 to -0.225 in 1.05..1.30, so the outer annulus
is diluting the ring with pale surround exactly as the caveat said. The inner band is the one to target.

AND THE TWO FRAMES DISAGREE, which is the number that matters for the acceptance: f_004 is essentially NEUTRAL (+0.018 in the
outer band, -0.038 in the inner) while f_012 is clearly B-dominant (-0.157 / -0.225). Same pupil radius within 0.1 px, so this
is not a dilution artefact - the fish's eye reads pale lavender in f_004 and steel blue in f_012. So the reference does not have
one eye colour, it has a range, and an acceptance written to a single number would be fitting to whichever frame was picked.

ACCEPTANCE, revised to what the footage supports: ours must move from R-B +0.543 to a ring that is B-dominant by at least 0.15
in the cleanest frames, with the pupil below 0.05, and the target is the INNER band 1.05..1.30 of the pupil radius. A strong
saturated blue would overshoot the footage in the same way the amber overshoots it now.

COLOUR UNIT, two constraints recorded from Main's read of the same strip, to be applied when the ramp is fitted:
  1. The head is PALE PINK in both clean frames, not orange. The orange lives on the back and shoulders, so the back-to-belly ramp
     must be sampled at the MID-BODY back, from the dorsal ridge down - sampling near the head would measure pale pink, conclude
     the fish has no orange, and fit the ramp to the wrong thing.
  2. Report the ramp's spread across frames beside the fitted ramp, and state how many frames it is fitted from.

### EXTENDING THE EYE BASE: THREE SEEDS, ONE REAL EYE, AND THE METHOD'S SIZE FLOOR (Dec 13 15:3x)

Main asked for more frames and a count, with the contingency that a third or fourth frame coming in neutral would mean the
honest target is dominance with no magnitude. Five seeds placed in total, three eyes found and checked at 8x, two rejected:

  f_004   iris 0.510 0.491 0.548   R-B -0.038   pupil r 10.0 px   annulus 199 px   CLEAN
  f_012   iris 0.489 0.553 0.714   R-B -0.225   pupil r 10.1 px   annulus 198 px   CLEAN, the only clearly-blue frame
  f_036   iris 0.530 0.465 0.451   R-B +0.078   pupil r  7.6 px   annulus 109 px   REAL EYE, CONTAMINATED (see below)
  f_040   NOT FOUND   the pale fish's eye is too small at this distance to give a pupil blob
  f_048   NOT FOUND   the eye is turned away from the camera
  f_020   rejected earlier: occluded at that angle
  f_024   rejected earlier: false hit on a fin edge

f_036 IS A REAL EYE AND STILL NOT A CLEAN MEASUREMENT. The 8x check shows a black pupil with a blue-grey ring on the upper left
and peachy face on the right, seen from the front. At a pupil radius of 7.6 px the annulus at 1.05..1.30 is about 2 px wide, so
it takes in the face as well as the ring, and it comes out warm at +0.078. That is the instrument's SIZE FLOOR, not the fish:
below roughly 9 px of pupil radius this method cannot separate ring from surround.

WHAT THAT DOES TO THE ACCEPTANCE, stated as Main framed it: with one clearly-blue frame, one neutral frame, and a third that is
real but contaminated, the footage supports DOMINANCE and not a magnitude. The working acceptance is therefore R-B NEGATIVE in
the inner band 1.05..1.30 with the pupil below 0.05 - B above R, no threshold - and it stays PROVISIONAL until a fourth clean
large frontal eye turns up. The magnitude of 0.15 is withdrawn as unsupported: it came from a single frame.

Ours remains R-B +0.543, so the direction of the fix is unambiguous and only its size is uncertain, which is the right thing to
be uncertain about.

WHAT A CLEANER INSTRUMENT WOULD NEED, for the colour unit to consider rather than to build now: the ring cannot be separated
from the face by fixed radial bands when the eye is small or angled. Either restrict to eyes above ~9 px pupil radius (which
means the base grows slowly, at the frames where the fish is close), or fit the ring as a shape rather than a band - a thin
annulus whose radius follows the pupil's own edge, weighted by how far each pixel is from the face's colour. The first is
honest and slow; the second is a project.

### THE SIZE FLOOR WAS ENFORCED IN THE WRONG PLACE AND BROKE THE INSTRUMENT (Dec 13 15:3x)

Main asked for the eye's size floor to be enforced by the detector rather than remembered by the operator. Done - and the first
version of it made our OWN eye field unmeasurable, which is this lane's signature defect wearing a different coat: a rule aimed
at one measurement applied to a different measurement that happens to share a name.

THE TWO GEOMETRIES ARE NOT INTERCHANGEABLE.
  OURS: the ring is sampled INSIDE the amber blob at 0.6..0.9 of that blob's own radius. It never reaches the surrounding face,
        so it has no size floor. Our blob runs 3.3..4.7 px.
  THE REFERENCE'S: the annulus sits OUTSIDE the pupil at 1.05..1.30 of the PUPIL radius, and needs a pupil radius of at least
        9 px or the annulus is 2 px wide and takes in the face - which is how f_036 came out warm at +0.078 with a real
        blue-grey ring in the same crop.

Enforcing a 9 px floor on our field returned NOT MEASURABLE on all six timestamps, which would have destroyed the only
instrument that can see our eye change at all. Reverted; the floor now lives in the header, scoped to the reference method, and
eyeRad is printed in every row so the scale of the measurement is visible instead of assumed.

CONSEQUENCE FOR THE ACCEPTANCE, stated because it is the whole basis of it: because the geometries differ, our eyeIris and the
reference's annulus figure are NOT comparable numerically. Only the SIGN of R-B is comparable. That is why the acceptance is
dominance and not a magnitude, and the misplaced floor is the reason to say so out loud rather than leave it implied.

### THE EYE ACCEPTANCE, STATED ONCE AND WITH ITS CAVEAT IN THE SAME BREATH (Dec 13 15:3x)

The failure this guards against is a run six weeks from now comparing our eyeIris against the reference's annulus figure as if
they were the same measurement and concluding the fix overshot by 0.32. So the acceptance is written here and in the header of
tools/fingerprint.py, in one sentence with its caveat attached:

  our eyeIris must stop being R-dominant and become B-dominant - the SIGN of R-B goes from positive to negative - with the pupil
  below 0.05; ONLY THE SIGN IS COMPARABLE between our figure and the reference's, because ours is measured inside the amber blob
  at 0.6..0.9 of that blob's radius and the reference's outside the pupil at 1.05..1.30 of the pupil radius.

CORRECTION TO MY OWN FRAMING: I described f_004 at R-B -0.038 as "essentially neutral" and that understated the evidence. A
negative R-B is B-dominant whatever its size, so the clean base is TWO OF TWO B-DOMINANT, at -0.038 and -0.225, and the only
positive reading in the whole set is the f_036 measurement that the size floor excludes. Two clean frames agreeing on a sign is a
uniform base and dominance rests on it cleanly. What is not supported is a magnitude, and no magnitude is now fitted anywhere.

### THE BODY RAMP, FIRST STATION: THE HUE IS NOT THE PROBLEM, THE RANGE IS (Dec 13 15:4x)

Main's constraint for this unit was to sample back-to-belly at the MID-BODY from the dorsal ridge down, because the head is pale
pink and the orange is elsewhere. First station measured, and it reframes the unit.

METHOD. A hand box around the pale fish per frame, the largest warm-and-bright blob inside it, the vertical extent at that blob's
median column, then five stations at 0.15, 0.30, 0.50, 0.70 and 0.85 of that extent. The box is the judgement; the blob, the
extent and the stations are measurements. Every station is drawn back onto the frame (/downloads/look/ref_body_stations.png).

THE BOXES MOSTLY MISSED. Of six hand boxes, one found a body: f_004, blob 15,838 px, station x=518, dorsal ridge y=126, belly
y=259, height 133 px. f_001 found a 2,811 px blob 45 px tall, which is a petal and not a body, and f_012, f_020, f_024 and f_036
found nothing above the 500 px floor. So this is ONE frame, and per the lane rule at the top of this file that is a measurement of
one frame. It is recorded as a first station, not as the fish.

f_004, station x=518, top y=126, bottom y=259:
  frac  y     R     G     B     luma    R-B     R-G
  0.15  146   0.965 0.847 0.937  0.892   +0.027  +0.118
  0.30  166   0.941 0.808 0.867  0.856   +0.075  +0.133
  0.50  192   1.000 0.925 0.969  0.947   +0.031  +0.075
  0.70  219   0.671 0.537 0.533  0.570   +0.137  +0.133
  0.85  239   0.576 0.478 0.490  0.504   +0.086  +0.098

WHAT IT SAYS. Along one line down the fish, luminance runs 0.947 at the middle to 0.504 near the belly - a swing of 0.443 - while
R-B stays between +0.027 and +0.137. The reference's body is not strongly orange in the R-B sense at all; its warmth is R-G, and
its most striking property is a large LUMINANCE range from a cool near-white dorsal half to a darker warm lower flank.

OURS, measured the same way, six timestamps, the fingerprint's mid-flank box x 280..350 y 330..380:
  R 0.826..0.870, G 0.726..0.776, B 0.752..0.811, R-B +0.057..+0.075, R-G +0.094..+0.100
Our mid-flank hue is INSIDE the reference's range. R-B +0.065 against the reference's +0.027..+0.137, R-G +0.096 against
+0.075..+0.133. So the hue was never the main defect.

THE RANGE IS. Our shader's two stops that actually bracket the body are
  back  (1.0, 0.94, 0.88)  luma 0.949
  belly (1.0, 0.95, 0.90)  luma 0.952
which differ by 0.003 in luminance, and the warm stop (1.0, 0.76, 0.62), luma 0.816, is reached only at half strength. The
reference's body swings 0.443 over the same axis. Ours cannot, because the two ends of our ramp are the same brightness.

SO THE COLOUR UNIT'S TARGET CHANGES SHAPE. It is not "make the body warmer" - the hue already sits inside the reference's range.
It is "give the body a luminance gradient of roughly 0.4 from a near-white dorsal half to a darker warm lower flank", which is a
change to how the ramp is parameterised and to its two end stops, not a tint. Main's diagnosis that the ramp is keyed to height
and cannot vary along the body still stands; this adds that it barely varies across the body either.

NOT DONE, and named: five of six boxes need fixing before any ramp is fitted. The next run places them with the same 8x
verification used for the eye, records the rejections, and reports the station count and the spread of the luminance swing across
frames before anything is fitted.

### bodyRange: THE FIELD MAIN ASKED FOR, AND ITS FIRST READING CONTRADICTS THE NUMBER I GAVE HIM (Dec 13 15:4x)

Main asked for the luminance swing as a fingerprint field so the ramp change would be a movement in a field rather than a
judgement about a picture. Added: bodyRange is the luminance at the 0.15 station minus the luminance at the 0.85 station down the
body, the body's extent found at the median column of the largest warm-and-bright blob inside a mid-body box, the same station
method used on the reference so the two figures are comparable. Target 0.40, provisional, from the single reference frame f_004
whose swing is 0.443. Tolerance +-0.05.

ITS FIRST READING CONTRADICTS THE FIGURE I SENT. I told Main our two ramp stops differ by 0.003 in luminance, and that is true of
THE SHADER'S ALBEDO STOPS. It is not true of the frame: the rendered body's swing is +0.220 to +0.358 across the six timestamps.
The gradient comes from the lighting sweep, not from the albedo ramp, so the fish already has roughly two thirds of the reference's
range and the defect is a shortfall of about 0.1 to 0.2, not the total absence a shader figure implies. A transform figure is not a
frame figure, which is this lane's oldest lesson wearing new clothes.

CLIPPING, STATED BECAUSE IT CHANGES WHAT THE NUMBERS ARE: in a box of x 240..370 y 290..410 all six readings came back with the
blob touching the box's own top edge, so those stations were box-relative and every figure was a floor. Widened to x 230..380
y 250..430 the readings rose to +0.220..+0.358 and five of six STILL touch an edge. The field now prints CLIPPED: lower bound
beside any reading whose extent reaches the box, so a future run cannot mistake a floor for a measurement - the same discipline as
NOT MEASURABLE on the eye, applied to a different way of being wrong.

WHERE THAT LEAVES THE UNIT: the box has to be widened until no reading clips before the target can be set. Until then the honest
statement is that our swing is AT LEAST 0.22 and at most unknown, against a reference figure of 0.443 from one frame that itself
needs more boxes. Two provisional numbers, both flagged, neither fitted to anything.

### THE BOX DOES NOT CONVERGE, AND MAIN'S PICTURE CHECK IS WHY WE KNOW (Dec 13 15:4x)

Main's two conditions for widening the body box were: widen until nothing clips, AND re-validate the blob at 8x each time, because
a wider box can merge the fish with a bright background element and hand back a beautiful gradient that is half something else.
Both were applied. The second one is what caught the real problem, and it was not a flower.

WIDENING DOES NOT CONVERGE. Same six timestamps, three box widths:
  x 240..370 y 290..410   +0.220 .. +0.358   five of six clipped
  x 215..395 y 225..455   +0.062 .. +0.309   all six clipped
  x 200..410 y 200..480   +0.093 .. +0.235   all six clipped
The readings do not settle and they do not move monotonically: f_23.17 fell from +0.280 to +0.062 as the box grew. A floor should
rise toward its true value as the box opens, so this is not a floor any more, it is a different measurement each time.

THE PICTURE SAYS WHY (/downloads/look/our_body_blob_check.png). The warm-and-bright blob is THE WHOLE FISH - the dorsal fin and the
pectoral are inside it, and it runs past the box on the left and the top. So the "body extent" was the whole-fish extent, and the
0.15 and 0.85 stations were the dorsal fin tip and a belly fin, not the body's dorsal ridge and belly. The reference's f_004 worked
because that fish's fins are dimmer than its body; ours has bright translucent fins, so the same rule picks up the whole animal.
Two regions compared as one, for the third time on this lane.

THE FIX ATTEMPTED AND ITS RESULT: render the body alone with FT_HIDEFINS=1 and take the extent from that. It produced only 154
warm-and-bright pixels in the frame - the body is not warm in that render, so the mask has nothing to find and the extent came back
empty on all six. Not pursued further in this run. What should be used instead, and is available: the part-id mask this lane
already built for the fan, intersected with the fish id, gives an exact body mask rather than a colour rule that has to guess where
a fin ends.

WHERE THE UNIT STANDS, stated so it cannot be read as closer than it is: bodyRange exists as a field with a target of 0.40 and a
tolerance of +-0.05, both provisional from a single reference frame; our own reading is a lower bound somewhere between +0.22 and
+0.36 that the current method cannot pin down; the target must not be set until the extent comes from a body mask rather than a
colour blob; and the reference's own figure of 0.443 rests on one frame whose box also needs the same validation.

### THE REFERENCE'S 0.443 IS WITHDRAWN: ITS BLOB IS CONTAMINATED BY PETALS (Dec 13 15:4x)

Main asked for the reference's figure to be re-derived with the same scrutiny as ours before any target is set. Done, and the
scrutiny destroys it. /downloads/look/ref_f004_blob_check.png draws the blob the station method actually uses, at 3x, on f_004:
the red mask covers petals, background and only part of the fish. The station line at x=518 runs along a petal boundary, and the
two stations land on a petal edge and on a dark region of the fish's lower body - not on a dorsal ridge and a belly.

So the number is not a body swing. Measured as drawn it is +0.383 (0.893 at 0.15 against 0.509 at 0.85), and the earlier +0.443
came from the same contaminated mask through a slightly different route. Neither is a measurement of the fish's body.

WITHDRAWN, with the consequence stated plainly: the "the defect is range, not hue" finding was built on this figure, and the figure
does not survive. What survives is narrower and still useful - our own bodyRange readings of +0.22..+0.36 are measured through a
mask that includes our fins, so they are also not body swings, and there is at present NO validated figure on either side. The
target of 0.40 is withdrawn entirely, not adjusted.

THE HUE PART SURVIVES AND IS SEPARATE. Our mid-flank R-B +0.057..+0.075 and R-G +0.094..+0.100 came from a fixed box on the flank,
not from a blob, and the reference's station colours came from fixed coordinates on the fish. Those are measurements of colour at a
place, and a contaminated EXTENT does not invalidate a colour sampled at a stated point - though the reference's points were chosen
using the contaminated line, so they need re-picking on a validated extent before they are trusted either.

WHAT THIS COSTS AND WHAT IT TEACHES: the unit's headline finding is gone, and it went because a colour rule was trusted to define an
extent on an image full of pale petals. That is the fourth time on this lane that a boundary was inferred by a rule instead of
known - the scale lattice, the eye annulus, our body extent, and now the reference's - and it is the reason the part-id mask is the
right instrument on our side and hand placement validated at 8x is the only instrument on the reference's.

### HOW THE REFERENCE'S PLACEMENT WILL BE MEASURED: PRECISION AND ACCURACY ARE SEPARATE CHECKS (Dec 13 15:4x)

Main's refinement, recorded before the next run starts so the method is not improvised:

  THREE BLIND PLACEMENTS give the SPREAD, which is the PRECISION floor and the number the target's tolerance is built from. Blind
  means: do not look at the previous placement before making the next, and do not nudge a line toward the one before it. A placement
  adjusted to agree with the last one measures nothing.
  THE 8x CONFIRMATION that each extent lands on the fish is the ACCURACY check, and it is the one that catches a systematic
  misreading.

Both, because they catch different failures. Three placements by one person on one afternoon will agree with each other and can all
be wrong in the same direction - which is exactly what f_004 did: the line was confidently on a petal from the start, so
self-consistency would have come back tight and said nothing about it. Precision without accuracy is a confident measurement of the
wrong thing, and this lane has produced several.

The falsifier, stated in advance: if the three placements disagree by more than the shortfall being chased, the shortfall is not a
finding, and saying so is a result rather than a failure.

### BUNDLE NAMING: A FAULT FIXED RATHER THAN REMEMBERED (Dec 13 15:4x)

Two cuts inside one minute wrote to one path, so the file on this side and the file on Main's side diverged while both looked
valid. Nothing went wrong downstream, and the reason is worth keeping: every bundle is hash-verified at the receiving end against
the number reported before it moves, so a collision shows up as a mismatch and stops rather than as a silent substitution.

The fix is tools/cut.sh: it names the file to the SECOND, refuses to write if the path already exists, and prints path, bytes,
sha256, every branch tip and the tree state in one block. A minute-resolution name is a collision waiting for the one minute a lane
is working fastest, which is the same shape as every other defect here - a rule that happens to work until the moment it matters.

### OUR bodyRange FROM THE PART-ID MASK: +0.190..+0.344, MEAN +0.232 (Dec 13 18:5x)

Main's order: the part-id mask for ours, then blind hand placements at 8x for the reference. The first half is done and it is the
first body-range figure on this lane that has no inferred boundary.

METHOD. Render the same six frames with FT_FIDDBG=1, which paints the body white (vFid 0) and each fin its own code, so the body
mask is the white component - the renderer's own segmentation, not a colour rule. The mask is filled and opened, its median column
found, the extent taken at that column, and the two stations read at 0.15 and 0.85 of that extent FROM THE NORMAL RENDER at the
same coordinates, so nothing about the shading changes.

  frame     x    top  bot   h   body px   L@0.15  L@0.85   range
  f_22.42  310   278  398  120   15054     0.919   0.694   +0.225
  f_22.83  311   274  400  126   15554     0.900   0.556   +0.344
  f_23.17  310   275  402  127   14864     0.915   0.706   +0.209
  f_23.50  310   280  402  122   14371     0.893   0.675   +0.218
  f_23.83  309   278  402  124   15331     0.876   0.686   +0.190
  f_24.17  310   276  405  129   15284     0.895   0.691   +0.204
  spread across six frames: +0.190 .. +0.344, mean +0.232.

THE OVERLAY WAS CHECKED (/downloads/look/our_body_mask_stations.png): the mask covers the body and no fins, the station line runs
from the dorsal ridge to the belly, and the eye sits to the right of the line rather than under it. Six of six frames agree on the
station column to within 2 px, which is what a mask-derived extent should do and what the colour-blob extent could not.

f_22.83 IS AN OUTLIER AND ITS CAUSE IS VISIBLE: L@0.85 is 0.556 against about 0.69 in the other five, so something dark crosses the
lower station at that instant - most likely the mouth crease or the pectoral's shadow. Not corrected and not excluded; it is
reported as the high end of the spread.

WHAT THIS DOES NOT DO: it does not set a target. The reference figure is withdrawn and no validated reference measurement exists yet,
so our +0.232 has nothing to be compared against. It is a number on our side of a comparison whose other side is still missing.

### THE REFERENCE PLACEMENT DID NOT START, AND THE REASON IS THE INSTRUMENT (Dec 13 18:5x)

Two attempts to place the reference's body extent, on f_012 and on f_020, both missed the fish: the crops were built from
coordinates I read off a contact sheet, and those readings are off by 200 to 300 px. The f_012 crop landed on water and the f_020
crop landed on the caudal fan with the "Too touchy..." caption across it.

That is not a mistake worth shrugging at, because it is the hand-placement uncertainty showing up before any measurement exists: if
my first two placements are 200 px from the fish, then a set of three blind placements would be three guesses, and their agreement
would measure nothing. A placement needs a LOCATOR first - the largest warm component across the whole frame, or a template match
on the head - and only then a crop centred on it. Reading coordinates off a montage is not a locator.

So the reference half is unstarted rather than half-done, and the next run's first step is the locator, not the placement.

### THE GRADIENT'S SIGN IS INVERTED, MEASURED ON A PLACEMENT THAT PASSES THE 8x CHECK (Dec 13 18:5x)

A locator first, as it should have been from the start: the largest warm-and-bright component that does not touch the frame border.
It puts the pale fish in f_020 at bbox x 212..605 y 130..425, centroid (418,265) - which is 200 to 300 px from where I had been
aiming by eye off a contact sheet, and that is why two earlier crops landed on water and on the caudal fan.

The placement on f_020, made on the located crop and then checked at 5x (/downloads/look/ref_f020_placed_5x.png): station x=460,
dorsal ridge y=190, belly y=338, height 147 px. Both stations land inside the body - the upper one in the warm orange dorsal band,
the lower in the pale flank - so the ACCURACY check passes.

  station    y     R     G     B     luma    R-B     R-G
  0.15      212  0.698 0.525 0.486  0.573   +0.212  +0.173
  0.50      264  0.816 0.655 0.624  0.699   +0.192  +0.161
  0.85      316  0.898 0.784 0.757  0.815   +0.141  +0.114
  bodyRange = 0.573 - 0.815 = -0.243

THE REFERENCE'S BODY IS DARKER ON THE BACK AND BRIGHTER AT THE BELLY. Ours, from the part-id mask, is +0.190..+0.344 with mean
+0.232 - BRIGHTER ON THE BACK AND DARKER AT THE BELLY. The signs are opposite, and the magnitudes are comparable, so this is not a
shortfall in range: our body's luminance gradient is INVERTED relative to the reference's.

That also re-reads the colour data in the same station: the reference's back is the most saturated warm point (R-B +0.212) and it
gets paler and brighter toward the belly (R-B +0.141). Orange on the back, white at the belly, and the belly is the BRIGHT end.
Our fish has the pale bright end at the top.

ONE PLACEMENT, ONE FRAME - so this is a direction, not a target, and it is stated as such. But the sign is large compared with any
placement error I could make without putting the stations outside the fish, and the 5x check confirms both stations are inside the
body. What it does NOT yet establish is the size of the reference's gradient across frames, which is what three blind placements on
three frames will give.

WHAT THIS MEANS FOR THE COLOUR UNIT, and it is a different job than "give the body more range": our fish is lit and ramped as a
top-lit object, and the reference's reads as a body whose bright end is the belly. Reversing that is a change to the ramp's
direction and probably to which end carries the warm stop - not a tint and not a contrast increase.

### THE DISCRIMINATING TEST: THE COLOUR RAMP HOLDS ACROSS ORIENTATION, THE LUMINANCE GRADIENT DOES NOT (Dec 13 20:5x)

Main set the test as a discrimination rather than a confirmation: if the pale belly is the fish's COLOURATION the sign holds however
the fish is turned, and if it is a LIGHT the sign inverts with the fish's roll. Two hand placements, verified at 5x, on two
differently oriented fish.

  f_020  station x=460, dorsal ridge y=190, belly y=338, h 147. Fish head up-right, banked.
         0.15  luma 0.573  R-B +0.212  R-G +0.173
         0.50  luma 0.699  R-B +0.192  R-G +0.161
         0.85  luma 0.815  R-B +0.141  R-G +0.114
         bodyRange = -0.243      R-B change, back to belly = -0.071
  f_024  station x=510, dorsal ridge y=265, belly y=409, h 144. Fish side-on, head lower-left, nearly level.
         0.15  luma 0.788  R-B +0.357  R-G +0.239
         0.50  luma 0.544  R-B +0.259  R-G +0.165
         0.85  luma 0.601  R-B +0.110  R-G +0.118
         bodyRange = +0.187      R-B change, back to belly = -0.247
  f_004  REJECTED for this purpose: a flower occludes the flank, so no station can be placed on the body there. Recorded as a
         rejection rather than skipped.

THE TWO AXES DISAGREE, AND THAT IS THE ANSWER.
  COLOUR IS CONSISTENT: in both frames the back is the most orange point and the belly the palest, R-B falling by 0.071 and 0.247.
  The magnitude differs, the SIGN does not, across two quite different orientations. That is the fish's colouration, and it supports
  Main's hypothesis that the dorsal-to-ventral colour ramp is an albedo property.
  LUMINANCE IS NOT CONSISTENT: bodyRange is -0.243 in one frame and +0.187 in the other. It flips with the fish's orientation, which
  is the signature of light rather than colour.

SO THE UNIT SPLITS IN TWO, and the split is measured rather than argued:
  1. A dorsal-to-ventral ALBEDO ramp on the body: saturated orange at the dorsal ridge falling to near-white at the belly, driven by
     the same station coordinate the fingerprint samples. This is the fix Main identified and the colour axis supports it.
  2. The luminance gradient is a LIGHTING property and must NOT be matched to a single frame's figure - it varies frame to frame in
     the footage itself. Our +0.190..+0.344 is not wrong for being the other sign; it is a different light on a different day. What
     can be matched is the colour ramp, and the luminance should be judged as plausible-or-not rather than as a number to hit.

THE SIZE OF THE COLOUR RAMP, to be built from: R-B runs +0.21 to +0.36 at the dorsal station and +0.11 to +0.14 at the belly, so the
ramp spans roughly 0.07 to 0.25 in R-B depending on the frame - a range, not a number, and the target will be stated as a range.

ONE MORE THING THE 5x CROP SETTLES: the reference's flank at this magnification has fine, irregular, low-contrast scales, rows of
them, nothing like a lattice. That is an independent confirmation that the scale unit's break-2 default was right and break 3
(which removed the surface almost to the no-texture floor) would have been too far.

### IMPLEMENTATION NOTE FOR THE ALBEDO RAMP, BEFORE IT IS BUILT (Dec 13 20:5x)

Main's note, recorded so the build cannot drift from the instrument: DRIVE THE RAMP FROM THE SAME NORMALISED DORSAL-VENTRAL
COORDINATE THE FINGERPRINT SAMPLES, not from a world-space height. The station is a fraction of body height at a given x; if the
ramp uses a different coordinate the two drift apart the moment the fish bends or the body deforms, and the fingerprint would then
measure the ramp's own error and report it as the fish's colour. The shader already has vUV for the body surface, so the ramp's
coordinate has to be pinned to the same quantity the station uses rather than to vLoc.y, which is a position in the fish's local
space and moves with the deformation.

Two frames is a thin sample for "consistent" and the target is a range rather than a number for that reason. A third placement on a
third orientation is owed when it is cheap, and two are not treated as settled until it lands.

### THE TWO-FRAME SPLIT IS WITHDRAWN: THREE PLACEMENTS DISAGREE ON BOTH AXES, AND THE STATION IS THE SUSPECT (Dec 13 20:5x)

The third placement was owed and it cost one frame's work. It does not confirm the split; it breaks it.

  frame  orientation                      bodyRange   R-B back-to-belly
  f_020  banked, head up-right              -0.234         -0.084
  f_024  side-on, level                     +0.204         -0.185
  f_013  three-quarter, angled to camera     +0.387         +0.150
  (specular excluded from every station: the 9x9 patch mean taken over pixels below its 70th percentile of luminance, so the
   figures are not carried by a highlight - and f_013's dorsal station stays cool at R-B -0.037 with the highlight removed, so
   that station is the fish and not a reflection.)

NEITHER AXIS IS CONSISTENT ON THREE. The colour ramp, which held its sign across two frames, does not hold it across three. So the
split I reported - "colour is consistent, luminance is not" - is WITHDRAWN. It was two points, and two points always agree on a sign.

THE STATION IS THE SUSPECT, AND THE REASON IS STRUCTURAL: MY STATION IS VERTICAL IN IMAGE SPACE. On a fish that is banked or angled
toward the camera its own dorsal-ventral axis is not vertical, so a vertical line cuts different anatomy in each frame - across the
shoulder in f_013, across the flank in f_024. That is a rule that ignores the object's orientation, which is the same class of defect
as every other instrument failure today, and it means the disagreement cannot yet be attributed to the fish.

WHAT SURVIVES: three placements, each verified at 8x/5x as landing inside the body, and the honest statement that on those three the
reference's body shows no consistent dorsal-ventral trend on either axis. Not "the fish varies" and not "the fish is consistent" -
the method cannot yet tell those apart.

THE FIX, before any further placement is worth making: place the station along the FISH'S OWN dorsal-ventral axis, perpendicular to
its long axis, with both derived from the located blob's principal axis rather than from the image's vertical. That is measurable
from the blob's second-moment matrix and needs no new data.

THE THIRD LANE RULE IS STRENGTHENED BY THIS AND ITS WORDING SHOULD CHANGE FROM A TEST TO A PRECONDITION: before asking whether a
property can be a target, establish that it is being measured along the object's own axes. A property measured along the image's
axes on a rotating object is a measurement of the rotation.

### STATIONS ALONG THE FISH'S OWN PERPENDICULAR: TWO FRAMES NOW AGREE TIGHTLY, THE THIRD IS REJECTED (Dec 13 20:5x)

The long axis is the located blob's principal direction from its second-moment matrix; the station runs perpendicular to it through
the centroid; the ends are 0.15 and 0.85 of the blob's extent along that perpendicular; every station is a 9x9 patch with the top 30
per cent of luminance excluded; and the UP end is assumed dorsal, which is the assumption Main named and which the 5x check is there
to confirm rather than to assume.

  frame  orientation                     bodyRange   R-B dorsal-minus-ventral   verdict
  f_020  banked, head up-right             -0.022          +0.331                both stations on the body
  f_024  side-on, level                    -0.011          +0.323                both stations on the body
  f_013  three-quarter, angled to camera    +0.099          -0.180                REJECTED - see below

THE AXIS FIX WORKS, AND THE EVIDENCE IS THE CONVERGENCE. With vertical image-space stations the same three frames gave bodyRange
-0.234 / +0.204 / +0.387 and R-B -0.084 / -0.185 / +0.150. Along the fish's own perpendicular, the two frames that pass the 5x
check agree to 0.011 on bodyRange and 0.008 on R-B, and both say the same thing: the dorsal side is the WARMER one by about 0.33 in
R-B and the body's luminance gradient is essentially flat (about -0.02, dorsal slightly darker).

f_013 IS REJECTED BY THE PICTURE, NOT BY ITS NUMBER. In its 5x check the perpendicular runs off the body at the lower-right end and
the 0.85 station lands on translucent fin rather than flank - visible in /downloads/look/ref_axis_stations.png. The second-moment
axis fixes the DIRECTION but the EXTENT still comes from the blob, and the blob includes fins. So f_013's -0.180 is a measurement of
a fin, and it is rejected on that ground.

WHAT IS STILL MISSING, named: the extent along the perpendicular must be the BODY's, and the reference has no part id. On the
reference the only honest way is to mark the belly edge by hand at the station and confirm it at 8x - the same treatment the eye's
placement got. That is the next step, and until it is done the reference base is TWO frames, which by the first lane rule is not
enough to set a target on.

WHAT TWO FRAMES DO SUPPORT, provisionally and stated as such: the dorsal side carries the warm colour (about +0.33 in R-B against the
ventral side) and the body's luminance gradient is small in both. That is a DIRECTION for the albedo ramp, which is the fix Main
identified, and it is consistent with the reference's back being its most orange region.

### STRIPPING THE FINS: THREE FRAMES NOW AGREE ON BOTH SIGNS (Dec 13 20:5x)

Main's suggestion: fins are thin and the body is thick, so an erode-then-dilate strips the fins, and the second-moment extent then
comes from the body. Swept two levers on the same three frames - opening radius and the luminance cut that excludes translucent fin.

  setting        frame   area    bodyRange   dR-B
  open3          f_020   49875     -0.022   +0.331
  open3          f_024   28993     -0.011   +0.323
  open3          f_013   27150     +0.099   -0.180     <- the frame that disagreed
  open6_thr68    f_020   45837     -0.026   +0.324
  open6_thr68    f_024   25077     -0.051   +0.347
  open6_thr68    f_013   19175     -0.174   -0.118
  open9_thr68    f_020   45139     -0.022   +0.332
  open9_thr68    f_024   24909     -0.046   +0.340
  open9_thr68    f_013   18230     -0.227   +0.022

AT open9_thr68 ALL THREE FRAMES AGREE ON BOTH SIGNS for the first time: bodyRange -0.022, -0.046, -0.227, every one negative; dR-B
+0.332, +0.340, +0.022, every one non-negative with the third near zero. The 5x check shows f_013's stations back on the body, which
is what the opening was for (/downloads/look/ref_body_extent_open9.png).

TWO REASONS THIS IS NOT YET A RESULT TO BUILD ON, stated before anyone builds on it:
  1. f_020's dorsal station sits at the very top of the reduced extent and may be on the dorsal fin's base rather than the back. The
     station is inside the blob; whether the blob's top at that station is body or fin base is exactly the question the opening was
     supposed to settle, and at this radius it has not settled it for that frame.
  2. The opening takes f_013's blob from 27,150 to 18,230 px, a third of it, so it may be eating body rather than fin. A setting that
     reaches agreement by removing the part that disagreed is the same defect as a threshold chosen to make a test pass.

WHAT WOULD SETTLE IT: the same sweep on ten to twenty frames, with the 8x check on every placement and the rejected frames counted.
Three frames agreeing is a better three than yesterday's three, and it is still three.

WHAT THE DIRECTION NOW IS, provisionally: the dorsal side is the WARMER one, about +0.33 in R-B against the ventral side, and the
dorsal side is slightly DARKER, bodyRange about -0.02 to -0.23. That is a dorsal-to-ventral albedo ramp with a warm dark back and a
pale belly, which is what a Ryukin is and what Main predicted from the footage.

### VALIDATING THE OPENING RATHER THAN SWEEPING IT: THICKNESS AND COMPONENTS (Dec 13 20:5x)

Main's test: fins are thin and the body is thick, so print the blob's THICKNESS along its long axis before and after the opening. What
disappears is where the thickness was below the radius. Two prints per frame, plus a component count, and they settle it.

THICKNESS PROFILES, ten bins along the long axis, opening radius 9 at threshold 0.68 (px of thickness):
  f_020  pre  147 217 225 295 294 239 155 118  98  79   lost 0.9% total, losses at the thin ends (bins 7-9)
  f_024  pre   86  96 157 165 197 182  57  74  81  62   lost 0.7% total, 22 px lost in bin 9
  f_013  pre   86 135 167 213 241 179 197 201 162 170   lost 5.9% total, 31 px lost in bin 2
The wide middle bins - 4, 5, 6, where the body is thickest - are preserved within a few px in all three frames. So the opening is
not eating flank. That is the answer to the question the sweep could not give.

THE THRESHOLD, TESTED THE SAME WAY (0.62 against 0.68, no morphology): 8.1 per cent lost in f_020 with the losses in bins 7-9, 13.5
per cent in f_024 with 81 and 39 px lost in bins 7 and 8, 8.6 per cent in f_013 with 23 px in bin 4. The threshold removes the thin
caudal end, which is what it was for.

AND THE COMPONENT COUNT EXPLAINS THE AREA DROP THAT WORRIED ME:
  f_020  1 component -> 2,  largest 45,854 -> 45,139  (-1.6%),  total -0.9%
  f_024  14 -> 5,          largest 25,087 -> 24,909  (-0.7%),  total -5.0%
  f_013  20 -> 17,         largest 24,803 -> 18,230  (-26.5%), total -7.1%
So the third of the blob I reported as lost in f_013 is NOT the opening removing a third of the fish: the total fell 7.1 per cent and
the largest component fell 26.5 per cent, which means the opening DISCONNECTED a ~6,600 px piece from the body in that frame. For
f_020 and f_024 the opening is gentle on the body, 1.6 and 0.7 per cent.

THE VERDICT, stated plainly: the opening is validated on f_020 and f_024 and it is NOT validated on f_013, where it cuts a large piece
away and where the numbers moved most. So f_013's agreement at open9 is at least partly an artefact of the cut, exactly as the earlier
caveat suspected, and the frame that disagreed is the frame the instrument damages.

NEXT, in order: keep the opening at a radius that leaves the body intact on the frames where it can be checked (9 is fine on two of
three), and either fix or drop f_013. Then spend the ten to twenty frames on a setting that has been validated rather than swept.

### THRESHOLD ONLY, AND THEN STATION POSITION: ONE AXIS IS ROBUST AND ONE IS NOT (Dec 13 20:5x)

Main's conclusion was to drop the opening and keep the threshold. Tested, and it does not restore the three-frame agreement: with the
threshold alone f_013 reads bodyRange +0.082 and dR-B -0.158 while f_020 and f_024 read -0.026/+0.324 and -0.052/+0.338. So f_013's
agreement at open9 was the opening's cut, exactly as the caveat said.

THE EDGE HYPOTHESIS, TESTED AND REJECTED. The 0.15 and 0.85 stations sit near the silhouette edge where a grazing reflection could
dominate, so the stations were pulled inward:

  stations         f_020 bodyRange / dR-B     f_024 bodyRange / dR-B     f_013 bodyRange / dR-B
  0.15 / 0.85      -0.026 / +0.324            -0.052 / +0.338            +0.082 / -0.158
  0.25 / 0.75      +0.042 / +0.266            +0.097 / +0.228            -0.273 / -0.273
  0.30 / 0.70      +0.062 / +0.260            +0.126 / +0.192            -0.345 / -0.224

WHAT IS ROBUST AND WHAT IS NOT, which is the result:
  dR-B IS ROBUST for the two frames that pass the 8x check: positive at every station pair and under every mask setting tested
  (open3, open6_thr68, open9_thr68, threshold only), running +0.19 to +0.35. The dorsal side is the warmer one, by roughly a third
  of a unit of R-B, and no choice I have made moves that sign.
  bodyRange IS NOT ROBUST: on the SAME two frames it goes from -0.026 to +0.126 as the stations move inward. It changes sign with
  where you measure, so it cannot be a target - the third lane rule, now with its own evidence rather than an argument.
  f_013 DISAGREES AT EVERY SETTING (-0.158, -0.273, -0.224), so that is the frame and not the instrument: its dorsal station sits
  where the body is backlit by the bright tank top, and the frame is excluded from the colour base with that reason recorded.

A FORTY-ONE FRAME SWEEP WITH THE SAME AUTOMATIC STATIONS IS NOT EVIDENCE AND IS RECORDED AS SUCH: 41 of 50 frames passed the locator
gates (9 rejected: f_022, f_029-f_033, f_039, f_040, f_043), and the signs came out -0.914..+0.409 for bodyRange with 27 of 41
negative and -0.522..+0.338 for dR-B with 17 of 41 positive. That is not a distribution, it is the placement noise of an
anatomically unanchored station, the same failure as the earlier 30-frame sweep. A corpus sweep needs the placement validated per
frame, which is the expensive thing, and there is no shortcut around it.

WHAT THE COLOUR UNIT CAN BUILD ON, stated as a direction with its evidence: the body's albedo ramp runs WARM at the dorsal side to
PALE at the ventral, by about +0.2 to +0.35 in R-B, robust across four mask settings and three station pairs on two verified frames
in two different orientations. The LUMINANCE gradient is left to the lighting, because it is not a stable property of the fish at this
resolution and it is not a target.

### MAIN'S ON-FISH CHECK FOUND MOST OF MY STATIONS OFF THE BODY: THE dR-B ROBUSTNESS CLAIM IS WITHDRAWN (Dec 13 21:0x)

Main's one-line check was to print the mask value and the raw pixel at each station. It found that most of my stations were not inside
the blob at all:

  f_020  0.15 depth 0.0 px  (outside)   R-B -0.055    0.50 depth 30.4   0.85 depth 16.3
  f_024  0.15 depth 3.0     (marginal)  0.50 depth 0.0 (outside)   0.85 depth 14.0
  f_013  0.15 depth 0.0     (outside)   0.50 depth 17.8   0.85 depth 0.0 (outside)

THE BUG: the station's extent was t.min()..t.max() over ALL blob pixels. On a CURVED goldfish body the extreme perpendicular values
come from a different station along the body, so a straight perpendicular through the centroid exits and re-enters and its far ends
land on the tank. Seven of nine stations across the three frames were at or outside the silhouette edge.

SO THE dR-B ROBUSTNESS CLAIM IS WITHDRAWN, in full: "positive at every station pair under all four mask settings, +0.19 to +0.35" was
computed with a station that was often sampling the tank, and a number measured partly on the background is not a measurement of the
fish. That was the claim I was ready to hand the colour unit as a target. It is withdrawn before it was used, which is the only good
thing about it.

TWO REPAIRS TRIED, BOTH INSUFFICIENT, RECORDED:
  1. BANDED EXTENT - the perpendicular extent taken only within 12 px of the station along the long axis. f_020 then had all three
     stations inside, but f_024's middle station and all three of f_013's were still at depth 0.0. A curved body still exits a
     straight line.
  2. LONGEST RUN - the station becomes the longest contiguous run of blob pixels along the perpendicular, so both samples are inside
     by construction. It works: all six samples inside on all three frames. But the runs are only 19 to 58 per cent of the apparent
     perpendicular extent (f_013 44 px, f_024 52 px, f_020 126 px), so the two samples are close together on a chord and the numbers
     collapse - dR-B +0.301 / +0.024 / -0.127, bodyRange -0.018 / +0.055 / -0.086. Inside the body and no longer measuring the body's
     thickness.

THREE EXTENT DEFINITIONS, THREE DIFFERENT ANSWERS, AND THE THIRD IS THE ONE THAT IS INSIDE THE FISH. What that establishes is that the
reference's dorsal-ventral measurement is NOT yet made, and the geometry it needs is a normal to the body's MEDIAL AXIS at the
mid-body rather than a perpendicular to the principal axis - a skeleton, so the station follows the body's curve. That is the next
instrument and it is a real piece of work, not a parameter.

WHAT STANDS AFTER THIS RUN, stated narrowly: the locator (gated, caption-excluded, bbox reported), the part-id body mask and
bodyRange on OUR side (+0.190..+0.344, mean +0.232, no inferred boundary), the eye fingerprint field with its recorded amber values,
the three lane rules, and the finding that the reference's flank carries fine irregular low-contrast scales rather than a lattice. The
reference's body COLOUR ramp is not established and nothing is fitted to it.

### THE MEDIAL-AXIS STATION: EVERY SAMPLE VERIFIED INSIDE, AND f_013 IS THE OUTLIER AGAIN (Dec 13 21:0x)

Main's construction, built as specified: runs along the perpendicular at each station, their MIDPOINTS chained into a medial axis,
the tangent fitted to that polyline, the normal to it at mid-body, and the two stations on that normal. This is the first instrument
on this lane where every sample is verified inside the body, and the print proves it.

  frame  midpoints  medial slope  run along the normal   stations                 bodyRange   dR-B    both inside
  f_020     13         0.649        85 px  (-40..46)      0.15 L 0.747 R-B +0.030   -0.070   +0.223     yes
                                                          0.85 L 0.817 R-B +0.253
  f_024     13         0.606       174 px  (-48..126)     0.15 L 0.784 R-B +0.053   +0.088   +0.168     yes
                                                          0.85 L 0.696 R-B +0.222
  f_013     13         0.452        41 px  (-22..20)      0.15 L 0.683 R-B +0.157   -0.150   -0.140     yes
                                                          0.85 L 0.833 R-B +0.017

WHAT THIS SUPPORTS, narrowly and only this: on the two frames whose cross-section at mid-body is large enough for the two stations to
sample different parts of the flank - 85 px and 174 px - the dorsal side is the WARMER one, by +0.223 and +0.168 in R-B. That is the
third instrument to say so on those two frames and the first on which every sample is inside the fish.

f_013 IS THE OUTLIER AGAIN, and its run explains it: 41 px of cross-section, less than a quarter of f_024's, so its two stations are
30 px apart on a strongly foreshortened body and each is a 9x9 patch - the patches nearly touch. The frame is excluded for that
measured reason rather than for backlighting or for the opening's cut.

bodyRange DOES NOT SURVIVE THIS INSTRUMENT EITHER: -0.070, +0.088, -0.150. It has now been inconsistent under every one of the five
extent definitions tried today, which is as settled as a negative result gets. It is not a target and it should not be tracked as one.

THE DIRECTION, final for this run and stated with its base: warm dorsal, pale ventral, +0.17 to +0.22 in R-B, on two of three verified
frames under the medial-axis instrument and on those same two frames under two earlier instruments. Base is TWO frames. It is a
direction for the albedo ramp and not a magnitude, and the colour unit should carry it as such until the base is larger.

### THE ELIGIBILITY GATE: NO SHAPE CRITERION SEPARATES THE TWO SUPPORTING FRAMES FROM THE OUTLIER (Dec 13 21:0x)

Main asked for the eligibility criterion to be written down before the next frame is added, so the base grows by a rule rather than by
picking the frames that worked. Attempted, and the obvious criteria do not separate them:

  frame  blob length  mid-body cross-section  ratio  stations apart
  f_020     384 px            126 px          0.33       88 px      supports the direction
  f_024     369 px             52 px          0.14       36 px      supports the direction
  f_013     288 px             44 px          0.15       31 px      disagrees

  A CROSS-SECTION-TO-LENGTH RATIO DOES NOT SEPARATE THEM: f_024 at 0.14 supports the direction and f_013 at 0.15 does not.
  A PATCH-SEPARATION RULE DOES NOT SEPARATE THEM EITHER: f_013's stations are 31 px apart with 9 px patches, which is three patch
  widths, so a two-patch-width gate passes it.
  And the blob length is the whole animal including the caudal, so the ratio is measuring the tail as much as the body - the same
  two-regions-as-one defect this lane keeps finding.

SO THERE IS NO DEFENSIBLE GATE YET, and writing one from three frames would be fitting the rule to the outcome - which is exactly
what the eligibility criterion is supposed to prevent. The honest position: the direction rests on two frames that agree, the third
disagrees for a reason none of my criteria capture, and the base cannot be extended by rule until a criterion exists that is derived
from the body's own geometry rather than from the blob's.

WHAT WOULD PRODUCE ONE: the body's length and depth measured from the MEDIAL AXIS - the polyline's own length for the first, the run
lengths along it for the second - rather than from the blob's bounding shape, which includes the fins. That is a small extension of
the instrument that already exists and it is the next step for the colour unit, ahead of any new frame.

### THE GATE EXISTS: ASPECT FROM THE MEDIAL AXIS SEPARATES THEM, TOTAL TURNING DOES NOT (Dec 13 21:0x)

Main proposed two candidates computable from the same medial axis - aspect, and total turning, on the hypothesis that a foreshortened
view has a strongly curved axis because the far end turns away. Both computed, body part of the axis only (stations whose cross-section
is at least 40 per cent of the maximum, which drops the caudal):

  frame  axis length  mid cross-section  ASPECT   total turning
  f_020     438 px         146 px         0.332     1818 deg     supports the direction
  f_024     384 px         133 px         0.347     1192 deg     supports the direction
  f_013     586 px          62 px         0.106     1882 deg     disagrees

ASPECT SEPARATES, BY A FACTOR OF THREE: 0.332 and 0.347 against 0.106. Both numbers come from the body's own geometry - the medial
axis's length and the run length across it - and neither comes from the blob's bounding shape, which is what the criterion had to be.
THE GATE: a frame qualifies when mid cross-section over axis length is at least 0.20. That admits the two frames that agree with room to
spare and excludes f_013 by a wide margin, and it is not a threshold tuned between them - the nearest qualifying value is 0.332 and the
nearest failing one is 0.106.

TOTAL TURNING DOES NOT SEPARATE, and the reason is the sampling rather than the idea: 1818, 1192 and 1882 deg are sums of absolute
angle changes over a polyline sampled every 4 px, so each step carries the quantisation noise of the run midpoint and the total
accumulates it. A turning measure on this axis would need the polyline smoothed over a length comparable to the body's depth before the
angles meant anything. Recorded as an idea that has not been tested rather than as one that failed.

WHAT THIS DOES TO THE COLOUR BASE: the two-frame direction now has a stated admission criterion, so the base can be grown by rule -
every frame whose medial aspect is at least 0.20 gets measured, every frame below it is excluded with a number, and nobody has to
decide case by case which frames to keep. That is what Main asked for and it is the first thing this lane has produced today that is
both a measurement and a rule.

### THE GATE'S JUSTIFICATION, IN THE TERMS A LATER READER NEEDS (Dec 13 21:0x)

The threshold is 0.20 on medial aspect, and it is a criterion rather than a tuned number for a reason that has to be written down or it
will look arbitrary: the nearest qualifying value is 0.332 and the nearest failing one is 0.106, so 0.20 sits in a gap five times wider
than either margin. A number chosen between 0.31 and 0.34 would be a fit; this one is not.

THE MECHANISM CONFIRMS ITSELF IN THE NUMBERS. f_013's axis is the LONGEST of the three at 586 px while its cross-section is the SMALLEST
at 62 px. That is the signature of a body curving away from the camera - the projected axis traces a longer path because the far end
wraps, while the visible depth collapses - so aspect catches it through both terms at once, which is why it separates where every
blob-based ratio failed.

AND THE PASSING VALUES ARE THE ANIMAL. A fancy goldfish's body depth is roughly a third of its length, and 0.332 and 0.347 are exactly
that. A gate whose passing values match the creature is one that can be defended to someone who was not in the room, which is the test
the lane's other instruments have not met today.

STATE OF THE LANE AT THIS POINT, for whoever picks it up:
  MEASURED AND KEPT: our bodyRange from the part-id mask, +0.190..+0.344 mean +0.232, no inferred boundary; the eye field with the
    amber values recorded across six timestamps; the scale unit's break-2 default, independently confirmed by the reference's flank
    showing fine irregular low-contrast scales; the shipped-frame guard re-baselined once with 4.3.stable pinned, plus the structural
    fingerprint; the medial-aspect gate itself.
  IN AND UNVERIFIED: nothing. The reference colour ramp is a DIRECTION on two frames, not a measurement, and it is not in the shader.
  NOT MEASURED: the reference's body colour ramp at a base large enough to set a target; the waterline; the blossoms; the fan tone; the
    glass.

### THE ORIENTATION TEST AT SCALE: THE SIGN DOES NOT HOLD, AND THE PLACEMENTS SAY WHY (Dec 14 02:5x)

The queued test, run on the instrument the gate validated: every reference frame located, blob built, medial axis from run midpoints,
aspect gate at 0.20, and the dorsal and ventral stations measured along the normal at mid-body.

  33 of 50 frames qualified and were measured, both stations inside the blob.
  dR-B POSITIVE (dorsal warmer) IN 15 OF 33. Not a sign that holds across orientation, and not a sign that inverts either.

THE PICTURE EXPLAINS THE CORPUS BETTER THAN THE STATISTIC DOES (/downloads/look/ref_orient_check.png, six qualifying frames drawn with
the locator's bbox, the medial axis and both stations). Two failures are visible at a glance:
  1. THE ASPECT GATE IS NOT VALIDATED AT SCALE. Qualifying aspects run from 0.202 to 1.933. A fish's depth cannot be twice its length,
     so for the high-aspect frames the "axis length" has collapsed - the body part of the axis is a few points long and the ratio is
     meaningless. The gate was calibrated on three frames and it does not generalise; it passes frames whose geometry it has misread.
  2. THE STATIONS ARE NOT ALL ON THE BODY. In f_038 and f_042 the blob's box contains fin and background and the stations land on pale
     fin, and in f_020 one station sits at the fin edge. Both are inside the blob, which is all the on-fish check ever proved.

SO THE CORPUS RESULT IS NOT AN ANSWER TO THE COLOUR QUESTION, in either direction: 15 of 33 is what a mixture of good and bad placements
produces, and it cannot be separated into the two without checking every frame by eye. That check is the work, and it is the same
conclusion the lane reached twice already - the automatic placement is not good enough, and the honest unit is a small number of
verified placements, not a thousand automatic ones.

WHAT THE ORIENTATION TEST NEEDS BEFORE IT CAN RUN AT SCALE: a placement that is on the body by construction on the reference as well
as on our frames. The reference has no part id, so that means either hand-marking the body outline per frame, or an instrument that
rejects a placement it cannot confirm - a station whose 9x9 patch straddles the silhouette edge, for instance, is refusable by
construction, which would at least keep fin-edge samples out of the corpus and let the survivors be counted honestly.

STATE: the colour question is open. The two-frame direction from last night is not contradicted and not confirmed; it remains two
frames. Nothing is fitted to it.

### THE GATE NOW REJECTS, AND THE CORPUS STILL CANNOT ANSWER THE QUESTION - FOR A REASON I HAD NOT NAMED (Dec 14 02:5x)

Main's two orders applied. The aspect gate is now a rejection band rather than a report: a fish in profile is never wider than it is
long, so anything above 0.70 is a misread axis and no station from that frame is usable. A silhouette-edge check was added as well - a
station is valid only when every pixel of its 9x9 patch is at least 3 px inside the blob.

  50 frames: 18 ACCEPTED; 4 rejected above 0.70 (f_015 1.85, f_019 1.27, f_021 0.81, f_041 1.93); 8 below 0.20; 11 at the
  silhouette edge; 9 with no usable axis.
  Among the 18 accepted, dR-B is positive (dorsal warmer) in 7.

THE EDGE CHECK'S PROOF FAILED AND THE COUNT IS THE REAL EVIDENCE. I meant to show it refusing a known fin-edge patch and accepting a
known body patch, and the two patches I picked both came back at 23.3 and 17.0 px depth - both passing. So that demonstration proved
nothing; what proves the check works is that it refused 11 of 50 frames. Recorded because a proof that silently passes is the kind of
evidence this lane has learned not to accept.

THE PICTURE, BOTH SIDES OF THE GATE (/downloads/look/ref_gate_rejects.png): the three worst-aspect rejections and three accepted frames.
f_021's rejection is plainly right - the blob is nearly empty and its stations sit in blank water. f_015 and f_019 look like reasonable
placements rejected by a rule because their axis collapsed. On the accepted side the stations are on the fish in all three.

AND THE REASON 7 OF 18 CANNOT BE READ AS AN ANSWER, which I had not named until the picture made it plain: THE POLARITY IS IMAGE-UP.
The "dorsal" station is the end of the normal whose y component points up, so for a fish that is rolled or banked the labels swap and
the measurement inverts. So 7 of 18 is consistent both with "the fish has no consistent ramp" and with "my labelling inverts on rolled
fish", and this instrument cannot separate them. The two-frame direction from last night is therefore NOT contradicted and NOT
confirmed - it is unmeasurable by this test until the polarity comes from the fish's own anatomy rather than from the image.

WHAT FIXES THE POLARITY: the eye is on the side of the head and the dorsal fin is opposite the belly, so either can anchor it. The
cheapest is the eye's own position relative to the medial axis, which the eye field already finds - the dorsal side is the side away
from the eye's vertical offset at the head end. That is the next step, and it is small.

### THE COLOUR DIRECTION DOES NOT HOLD: THE POLARITY CONFOUND IS RULED OUT, AND THE SIGN IS MIXED AMONG LEVEL FISH TOO (Dec 14 02:5x)

The two-frame direction from last night - warm dorsal, pale ventral - is CONTRADICTED by the larger base. With the rejection band and the
silhouette-edge check in place, 18 frames are accepted and the sign is mixed. The obvious explanation was my own image-up polarity
convention, which would swap the labels on a rolled fish. That explanation is now tested and it FAILS:

  LEVEL fish (axis within 30 deg of horizontal), 5 frames:   dR-B positive in 2
    f_003 -0.171, f_006 +0.185, f_014 -0.076, f_025 +0.223, f_050 -0.023
  STEEP fish (more than 60 deg from horizontal), 7 frames:   dR-B positive in 3
    f_007 +0.015, f_008 -0.007, f_009 -0.154, f_016 -0.109, f_027 +0.017, f_038 +0.173, f_045 +0.000

If polarity were the cause, the LEVEL set - where image-up is the fish's own up - would be consistent. It is 2 of 5, with the two
largest values of opposite sign (-0.171 and +0.223). So the reference's pale fish does NOT show a consistent dorsal-warmer ramp at this
instrument's resolution, and the two-frame direction is withdrawn as a property of the fish.

WHAT THE TWO FRAMES WERE: two placements, both with the dorsal station on the warm orange back, chosen on frames where the body was
large and clear. They were a real measurement of two fish at two moments, and the corpus says the fish does not always look like that.
That is the first lane rule doing its job one level down - two points agreed on a sign and the third frame and the corpus did not.

WHAT THIS MEANS FOR THE COLOUR UNIT, and it is not nothing: the ramp cannot be taken from a single measured axis across frames, because
the axis does not carry a consistent ramp. What the corpus DOES show, in every frame, is a body whose colour varies strongly across its
own surface - orange on the back in some frames, pale in others - and the unit's target has to be built from that variation rather than
from a dorsal-ventral rule. The honest next step is to characterise the VARIATION (the distribution of R-B over the body mask, per
frame) rather than the gradient along one line, and to check whether the distributions are stable across frames even when the gradient
is not.

TWO CORRECTIONS TO THE INSTRUMENT'S LANGUAGE, from Main, recorded because they change what a rejection means:
  THE ASPECT BAND IS A PROFILE FILTER, not an invalid-geometry filter. f_015 is a fish seen from behind and f_019 is at a steep angle;
  their blobs are genuinely taller than long because the tail is foreshortened, so a placement can be good and still fail a bound
  derived from a profile. The rejection means "this view cannot answer a dorsal-to-ventral question", which is defensible, rather than
  "this placement is wrong", which it is not.
  THE PROOF IS THE EYEBALLED PAIR, the coverage is the count. f_021 rejected with both stations in blank water and f_003 accepted with
  stations on the body are the demonstration that the gate does the right thing; the 11-of-50 count only shows it does something.

### THE NOISE FLOOR: THE COLOUR MEASUREMENT IS NOT NOISE-LIMITED, SO THE WITHDRAWAL STANDS ON THE CORPUS AND NOT ON THE INSTRUMENT (Dec 14 02:5x)

Main's question, before the colour withdrawal is final: same station, same frame, perturb the placement by a pixel or two, and report
how much R-B moves. That number is the floor, and every comparison afterwards is against it rather than against zero. Measured on the
29 frames that pass the profile band, eight perturbations each (-1, -2, +1, +2 px along the body normal and along the axis), the
station pair being 15% and 85% of the run through the body at the mid-body station:

  station dR-B, spread over the 8 placements:   median 0.019   mean 0.027   max 0.102

The level-frame spread that decided the withdrawal was 0.394 across five frames. That is 20 times the median floor and 3.9 times the
largest single-frame floor in the whole corpus, so the between-frame variation is OUTSIDE the instrument's noise and the colour null
is interpretable rather than uninterpretable. What the corpus says is therefore a statement about the fish: across the 29 band-pass
frames the dorsal-minus-ventral R-B at the mid-body station runs from -0.217 (f_049) to +0.238 (f_020) and is positive in 12, and the
LEVEL subset - where image-up is the fish's own up - is still 2 of 5 positive. The withdrawal of the direction stands, and it now
stands on the fish disagreeing rather than on the instrument being unable to see.

What the floor also does, which matters for reading any single frame: a frame whose own |dR-B| is under its own floor carries no sign
information at all. Four do - f_045 (+0.000 against a 0.000 spread), f_008 (-0.007 against 0.023), f_018 (-0.008 against 0.006) and
f_047 (-0.017 against 0.012) - so those are uninformative rather than negative, and any future count of the sign must say so instead of
counting them as evidence for a side.

THE DISTRIBUTION'S PRECISION, Main's second ask, so that per-frame distributions compare with known uncertainty. The distribution of
R-B over the body-mask interior (every pixel at least 3 px inside the mask, so the mask edge cannot contribute), quantiles p10/p50/p90,
with the two uncertainty sources that exist for it: where the mask edge sits (erode and dilate by 1 and 2 px) and where the mask sits
on the frame (translate by 1 and 2 px in x and y). Twelve perturbations per frame, same 29 frames:

  precision, ptp over the 12 perturbations:   p10  median 0.012  max 0.035
                                              p50  median 0.012  max 0.059
                                              p90  median 0.008  max 0.024
  between-frame spread of the same quantiles: p10  ptp 0.098  IQR 0.016
                                              p50  ptp 0.192  IQR 0.067
                                              p90  ptp 0.306  IQR 0.071

So p50 resolves between-frame differences down to about 0.012 against an IQR of 0.067 - a factor of 5.6 - and p90 down to 0.008
against 0.071. The distribution is a usable instrument at this precision, and unlike the single station it uses the whole body rather
than two patches, which is why it is the better base for the colour unit.

WHAT IT ALREADY SHOWS, stated as a candidate and not a conclusion: in every frame the warmest tenth of the body is far warmer than the
coolest tenth. p90-p10 runs from 0.083 to 0.294 with a median of 0.176 across the 29 frames, and only f_045 (a near-uniform patch,
0.000) and f_047 (0.012) are flat. A body whose R-B varies by about 0.18 across its own surface in every frame, while the
dorsal-minus-ventral sign at one station flips, is a body with strong local warm regions whose position is not tied to the top or the
bottom. That fits the fine irregular scales the flank examination saw at 5x, and it argues against any body-wide dorsal/ventral ramp as
the thing to match. The next unit is to say WHERE on the body the warm tenth sits, in the fish's own coordinates, before anything is
built from it.

Files: /tmp/noisefloor.py and /tmp/distprec.py, sharing /tmp/refmask.py for the locator and station code so the two instruments cannot
drift apart. Full tables at /tmp/noisefloor.txt.

### THE THREE-NUMBER TALLY, AND TWO NUMBERS I HAD ALREADY SENT THAT IT CORRECTS (Dec 14 03:0x)

Main's convention, now the fourth lane rule: a frame counts only when its own |dR-B| exceeds its own placement floor, and the tally
reports informative-positive, informative-negative and uninformative as three numbers. Applied with each frame's own floor, measured
on the same eight placements the noise floor used. The frame set is the 18 the gate accepts, and the reconstruction is verified rather
than assumed: it reproduces the recorded classification exactly, LEVEL (<=30 deg of horizontal) being f_003, f_006, f_014, f_025,
f_050 and STEEP (>60 deg) being f_007, f_008, f_009, f_016, f_027, f_038, f_045.

  ALL 18 accepted     informative-positive 6   informative-negative 7   uninformative 5
                        +: f_006, f_007, f_020, f_024, f_025, f_038
                        -: f_003, f_005, f_009, f_014, f_016, f_018, f_044
                        u: f_008, f_011, f_027, f_045, f_050
  LEVEL  (n=5)        informative-positive 2   informative-negative 2   uninformative 1
                        +: f_006, f_025      -: f_003, f_014      u: f_050
  STEEP  (n=7)        informative-positive 2   informative-negative 2   uninformative 3
                        +: f_007, f_038      -: f_009, f_016      u: f_008, f_027, f_045
  MID 30..60 (n=6)    informative-positive 2   informative-negative 3   uninformative 1
                        +: f_020, f_024      -: f_005, f_018, f_044      u: f_011

  ALL 29 band-pass    informative-positive 10  informative-negative 12  uninformative 7
                        u: f_008, f_011, f_026, f_027, f_045, f_048, f_050

TWO CORRECTIONS TO NUMBERS I HAD ALREADY REPORTED, made the same night the convention arrived:

  "dR-B positive in 12 of the 29 band-pass frames" becomes 10 positive, 12 negative, 7 uninformative. f_026 (+0.088 against a 0.102
  floor) and f_027 (+0.017 against 0.022) are inside their own floors, so they are not positive and are not negative either.
  "the level subset is 2 of 5 positive" becomes 2 positive, 2 negative, 1 uninformative: f_050 (-0.023) sits inside its own 0.036
  floor. The shape is unchanged, so the withdrawal of the colour direction stands on a three-number tally as well as on a two-number
  one, and it is the better version of the same finding.

WHAT THE THREE-NUMBER VERSION ADDS, and it is the cleanest statement of the null the lane has had: among the 18 accepted frames only
13 can carry a sign at all, and they split 6 positive against 7 negative. That is a coin flip on the frames capable of answering, not
a weak trend, and it is the number to quote from now on rather than any count that includes the five silent frames.

Files: /tmp/tally18.py (the accepted set, the verified classification and the three-number tallies) and /tmp/tally.py (the same
convention over the 29-frame band-pass set), both on /tmp/refmask.py.

### THE CANONICAL STATEMENT OF THE COLOUR RESULT (Dec 14 03:0x, Main's wording)

Three different claims read as the same null in a summary and only one of them is supported:

  "the direction is wrong"            NOT supported. 13 informative frames, 6 positive against 7 negative, does not establish that
                                      the true ramp runs the other way.
  "the instrument cannot see it"      NOT supported. The placement floor is 0.019 median against a 0.394 between-frame spread, so the
                                      instrument resolves this quantity easily.
  "there is no consistent direction"  SUPPORTED, and this is the one to quote. On the 13 frames that can carry a sign the split is 6
                                      against 7, which cannot tell a consistent ramp from none.

The correct sentence for any later document or report: the reference's dorsal-minus-ventral body colour shows no consistent direction
at this instrument's resolution - the corpus cannot distinguish a consistent ramp from none - with the measurement able to resolve
differences far smaller than the between-frame variation it found. Not "the fish disagrees", which claims a direction of its own, and
not "unmeasurable", which claims a failure of the instrument.

### REMOTE CLAIMS, CHECKED PER CLAIM AND PER REMOTE (Dec 14 03:1x, on Main's fleet correction and its two addenda)

The fleet correction says pushes have not been landing and that every "pushed and verified" tonight is false. Applying it per claim
rather than per lane, and checking the URL before trusting the read-back, because the third failure shape Main named is a clone whose
origin is a local bundle file: `git ls-remote` then exits 0 and prints a hash off the wrong object.

THE LANE HAS TWO REPOS AND THEY ARE IN DIFFERENT STATES.

  ~/godot/fishp, the lane's source repo:  `git remote get-url origin` -> error: No such remote 'origin' (exit 2), and
    `git config --get-regexp '^remote\.'` prints nothing. There is no remote and there never was. So every commit in this lane's
    source, including tonight's, is SANDBOX-ONLY and reaches anyone only as an attached git bundle. No push claim was ever made for
    it, and none can be.

  ~/ryukin/kl, the site repo:  all three steps, in one turn:
    1. `git remote get-url origin` -> https://github.com/aeiouvcode/kin-living-pond.git (exit 0). A github.com URL, so the
       clone is connected to the object it claims.
    2. `git push origin main` -> exit 128, fatal: could not read Username for 'https://github.com': terminal prompts disabled.
       This sandbox has no credentials, so no push can happen from here now.
    3. `git ls-remote origin refs/heads/main` -> 97b9496cec0c05a23af5c2dc740e189cb9a3913e (exit 0), equal to local HEAD, and
       HEAD's tree cd5ebb31c4fb6bacf2164835de77d8ae5df75882 equals origin/main's tree.
    VERDICT: the site repo's main IS on the remote, and that claim stands. It was pushed 2026-12-11 20:43 IST, when a token
    existed, and the remote tree carries goldfish-godot-proc/g1a78340.pck and the rest of that build. This is a per-claim
    exception to "no push has landed": verified by a live read of a github.com URL, which is the test Main set.

WHAT WENT WRONG IN MY OWN READING OF IT, and it is the mirror image of the defect: `git branch -vv` said "ahead 1", because
origin/main still held 3fad160. The remote was in fact current at 97b9496 and the LOCAL remote-tracking ref was stale, having never
been fetched. So a cached ref can understate the remote as easily as overstate it, and the direction of the error is not knowable
from the cached ref. One fetch moved origin/main to 97b9496 and the tree comparison then came out identical.

WHAT IS NOT VERIFIED AND MUST NOT BE CLAIMED: that the proc page is served. The Pages URL returned no content to a crawler, which
is consistent with Pages being off and with Main's earlier finding that aeiouvcode.github.io/ 404s. deploy.sh cannot run here (its
token path does not exist, so it exits at line 4). "The files are in the repository" and "a page is served" are different claims
and only the first is verified.

THE RULE, recorded here because it is record integrity and outranks ordinary note-taking: a remote claim needs `git remote get-url
origin` printing a github.com URL, a `git push` exit 0, and `git ls-remote origin <ref>` printing the commit hash, all in one turn,
with the hash quoted verbatim. Anything less is "attachment only, not on a remote". And never infer either direction from a
remote-tracking ref.

### BUNDLE CADENCE, AND THE DEPLOY PATH RECORDED AS DEAD (Dec 14 03:1x, from Main)

BUNDLES: one per UNIT OF WORK, not one per record entry. The standing instruction to cut a bundle as the last action of every run is
narrowed by this. A unit of work is a measurement or a build step that lands; a wording correction to an existing entry is not one,
and the next unit's bundle carries it anyway, because a bundle carries the whole history. Tonight's noise-floor cut and tally cut
were two units and are already mirrored; the record-wording and remote-claim entries after them were folded into the remote-claim
cut and need no further one.

DEPLOY, AS A HARD FACT rather than a pending item: `deploy.sh` requires the token at
/home/sandbox/.vault/github-push-token-aeiouvcode-7140cf/password, which does not exist, so it exits 1 at its fourth line before it
exports anything. The deploy path is dead from this sandbox and is reported as dead, not retried. Serving is off for the Pages site
(no content to a crawler, consistent with Pages disabled), and that is an account action belonging to the user rather than something
this lane works around.

### THE REMOTE RULE, FINAL FORM (Dec 14 03:1x, Main, last word on it)

Four shapes, and they are different failures rather than one:
  1. A CACHED REF. `git rev-parse origin/<branch>` or `git branch -vv` reads a local ref that moves only on a real push or a fetch.
     It overstates after a failed push (old value, HEAD moved) AND understates when the remote moved and was never fetched. The
     direction is not knowable from it, so "my work is pushed" and "the remote is untouched" are equally untrustworthy. THIS LANE
     MET SHAPE 1, in the understating direction: branch -vv said ahead 1 while the remote was current at 97b9496.
  2. ORIGIN POINTING AT A LOCAL BUNDLE. Every command succeeds, ls-remote exits 0, prints a real hash, and measures a stale snapshot.
  3. NO CREDENTIAL ON A PUBLIC REPO. Push exits 128 with "could not read Username", reads still work anonymously, so the repo
     looks alive. This lane's site repo is shape 3 for pushing: push exit 128, read exit 0 with the hash.
  4. NO CREDENTIAL ON A PRIVATE REPO. ls-remote ALSO exits 128 with the same message as a failed push. An exit-128 read does not
     mean the repo is absent; it means there is no credential. Do not file a remote as dead on that error.

THE TEST, all in one turn: (a) `git remote get-url origin` prints a github.com URL, (b) `git push` exits 0, (c) `git ls-remote
origin <ref>` prints the commit hash, quoted verbatim. If (a) or (c) fails with a credential error the honest answer is "cannot
verify from here", which is a THIRD statement: not "not pushed" and not "the remote is gone".

AND THE PART THAT CHANGES HOW THIS RECORD IS WRITTEN: a true claim resting on a broken check cannot be told apart from a false one.
This lane's site-repo push was real, and the check it originally rested on (a cached ref) would have said the same thing if the push
had failed. That is a CHECK FAILURE, recorded as one, and the claim is not retracted. Do not manufacture a retraction that is not
needed; the defect was in the instrument, not the fact.

Work still travels the same way: bundle it, attach it, send it to Main, whose relay mirrors it to the private backups. That path has
never failed.

### THE FIN MEMBRANE TRANSMITS, AND THE RAYS ARE THE OPAQUE PART: THE FIN UNIT IS A GENUINE FIN UNIT (Dec 14 05:0x)

Main's question before the fin unit: does our fin membrane transmit any of what is behind it, or is the high ray-to-membrane
contrast caused by an opaque membrane, in which case the fin unit is a translucency unit wearing a fin's clothes. Measured, not
reasoned.

METHOD, the two-backdrop pair that was built for exactly this (main.gd FT_BG, Dec 13 07:2x), run fresh on the current build at
t=23.50 with water and blossoms hidden so nothing but the fin sits between it and the backdrop. display = alpha*C + (1-alpha)*B, so
white minus black is (1-alpha) per pixel. Three renders: black backdrop, white backdrop, and the part-id dump for an exact fin mask.
No inferred boundary anywhere: the fin region is the fid dump's own id, the body is its own id, and the background is the rest.

  CONTROL, and it is what makes the rest readable:  background 0.980 (that IS full transmission, so 0.980 is the scale, not 1.0)
                                                     body       0.0004 mean, 0.000 median  (opaque, and it does not move)

  CAUDAL, the whole fin mask, 38523 px:   mean transmission 0.238 of the backdrop, median 0.080
  and the distribution is not one thing:
     fin px whose black-frame luma is under 0.10   24121 px  (63%)   the fin draws almost nothing here
     where the fin actually draws, 14402 px:        mean 0.199, p25 0.012, p50 0.100, p75 0.336, p90 0.587
     split by how bright the fin is against black:
        ray cores   (luma 0.45+)  11811 px   mean transmission 0.134
        mid         (0.25..0.45)   1096 px   mean transmission 0.633
        dim         (0.10..0.25)   1495 px   mean transmission 0.398

THE ANSWER: yes, the membrane transmits, and it transmits MORE than the rays do - 0.40 in the membrane between rays against 0.13
through the ray cores, a three-fold difference in the same fin. The membrane is not the opaque part. So this is a genuine fin unit
and contrast is a fair target for it.

WHAT THE NUMBERS ALSO SAY, and this is the part I did not expect: 63 per cent of the fin's area draws so little against a black
backdrop that it is effectively absent, while the ray cores are opaque and bright. That is precisely the comb-of-wires look the
side-by-side shows. The fin is not a translucent sheet with visible ribs; it is ribs with almost nothing between them. The lever is
therefore not "make the membrane transmissive" - it already is - and not "reduce the rays' alpha" alone, but the BALANCE: the
membrane has to CARRY the fin (more emission and albedo, i.e. visible material) while the rays come down, so that the ray-to-
membrane contrast falls from both sides at once.

WHAT THIS DOES NOT MEASURE, stated because it bounds the claim: the pair isolates the fin over a uniform backdrop, so these are
display-unit (sRGB) figures for a black-to-white swing and not linear alphas; and the real backdrop is the pale water, whose
brightness sits near the white case, which is why the recorded real-frame rib/gap ratio is 1.02 against a material figure of 1.14.
The reference side cannot be measured this way at all, because its backdrop cannot be changed; the reference enters the unit as a
ray-to-membrane CONTRAST measured inside its own frame, with the contrast between the two sides compared rather than the
transmission.

Files: /tmp/TB/{black,white,fid}/f_23.50.png; the transmission map at /downloads/look/fin_transmission.png, amplified 3x so a 0.10
transmission reads as mid grey.

### THE FIN UNIT, SPECIFIED WITH BOTH SIDES MEASURED (Dec 14 05:0x)

Main's constraints on the unit: the membrane's PRESENCE is the thing to move and contrast is only the check that the gap closed, and
the real-frame ratio 1.02 must stay beside the material 1.14, because the distance between what the material does and what the frame
shows is what a fix has to close.

THE MEASUREMENT, moor caudal on both sides, same statistic (luminance percentiles inside a patch), display units.

  REFERENCE f_004, patch x 330..385 y 500..555, 55x60, placed at 6x inside the dark fan and clear of the RYUKIN wordmark:
     mean 0.168   p10 0.105   p50 0.148   p90 0.179   p90-p10 0.074   sd 0.142
     water beside it, x 450..530 y 640..700: mean 0.689, sd 0.003 (flat)
     PRESENCE, water minus fin: 0.521

  OURS, patch x 55..115 y 600..700, 100x60, taken inside the part-id mask of the moor's caudal (mask bbox x 41..187 y 559..792):
     mean 0.199   p10 0.052   p50 0.134   p90 0.476   p90-p10 0.424   sd 0.170
     water elsewhere, x 280..360 y 780..870: mean 0.706, sd 0.056
     PRESENCE, water minus fin: 0.507

  ours, whole-mask figures so patch choice is not the only number: moor caudal p90-p10 0.643, sd 0.250; pale caudal p90-p10 0.191,
  sd 0.074, mean 0.888 (brighter than the water, it glows).

WHAT THIS SAYS, and it is not what I expected an hour ago. PRESENCE IS ALREADY RIGHT: the fin sits 0.507 below the water against the
reference's 0.521, a 3 per cent difference on a quantity that ranges over the whole image. The fin's overall darkness relative to its
surroundings needs no change at all. What is wrong is entirely INSIDE the fin: our p90-p10 is 5.7 times the reference's, and the
excess is all on the bright side. Our p90 is 0.476 where the reference's is 0.179, while our p10 (0.052) is DARKER than the
reference's (0.105). So ours is darker gaps and much brighter ribs; the reference is a dark velvet membrane with ribs barely above it
(its p90 sits 0.031 above its median, ours 0.342 above).

THE LEVER, as Main framed it: raise the membrane's own presence (emission and albedo, so the material carries the fin) and bring the
ray emission down, holding the fin's mean at about 0.199 so presence stays at 0.507. The check is p90-p10 falling from 0.424 toward
the reference's 0.074 to 0.10 with the mean held inside 0.02 of 0.199. Both numbers move at once and neither is a target on its own,
which is the failure Main named: contrast alone can be met by flattening the fin into a fan that measures well and looks wrong.

WHAT THE UNIT'S FIGURES DO NOT CARRY, stated so the tolerance is honest: the two fins are at different magnifications (the
reference's caudal is about 200 px across, ours about 146), so the patches cover different numbers of rib periods and p90-p10 is not
magnification-free; it is one patch per side and the reference's carries hand-placement error that nothing removes, so the tolerance
is set by that error and precision past it is wasted; and the real-frame rib/gap ratio 1.02 against the material 1.14 stands beside
these figures, because the composite compresses what the material does and the fix has to move the FRAME number.

### CORRECTION TO THE FIN UNIT'S REFERENCE PATCH: IT CAUGHT THE WORDMARK, AND THE PRESENCE GAP IS REAL AFTER ALL (Dec 14 05:1x)

The patch in the entry above (x 330..385, y 500..555) has the top of the RYUKIN wordmark's R inside its bottom edge. The contamination
is small in area, which is exactly why it survived my own check: the contrast figure barely moved. What it moved was the MEAN, and the
mean is the presence number.

  CONTAMINATED patch y 500..555:  mean 0.168  p90-p10 0.074  presence 0.521
  CLEAN patch     y 480..540:     mean 0.127  p10 0.089  p50 0.129  p90 0.159  p90-p10 0.069  sd 0.030  max 0.199  frac>0.5 0.000
                                  water 0.689 (sd 0.003)  ->  PRESENCE 0.562

Max luminance 0.199 and not one pixel above 0.5 is the check that the clean patch has nothing but fin in it. Ours for comparison, same
patch geometry, max 0.706 with 8.4 per cent of pixels above 0.5, all of them the bright rays and all of them legitimately fin:
  mean 0.199  p10 0.052  p50 0.134  p90 0.476  p90-p10 0.424  sd 0.170   water 0.706 (sd 0.056)  ->  PRESENCE 0.507

SO THE UNIT SPEC CHANGES IN ONE RESPECT, and it is the one Main named as the thing to move: PRESENCE IS NOT ALREADY RIGHT. It is 0.507
against the reference's 0.562, so our fin sits 0.055 too light against its water, a gap of about 10 per cent of the quantity. The
earlier sentence in this record saying presence needs no change at all was an artefact of the wordmark and is withdrawn.

CONTRAST IS UNCHANGED AS THE PROBLEM: 0.424 against 0.069, a factor of 6.1, and sd 0.170 against 0.030, a factor of 5.7. Both point
the same way, which makes the change coherent rather than a trade: take the bright side down (ray emission) and the fin down with it
(membrane density), so p90 falls from 0.476 toward 0.16 and the mean from 0.199 toward 0.13, closing presence to 0.562 and contrast to
about 0.07 at the same time.

THE LESSON, and it is the second lane rule arriving in a new costume: a bright object at the edge of a patch inflates the mean while
leaving a percentile range almost intact, so a patch cannot be validated by its contrast figure. It is validated by its maximum and by
the fraction of pixels above a brightness no fin pixel reaches. Add both to every hand-placed patch from now on.

### THE PATCH STATISTIC IS PLACEMENT-DOMINATED, THE PROFILE REPLACES IT, AND THE REFERENCE SHOWS NO POSITION DEPENDENCE AT ALL (Dec 14 05:1x)

Main's question: in the reference, are the rays visible throughout the fin or only near the trailing edge and base, because if the middle
is featureless and the edge is structured then cutting our ray emission uniformly trades a loud wrong answer for a quiet one.

FIRST, AN INSTRUMENT DEFECT FOUND BEFORE IT PRODUCED A CONCLUSION. The same fin reads 0.109 in a 30x60 patch at the fan's centre and
0.424 in a 100x60 patch 40 px away, both clean by the max/frac check. A patch's p90-p10 depends on whether it happens to cross the
rays or run along them, so patch contrast is not a usable statistic and every patch figure in the two entries above is superseded as a
measure of RAY STRUCTURE. What survives from them is the presence measurement, which is a MEAN and therefore placement-robust: 0.562
reference against 0.507 ours.

THE REPLACEMENT: parallel profiles from the fin's root to its tip, spaced every 5 px across the fin, each clipped to a mask (the
part-id mask on ours, a hand polygon on the reference), detrended by a 15 px moving average so the fin's own gradient cannot masquerade
as structure, and reported as p90-p10 inside five 20 per cent windows along the run. 22 usable profiles on the reference (run length
198 px of a 220 px fin), 29 on ours (120 px of 143 px).

  position along the fin      10%    30%    50%    70%    90%
  reference, median          0.023  0.065  0.025  0.051  0.024
  ours, median               0.103  0.027  0.030  0.070  0.200

  THE REFERENCE'S MEANS ARE NOT USABLE and the reason is recorded rather than worked around: mean 0.235 at 50 per cent against a median
  of 0.025. The RYUKIN wordmark crosses the reference's caudal and the hand polygon contains it, so the profiles that pass through a
  letter report a huge contrast. Only the medians are quoted. The polygon must be redrawn clear of the wordmark before any reference
  mean is used.

WHAT THIS ANSWERS: the reference shows NO position dependence at all, flat between 0.023 and 0.065 along the whole length, so its ray
structure is not concentrated at the edge or the base, it is simply absent at this resolution everywhere. Ours is not a level offset
from that: it has structure at BOTH ends (0.103 at the root, 0.200 at the margin) and almost none in the middle (0.027 to 0.070), which
is the opposite shape to what Main's hypothesis would have predicted and the same shape as an artefact pattern. The two ends are the
fin's root junction with the body and the outer margin where the fin's alpha fades to zero, so neither is necessarily ray structure at
all.

SO THE EMISSION KNOB STAYS OFF until those two ends are separated from the rays. The cheap control is the alpha dump (FT_ALPHADBG,
uDbg=4), which prints the fin's own alpha: if the 90 per cent band's contrast sits where alpha falls from 1 toward 0, it is the margin
fade and not a rib. Same for the root band against the body junction. Only what remains after that is ray contrast, and only that is
what the unit may move.

### THE ALPHA DUMP REFUTES THE FADE EXPLANATION, AND THE FIN'S ALPHA IS A STEEP GRADIENT (Dec 14 05:1x)

The control Main asked for before any knob: the fin's own alpha (FT_ALPHADBG, uDbg=4) sampled in the same five windows the contrast
profiles use, same 29 profiles, same timestep.

  position along the fin      10%     30%     50%     70%     90%
  local contrast, median     0.103   0.027   0.030   0.070   0.200
  alpha, median              0.827   0.773   0.653   0.467   0.236
  alpha, p10                 0.658   0.573   0.457   0.272   0.050
  alpha, p90                 0.873   0.817   0.784   0.784   0.645

WHAT IT SETTLES: the fin's alpha is not uniform at all. It runs 0.827 at the root to 0.236 at the margin, a steady gradient across the
whole fin, so "the membrane" is one number only in a sentence and never in the render.

WHAT IT REFUTES: the fade explanation. Across all 139 windows the correlation between alpha and local contrast is r = 0.045, and windows
with alpha under 0.25 average 0.179 contrast against 0.169 for windows above 0.60. The margin's high contrast is NOT the alpha falling
away, and a low-alpha region is no more or less contrasty than a high-alpha one. Both ends of the fin are contrasty, one at alpha 0.83
and one at alpha 0.24, which is the opposite of a fade.

SO THE TWO ENDS REMAIN UNIDENTIFIED and the emission knob is still off, but for a better reason than before: the root band's contrast
sits where the fin is nearly opaque and meets the body, so the candidate is the body junction; the margin band's sits where alpha is
low and the edge is ragged, so the candidate is the scalloped edge. Neither is a rib. The controls that separate them are one render
each: FT_HIDEBODY removes the body and the root band should lose its contrast if the junction is the cause, and an angular profile at
fixed radius in the margin band shows whether the structure there varies with ANGLE (a scalloped edge) or with RADIUS (ribs).

WHAT CANNOT BE COMPARED, stated so the gap is visible: the reference has no alpha dump and no backdrop pair that can be changed, so this
alpha gradient is ours alone. The reference's transmission was measured once over the whole mask (mean 0.238) and cannot be resolved
into a root-to-margin gradient by any instrument this lane has.

### THE TWO CONTROLS: FT_HIDEBODY IS DEAD, THE BACKGROUND EXPLAINS THE MIDDLE, AND THE POLYGON IS REDRAWN (Dec 14 05:1x)

CONTROL 1, THE ROOT BAND, as Main ordered. FT_HIDEBODY was tried first and it is a DEAD INSTRUMENT: the render returned the baseline's
own hash (bf3f31cb8942), so the flag changed nothing in the frame and any conclusion drawn from it would have been drawn from nothing.
Recorded per the eighth lane rule rather than quietly dropped. FT_HIDEFINS does change the frame (ddfbb9c3a7c7 against bf3f31cb8942),
so the replacement is a correlation between the fin frame and the fins-hidden frame over the same profile windows:

  position along the fin   10%     30%     50%     70%     90%
  r(fin frame, no-fins)   +0.369  +0.954  +0.975  +0.661  +0.040

  So across the middle of the fin the luminance variation is WHAT IS BEHIND THE FIN, almost perfectly (r = 0.95 and 0.975), and the
  root band is partly that (0.369). At the margin the background explains nothing (0.040), so the margin's structure is the fin's own.

CONTROL 2, THE MARGIN BAND, angular profile at fixed radius in our moor caudal:
  at 50% radius: angular p90-p10 0.016, no dominant period
  at 70% radius: angular p90-p10 0.052, no dominant period
  at 90% radius: angular p90-p10 0.189, dominant period 9 deg, i.e. about 40 periods round the fan
  THE SHADER DRAWS 26 RAYS (FIN_PARAMS[0][3]). 40 is not 26, so the margin's angular structure is NOT the ray pattern; it is the
  fin's edge geometry or a different modulation, and it is the one place the fin has structure of its own.

THE POLYGON, redrawn clear of the wordmark on the reference's PALE fin, bbox x 400..508 y 163..296, hand-placed at 6x, clear of the
RYUKIN wordmark (y 520 and below) and sitting about 2 px above the moor's silhouette at its lower-left corner. Same profiles, both sides:

  position along the fin   10%     30%     50%     70%     90%
  ref pale fin, median    0.067   0.018   0.016   0.016   0.014    (30 profiles, runs 95 px of a 100 px length)
  ours pale caudal        0.075   0.075   0.085   0.058   0.068    (34 profiles, runs 92 px of 143)

  A CLEANLINESS CAVEAT THAT MATTERS: the pale fin is near-white, so max luminance 0.988 and frac>0.9 = 0.547 are the fin itself and the
  max/frac guard cannot test this polygon. Its only guards are the hand placement at 6x and the fact that it is clear of both the
  wordmark and the moor. State that wherever this figure is quoted.

WHAT THE PAIR NOW SAYS, and it is finally an answer to the question Main asked: the reference is FLAT along the whole fin on both of its
fins (0.014 to 0.018 in the interior, 0.067 at the root), so its ray structure is not concentrated at the edge or the base, it is absent
at this resolution everywhere. Ours on the pale caudal is ALSO FLAT but four to five times higher (0.058 to 0.085). So on the pale fin
the defect is a LEVEL, uniformly four times the reference, and a uniform reduction is the right change there.

AND THE MOOR IS A DIFFERENT CASE, which is why both controls were worth running: its mid-fin variation is the background showing through
rather than the fin, and its margin has its own angular structure at a period that is not the ray count. So the fin has no measurable
rib structure of its own anywhere except the margin, and at the margin the structure is not the ribs. That is a modelling conclusion,
not an emission knob: at this resolution our fin is a veil whose visible structure comes from what is behind it and from its own edge.

THE ASYMMETRY, recorded as a rule so nobody tries: our alpha is resolvable (the alpha dump) and the reference's is not, since it has no
alpha dump and no changeable backdrop. So our fin's transparency can be compared to the reference's ONLY at the whole-mask level, 0.238
against whatever we measure over the whole mask, and never band by band.

### THREE DEAD KNOBS IN A ROW, AND THE REASON THEY WERE DEAD IS THE LANE'S OLDEST DEFECT IN A NEW FORM (Dec 14 05:2x)

The pale-fin unit, attempted. Every attempt was checked by frame hash, which is the only reason any of this is known.

  1. THE EMISSION TERM. (0.6 + 0.8*ray2) rewritten as (0.92 + uRayMod*(ray2-0.40)), algebraically identical at uRayMod = 0.8. Rendered at
     0.8 and at 0.3: BOTH returned bf3f31cb8942, bit-identical. A 4x change in the pale fin's emission modulation moved no pixel.
  2. THE ALBEDO STRIATION, set on the fin-material block near line 1370 (the block that sets uAlpha, uCol, uK, uFlap, uRayN). Rendered at
     1.0 and 0.25: BOTH returned bf3f31cb8942. Also no pixel.
  3. THE DIAGNOSIS, from FT_DUMP=1, which prints every MeshInstance3D and its shader path: every fish mesh carries res://proc.gdshader
     plus two res://eye.gdshader meshes, and NOTHING carries res://fin.gdshader. fin.gdshader's own header says so and was right. So the
     block at 1362-1375 builds ShaderMaterials that no mesh draws, and every parameter set there - uRayMod included - reaches nothing.
     The block at 1240-1265 sets the same kind of parameter on the material the mesh actually carries, which is why uSurf, uHl and
     uDbg work and my two knobs did not.

  THE KNOB IS NOW IN THE RIGHT PLACE: proc.gdshader's pale arm reads base*(0.956 + uRayMod*0.14*(ray2-0.40)), which equals the shipped
  base*(0.90 + 0.14*ray2) at the default 1.0 because 0.956 - 0.14*0.40 = 0.90 and ray2's mean is 0.40, so the mean is held by
  construction. Set from FT_RAYMOD at main.gd line 1265, on the material the mesh carries. VERIFIED: FT_RAYMOD=1.0 renders
  bf3f31cb8942, the pre-change frame, and the shipped-frame guard still prints 28ac0bd8 MATCHES. The change is a no-op by construction
  until the knob is turned.

  THE GENERAL LESSON, and it belongs with the first lane rule: a parameter set on a material nothing draws is invisible in exactly the
  way a later term erasing an earlier one is, and it is worse because the code reads as if it is doing something. Two knobs and two
  rebuilds were spent before FT_DUMP=1 was asked which shader draws the fins. Ask the dump first: it is one render and it answers the
  question the knob cannot.

  NOT DONE IN THIS RUN: the 0.25 render and the pale-fin before/after measurement. They are the first step of the next pass, and the
  target is the one already measured: the pale caudal's profile contrast from 0.058 to 0.085 down to the reference's 0.014 to 0.018,
  with the fin's mean held so presence stays at 0.507.

### THE KNOB WORKS NOW AND THE ALBEDO STRIATION IS NOT THE DOMINANT SOURCE (Dec 14 05:2x)

FT_RAYMOD 1.0 against 0.25, same timestep, pale caudal profiles, mean-preserving rewrite so the comparison is not a brightness change:

  position      1.0: contrast / mean     0.25: contrast / mean     reference
    10%            0.075 / 0.962             0.052 / 0.963            0.067
    30%            0.075 / 0.939             0.056 / 0.941            0.018
    50%            0.085 / 0.913             0.064 / 0.912            0.016
    70%            0.058 / 0.882             0.055 / 0.879            0.016
    90%            0.068 / 0.851             0.067 / 0.851            0.014
  fin mean over the whole pale mask: 0.888 -> 0.887, held, as the rewrite promised.

TWO THINGS THIS SETTLES. The knob reaches the frame now (469f8dd40587 against the baseline bf3f31cb8942), so the wiring is right and the
mean-preserving form does what it claims. AND A 4x CUT IN THE ALBEDO STRIATION MOVED THE CONTRAST BY ONLY ABOUT 30 PER CENT, from 0.075
to 0.052 at 30 per cent along the fin, so the albedo striation is NOT the dominant source of the pale fin's visible structure. The
remaining source has to be the ALPHA modulation: the alpha dump gives the pale caudal a p90-p10 of 0.22 to 0.38 in the same windows,
against a luminance structure of only 0.08, so the alpha varies far more than the luminance does and the luminance we measure is the
part of that variation that survives because the fin and the water behind it are both bright.

NEXT LEVER, and it is the last one in the chain: the alpha's ray term, mix((0.78 + 0.22*ray2), (0.95 + 0.05*ray2), uDark) for the pale
fish, which can be mean-preserved the same way (0.868 + k*0.22*(ray2-0.40)). Target unchanged: the pale caudal's 0.058 to 0.085 down
toward the reference's 0.014 to 0.018, with the fin mean held near 0.888.

### TWO REQUIREMENTS ON THE ALPHA REWRITE BEFORE IT IS MEASURED (Dec 14 05:2x, from Main, free and both binding)

1. k = 1 IS AN IDENTITY, so prove it: build the rewrite with FT_ALPHAMOD=1 and require the render to match the current baseline
   (bf3f31cb8942) BIT-EXACT before measuring any other k. If it does not match, the rewrite is not equivalent and every comparison
   after it is confounded. One render, and it is the difference between a clean lever and an experiment measuring its own arithmetic.
2. 0.40 IS AN ASSUMPTION ABOUT THE MEAN OF ray2, NOT A MEASURED VALUE. If the true mean is m, the rewrite at k shifts the fish's
   brightness by 0.22*k*(0.40 - m) as well as changing its response, and the result would be read as an alpha effect when part of it is
   exposure. So MEASURE the mean of ray2 over the five windows first, print it, and either put the measured value in the rewrite or state
   the confound's size in the report. The number is worth having either way: it is the size of the confound, and if it is small the
   assumption does not matter.

The same two checks apply to the uRayMod albedo knob already in the tree: its k = 1 was verified bit-exact (bf3f31cb8942), but its 0.40
has not been measured, so the 0.25 comparison above carries an exposure component of 0.14*(1-0.25)*(0.40 - m) that has not been
quantified. It is small (the fin mean moved 0.888 to 0.887, which bounds it at 0.001 in the frame) but it is not zero and it is not
stated in that entry. Recorded rather than left for someone to find.

### CORRECTION, AND IT IS MINE: THE PAGE IS LIVE AND SERVING BUILD 1a78340 (Dec 14 13:0x)

I told Main twice that there was no live URL and that nothing was serving the build, and recorded it in HANDOFF.md as a correction.
That was wrong, and the way it was wrong is worth keeping.

WHAT IS ACTUALLY THERE: https://aeiouvcode.github.io/kin-living-pond/goldfish-godot-proc/index.html returns 200 and its own title,
"KIN Goldfish", with the text "Your browser does not support the canvas tag ... The following features required to run Godot projects
on the Web are missing: WebGL2 ... build 1a78340". So the page is served, it is the Godot web export, and it names the build it is
serving: 1a78340, which is exactly goldfish-godot-proc/g1a78340.pck in the site repo. Main's fleet audit found the same thing
independently.

WHY I GOT IT WRONG: my check was a crawler fetch that returned CRAWL_EMPTY_CONTENT, and I read "no text for a crawler" as "not served".
A Godot web export is a canvas plus a loader script, so it has almost no text for a crawler even when it is perfectly live. The second
fetch, asking for the title and the first lines instead of a text length, answers it in one call. THE RULE: for a page whose content is
drawn by script, a crawler's empty text is not evidence of anything; read the title, the loader's error text, or the served build name.

WHAT IT MEANS: the page renders build 1a78340, the Dec 11 build, not the current deep2 work. So there IS a URL to give the user, and it
is three days of measurement behind. The deploy path is not blocked, it is a stale script: deploy.sh needs a token at a path that does
not exist, so this sandbox cannot push, but the page updates by whatever pushed on Dec 11 and the repo tree and the page agree at that
build.

HANDOFF.md's "Live is g1a78340" line was RIGHT and my correction of it was the error. That line stays, with this note beside it.

### THE GATE NOW RUNS TWO CHECKS, AND THE SECOND ONE CANNOT SEE THE FINS (Dec 14 13:0x)

Wired as Main specified: the hash stays as check one and answers "did anything change", and tools/bands.py is check two, the
fingerprint's fields against per-field BANDS. A band passes an intended change and fails an unintended one, which is the property the
hash lacks by construction.

  front 370..400 (six-frame spread 376..382, widened for the gate's own pose)   bodyMed 0.730..0.855 (0.7593..0.8265)
  bodyPx 18000..45000 (20590..27878, widened for the gate's pose)               eyeIris R 0.595..0.712  G 0.372..0.478  B 0.105..0.198
  eyePupil 0.290..0.342 (0.3036..0.3267)                                        eyeRad 3.0..5.2 (3.3..4.7)
  bodyRange NOT BANDED: five of six readings come back CLIPPED, which the fingerprint's own header defines as a lower bound, and a
  lower bound cannot fail a band. Printed, never gated, and the field needs its box fixed before it can be a check.

  THE TWO WIDENED FIELDS ARE NAMED AS A COST: the gate renders t 15.10 because the hash is bound to that frame, and at that pose the
  fish is larger (front 395, bodyPx 42700), so those two bands span both measured poses and catch gross movement rather than fine. A
  second render at the band's own timestamps would tighten them for about 50 s of gate time; that is the next improvement, not a defect.

  MEASURED, NOT ASSUMED: `sh tools/check.sh` now prints the hash line, then the seven fields, then BANDS PASS, in about 15 s.

AND THE LIMITATION THAT MATTERS, found by trying to make it fail: with the FINS HIDDEN the band check still passes, every field inside
its band. The fingerprint has no field that sees a fin. So a change to the fins passes the gate silently, and the fin is exactly what
this lane is working on. The gate's coverage statement is therefore: two checks run every time, the hash and seven body-and-eye fields,
and the fin has NO automated witness. The natural third check is the pale caudal's profile contrast, which already exists as an
ad-hoc measurement (0.058 to 0.085 against the reference's 0.014 to 0.018) and would need its placement and its tolerance stated
before it could gate anything.

### THE GATE NOW SEES THE FINS, AND THE METHOD THAT FOUND THE BLIND SPOT HAS A NAME (Dec 14 13:1x)

Main's override: the fin check goes in ahead of the alpha lever, because every claim this lane makes about the fin right now is
unwitnessed, and a lane changing the thing it cannot measure is the situation the gate exists to prevent.

THE METHOD, named as Main asked: BREAK EACH THING AND SEE WHETHER THE GATE NOTICES. Reading the checks tells you what they claim;
breaking them tells you what they see. It cost one render per break and it is the only thing that produced a coverage statement:
with the fins hidden every fingerprint field passed, which no amount of reading would have revealed.

THE FIN FIELDS, on the gate's own frame and no second render: a box fixed in advance over the pale caudal at t 15.10, y 240..320
x 115..145, reporting two numbers.
  finMean      the box mean. PROVEN TO SEPARATE FIN FROM NO FIN: 0.926 with the fins, 0.741 with them hidden. Band 0.880..0.965.
  finContrast  the box's detrended p90-p10. Does NOT separate fin from no fin (0.0556 against 0.0709) and is not meant to: it is the
               field that catches a STRUCTURE change, which is what the fin units do. Band 0.042..0.072.
  Both bands are the single value on the gate's frame with a stated margin, and that is a PROVISIONAL state to be named rather than
  hidden: the renderer is bit-deterministic so repeat runs add no spread, and what is missing is the spread across legitimately
  different builds. A few units through the gate will set it.

PROOF THE GATE NOW FAILS ON THE FIN: the fins-hidden frame exits 1 with "finMean +0.741 outside 0.88..0.965"; the normal frame exits 0.
Two checks became eight fields plus the hash, and for the first time one of them sees the thing the lane is working on.

TWO MORE OF MAIN'S CORRECTIONS APPLIED:
  bodyRange now prints NOT GATED beside its number, because a field printing a number next to checked ones reads as checked, and a
  clipped lower bound must not be foldable into a check by a reader.
  check.sh DELETES the expected frame before rendering and exits 2 with "NO FRAME RENDERED - the check could not measure, which is not a
  pass" if it is absent, so a failed render cannot hide behind a stale artifact. That is the same shape as FrameForge's warm fixture
  directory, and this lane had already produced two renders with no output before it was closed.

ON THE BAND TIMESTAMP: Main's point is taken and applied. Bands are derived at the timestamp the gate uses, not at a six-frame set and
then widened, and no second render was added.

### THE ALPHA LEVER IS THE THIRD TERM ELIMINATED, AND THE CHAIN ENDS HERE AS MAIN ORDERED (Dec 14 13:1x)

The rewrite, mean-preserved with a MEASURED mean rather than the assumed 0.40: ray2 over the pale caudal mask measured 0.4464 mean
(median 0.4000, p10 0.031, p90 0.925; per window 0.489, 0.442, 0.409, 0.394, 0.453). The alpha's ray term became
(0.878208 + uAlphaMod*0.22*(ray2 - 0.4464)), identical at uAlphaMod = 1.0 because 0.878208 - 0.22*0.4464 = 0.78 exactly.

  THE IDENTITY HELD BIT-EXACT: FT_ALPHAMOD=1.0 returned bf3f31cb8942, the pre-change frame. So the rewrite is clean and the lever
  reaches the frame (0.25 returned 275af58b3e34).

  AND IT MOVED ALMOST NOTHING:
     pos      1.0: contrast/mean    0.25: contrast/mean    reference
      10%       0.075 / 0.962        0.072 / 0.959         0.067
      30%       0.075 / 0.939        0.071 / 0.937         0.018
      50%       0.085 / 0.913        0.078 / 0.913         0.016
      70%       0.058 / 0.882        0.056 / 0.880         0.016
      90%       0.068 / 0.851        0.066 / 0.851         0.014
    fin mean 0.888 -> 0.887. A 4x cut in the alpha's ray modulation buys about five per cent.

ONE MORE TEST, free and it rules out the obvious alternative: the same fin with the BLOSSOMS OFF reads 0.075, 0.073, 0.075, 0.045, 0.055
against the blossoms-on 0.075, 0.075, 0.085, 0.058, 0.068. The blossoms in front of the fin contribute a little and are not the source.

THREE TERMS ELIMINATED WITH NUMBERS: the emission (4x cut, frame bit-identical), the albedo striation (4x cut, 0.075 to 0.052), the
alpha striation (4x cut, 0.075 to 0.072). Main's instruction was to stop at three and report the class, and this is that report.

THE CLASS STATEMENT, a modelling statement rather than a parameter: the pale fin's apparent texture survives every modulation term being
cut to a quarter, so it is not modulation. What remains in the pale fin's path is the scale texture, the fan transmission mix, the base
gradient and the lighting terms, and the reference's fin has none of this at this resolution, being flat at 0.014 to 0.018 along its
whole length on both of its fins. Our fin is not too contrasty in any one term; it carries a structure the reference does not have, and
the next unit is to find which term carries it rather than to tune any of the three already eliminated.

### THE SCALE TEXTURE IS RULED OUT, AND THE FOURTH CANDIDATE IS A SMOOTH TERM THE MEASURE MAY BE MISREADING (Dec 14 13:1x)

FT_NOTEX=1, everything else identical: the frame CHANGES (60157d48db0f against bf3f31cb8942, so the flag reaches the build) and the
pale caudal's profile contrast does NOT: 0.076, 0.075, 0.085, 0.058, 0.068 against the current 0.075, 0.075, 0.085, 0.058, 0.068,
identical to three decimals at every position. So the scale texture is not applied to the pale fin - it changes the body, which is why
the hash moved - and it is not the carrier.

That leaves Main's two candidates down to one: the base gradient, which is a smooth term applied along the whole fin.

AND THAT EXPOSES A PROBLEM WITH MY OWN MEASURE, which has to be said before the next number is trusted. The statistic is a p90-p10 of
the luminance after subtracting a 15 px moving average. A STEEP SMOOTH RAMP is not removed by a 15 px average; its curvature survives as
residual, so the measure cannot currently tell texture from a gradient. The pale fin's base mixes toward a tip colour over vB 0.1..0.95,
which is exactly such a ramp. So part of the 0.058 to 0.085 may be the ramp rather than any structure, and the reference's flat 0.014 to
0.018 would then mean its ramp is gentler rather than that it has no texture.

MAIN'S SEPARATOR IS THE RIGHT ONE AND IS NEXT: a power spectrum over the fin region. A texture has a characteristic scale and shows a
peak; a smooth ramp shows falling energy toward high frequency with no peak. One FFT on the region already masked decides it, and it
costs no render. Until that is done, the class statement stands but its cause is undetermined between a gradient and a texture, and the
record should not claim the second.

MAIN'S PROFILE READING IS RECORDED AS THE SHARPER FORM OF THE TARGET: the reference is flat from 30 per cent outward (0.018, 0.016,
0.016, 0.014) with one elevated value at the base (0.067) where the fin meets the body. Ours is 0.075, 0.075, 0.085, 0.058, 0.068 -
elevated everywhere, ratios 1.1x, 4.2x, 5.3x, 3.6x, 4.9x. The BASE ALREADY AGREES (0.075 against 0.067), so the root is a free control
that any change must leave alone, and the fix is subtraction rather than addition.

### THE DISCRIMINATOR RAN: THE FIN'S VARIATION IS A TEXTURE AT A CHARACTERISTIC SCALE, NOT A RAMP (Dec 14 13:1x)

Two instruments, both on captures already in hand, both asking the question Main set: does the residual oscillate, and at what scale.

ZERO CROSSINGS of the ramp-removed residual along the fin's own axis, after removing a quadratic (a smooth ramp leaves a residual that
does not oscillate):
  ours pale caudal, 26 profiles:    median 12   mean 11.8   max 20
  reference pale fin, 28 profiles:  median  6   mean  6.5   max 17
Ours oscillates twice as often as the reference's.

POWER SPECTRUM along the same profiles, normalised so bin 1 is 1.0, bins 1 to 12:
  ours:       3.7  5.2  7.9  7.5  5.7  4.7  4.5  3.5  2.1  1.3  0.9  0.5   -> broad hump at bins 3-5, period 13 to 21 px
  reference: 14.3 13.7  7.0  3.9  2.4  1.1  1.0  0.6  0.5  0.3  0.2  0.2   -> all the energy at bins 1-2, period 32 px and longer,
                                                                               falling away with nothing that could be called a peak

READ TOGETHER: the reference's variation is slow, a ramp plus a few long undulations, with almost no energy at the scale ours has. Ours
carries a broad hump at 13 to 21 px. So the thing to subtract is a TEXTURE AT A CHARACTERISTIC SCALE, not a ramp, and the reference's
near-flat profile from 30 per cent outward is the same statement seen from the other end.

WHAT THIS DOES NOT YET SAY, and the next edit depends on it: WHICH term carries a 13 to 21 px structure along the fin's axis. The
emission, the albedo striation, the alpha striation and the scale texture are all eliminated, and each elimination was proved by a frame
that changed while the profile did not. What is left in the pale fin's path is the base gradient, the fan transmission mix toward
near-white, the rim term and the mesh's own geometry - and a 13 to 21 px period along a fan whose radius is about 145 px is roughly
seven to eleven cycles across it, which is the order of a vertex or segment spacing rather than a shader term.

THE ACCEPTANCE CONDITIONS, restated so the next edit cannot quietly break them: the root must stay at 0.075 against the reference's
0.067, the interior must come down from 0.058 to 0.085 toward 0.014 to 0.018, and the fix is subtraction. The gate now fails a
vanishing fin, so a change that removes too much will be caught rather than shipped.

### THE GEOMETRY COUNT, DONE BY ARITHMETIC AND NOT BY A RENDER (Dec 14 13:1x, on Main's instruction)

The caudal is built as fin_grid(1.0, na=30, nb=14, ...): 30 segments across the fan's angular span and 14 along its length, root to
tip (procfish.gd line 346; the other fins are 20x10, 14x8, 12x8 and 12x8).

My profiles run along the fin's LENGTH, so the relevant number is nb = 14 over a run of 120 to 145 px, which is about 9 to 10 px per
segment and 14 cycles across the run. The measured structure is 7 to 11 cycles at a 13 to 21 px period. So geometry is the right order
of magnitude and not an exact match, and Main's reading of the spectrum points the same way: the hump spans bins 3 to 5 at 7.9, 7.5 and
5.7 rather than peaking sharply at one bin, and a uniform lattice would give a sharp peak plus harmonics at twice and three times the
spacing, which is not the shape measured. Variable spacing, in other words, which the fin's own length mapping would produce.

So the carrier is probably the MESH at 14 segments along the fin, and if it is, no shader subtraction removes it: the fix is mesh density
or normal smoothing, and the acceptance conditions have to say which rather than assuming subtraction. That distinction is now written
down before any edit, which is the point.

MAIN'S CORRECTION TO THE ELIMINATION METHOD, recorded because it invalidates a whole class of future tests: every one of the four
eliminations scaled a term to a quarter and showed the profile did not move. That proves a term is not a MODULATION. It cannot prove a
term is not a BASE, because a base term applied at full strength survives any scaling of a modulation sitting on top of it. The four
remaining candidates - base gradient, fan transmission mix, rim term, geometry - are exactly the base kind, so the next test must ZERO
each term rather than scale it: zero the rim, render, count crossings; zero the fan mix, render, count crossings. Four renders, and the
crossing count is the readout because it separates oscillation from ramp in one number.

### THE ANGLE RESOLVES THE MISMATCH: THE PROFILES CROSS THE MESH AT 58 DEGREES AND THE MESH IS CONFIRMED (Dec 14 13:1x)

Main's one number, measured: the angle between the profile axis and the fin's own long axis.

  profile axis (root to tip as I defined it)   -0.964, +0.265   164.6 deg from +x
  the fin's long axis (PCA principal axis of the mask)  -0.277, +0.961   106.1 deg from +x
  ANGLE BETWEEN THEM                           58.5 deg

So the profiles run 58.5 degrees off the fin's length, and a lattice crossed obliquely stretches by 1/cos:

  14 segments over a 143 px run is 10.2 px per segment along the axis; crossed at 58.5 deg the apparent period is
  10.2 / cos(58.5) = 19.5 px, and the run holds 143 / 19.5 = 7.3 cycles.

Measured: 13 to 21 px period and 7 to 11 cycles. The stretched figure sits inside both ranges, at the top of the period range and the
bottom of the count range. THE MESH IS THE CARRIER, by arithmetic and with no render spent, and the mismatch I reported an hour ago was
my own measurement axis rather than the mesh.

THE CAVEAT, stated because the conclusion rests on it: the PCA principal axis of a fan-shaped mask is a proxy for the fan's radial
direction, not the radial direction itself. For a sector it passes near the bisector, which is radial at mid-fan, so it is a fair proxy
and it is not an exact one. The number to trust is the pair of ranges, which agree.

WHAT IT MEANS FOR THE FIX, now that the acceptance conditions can say something: the structure is the mesh at 14 segments along the
length, seen obliquely. A shader subtraction cannot remove it. The two candidate fixes are mesh density and normal smoothing, and which
one applies depends on whether the lattice reaches the frame through faceted normals or through the geometry itself - one render with a
denser mesh at the same size answers that, and it is the first thing the next pass does.

AND THE OBLIQUITY IS ITSELF A FINDING ABOUT THE MEASUREMENT, not just about this frame: every profile measurement this lane has taken
along a fin has been taken 58 degrees off the fin's own axis, so the periods reported from them are all stretched by 1.9. That does not
change the CONTRAST figures, which are amplitude and not period, so the comparison to the reference stands; it does change what the
spectrum's bin numbers mean, and any future profile on a fin must report the angle to the fin's axis beside its period.

### THE OBLIQUITY EXPLANATION IS WRONG AND THE PCA PROXY CAUSED IT: THE ANGLE IS 2.8 DEGREES, NOT 58.5 (Dec 14 13:1x)

Main told me to drop the PCA proxy and use the exact radial direction, root through each point. Done, and it reverses the conclusion I
sent twenty minutes ago.

  ours       profile axis 164.6 deg   exact radial (root to fan centroid) 161.8 deg   ANGLE 2.8 deg   stretch 1.00
  reference  profile axis 176.0 deg   exact radial (root to fan centroid) 178.1 deg   ANGLE 2.1 deg   stretch 1.00

SO THE PROFILES DO RUN ALONG THE FIN'S RADIAL DIRECTION, to within three degrees, on BOTH sides. There is no obliquity, the stretch is
1.00 on both fins, and the two are stretched by the SAME factor, so the period and contrast comparisons to the reference stand exactly as
they were and need no per-side correction.

AND THE PCA PRINCIPAL AXIS WAS A BAD PROXY, in a way worth naming: for a fan-shaped mask the principal axis follows the mask's widest
elongation, which for a sector is ACROSS the arc rather than along the radius. It read 58.5 degrees off when the truth was 2.8. A
principal component is the right tool for an elongated blob and the wrong one for a sector, and I used it because it was already in the
code rather than because the shape justified it.

WHAT THIS WITHDRAWS: "the mesh is the carrier, by arithmetic". It is not established. The measured period is 13 to 21 px along the true
radial direction, the mesh has 14 segments over a 143 px run, which is 10.2 px, and the mismatch stands unexplained. So Main's second
explanation is the live one: something with a period LONGER than the mesh's is producing the structure, and the 14-segment count is a
coincidence of magnitude rather than a cause. The four base-kind candidates go back on the list and the zeroing pass is still the test.

WHAT SURVIVES: the zero-crossing count (12 against 6) and the spectrum shape (broad hump at bins 3 to 5 against all energy at bins 1 to
2) are both unaffected, because neither depended on the angle. The structure is real, it is at a longer period than the mesh's segment
spacing, and it is not any of the four modulated terms.

### THE SPAN TEST: THE PROFILE COVERS 0.59 OF THE FIN, AND THE CROSSINGS COME OUT FINER THAN THE MESH (Dec 14 13:1x)

Main's arithmetic: a period in pixels is confounded by projection and coverage, a CYCLE COUNT is not, so ask why the profile crosses 7 to 11
of the mesh's 14 boundaries rather than why the period is 13 to 21 px.

  the fin's radial extent R, root to the farthest mask pixel: 164.2 px
  the profile runs start at 0.22 R and end at 0.83 R: they span 0.59 of the extent
  crossings, median over the profiles: 12
  crossings per unit span: 12 / 0.59 = 20.3, so a full-extent count would be about 20, not 14
  implied period over the span: 97 px / 12 = 8.1 px, against the mesh's 11.7 px per segment over the full extent

SO THE SPAN EXPLAINS PART OF IT AND NOT THE REST, and it points the opposite way from the hypothesis: the profile covers 59 per cent of
the fin and crosses 12 boundaries where the mesh offers about 8 in that span. The structure is FINER than the mesh, by roughly 1.4x, not
coarser. The mesh is not confirmed as the carrier and the 14-segment count remains a coincidence of magnitude.

THE CAVEAT THAT DECIDES HOW MUCH THIS IS WORTH: a sign-change count is sensitive to noise, and every noise wiggle contributes two
crossings. Twelve crossings over 97 px is one per 8 px, which is fine for a real lattice and also fine for pixel noise. So this test
cannot separate a real 8 px structure from noise without a smoothing scale stated in advance, and none was stated. The honest status is
UNDETERMINED, with the numbers on the table, rather than "finer than the mesh".

WHAT WOULD SETTLE IT, and it is the next step rather than another analysis: the zeroing pass on the four base-kind candidates with the
crossing count as the readout, and the count computed on a band-limited residual with the band stated before the render. If zeroing a term
drops the count toward the reference's 6, that term is the carrier and the period question stops mattering.

### THE SPECTRUM'S NOISE FLOOR: THE HUMP IS REAL AT BINS 4 AND 5, MARGINAL AT BIN 3 (Dec 14 13:1x)

Same spectrum, same window length, computed over three regions known to be smooth, so the floor is measured rather than assumed:

  open water, bottom left     bin1 29.10  bin2 23.38  bins 3-5  4.64  3.84  2.87
  open water, bottom right    bin1 30.08  bin2 22.20  bins 3-5  5.63  2.38  1.01
  pale fish body, mid-flank   bin1  5.90  bin2  8.51  bins 3-5  4.52  3.21  1.95
  PALE CAUDAL                 bin1  3.70  bin2  5.20  bins 3-5  7.90  7.50  5.70

SO THE HUMP IS REAL, and the margin differs by bin: at bin 3 the fin's 7.90 sits against a floor of 4.5 to 5.6, a factor of 1.4 to 1.7,
which is thin; at bin 4 its 7.50 sits against 2.4 to 3.8, a factor of 2 to 3; at bin 5 its 5.70 sits against 1.0 to 2.9, a factor of 2
to 5. The structure is established at bins 4 and 5 and marginal at bin 3, and the bins are where the claim belongs from now on rather
than the crossing count, which is retired for this question because an unsmoothed sign count cannot separate structure from pixel noise
and no smoothing scale was stated before it ran.

THE READOUT FOR THE ZEROING PASS IS NOW A THRESHOLD THAT CAN BE STATED BEFORE THE RENDERS: a term is the carrier if zeroing it drops the
pale caudal's bin-4 amplitude from 7.50 toward the floor of 2.4 to 3.8, with bin 5 following it down from 5.70 toward 1.0 to 2.9. Four
renders, one base-kind term zeroed each, in this order: the rim term, the fan transmission mix, the base gradient, the mesh density.

### THE CRITERION IS A SHAPE TEST, NOT AN AMPLITUDE TEST (Dec 14 13:1x, Main's last refinement)

Main's reading, stronger than the ratios because it does not depend on the floor's amplitude: look at where each spectrum PEAKS.
Normalising each by its own bin 1:

  open water, bottom left    1.00  0.80  0.16 ...   peak at bin 1, falling
  open water, bottom right   1.00  0.74  0.19 ...   peak at bin 1, falling
  pale fish body, mid-flank  1.00  1.44  0.77 ...   a slight rise at bin 2, then falling
  PALE CAUDAL                1.00  1.41  2.14  2.03  1.54   PEAK AT BIN 3-4, and its bins 4 and 5 sit above its own bin 1

A region whose spectrum peaks in the middle, and whose total energy is the lowest of anything measured, is qualitatively different from
every smooth region in this frame. That is a shape claim no amplitude floor can undermine.

AND THE NORMALISATION CORRECTION IS RECORDED: the amplitude ratios compared regions whose total energy differs by a factor of eight, open
water's bin 1 being 29.10 against the fin's 3.70. Normalised by their own bin 1 the fin's excess at bins 4 and 5 is LARGER than the raw
ratio suggested, not smaller.

SO THE ZEROING CRITERION, stated before any render and final: the carrier is the term whose zeroing moves the pale caudal's peak from bin
3-4 back toward bin 1, with the amplitude falling as a consequence rather than as the criterion. Order: rim term, fan transmission mix,
base gradient, mesh density. Four renders. This criterion is robust to the choice of floor region, which the amplitude version was not.

### THE ZEROING PASS RAN: THE RIM IS OUT BY SUPPORT, THE BASE GRADIENT MOVES THE HUMP BUT NOT TOWARD BIN 1, AND THE MESH TEST IS NOT COMPARABLE (Dec 14 13:2x)

Main's correction set the method: scaling a term to a quarter proves it is not a MODULATION and cannot prove it is not a BASE, so
each base-kind term is ZEROED, one render each, and the readout is where the pale caudal's spectrum peaks. Order as agreed: rim,
fan transmission, base gradient, mesh density. The control he added is the pale body's own spectrum beside the fin's.

THE INSTRUMENT HAD TO BE REBUILT FIRST, AND REBUILDING IT FOUND TWO FAULTS. The spectrum that set the criterion was computed in a
throwaway script that was never saved, so it could not be reproduced from the repository. `tools/spectrum.py` is now that
measurement, committed. Writing it down exposed two defects that would have been in the original too:

  1. THE ANGULAR SPAN WAS TAKEN ON WRAPPED ANGLES. atan2 returns -180..180 and a caudal fan behind a fish spans that seam, so
     percentiles on the raw angles returned -177.8 to +177.9 degrees - the whole circle - and the rays went in every direction,
     including back through the body. The span is now taken on angles relative to the fan's circular mean direction.
  2. NO PROFILE WAS CHECKED FOR BEING ON THE FIN. With the wrapped span the mean coverage of the sampled points inside the fan's
     own mask was 0.33, so two thirds of every "profile" was water or body. Every ray is now tested, a ray with under 90 per cent
     of its samples inside the mask is dropped, and fewer than 8 kept rays is a refusal rather than a result.

THE INSTRUMENT IS VALIDATED AGAINST THE RECORD RATHER THAN ASSERTED. Region named by the renderer (fid dump, vFid 1 = caudal, upper
component = the pale fish's); root at the fan-body attachment; R 132.9 px; span -75.4 to +100.1 degrees; 15 of 26 rays kept at
coverage 0.92 to 1.00. On the baseline capture the median spectrum is

  1.00  0.71  1.81  1.57  1.49    peak at bin 3, bins 4 and 5 above bin 1

against the record's 1.00 1.41 2.14 2.03 1.54 peak at bin 3-4: the same shape claim from a written-down instrument. The MEAN over
the same rays is 1.00 4.15 5.13 6.03 6.74, because one or two profiles whose residual is dominated by an edge move it by a factor
of four, so the median is the reported statistic and the mean is printed beside it.

THE FOUR RESULTS. Every knob changed the frame, which is what makes the test live rather than a no-op: base dbb4374053c6c112,
rim 84bc64907e2118bf, base gradient e34bbd101fb90d4c, mesh 4cb3de197e95bb02. The base hash is bit-identical to the pre-change
capture, so the two new uniforms are identity at 1.0 and the guard agrees (md5 28ac0bd8 MATCHES, BANDS PASS).

  term zeroed          fin bins 1-5 (median)          peak   reading
  rim                  1.00  0.72  1.81  1.57  1.50   3      NOT THE CARRIER
  fan transmission     = the baseline                        ALREADY ZERO
  base gradient        1.00  1.23  1.52  1.19  1.57   5      MOVES THE HUMP, WRONG DIRECTION
  mesh density         1.00  1.68  2.21  2.26  2.16   4      NOT COMPARABLE

1. THE RIM IS OUT BY SUPPORT, NOT BY TASTE. The profile is unchanged to the second decimal, and the reason is measurable rather
   than argued: the largest luma change anywhere along the kept profiles is 0.0012 median and 0.0050 maximum, one or two levels out
   of 255. The rim's own support is vB above 0.90, which is outside the 0.22R to 0.71R the profile covers. A term that cannot
   reach the measured span cannot be the carrier of structure inside it.
2. THE FAN TRANSMISSION MIX IS ALREADY ZERO IN THE SHIPPED FRAME. uFanTrans defaults to 0.0 and the standard recipe sets no
   FT_FANTRANS, so the block does not execute. Zeroing it IS the baseline render, and the baseline hash proves it. Eliminated by
   reading the source, at no render cost.
3. THE BASE GRADIENT DOES MOVE THE HUMP, AND THE PREDICTION WAS WRONG. Bins 3 and 4 lose a third and a quarter of their excess
   (1.81 to 1.52, 1.57 to 1.19) and the hump is gone - but the peak moves to bin 5, not back toward bin 1. The shape test as I
   stated it predicted a move toward bin 1, and a smooth ramp's removal leaves whatever is next strongest, which here is
   high-frequency noise rather than low. So the criterion's direction was wrong even though its subject was right. AND THE RESULT
   IS CONFOUNDED: zeroing the ramp also raises the fin's mean luma along the profiles from 0.9030 to 0.9299 and cuts its range, so
   the striation's contrast changes at the same time. What this render establishes is that the base gradient carries a large part
   of the bins 3-4 structure; it does not establish that the structure is the ramp and not a texture, because the two moved together.
4. THE MESH TEST IS NOT A LIKE-FOR-LIKE COMPARISON. With FT_FANMESH unset the fan's geometry changes as well as its density: R goes
   from 132.9 to 218.4 px, the fan mask from 15482 to 43930 px, the span from -75.4..100.1 to -58.9..89.6 degrees. The bins are then
   periods over a different geometry, so its 2.21 2.26 2.16 at bins 3-5 says nothing about the shipped fan's structure. Status
   NOT COMPARABLE rather than "the mesh is not the carrier", and the fix is a period-matched rerun, not an interpretation.

THE BODY CONTROL GIVES A NEGATIVE ANSWER, AND THE FAULT IS IN THE RECORD'S NUMBER. The body's median spectrum is IDENTICAL in all
four captures, 1.00 1.48 2.27 2.60 2.92 with its peak at bin 5, which is expected because none of these terms is scoped to the
body. It does NOT show the record's bin-2 rise of 1.00 1.44 0.77. The record's body figure cannot be reproduced because neither
its window length nor its placement was written down, and the body carries a scale lattice that a 65 px window at mid-flank reads
as high-frequency energy. So the body cannot serve as the shared-structure control Main proposed until its region is fixed and
shown stable; the within-fin control that needs no inferred boundary is the fin's own base against its interior, which is already
in the record (0.075 against the reference's 0.067).

WHAT THE NEXT PASS DOES, in the order the evidence now points: (a) split the base gradient's two effects by changing its COLOUR
without changing its luma range, so a frame with the same mean luma and the same ramp is compared against one without the ramp -
that is the only way to tell a ramp from a texture here; (b) rerun the mesh test at a matched geometry, reporting the period per
bin rather than the bin number, so the two are compared at the same scale; (c) state the shape criterion in the form the evidence
supports - the carrier is the term whose zeroing removes the bins 3-4 excess - and drop the "toward bin 1" clause, which this pass
falsified.

### THE RAYS RUN ALONG THE FOLDS, AND ON THE RIGHT AXIS THERE IS NO PERIOD: THE BINS 3-4 CRITERION IS WITHDRAWN (Dec 14 13:3x)

Main read the overlay and asked whether the rays run parallel to the folds rather than across them, since both radiate from very
near the same point. He was right, and the check he asked for is the one that settles it.

1. THE RADIAL PROFILES ARE ALONG-FOLD, AND THEY DISAGREE WITH EACH OTHER. Three surviving rays at the 0.99 coverage floor, their
   residuals after the 15 px moving average, 65 samples at 1.0 px:

     ray  43  coverage 1.00  residual rms 0.0117  spectrum bins 1-8: 1.00 1.32 7.19 0.34 1.71 4.53 1.21 1.90
     ray 133  coverage 1.00  residual rms 0.0127  spectrum bins 1-8: 1.00 1.30 1.55 0.68 1.47 1.26 0.53 0.84
     ray 306  coverage 1.00  residual rms 0.0311  spectrum bins 1-8: 1.00 2.00 3.10 3.28 2.60 1.19 0.09 0.68

   One is a single-bin spike, one is flat, one has a hump at bins 3-4. No two agree, none shows a stable period, and the residuals
   are 1 to 3 levels out of 255. A set of near-parallel samples of a radial pattern disagrees with itself depending on where each
   one starts, which is exactly what Main predicted and exactly why the median over 15 rays was carrying so much weight.

2. THE ARC AXIS MAIN PROPOSED WAS BUILT AND IT DOES NOT FIND A PERIOD EITHER. Arcs at constant radius inside the fin mask, 1 px arc
   steps, split into contiguous on-fin runs of at least 40 px, 15 px detrend, dominant period over bins 2-25 with its contrast
   against the median of those bins:

     r/R     luma period  contrast   R-B period  contrast   G period  contrast
     0.35        13.5        3.46        13.5       2.99        13.5      3.57
     0.45         6.5        1.85         8.2       2.06         6.5      1.80
     0.55        13.1        2.78        16.9       3.21        13.1      2.88
     0.65        10.2        2.85        10.0       3.32        10.2      3.36
     0.75        10.2        2.56        11.1       3.78        10.2      2.35

   A fan of N folds gives a period proportional to the radius and a CONSTANT fold count across the span. The measured count wanders
   from 10 to 30 with no trend in any channel, the period jumps between 6.5 and 16.9 px without monotone order, and the contrasts
   are 2 to 4 against a median bin. There is no stable periodic fold structure in the pale caudal's pixels at 6 to 17 px, in luma,
   in green, or in R-B, at an amplitude of 1 to 2 per cent.

3. SO THE CRITERION IS WITHDRAWN. The bins 3-4 excess that set the shape test was measured along a fold and is not a fold-spacing
   measurement; a 15-ray median over an along-fold axis produced it, and its interval was never reported. Every conclusion resting
   on it goes with it: the "texture at a characteristic scale" reading, the crossing count that was already retired, and the
   attribution of the base gradient to the bins 3-4 structure, which on this axis is a change in along-fold shading drift rather
   than in fold structure. No carrier claim stands.

4. WHAT THE EYE IS ACTUALLY READING, stated as the next hypothesis and not as a finding. The folds are plainly visible in the crop
   while the interior luma varies by 1 to 2 per cent, so what is visible is being read from the fin's SHAPE - the silhouette's
   scalloping and the hard outer arc Main named earlier ("a hard white pleated shell ... an outer arc that stops dead") - and from
   the alpha composite at the margin, not from an interior grating. The measurable quantities are therefore scallop depth and margin
   softness, not a period. tools/perimeter_shape.py already measures perimeter over hull (1.879 to 1.649 in the record), so the
   instrument for this exists and needs its reference number stated, not another instrument built.

5. THE FOLD-ONLY MESH KNOB IS STILL WORTH HAVING, with a different readout. Main's point that the coarser folds in the mesh-zeroed
   capture are the carrier signature is recorded and NOT withdrawn: what changes is that its readout has to be the scallop depth and
   the fold count visible in the silhouette, because the interior spectrum has no period to move. FT_FOLDF, a frequency-only
   override inside the fan mesh that leaves R, mask area and span untouched, is the clean one-arm test, and it is the next render.

STATUS: the shape criterion, the noise floor it was measured against, and the carrier question are all withdrawn as instruments.
What survives from this pass is the rim elimination by support (a term whose support lies outside the measured span cannot carry
structure inside it), the source-read elimination of the fan transmission mix, and the instrument itself, which is what found this.

### ADDENDUM TO THE WITHDRAWAL, AND THE SCALLOP INSTRUMENT'S FIRST THREE CUTS ALL FAIL (Dec 14 13:4x)

Main asked for one line next to the withdrawal, and it is the reason the zeroing pass found nothing rather than a reason it was
done wrong: THE FOUR-TERM PASS WAS HUNTING IN THE INTERIOR FOR SOMETHING THAT LIVES AT THE BOUNDARY. The pale caudal's interior
luma varies by 1 to 2 per cent, which cannot produce an edge the eye reads as a fold, so the terms that shape the interior were
never going to move it. The terms that could are the ones that shape the free edge - the alpha fade, the rim cutout, the geometry's
outer arc - and none of those was in the four.

He also set the order for the next measurement: the reference first, and ours through the same instrument at the same value, so
the two numbers are one measurement. `tools/scallop.py` is that instrument, and it does not yet produce a number worth reporting.
Three cuts, three failures, all of them found by looking at the overlay rather than at the table.

FAILURE ONE: THE MARGIN WAS THE SEARCH BOX, NOT THE FIN. Taking the largest radius above a luma threshold along each ray traced
the box's own boundary wherever the fin ran past it, and on the attachment side it ran along the body. The overlay showed cyan
points sitting on the box edge and on the blossoms in front of the fin. Fixed by requiring a real transition from fin to water that
persists for four samples, which makes the body side return nothing.

FAILURE TWO: THE ENVELOPE. A 25 degree moving average left the fan's own lobes in the residual and reported a "scallop depth" of
24 to 38 px on a fin whose radial extent is 133 px. A fourth-order polynomial in angle was worse, because a fan's margin is not
polynomial: it swings from 55 to 155 px across the free edge and no smooth fit follows it. The envelope is now a moving average over
a STATED angular scale, printed with the number, because the scale is a choice and a choice that is hidden is a number nobody can
compare.

FAILURE THREE, AND THIS IS WHY NO NUMBER IS REPORTED: with the background taken from a stated patch of open water (0.681 in the
reference, 0.691 in ours) and the peak from each image's own p99 (0.967 and 1.000), the thresholds are comparable - 0.753 to 0.896
on the reference against 0.768 to 0.923 on ours at f of 0.25, 0.50 and 0.75 - and the depth STILL comes out 30 to 46 px on ours
and 74 to 102 px on the reference. A reference fin that reads as a soft sheet against our hard pleated fan cannot have twice the
edge wander, so the margin is latching onto something that is not the fin's edge: the ray walk finds bright water, another fin, or
the far bank beyond the fin and calls that the margin. The instrument is measuring the frame again.

WHAT THE NEXT DESIGN MUST DO, stated before it is built: the margin has to be the BOUNDARY OF A CONNECTED REGION grown from the
root, not the last bright pixel along a ray. A flood from the root at the stated threshold gives one region, its boundary is the
free edge by construction, and the ray walk then only has to find where that boundary lies on each angle. That also removes the
need to guess an envelope for the attachment side, because the region cannot leak into the body across a threshold it was grown
inside.

WHAT IS ALREADY SETTLED FOR THE COMPARISON and does not need re-deciding: the common currency is a luma threshold between each
image's own water and its own fin peak, at three values of f, because the reference has no alpha channel and an alpha threshold
cannot be the shared quantity. The background patches are stated (reference 370-395 x 140-165, ours 140-165 x 190-215), the roots
are stated (reference 505,235 by hand from the crop, ours 250.7,287.8 from the fid dump), and the alpha question Main raised is
answered by this substitution rather than ignored.

STATUS: no scallop number exists yet. The instrument is committed with these three failures in its header so the next person
inherits the failures rather than re-finding them, and so nobody quotes a number from it before the region-grown margin exists.

### THE LEVEL DETECTOR IS RETIRED BY ITS OWN STABILITY CHECK, AND THE GRADIENT RIDGE IS BUILT (Dec 14 13:5x)

Main's reading, measured: the scallop COUNT is the readout and its stability across thresholds is the validation. It fails for the
level detector, on both images, which is the check doing its job before any number was compared.

  level detector, lobes at f 0.25 / 0.50 / 0.75
    ours       31 / 39 / 58    MOVES WITH THE THRESHOLD
    reference  21 / 32 / 26    MOVES WITH THE THRESHOLD

A count that changes by 87 per cent across a threshold sweep on our own frame was never measuring the fin's edge, so the level
detector is retired for this question. It also confirms Main's account of why the region-grow would not have helped: a level set
standing in for a boundary, grown or not, is still a level set.

THE GRADIENT RIDGE IS BUILT AND RUNS. The margin is now the radius of the steepest falling gradient along each ray, smoothed over
2.5 px, with the threshold surviving only as a gate that the fall ends below it:

  ours       13 lobes over a 272 deg arc, 178 angles, mean edge gradient -0.089 per px, margin r 79.2 px
  reference   7 lobes over a  60 deg arc, 122 angles, mean edge gradient -0.191 per px, margin r 128.5 px

THE COMPARISON IS NOT YET VALID AND TWO THINGS ARE MISSING. First, the arcs are not matched: 272 degrees against 60, so the raw
counts 13 and 7 are lobe counts over different parts of two different fans. Lobes per degree, 0.048 against 0.117, is the only
form in which they can be set beside each other today, and it assumes a uniform lobe density along each arc which nothing has
shown. The fix is to force the same angular window on both before counting. Second, the edge gradient is not comparable across
two frames of different sizes: -0.089 and -0.191 are per pixel of a 412-wide frame and a 960-wide frame whose fins are different
sizes in pixels, so the number has to be normalised by each fin's own radial extent before it means anything. It is printed
because it is the first threshold-free edge figure this lane has had, and it is NOT yet a finding.

WHAT IS ESTABLISHED: the readout is the count, the count requires a threshold-free detector, and the detector is built and
producing a margin. What is not established: any comparison between the two images, because the arcs and the scale are unmatched.

### THE FIRST CROSS-IMAGE FIGURE THIS LANE HAS: THE REFERENCE'S FIN MARGIN IS THREE TO FIVE TIMES SHARPER (Dec 14 14:0x)

Main's distinction decides what the forced window was worth: a COUNT is extensive and scales with the arc looked at, so 23 lobes
over 120 degrees and 14 over 120 degrees are counts over different amounts of edge and the mismatch is fatal for the count. A
STEEPNESS is intensive, a per-ray mean of a local property, so it does not scale with the arc and a symmetric window on each fan is
a fair sample of it. The numbers behave exactly that way - the counts scatter across thresholds while the steepness ratio holds -
which is why the forced window stands for one readout and not the other.

THE MEASUREMENT. The margin is the steepest falling gradient along each ray; the gradient is normalised twice, by the fin's own
radial extent so pixel scale drops out and by the image's own luma range so contrast drops out. Window +/-60 degrees about each
fan's own mean direction, 120 degrees on both. Steepness is the per-ray mean with a bootstrap 95 per cent interval over the rays:

  f      ours                        reference                     ratio
  0.25   24.0  [23.0 - 24.9]         105.0  [99.5 - 110.4]          4.4
  0.50   23.1  [22.5 - 23.7]          69.8  [ 66.1 - 73.6]          3.0
  0.75   10.2  [  9.5 - 11.0]         47.6  [ 44.5 - 50.6]          4.7

TWO SENTENCES, because they carry different certainty and must not be merged into one.
1. THE DIRECTION IS ROBUST: at every threshold the reference's margin is sharper than ours, and no per-ray interval comes anywhere
   near a ratio of 1. The reference's edge is between three and five times sharper relative to its own size and its own contrast.
2. THE MAGNITUDE IS A RANGE AND NOT A POINT: 3.0 to 4.7 is a 57 per cent spread, and it is driven by the threshold, not by
   sampling, because the per-ray intervals inside each threshold are 2 to 4 per cent wide. Quoting 3.8, or any midpoint, would be
   the same error as quoting a fifteen-ray median as if it were a measurement. The record says three to five.

WHAT THIS IS CONSISTENT WITH, stated as consistency and not as proof: the hard-outer-arc reading that came from the eye - a hard
white pleated shell against a soft tank - now has a number that points the same way, and the number is a property of the margin
rather than of the interior, which is where the eye said the difference lived all along.

WHAT THE COUNT IS WORTH ON THIS PAIR OF IMAGES: nothing yet, and possibly nothing ever. It fails its own stability sweep at 23/32/19
and 14/14/26, and a matched sector will be NARROWER than either fan because ours has blossoms in front and the reference has the
black fish below and blossom clusters over it. A narrow sector makes an extensive count noisier, not more reliable. If it never
becomes quotable, the honest outcome is that the count was the wrong readout for a fin occluded in both frames, and that the
steepness range plus the hard-arc reading is what this lane established. That is a result, not an incomplete count.

PREDICTION FOR THE MATCHED RUN, with Main's clause added: the ratio stays in the three to five band rather than collapsing toward 1,
because the forced window already covers the most unoccluded part of both fans. What would move it WITHIN the band is the sample
narrowing: a matched sector takes the per-ray mean over fewer rays, which widens its interval, so a matched figure of 3.9 with a
wide interval is a confirmation and not a change. If instead the ratio collapses toward 1, the band was an occlusion artifact and
the hard-arc reading is wrong - and that is worth knowing too.

### THE THRESHOLD'S THREE CHANNELS, SEPARATED: A NULL CHECK THAT PASSES AND A THIRD CHANNEL MAIN DID NOT NAME (Dec 14 14:1x)

Main read the narrow intervals against the wide threshold spread as the threshold changing WHICH RAYS ARE ADMITTED rather than how
steep each admitted ray reads, and predicted that fixing the ray population by anatomy would make the spread collapse. Two
switches separate his channel from any other, and both are now in the instrument: --fixgeom freezes the root, R and mean direction
at their f 0.50 values, and --nogate removes the threshold gate entirely.

THE NULL CHECK PASSES. With the geometry frozen AND the gate off, the three thresholds return identical numbers, which is what they
must if the threshold has no other route into the measurement:

  ours       22.0 [21.5 - 22.6]   47 lobes   695 angles   identical at f 0.25, 0.50, 0.75
  reference  57.1 [53.6 - 60.8]   34 lobes   718 angles   identical at f 0.25, 0.50, 0.75

So the instrument has no hidden threshold dependence, and the comparison at the all-rays cut is a single number with an interval
rather than a range over populations: THE REFERENCE'S MARGIN IS 2.6 TIMES SHARPER, 57.1 against 22.0, WITH NON-OVERLAPPING PER-RAY
INTERVALS.

A THIRD CHANNEL, AND IT WAS THE LARGER ONE ON OUR OWN FRAME. Freezing the geometry alone collapses our spread from 57 per cent to
5.5 per cent - 21.9, 23.1, 22.7 - so almost all of our original band came from the ROOT AND R being taken from a mask built at that
threshold: the normalisation itself moved with the cut, which is neither of the two channels named. On the reference the same freeze
does not collapse it, 96.9, 69.8, 57.9, so there the gate is doing the work, exactly as Main described: a higher threshold admits
rays whose steepest fall bottoms out higher, which are softer edges, and they pull the mean down toward the all-rays figure of 57.1.

WHAT THE TWO MARGINS ACTUALLY DIFFER IN, which the channels now separate cleanly:

  ours       the gate changes almost nothing, 21.9 to 23.1 across the sweep: the margin's steepness is UNIFORM
  reference  the gate moves it from 96.9 to 57.9: the margin's steepness is DISTRIBUTED, with sharp parts and soft parts

So the reference is not uniformly sharper than ours, it is sharper where it is sharp and reaches our value where it is soft. That is
a different statement from "three to five times sharper" and it is the one the numbers support.

THE FIGURE FOR THE RECORD, restated: the reference's margin is 2.6 times sharper than ours with the whole margin counted and
non-overlapping intervals, and up to 4.4 times sharper when only the sharpest part of its own distribution is admitted. The earlier
"three to five" was a range over ray populations and is superseded; it was not wrong, it was a range over different samples of the
same margin, and this entry says which sample each number came from.

THE COUNT, threshold-free at last: 47 lobes on ours against 34 on the reference over the same 120 degree window, and STABLE at all
three thresholds because the detector no longer depends on them. It is stable, but it is still extensive and the arcs are still not
anatomically matched, so it is not yet quotable and the matched sector remains the job for it.

### THE FOLDS ARE NOT IN THE STEEPNESS SERIES EITHER, AND WHAT IS LEFT IS A DIFFERENCE OF KIND (Dec 14 14:2x)

Main's test, run with the instrument already built: geometry frozen, gate off, the per-ray steepness along the arc as a series
instead of collapsed to a mean, and the same power spectrum applied to it. If the reference's wide steepness distribution is the fold
structure, the series carries a period. It does not.

  envelope   ours: mean / spread p95-p5 / CV / spectrum bins 1-12 / top bin
  30 deg     22.02 / 19.16 / 0.287 / 1.00 1.80 2.85 1.30 1.28 0.86 2.29 1.11 0.35 0.58 0.53 0.69 / bin 3 = 40 deg, contrast 4.61
  20 deg     22.02 / 17.50 / 0.251 / 1.00 0.66 1.24 4.20 2.59 1.11 0.93 0.84 1.06 1.85 1.14 0.96 / bin 4 = 30 deg, contrast 4.37
  12 deg     22.02 / 13.77 / 0.205 / 1.00 4.16 9.56 5.12 15.06 11.46 1.93 13.52 13.67 7.67 15.57 17.17 / bin 12 = 10 deg, contrast 1.80

  envelope   reference
  30 deg     57.15 / 77.28 / 0.424 / 1.00 1.32 1.96 1.56 0.81 0.54 0.65 0.47 0.07 0.58 0.41 0.36 / bin 3 = 40 deg, contrast 4.74
  20 deg     57.15 / 74.16 / 0.381 / 1.00 1.14 2.13 4.15 3.77 2.66 1.91 0.72 1.68 2.01 0.90 0.97 / bin 4 = 30 deg, contrast 3.65
  12 deg     57.15 / 66.15 / 0.328 / 1.00 1.05 2.27 4.13 5.64 7.09 8.38 4.72 3.28 3.70 7.97 10.65 / bin 12 = 10 deg, contrast 2.58

READING IT. At a 20 or 30 degree envelope BOTH images peak at 30 to 40 degrees, which is three or four lobes across the arc - the
fan's own large-scale shape, not folds. At a 12 degree envelope both are dominated by the highest bins with weak contrast, 1.80 and
2.58, which is what a per-ray steepness on a noisy edge looks like, not a lattice. No envelope scale produces a fold-scale peak in
either image. THE FOLD READING IS DEAD FOR A REASON rather than for want of an instrument: the margin's sharpness does not vary at a
fold scale in either frame.

WHAT SURVIVES, and it is the difference of kind Main named rather than a ratio: at EVERY envelope scale the reference's steepness
varies four to five times more along its arc than ours - spread 66 to 77 against 14 to 19, coefficient of variation 0.33 to 0.42
against 0.20 to 0.29. Ours is a margin with one sharpness; the reference's is a margin whose sharpness ranges. The variation is
broad-band at 30 to 40 degrees, so what the reference has that we do not is a large-scale modulation of edge sharpness, not a
pleated lattice.

PREDICTION FOR FT_FOLDF, WRITTEN BEFORE THE ARM RENDERS (Main, Dec 14 14:1x, and it is his prediction that this instrument now
supports). FT_FOLDF is a UNIFORM parameter: a frequency override applied to the whole fan mesh. A uniform parameter moves the MEAN
of the steepness and leaves the spread along the arc alone, because it does not know where it is along the arc. So:

  - our mean steepness (22.02 with the whole margin counted) should move, and the direction is not predicted in advance;
  - our spread along the arc should stay near its current 19.16 at a 30 degree envelope, within the per-ray interval, whatever the
    override does;
  - therefore the arm is read on the SPREAD, not the mean. Read on the mean it will look like a partial success - the number moves,
    the reference is still four to five times wider - while the actual defect, that our margin has no variation along its arc, is
    untouched. The spread is the readout and the mean is reported beside it.

The target the arm is judged against is now a statement about variation rather than about level: the reference's spread is 66 to 77
at the three envelope scales and ours is 14 to 19, and a uniform frequency override is not expected to close that.

### FT_FOLDF CLOSES THE MESH AS A CAUSE, AND THE FINE VARIATION LIVES IN THE SHARP REGIONS (Dec 14 14:3x)

TWO RESULTS, both before any interpretation.

1. THE CAUSATION TEST, all three predictions confirmed. FT_FOLDF multiplies the fan mesh's ruffle FREQUENCY only - sheet lengths, the
   z displacement and the length modulation untouched, so R, mask area and span stay fixed. Run at 0.5, which halves the fold count:

     capture        mean steepness   spread p95-p5   CV      predictions written before the render
     shipped        22.02            19.16           0.287
     FT_FOLDF=0.5   22.39            18.34           0.269   mean moves (it did, +1.7 per cent), spread stays near 19.16
                                                             (18.34), CV stays inside 0.20 to 0.29 (0.269)

   A mean shift with the spread and the CV unchanged is the clean control result Main asked for: THE MESH IS CLOSED AS A CAUSE OF
   THE MARGIN'S VARIATION, not merely unimplicated. A uniform parameter does not know where it is along the arc, so it cannot produce
   variation along the arc, and halving the fold count left the spread where it was to within 4 per cent. The mesh's fold frequency
   is a level knob and the defect is not a level.

2. WHERE THE FINE VARIATION LIVES, which answers Main's one-mechanism-or-two question with a third answer. The steepness series was
   split into a broad component (30 degree envelope) and a fine component (12 degree high-pass), and the fine amplitude was measured
   in the sharpest, middle and softest thirds of the broad component:

     ours        broad 20.1 to 26.5      fine 3.66 / 4.08 / 4.04      correlation +0.048   fine-soft over fine-sharp 1.10
     reference   broad 11.9 to 98.1      fine 27.20 / 10.62 / 2.68    correlation +0.705   fine-soft over fine-sharp 0.10

   Our fine variation is EVENLY spread and independent of the broad level, correlation +0.048. The reference's is CONCENTRATED IN ITS
   SHARP REGIONS, correlation +0.705, with ten times more fine variation in the sharpest third than in the softest. Main's two cases
   were fine-in-soft (one mechanism, a margin whose thickness varies with fine structure where it is thick) and fine-even (two
   mechanisms). The measurement is neither: the fine structure sits where the margin is SHARP.

   THE CAVEAT, because part of this is automatic: a 12 degree high-pass of a positive series scales with the series' level, so a
   correlation is expected even for pure multiplicative noise. What the proportionality does not explain is the size of the effect -
   the broad level differs by roughly 3 to 1 between the thirds while the fine amplitude differs by 10 to 1, so the fine-to-level
   ratio is about 3.5 times larger in the sharp third. The sharp parts of the reference's margin are disproportionately finely
   structured, not just proportionally.

WHAT IT MEANS FOR THE PER-ANGLE MECHANISM, stated as the reading and not as a decision: sharpness and fine structure travel together
in the reference, so one mechanism that ties them - a margin whose thickness varies along the arc, sharp and finely broken where it is
thin - accounts for both scales. The alternative, two independent mechanisms, is what an evenly spread fine component would have
implied, and that is what our frame looks like: flat, uniform, one sharpness, no coupling. The target is a coupling we do not have,
and it is now stated as a coupling rather than as two separate gaps.

### THE MESH IS CLOSED ON AN AMPLITUDE MEASUREMENT, AND THE WORD "CLOSED" WAS WRONG THE FIRST TIME (Dec 14 14:5x)

Main's correction, recorded because it was right and because it names a class of error this lane keeps making: FT_FOLDF varied the
pleats' FREQUENCY while the readout, the spread of margin steepness along the arc, is an AMPLITUDE statistic. A fold-caused amplitude
modulation keeps its amplitude when its frequency changes, so the spread would have stayed near 19.16 even if the folds were the
entire cause. The test measured frequency-dependence, not causation, and every one of the three confirmed predictions is also what a
fold-caused amplitude would have produced. "Closed" was the wrong word.

THE DEPTH KNOB AND THE DOSE-RESPONSE. FT_FOLDA multiplies the ruffle AMPLITUDE with the fold count held fixed, which is the knob the
question needed. Both arms plus the shipped frame, same code, spread at a 30 degree envelope with a bootstrap 95 per cent interval
over the rays:

  arm              spread          interval          mean steepness   fine-in-sharp correlation   fine/level sharp vs soft
  shipped          18.19    [16.23 - 20.99]            22.02                 +0.048                    0.149 / 0.194
  fold depth 0     16.66    [15.71 - 20.31]            22.51                 -0.024                    0.132 / 0.180
  fold depth 2     17.99    [15.91 - 20.55]            21.68                 -0.036                    0.153 / 0.205
  FT_FOLDF 0.5     16.51    [14.93 - 19.95]            22.39                 -                        -

ALL FOUR INTERVALS OVERLAP. Neither the fold count nor the fold depth moves the spread beyond its own interval, and neither touches
the coupling: the fine-in-sharp correlation stays near zero and the fine-to-level ratio stays near 1.1 on every arm. So THE MESH IS
CLOSED ON AN AMPLITUDE MEASUREMENT, with the resolution stated rather than implied: an effect on the spread smaller than about 2.4
spread units cannot be excluded by this test, and the reference's 66 to 77 is three times that width, so no fold effect of the size
the target requires is hiding inside the interval.

THE ENVELOPE CAVEAT, also Main's, and it limits a claim in the record: the fan spans about 272 degrees and thirty-odd folds are
roughly nine degrees apart, which is BELOW the finest envelope used, 12 degrees. A modulation at fold scale is therefore smoothed by
the analysis before the spectrum sees it, so "no fold-scale peak" is partly a statement about the envelope rather than about the
image. That does not touch the coupling result, which sits at 30 to 40 degrees and is resolved cleanly at every envelope scale, but
it does mean the fold-scale question is open at the resolution used, and a finer envelope would be needed to close it. The fold
reading stays dead as an explanation of the broad modulation; it is not dead at nine degrees.

WHAT THE MESH'S STATUS IS, in one sentence: not the cause of the broad modulation and not the cause of the coupling, on a depth
measurement with its resolution stated, and not excluded at fold scale where the envelope could not see it.

THE COUPLING STANDS and is now the target: the reference's margin varies four to five times more along its arc than ours and its fine
structure sits where it is sharp, correlation +0.705 against our +0.048, with a fine-to-level ratio 3.5 times larger in its sharp
third. That sits at a scale the instrument resolves, on a statistic the arms above could not move, and it is what the next mechanism
is built against.

### THE GEOMETRY CHECK AND THE EDGE-LENGTH ARM: TWO CANDIDATES ELIMINATED, ONE OF THEM SEPARABLY (Dec 14 15:2x)

Main's extension of the geometry check, run in the order he set: measure the fan's own view angle rather than model it, then the one-sided
cross-image test, then the per-angle mechanism the geometry check would point at.

1. A NORMAL DUMP, SO THE VIEW ANGLE IS MEASURED. uDbg 9 writes NORMAL mapped to 0..1, opaque and unlit, and the branch sits first in the
   dump chain for the reason the ray dump does. Our fan's face-on-ness, |N.z| averaged over four radii on each ray:

     mean 0.878   min 0.446   max 0.971   spread p95-p5 0.207
     spectrum bins 1-12: 1.00 0.27 0.12 0.42 0.54 0.76 0.73 0.67 0.60 0.51 0.42 0.32

   Its energy is at bin 2, a 60 degree period, with a secondary bump at bins 6 to 8, 7.5 to 10 degrees, which is fold scale. It has NO
   content at 30 to 40 degrees, which is where the margin's steepness modulates. And the correlation between our own face-on-ness and
   our own steepness along the same arc is -0.159, the wrong sign and weak. So view angle is not the driver of the margin's sharpness
   in our frame, and the geometry does not even offer a 30 to 40 degree view-angle signal for it to be driven by.

2. THE ONE-SIDED CROSS-IMAGE TEST, and it is uninformative by construction. Our face-on-ness against the reference's margin steepness,
   both resampled to normalised arc position: zero lag +0.106, which is the 76th percentile of a null built from 400 circular shifts of
   the reference series whose 95th percentile is 0.472 and whose maximum is 0.611. The best lag is -0.603 at 19 per cent of the arc,
   inside that null's maximum and NEGATIVE, the opposite sign to the hypothesis. So there is no alignment - and per Main's asymmetry,
   recorded beside the result as he asked: alignment would have been informative and non-alignment is not, because the reference is a
   different fish at a different pose whose geometry need not share our fan's phase. An absence of information, not a refutation.

3. THE EDGE-LENGTH ARM, WHICH IS THE FIRST ARM TO EXCEED THE RESOLUTION AND IT POINTED THE WRONG WAY. The fan's own edge-length
   modulation is 1 + 0.09 sin(6.1 a) + 0.05 sin(11.3 a) with a running 0 to 1 across the span, so its harmonics are 44.6 and 24.1
   degrees - bracketing the 30 to 40 degree band, which made it the obvious geometry-derived candidate. FT_EDGEAMP scales both
   amplitudes together. Predictions written into the source before the render: the spread rises toward 66 to 77 monotonically, and the
   fine-in-sharp correlation rises toward +0.705. Both failed, and separably:

     arm           spread [95% interval]     mean     fine-in-sharp corr   fine/level sharp
     shipped       18.19 [16.18 - 21.19]     22.02         +0.048               0.149
     FT_EDGEAMP 3  13.95 [12.78 - 15.03]     21.16         -0.094               0.119

   THE INTERVALS ARE DISJOINT: tripling the edge-length modulation REDUCES the spread of margin steepness by 23 per cent, and leaves the
   coupling absent. So the fan's edge-length modulation is not the source of the variation, it is a source of smoothness - a longer
   sheet presents a more uniformly steep margin, which is the direction the number moved. Eliminated, and this is the first elimination
   in this lane whose effect is larger than its interval.

4. THE RESOLUTION SENTENCE, CORRECTED ON MAIN'S ARITHMETIC: the reference's spread of 66 to 77 is roughly four times our 18.19, and the
   interval half-width is about 2.4, so the effect a mechanism would have to produce is an ORDER OF MAGNITUDE beyond the resolution, not
   three times it. The earlier sentence understated the conclusion.

STATUS: two geometry-derived candidates eliminated for the per-angle mechanism - view angle, which has no 30 to 40 degree content and
correlates negatively with our steepness, and edge length, which moves the spread the wrong way with disjoint intervals. The coupling
remains the target and remains unsourced. The next pass looks for what else in the pale fin's construction varies along the arc, and the
one thing it must not do is invent a field: the two candidates that failed were the two that exist, so the third has to be found in the
source rather than fitted to the frame.

### THE EDGE-LENGTH ELIMINATION SURVIVES ITS OWN CONFOUND CHECK (Dec 14 15:3x)

Main asked the same question of FT_EDGEAMP that I had asked of FT_FANMESH two units earlier: did the arm hold R, the mask area and the
span? It is the right question and the answer is that it did not hold them exactly.

  capture     root          R        mask area    span
  shipped     250.7, 287.8  133.5 px  17808 px    -26.2 to 315.4 deg
  FT_EDGEAMP3 250.7, 287.8  133.8 px  18692 px    -26.2 to 314.6 deg

The root and the span are effectively identical and R moves 0.3 px, but the MASK AREA grows 5 per cent, because a longer sheet really
does make the fan bigger. So the arm changed the geometry as well as the margin's length modulation, and by Main's rule the disjoint
intervals would have proved only that the frame changed.

THE FIX IS TO PIN THE GEOMETRY, and it costs no render because the geometry is an input to the measurement rather than to the render.
With the shipped root, R, mean direction and half-width forced on BOTH frames, and the contrast normalisation held in turn:

  capture     contrast used       n     spread [95% interval]     mean     CV
  shipped     its own             337   18.19 [16.18 - 21.19]      22.02    0.264
  shipped     shipped's           337   18.19 [16.33 - 20.39]      22.02    0.264
  FT_EDGEAMP3 its own             339   13.92 [12.86 - 15.22]      21.10    0.232
  FT_EDGEAMP3 shipped's           339   13.92 [12.92 - 15.21]      21.10    0.232

THE INTERVALS ARE STILL DISJOINT, the effect survives both normalisations, and the CV moves the same way, 0.264 to 0.232. So the
elimination STANDS and it is not a geometry artifact: with the only remaining difference being the frame itself, tripling the fan's
edge-length modulation reduces the spread of margin steepness by 23 per cent and reduces its coefficient of variation too.

WHAT THE PINNING COSTS, stated so it is not hidden: the fan is genuinely 5 per cent larger in area, so the rays at the pinned radii
cross a slightly different part of the fin near the outer angles. That is a real difference between the two objects, and it is the one
thing the pinning cannot remove. It is not the kind of difference that produces a 23 per cent drop in a statistic measured along the
same radii, but it is the difference that a later reader should know was there.

SO THE STATUS OF THIS MECHANISM IS ELIMINATED RATHER THAN NOT TESTED, and it is the first elimination in this lane whose effect is
larger than its interval. The reading that goes with it - a longer sheet presents a more uniformly steep margin, so the edge-length
modulation is a source of SMOOTHNESS rather than of variation - is a plausible mechanism attached to an arm that survived its confound
check, which is the standard Main set and the reason the check was worth running.

### CORRECTION: THERE IS A FOLD-SCALE PEAK, I MIS-READ MY OWN TABLE, AND THE MESH DOES NOT CONTROL IT (Dec 14 15:5x)

Main sent me back to the fold scale at a four degree envelope, and the first thing that came out is that a claim in this record was
wrong. The entry of Dec 14 14:2x said "no fold-scale peak in either image". Both images peak at bin 12 of the 120 degree arc, which is
a 10.0 degree period - the fold scale. I called it "dominated by the highest bins" because bin 12 was the LAST COLUMN PRINTED in the
bins 1-12 list, not because it was the top of the search, and the top-of-search figure in the same output said "top bin 12 = period
10.00 deg" and I did not read it. The conclusion drawn from that table - that the margin's sharpness does not vary at fold scale - is
withdrawn.

WHAT THE FOLD SCALE ACTUALLY SHOWS, at four envelopes, both images through the same code:

  envelope   ours: fold-band top / contrast     reference: fold-band top / contrast
  12 deg     bin 12 = 10.0 deg / 4.24           bin 12 = 10.0 deg / 5.49
   8 deg     bin 13 =  9.2 deg / 3.96           bin 13 =  9.2 deg / 4.02
   6 deg     bin 14 =  8.6 deg / 2.78           bin 14 =  8.6 deg / 3.31
   4 deg     bin 17 =  7.1 deg / 2.05           bin 14 =  8.6 deg / 2.40

Both have a fold-scale peak and the reference's contrast is 1.15 to 1.3 times ours at every envelope. So the fold-scale structure
exists in our frame and is only modestly weaker in contrast - the large deficit is in AMPLITUDE, measured in the 7 to 14 degree band:

  frame       fold-scale amplitude   sharp third   soft third   correlation with the broad level
  ours               1.2944              1.5897        0.9747          +0.306
  reference           ~7 to 8           13.9592        1.9115          +0.635

So our fold-scale structure is real, coupled to sharpness in the same direction as the reference's, and roughly five times weaker in
the sharp third, where the reference has 13.96 against our 1.59.

THE MESH ARMS RE-READ AT FOLD SCALE, which is the scale their knobs act on and not the 30 degree envelope they were read at:

  arm            fold amp   sharp third   soft third   correlation
  shipped         1.2944      1.5897        0.9747        +0.306
  FT_FOLDF 0.5    1.2594      1.3061        0.9537        +0.208
  FT_FOLDA 0      1.3260      1.6291        1.0786        +0.264
  FT_FOLDA 2      1.2633      1.3155        0.8610        +0.234
  FT_EDGEAMP 3    1.1852      1.0967        1.1687        -0.041

Halving the fold count and zeroing the pleat depth both leave the fold-scale amplitude within 3 per cent and the correlation within
0.1, so THE MESH DOES NOT CONTROL THE FOLD-SCALE STRUCTURE either, at the scale where it should have. That is a second and stronger
form of the mesh elimination than the 30 degree one, because this one is read at the knob's own scale.

FT_EDGEAMP 3 is the one arm that moves it: fold amplitude 1.2944 to 1.1852, sharp third 1.5897 to 1.0967, and the correlation flips
from +0.306 to -0.041. So the edge-length modulation does not merely fail to help, it destroys the coupling we already had.

WHAT IS LEFT, stated as the next question rather than as a claim: our fold-scale structure exists, is coupled, is five times too weak
in the sharp third, and no mesh knob controls it. Something else in the pale fin produces it, and the remaining per-angle candidates in
the construction are the striation's own ray pattern and the sheet layering. The striation was eliminated as a MODULATION by scaling
to a quarter, which by Main's own correction cannot rule it out as a BASE - so zeroing it, rather than scaling it, is the untested
version and it is the next arm.

METHOD, recorded because Main asked for it: THE PINNING TECHNIQUE. When an arm changes geometry as well as shading, the geometry is an
INPUT TO THE MEASUREMENT rather than to the render, so the shipped root, R, mean direction, half-width and contrast normalisation can
be forced on both frames and the arm re-read without spending a render. It turned the edge-length arm from confounded to clean at zero
cost. What it cannot remove is a real change in the object's size, and that has to be stated beside the result.

### ZEROING THE STRIATION IS THE FIRST ARM TO MOVE THE VARIATION THE RIGHT WAY, AND IT FLIPS THE COUPLING (Dec 14 16:1x)

Main's discriminator, registered in the source before the render: zeroing the striation should take the fine-in-sharp correlation from
+0.306 TOWARD ZERO, not merely lose amplitude, because a base that drives the coupling, removed, removes the coupling. ray2 is now held
at its measured mean 0.4464, which removes every spatial difference the ray pattern makes while holding the fin's level.

  arm        fold amp   sharp third   soft third   correlation   mean steepness   broad spread [95% interval]   CV
  shipped    1.2944      1.5897        0.9747       +0.306          22.02          18.19 [16.18 - 21.19]        0.264
  FT_NORAY   2.3544      2.0690        2.8028       -0.316          18.55          26.35 [24.23 - 31.22]        0.497

FOUR THINGS, and the first three were not predicted:

1. THE DISCRIMINATOR FIRED, AND PAST ZERO. The correlation went +0.306 to -0.316, through zero and out the other side. So the striation
   is not a passenger: it is what provides the positive fine-in-sharp coupling we have. Without it the fine structure sits in the SOFT
   regions instead. Prediction 1 was "toward zero" and the honest report is that it overshot.
2. THE VARIATION WENT UP AT BOTH SCALES, which reverses the pattern of every previous arm. Broad spread 18.19 to 26.35 with DISJOINT
   intervals, a 45 per cent rise and the first arm to move it upward; fold amplitude 1.2944 to 2.3544, an 82 per cent rise; CV 0.264 to
   0.497. Every arm before this one either did nothing or moved the variation down.
3. SO THE STRIATION WAS SUPPRESSING THE MARGIN'S MEASURED VARIATION while providing the coupling. Both effects at once, and the two are
   separable in the numbers: the amplitude rises when it is removed and the sign of the coupling flips.
4. THE MECHANISM OF THE SUPPRESSION, stated as a reading rather than a finding: a striated fin has many local falls along any ray, so
   the steepest-fall detector can latch onto a rib rather than the margin, and that scatter flattens the apparent structure. Removing
   the striation removes the scatter and reveals more of the margin's own shape. Whether what is revealed is REAL structure or simply a
   cleaner detector is the next question and it is checkable, but the direction of the effect is now established.

WHAT THIS ARM IS NOT: a shipping candidate. Removing the striation removes the fin's visible ray pattern, which is a real feature of
both the reference and our frame, so this is a diagnostic arm and the frame it produced is not a build anyone would ship.

WHERE IT LEAVES THE DEFICIT: with the striation zeroed our broad spread is 26 against the reference's 66 to 77, so the striation accounts
for part of the gap and roughly a third of it. And the coupling, which is the part of the target that matters, is now NEGATIVE where the
reference is +0.635. So the striation is implicated in both quantities, is not sufficient for either, and is not the source of the
positive coupling the reference has.

THE NEXT QUESTION, stated before the next arm rather than after: does the reference's own margin show the same behaviour when its ray
pattern is removed? It cannot be removed from a video frame, but the striation's contribution can be estimated by the same ridge detector
run on a ray-suppressed version of the reference - a local smoothing along the ray direction only. If the reference's coupling survives
that and ours does not, the difference is in what the margin does between the rays rather than in the rays themselves.

### THE STRIATION ARM WAS INVALID AND ITS RESULT IS WITHDRAWN: I WROTE GDScript INSIDE A SHADER (Dec 14 16:5x)

THE ERROR. The FT_NORAY line and then the FT_RAYRES block were written as GDScript inside proc.gdshader - `var rayres := 1.0`,
`OS.get_environment(...)`, `if rre != ""`. A shader cannot read the environment and does not use that syntax, so the shader failed to
compile at load and Godot drew the fish with a fallback material. The tell was in front of me and I did not read it: the three graded
arms rendered BIT-IDENTICAL frames, sha256 8de507d2 three times, and I recorded the first of them as a striation removal.

WHAT IS WITHDRAWN. The whole entry of Dec 14 16:1x: the coupling flipping from +0.306 to -0.316, the fold amplitude rising 1.2944 to
2.3544, the broad spread rising 18.19 to 26.35 with disjoint intervals, the CV going 0.264 to 0.497, and the reading that the striation
suppresses measured variation while providing the coupling. Every one of those numbers came from the fallback material. Main's fraction
correction - a sixth rather than a third - is moot for the same reason: the arm closed none of the gap.

WHY THE GUARD DID NOT CATCH IT. The gate exists for exactly this and I did not run it. `sh tools/check.sh` is the standing rule after
EVERY edit in a geometry or shading session, and after the shader edit I built and rendered directly, so the one instrument that would
have said "the shipped frame no longer matches" was never asked. Running it now, after the fix, it prints md5 28ac0bd8 MATCHES and BANDS
PASS, which is what it would have said nothing about before - it would have FAILED, and that failure was the whole warning.

THE FIX. The striation level is a uniform, uRayRes, default 1.0, set from main.gd beside the other pale-fin knobs, with FT_RAYRES for any
fraction and FT_NORAY for the 0 case. The guard proves identity at 1.0 to the digit.

THE CORRECTED GRADED CURVE, geometry pinned to the shipped values on every frame, all three frames distinct by hash:

  striation level   fold amp   ray band   sharp third   soft third   coupling   broad spread [95% interval]
  0.0               1.4006     1.1969     1.4320        1.1817       +0.084     17.89 [17.0 - 20.6]
  0.5               1.4375     1.1790     1.6449        1.3485       +0.164     18.45 [17.4 - 20.5]
  1.0               1.2944     1.0816     1.5897        0.9747       +0.306     18.19 [16.2 - 20.4]
  reference         6.3661     3.3695    13.9592        1.9115       +0.635

WHAT THE ARM ACTUALLY SAYS, and it is much less than the withdrawn version: the coupling falls as the striation is removed, +0.306 to
+0.164 to +0.084, so the striation carries about two thirds of the coupling we have and does NOT cross zero - it is a contributor, not
the driver. The broad spread does not move at all, 17.89 to 18.45 with every interval overlapping, so the striation closes NONE of the
broad-spread gap, and the fold amplitude moves by less than 0.15. So the striation is implicated in the coupling at roughly the two-thirds
level and in nothing else.

THE LESSON THAT GOES IN THE RECORD WITH THE FAILURE, because it is the second time in this lane that a plausible-looking table came from
something other than the thing under test: A SHADER-LEVEL EDIT MUST BE FOLLOWED BY THE GUARD BEFORE ANY MEASUREMENT IS TRUSTED, and a set
of arms that render bit-identical frames is a failure signal rather than a null result. The guard was built for this and it works; what
failed was the discipline of running it.

### THE ARM GUARD IS MECHANICAL, AND THE RAY-SUPPRESSED COMPARISON ANSWERS MAIN'S QUESTION (Dec 14 16:6x)

1. THE ARM GUARD, built because remembering is not a guard. `tools/arm.sh LABEL OUTDIR "ENV=VAL ..."` renders one arm, hashes its
   frame, and REFUSES to record it when the hash matches another arm's frame whose parameter string differs - exit 3, nothing recorded,
   the clash printed. Re-running the same parameters is a repeat and is allowed. A knob at its identity value renders identically by
   construction, so the caller can declare that with ARM_IDENT_OK=1, which records the arm marked DECLARED IDENTITY and still prints the
   clash rather than hiding it. Both paths are tested: FT_RAYRES=1.0 against the shipped arm was refused with nothing recorded, and the
   same arm with ARM_IDENT_OK=1 was recorded as a declared identity. Two tables in this lane came from something other than the thing
   under test; this is the guard that stops the third from entering a record.

2. THE RAY-SUPPRESSED COMPARISON, done in the SERIES domain so the two sides are matched in the quantity removed rather than in the
   operation performed. The 3 to 5 degree band - the ray spacing, about 3.9 degrees on our fan - is subtracted from the steepness series
   on both sides, and the fine-in-sharp coupling is recomputed:

     frame               fine-in-sharp, all bands   ray band removed   fine amplitude all -> without the ray band
     ours shipped                -0.080                  -0.075              3.274 -> 2.375
     ours striation 0            -0.100                  -0.002              4.041 -> 2.872
     reference                   +0.625                  +0.614             10.513 -> 7.957

   THE REFERENCE'S COUPLING SURVIVES RAY SUPPRESSION, +0.625 to +0.614, and OURS IS NEGATIVE at this scale on both arms. So the
   difference between the two margins is not in the rays: with the rays' band removed from both, the reference still couples and we still
   do not. What is left between the rays is where the difference lives, and it is 3.3 times larger in the reference by amplitude
   (7.957 against 2.375) and opposite in sign by coupling (+0.614 against -0.075).

3. A CORRECTION TO MY OWN LAST REPORT, found by this run: with an 8 degree high-pass, which includes everything finer than 8 degrees, our
   coupling is NEGATIVE, -0.080. The +0.306 quoted earlier is specific to the 7 to 14 degree band and does not survive widening the band
   to include the finer content. So the correct statement of our position is that we have a positive coupling in one narrow band and a
   negative one everywhere finer, where the reference is positive across all of it. That is a sharper description of the deficit than
   "two thirds of the coupling" and it replaces it.

STATUS: the deficit is a margin that carries a third of the reference's fine contrast between the rays, with the sign of its coupling
inverted at every scale finer than the fold band. Every uniform and every additive parameter in the pale fin's construction has been
eliminated at its own scale. What the next term has to do is now stated in three numbers rather than as an impression: raise the fine
amplitude between the rays by about three, and flip its correlation with the broad level from -0.08 to +0.61.

### THE SWEEP: THE AMPLITUDE DEFICIT IS SCALE-FREE AT 3.5 TIMES, AND OUR COUPLING IS INVERTED BELOW ABOUT 11 DEGREES (Dec 14 17:0x)

Main's point was that a correlation which changes sign with the cutoff is a curve and not a value, so reporting +0.306 or -0.080 alone repeats
the error the band-edge item was written about. The sweep, same frames, no renders, fine amplitude against the broad level as a function of
the high-pass cutoff:

  cutoff deg    ours     reference   reference/ours amplitude
  2            -0.051     +0.464            3.78
  3            -0.045     +0.470            3.58
  4            -0.045     +0.509            3.41
  5            -0.058     +0.551            3.32
  6            -0.075     +0.579            3.26
  8            -0.080     +0.625            3.21
  10           -0.039     +0.674            3.24
  12           +0.048     +0.705            3.43
  16           +0.198     +0.725            4.00
  20           +0.284     +0.718            4.20

TWO STATEMENTS, and they are the whole description:
1. THE REFERENCE IS POSITIVE AT EVERY CUTOFF, rising from +0.464 at 2 degrees to +0.725 at 16 and flat after: its fine structure tracks the
   margin's sharpness at every scale measured.
2. OURS IS NEGATIVE FROM 2 TO 10 DEGREES, crosses zero between 10 and 12, and only becomes positive at 16 and 20. So our fine structure
   ANTI-correlates with the broad level at every scale finer than about 11 degrees.

Main predicted the crossing at 6 or 7 degrees; it is at about 11, and that is a miss worth recording as a miss. The band-pass figure of
+0.306 for 7 to 14 degrees was a band-pass result and never a high-pass one, which is exactly why the two numbers appeared to disagree.

AND THE AMPLITUDE RATIO IS THE QUIET RESULT: reference over ours runs 3.21 to 4.20 across a tenfold range of scales, with no trend. That is a
SCALE-FREE amplitude deficit - our margin carries about a third of the reference's fine contrast at every scale from 2 to 20 degrees - which
is a different kind of statement from "short by 4.9 times in fold amplitude and 8.8 in the sharp third". Those two figures were measuring
different bands, and the sweep shows the underlying quantity is flat across them.

WHAT A TERM HAS TO DO, in the form the sweep supports: multiply the margin's fine structure by about 3.3 uniformly in scale, and invert its
relationship with the broad level below 11 degrees so that a sharper margin is also a finer-broken one at every scale. The first half is a
gain; the second half is the coupling, and no gain produces it - which is consistent with every uniform arm in this lane having moved the
level and left the coupling where it was.

The chart is in /downloads/look/coupling_vs_cutoff.png: two curves, the reference rising and always positive, ours flat and negative to 10
degrees and turning up only at the coarsest scales.

### THE CONDITIONAL HISTOGRAM: THE DEFICIT IS ASSIGNMENT, NOT AMOUNT (Dec 14 17:1x)

Main's conditional, run on frames already in hand: fine amplitude (8 degree high-pass) within quintiles of the broad-level sharpness,
quintile 1 the softest fifth of the arc and quintile 5 the sharpest.

  frame               Q1      Q2       Q3       Q4       Q5     Q5/Q1
  ours shipped       3.026   3.807    4.003    2.423    3.119    1.03
  ours striation 0   3.979   4.720    4.805    3.663    3.055    0.77
  reference          3.060   3.163   12.636    8.066   25.641    8.38

  reference over ours, per quintile:   1.01    0.83     3.16     3.33     8.22
  share of fine energy in the two sharpest quintiles: ours 34 per cent, reference 64 per cent

MAIN'S READING IS CONFIRMED AND SHARPER THAN HE PUT IT. In the two SOFTEST quintiles the two margins are the same to within 20 per cent -
3.026 against 3.060, and 3.807 against 3.163. The entire deficit is in the SHARP quintiles, 3.2 times at Q3, 3.3 at Q4 and 8.2 at Q5. Ours
is flat across the whole distribution, Q5 over Q1 = 1.03; the reference rises 8.4 times from its softest fifth to its sharpest. So the fine
structure is the right amount at the right scales and attached to the wrong places: PLACEMENT, not amount, and the repair is a mapping term
rather than a gain or a coupling.

AND IT CORRECTS THE SHAPE OF THE LAST ENTRY'S CLAIM, on a different axis rather than in conflict with it. The sweep varied the high-pass
CUTOFF - scale - and found the ratio flat at 3.2 to 4.2. The histogram varies the broad-level BIN - placement - and finds the ratio running
1.0 to 8.2. Both are true: the amplitude deficit is FLAT IN SCALE and STRONGLY GRADED IN PLACEMENT. The "3.3 times short" was an average
over a distribution that is 1.0 times in the soft half and 8.2 in the sharpest fifth, and quoting the average alone would have hidden
exactly the thing that needs fixing.

MAIN'S CROSSING PREDICTION IS RECORDED AS HIS MISS, at his request and with his own account of it: he said 6 or 7 degrees because 8 was
the most negative point he had seen, and inferred the crossing from where the curve was lowest rather than where it was rising. It is 11.
The lesson he drew is in the record because it applies to every curve this lane plots: a sign change located from two points that bracket
nothing is a guess wearing a prediction's clothes.

WHAT THE NEXT TERM MUST BE, in the form the histogram supports: a mapping from the margin's own sharpness to its fine structure - where the
margin is sharp it must carry 8 times the fine amplitude it does now, and where it is soft it must carry what it already carries. That is a
term whose output depends on a local property of the margin rather than on position alone or on a global gain, and it is the first
description in this lane of what the missing term has to compute rather than what number it has to produce.

### THE 20-QUANTILE SHAPE: A REAL TREND THAT IS NOT SMOOTH, AND THE STABILITY CHECK CANNOT YET BE ANSWERED (Dec 14 17:2x)

Main's ordering, followed: the shape first, because it decides whether there is a mapping to build.

THE 20-QUANTILE HISTOGRAM, fine amplitude (8 degree high-pass) within twenty quantiles of the broad-level sharpness:

  ours        3.21 2.15 3.78 2.97 4.38 4.10 3.35 3.44 2.53 3.81 | 6.95 2.71 2.32 2.37 3.22 1.83 2.36 3.72 2.90 3.50
              Spearman rho -0.192, p 0.42, first 3.21 last 3.50, max/median 2.16

  reference   3.26 2.46 3.81 2.71 0.99 1.73 4.50 5.43 8.99 16.65 | 13.91 10.99 4.61 8.41 1.36 17.89 15.36 18.77 37.70 30.73
              Spearman rho +0.750, p 0.0001, first 3.26 last 30.73, max/median 5.45

OURS HAS NO RELATIONSHIP WITH SHARPNESS AT ALL: rho -0.19, p 0.42, first and last bin equal within 10 per cent. That is the flatness the
five-bin version showed, confirmed at twenty.

THE REFERENCE'S TREND IS REAL AND IS NOT SMOOTH. rho +0.750 at p 0.0001 is not noise - but the curve is lumpy in a way that matters: bins 5
and 6 fall to 0.99 and 1.73, bins 13 to 15 fall to 4.61, 8.41 and 1.36, and the whole rise lives in the top five bins, 17.89 15.36 18.77
37.70 30.73. A monotone function of local sharpness would not dip to a third of its own level twice on the way up.

SO MAIN'S TEST ANSWERS AGAINST A SMOOTH MAPPING, and against the fitted field he warned about twice: there IS a relationship, but it is not a
function of local sharpness that can be fitted, because a fit through this curve would be fitting its lumps. The lumps say something else -
that the fine structure is concentrated in PARTICULAR REGIONS of the arc, which happen to be the sharp ones, rather than scaling with
sharpness point by point. That is a different mechanism and it needs to be described by where the regions are before anything is built.

THE STABILITY CHECK IS UNANSWERED RATHER THAN ANSWERED, and I will not report it as a negative. With a crude whole-frame rule - largest
near-white component above L 0.88, root at its attachment side - the instrument located a plausible fan on f_004 only. On f_013 it returned
R 841 px on a 960-wide frame, which cannot be the fin; on f_020 the mask is 5372 px and the coupling 0.158; f_024 has no component above
3000 px at all; f_030 gives R 226 px and coupling 0.128. Those numbers measure the mask rule's failure to find the fan, not the reference's
stability, and reporting them as instability would be the same error as the fifteen-ray median: a number from an instrument that was not
measuring the thing.

WHAT IS ESTABLISHED, and it is worth stating in the order the evidence supports rather than the order the lane worked:
1. The deficit is PLACEMENT: soft quintiles match within 20 per cent, sharp quintiles run to 8.2 times.
2. The reference's rise with sharpness is REAL (rho +0.750, p 0.0001) and LUMPY.
3. Ours has no relationship with sharpness at any bin count tried.
4. Whether either pattern is stable across frames is UNMEASURED, because the automatic mask rule fails on three of the five reference
   frames tested and a proper per-frame box and root is real work rather than a parameter.

WHAT THAT MEANS FOR THE NEXT STEP: the honest next move is to locate the pale fan properly in three more reference frames, by hand if
necessary, and repeat the 20-quantile shape there. If the lumps recur in the same relative positions, they are the fin's structure and the
mechanism is positional. If they move, the reference's own curve is not stable and the placement finding is one frame deep. Either way it
comes before a term.

### THE MAP SHOWS THE REFERENCE'S "MARGIN" IS TWO DIFFERENT EDGES MIXED TOGETHER (Dec 14 17:3x)

Main asked for the fine-amplitude field as an image rather than another thousand checks, and looking at it changes what the reference's
numbers mean.

THE MAP, /downloads/look/fine_amplitude_map.png: each margin point is coloured by its fine amplitude on a blue-to-red ramp, with the same
series plotted underneath as a curve. Ours is on the left, the reference on the right.

OURS: the dots trace the pale fan's outline and scatter along it, and at the bottom they follow the BLOSSOM cluster in front of the fin
rather than the fin itself. The colours are mixed everywhere - blue, green, red and yellow interleaved - which is exactly the flat
histogram: no coherent high-amplitude region.

THE REFERENCE: the dots run along the upper-left boundary as BLUE (low amplitude) and then, along the bottom, they follow the outline of
the DARK MOOR and turn GREEN, RED and YELLOW. The high-amplitude points are not on the pale fin's free edge against water at all - they
are on the boundary between the pale fish and the black fish behind it.

WHAT THAT MEANS, and it is a caveat on every reference number in this record since the margin instrument was built: THE REFERENCE'S
"MARGIN" IS A MIXTURE OF TWO DIFFERENT EDGES - pale fin against water, which is a soft low-contrast boundary, and pale fin against a
near-black fish, which is a hard high-contrast one. The instrument takes the steepest falling gradient along each ray, and against the
moor that fall is far steeper, so the sharp quintiles are probably populated by the dark-fish boundary and the soft quintiles by the water
boundary. That would produce exactly the curve observed: a real rise with sharpness, lumpy, with the whole rise in the top bins.

So the placement finding is not withdrawn - the deficit is still in the sharp parts - but the interpretation changes: the reference may
carry its fine structure where its margin is hard-edged because a hard edge IS a different object, not because a soft edge carries more
structure when it is sharper. That is the difference between "our margin lacks structure where it is sharp" and "we are comparing our soft
margin to a hard edge on their side", and only the first is a fixable deficit.

THE CAMERA QUESTION IS UNANSWERED AND THE TEST I RAN CANNOT ANSWER IT. Phase correlation between consecutive reference frames gives whole-frame
shifts of (-138,-108), (+42,+51), (0,0) and (-175,0), and three "background" patches give shifts that disagree with each other - which is
what happens when the correlation is dominated by moving content: the pond's ripples and drifting blossoms. So the patches do not hold a
fixed reference and the test is inconclusive rather than negative. What would settle it is a landmark - the tank's rim, a plant, the bottom
stones - compared by eye across two frames, and that is the honest next check rather than a phase correlation on a moving pond.

THE NEXT MEASUREMENT, which is now better than marking frames by hand: SPLIT THE REFERENCE'S MARGIN BY WHAT IS ON THE FAR SIDE. For each
margin point, ask whether the luma a few pixels beyond the fall is water-like (near the background level) or dark-fish-like (far below it),
and run the quintile histogram within each class separately. If the coupling survives inside the water-only class, it is a property of a
soft margin and the finding stands. If it lives entirely in the dark-fish class, then the reference's "coupling" is the presence of a
second fish behind the fin, and the deficit this lane has been chasing is a comparison artefact - which would be a large and important
correction, and is exactly the kind of thing the image was requested to catch.

### THE THREE-WAY SPLIT: THE COUPLING DIFFERENCE IS A COMPARISON ARTEFACT, AND THE AMPLITUDE DEFICIT SURVIVES (Dec 14 17:4x)

Main asked for the margin split three ways by what is on the far side of the fall - water, dark fish, anything else - with the quintile
histogram inside each class and the counts. This is the most consequential result of the day and it takes back the finding the last three
units were built on.

  frame       class      n    Q1      Q2      Q3      Q4      Q5     Q5/Q1   correlation
  ours        water     234  2.62    3.87    4.08    2.39    2.52    0.96     -0.121
  ours        darkfish    0  -
  ours        other     103  3.99    3.65    3.90    3.15    3.74    0.94     -0.061
  reference   water     116  8.10   15.84   12.77    3.93   10.16    1.25     -0.105
  reference   darkfish   63 13.52   21.31   41.91   33.63   26.34    1.95     +0.345
  reference   other     181  3.03    3.12    1.50    5.83   10.78    3.56     +0.600

  class shares: ours water 78 per cent, dark fish 0, other 22. Reference water 41, dark fish 34, other 26.

1. THE COUPLING DOES NOT SURVIVE INSIDE THE WATER CLASS, ON EITHER SIDE. Ours -0.121, the reference -0.105. ON THE MATCHED SUBSET - a pale
   fin's margin against water, which is the only thing the two frames have in common - THE TWO MARGINS BEHAVE THE SAME. The reference's
   +0.625 overall was carried by its dark-fish boundary (+0.345) and by its "other" class (+0.600), which is blossoms, glare and the tank
   edge. So the coupling difference this lane has chased for four units - the fine-in-sharp correlation, the placement finding, the mapping
   term it was about to build - IS A COMPARISON ARTEFACT. Both frames were mixtures and the mixtures had different compositions.

2. THE AMPLITUDE DEFICIT SURVIVES, and it survives on the matched subset. Inside the water class the reference runs 8.10 to 15.84 against
   our 2.62 to 3.87, a factor of about 3.3, which is the same factor the scale sweep found. So "we carry about a third of the reference's
   fine contrast at a soft margin" stands, and it now stands on a comparison where both sides are the same kind of edge.

3. WHAT DOES NOT SURVIVE: the quintile curve, the 20-bin lumpy rise, the "placement not amount" reading, the "reference carries structure
   where its edge is hard" reading, and the case for a mapping term built on local sharpness. Every one of those was computed on the mixture.
   The 20-bin rho of +0.750 was real and it was measuring the presence of a second fish behind the fin.

4. THE CORRECTION IS TO THE INSTRUMENT, NOT ONLY TO THE READING: the margin detector takes the steepest falling gradient along a ray and
   cannot tell a fin's edge from a fish's edge. Any future comparison between two frames must stratify by what is beyond the fall BEFORE
   any statistic is computed, and the water class is the only one that is the same object in both.

WHAT IS LEFT STANDING, stated as what can be defended: on a pale fin's margin against water, our fine amplitude is about a third of the
reference's, and our coupling with the local sharpness is the same as the reference's within 0.02. The deficit is AMOUNT at a soft margin,
which is what the very first scale sweep said before the placement work complicated it, and the coupling work that followed was measuring
the other fish.

### THE "OTHER" CLASS IS BLOSSOMS, NOT CAPTION TEXT (Dec 14 17:5x)

Main's catch was that the reference frames carry high-contrast caption text over the picture and a steepest-gradient detector will lock onto
letterforms as readily as onto a fish's edge, so the 26 per cent "other" class might be partly measuring letters. Checked by drawing the
margin points coloured by class on the frame: /downloads/look/ref_class_map.png, blue = water beyond the fall, green = dark fish, red = other.

WHAT THE MAP SHOWS. The BLUE points sit on the pale fin's upper-left boundary against blue water. The GREEN points sit on the black moor's
outline. The RED points are scattered through the upper-left, and they are ON THE BLOSSOM PETALS - the pale pink flowers in front of and
beside the fin - not on any text. There is no caption in the measured region of f_004 at all.

SO THE "OTHER" CLASS IS BLOSSOMS, and its +0.600 coupling is a measurement of flower edges. That is the mixture problem one layer further
down and it is now identified: the reference's margin instrument is sampling three edge types - fin against water, fin against dark fish,
and fin against blossom - and only the first is the object the comparison is about. Text is not a contaminant in f_004, but the captions
sit in different places in the other frames and must be excluded by region whenever a frame's measured arc crosses one.

WHAT THIS DOES TO THE LAST RESULT: nothing. The water class is unaffected - it is defined by water beyond the fall, and the red points were
already excluded from it - so the finding that ours is -0.121 and the reference -0.105 inside the water class stands, and so does the
amplitude deficit of about 3.3 inside that class. What the map adds is a third contaminant to exclude by construction rather than a change
to the numbers.

THE FRAMING QUESTION IS NOT ANSWERED BY THE PROXIES I TRIED. Bright-pixel area, bright bounding box and dark-pixel area per frame give
129214 / 41984 / 13471 / 18513 / 23323 for f_004, f_013, f_020, f_024 and f_030, but those masks include background objects and blossoms,
so they measure the scene rather than the fish. Main's reading from the images - the tank wall and waterline visible in one frame and gone in
the other, the fish occupying forty per cent of the width against sixty - is better evidence than any of those numbers, and it says the
framing changes by a factor of one and a half to two between two frames of the same sequence. A per-frame fish size that could be trusted
needs the fish isolated per frame, which is the hand-marking work; until then the cross-frame stability question stays open and any frame
pair used for comparison must be chosen for similar framing by eye.

STATUS: the water class is the only matched subset and both numbers that survive are measured inside it. Three contaminants are now excluded
by construction on the reference side - dark fish, blossoms, and text where a frame's arc crosses a caption - and the next comparison must
print the class shares so a reader can see what was excluded rather than trusting that it was.

### CORRECTION: "MATCHES WITHIN 0.02" IS FALSE PRECISION (Dec 14 17:5x, Main's catch)

Main caught that the sentence I have been carrying - our coupling is -0.121 against the reference's -0.105, so they match within 0.02 - claims a resolution the data does not
have. A correlation at n = 116 has a standard error near 0.09, so a difference of 0.016 between two correlations is roughly a sixth of one standard error and carries no
information at all. The interval, not the point, is the finding.

COMPUTED PROPERLY, Fisher z on the rank correlation, 95 per cent:

    reference water   r = -0.105  n = 116   interval [-0.282, +0.079]   width 0.361
    ours water        r = -0.121  n = 234   interval [-0.245, +0.007]   width 0.253

Both intervals contain zero and they overlap almost completely. So the honest sentence is NOT that our coupling matches theirs. It is: NEITHER FRAME SHOWS EVIDENCE OF
COUPLING BETWEEN LOCAL SHARPNESS AND FINE AMPLITUDE ON THE WATER CLASS AT THIS SAMPLE SIZE. The correlation is unmeasured, not matched, and the coupling question is not
closed - it is unanswerable with the points currently available.

WHAT THE EXCLUDED CLASSES LOOK LIKE IN THE SAME FRAME, for contrast, and their intervals do exclude zero:

    reference dark fish  r = +0.345  n = 150   interval [+0.196, +0.479]
    reference blossoms   r = +0.600  n = 184   interval [+0.499, +0.685]

So there is real coupling in that frame, and it lives entirely in the classes that are not the object of the comparison. That is a stronger and more useful statement than
"matches within 0.02" because it explains the +0.625 mixture figure instead of accidentally reproducing part of it.

TO ANSWER THE COUPLING QUESTION, if it is worth answering, needs more water-class points: the fin's whole water-facing boundary rather than the upper-left arc the map
shows. That is the same hand-marking work the framing question needs, and both should be done in one pass if they are done at all.

### AND THE MATCHED SUBSET IS SPATIALLY BIASED TOWARD THE QUIET ARC (Main's second point)

The 116 blue points cover a small arc of a fin whose boundary against water is much longer. The reason is structural, not incidental: the steepest-gradient detector finds a
water-class edge only where nothing more contrasty is nearby, so wherever a blossom or the dark fish sits in front of the fin, the fin's own edge against water is never
selected. The matched subset is therefore not merely small, it is biased toward the part of the fin with nothing in front of it - the calmest, least occluded arc.

THE RATIO MUST BE QUOTED WITH THAT CAVEAT. "We carry about a third of the reference's fine contrast" is measured on the quietest arc of one pale fin, at one framing, in
one frame. That is a narrower claim than "on the fin", and it is the claim I will make. The covered fraction of the fin's water-facing boundary is UNMEASURED - it needs
the boundary traced, which is the hand-marking work.

WHAT SURVIVES, STATED AT ITS TRUE WIDTH: on a pale fin's margin against water, with nothing occluding it, the reference carries 3.3 times our fine contrast, consistent
across all five bins of the distribution (8.10-15.84 against 2.62-3.87) and consistent with the earlier scale sweep's flat 3.2-4.2. That is the one established number in
this lane and its scope is one arc of one fin.

### THE GAIN IS BUILT, IT WORKS, AND IT IS AIMED AT THE WRONG THING (Dec 14 18:1x)

Main's instruction was to build a GAIN rather than a mapping: one uniform multiplier on the pale fin's fine contrast, no branch on local
geometry. Built as FT_FINEGAIN, which sets uRayMod and uAlphaMod to the same number - the striation's two channels - about their means.
Default 1.0 is the shipped frame to the digit: check.sh still prints 28ac0bd8 MATCHES and BANDS PASS with the knob present and unset.

FOUR ARMS, ALL DISTINCT FRAMES, at t 23.50 on the pinned geometry:
  FG0 dc6f9bc1  FG1 (=ZBASE, shipped) dbb43740  FG2 99266089  FG33 36c4e6a7
So the gain acts on the frame; the arm guard's failure signal (identical hashes) does not fire.

THE DOSE-RESPONSE IS MONOTONE AND IT IS NOT THE STORY. Fine amplitude at the water-facing margin, x1000 luma, per-ray mean with a
bootstrap interval, measured by the new tools/fineamp.py at two depths inside the margin (fractions of the fin's radial extent R):

    band 0.02-0.06 of R      FG0 32.04 [29.41-34.79]   FG1 36.21 [33.06-39.39]   FG2 40.13 [36.72-43.64]   FG33 46.20 [42.24-50.25]
    band 0.20-0.30 of R      FG0 14.72 [13.46-16.05]   FG1 18.60 [17.18-20.04]   FG2 23.13 [21.34-24.92]   FG33 24.34 [22.14-26.75]

TWO THINGS IN THAT TABLE KILL THE PREMISE.

FIRST, THE ZERO CONTROL DOES NOT COLLAPSE. Setting the gain to zero removes the striation completely - albedo becomes a constant and so
does alpha - and the measured fine amplitude falls only from 36.21 to 32.04 at the rim (11 per cent) and from 18.60 to 14.72 in the
interior (21 per cent). So the striation is a MINORITY of what this instrument reads. The rest is the striation cutout that erodes the
free edge, the angular wander of the alpha fade, and the mesh silhouette. A gain on a component worth a fifth of the measurement cannot
close a deficit in the measurement, and at g 3.3 the interior curve has flattened (23.13 to 24.34 for 1.3 more gain): the channel is at
its ceiling, still 1.75 short of the reference's 42.65.

SECOND, AND THIS IS THE ONE THAT MATTERS: THE DEFICIT IS NOT AT THE MARGIN. Sweeping the sampling band from the rim inward, on the same
two frames, same rule, same class:

    band (fraction of R)   reference              ours (shipped)        ratio ref/ours
    0.02-0.06              28.01 [24.36-31.93]    36.21 [33.06-39.39]   0.77
    0.06-0.12              34.14 [30.29-38.13]    26.26 [23.99-28.59]   1.30
    0.12-0.20              36.21 [32.19-40.37]    24.45 [22.81-26.17]   1.48
    0.20-0.30              42.65 [36.95-48.60]    18.60 [17.18-20.04]   2.29
    0.30-0.45              28.80 [25.22-32.31]    11.68 [10.67-12.68]   2.47

AT THE MARGIN OURS IS HIGHER THAN THE REFERENCE, by 1.3 times. The two images have fine amplitude with OPPOSITE DEPTH PROFILES: the
reference's PEAKS in the fan's interior at 0.20-0.30 of R and is still 28.80 at 0.30-0.45, while ours falls monotonically from 36.21 at
the rim to 11.68 deep inside. The reference's texture fills the fan; ours is a rim effect with a smooth interior. The "3.3 times" was a
statement about a DEPTH - the ratio crosses 1 somewhere between 0.06 and 0.12 of R and climbs from there - and the band the earlier
instrument used was evidently deep, which is why it saw a deficit and why a band at the rim sees none.

AND THE EYE AGREES WITH THE DEPTH SWEEP, not with the ratio. /downloads/look/fan_interior_depth_3up.png puts the reference's fan beside
ours at gain 1.0 and gain 3.3, cropped to the fan and scaled to the same size. The reference is a SOFT VEIL: a diffuse pale pink sheet
with almost no visible structure anywhere in it. Ours is a HARD PLEATED FAN: distinct radiating ribs, high contrast, the pleats legible
across the whole fan. At gain 3.3 the ribs are stronger still. There is no reading of that image on which our fan needs MORE fine
contrast. Our fan needs less, or a different kind of it.

SO THE GAIN IS NOT THE FIX AND MUST NOT SHIP. It does exactly what it was asked to do and it moves the frame in the wrong direction. This
also puts the lane's only established number under a cloud: "we carry about a third of the reference's fine contrast on a pale fin's
margin against water" is withdrawn as a statement about the margin, because at the margin we carry 1.3 times MORE. What survives is the
shape of the depth profile - a textured interior against a rim-only texture - and that is a structural difference, not an amplitude one.

WHY THE INSTRUMENT CANNOT SETTLE IT EITHER WAY. At the rim the quantity it reads on the reference is the angular wander of the fin's
FADE into water, and on ours it is the ray STRIPES. Those are different physical things and their ratio is not a comparison. The next
measurement has to separate fold texture from fade wander before any amplitude number is quoted again - which is the same failure this
lane has recorded three times: a statistic that does not isolate the thing it claims to measure.

HARNESS REAPING (Main, Dec 14 18:1x, after the census lane's 621 orphans). Counted: 146 zombies on this box, 51 of them mine (46 Xvfb,
2 Godot, 3 timeout) and the rest dbus-launch and dbus-daemon, which xvfb-run also spawns; ZERO live strays; load 0.46 and falling, so no
render of this session was starved and no measurement above is suspect on those grounds. The cause is that killing the harness mid-run
leaves xvfb-run's children to a pid 1 that does not reap them, and the cure is prevention rather than a kill: tools/reap.sh now prints
the godot, Xvfb, zombie and load counts at every harness exit including the failure branches, and its --kill form matches only this
lane's own Godot pack and only when nothing of ours is mid-run.

### GRAIN, NOT STRUCTURE - AND THE GAP THE EYE SEES IS NOT IN THE INTERIOR AT ALL (Dec 14 18:2x, Main's decisive test)

Main's test: run the along-width autocorrelation on the reference's fan interior. If the interior's high-frequency energy decorrelates in
one or two pixels it is grain and the fix is a mottle term; if it has a correlation length of several pixels it is structure and the
geometry-versus-shading question is the right one. Built as tools/alongcorr.py: the fin's own margin geometry, the rays whose far side is
water, sampled on a uniform 0.25 degree grid at depths 0.18 to 0.32 of R, each row high-passed by removing a 6 degree moving average, then
autocorrelated along the row with lag converted to pixels.

THE ANSWER IS GRAIN, and it is not close. Five reference frames, same box and root, correlation length as the first zero crossing:

    f_004  2.69 px      f_013  0.80 px      f_020  1.88 px      f_024  1.42 px      f_030  2.39 px
    median 1.88 px, spread 0.80 to 2.69, n = 5

A fold at the lane's own nine-degree scale is 15 to 29 px of arc at three quarters of R on these fans. The measured correlation length is
an order of magnitude below that, so NOTHING AT FOLD SCALE SURVIVES IN THE REFERENCE'S INTERIOR. The energy there is compression noise,
sensor grain and the soft mottle of a translucent veil, exactly as Main's reading of the crop predicted, and no lag-8 bump appears in any
frame, so it is not an H.264 block grid either.

OURS IS FINER STILL AND DOES NOT MOVE WITH THE STRIATION: 1.45 px shipped, 1.46 px with the striation zeroed to nothing. The striation
therefore contributes nothing at all to the interior's structure, which is the same thing the depth sweep said from the other direction -
it is a rim effect.

BUT THE AMOUNT IS NOT CLEARLY DEFICIENT, and this is the part that changes the plan. The rms residual, which is the same energy the
correlation length is computed on, is 0.0276 on ours against a five-frame reference range of 0.0123 to 0.0469, median 0.0355. Ours sits
INSIDE the reference's own frame-to-frame spread. So "add mottle" would be aimed at the low end of a range we are already inside, and the
two instruments disagree about the size of the gap: 2.29 times by fineamp at this depth, 1.46 times by rms here. Neither is a settled
number and neither supports building a term on its own.

WHAT THAT LEAVES. Neither pleats nor shading contrast nor a mottle term has a clear measured deficit behind it in the interior, because
the reference's interior has no fold-scale structure to be deficient in. The difference the eye sees - a soft translucent veil against a
hard folded object - must therefore be carried by the RIBS themselves, which are visible in our fan's shading and in its silhouette, and
the silhouette is geometry, measurable with no render and no shading at all. Main's geometry-versus-shading question is the right one after
all; it is just that the interior's fine energy was never part of it.

NEXT: the fan's free edge scalloping at a MATCHED arc on both images, which scallop.py already measures and which is pure silhouette - the
pleats either cut the outline into lobes or they do not. The lane's open problem there is that the two arcs are not anatomically matched
(13 lobes over 272 degrees against 7 over 60), so the first step is a matched window, not a lobe count.

CAVEAT ON THE LENGTHS: the angular sampling is 0.18 to 0.45 px per lag, finer than the images' own pixels, so bilinear interpolation puts
a floor of about one sample under every correlation length - at most 0.45 px on the reference and 0.30 px on ours. It cannot manufacture
a 1.9 px reading, and it inflates ours LESS than the reference, so it does not account for the direction of the difference.

### THE RADIALITY ASSUMPTION FAILS, AND THE SILHOUETTE STILL GIVES TWO QUOTABLE NUMBERS (Dec 14 18:3x, Main's test)

Main's requirement before any cross-image rib density is used: count lobes in two different angular windows of the SAME frame. If the
per-degree density holds between them the ribs are radial and lobes-per-degree is the right measure; if it moves, the normalisation is
wrong and a matched window would have to be matched in radius as well as span. tools/scallop.py now takes --half and --meanoff so the
window can be placed and sized, and the two windows were 60 degrees of arc each, centred 40 degrees either side of the fan's own mean
direction, envelope 25 degrees.

IT MOVES ON BOTH IMAGES, so the normalisation is not usable.

    reference f_004   window -40: 25 lobes over 60 deg = 0.417/deg    window +40: 38 over 60 = 0.633/deg    ratio 1.52
    ours ZBASE        window -40: 29 lobes over 60 deg = 0.483/deg    window +40: 49 over 60 = 0.817/deg    ratio 1.69

Lobes per degree is stable WITHIN a window (the threshold stability check prints 25/25/25, 38/38/38, 29/29/29, 49/49/49) and moves
by half again between windows of the same image. So the count is a property of which arc you happen to sample, not of the fan, and the
ribs are not radial in the sense the normalisation needs - or the detector's lobe count is dominated by where the margin is steep
enough to resolve a fold, which amounts to the same thing for a cross-image measure. NO LOBES-PER-DEGREE COMPARISON IS QUOTED.

AND THE ATTRIBUTION IN THE OLD PAIR WAS BACKWARDS, which matters because Main's 2.4-times figure came from it. scallop.py's own header
records "13 lobes over 272 deg on ours against 7 over 60 deg on the reference": the 272 degree arc was OURS (0.048 per degree) and the
60 degree arc was the REFERENCE'S (0.117 per degree), so that pair had the reference denser, not us. At a matched window today the
direction is the other way again: reference 34 lobes over 120 degrees is 0.283 per degree, ours 47 over 120 is 0.392, ours 1.38 times
denser. The direction of this comparison has now flipped twice on the same two images, which is the strongest argument for not quoting
it at all until the margin is sampled the same way in both.

WHAT IS STABLE AND IS QUOTED. The margin's STEEPNESS, the per-ray mean of a local property with the geometry frozen and the threshold
gate off, so it is intensive and does not scale with the arc:

    reference  57.1  [53.6-60.8]      ours  22.0  [21.5-22.6]      ratio 2.60

and the sign holds in both sub-windows (reference 108.7 and 32.8, ours 23.5 and 26.3), so it is not an artefact of the window either.
OUR FAN'S FREE EDGE IS 2.6 TIMES SOFTER THAN THE REFERENCE'S. That is a real difference in how sharply the fin ends against the water.

AND THE SCALLOP DEPTH, normalised by each fin's own radial extent so the pixel scales drop out:

    reference  70.38 px over R 185.7 = 0.379 of R        ours  101.79 px over R 133.5 = 0.762 of R        ratio 2.01

Our free edge wanders TWICE as far about its own smooth envelope. That is geometry, and unlike the lobe count it is a depth rather
than a count, so it does not depend on how many folds fit in the window.

SO THE ANSWER TO GEOMETRY VERSUS SHADING IS BOTH, AND THE GEOMETRY HALF IS NOW A NUMBER. Our fan's outline is cut into a scallop that
swings twice as deep as the reference's and its edge falls 2.6 times more gently. The rib COUNT, which was the thing Main proposed to
compare, is not measurable with this instrument at an arbitrary window and must not be quoted in either direction.

### THE MARGIN DETECTOR IS NOT ON THE FIN, SO BOTH SILHOUETTE NUMBERS ARE WITHDRAWN (Dec 14 18:4x)

Before touching geometry I ran the cutout arm and then looked at where the detector is actually putting its points. The arm first:

    FT_NOCUT=1 on ours   depth 106.93 px   lobes 36   steepness 22.5 [21.9-23.2]     (shipped: 101.79, 47, 22.0 [21.5-22.6])

so the striation cutout is NOT the scallop: disabling it leaves the depth essentially unchanged and even slightly deeper, and only the
lobe count moves. The scallop is not the cutout.

THEN THE OVERLAY, which should have come before any number was quoted. scallop.py's --dump draws every margin point it accepted. On ours
the points are scattered across the whole frame - blossoms, the body's flank and outline, the caption - and on the reference they are
almost entirely ON THE BLOSSOM PETALS, with barely a handful anywhere near the fin's free edge. Both images:
/downloads/look/margin_detector_failure.png.

SO THE TWO NUMBERS REPORTED AS STABLE TWENTY MINUTES AGO ARE WITHDRAWN. The scallop depth 0.762 of R against the reference's 0.379, and
the steepness 22.0 against 57.1, are measurements of a mixture of blossom edges, body edge and fin edge along 120 degrees of rays from
the root - and the mixture is a different mixture on each image, which is why the steepness ratio was so stable across sub-windows: it
was stably measuring different things. This is the fifth failure of one shape on this lane, and the rule that catches it is already
written at the top of the record: A STATISTIC FROM AN INSTRUMENT THAT FAILED TO LOCATE THE THING IS NOT A MEASUREMENT OF THE THING. The
--dump flag existed the whole time and was not run.

WHAT SURVIVES AND WHAT IS WEAKENED. The alongcorr result - the interior's energy decorrelates in 0.80 to 2.69 px across five frames
against a fold scale of 15 to 29 px - sampled a band 0.18 to 0.32 of R inside a margin that is not the fin's on some rays, so it is
weakened in the same way but its conclusion (no fold-scale structure anywhere it looked) is not reversed by sampling the wrong edge: it
would have to have hit folds to find folds. The fineamp depth sweep is weakened more, because its class assignment depends on the same
marginal points, and the "ours is higher at the rim" reading should be treated as unconfirmed until the margin is real.

THE FIX IS ALREADY NAMED IN THIS FILE'S OWN HEADER and has never been built: grow a CONNECTED REGION from the root at the stated
threshold and take its boundary as the free edge, so a ray only has to find where that boundary lies rather than searching the whole ray
for the steepest fall. A connected region cannot leave the fin through water, and every blossom is a separate region, so the failure mode
that has now cost this lane five measurements is excluded by construction rather than by a filter applied afterwards.

NEXT: build the connected-region margin, verify it on the overlay for both images BEFORE any number is quoted, and only then re-take the
scallop depth and the steepness.

### THE CONNECTED-REGION MARGIN: ON THE SUBJECT AT LAST, AND STILL NOT THE FREE EDGE (Dec 14 18:5x)

Built as tools/margin2.py, the design scallop.py's header has named since it was written. Grow the connected bright region from the root,
take its boundary, classify every boundary segment by what lies beyond it (water / dark fish / not-water), keep only the water-facing run,
and measure the scallop depth and steepness there. Four things had to be handled and the file handles all four: the caption and the ribs are
removed before the grow by a 9 px median filter (the unfiltered image is still what every luma sample is taken from, and --dumptext writes
the mask out for inspection); the root is snapped to a bright pixel within 12 px of where it was asked to be; the "what lies beyond"
question is answered by WALKING OUTWARD until the luma settles at the water level, because a translucent fin's fade runs tens of pixels and
a fixed 6 px sample is still on the fin; and the boundary is split three ways so the body seam and the rib base are not counted as free edge.

IT IS A REAL IMPROVEMENT AND IT IS NOT ENOUGH. The overlay is /downloads/look/margin2_overlay.png. The boundary now follows the subject
instead of wandering over the frame, which is the failure that killed the gradient ridge. But two leaks remain, and both are visible:

  (1) ON OURS THE BLOSSOMS FUSE TO THE FAN. The flowers beside the fan are bright enough to pass the same threshold and they touch it, so
      the region is one object and the boundary runs around the flower cluster. The scallop depth then measures flower outlines.
  (2) ON THE REFERENCE THE REGION MEETS THE SEARCH BOX. The boundary includes a straight vertical run down the left where the region was
      clipped by the crop, and a straight edge is not a scallop. Removing the clip makes it worse rather than better: unclipped, the
      reference's region grows to 88,839 px with R 322.6 and swallows the veil, the blossoms and the bright background together, because at
      a threshold between water and peak, everything bright in that frame is connected.

SO THE NUMBERS FROM THIS INSTRUMENT ARE NOT QUOTABLE YET, and the two runs disagree with each other in the way the leaks predict: clipped,
ours reads a scallop depth of 0.205 of R and the reference 0.211; unclipped on the reference, 0.233 with an arc of 212 degrees, which is
not a fin's free edge by any reading. The near-agreement in the clipped pair is exactly the kind of coincidence that a leak produces.

THE FIX IS SPECIFIC. A box that contains the whole fin with margin on every side, so the region never touches it; boundary points within
3 px of the box edge discarded as crop artefacts rather than classified; and the chroma guard only where blossoms actually fuse, since on
ours the blossoms are measurably bluer than the fan (R-B -0.155 against -0.016) and a floor at -0.10 separates them, while on the
reference the same guard would be an unvalidated change to the object being measured. Each of those three is a construction, not a filter
applied after the fact, which is the pattern this lane keeps relearning.

WHAT THIS COSTS. The scallop depth and the steepness remain UNMEASURED, as Main has already ruled, and the fineamp depth sweep stays
unconfirmed behind them. The interior result is the only thing standing: no fold-scale structure in either fan, correlation length 0.80 to
2.69 px against a fold scale of 15 to 29 px.

### FRAME SEARCH: THE FRAMES EXIST, AND THE BOUNDARY LANDS ON THE FIN THERE (Dec 14 19:0x, Main's either/or)

Main's instruction was to answer one question before any more instrument work: does a reference frame exist where the pale fin's free edge is
against plain or dark water rather than a bright veil, or does this reference cannot be measured by a threshold region-grow at all. THE
ANSWER IS YES, THE FRAMES EXIST.

THE WHOLE SEQUENCE, LOOKED AT. /downloads/look/ref_contact_sheet.png is all fifty frames at a glance, and the sequence is not one setup but
six: a blossom-filled tank at f_001 to f_010, a pale fish against OPEN BLUE WATER at f_011 to f_027, the dark moor with white balls at f_028
to f_033, both fish in a tank at f_034 to f_039, and a dark-backed setup with white discs at f_040 to f_050. THE PALE FIN'S FREE EDGE IS
AGAINST PLAIN WATER, WITH NO BLOSSOM ANYWHERE NEAR IT, IN EVERY FRAME FROM f_021 TO f_027. That is the by-construction fix Main asked for,
and it was sitting in the sequence the whole time.

SCORED WITH NO PER-FRAME BOX AND NO HAND-PLACED ROOT, so the search cannot be steered by either (tools/framesearch.py: threshold half way
from the frame's own blue-dominant water level to its peak, largest connected bright component as the subject, each boundary point walked
outward until its luma settles, classified water / dark fish / other, and the LONGEST CONTIGUOUS water-facing run reported because a high
fraction made of scattered single points is not a free edge):

    frame   area     R     water%   longest water-facing run
    f_021   84672   283.3    96.1    319 deg
    f_024   81002   265.8    77.9    255 deg
    f_027   42741   229.0    86.6    238 deg
    f_023   56713   257.0    94.2    140 deg
    f_019   79468   386.4    91.2    354 deg   (R too large for a fish: the region is the bright background)

FIRST VERSION OF THE SCORER WAS WRONG AND IS RECORDED HERE: it thresholded at Otsu's cut, which on these frames lands at 0.42 to 0.49 while
the water's own median is 0.677, so the "bright region" it found was the water itself and every frame came back with R 330 to 625 and a 360
degree water-facing run - the whole scene, ranked as the best fin. The threshold has to sit ABOVE the water level, which is the same rule
margin2.py uses.

AND THE BOUNDARY LANDS ON THE FIN THERE. /downloads/look/candidates_overlay.png shows f_021 and f_024 with the connected-region boundary
drawn. On f_021 the cyan run follows the pale fin's free edge against plain blue water over most of its length, with the body seam amber and
correctly excluded. On f_024 the lower fin's edge is traced against water and the body is again amber. Neither frame has a blossom within
the fin's reach, which is what removes the fusion leak by construction.

WHAT REMAINS, AND IT IS A DIFFERENT PROBLEM. On these frames the region is the whole fish, so its boundary is the fish's whole silhouette:
the free edge of a fin and the outline of the body are both "water-facing" and the three-way split cannot separate them, because both have
water beyond. Isolating the FIN from the BODY inside the region is the remaining step, and it is now tractable in a way it was not on f_004:
the background is plain, so the fin's own extent can be found from its brightness and its translucency against a uniform field rather than
against a moving bright veil.

SO THE SCALLOP COMPARISON IS AVAILABLE, not unavailable - on f_021 or f_024 rather than f_004. The scallop depth and the steepness stay
unmeasured until the fin is separated from the body inside the region and the overlay is checked again.

### THE WATER TAIL IS A SETUP, NOT A PROPERTY: THE COMPRESSION FINDING DOES NOT SURVIVE (Dec 14 19:1x, Main's challenge)

Main asked which reference frames the recorded water band came from - p75 170.7, p90 207.3, glint above 220 in 5.6 per cent - and warned that
if they were from the blossom setup the band contains petals, making the compression finding a mixture.

FIRST, THE PROVENANCE, STATED PLAINLY. Those figures are NOT IN THIS LANE'S RECORD and not in this session's transcript except as Main's
own quotation: a grep of LANE-RECORD.md for 170.7, 207.3, "glint" and "water band" finds nothing, and the transcript search finds only the
message that asked about them. So I cannot say which frames produced them and I am not going to assert that they were mine. What I can say
is that 207.3 is EXACTLY the median p90 of the blossom setup measured below, which is suggestive and is not proof.

SECOND, THE MEASUREMENT, DONE ON A CONSTRUCTION RATHER THAN A REGION. tools/watertail.py takes the statistic over BLUE-DOMINANT PIXELS ONLY
(B - R > 0.06). Water on these frames has B - R about +0.19 and a pale petal is near zero or negative, so the filter cannot contain a petal,
a fish or a caption, and it needs no horizon, no band and no box. All fifty frames are then comparable on one rule, which is the thing the
contact sheet showed was missing. Values on the 0-255 scale to match the recorded figures.

    setup                              p75     p90     p99    >220
    BLOSSOM TANK f_001-f_010  (n=10)   184.7   207.3   232.1    4.7%
    PLAIN WATER f_021-f_027   (n=7)    153.4   186.4   213.5    0.5%
    OURS ZBASE                         183.0   202.9   227.1    2.4%
    all fifty frames (median)          173.3   196.0   233.4    4.7%   (p75 range 58.2 to 227.7)

THREE THINGS FOLLOW, AND THE THIRD IS THE IMPORTANT ONE.

1. The reference's own water varies enormously between setups - p75 from 58 to 228, glint from 0.0 to 25.3 per cent. A single reference water
   number is not a property of the reference; it is a property of the frame you picked.

2. The petals were not in the statistic. On blue-dominant pixels the blossom setup still reads a fat tail, but that is the water in that tank
   being genuinely brighter and more variable, not a petal leaking in. So Main's mixture diagnosis was right about the cause and the
   construction removes it: the difference survives the filter.

3. OURS MATCHES THE BLOSSOM SETUP AND IS NOWHERE NEAR THE PLAIN-WATER SETUP. p75 183.0 against 184.7 and 153.4; p90 202.9 against 207.3 and
   186.4; glint 2.4 per cent against 4.7 and 0.5. Against the setup our frame actually resembles - the blossom tank - we are inside a few
   units on p75 and p90 and low on the glint tail. Against the plain-water frames our water is far BRIGHTER than the reference's.

SO "OUR WATER'S TAIL IS COMPRESSED AGAINST THE REFERENCE'S" IS WITHDRAWN AS A GENERAL CLAIM. It is at best a statement about one setup, and
on the setup where the fin can actually be measured - f_021 to f_027 - the sign is the opposite: the reference's water there is darker and its
tail thinner than ours. A day of tail work was aimed at a comparison between our water and a water that is not the water behind the fin we
are trying to match.

WHAT THIS SETTLES AND WHAT IT LEAVES. The lane now has one claim that survives its own noise (no fold-scale structure in either fan, 0.80 to
2.69 px against a fold scale of 15 to 29 px) and no live water claim at all. Every future comparison names its SETUP and says why that one -
and for the fin that setup is f_021 to f_027, plain blue water, no blossom within reach.

### TRANSLUCENCY COORDINATE: THE OUTER BOUNDARY IS NOW ON THE FISH, THE BODY SEPARATION IS NOT (Dec 14 19:2x)

Built Main's construction as tools/translucency.py on f_021, the first frame where the fin is against plain water. Water colour W is the
median of the frame's blue-dominant pixels; the body colour B is the median of the non-water pixels furthest along the water-to-fish
direction; every pixel gets t = <p - W, B - W> / |B - W|^2, so 0 is pure water and 1 is body. Both the coordinate and the boundary are
computed on the 9 px median-filtered image, so the caption never enters the projection, and the unfiltered image supplies only the final
luma samples.

THE OUTER BOUNDARY WORKS, AND IT IS THE BEST INSTRUMENT THIS LANE HAS HAD. /downloads/look/translucency_f021.png: the cyan trace follows
the pale fish's whole silhouette against plain blue water, tightly, including the fins - 2,244 boundary points, 100 per cent of them
water-facing, no blossom, no caption, no box edge. After six failed margins this is a boundary that is actually on the fish, and it came from
changing the frame rather than the detector.

THE BODY SEPARATION DOES NOT WORK ON THIS FISH, and the numbers say why plainly:
  W [0.427 0.627 0.851]   B [0.937 0.855 0.949]   |B-W| 0.567
  tissue 101,393 px   body core (t > 0.85) 1,393 px   R 294.1 px
  translucency by distance from the body core: 0-39 px t 0.712, 39-76 t 0.549, 76-133 t 0.590, 133-198 t 0.598, 198-353 t 0.563

The coordinate does not grade: it sits between 0.55 and 0.71 everywhere and the body core is one per cent of the tissue. The magenta specks in
the overlay are all there is of it. THE CAUSE IS THE ANCHOR, not the construction: B was taken as the brightest non-water pixels, and on a
pale fish the body's brightest pixels are nearly the same colour as the fin's brightest pixels, so the line from water to body is short and
everything along it saturates. The construction needs two anchors that are genuinely different - water, and the DENSEST TISSUE, which on
this fish is better found by hue (the warm cream core) than by distance from water.

WHAT IS THEREFORE AVAILABLE AND WHAT IS NOT. Available: a trustworthy outer boundary of the fish against plain water, which is what every
margin instrument so far failed to produce. Not available: the split of that boundary into fin edge and body outline, so the scallop is still
not measurable without a mixture.

NEXT: re-anchor the coordinate on the warm core. The body of this fish is cream, its fins are a cooler translucent white, and the difference
is a hue difference rather than a distance-from-water difference, so the body anchor should be the median of the tissue pixels with the
highest R-B among the tissue, not the highest distance from water.

### TRANSLUCENCY: THE ANCHOR FIX WORKS ON THE REFERENCE, AND THE STOP CONDITION FIRES ON OURS (Dec 14 19:4x)

Main asked for the perpendicular residual beside t, for water, fin and body separately, and for a stop if the three overlap on both axes. Done,
and the answer differs between the reference and our render.

THE ANCHOR FIX. Body colour is now the median of the tissue pixels with the highest R-B - the warm cream core - instead of the pixels
furthest from the water colour. That was the one-line change and it makes the coordinate grade: on f_021 the median t falls 0.827 in the
first 12 px from the core, 0.703, 0.663, 0.636, 0.640 out to 226 px. The first version read 0.712, 0.549, 0.590, 0.598, 0.563 - flat.

THE THREE-CLASS CHECK, on the two reference frames of the plain-water setup and on our shipped frame:

    f_021   water t 0.000 [-0.011, 0.278] r 0.011 [0.000, 0.196] | body t 0.901 [0.810, 1.013] r 0.400 [0.080, 0.666]
            fin   t 0.639 [ 0.365, 0.720] r 0.459 [0.304, 0.656]   -> t overlap -0.090, residual overlap +0.353
    f_024   -> t overlap -0.093, residual overlap +0.291
    OURS    water t 0.004 [-0.096, 0.466] r 0.059 [0.014, 0.329] | body t 0.982 [0.433, 1.185] r 0.203 [0.048, 0.428]
            fin   t 0.261 [ 0.115, 0.683] r 0.197 [0.093, 0.402]   -> t overlap +0.250, residual overlap +0.309

ON THE REFERENCE THE FIN AND BODY SEPARATE ON t WITH NO OVERLAP - fin p90 0.720 against body p10 0.810 - while the residual overlaps, which
is the pattern Main predicted: the fin is NOT a blend of water and body (its residual 0.459 is as large as the body's 0.400), so t is a
DISCRIMINATOR rather than a translucency measurement, and it should be described as one. That distinction matters and is recorded.

ON OUR RENDER BOTH AXES OVERLAP, so Main's stop condition fires: the projection cannot separate our fin from our body, and I am not quoting a
fin-edge number from it. The cause is visible in the water row - our water's t runs to p90 0.466 against the reference's 0.278, so our water
and our fish are much closer in colour than theirs are, and there is no axis along which to split them.

AND A SETUP PROBLEM THAT FOLLOWS FROM THE CONTACT SHEET. Our shipped frame f_23.50 is the BLOSSOM TANK setup - it matches that setup's water
statistics - while f_021 to f_027 are the plain-water setup. So a scallop comparison between our f_23.50 and f_021 is a comparison across
setups, which is exactly what the last hour of water work established must not be done. Our build has only one setup; the reference has six.
The like-for-like path is a render of ours with the blossoms hidden (FT_NOBLOSSOM exists), so our fin's free edge is against plain water, and
then the comparison is one setup against the same setup.

WHAT THE SCALLOP READS TODAY, AND WHY IT IS NOT QUOTED. On the reference, 46.10 px = 0.157 of R over a 149 degree fin arc on f_021 and
176.22 px = 0.412 of R over 78 degrees on f_024 - a 2.6-fold disagreement between two frames of the SAME setup. Even with a working boundary
the reference's own scallop depth is not stable enough to compare against, so the number stays unmeasured until the frame choice is settled
and the arc is matched.

### SETUP-MATCHED RENDER: THE SEPARATION WORKS, AND IT EXPOSES A COLOUR DEFECT IN OUR WATER (Dec 14 19:5x)

Rendered ours with FT_NOBLOSSOM=1 - one setup against one setup, our fin's free edge against plain water, which is the first like-for-like
comparison this lane has made. md5 495ab228acca05a9ed1b975c9fcff643 against the shipped dbb4374053c6c112089efd49626b0628, so the arm acted.

HIDING THE BLOSSOMS FIXES THE SEPARATION ON OUR SIDE. Three-class check, t and the perpendicular residual:

    image                 water t p99   fin t median   body t median   fin/body t overlap   verdict
    f_021 (reference)        0.718         0.639          0.901            -0.090            separated
    f_024 (reference)        0.633         0.508          0.907            -0.093            separated
    OURS, blossoms hidden    0.413         0.153          1.013            -0.335            separated, widest gap of the four
    OURS, shipped            0.833         0.261          0.982            +0.250            OVERLAP - stop

So the shipped frame's overlap was the BLOSSOMS: with them hidden our fin and body separate more cleanly than either reference frame does. The
stop condition was real and it was caused by the setup, which is the second time today that changing the frame did what no instrument change
could.

AND IT EXPOSES THE DEFECT THAT WILL KEEP BITING. On our render the FIN's own t median is 0.153 while our water's t p99 is 0.413 - the fin sits
INSIDE the water's colour tail. On the reference the fin's median is 0.639 and 0.508 against water p99 of 0.718 and 0.633, so there the fin
sits at the top of the water's range and is connected to it only through the region grow. IN PLAIN TERMS: OUR PALE FIN IS TOO CLOSE IN COLOUR
TO OUR WATER. That is a defect in the water's colour or the fin's opacity, not in any detector, and it is the same finding as the earlier one
that our water's t reaches p90 0.466 against the reference's 0.278. Every separation method from here will fight it.

THE SCALLOP, REPORTED AS MAIN ASKED - arc length AND period count, so the comparison is amplitude per period rather than amplitude over arc:

    image                  fin-edge points   arc     scallop depth   of R    lobes   lobes/deg
    f_021                      2086          149 deg     46.10 px     0.157     80      0.54
    f_024                      3828           78 deg    176.22 px     0.412     57      0.73
    OURS, blossoms hidden      2044           46 deg    139.89 px     0.253     62      1.35

THE ARCS ARE STILL NOT MATCHED AND THE PERIOD COUNTS ARE NOT EITHER, so this is a table of three different measurements, not a comparison: 149
degrees with 80 periods, 78 with 57, 46 with 62. What it does say, and this is worth keeping, is that our fin carries 1.35 scallop periods per
degree against the reference's 0.54 and 0.73 - so if the lobe count is to be believed at all, our free edge is cut roughly twice as often per
degree as theirs. That is the same direction as the rib density reading taken at a matched window earlier (ours 0.392 per degree against the
reference's 0.283), and it is the first time two different instruments have agreed on a direction in this area.

A FLOOR CANNOT BE TUNED OUT OF THE OVERLAP. Setting the tissue floor from the water's own p99 was tried and it overcorrects: on f_021 the
water's p99 is 0.718, above the fin's p10 of 0.365, so a floor that clears the water also cuts the fin away - 17 boundary points left. The
floor stays fixed at 0.10 and the overlap is printed instead, so a frame where no floor can separate water from fin says so.

### THE OPACITY LEVER IS A CLEAN NEGATIVE, AND THE ANCHOR IS NOT STABLE UNDER FIN CHANGES (Dec 14 19:5x)

Main's direction was to raise the fin's own median so it separates from ORDINARY water - the fin sits in the dense part of our water's
distribution, not in its tail - and to report the fin's median and the water's median and p99 before and after. Arm: FT_AFADE from 0.55 to
0.90, with FT_NOBLOSSOM=1 so the setup stays matched. md5 ff74c828c310b88f004c1ae84bfb42c5 against the baseline's
495ab228acca05a9ed1b975c9fcff643, so the arm acted on the frame.

THE FIN DID NOT MOVE:

    quantity            afade 0.55    afade 0.90
    water t median         0.002         0.001
    water t p99            0.413         0.413
    fin t median           0.153         0.155
    fin t p10-p90      0.110-0.318   0.107-0.257

So the free edge's opacity is not the lever. Raising it from 0.55 to 0.90 moves the fin's median t by 0.002, which is nothing, and the water's
median and p99 do not move at all. The reason is visible in the shader: the fin's colour is not simply its albedo times alpha. The
transmission term deliberately mixes the fin toward the WATER COLOUR with position along the fin - "light through a thin fin picks up the
water's colour" - so the fin's rendered colour is pulled toward water by construction, and more opacity at the edge does not undo that. The
lever is the transmission mix, not uAFade.

AND THE ARM EXPOSED AN INSTABILITY IN THE INSTRUMENT THAT MUST BE RECORDED BEFORE ANY FURTHER NUMBER: the BODY ANCHOR MOVED WHEN THE FIN
CHANGED. Body t median went 1.013 to 0.352 and its pixel count 8,155 to 4,041, with the fin/body overlap flipping from -0.335 to +0.140. The
anchor is the top decile of R-B within the tissue, so anything that warms the fin pulls fin pixels into the "body" class and moves the
water-to-body axis itself. That makes t a RELATIVE coordinate whose zero and unit both depend on the image being measured, and it means a
comparison of t across arms is not a comparison of the same quantity unless the anchor is held fixed. Every t figure quoted so far was
computed with a per-image anchor; the within-image separations stand, and the cross-arm comparisons do not.

WHAT THAT COSTS AND WHAT IT DOES NOT. The within-image findings stand: fin and body separate on t with no overlap on both reference frames
and on our blossom-free render. The claim that our fin sits in the dense part of our water's distribution stands, since it is a within-image
statement. What does not stand is any statement of the form "the fin's t went from A to B between two arms", including this one - the fin's
median did not move, but the body anchor did, and that is a different measurement rather than a null result.

NEXT LEVER, NAMED SO IT IS NOT GUESSED AT: the transmission mix, which is the term that pulls the fin's colour toward the water. Either it
comes down, so the fin keeps more of its own cream albedo and its t rises toward the body's, or the water colour moves away from the fin. The
first is a fin change and the second is a scene change; the reference's fin sits at the top of its water's range, so the fin change is the one
that matches what the reference does.

### THE AXIS IS FIXED AND t IS COMPARABLE ACROSS IMAGES - AND OUR FIN IS A THIRD OF THE WAY OUT (Dec 14 20:0x)

Main's instruction was to stop deriving the axis from the thing being varied: anchor the ORIGIN at the water, which is most of the frame and
moved by 0.001 across a large opacity change, and fix the far end to something external and constant. Done - the far end is now the DECLARED
CREAM (1.0, 0.94, 0.88), the pale fin's own base albedo in the shader, so every image is projected onto the same water-to-cream axis. The
body's own colour is still measured but only as a LABEL for reporting; it no longer defines the coordinate.

WHAT THAT BUYS, AND THE FIRST CROSS-IMAGE NUMBER THIS LANE HAS:

    image                    water t median   fin t median [p10-p90]     fin distance from water
    f_021 (reference)            0.001         0.486 [0.371-0.573]              0.486
    f_024 (reference)            0.000         0.568 [0.438-0.702]              0.568
    OURS, blossoms hidden        0.000         0.153 [0.107-0.252]              0.153
    OURS, shipped                0.005         0.220 [0.110-0.520]              0.220

OUR FIN SITS AT 0.153 TO 0.220 ALONG THE WATER-TO-CREAM AXIS AGAINST THE REFERENCE'S 0.486 AND 0.568 - between a third and a half as far
from the water as the reference's fin is. That is the defect Main identified, now as a number that can be compared across images and against
which a fix can be judged. It also shows the blossoms cost us fin/water contrast as well as the separation: 0.153 with them hidden against
0.220 with them in, so the bright canopy behind the fin is pulling its rendered colour toward water.

AND THE FIXED AXIS EXPOSES THAT THE EARLIER SEPARATION WAS PARTLY CIRCULAR. With the axis ending at the body, body t was 1.0 by
construction and fin t 0.64, so "no overlap" was guaranteed by the definition of the axis rather than discovered by it. On the fixed axis the
body LABEL sits at 0.349 to 0.733 and the fin at 0.153 to 0.568, and they OVERLAP on four of the five images. So the fin/body split that the
last three units leaned on was an artefact of anchoring the axis on the body, and the honest statement is that t separates water from tissue
cleanly and does not separate fin from body. The fin-edge scallop figures that depended on that split are therefore not quotable either, and
the ones from the previous entry are withdrawn.

WHAT STANDS NOW, STATED AT ITS TRUE WIDTH. The instrument that survives is: a water origin, a declared cream direction, and a per-pixel
distance along it that is comparable across images. It measures how far a pixel's colour has moved from water toward cream, and it separates
water from tissue cleanly on every frame tried. It does not separate fin from body, and no scallop number has been produced by a method that
does. The lane's only other standing result is the interior one - no fold-scale structure in either fan, 0.80 to 2.69 px against a fold scale
of 15 to 29 px.

NEXT, and it follows directly: the fin's colour distance is the number to move, from 0.153 toward 0.49-0.57, and the transmission term is the
mechanism that holds it down. The measurement to judge any fix is this table, not an overlay.

### THE FIN'S COLOUR DISTANCE DEPENDS ON WHICH PART OF THE FIN, AND THE WATER IS THE CLEANER DIFFERENCE (Dec 14 20:1x)

Before running the transmission arm, the target itself was checked, and it does not hold up as a single number. The 0.153 quoted in the last two
entries is not a property of our fin; it is a property of the TISSUE FLOOR, because that floor decides whether the class is the fin's bright
body or its dim translucent outer fade.

FIN t AT FIVE FLOORS, where the floor runs from the water's own luma p99 (f 0.0) up to the frame's p99.5 (f 0.8):

    image            water luma   f0.0        f0.2        f0.4        f0.6        f0.8
    f_021 (ref)        0.601      0.614       0.627       0.635       0.653       0.693
    f_024 (ref)        0.601      0.758       0.779       0.798       0.823       0.837
    OURS, noblo        0.683      0.667       0.853       0.895       0.913       0.997
    OURS, shipped      0.687      0.774       0.844       0.927       0.983       1.074

ON A LUMA FLOOR OUR FIN SITS AT 0.667 AGAINST THE REFERENCE'S 0.614 AND 0.758 - INSIDE their range. On the t-floor used in the previous two
entries it sat at 0.153 against 0.486 and 0.568. Both are correct measurements of different parts of the fin: the bright body is as far from
water on our side as on theirs, and the dim translucent fade is much closer. So "our fin's colour distance" is not one number, the comparison
of 0.153 against 0.486 is withdrawn, and the transmission arm would have been aimed at a quantity that moves with an arbitrary cut.

WHAT IS FLOOR-INDEPENDENT AND IS THE LARGER DIFFERENCE: THE WATER. Median water luma is 0.601 on both reference frames and 0.683 on ours with
the blossoms hidden, 0.687 shipped - our water is 0.08 brighter in luma and 0.22 brighter in red (0.643 against 0.427 in mean R). That is a
scene difference with no cut in it anywhere, and it is the most likely single cause of our fin reading as less distinct from its water: the
same fin against a brighter water has less contrast to give.

SO THE NEXT UNIT IS AIMED AT THE WATER, NOT THE FIN, and the reason is that the water difference is unambiguous while the fin difference is
not. That reverses the previous entry's recommendation, which was to lower the fin's transmission toward its own cream; the evidence for that
recommendation was the t-floor number that has now been shown to be a function of the floor.

RECORDED AS THE PATTERN OF THE DAY, SIXTH INSTANCE: a number was quoted (0.153 against 0.486) whose value was set by a threshold the operator
chose, and the choice was not stated beside it. The rule that catches it is the one this lane keeps rediscovering - quote the cut with the
number, and if the number moves when the cut moves, it is not a measurement of the object.

### MAIN'S CONSTANT-RESIDUAL PREDICTION IS TESTABLE AND FALSE, AND THE RESIDUAL TRACKS THE SETUP (Dec 14 20:2x)

Main predicted, before the arm, that if the perpendicular component is a constant it should stay near 0.092 and the angle should fall out of the
arithmetic - atan(0.092/0.49) = 10.6 degrees, inside the reference's band. Tested on the luma floor, where the fin class is stable, over five
images including one from a different setup:

    image            fin t   residual   angle off the axis   water luma
    f_021 (ref)      0.614     0.120         11.0 deg          0.601
    f_024 (ref)      0.758     0.117          8.8 deg          0.601
    f_013 (ref)      0.871     0.282         17.9 deg          0.682
    OURS, noblo      0.667     0.252         20.7 deg          0.683
    OURS, shipped    0.774     0.289         20.5 deg          0.687

THE RESIDUAL IS NOT CONSTANT. It is 0.117 to 0.120 on the two plain-water reference frames and 0.252 to 0.289 on ours - it more than doubles -
so the simple two-component model of a fixed offset plus a variable cream content does not hold. The angle does not fall out of t alone.

AND IT TRACKS THE SETUP RATHER THAN THE MATERIAL: f_013 is a REFERENCE frame, and on the same fin with the same pipeline it reads a residual of
0.282 and 17.9 degrees, which is our side's range, not the reference's. f_013 is a BLOSSOM-SETUP frame - water luma 0.682, the same as ours at
0.683 and 0.687, against 0.601 on the two plain-water frames. So the residual rises with the water's brightness across images from BOTH sides,
and the split is by setup, not by which build the frame came from.

WHAT THAT LEAVES, AND IT IS THE SAME CONCLUSION AS THE PREVIOUS ENTRY FROM A SECOND DIRECTION: the one quantity in this whole family that is not a
function of a chosen cut and not a function of which part of the fin was selected is the WATER ITSELF, and our water is 0.08 brighter in luma and
0.22 brighter in red than the plain-water reference frames. Both the fin's low on-axis distance and its large off-axis residual are consistent
with that single difference.

The floor-dependence and the setup-dependence together mean t and the residual are descriptive of a frame and not comparable between builds
until the water matches. The next unit is the water.

### FIN t AS A DISTRIBUTION, AND THE SETUP-MATCHED ANSWER (Dec 14 20:3x)

Main's second instruction: the median is not a measurement when it moves from 0.153 to 0.997 with the cut, so compare DISTRIBUTIONS. Fin t quantiles
on a stated luma floor (water luma p99), blossom-free where stated:

    image                     n      p10     p50     p90     span p10-p90   p5-p95
    f_021  (plain water)     3773   0.572   0.614   0.676      0.104         0.142
    f_024  (plain water)    10247   0.704   0.758   0.866      0.162         0.301
    f_013  (BLOSSOM setup)   6047   0.801   0.871   0.993      0.192         0.284
    f_004  (BLOSSOM setup)  11763   0.846   0.912   1.050      0.204         0.246
    OURS shipped             2251   0.660   0.774   0.919      0.259         0.353
    OURS, blossoms hidden    3402   0.363   0.667   1.004      0.641         0.716

THE SETUP-MATCHED COMPARISON IS OURS AGAINST f_013 AND f_004, and it does not collapse into the water question:
  our fin's median is 0.774 against their 0.871 and 0.912 - LOWER by 0.10 to 0.14, so our fin carries less cream along the axis in the same tank;
  our span is 0.259 against their 0.192 and 0.204 - WIDER by 1.3 times, so our fin's gradient across its own surface covers MORE range, not less.
So the shape is not the same distribution shifted. Our fin is at once slightly less cream on average and more variable across its surface.

AND THE WATER IS ALREADY RIGHT FOR THIS BUILD. Our shipped water luma is 0.687 against f_013's 0.682, a gap of 0.005, and against f_004's
0.831+... the blossom-setup frames are the ones this build is a picture of. The 0.082 gap is against f_021 and f_024, which are the PLAIN-WATER
frames - a setup our build is not in. So the water arm is not run: moving our water toward 0.601 would take it away from the setup it actually
resembles. Measurability and like-for-like are different axes and they came apart here: f_021 to f_027 are where the fin's EDGE can be measured,
and the blossom frames are where its COLOUR should be matched.

THE PRODUCT QUESTION IS THEREFORE ANSWERED BY THE EVIDENCE AND NOT BY TASTE: this build is the blossom tank. Our water matches that setup to
0.005, the shipped frame has the canopy, and the lane's whole visual target has been that tank since the first frame comparison. The plain-water
frames stay as the fin-edge measuring instrument and are not a colour target.

WHAT REMAINS AS THE FIN'S OWN DEFECT, setup-matched and cut-stated: median 0.10 to 0.14 low, span 1.3 times wide. Those are two different faults
and they need two different terms - one that adds cream, one that narrows the spread - and neither is the water.

### PREDICTION WRITTEN BEFORE THE ARM: THE TRANSMISSION TERM, AIMED AT THE THIN EDGE (Dec 14 20:4x)

Main's reading of the quantile gaps - p10 0.14 to 0.19 below, p50 0.10 to 0.14, p90 0.07 to 0.13, setup-matched against f_013 and f_004 - is that the
deficit is ONE fault concentrated at the dim end, where the fin is thinnest, and that the wide span is a consequence of the low quantiles falling away
faster than the high ones rather than a second independent fault. The thin edge is exactly where the transmission term works, so the term comes back
aimed there rather than at the fin as a whole.

ARM: FT_FANTRANS=1, the shipped-off transmission term, which mixes the fin toward near-white (0.98, 0.97, 0.96) by up to 0.55 from vB 0.35 outward.
On our water (0.647, 0.682, 0.851) that near-white sits at t about 1.02, so the term raises t at the thin end and barely touches the base.

PREDICTION, stated before the render:
  p10 rises by about 0.14, from 0.660 to about 0.80
  p90 rises by about 0.07, from 0.919 to about 0.99
  span p10-p90 NARROWS from 0.259 to about 0.19, which is f_013's 0.192 to within rounding
  median rises to about 0.87, matching f_013's 0.871

THE INFORMATIVE FAILURE: if p10 and p90 rise by the SAME amount, the span stays near 0.26, the term is a uniform brightener rather than an edge effect,
and the target is the fin's ALBEDO rather than its transmission. That failure is worth as much as the success, and it is the reason the prediction is a
relationship between two quantiles rather than a single number.

A FALSIFIER ON INDEPENDENCE WOULD HAVE VETOED THIS. The previous arm's test - "move the number you aimed at while leaving the other inside its current
spread" - assumes two independent faults, and it would reject the correct fix for one coupled fault precisely because the right change moves both
numbers. That is the second well-formed falsifier today that would have vetoed the right answer, which is worth naming: a falsifier built on an
assumption of independence is a veto against any coupled mechanism.

### THE TRANSMISSION ARM: PREDICTION FAILED, AND THE FAILURE IS THAT THE INSTRUMENT CANNOT SEE THE REGION THE TERM ACTS ON (Dec 14 20:5x)

ARM RESULT: FT_FANTRANS=1, md5 4ef36404b7837504a9ead3591844936e against the shipped dbb4374053c6c112089efd49626b0628.

    image            n      p10     p50     p90    span
    shipped        2251   0.660   0.774   0.919   0.259
    FT_FANTRANS=1  2017   0.667   0.777   0.918   0.252
    f_013 (ref)    6047   0.801   0.871   0.993   0.192

THE PREDICTION WAS p10 +0.14, p90 +0.07, span narrowing to 0.19. Observed: p10 +0.007, p90 -0.001, span 0.252. NEITHER THE SUCCESS CASE NOR THE STATED
INFORMATIVE FAILURE (a uniform brightening, which would have kept the span and pointed at albedo). A third outcome: essentially nothing moved.

THE TERM DOES ACT, AND WHERE IT ACTS IS THE POINT. Differencing the two frames: 10,338 pixels changed by more than 2/255, 2.74 per cent of the frame, in a
bbox of x 141-356 and y 190-407 - the pale fan - with mean t 0.676 against a frame mean of 0.006, and luma 0.851 to 0.878. So the transmission term is
brightening the fan by about 0.027 in luma over ten thousand pixels.

AND THE MEASURED FIN CLASS CANNOT SEE IT. The class is defined as tissue above the WATER'S LUMA p99, and the pixels the term brightens are, by
construction, the ones that were below that floor - the dim translucent part of the fin, which is exactly where Main located the deficit. The
instrument and the mechanism are aimed at different parts of the same fin: the term works on the thin edge, the class excludes the thin edge.

That is the third well-formed prediction today that a wrong instrument invalidated rather than the mechanism. It also means the arm is NOT evidence
that the transmission term is the wrong lever - it is evidence that the class definition cannot test it. The next step is a fin class defined by
something other than luma: distance from the body along the fin, or the t coordinate itself with the water end anchored, so the thin edge is inside
the class it is supposed to be measured in.

NOT DONE AND NOT CLAIMED: no statement about whether the transmission term is right or wrong. The arm moved the frame, moved the right pixels, and the
measurement was blind to them.

### THE GEODESIC CLASS SEES WHAT THE LUMA CLASS COULD NOT, AND IT SAYS THE TERM'S SHAPE IS WRONG (Dec 14 21:1x)

Built Main's specification as tools/finclass.py: the tissue mask is grown from the body so the thin edge is inside it by construction, the distance is
GEODESIC - counted in steps along the mask, not across the picture, so foreshortening does not compress it - and the class boundary is a fraction of the
fin's own maximum geodesic depth. Nothing in the class uses colour, luma or t, so it is independent of every quantity it measures.

THE TERM DOES MOVE THE OUTER SHELL, and the luma class was blind to it exactly as diagnosed:

    image              shell            p10     p50     p90    span
    shipped            whole fin       0.787   0.921   1.084   0.297
    shipped            outer (>0.7)    0.722   0.827   0.992   0.270
    FT_FANTRANS=0.55   whole fin       0.780   0.917   1.081   0.301
    FT_FANTRANS=0.55   outer (>0.7)    0.773   0.938   1.098   0.324
    f_013 (ref)        whole fin       0.831   0.929   1.059   0.229
    f_004 (ref)        whole fin       0.870   0.915   1.021   0.152
    f_004 (ref)        outer (>0.7)    0.911   0.944   0.963   0.052

The arm lifts the outer shell by 0.051 at p10, 0.111 at p50 and 0.106 at p90. So the mechanism reaches the thin edge and the earlier null was the class,
not the term.

BUT THE SHAPE IS WRONG, and this is the result that matters. Main's prediction was p10 +0.14 and p90 +0.07 - a change concentrated at the dim end, which
would narrow the span toward the reference's. OBSERVED IS THE OPPOSITE: p10 +0.051 and p90 +0.106, so the term lifts the BRIGHT part twice as much as the
dim part and WIDENS the outer span from 0.270 to 0.324. It is a brightener that sharpens the gradient rather than flattening it.

AND THE REFERENCE'S THIN EDGE IS NEARLY UNIFORM: f_004's outer shell has p10 0.911, p50 0.944, p90 0.963 - a span of 0.052 against our 0.270, five times
narrower. So the reference's thin edge is one even cream and ours is a patchy gradient, and no amount of brightening converts one into the other. The
deficit is not that our thin edge is too dark on average; it is that it is not even.

WHAT THIS MEANS FOR THE NEXT UNIT: the transmission amplitude sweep Main asked for would now measure how much of the wrong shape can be added, so it is
worth one point rather than three - the shape finding is the informative one and it comes before the amplitude question. The target is a term that
flattens the outer shell toward uniformity, which is a different kind of term: it has to act on the variation across the thin edge, not on its level.

### OUR OUTER SHELL'S VARIANCE IS NOISE AND THE REFERENCE'S IS STRUCTURE; AND THE TERM'S SHAPE SURVIVES 2x AMPLITUDE (Dec 14 21:2x)

TWO MEASUREMENTS, BOTH OF WHICH MAIN ASKED FOR.

(1) THE ALONGCORR MEASURE ON THE OUTER SHELL - is our patchiness structure or noise? Same high-pass and autocorrelation as before, restricted to the
geodesic shell (depth > 0.7 of the fin's maximum), along horizontal runs inside the mask:

    image              shell px   rows   correlation length   ac[1]    ac[2]    ac[3]
    OURS shipped         1689      11        1.79 px        +0.425   -0.114   -0.173
    OURS ftrans 0.55     1769      21        2.50 px        +0.727   +0.220   -0.224
    ref f_004             313       6        3.39 px        +0.716   +0.395   +0.102
    ref f_013             116       0         unusable (no run long enough)

OUR OUTER SHELL DECORRELATES IN 1.79 px - the noise end of Main's criterion, one to two pixels - while the reference's decorrelates in 3.39 px, the
structure end. So our thin edge's patchiness is NOISE, NOT GEOMETRY, and the fix is sampling rather than pleats. CAVEAT, stated because the sample is
small: 11 rows on our side and 6 on the reference's, and the reference's shell is only 313 px. The direction is clear and the margin is 1.9x, but the
reference's length rests on six scanlines.

(2) THE ONE-POINT SWEEP AT TWICE THE AMPLITUDE - is the shape amplitude-invariant? FT_FANTRANS=1.10, md5 b9953717702cf8aeaf0d61c3e3428416:

    arm                  outer p10   outer p50   outer p90   outer span   outer px
    shipped                 0.722       0.827       0.992       0.270        1689
    ftrans 0.55             0.773       0.938       1.098       0.324        1769
    ftrans 1.10             0.701       0.849       0.944       0.243        2817

THE p10-BELOW-p90 PATTERN PERSISTS AT DOUBLE THE AMPLITUDE, so the mechanism is the wrong shape at any amplitude and can be dropped. That is the
answer the sweep was for.

BUT THE CLASS MOVED BETWEEN ARMS and that must be said with the numbers: the outer shell grew from 1,769 to 2,817 px because the tissue mask is grown
from a LUMA floor and the term changes luma, so brightening the fin pulled more pixels into the mask and the class moved with the very thing it was
measuring. This is the SAME failure as the body anchor moving under the opacity arm, and it is the reason the 1.10 row reads LOWER than the 0.55 row
rather than higher: it is measuring a different, larger shell. The shape conclusion survives because the p10-below-p90 pattern holds in all three
rows, but the amplitude comparison does not.

THE CLASS MUST BE BUILT FROM SOMETHING THE ARM CANNOT MOVE. A geodesic distance is pose-independent, but the MASK it is computed on is not arm-independent
while that mask comes from luma. The next version has to seed the tissue from a region whose definition does not depend on the quantity under test -
candidate: the fin's own alpha or the mesh's own extent, both of which exist on our side and not on the reference's, which means the class will have to
be defined differently on each side and that difference stated.

### THE GENEROUS-REGION RE-MEASURE DISSOLVES THE NOISE-VS-STRUCTURE SPLIT (Dec 14 21:3x, Main's caveat fix)

The 1.79 px against 3.39 px reading rested on 11 rows and 6 rows. Main's fix was to measure on a generous region - anything clearly in the thin half -
purely to get scanlines, since decorrelation length is a property of the image and not of the class. Four shell depths on four images:

    image        depth>0.70            depth>0.50            depth>0.35            depth>0.20
    OURS         1.79 px (11 rows)     2.67 px (96 rows)     2.92 px (131 rows)    2.93 px (152 rows)
    ref f_004    3.39 px ( 6 rows)     3.22 px (17 rows)     3.22 px ( 17 rows)    2.88 px ( 25 rows)
    ref f_020    3.40 px ( 1 row)      2.70 px (17 rows)     2.71 px ( 31 rows)    3.15 px ( 46 rows)
    ref f_013    unusable              0 rows                0 rows                3.90 px (  6 rows)

THE GAP COLLAPSES. At the strictest shell ours read 1.79 against the reference's 3.39, a factor of 1.9, which is what made "ours is noise, theirs is
structure" look like a finding. With enough rows to measure it - 96 to 152 on our side, 17 to 46 on the reference's - ours settles at 2.67 to 2.93 and
the reference at 2.70 to 3.22. THE TWO INTERVALS OVERLAP AND THE DIFFERENCE IS ABOUT TEN PER CENT, NOT NINETY.

SO "OUR THIN EDGE'S PATCHINESS IS NOISE AND THE REFERENCE'S IS STRUCTURE" IS WITHDRAWN. Both fans' fine structure decorrelates in about three pixels,
which is at the fine end of the scale and is neither clearly noise nor clearly fold-scale structure - a nine-degree fold at these radii would be 15 to 29
px, and both are an order below that, so neither frame has fold-scale structure in its thin edge. The 1.9x was a small-sample artefact of the strictest
shell, and the caveat Main told me to fix rather than carry is what exposed it.

WHAT IS LEFT OF THE THIN-EDGE DIFFERENCE: the SPAN. f_004's outer shell is 0.052 wide against our 0.270 - a five-fold difference in how much the thin
edge varies - at the SAME spatial scale of about three pixels. So the reference's thin edge and ours carry structure of the same grain, and ours carries
it at five times the amplitude. That is a statement about amplitude at a fixed spatial scale, which is a far more ordinary defect than the qualitative
"noise against structure" it replaces, and it is measurable.

RECORDED AS THE PATTERN'S SEVENTH INSTANCE, and the cleanest: a number with a stated sample size was believed, the sample size was raised on Main's
insistence, and the effect shrank by a factor of four. The rule that catches it is the one already at the top of this record - a criterion is quoted with
its sample size in the same sentence - and this is what it is for.

### THE FROZEN EDGE BAND ON BOTH AXES: THE DEPTH-DEPENDENCE CONTRAST DOES NOT SURVIVE EITHER (Dec 14 21:4x)

Main's reading was that the reference's correlation length is flat across depth while ours rises, so the two fans differ qualitatively even where their
values overlap, and that a term aimed at amplitude would be aimed at the wrong scale. Built tools/edgeband.py to test it properly: the outermost band is
computed ONCE per image and frozen to disk, so every arm reuses the same mask, and the correlation is measured along BOTH axes because a thin curved
strip gives few horizontal scanlines.

    depth > 0.70   ours   1.79 px (11 h-runs)   5.08 px (12 v-runs)
                   f_004  3.39 px ( 6 h-runs)   NO VERTICAL RUNS
                   f_020  3.40 px ( 1 h-run)    NO VERTICAL RUNS
    depth > 0.50   ours   2.67 px (96 h)        3.00 px (110 v)
                   f_004  3.22 px (17 h)        3.14 px (10 v)
                   f_020  2.70 px (17 h)        2.59 px (22 v)
    depth > 0.35   ours   2.92 px (131 h)       2.93 px (190 v)
                   f_004  3.22 px (17 h)        3.23 px (16 v)
                   f_020  2.71 px (31 h)        2.78 px (35 v)

THREE THINGS FOLLOW, AND TOGETHER THEY DISSOLVE THE CONTRAST.

1. THE OUTERMOST BAND CANNOT BE MEASURED ON THE REFERENCE AT ALL. At depth 0.70 the band is 313 px on f_004 with six horizontal runs and ZERO vertical
   runs, and 340 px on f_020 with ONE. The geometry does not allow it: the reference's outermost strip is a few pixels wide. So the single row where ours
   looks qualitatively different - 1.79 against 5.08, strongly anisotropic - is the one row the reference cannot produce a comparable number for.

2. WHERE BOTH AXES HAVE ENOUGH RUNS, EVERYTHING AGREES WITHIN HALF A PIXEL, and each image is isotropic: ours 2.67 to 2.93, f_004 3.22 to 3.23, f_020
   2.70 to 2.78, horizontal against vertical within 0.1 on every image.

3. THE REFERENCE IS NOT FLAT ACROSS DEPTH EITHER. f_020's horizontal length FALLS from 3.40 at the outer band to 2.70 at 0.50, the same direction ours
   moves, and f_004 sits 0.5 px above f_020 at the same depth - as large a difference as the one between builds.

SO "THE REFERENCE IS FLAT AND OURS RISES" IS WITHDRAWN, along with the inference that an amplitude term would be aimed at the wrong scale. The measurement
supports a narrower statement: at depths where both sides can be measured, the fine structure in these fans decorrelates in 2.6 to 3.2 px, isotropic,
with frame-to-frame differences as large as build-to-build ones, and an order of magnitude below any fold scale. Nothing here identifies a scale
difference to aim at, and nothing here justifies aiming an amplitude term either.

WHAT THIS LEAVES THE LANE: one standing result, unchanged - no fold-scale structure in either fan. Every other number in this stretch has been withdrawn
by raising its sample or by changing its class, which is the day's pattern working as intended rather than the day being wasted.

### THE EDGE/BODY TEST: THE FIVE-FOLD EDGE SPAN IS FRAME-TO-FRAME NOISE INSIDE THE REFERENCE (Dec 14 21:5x, Main's matched-set test)

Main's requirement before aiming anything at the thin edge's span: measure the span in the BODY of each image as well, and report the edge/body ratio, because
a five-fold edge span is only evidence of an EDGE defect if the edge is unusual relative to its own image. Done, with pixel counts beside every span:

    image       fin interior 0.2-0.5        fin outer >0.7            body core                 edge/body
    OURS        6683 px  span 0.271          1689 px  span 0.270       240 px  span 0.098         2.76
    ref f_004    501 px  span 0.075           313 px  span 0.052      1398 px  span 0.077         0.68
    ref f_020    901 px  span 0.195           340 px  span 0.288      1514 px  span 0.086         3.35

THE EDGE/BODY RATIO DOES NOT IDENTIFY AN EDGE DEFECT, because THE REFERENCE'S OWN TWO FRAMES DISAGREE ON IT BY A FACTOR OF FIVE: f_004 is 0.68 and f_020 is
3.35. Ours, at 2.76, sits BETWEEN them. And on the edge span itself ours (0.270) is within seven per cent of f_020 (0.288) and five times f_004 (0.052).

SO THE "FIVE-FOLD SPAN DIFFERENCE AT THE THIN EDGE" IS WITHDRAWN. It compared our edge against ONE reference frame whose own sibling differs from it by 5.5
times on the same quantity, which makes the five-fold a frame-to-frame difference inside the reference rather than a difference between the reference and
this build. That is the same defect as the earlier withdrawn comparison against a single frame, arriving through a different door.

This is what Main's test was for and it did its job before a build was spent on it. It also settles the question in neither of the two ways the test
anticipated: the defect is not edge-specific (our ratio is not an outlier) and it is not global contrast either (the reference's ratio is not stable) - the
reference simply does not have a stable ratio to compare against at n = 2 frames.

WHAT THE LANE NOW HAS, STATED COMPLETELY. One standing result: at depths where both sides can be measured, the fine structure in these fans decorrelates in
2.6 to 3.2 px, isotropic, frame-to-frame differences as large as build-to-build ones, an order of magnitude below any fold scale. And one open question
that is not a measurement: the reference's own frames disagree with each other by 5.5 times on the thin edge's variation, so before any edge term is built
the reference's frame-to-frame spread on that quantity has to be measured across more frames - not two - or no target can be defined.

THE LESSON, AND IT IS THE DAY'S PATTERN IN ITS FINAL FORM: every quantity this lane has tried to compare has turned out to need a matched set on BOTH sides
before it can be compared at all, and each time the missing matched set was supplied the effect shrank or reversed.

### THE EDGE SPAN ACROSS THE BLOSSOM SETUP: NO TARGET, AND A FLAW FOUND IN THE STANDING RESULT (Dec 14 22:0x)

THE DISTRIBUTION, every frame in the blossom setup that could be measured, sorted by edge span, with pixel counts and horizontal run counts, no mean:

    frame    edge span   edge px   runs   body span   body px   edge/body
    f_004       0.052      313       6      0.077      1398      0.68
    f_009       0.074      617       0      0.056      1402      1.33
    f_007       0.085      675      11      0.105       715      0.81
    f_002       0.121      519       0      0.255      1048      0.47
    f_010       0.140      354       2      0.123       818      1.13
    f_005       0.171      636       5      0.044      1186      3.88
    f_006       0.181     1284      14      0.032      1368      5.72
    f_001       0.232      417       5      0.146       463      1.59
    OURS        0.270     1689      11      0.098       240      2.76

THE REFERENCE'S OWN EDGE SPAN RUNS 0.052 TO 0.232 ACROSS EIGHT FRAMES OF ONE SETUP - a spread of 4.5 times - and the edge/body ratio runs 0.47 to 5.72,
a spread of twelve. Ours at 0.270 is the largest value in the set but only 16 per cent above the reference's own maximum (f_001 at 0.232), and our ratio
2.76 sits inside their range. SO THE THIN EDGE HAS NO TARGET: the frame-to-frame spread inside the reference is four times the gap between our value and
their largest. No mean is quoted and none should be: the set is not unimodal and its mean would be a value no frame holds.

AND A FLAW IN THE LANE'S ONLY STANDING RESULT, found while checking this. The alongcorr high-pass is a 6 degree moving average, and 6 degrees is a
different number of PIXELS on the two images - about 11 px at the reference's radius and about 7 px on ours - because the two fans are different sizes in
their frames. The fold scale is 15 to 29 px. A 7 to 11 px moving average sits right at that scale, so it removes much of the very structure the result
claims is absent, and it removes MORE on our side than on the reference's. "No fold-scale structure in either fan" is therefore not safe until it is
re-run with the high-pass expressed so that it is the same angular width on both, and wider than the fold scale.

That is the honest state: the one number the lane was resting on has a scale confound in its high-pass, and the ribs visible in our fan at fold scale are
exactly what that window would have removed.

### THE MATCHED-WINDOW GATE: OURS AND THE REFERENCE HAVE THE SAME ANGULAR STRUCTURE, SO THERE IS NO TARGET HERE (Dec 14 22:1x)

Main's correction was that one angular width cannot match two fans of different size - a window wide enough to clear the fold scale on the small fan is
wider than the fold scale on the large one - so the match has to be made by construction. tools/foldgate.py does that: the fan's radial extent is resampled
to 200 px on every image, the profile is taken at 0.75 of that (150 px, so identical on every image), at 0.25 degree steps (0.65 px of arc, identical), and
high-passed with ONE 70 px window, about three times the fold period, so the fold passes at 82 per cent instead of being smoothed away. Stated before the
run: resample radius 200 px, profile radius 150 px, step 0.65 px, window 70 px, 9 degree fold = 23.6 px on every image.

RESULTS, and the autocorrelation is read at several lags because the first reading of it was wrong:

    image       first zero   ac at 24 px   ac at 40 px   ac at 48 px   first positive peak
    OURS          13.7 px       -0.30         -0.13         +0.05         58 px, +0.20
    ref f_004     15.1 px       -0.44         -0.26         -0.07         67 px, +0.12
    ref f_013     17.0 px       -0.29         -0.10         -0.04         50 px, -0.04
    ref f_020     13.7 px       -0.42         -0.06         +0.05         48 px, +0.05

THE CRITERION I WROTE BEFORE LOOKING WAS MIS-SPECIFIED and must be recorded as such: it asked for a POSITIVE autocorrelation at the fold period as the mark
of fold structure, and a periodic profile gives a NEGATIVE value at its half-period, which is what all four show. So the formal verdict it printed - ABSENT
for all four - is not the right reading of its own numbers.

THE RIGHT READING IS THAT OURS AND THE REFERENCE ARE ALIKE ON EVERY LAG. First zero 13.7 px against 13.7 to 17.0; the anti-correlation at 24 px -0.30
against -0.29 to -0.44; the first positive peak at 58 px against 48 to 67. There is no measure on this profile that separates our fan from theirs, and
therefore NO FOLD-SCALE TARGET EXISTS. Whatever makes our fan read as a hard pleated object in a crop is not the angular structure of the profile at three
quarters of its radius.

WHAT THAT MEANS FOR THE BUILD. The gate has done its job and the answer is negative: there is nothing here to reduce. So the next unit is the frame
comparison, with the defect named in one sentence before a shader is touched, and with the knowledge that the rib difference, if it is real, lives
somewhere this instrument did not look - another radius, the silhouette, or the contrast between rib and gap rather than their angular arrangement.

### THE INNER-THIRD SENTENCE TESTED: "NO RIDGE PATTERN AT ALL" IS WRONG, THE CONTRAST IS HALVED (Dec 14 22:2x)

The defect sentence taken from looking was: at the fan's inner third, our fan shows a bright pleated ridge pattern against a darker membrane while the
reference at the same place shows an even translucent sheet with no ridge pattern at all. Main's constraint was to measure the rib-to-membrane contrast on
both at the same resampled scale before spending the unit, because "none at all" and "lower contrast" are different defects with different fixes.

Measured at 0.30 of the fan's radius on the 200 px resampled images, angular profile at 0.25 degree steps, so both are at the same place and the same scale:

    image       p10     p50     p90     rib/gap   Michelson
    OURS       0.901   0.937   1.000     1.11       0.052
    REF f_013  0.908   0.929   0.958     1.05       0.026

THE STRONG FORM OF THE SENTENCE IS WRONG. The reference's inner third is not featureless: its Michelson contrast is 0.026, exactly HALF ours at 0.052. So
the defect is CONTRAST REDUCTION, not rib removal, and by Main's own rule that is the branch that says reduce rather than remove. The eye reads 0.026 as
"an even sheet" and 0.052 as "a pleated ridge pattern", which is why the sentence came out the way it did - but a factor of two is a different fix from a
factor of infinity.

ALSO RECORDED, AND IT LIMITS THE CROP: the crop is centred at 0.30 R along the fan's mean direction, and on our frame that centre falls partly on the
body's smooth pink mass rather than on the fan's ribs, so the side-by-side may not be comparing like with like. The numbers above are taken on the same
radius and the same angular span on both, so they are not affected by the crop's centring; the crop is illustration and Main is judging it as such.

THE PRE-REGISTRATION LESSON, in the form Main asked for. The foldgate criterion was written before looking and was still useless, because it specified the
wrong SIGN of the statistic: a periodic profile is anti-correlated at its half-period, so a criterion demanding a positive autocorrelation at the fold
period could only ever return ABSENT - on any image, including one with perfect folds. Pre-registration made it wrong on time rather than wrong after the
fact, which is not the same as right. THE RULE: a criterion has to be run against a case whose answer is already known - a synthetic profile with a stated
period, or an image where the structure is obvious to the eye - before it is used to judge anything.

### THE INNER-THIRD TARGET DIES TOO: OURS IS AT THE LOW END OF THE REFERENCE'S OWN SPREAD (Dec 14 22:3x)

Main's control before the build: measure Michelson at the outer third as well, on both, at the same resampled scale, because a term that halves only the
inner third is wrong if the outer third is also off. Done, and extended to every frame in the setup rather than the two that were to hand:

    frame    inner 0.30R   outer 0.80R
    f_005      0.025        0.126
    f_003      0.033        0.179
    f_001      0.035        0.159
    f_004      0.040        0.141
    f_007      0.042        0.147
    OURS       0.052        0.141
    f_006      0.118        0.062
    f_008      0.118        0.126
    f_002      0.156        0.171
    f_010      0.165        0.144
    f_009      0.957        0.926   (geometry mis-detected; excluded)

THE SENTENCE IS DEAD AND SO IS ITS OPPOSITE. Excluding f_009, the reference's inner third runs 0.025 to 0.165 across ten frames. Ours at 0.052 is in the
LOWER HALF of that spread - six frames are above it and four below - and the outer third at 0.141 sits mid-range against 0.062 to 0.179. So our
rib-to-membrane contrast is not twice the reference's anywhere; at the inner third it is nearer the soft end of what the reference itself does.

THE CROP SENT AN HOUR AGO COMPARED OUR FRAME AGAINST f_013, which is one of the two SOFTEST inner thirds in the set (0.026). That is the same defect as
every other withdrawn number today - a single-frame comparison - arriving for the third time, and this time I proposed a build on it. The crop is still
what it is: our ribs are visible there and f_013's are not. It just does not follow that our ribs are too strong, because f_002 and f_010 show ribs
stronger than ours.

WHAT THE LANE HAS AFTER ALL OF THIS, stated completely and without a target:
  the fans' fine structure decorrelates in 2.6 to 3.2 px, isotropic, an order below any fold scale, with frame-to-frame differences as large as
    build-to-build ones (n = 2 to 8 frames depending on the shell);
  the angular profile at 0.75 R, measured on a scale-matched resample, is indistinguishable between our fan and the reference's on every lag;
  the rib-to-membrane contrast at the inner and outer thirds sits inside the reference's own frame-to-frame spread;
  the thin edge's span sits inside the reference's own spread.
NO MEASURED DEFECT IN THE FAN SURVIVES A MATCHED SET ON BOTH SIDES. That is a real result even though it is a negative one: it says the fan's appearance
is not where this build differs from the reference in any way these instruments can see.

### BLOSSOM SIZE AGAINST BLOSSOM BLUR: THE SIZE SPAN IS REAL, THE SIZE-BLUR COUPLING IS NOT (Dec 14 22:4x)

Main's diagnosis was that every quantity measured today was a MARGINAL, and that what differs between the frames is a JOINT property: the reference's
blossoms exist at many depths so their apparent size and their blur vary together, while ours are one population of identically sized, identically sharp
sprites. tools/blossoms.py measures it in one pass: per blossom the apparent radius and the edge transition width, then the Spearman correlation between
them and the radius histogram. Segmentation is a construction - pink is R-B > 0.02 and bright is luma > 0.45, which cannot select blue water and does not
use either measured quantity as a threshold.

    image        blossoms   radius p10/med/p90   span p90-p10   edge width med   Spearman(size, width)
    ref f_004       42        3.9 / 9.3 / 26.6       22.7          11.41          -0.089  p 0.57
    ref f_007       10        4.4 / 7.3 / 25.7       21.2          10.20          -0.055  p 0.88
    OURS            35        3.7 / 5.1 /  9.6        6.0           9.40          +0.468  p 0.005

THE SIZE SPAN IS CONFIRMED AND IT IS LARGE. The reference's blossom radii span 21 to 23 px from p10 to p90; ours span 6.0. Our population is four times
more uniform in apparent size than the reference's, which is exactly the "one population of sprites" reading and it is the robust part of this table.

THE SIZE-BLUR COUPLING IS NOT THERE IN THE REFERENCE. rho is -0.089 (n = 42, p 0.57) and -0.055 (n = 10, p 0.88): no evidence that the reference's bigger
blossoms are blurrier. Ours shows a significant POSITIVE correlation, +0.468 (n = 35, p 0.005), which is the opposite of the predicted direction. So the
joint property Main named does not hold in the two reference frames measured, and the build should not couple blur to size on this evidence.

CAVEAT, and it is a real one: the reference's blob set includes the pale fish's own body - the histogram shows 33 blobs in the smallest bin and one at 82 px
- and merged petals will corrupt both the radius and the edge width. So the span figure is trustworthy in DIRECTION (our uniformity is visible to the eye as
well) and the correlation figure is the weaker of the two.

ON THE CAPTION Main asked about: "Here they come" is intentional content, not debug text. The reference video carries captions of its own - "RYUKIN",
"They come whimsically", "Too touchy...", "Play with them", "Feed them" - so a caption in our frame is matching the source. What differs is its PLACEMENT:
the reference's captions sit along the bottom of the frame, ours sits in the upper middle over the fish.

WHAT THE BUILD IS, on this evidence: widen the blossom apparent-size distribution from our 6 px span toward the reference's 21 to 23 px, and do NOT couple
blur to size, because the reference does not show that coupling at n = 42 and n = 10.

### THE BLOSSOM SIZE-SPREAD ARM: THE KNOB WORKS, THE STATISTIC IS TOO NOISY AT THIRTY BLOSSOMS (Dec 14 23:0x)

THE BUILD, unit one. FT_BSPREAD replaces the flat +-30 per cent per-blossom multiplier with a LOG-UNIFORM draw of half-width bspread, so the population's
size spread is set by construction and stated rather than tuned. Unset keeps the original draw exactly - one rng draw either way - so the shipped frame is
bit-identical and the guard still prints 28ac0bd8 MATCHES.

    frame                blossoms   radius p10/med/p90   span p90-p10
    shipped                 35        3.7 / 5.1 /  9.6       6.0
    FT_BSPREAD=0.80         26        3.6 / 4.8 / 19.6      16.0
    FT_BSPREAD=1.10         37        3.9 / 4.8 / 12.6       8.8

THE KNOB WORKS - 6.0 to 16.0 at bspread 0.80 - and then it does not: at the WIDER 1.10 the span falls back to 8.8. That is not the knob reversing, it is
the statistic being unresolvable at these sample sizes: a p90 on 26 to 37 draws from a wide log-uniform is dominated by which few large blossoms happened to
be drawn and detected, and blossoms that fall below the 40 px area floor drop out of the sample entirely.

AND THE REFERENCE'S OWN TARGET IS SAMPLE-SIZE DEPENDENT TOO. Span across the ten measurable frames of the setup, with the count beside each:

    n>=36 frames   f_001 18.5 (46)   f_002 18.5 (36)   f_003 22.1 (47)   f_004 22.7 (42)   f_005 20.6 (51)
    n<20 frames    f_006 10.6 (17)   f_007 21.2 (10)   f_008 10.6 (8)     f_009 12.8 (9)    f_010 17.8 (16)

So the reference's span is 18.5 to 22.7 WHEN THE SAMPLE IS BIG and as low as 10.6 when it is small - the low values are undersampling, not a different
canopy. The target is therefore 18.5 to 22.7 measured at n >= 36, and our 16.0 at n = 26 is inside that range's lower edge but not a comparable measurement.

WHAT THAT MEANS: the arm cannot be judged from one frame per setting, and the fix is to POOL. Pool our radii across three or four seeds and the reference's
across the five big frames, and compare the pooled distributions at n >= 100 on each side. That is the same matched-set discipline the whole day has been
about, applied to the population rather than to a single frame.

### POOLED AND SCALE-MATCHED, THE BLOSSOM SIZE SPAN IS THE FIRST TARGET TO SURVIVE (Dec 14 23:1x)

Two checks before pooling, both Main's, and both changed the number.

FIRST, THE FLOOR WAS MEASURING THE FRAME RATHER THAN THE CANOPY. The 40 px area floor is identical in pixels but not in RELATIVE size when one frame is 412
wide and the other 960: it removes blossoms 2.3 times larger on the small frame. So every frame is now resampled to width 960 before anything is measured, and
the drop-out count is printed beside every span.

SECOND, THE FIVE BIG REFERENCE FRAMES ARE ONE SETUP. f_001 to f_005 are the same blossom tank - the same canopy, the same two fish, the captions changing
from RYUKIN to "They come whimsically" between them - so pooling them mixes nothing. The pool is legitimate and the grouping is stated.

AT MATCHED WIDTH, POOLED, WITH DROP-OUTS REPORTED:

    ours, shipped            span  8.7   n=95    below floor 56
    ours, bspread 0.80 s7    span  8.0   n=110   below floor 50
    ours, bspread 0.80 s11   span 14.4   n=110   below floor 73
    ours, bspread 0.80 s12   span 10.7   n= 91   below floor 68
    ref f_001                span 18.5   n= 46   below floor 20
    ref f_002                span 18.5   n= 36   below floor 20
    ref f_003                span 22.1   n= 47   below floor 21
    ref f_004                span 22.7   n= 42   below floor 25
    ref f_005                span 20.6   n= 51   below floor 26

THE RANGES DO NOT OVERLAP. Our four measurements run 8.0 to 14.4; the reference's five run 18.5 to 22.7. That is the first target today whose matched sets
separate, and it survives every check that killed the others: the scale is matched, the floor is the same relative size, the pool is within one setup, and
both sides have n >= 36 at the frame level and 91 to 110 at ours.

AND THE ARM IS SHORT, not wrong: bspread 0.80 lifts the span from 8.7 to 8.0 to 14.4 across seeds, whose median is 9.7 - about half the reference's 20.6.
The earlier 6.0 to 16.0 reading was partly the floor confound; at matched width the shipped frame is 8.7, not 6.0, and the arm's real effect is smaller than
it looked.

A SECOND DIFFERENCE THE DROPOUTS REVEAL: we carry 50 to 73 blobs below the floor against the reference's 20 to 26. Our canopy is not only more uniform, it
has two to three times as many small blossoms, which is the same "dense field of tiny sprites" reading from the other side.

### THE SPREAD KNOB IS BRACKETED, AND THE PARAMETERIZATION IS STATED (Dec 14 23:2x)

THE PARAMETERIZATION, stated because Main is right that "half-width" is ambiguous and the two forms behave differently above 1: the draw is
size_f = exp(rng.randf_range(-bspread, bspread)), i.e. MULTIPLICATIVE ON A LOG SCALE. Every value is positive at any bspread - exp(-1.10) = 0.33 to
exp(1.10) = 3.00 - so there is no clamping and no dropping, bspread above 1 is legal, and the 1.10 anomaly was not a parameterization failure. It was noise:
at bspread 0.80 three seeds gave spans 8.0, 14.4 and 10.7 at matched width, a spread as large as the effect.

BRACKETED RATHER THAN EXTRAPOLATED, as instructed - one setting clearly below the target and one clearly above:

    setting                 span p90-p10 (matched width 960)   n      below floor
    shipped (flat +-30%)    8.7                                  95        56
    bspread 0.80  seed 7    8.0                                 110        50
    bspread 0.80  seed 11  14.4                                 110        73
    bspread 0.80  seed 12  10.7                                  91        68
    bspread 2.00  seed 7   19.2                                  66        34
    bspread 2.00  seed 11  27.8                                  93        75
    reference, 5 frames    18.5, 18.5, 22.1, 22.7, 20.6        36-51     20-26

THE TARGET 18.5 TO 22.7 FALLS INSIDE THE 2.0 RANGE. bspread 2.0 seed 7 lands at 19.2 with 34 below the floor, both inside the reference's ranges; seed 11
lands at 27.8 with 75 below. So the knob brackets the target and the seed variance at a fixed setting (19.2 against 27.8) is as large as the gap to be closed.

AND THE DROP-OUTS MOVE WITH THE SPREAD, which is the branch Main asked to be stated before the run: at bspread 2.0 seed 7 the below-floor count falls from
our 50 to 73 down to 34, toward the reference's 20 to 26. So widening the population thins the small end at the same time, and the two defects - uniformity
and small-blossom surplus - are at least partly one knob rather than two. Seed 11 does not follow (75 below floor at the same setting), which is the same
seed variance showing up in the second quantity.

WHAT IS ESTABLISHED: the size-span target is real, matched, pooled and bracketed, and a log-uniform spread between 0.80 and 2.0 contains it. WHAT IS NOT:
which exact setting, because at n = 2 seeds per setting the between-seed spread exceeds the between-setting difference near the target.

### MERGING, AND WHAT IT DOES TO THE SPAN TARGET (Dec 14 23:4x)

Main's prediction: a wider size draw should not change how many blossoms are DRAWN, only how big they are, so the detected count falling at bspread 2.00 is
blossoms merging into single blobs - and p90 is exactly the statistic a merge inflates.

THE FIRST HALF IS EXACTLY RIGHT AND THE CODE PROVES IT. FT_BDUMP prints the drawn field. Same seed, two settings, identical drawn count:
seed 12 at bspread 1.50 -> drawn 395 (flowers 309, petals 86);  seed 12 at bspread 2.00 -> drawn 395 (flowers 309, petals 86). The knob does not touch
the population.

THE PREDICTED MERGE INDICATOR IS THE WRONG INSTRUMENT, and the reason is the field's own structure. FT_BDUMP also counts drawn pairs closer than
1.00/0.85/0.70 of r1+r2: 1,930/1,514/1,105 at bspread 1.50 seed 11, 3,227/2,562/1,917 at 2.00 seed 12. Those are not merges. The detector finds 15 to 21
merged components on the same frames. A pair count two orders of magnitude larger than the merged-component count is counting the field's STACKING - the
clusters that pack six to nine blossoms inside one blossom's own radius, which the code has recorded since Dec 12 as spacing-to-size 0.60 against the
reference's 1.70 to 2.40. Cluster-mates sit on top of each other and produce no extra visible blob. So drawn-minus-detected is not a merge count either:
drawn 370 to 402 against 96 to 163 visible lobes means about sixty per cent of drawn blossoms are hidden inside their own cluster, and that is the number
the pair count was really measuring.

THE MERGE COUNT THAT IS VALID IS DETECTOR-SIDE, and it is now in tools/blossoms.py: every connected pink blob is split into lobes at the peaks of its own
distance transform - one interior maximum for one blossom however scalloped its rim, two for two touching blossoms - and each lobe is measured separately.
The span is printed on raw components and on lobes, so the change is attributable.

LOBE (MERGE-FREE) SPAN, per-blossom p90-p10 in px at matched width 960, with a 95 per cent interval on the mean of the frames:

    setting      frames                        mean   sd     95 pct CI         merged/frame   lobes/frame
    shipped      1                             6.8     -      -                 14             141
    bspread 0.80 3   9.5, 9.5, 11.5           10.2    1.2   7.3 - 13.0          11-21          118-161
    bspread 1.50 3  14.6, 13.7, 12.3          13.5    1.2  10.7 - 16.4          15-20          121-126
    bspread 2.00 4  13.0, 19.0, 13.3, 14.6    15.0    2.8  10.6 - 19.4          18-19           96-163
    reference    5  17.4, 18.9, 15.8, 15.5, 12.7  16.1  2.3  13.2 - 18.9     13-24           68-99

SO THE TARGET MOVED WHEN THE MEASUREMENT WAS CORRECTED, AND THAT IS THE FINDING. Merging inflated the raw span on BOTH sides and by more on the reference,
which merges harder: raw-to-lobe drop is 1.1, 0.4, 6.3, 7.2 and 7.9 px on the five reference frames, against 6.2 and 8.8 px on our two bspread 2.00
frames and nothing at all at 0.80. Against the raw target of 18.5 to 22.7, bspread 2.00 looked like the setting that hit it. Against the merge-free target
of 12.7 to 18.9, 1.50 already reaches it and 2.00 is not distinguishable from 1.50. The span target is therefore essentially CLOSED at 1.50 or above, and the
remaining uncertainty is larger than the difference between those two settings.

WHY 1.50 RATHER THAN 2.00, as the setting to hold: identical drawn count at seed 12, 40 per cent more mutual overlap at 2.00 (3,227 touching pairs against
2,296), and a seed spread 2.4 times wider (sd 2.8 against 1.2). The smaller change buys the same measured result.

### THE ONE-KNOB CLAIM IS WITHDRAWN (pooled, as asked)

Below-floor blobs (area under 40 px at width 960), per frame:

    bspread 0.80  50, 73, 68        mean 63.7  sd 12.1
    bspread 1.50  49, 77, 54        mean 60.0  sd 14.9
    bspread 2.00  34, 75, 64, 39    mean 53.0  sd 19.7
    reference     20, 20, 21, 25, 26  mean 22.4  sd  2.9

Pooled 0.80 against 2.00 is a difference of 10.7 with a standard error of 12.1, which is 0.88 SE. The earlier "widening thins the small end" reading came
from ONE seed and does not survive pooling: the below-floor count is at least as seed-sensitive as the span, and no setting here moves it toward the
reference's 22.4. So the two defects are NOT one knob. This one needs its own lever.

### THE COUNT DEFECT, STATED SEPARATELY AND CORRECTED DOWNWARD

Visible blossoms per frame, lobes after splitting: ours 96 to 163 (mean 132 across eleven frames), reference 68 to 99 (mean 81). That is a ratio of 1.64, not
the 2 to 3 times the raw component counts suggested - part of the raw ratio was merging, which the reference does more of. Ours overlaps the reference's
range at the low end (96 against 99). Real, and separate from the span, but smaller than it first looked.

### THE BANDS FAIL ON THIS CHANGE, AND ON ANY CHANGE (open, for Main)

Setting bspread 1.50 as the default moves the guard frame to md5 25a37225 and BANDS FAIL on front, bodyPx, irisR, irisG, irisB and finContrast. The default is
therefore LEFT AT 0.0 and the knob stays environment-gated; the shipped frame still hashes 28ac0bd8 and the guard MATCHES.

The failures do not discriminate this change from any other, which is the real problem. Rendering the same build with FT_NOBLOSSOM=1 also fails, on front,
irisB and finContrast - so the bands fail on a frame that simply has no canopy in it. irisB reads 0.1994 both with bspread 1.50 and with no blossoms at all,
against 0.1309 on the shipped frame: the iris measurement moves by half its own value when the CANOPY changes, which means that band is measuring blossom
light in the eye region rather than the eye. bodyPx grows to 4.8e4 with larger blossoms, so the body mask is taking canopy pixels as body. Those three fields
cannot serve as regression instruments for a canopy edit, and re-baselining them to pass would absorb the very contamination that makes them useless.

### THE BANDS ARE REPAIRED TO A TWO-SIDED TEST (Dec 14 23:5x)

Main's ruling: fix the bands before anything ships, and hold the repair to a test a re-baseline cannot satisfy - invariant to a canopy-only change,
sensitive to a change in the thing the band names.

WHAT WAS WRONG. The fish fields were read on the normal frame, and the canopy is made of the same colour as the fish: the body mask is
(R-B > 0.02) and (L > 0.55), and the measured populations are indistinguishable - fish saturation p50 0.098 against the canopy's 0.102, R-B 0.075
against 0.071, R-G 0.094 against 0.090. No colour rule can separate them, and I tried the obvious ones before concluding that. The worst case was
`front`: the rightmost body-coloured column in the head band read 395 with the canopy and 365 without, so thirty pixels of what the gate called the
fish's snout were blossoms beside it. irisB read 0.1994 against 0.1309 depending only on the canopy.

THE FIX IS TO MEASURE THE FISH WHERE THE CANOPY CANNOT REACH IT. tools/check.sh now renders the gate's pose twice: the normal frame, which stays
hash-bound and unchanged, and a second frame with FT_NOBLOSSOM=1. The fish fields are read on the canopy-free frame; the canopy's effect on the fish
is reported by a new field, fishCover, on the normal frame - the fraction of the fish's own footprint whose colour changes by more than 0.04 on any
channel when the canopy is drawn. The guard is now two instruments instead of one contaminated one.

THE TWO-SIDED TEST, run by tools/twosided.sh (five renders, kept out of check.sh because it belongs to instrument work, not to every edit):

  INVARIANCE   canopy-free frame at bspread 0.80, 1.50 and 2.00 renders ONE md5, e04f092ec157d9ca06948b0a9a4911af. Bit-identity, so no fish
               field can respond to a log-uniform canopy-size change by construction.
  SENSITIVITY  FT_SIZE=1.2 (a change to the FISH) leaves eight bands: front 352 against 360..370, bodyMed 0.7644 against 0.795..0.826, bodyPx
               31941 against 40000..46000, irisR 0.6507 against 0.620..0.650, irisB 0.1092 against 0.120..0.145, eyeRad 3.29 against 3.55..4.10,
               finMean 0.9052 against 0.920..0.960.
  CANOPY       bspread 1.50 leaves exactly ONE band, fishCover at 0.6371 against 0.10..0.22. Every other field stays inside, which is the
               property the repair was for: a canopy change now moves the field that names the canopy and nothing else.

THE RESIDUAL, stated rather than hidden. The flat +-30 per cent draw (FT_BSPREAD=0) renders a DIFFERENT canopy-free frame, 58a81399, so the field
does reach the frame by some path other than its own meshes - something downstream reads it. The invariance claim is therefore bounded to the
log-uniform family, which is the only family the canopy unit uses. Finding that path is an open item.

AND THE NUMBER THE REPAIR PRODUCED IS A FINDING IN ITSELF: the shipped flat draw covers 0.1553 of the fish's own footprint, and bspread 1.50 covers
0.6371. Widening the canopy four times over does not only change blossom sizes, it puts four times as much canopy in front of the fish. That is a
composition change nobody asked for, it is now measurable, and it is a reason to be careful with the canopy unit that the span measurement alone
would never have shown.

BANDS RE-DERIVED ON THE CANOPY-FREE FRAME, with the old readings quoted beside the new so the move is attributable: front 365 (was 395), bodyMed
0.8101, bodyPx 42939, iris 0.634/0.397/0.131 (unchanged at this pose), eyePupil 0.3222, eyeRad 3.83, finMean 0.9385, finContrast 0.05101, and
fishCover 0.1553 with a band of 0.10..0.22. Every band excludes its sensitivity arm. tools/check.sh passes: shipped frame md5 28ac0bd8 MATCHES and
all fields are inside their bands.

### THE SPACING ANCHOR, MEASURED BEFORE THE ARM, AND IT DOES NOT SUPPORT THE TARGET (Dec 14 23:5x)

Main asked for the reference's anchor before the spacing arm, on the principle that a co-criterion you have not anchored gets fitted after the fact. Done, and the
anchor refuses the premise.

THE STATISTIC, defined once and applied identically to both sides at matched width 960: for each blossom, the distance to its nearest neighbour's centre divided by
the two radii summed; the median over the frame. It is scale-free because both terms are pixels in the same frame.

WHICH BLOSSOMS COUNT MATTERS, and getting it wrong inverted the answer. Measured over ALL lobes, including the ones created by splitting a merged blob, the
reference reads 0.93 to 0.99 and ours 1.30 to 1.51 - ours LOOSER, the opposite of the recorded claim. That reading is an artefact: a lobe created by splitting a
touching pair sits closer than one radius from its partner BY CONSTRUCTION, so the side that merges more (the reference, 13 to 24 merged components against our 11
to 21) is dragged toward zero. It is the same confound that inflated the span, in a different statistic. Restricted to UNMERGED components only:

    reference   2.16, 3.28, 2.41, 4.44, 3.54    mean 3.17  sd 0.91
    ours        2.81, 2.85, 2.39, 2.64, 2.58, 2.26   mean 2.59  sd 0.22

Ours is 18 per cent tighter, and the difference is 0.58 with a standard error of 0.42 - 1.4 SE. NOT DISTINGUISHABLE, and the reference's own frame-to-frame spread
(sd 0.91) is four times our entire build-to-build range (sd 0.22). So the visible spacing does not separate the two sides.

AND THE RECORDED PAIR IS AN APPLES-TO-ORANGES COMPARISON, which is how it survived for two days. The code has carried "spacing-to-size 0.60 against the reference's
1.70 to 2.40" since Dec 12. Our 0.60 was measured on the DRAWN field - nearest neighbour 5.1 px for a 25 px blossom, 370 blossoms drawn. The reference's figure can
only ever have been measured on VISIBLE blossoms, because its hidden ones cannot be seen. Comparing our drawn spacing to their visible spacing is exactly the defect
that killed four targets on this lane, and it is the reason the recorded number said the canopy was packed 3x too tightly while the visible blossoms say it is not.

WHAT ACTUALLY DIFFERS, and it is measurable: how many drawn blossoms stay hidden. We draw 370 to 402 and show 96 to 163 lobes, a hidden fraction of 0.56 to 0.75.
The reference shows 68 to 99 with 28 to 47 per cent of its components carrying two or more lobes, so its hidden fraction is small - the recorded Dec 12 note said as
much (six to nine blossoms inside one blossom's radius). THAT is the quantity behind the dense-field reading, and its reference side is bounded rather than measured,
which is the honest limit of this anchor.

COVERAGE OF THE FISH: NOT ANCHORED, and the attempt is recorded as a failure rather than quietly dropped. The differential that works on our side (canopy-free frame
against normal frame, 0.1553 shipped against 0.6371 at bspread 1.50) has no reference counterpart because no canopy-free reference frame exists. The proxy I built
instead - blossom area over the largest warm component's footprint - is invalid on both sides: the largest warm component is not the fish, it is 131k to 227k px on
our frames (the fish plus everything merged into it) and 17k to 21k px on the reference's (a blossom cluster), so the reference's coverage came out at 1.00 to 1.08,
which is nonsense. THE FIX IS AVAILABLE AND NOT YET RUN: the reference has a canopy-free setup of its own, the plain-water frames f_011 to f_027, so its fish
footprint can be measured there and coverage taken against it on f_001 to f_005.

### THE COVERAGE ANCHOR IS BLOCKED BY A BIGGER FINDING: OUR FISH IS NOT THE SAME BRIGHTNESS AS THE REFERENCE'S (Dec 14 23:5x)

Main's next step was to anchor coverage on the reference's plain-water frames, taking the fish footprint there. Attempted, and it does not close, because the
mask cannot find the same object on both sides. The numbers that show it, all at matched width 960 with one rule - warm is (R-B > 0.02) and (L > 0.45):

    reference f_021, its plainest water frame:  the largest warm component is 7,628 px, which is 1.0 per cent of the frame
    our canopy-free gate frame:                 the largest warm component is 227,512 px, which is 21 per cent of the frame

The lane already knows the two fish occupy the same share of the frame, 0.0723 against 0.0753, so the true figures should be about 77,000 and 80,000 px. One side
is 10 times too small and the other is 3 times too large, from the same rule. The reason is luminance:

    median luma of the fish population   reference f_021 0.694      ours 0.870
    median saturation                    reference 0.102           ours 0.098

A single luma floor at 0.45 therefore catches a tenth of the reference's fish and all of ours plus everything near it. THE COVERAGE ANCHOR CANNOT BE MEASURED UNTIL
THERE IS A FISH MASK THAT FINDS THE FISH ON BOTH SIDES, and that is the same blocker, not a separate one.

AND THE BLOSSOM-TO-FISH SEPARATION IS ITSELF A TWO-SIDED DIFFERENCE, measured on populations defined by that same rule:

    reference f_004   fish sat 0.133, luma 0.847     blossoms sat 0.180, luma 0.796   -> blossoms are MORE saturated and DARKER
    reference f_001   fish sat 0.157, luma 0.764     blossoms sat 0.184, luma 0.780   -> blossoms more saturated, slightly BRIGHTER
    ours, bspread 1.50   fish sat 0.098, luma 0.853  blossoms sat 0.114, luma 0.847   -> blossoms 0.016 more saturated, 0.006 darker

The saturation gap between blossom and fish is 0.047 and 0.027 in the two reference frames and 0.016 in ours; the luma relation differs in SIGN between the two
reference frames. NEITHER FIGURE IS QUOTABLE - see the correction two entries below, where the gap changes sign under a different mask. This paragraph is kept as
the record of an attempt, not as a finding. That is a candidate mechanism for the canopy
reading as sprites laid over a fish rather than as blooms in front of one, and it is the first property measured today that is a RELATION BETWEEN the two objects
rather than a marginal of either.

CAVEAT, stated so it is not carried as a target: these populations come from a coarse mask that demonstrably picks a different object on each side (above), and the
reference's two frames disagree on the sign of the luma relation. The saturation gap is the only figure here that survives both frames, and it needs a fish mask
that works on both sides before it is a target. The population medians are quoted with their n in the run output.

### TWO CORRECTIONS: THE BRIGHTNESS FINDING DOES NOT SURVIVE NORMALISATION, AND THE SATURATION GAP IS NOT YET QUOTABLE (Dec 14 23:5x)

Main flagged the fish being 0.176 brighter in median luma as possibly the biggest thing tonight. It does not survive its own normalisation, and the error is the
one this lane keeps finding: I compared an absolute luma across two frames whose WATER differs.

    frame                water luma   fish luma   fish MINUS its own water
    ref f_021            0.601        0.760       +0.159
    ref f_001            0.687        0.842       +0.155
    ref f_004            0.687        0.896       +0.209
    ref f_013            0.682        0.810       +0.129
    our clean gate       0.683        0.882       +0.199
    our bspread 1.50     0.698        0.893       +0.194

The reference's water is 0.601 to 0.687 and ours is 0.683 to 0.698, so most of the 0.176 was the water being brighter in our frame. Normalised by each frame's
own water, ours reads 0.194 to 0.199 against the reference's 0.129 to 0.209: INSIDE the reference's spread, not outside it. The brightness finding is withdrawn.

AND THE SATURATION GAP IS NOT STABLE ACROSS MASKS. With the water-relative mask the gap reads +0.035, +0.008, +0.008 on three reference frames and +0.012 and
-0.035 on ours - it changes SIGN depending on which mask produced the populations, so the two-to-three-fold difference I reported a moment ago was a property of
the first mask rather than of the frames. It stays a candidate with no number attached until the fish population is found the same way on both sides.

THE MASK IS NOT FIXED. Two attempts, both recorded: Otsu on the luma of the warm pixels finds our fish at 0.072 of the frame, which matches the known share of
0.0723 and validates the rule on our side, but returns 0.004 on the reference. A water-relative floor at water + 0.45 of the fish's own median luma returns 0.098
for us and 0.006 to 0.011 for the reference. Both fail on the reference in the same direction, which says the reference's fish is not separable from its own
background by a luma rule at all: its fish sits 0.13 to 0.21 above its water while ours sits 0.19 to 0.20 above, and the reference's fish luma distribution is wide
enough that any floor inside it cuts the fish in half. Finding the reference's fish needs a rule fitted on its own plain-water frames - a hand seed plus a local
search, the way the reference's eye method already works - and that is a unit of work, not a line.

## RETRACTIONS: EVERY NUMBER IN THIS DOC THAT IS NOW UNSUPPORTED (Dec 14 23:5x, ordered by Main)

Main's rule: anything written into the doc as an open item with a number attached comes out, not gets a caveat. This section is the register. A number is
unsupported if the comparison that produced it put a different object on each side, or was never anchored on the reference at all.

  WITHDRAWN   spacing-to-size 0.60 (ours) against 1.70 to 2.40 (reference), and every arm that moved it, including 0.60 -> 1.25 on Dec 12.
              WHY: ours was measured on the DRAWN field, the reference's can only be measured on VISIBLE blossoms, because its hidden ones cannot be seen.
              Measured properly, on unmerged components at matched width, the reference is 3.17 mean sd 0.91 and ours 2.59 mean sd 0.22 - a difference of
              1.4 standard errors, inside the reference's own frame-to-frame spread. There is no established spacing defect and no spacing target.

  WITHDRAWN   coverage of the fish by the canopy as an absolute figure (0.1553 shipped, 0.6371 at bspread 1.50, and the proxy 1.00 to 1.08).
              WHY: the differential figure is sound on OUR side only, because no canopy-free reference frame exists; the proxy meant to supply the
              reference side measured the largest warm component, which is not the fish on either side (131k to 227k px on ours, 17k to 21k px on theirs).
              fishCover remains a GUARD BAND on our own build, which is a different thing from a reference target, and it is legitimate there.

  WITHDRAWN   the fish being 0.176 brighter than the reference's, and any claim that our fish is too bright.
              WHY: an absolute luma compared across frames whose water differs by 0.082. Normalised by each frame's own water, ours is 0.194 to 0.199
              against the reference's 0.129 to 0.209 - inside their spread. Not an open item and not a target.

  WITHDRAWN   the blossom-to-fish saturation gap, 0.047 and 0.027 (reference) against 0.016 (ours).
              WHY: it changes SIGN under a different mask (+0.035, +0.008, +0.008 on three reference frames against +0.012 and -0.035 on ours). A quantity
              that changes sign with the instrument is unmeasured, not a small effect with an error bar. Candidate, no number.

  WITHDRAWN   every "the reference's fish is at ..." figure produced by a luma mask, including the fish share 0.0753 used as a validation target.
              WHY: the reference's fish sits 0.13 to 0.21 above its own water while the spread WITHIN its fish is wider than that offset, so any global floor
              lands inside the fish's distribution and cuts it in half. Otsu returns 0.004 of the frame and a water-relative floor 0.006 to 0.011, both
              against a share that should be near 0.075. The 0.0753 itself came from a measurement whose mask is now in question.

WHAT SURVIVES, and it is a short list: the merge-free blossom span (closed at bspread 1.50 or above, 13.5 with a 95 per cent interval of 10.7 to 16.4 against
the reference's 16.1, 13.2 to 18.9, measured per blossom with merged blobs split on BOTH sides), the visible lobe count (ours 96 to 163 against the
reference's 68 to 99), the below-floor surplus (ours 34 to 77 against the reference's 20 to 26, sd 2.9), and the guard's ability to certify a canopy change.
Those four are the only numbers this lane should quote.

### SCREENING THE REFERENCE'S PLAIN-WATER SET BY EYE: NINE FRAMES, AND NO FISH-FREE FRAME EXISTS (Dec 14 23:5x)

Main's instruction was to screen f_011 to f_027 by inspection rather than by a threshold, because a threshold screen is a mask and would classify the fit set with
the rule under test. Done by eye on a labelled contact sheet (/downloads/ref_plain_sheet.png, 17 frames, 300x225 each, frame number burned in).

  FRAMES WITH NO BLOSSOMS - PASS AS PLAIN WATER: f_019, f_020, f_021, f_022, f_023, f_024, f_025, f_026, f_027. NINE.
      f_019 to f_022   pale fish against flat blue, no warm blobs of any size, a few specular bubbles
      f_023 to f_025   pale fish at the surface with its reflection; the reflection is a second warm region, which is what made a threshold screen call these
                       frames "blossoms present"
      f_026, f_027     pale fish close to the surface, water otherwise empty
  FRAMES WITH BLOSSOMS - FAIL: f_011, f_012, f_013, f_014, f_015, f_016, f_017, f_018. The cherry canopy is visible in every one, and f_014 to f_018 also carry
      the dark moor.

TWO CORRECTIONS TO WHAT I TOLD MAIN A MOMENT AGO. First, "only f_021 comes back nearly clean" was an artefact of the broken warm mask, which counted the fish's
surface reflection as blossom area; by eye nine frames are clean. Second, and this one changes the unit rather than refining it: MAIN'S FIT SET ASSUMES THERE IS NO
FISH IN THE PLAIN-WATER FRAMES, AND EVERY ONE OF THE NINE CONTAINS THE FISH. "Plain water" in this reference means no BLOSSOMS. There is no empty-tank frame
anywhere in the fifty: all six setups carry at least one fish.

SO THE NULL CANNOT BE A FRAME-LEVEL NULL, because the reference has no fish-free frame to run it on. What it can be is a SPATIAL null inside the same frames: a
region the fish demonstrably does not occupy, water only, where the rule must return nothing. That is a known-answer case decided by inspection, it costs nothing,
and it does not need a fish-free frame to exist.

AND THE FIT SET IS BETTER THAN ONE FRAME: nine clean frames of the same fish on a plain background in nine poses is a distribution rather than a copy, which is
what Main was worried would not exist.

### THE FISH MASK UNIT: TWO MODELS, FOUR CHECKS, ALL FAILED. THE PROGRAMME STAYS CLOSED ON THIS REFERENCE (Dec 14 23:5x)

Main accepted the spatial null and added a stronger one: a fish-free frame assembled from REAL water pixels, never synthesised from the fit. Both nulls were run, with
the recovery and the seed perturbation. The rule, fixed before any of it ran: luma modelled as a smooth surface fitted by least squares to a water box identified BY
EYE; a pixel is fish when its residual exceeds 4 times the robust spread of the box's own residuals; largest connected component above 200 px is the fish. K = 4.0,
not tuned. Two model orders, a plane and a quadratic surface.

  CHECK                       PLANE                                            QUADRATIC
  recovery on the nine        142,848 to 506,087 px = 0.21 to 0.73 of frame    173,175 to 584,985 px = 0.25 to 0.85 of frame
  recovery spread             108 per cent of the mean                         97 per cent of the mean
  seed perturbation           up to 177 per cent change in area                up to 73 per cent change in area
  spatial null (held-out)     13,730 to 42,960 px DETECTED in plain water       31,585 to 42,960 px DETECTED in plain water
  assembled fish-free frame   321,299 px detected, 46 per cent of the frame    543,775 px detected, 75 per cent of the frame

A FISH IS NOT 73 PER CENT OF THE FRAME. The recovered "area" is the background gradient, and the assembled frame settles it: a frame built entirely from real water
from the reference's own clean frames returns a third to three quarters of itself as fish. Every check fails, in the same direction, at both model orders.

WHY, AND IT IS A STATEMENT ABOUT THE REFERENCE. The water is LOCALLY FLAT and GLOBALLY VARYING. Inside a hand-identified water box the residual spread is 0.0003 to
0.09 in luma, so a fit to that box has almost no tolerance and anything that is not exactly on the fitted surface fires - the vignette, the surface line, the depth
gradient, the fish alike. Capturing the global variation needs a model with more freedom, which is what the quadratic was, and it made the failure worse rather than
better because the extra freedom fitted the water box more tightly still. A LOCAL model - a background estimated in a window around each pixel - would be stable,
but the window has to be several times the fish's size to be dominated by water, and on this reference that is most of the frame, which is the same as saying the
model would absorb the fish.

SO THE BOTH-OBJECTS-IN-ONE-FRAME PROGRAMME IS CLOSED ON THIS REFERENCE, as Main said it would be if the assembled frame failed. The evidence is not one rule failing
but four checks failing at two model orders, with the assembled frame as the decisive one, and the cause is a property of the footage rather than of the rule.

### THE FISH, LOOKED AT AND COMPARED BY EYE FOR THE FIRST TIME: NINE NAMED DIFFERENCES (Dec 14 23:5x)

THIS IS JUDGEMENT, NOT MEASUREMENT, and it is labelled that way throughout. Main's instruction: hand-trace three poses and state the differences that can be seen,
because every surviving number on this lane is about the blossoms and the fish has never been compared to anything.

WHAT WAS DONE, and its limits. Three pairs, each shown as a crop scaled to the same bounding box: reference f_020 against our plain-water setup, reference f_024
against our plain-water setup, reference f_004 against our canopy setup (bspread 1.50). Sheet at /downloads/fish_shape_compare.png.
  The first attempt traced an automatic outline and was DISCARDED: the mask fragmented into lobes, the two panels of each pair came out at different zooms, and the
  overlay was not a comparison of anything. The second attempt used the largest warm component's bounding box to crop and scale, which makes SHAPE comparable and
  SIZE not comparable. Our crops also carry the caption text, because the caption is pale and warm and lands inside the bounding box.
  A human tracing an outline twice and comparing is a legitimate instrument; it is a different class of evidence from a measurement, and nothing below has a number.

1. BODY OUTLINE. Ours is a blunt teardrop, deepest near the middle, tapering to a short pointed snout. The reference's body holds nearly constant depth from behind
   the head to the caudal peduncle and then narrows. Ours has NO CAUDAL PEDUNCLE: the body runs straight into the caudal fin.
2. HEAD IS NOT SEPARATED FROM THE BODY. The reference has a clear curved operculum line dividing head from flank in all three poses. Ours has none; the head is the
   same pink surface as the flank.
3. EYE POSITION. Ours sits high and far back, roughly two thirds of the way from the snout toward the caudal. The reference's sits forward, close to the top of the
   head and near the snout. This is the largest single positional difference in the comparison.
4. A STRAIGHT DARK LINE crosses our flank from upper-front to lower-rear in every pose. Nothing like it appears in any reference frame. It reads as a seam or a crack
   in the body, and it is the most obviously wrong single feature in the crop.
5. FIN RAYS. Ours carries high-contrast, evenly spaced, STRAIGHT ribs across the entire fin, converging nowhere, reading as a ribbed fan or shell. The reference's
   rays are fine, curved, converge at the fin's base and are barely visible beyond the first third.
6. FIN EXTENT AND PROPORTION. Our dorsal fan stands about as tall as the body is deep; the reference's dorsal is a low fin along the back at roughly a quarter of the
   body depth. Our caudal is a wide ribbed fan; the reference's is a flowing veil whose rays are not individually visible at this size.
7. TONE WITHIN THE FRAME. Our body is uniform pale pink with almost no gradient. The reference's is warm gold with a clear dorsal-to-belly gradient. This is a
   WITHIN-FRAME tonal range statement, not the withdrawn cross-frame brightness comparison, and it is made by eye on both crops.
8. SCALES. Absent in ours at every pose. Visible as clear rows on the reference's flank, with a lateral line.
9. MOUTH. Ours ends in a small notch at the snout tip that reads as a beak. The reference's is a subtle line under a rounded snout.

THE ORDER I WOULD FIX THEM IN, if asked: the straight line (4) and the eye position (3) are the two that read as WRONG rather than merely different; then the head
separation (2) and the peduncle (1), which are what make the fish read as one continuous pink mass; then the fin ribs (5) and the dorsal's extent (6), which are
what make it read as a paper fan; tone (7) and scales (8) last, because they are surface detail on a shape that has to be right first.

#### CORRECTION: THE ASPECT-PRESERVED PAIR, AND TWO OF THE NINE DO NOT SURVIVE IT (Dec 14 23:5x)

Main's catch: the first sheet cropped each fish to its bounding box and scaled to a COMMON box, which normalises aspect away, so anything topological stands and
anything that is a RATIO does not. Redone with one uniform scale factor per crop, letterboxed rather than stretched, our caption cropped out of the box first, and
generous padding so no snout is cut. Sheet: /downloads/fish_aspect_compare2.png.

  DEFECT 3, THE EYE POSITION, IS WITHDRAWN. On the aspect-preserved pair our eye sits close to the snout, near the top of the head, which is where the reference's
  sits. The "two thirds of the way back" reading was the horizontal stretch: the stretched crop widened a body seen obliquely. There is no eye-position defect.

  DEFECT 6 IS REVISED AND HALF WITHDRAWN. The tall fan I called the dorsal is the CAUDAL, seen at an angle. Our dorsal is not demonstrably too tall. What is wrong is
  the caudal and what it is attached to: ours is a stiff ribbed fan mounted directly on a deep trunk, where the reference's is a translucent veil behind a narrow
  peduncle. So defect 6 belongs with defect 1 and is not a separate dorsal-extent claim.

  DEFECTS 1, 2, 4, 5, 8, 9 STAND as written, because they are presence or absence: no caudal peduncle, no operculum line, a straight dark line in no reference pose,
  straight evenly spaced ribs converging nowhere, no scales, a beak-like notch.

AND THE QUESTION THE CORRECTED PAIR ANSWERS: WE HAVE BUILT A DIFFERENT BODY PLAN, not a wrong version of the same one. Ours is a deep-bodied, short, rounded trunk
whose depth is roughly half its length, with the caudal fan mounted straight on it. The reference's f_024 is a slender, elongated body whose depth is about a third
of its length, narrowing into a visible peduncle before a long flowing veil tail. Adding a peduncle and moving an eye on a trunk of the wrong depth will not converge;
the trunk's depth-to-length is the defect the other items follow from, and it is the first thing to change.

THE INSTRUMENT'S LIMIT, restated because it is why two of the nine moved: this is judgement made by looking at two crops scaled so their bounding-box widths match. It
preserves every ratio WITHIN each fish and matches the two fish on box width only, and box width includes the caudal fan, so it is not a body-length match. Nothing
here is a measurement.

#### FLIPPED PAIR, RE-CHECKED, AND ONE NEW FINDING (Dec 14 23:5x)

Main caught that the two fish faced opposite directions in the comparison, which does not affect proportions but does affect every positional judgement made across
the pair. Ours is now flipped horizontally so both face left. Sheet: /downloads/fish_flipped_compare.png.

  OPERUCULUM - DEFECT 2 STANDS. The reference's f_024 shows a clear curved gill-cover line just behind the eye, separating head from body. Ours has no line there in
  any of the three poses; the surface runs from the snout over the eye to the caudal unbroken.

  MOUTH - RESTATED AS A SHAPE ITEM. On the flipped pair our snout is a blunt rounded end with a dark nick at the tip, and the reference's is a rounded snout with a
  small mouth and a jaw line. The beak reading was too strong: what is wrong is that there is NO VOLUME AHEAD OF THE MOUTH and no jaw line, so the mouth sits on the
  end of a thumb rather than on a face. That makes it a shape item, in the first change, as Main said.

  NEW: NO DORSAL FIN IS VISIBLE in our plain-water pose. The reference carries a low dorsal fin along the back in every frame; ours has a smooth unbroken arc from
  the snout over the back to the caudal. Presence or absence, so no stretch or mirror can have created it, and a candidate for the same shape change.

  BODY PROFILE, SHARPENED. Our trunk is deepest immediately behind the eye and tapers rearward. The reference's is deepest at mid-body with the depth held nearly
  constant from the gill cover to the peduncle. So the depth-to-length defect is not only a magnitude but a POSITION: our deepest point is too far forward.

THE PLAN, grouped as Main set it, in the order the changes go in:
  1. SHAPE      trunk depth-to-length, its deepest point moved to mid-body, a peduncle for the caudal to narrow into, snout volume and a jaw line ahead of the mouth,
                and the dorsal fin if it is missing rather than hidden. One change, because everything else lands on this form.
  2. SURFACE    operculum line, lateral line and scales as ONE change, because they are one error: the reference renders them as soft texture and ours either omits
                them or draws them as a hard stroke, the straight line on the flank being the only one present at all.
  3. FINS       opacity and falloff BEFORE curvature and convergence. A correctly curved opaque fan still reads as a paper shell.
  4. TONE       dorsal-to-belly gradient and the warm gold cast, last, as surface detail on a form that has to be right first.

THE COMPARISON'S REMAINING LIMIT, kept in the record because the next person needs to know which comparison a figure came from: the two crops are matched on
BOUNDING-BOX WIDTH, and box width includes the caudal fan, so this is not a body-length match. The depth-to-length being worked to in change 1 is therefore
approximate, taken from this pair and from the reference's f_024 by eye.

### THE MESH IS ALREADY A CURVE, AND THE SILHOUETTE SAYS MY BODY-PLAN CALL WAS HALF WRONG (Dec 14 23:5x)

Main's first question was whether the body is generated from a depth profile along its length or is a deformed primitive, because that decides whether the shape
change is one variable or five. IT IS A PROFILE. procfish.gd:

    rprof(u)      the depth profile, u from 0 at the tail end of the body to 1 at the snout, returns base * (1 - 0.80 * smoothstep(0.46,1,u)^1.1)
    hh(u)         0.19 * rprof(u) * DEPTH * (1 - HEAD_K * head_bell(u))     half-depth at station u
    ww(u)         0.125 * rprof(u)                                          half-width
    yc(u)         the centre line: -0.035 forward of u 0.22, +0.045 behind u 0.6
    body_x(u)     the station's x, with SNOUT projecting the front rings forward
    top_y/bot_y   the drawn silhouette's edges, yc +/- hh with asymmetric factors 0.97 and 1.08

So the magnitude, the position of maximum depth and the narrowing toward the tail are all rprof, ONE curve, and the shape change is one variable - with the caveat
that rprof's maximum is at u = 0.46 by construction, and the rear taper is the single expression (1 - 0.80*smoothstep(0.46,1,u)^1.1) which sets both where the peak
is and how fast it falls. Moving the peak means editing that expression, and the peduncle is its tail end.

AND THE SILHOUETTE MEASUREMENT PARTLY WITHDRAWS MY BODY-PLAN CALL. Traced silhouettes, filled, ours flipped to face the same way, depth sampled at 21 stations along
the bounding box and divided by the box length (/downloads/fish_silhouettes.png):

    REF f_024   box 344x190  aspect 0.55  max depth 0.541 at station 11/20
    OURS plain  box 478x261  aspect 0.55  max depth 0.531 at station 16/20
    REF profile  0.03 0.10 0.16 0.19 0.22 0.27 0.28 0.33 0.36 0.50 0.52 0.54 0.42 0.37 0.40 0.40 0.31 0.25 0.24 0.19 0.01
    OURS profile 0.01 0.08 0.23 0.21 0.18 0.15 0.14 0.29 0.35 0.40 0.42 0.43 0.45 0.47 0.49 0.52 0.53 0.48 0.39 0.33 0.01

The bounding-box ASPECT IS IDENTICAL, 0.55 both, and the maximum depth is 0.541 against 0.531. So "ours is a deep-bodied short trunk against a slender elongated
body" is NOT supported by the matched comparison: overall the two silhouettes are the same depth for their length. What differs is WHERE the mass sits - the
reference peaks at station 11 and then falls away, ours rises monotonically to station 16. The body-plan call came from stretched crops and is withdrawn as stated;
what survives is a distribution difference along the length, not a proportion difference overall.

AND A THIRD THING THE SILHOUETTE SHOWS, which matters for the edit: BOTH silhouettes are dominated by fins, not by the body. Our body-only render (FT_HIDEFINS=1)
gives a box aspect of 0.76 over its own length, deeper than the reference's entire silhouette including fins, but that comparison is NOT MATCHED - we can hide our
fins and the reference's cannot be hidden - so it is evidence about our body in isolation, not a two-sided finding.

CONSEQUENCE FOR THE SHAPE CHANGE: the target for rprof cannot be read off the reference's silhouette, because that silhouette is body plus fins and the depth peak at
station 11 may be its dorsal fin rather than its flank. The target that IS two-sided is the full-silhouette depth-vs-station curve above, which says move the peak
from station 16 to station 11. Whether rprof can do that without the fins taking over again is the first thing to test: change the curve, re-measure the full
silhouette, and see whether the peak moves.

### BODY-ONLY, HAND-TRACED ON BOTH SIDES: OUR BODY IS 2.3x DEEPER FOR ITS LENGTH (Dec 14 23:5x)

Main's instruction: the reference's station-11 peak may be its dorsal, so aim the shape change at a BODY-ONLY target, hand-traced on the reference excluding fins,
and measured against our FT_HIDEFINS body, both normalised on body length alone rather than on a box that includes a caudal fan.

THE REFERENCE TRACE. Hand-placed polygon on f_024, eighteen points, following the flank from the snout along the back under the dorsal base to the caudal peduncle
and back along the belly, excluding the dorsal, pectoral, anal and caudal fins. Overlay at /downloads/ref_f024_handtrace.png, checked by eye: it wraps the flank
correctly, sits slightly inside the back edge under the dorsal and slightly above the belly near the front, so it is a hand judgement with its own error of a few
pixels. That error is small against the difference below.

    REFERENCE BODY   length 286 px   max depth 0.325 of its own length   peak at station 8/20
      0.01 0.14 0.19 0.24 0.26 0.28 0.30 0.32 0.33 0.33 0.32 0.31 0.30 0.29 0.28 0.26 0.23 0.21 0.17 0.12 0.07

    OUR BODY (fins hidden)   length 340 px   max depth 0.747 of its own length   peak at station 14/20
      0.01 0.26 0.43 0.50 0.55 0.58 0.60 0.61 0.62 0.64 0.66 0.68 0.70 0.73 0.75 0.75 0.65 0.57 0.51 0.39 0.01

Our body is 2.3 TIMES DEEPER FOR ITS OWN LENGTH, and its deepest point is at station 14 where the reference's is at 8. The reference's body falls away steadily
after the peak, where ours holds its depth from station 10 to 15 and then drops sharply - the shape of a rounded trunk with the fin mounted on its rear rather than
a body narrowing into a peduncle.

THE CAVEAT THAT KEEPS THIS PROVISIONAL, and it is the one that matters: THE POSES ARE NOT MATCHED. The reference frame was chosen as side-on. Our frame at
t 23.50 in the plain-water setup is seen from slightly above and possibly yawed, and a yaw shortens the projected LENGTH, which inflates depth-over-length. So 0.747
is an upper bound on our body's depth ratio until a side-on frame of ours is selected. The fix is cheap and is the next step: sweep the capture time, take the frame
with the longest projected body, and re-measure. Only then is 2.3x a number rather than a direction.

WHAT IT ALREADY ESTABLISHES, whatever the pose correction does: the difference is not in the fins and not in the frame's aspect. On a body-only definition with the
same trace method and the same normalisation, the two bodies differ by a factor, where every silhouette-level comparison tonight came out equal. That is the first
two-sided shape measurement this lane has, and it points the shape change at rprof's magnitude first, with the peak's position second.

### THE ANALYTIC RATIO: EXACT, NO CAMERA, AND IT NAMES A SINGLE PARAMETER (Dec 14 23:5x)

Main's correction: do not pose-match a render, because the body is parametric and the model's own depth-to-length is computable from rprof, DEPTH and the x stations.
Done, ported straight from procfish.gd with the parameters our plain-water render used (HEAD_W 0.45, MOUTH 0.8, SNOUT 0.14, HEAD_K 0, DEPTH 1.18):

    body length, snout to peduncle   body_x(1) - body_x(0)                0.7800 world units
    maximum drawn depth              max over u of hh(u) * (0.97 + 1.08)  0.4596
    DEPTH-TO-LENGTH                                                       0.589
    length-to-depth                                                       1.697
    station of maximum depth                                               u = 0.400, i.e. 40 per cent along

    reference, hand-traced flank                                           0.325, peak at 40 per cent
    ratio                                                                  1.81x

TWO THINGS THIS SETTLES AND ONE IT OVERTURNS.

SETTLED: the MAGNITUDE is wrong by a factor of 1.81, and it is one parameter. DEPTH that would put the model on the traced flank is 0.651, against 1.18 shipped - a
45 per cent reduction. That is the whole shape change, in one number, with no camera, no selection rule and no upper bound.

SETTLED: THE PEAK POSITION ALREADY MATCHES. The model peaks at u = 0.400 and the reference's traced flank peaks at station 8 of 20, which is 40 per cent. So
"move the peak from station 14 to station 11" was a pose artefact of our render, and that part of the plan is withdrawn before it cost an edit. The render said
0.747 and station 14 against the model's 0.589 and station 0.40: a yaw inflates depth-over-length AND shifts the apparent peak rearward, which is exactly what
0.747-at-14 against 0.589-at-0.40 shows.

OVERTURNED, and this is the part that matters: DEPTH 1.18 WAS FITTED TO A FIGURE THAT INCLUDED THE FINS. Its own comment says it was set against a reference
length-over-height of 1.28, i.e. 0.781 depth-to-length, and 0.781 is the reference's WHOLE SILHOUETTE - my full-outline trace earlier tonight gives it a maximum
depth of 0.541 over a box that includes the caudal fan, and the flank alone is 0.325. Our model's 1.697 length-to-depth matches that comment's 1.80 for our own side,
so the measurement of OUR body was sound; the reference figure it was fitted to was not the flank. So the deepest-looking knob in the body was set by comparing our
body to the reference's body-plus-fins, which is the same class of error as the spacing pair, the brightness pair and the body-plan call - and it is the fifth one
tonight.

CONSEQUENCE: the shape change is DEPTH alone, 1.18 -> 0.651, as a single edit with check.sh after it. hh() carries both fin anchors through top_y and bot_y, so the
dorsal and anal follow the body down by construction, which is what a deeper-or-shallower trunk should do. No peak edit, no taper split needed for this change -
the split becomes worth doing only if the peak has to move later.

AND THE ONE-SIDED-EXACTNESS CAVEAT Main asked for: 0.589 is exact for the model. 0.325 is a projected hand trace off a photograph that is side-on by choice, not
perfectly, with a few pixels of trace error. The comparison is exact on one side and approximate on the other, and the write-up says which is which.

### DEPTH APPLIED, THE PREDICTION CONFIRMED, AND THE REMAINING DIFFERENCE IS THE PROFILE'S SHAPE (Dec 14 23:5x)

Main approved the edit. Applied as one line, check.sh after it, side-by-side at the matched pose as the acceptance.

  1.18 -> 0.651   rendered. The fish reads SLIGHTLY TOO SLIM at the matched pose, exactly as the trace-bias prediction written into procfish.gd before
                  the render said it would. The prediction was recorded before the evidence existed and the evidence confirmed it, so the correction
                  was applied rather than a re-trace.
  0.651 -> 0.69   applied. BANDS PASS without re-baselining, shipped frame md5 9de4b4a085a639afad1d85f61a7235fb.

The bands moved as the change required and were re-baselined deliberately with both numbers: front 365 -> 359, bodyMed 0.8101 -> 0.7607, bodyPx 42939 -> 35360,
fishCover 0.1553 -> 0.2431 (the same canopy now covers a quarter of a smaller fish), finMean 0.9385 -> 0.934 and finContrast 0.05101 -> 0.05715. Iris, pupil and eye
radius are UNCHANGED to the digit, which is the check that the change reached the body and nothing else. The frame before the change is reproducible: FT_DEPTH=1.18
renders md5 28ac0bd826c8af1317cd9ad96d08122e exactly, verified.

### THE HEAD FRACTION CANNOT BE MEASURED, AND THE ONE EYE FIGURE THAT CAN POINTS THE OTHER WAY (Dec 14 23:5x)

Main predicted the head is now about 1.5 times the reference's share of the body and asked for it measured from the traces. It cannot be measured as asked, and the
reason is the defect it would quantify.

THE HEAD HAS NO BOUNDARY ON OUR SIDE. Snout-to-operculum needs an operculum, and ours has none (defect 2, re-confirmed on the flipped pair). So the denominator exists
and the numerator does not. The head fraction is blocked by the same missing feature the head fraction was to be measured against, and no mask or trace gets around it:
there is no edge in the image where the head ends.

WHAT CAN BE MEASURED ON BOTH SIDES, and it does not support the prediction:

    eye centre distance from the snout, as a fraction of body length
      REFERENCE  pupil 21 x 17 px centred at x 357, snout at 300, body 286 px  ->  0.200
      OURS       darkest compact centroid at x 833, snout at 884, body 320 px   ->  0.159
      ratio 0.80 - OUR EYE SITS CLOSER TO THE SNOUT, not further

    pupil diameter as a fraction of body length
      REFERENCE  0.066
      OURS       NOT MEASURABLE, and the reason is a finding: the darkest 150 pixels inside our body spread over a 143 x 161 px box, because the straight dark line
                 across the flank is as dark as the pupil. A pupil detector cannot separate the eye from the line. That is independent evidence that defect 4 is not
                 cosmetic - it is dark enough and long enough to defeat the measurement a head comparison would rest on.

SO THE PREDICTION IS NOT CONFIRMED AND NOT REFUTED; it is untestable in the form given. The impression that our head reads large is real, and the measurements say it
is not the eye's position (ours is nearer the snout) and not the eye's size (unmeasurable, but the eye is small in the sheet). What is left is the head's DEPTH
relative to the mid-body, which the station table already carries: ours is deepest at station 0.40 of the body and the reference holds its depth, so the head end of
a tapering cone always reads proportionally larger than the head end of a held profile. That is the same defect as the fall shape, seen from the other end, and it
argues for doing the fall shape BEFORE any head change rather than after.

ORDER THEREFORE: the taper split (no-op, zero pixel diff), then the plateau end, then re-read the head impression against the new profile. If the head still reads
large on a held profile, it is a real second change and the operculum comes with it, because that is what gives the head an edge to measure against.

### THE TAPER SPLIT AND THE PLATEAU END: THE REAR DEFECT IS FIXED AND THE ERROR MOVED TO THE FRONT (Dec 14 23:5x)

THE SPLIT, AS A NO-OP WITH ITS GUARD. rprof's fall was one expression, 0.46 both where it started and the only thing setting its shape, with 0.80 and 1.1 anonymous.
It is now three named terms - PEAK_U, FALL, FALLP - and the guard is the one Main set: the shipped frame md5 before the split was 9de4b4a085a639afad1d85f61a7235fb
and after the split it is 9de4b4a085a639afad1d85f61a7235fb. BIT-IDENTICAL, so zero pixel diff by construction rather than by a tolerance. The split did not reorder
the floating-point operations because it only renamed the constants in place.

THE PLATEAU END. FALLP 1.1 -> 2.5, one number, chosen analytically before any render. Mean absolute difference against the reference's normalised profile:

    FALLP 1.1   mean 0.094   max 0.272 at station 17   st16 0.47  st18 0.28  st20 0.20
    FALLP 2.0   mean 0.067   max 0.202 at station 1    st16 0.62  st18 0.34  st20 0.20
    FALLP 2.5   mean 0.063   max 0.202 at station 1    st16 0.68  st18 0.37  st20 0.20
    FALLP 3.0   mean 0.066   max 0.202 at station 1    st16 0.74  st18 0.40  st20 0.20
    REFERENCE                                          st16 0.70  st18 0.52  st20 0.21

2.5 is the minimum of the mean and it puts station 16 at 0.68 against the reference's 0.70. The important line is the MAXIMUM: it moves from station 17, which is
the rear taper, to station 1, which is the HEAD taper. So the rear defect is closed and what remains is the front, which is the separate change already queued. The
residual at station 18, 0.37 against 0.52, says the shoulder is still slightly too fast even at 2.5 and that a shoulder width rather than an exponent is the next
refinement there.

CHECKED AND APPLIED. BANDS PASS after one deliberate re-baseline: fishCover 0.2431 -> 0.1615, because a fuller body means the same canopy covers less of it. Shipped
frame md5 84dfba23d999622931c31e4f98ffc736.

RE-READ AT THE MATCHED POSE, as Main asked. The body now holds its depth through the mid-body and narrows into the tail instead of tapering from 0.46, and the head
reads less large than it did on the cone - so the head impression WAS partly an artefact of the taper, which is what the reordering was for. The head is still blunt
and still has no operculum. Eye position re-measured on the new profile: 0.153 of body length from the snout against the reference's 0.200, unchanged in substance
from 0.159 before the change, so the eye genuinely sits closer to the snout and that finding stands on a held profile as well as on a cone.

AND THE FLANK LINE'S ACCEPTANCE CRITERION IS NOW ARMED. Pupil still NOT MEASURABLE on the new profile: the darkest 150 pixels inside the body spread over a 143 x 161
box, against the reference's pupil at 21 x 17. When the line is fixed, that box should collapse to something pupil-shaped, and that is the acceptance for the line fix.

### THE FLANK LINE IS THE UV SEAM, AND IT IS FIXED BY MOVING IT OFF THE FLANK (Dec 14 23:5x)

Main's instruction: fix the line by DELETING it, and establish first whether it is geometry or texture, because that changes the scales unit.

IT IS GEOMETRY, AND NOT THE GEOMETRY I EXPECTED. Excluded by test, each one render:

    FT_NOTEX=1      darkest-150 box still 144 x 160   not the texture
    FT_NONORM=1     still 143 x 160                   not the normal map
    BEXP 0.82->1.0  still 143 x 160                   not the cross-section cusp the code blames at line 135. Reverted to 0.82, so this
                                                      unit is one change.
    FT_NOSPEC=1     body mask collapses to 139 px     the test broke the mask rather than the line, no evidence either way

WHAT IT IS. The body is built as rings of nv+1 vertices with th = TAU*j/nv, so j = 0 and j = nv are the same point in space but two different vertices, and
generate_normals() averages only within each side. That is a normal discontinuity along the seam, and th = 0 sits at (sy, cz) = (0, +1), the cross-section's
extreme in +z - the flank facing the camera. So the seam was drawn down the middle of the flank as a crease, and it is the chevron pair in every crop.

THE FIX AND THE PROOF. Rotating the parameterisation by -PI/2 puts the seam at (sy, cz) = (-1, 0), the belly. Before, a dark crease crossed the flank with a
second arm making a chevron; after, the flank is smooth. A/B at /downloads/line_fixed_ab.png, same crop, same BEXP, same build otherwise. BANDS PASS, shipped
frame md5 ed759d294741701e027e930a626d4866.

THE ACCEPTANCE CRITERION WE DESIGNED DOES NOT FIRE, and that is a bad instrument rather than a failed fix. The darkest-150-pixels box was to collapse to
something pupil-shaped once the line went. It does not: it is still 175 x 159 after the fix, because the shadowed body edge and the fin shadows are as dark as
the pupil, so the darkest pixels are never the pupil alone. The criterion assumed the pupil is the only dark thing in the frame, which it is not - the same class
of error as every mask tonight. The pupil needs a proper finder; the fingerprint already has one, its amber-blob detector, which returns eyeRad 3.827 px on the
gate frame.

THE COST OF THIS FIX, stated so it is not discovered later: the seam is now on the BELLY, so the crease will show from underneath, and a pose looking up at the
fish will have the same defect in a new place. The proper fix is continuous normals across the seam - analytic normals for the body's parametric surface, or
averaging the two seam vertices after generate_normals - and that is worth doing before the scales go in, because the scales unit adds a lateral line along the
flank and a normal discontinuity there would corrupt it exactly where the lateral line is meant to live.

### CONTINUOUS NORMALS ACROSS THE SEAM, AND THE DEFECT MEASURED BEFORE IT WAS REMOVED (Dec 14 23:5x)

Main's ruling: do the normal fix next rather than before the scales, because a latent defect you have scheduled for later is one that will be found in a screenshot
first, and because everything built after a correctness fix inherits correctness.

THE MECHANISM. The body is a closed ring written as nv+1 vertices, so j = 0 and j = nv are the same point in space held as two separate vertices, and
generate_normals() averages each only with the faces on its own side. Rotating the parameterisation moved that discontinuity to the belly; it did not remove it.

THE FIX. weld_seam_normals() runs after st.commit(): it buckets every vertex by its position to 1e-4, and for any bucket holding more than one vertex it replaces
each normal with the normalised mean of the group. A POSITION WELD, NOT A TOPOLOGY CHANGE - no vertex is merged, no triangle is added or removed, and the UVs
are untouched, because merging the seam vertices would move the seam into the texture instead. Only the normal array is replaced, and the ArrayMesh is rebuilt
from it.

THE DEFECT'S SIZE, MEASURED RATHER THAN ASSERTED. FT_WELDDBG prints the worst angle between coincident vertices' normals BEFORE the weld:

    WELD vertices 5052  welded 149  groups 4960  worst coincident-normal disagreement before the weld 35.91 degrees

So the seam carried a 35.91 degree normal discontinuity, and after the weld that number is zero by construction - the two sides are assigned the same vector, so
no pose can show a crease. That is this unit's acceptance, and unlike the darkest-150 box it is exact and cannot be satisfied by hiding anything.

BANDS PASS, shipped frame md5 14395615d7e9262e75b970b89e5a86f1. The rotated parameterisation is KEPT, as Main instructed: the belly is a better place for a seam
than the flank, and the two changes are compatible - the rotation makes the residual less visible, the weld makes it absent.

WHAT THIS UNBLOCKS. The scales unit adds a lateral line along the flank, and a normal discontinuity is exactly what would corrupt it there. That unit no longer
has to know about the seam.

### THE PUPIL NUMBER, AND OUR EYE IS NOT TOO LARGE (Dec 14 23:5x)

The question open since the analytic ratio: is our eye proportionally too big? Main's impression from the sheets was that it is. It is not.

METHOD, and both automatic routes failed, recorded as failures rather than skipped. Darkest-150 over the whole body fails on ours because the shadowed body
edge and the fin shadows are as dark as the pupil, so the box never collapses. The amber-blob detector fails on the REFERENCE because its whole body is amber
and the largest amber component is the flank, 16,697 px against a pupil of a few hundred. So the eye was located by hand from a gridded zoom and measured
inside a fixed box - judgement for the LOCATION, measurement for the SIZE.

    OURS      native body length 141 px, from a fins-hidden render of the same build at the same pose
              pupil 12 x 9 px = 10.5 px mean diameter, stable at thresholds 0.20, 0.24 and 0.28; 13 x 10 at 0.32
              -> 0.074 of body length
    REFERENCE body 286 px, pupil 21 x 17 px = 19 px mean diameter
              -> 0.066 of body length

RATIO 1.12. Our pupil is twelve per cent larger than the reference's as a fraction of body length, which is inside the error of a hand-located box on a 141 px
fish - one pixel on that pupil is 0.007 of body length, so the whole difference is about one pixel. THERE IS NO EYE-SIZE DEFECT.

WHICH MEANS THE ENORMOUS-EYE IMPRESSION WAS THE STRETCHED CROP AND THE BLUNT HEAD. The eye reads large because there is no operculum, no jaw line and no snout
volume for it to sit in, so it is the only feature on an otherwise blank head. That is defect 2 plus the mouth finding, not the eye - and it means the head
change does not need to touch the eye at all, which is one fewer variable in the change after this one.

## THE OPERCULUM, AND THE HEAD MEASUREMENT IT UNBLOCKED (Dec 14 16:1x)

Main's queue revision put the operculum ahead of the scales, and the reason is that the head-fraction measurement has been blocked since the analytic body ratio.
This unit draws the gill cover and reports the number. One variable: the cover's station.

WHAT WAS ADDED. Four uniforms in proc.gdshader - uOperc (1 by default), uOpercU (station), uOpercW (half-width in u), uOpercD (depth) - and one block inside the
body branch that darkens the flank along a curved station and tilts the normal slightly. It is a SHADER term, not geometry: the body is a closed ring mesh, so a
crease in the profile would have to exist at every angle around the section, and an operculum exists on two flanks and meets itself at the belly and the dorsal
midline. The curve is the shape of the free margin:

    bow = 0.025 * abs(sin(2*pi*v))          v = 0 and v = 1 are the belly seam, v = 0.5 the dorsal midline
    u_line = uOpercU - bow

so the margin is furthest BACK at mid-flank and comes forward at both ends. The first version used 0.030*(1-cos(2*pi*v))/2, which puts the bow's maximum at
v = 0.5 - the dorsal midline - and that is the wrong end: it makes the cover's most posterior point sit on top of the fish.

IT MUST FADE WHERE THE SURFACE TURNS AWAY. A crease drawn at constant depth ends at the silhouette in a hard blunt tip. At D = 0.34 that tip read as a painted
stripe. The fade is smoothstep(0.02, 0.22, dot(NORMAL, VIEW)), which is the cover's margin going edge-on rather than stopping.

THE LIFT WAS REMOVED. A 6 per cent brightening behind the crease, for a cover standing proud of the flank, moved the body's median from 0.7716 to 0.7802 and
out of its band. A head does not have that shape yet, and adding light for a shape that is not there is the same error as a term that erases an earlier one.

A PARAMETER SET IN TWO PLACES, AGAIN. The shader's uniform defaults (0.015, 0.34) did nothing, because main.gd sets both from the environment with its own
defaults (0.011, 0.22) and a uniform is set from main.gd, never from the shader's own initialiser. Two builds with different shader defaults produced a
BIT-IDENTICAL frame - zero pixels changed - which is how it was found. Same class as the FT_HEADA flag that was named in a comment and read nowhere.

GUARD. Bands PASS with the operculum on by default. bodyMed 0.7716 -> 0.7600 (band 0.746..0.776, 0.014 of headroom left), bodyPx 3.614e4 -> 3.637e4,
fishCover 0.1615 -> 0.1607, and iris/pupil/eyeRad unchanged to the digit. The median's 0.012 drop is the crease's own albedo term, not the normal tilt: halving
the tilt from 0.10 to 0.05 moved the median by nothing measurable.

### THE MEASUREMENT: operculum position as a fraction of body length

Pose-free, from the model, not from a render. With SNOUT at its shipped 0.0, body_x(u) = -0.48 + 0.64*u, so the fraction of body length from the snout tip IS u.
With the shipped SNOUT probe (FT_SNOUT=0.14) it is not, and the two builds differ by 0.12 of body length at the same u - which is why the number below is quoted
for the shipped build only.

    OURS      operculum at u = 0.41        -> 0.410 of body length from the snout tip
              eye at x = -0.35             -> 0.203
              cheek (eye to margin)        -> 0.207

    REFERENCE f_024, hand-placed on the frame: snout x = 293, operculum's rear margin x = 418 at mid-flank, peduncle where the caudal rays begin x = 585..620
              operculum                   -> 0.382 .. 0.428, centre 0.410
              eye centre x = 380          -> 0.266 .. 0.298
              cheek                       -> 0.112 .. 0.162

SO THE MARGIN MATCHES AT 0.41 AND THE EYE DOES NOT. Our eye sits at 0.203 of body length against the reference's 0.266..0.298: it is 0.06 to 0.10 of body length
too far FORWARD, and that - not the operculum - is why the cheek in front of the cover is 0.21 long where the reference's is 0.13. The head is not too short; its
one feature is in the wrong place, and the cover now shows it.

A POSE CAUTION, WRITTEN DOWN BECAUSE IT IS THE DEPTH 1.18 DEFECT AGAIN. In the yawed probe pose (FT_MODE=1, FT_SNOUT=0.14) the drawn crease measured 0.291 of
the DRAWN body while the model puts it at 0.381. Both numbers are correct in their own frames; the 0.09 is the yaw. Only the model number is comparable to a
reference frame, so that is the one quoted, and the reference's own numbers are taken from a frame whose pupil is round, i.e. near side-on.

### NOT DONE IN THIS UNIT

The cheek's volume, the jaw line, the snout's length. The eye's station is a separate single variable and it is the next one, because moving it fixes the cheek
without touching the cover. The fin-junction crease risk recorded at the weld is still unchecked; the fins unit has not started.

## THE EYE'S STATION, AND A BAND THAT WAS NEVER THE REFERENCE'S (Dec 14 16:2x)

Main's call after the operculum: move the eye and nothing else. If the cheek comes right with the eye alone, the head was never the problem.

THE MOVE. ey_x -0.35 -> -0.2989 and ey_z 0.09 -> 0.107. The seat is the same variable, not a second one: the body's half-width at the
eye's height grows from 0.0815 at u = 0.203 to 0.0980 at u = 0.283, so holding z at 0.09 would have sunk the iris 0.008 into the flank.
The standoff is held at the 0.0085 it had. PREDICTED BEFORE THE RENDER: the eye moves toward the tail by 0.051 of body length, the cheek
between the eye and the cover falls from 0.207 to 0.127, the iris stays seated. Confirmed on the frame at 3x: the eye is clear of the
snout's front edge and the cheek now reads as a cheek.

  OURS      eye 0.283, operculum 0.410  -> cheek 0.127
  REFERENCE eye 0.266..0.298, operculum 0.382..0.428 -> cheek 0.112..0.162

THE GUARD, BEFORE AND AFTER, so the numbers are attributable:
  bodyMed  0.7600 -> 0.7518  (band 0.746..0.776; the eye's move costs 0.008 of body median)
  irisR    0.6340 -> 0.6488   irisG 0.3972 -> 0.4141   irisB 0.1309 -> 0.1365
  eyePupil 0.3222 -> 0.3315   eyeRad 3.827 -> 3.909 px

irisG LEFT ITS BAND, 0.4141 against 0.39..0.41. The question is what that band is for, and there is one measurement that settles it: run the
REFERENCE through the same instrument. It reads (0.7121, 0.4500, 0.2561) in f_024 against our (0.6488, 0.4141, 0.1365).

So two things are true and the second is the more important one. First, the move brought the iris CLOSER to the reference on all three
channels (R +0.015, G +0.017, B +0.006), so it is not a regression. Second, the OLD band sat 0.06 / 0.04 / 0.12 BELOW the reference's own
measured iris, which means it was never a fingerprint of the reference - it was a fingerprint of an earlier build. A guard that encodes the
build cannot catch the build.

Re-baselined deliberately, both numbers recorded, reason recorded, and the gap to the reference written down where it cannot be lost: our
iris is darker than the reference's on every channel, most of all in blue (0.137 against 0.256), i.e. ours is a more saturated orange than
the reference's. Closing that is a queued unit; the bands still catch drift until then.

THE PATTERN, named because it is the second time this run: a band is only a reference comparison if the reference was measured through the
same instrument. Otherwise it is a build fingerprint with a tolerance, and the failure it will not catch is the one that matters.

## THE IRIS COLOUR MATCHED TO THE REFERENCE, AND THE EYE THAT IS TOO SMALL (Dec 14 16:2x)

Main's order: the iris colour first, matched through the same instrument, then the mouth. And re-baseline the bands from the REFERENCE
measurement, not from the new build.

THE CHANGE. eye.gdshader's iris was mix(vec3(0.85,0.55,0.14), vec3(0.55,0.28,0.06)). The albedo was set from the render ratio the old
pair showed - rendered / albedo was 0.763 R, 0.753 G, 0.979 B on the outer colour - so 0.712/0.763 = 0.93, 0.450/0.753 = 0.60,
0.256/0.979 = 0.26. One render showed B landing 0.021 short, so the outer blue went to 0.282 and the inner to 0.16.

  PREDICTION, before the render: all three channels land within 0.02 of (0.712, 0.450, 0.256).
  RESULT: (0.7087, 0.4585, 0.2499). Deltas -0.003 / +0.009 / -0.006, all inside 0.01.

THE BANDS NOW COME FROM THE REFERENCE. irisR (0.692, 0.732), irisG (0.430, 0.470), irisB (0.236, 0.276) - the reference's own three
channels with a +-0.02 window. These are the first fields in this file anchored to the reference rather than to an earlier build.

### AND THE MEASUREMENT THAT FELL OUT OF IT: the iris blob is half the reference's size

Through the same instrument, the reference's iris blob has a radius of 9.115 px on a body of 52917 px area. Ours is 4.11 px on 36310 px.
Scaled to our body by sqrt(area), the reference is 7.55 px - so our iris blob is 54 per cent of the reference's radius at matched body size.

That is the eye reading as a big dark pupil with a thin amber ring, where the reference has a moderate pupil inside a broad pale iris. It
is visible at 6x in the same A/B that shows the colour change, and it is a different defect from the one the pupil measurement cleared:
that one compared the DARK pupil as a fraction of body length (ours 0.074 against 0.066) and found no defect. The two are consistent and
both true - a large pupil AND a small iris - and together they are why the eye reads as a bead rather than as an eye.

eyeRad stays a build band at 3.55..4.20 so the guard keeps working, labelled in bands.py for what it is, with the reference's 7.55 recorded
next to it. Making the eye match it is a queued unit and it is the one that will change the head most.

## Dec 15 02:0x - the iris field: filled, colour-solved, and three findings about the instrument

Unit: the iris field's extent and its colour, one object, both numbers from the reference.

BEFORE (2dc0647): amber field bbox 9x8 px, area 49, eyeRad 4.11, irisRGB (0.7087, 0.4585, 0.2499),
inside a dark sclera rim that took 113 of the eye's 201 px face.
AFTER: amber field bbox 15x13, area 116, eyeRad 6.077, irisRGB (0.7203, 0.4511, 0.2549) against the
reference's (0.7121, 0.4500, 0.2561) - +0.008 / +0.001 / -0.001. BANDS PASS.
REFERENCE, scaled to our magnification by the body-area ratio 1.2155 (largest body-coloured component:
27650 px against 18715 px; the bodyPx field's 1.2072 agrees to 0.7 per cent): amber bbox 29x16, area 182,
rad 7.61, pupil 17x9, and NO dark rim outside the amber.
VERDICT: PARTIAL. The face is filled and the colour is matched, but the amber is 80 per cent of the
reference's radius, and at frame level the eye now reads as a copper bead with a pinhole pupil, which is
WORSE than the live build. Not deployable in this state.

### Finding 1: a parameter whose value is invisible because another term clamps it
The iris's angular boundary moved from 1.20..1.32 to 1.42..1.54 rad and eyeRad came back BIT-IDENTICAL at
6.206. The eye is a sphere seated with its centre just outside the flank, so the visible face ends where the
body surface cuts the sphere, not where the shader stops drawing iris. 6.21 px is how much of this sphere
stands proud of the flank. THE KNOB FOR THE EYE'S SIZE IS THE SPHERE'S RADIUS. Same family as a parameter set
on a material no mesh draws; the tell is a frame that does not move while the shader does.

### Finding 2: a field that is not invariant to a parameter it does not control
The pupil boundary moved 0.19..0.235 -> 0.58..0.64 rad with the ALBEDO UNTOUCHED, and the guard read
irisRGB 0.7203 -> 0.7569 and eyeRad 6.08 -> 3.29. eyeRad is sqrt(area/pi) of the amber blob, so a pupil
growing inside that blob shrinks it while the iris does not move; the iris ring is sampled at 0.6..0.9 of
the blob's radius from its centroid, so the same change moves the sampled radius onto the annulus's
brightest inner edge. Two fields that move when only the PUPIL changes are not measures of the iris. The
pupil unit is BLOCKED on a pupil field in tools/fingerprint.py - an addition, not a redefinition.

### Finding 3: a colour matched at one sample radius is not the material's colour
The Dec 14 iris-colour match held at the iris's OLD extent. Filling the face moved the sampled ring off the
ramp's midpoint and the field read +0.04 bright, so the old match was a match of the ramp's midpoint at one
radius. Solved properly instead of nudged: two renders with the ramp held fixed gave a per-channel affine
relation (R k 0.5774 e 0.2315, G k 0.6056 e 0.1520, B k 0.7189 e 0.0862; the emission term is why a plain
ratio would not have closed it) and the albedo landing on the reference is (0.832, 0.492, 0.236).

## Dec 15 02:2x - the pupil field, and the eye's defect split into two dimensions

Unit: add a pupil field to tools/fingerprint.py, because eyeRad and irisRGB could not see a pupil change (proved on a render:
albedo untouched, irisRGB 0.7203 -> 0.7569, eyeRad 6.08 -> 3.29). An ADDITION; no existing definition was touched.

FIELDS: eyePupilW, eyePupilH (the bbox of the largest dark region, luminance < 0.10, near the amber blob) and eyePupilShare
(eyePupilW over the amber blob's own bbox width). A bbox, not sqrt(area/pi), because the reference's pupil is an ellipse.

TWO DEFECTS IN MY OWN FIRST VERSION, both caught before they were used:
  - it opened at 2x2 and reported NOT FOUND on our own frame, where the pupil is a 2x2 near-black patch: an instrument that erases
    the defect it is aimed at.
  - its share divided by every amber pixel within 3 radii (37 px) instead of the amber blob's own box (29 px), turning the
    reference's 0.586 into 0.459. The error was in the instrument, and it is named in the code rather than tuned away.
CHECKED, NOT ASSUMED: the share is scale-invariant - the reference reads 0.583 on its raw frame and 0.586 on the frame scaled into
our pixels. And the scale direction is confirmed: the raw reference amber box is 36 x 20, divided by 1.2155 gives 29 x 16, so
29 x 16 IS in our pixels.

MEASURED: reference pupil 17 x 9 px, share 0.586. Ours 1 x 2 px, share 0.067. BANDS PASS with the three fields gated.

### The eye's defect in two dimensions, not one radius
                amber bbox    aspect
  reference        29 x 16      1.81
  ours after       15 x 13      1.15
  ours before       9 x  8      1.13
Width is 52 per cent of the reference, height 81 per cent. THE HEIGHT IS ALREADY NEARLY RIGHT AND THE WIDTH IS HALF, so a uniform
sphere-radius increase is the wrong next move: 1.24x applied to 15 x 13 gives 18.6 x 16.1 - height overshoots, width is still 64
per cent, and the bead gets bigger without getting wider. eyeRad = sqrt(area/pi) assumes a circle and cannot see shape. THE EYE
UNIT'S ACCEPTANCE IS THE BBOX AND THE ASPECT, not eyeRad.

### Why the pupil reads as a pinhole even though it is drawn at 3 px
The catchlight is `c1 = smoothstep(0.93, 0.975, dot(n, dir))`, which is a cap of radius sin(acos(0.93)) = 0.37 of the eye's radius
- about 2.8 px on a 7.5 px eye. On a 3 px pupil that covers it almost entirely, which is why only a 1-2 px near-black crescent
survives the L < 0.10 gate. THE PUPIL UNIT IS THEREFORE TWO NUMBERS OF ONE OBJECT: the pupil's angular extent and the catchlight's
size relative to it. Growing the pupil alone leaves the catchlight covering it.

## Dec 15 02:4x - the catchlight, measured both ways (Main's prediction held, and it changes the pupil unit)

Main's proportionality argument: the catchlight is 0.37 of the EYE's radius, so growing the eye to the reference's size grows the
catchlight with it and it covers a 17 x 9 pupil; growing the pupil alone leaves the catchlight covering it. Both paths fail, so the
pupil and the catchlight are one unit. Measured before building anything.

THE REFERENCE'S CATCHLIGHT, both ways, inside the PUPIL's box so the iris cannot contaminate it:
  raw f_024      eye 36 x 20, pupil 21 x 11, catchlight 8 x 4 at 0.45 = 0.222 of the eye's width, 0.381 of the pupil's
                                                   6 x 3 at 0.55 = 0.167 of the eye's width, 0.286 of the pupil's
  scaled to ours eye 29 x 16, pupil 17 x  9, catchlight 6 x 3 at 0.45 = 0.207 of the eye's width, 0.353 of the pupil's
                                                   4 x 2 at 0.55 = 0.138 of the eye's width, 0.235 of the pupil's
  OURS           eye 15 x 13, pupil  1 x  2, catchlight 1 x 1 at 0.45 = 1.000 of the pupil's width (nothing at 0.55)
The ratio holds across scale (0.286 raw against 0.235 scaled at 0.55), so it is a property of the eye and not of the magnification.
MAIN'S PREDICTION OF 0.15..0.25 OF THE PUPIL'S WIDTH IS CONFIRMED at the 0.55 threshold (0.235) and NOT at 0.45 (0.353), and the
reason is that 0.45 starts including the reference's own iris. The threshold is therefore part of the definition and is recorded.
THE TWO EXPRESSIONS DISAGREE, which is the point: 0.207 of the eye's width is a modest highlight, but against a pupil that is only
0.586 of the eye it is 0.353 of the pupil. Carry our 0.37-of-the-radius catchlight up to the reference's eye size and it lands at
0.63 of the pupil - near double the reference's - so the catchlight ratio itself is wrong, not only the pupil.

### The catchlight FIELD is not shipped, and the reason is a measurement
A bright-region bbox at luminance > 0.55 inside the eye's amber box returns 19 x 17 px on our eye (box 15 x 13) and 36 x 20 on the
reference's (box 29 x 16): it returns THE WHOLE EYE on both sides. One absolute threshold cannot separate a highlight from an iris
when the two sides are lit differently - the reference's highlight is only slightly brighter than its own iris (nothing above 0.70),
while ours is emission at 0.91..0.98. The field needs a threshold RELATIVE to the iris's own mean. That is the next instrument task
and it is named in fingerprint.py where the field would have gone.

### What this does to the pupil unit
Acceptance is now three numbers, all from the reference: eyePupilShare 0.586 +-0.04, pupil bbox 17 x 9 +-1 px, and a catchlight of
0.15..0.25 of the PUPIL's width - plus the frame-level requirement that a visible dark pupil remains after the catchlight.

## Dec 15 02:5x - the catchlight field, with two conditions, proved on a frame where the answer is known to be wrong

Built to Main's spec: bright relative to the IRIS'S OWN MEAN by a stated margin AND inside the PUPIL'S own box.

PROVED ABLE TO FAIL, as asked: on our current frame it reports NONE. Our pupil is 1 x 2 px, so there is no room for a highlight inside
it at any threshold - and the catchlight we can see in the frame sits on the IRIS, outside the pupil's box, which is exactly what the
second condition excludes. If it had reported a catchlight, the field would have been reaching outside the pupil.

THE MARGIN IS A MEASUREMENT, NOT A TUNING, and this is the second thing the field found. At margin 0.10 it returned NOTHING ON THE
REFERENCE ITSELF. The reason: the reference's highlight sits only about 0.08 of full scale above its own iris's mean luminance, while
ours sits about 0.45 above it. A large soft source gives a broad highlight barely brighter than the iris; a small distant source gives a
compact bright one. So the margin has to sit below 0.08 to see the reference's highlight at all, and it is set to 0.05 with that reason
written in the code rather than a number that happened to work.

MEASURED, both sides, margin 0.05:
  ours                        pupil 1x2,  share 0.067, catchlight NONE (correct: no room inside the pupil)
  reference at our scale      pupil 17x9, share 0.586, catchlight 4x2 = 0.235 of the pupil's width
  reference raw               pupil 21x11, share 0.583, catchlight 6x2 = 0.286 of the pupil's width
Main's predicted 0.15..0.25 is hit at our magnification, and the ratio is stable across scale.

The field is REPORTED AND NOT GATED, for the same reason bodyRange is: on this build it is legitimately absent, and gating it would print
a red for the very thing the frame is telling us is wrong, which trains the reader to ignore it. It becomes gated in the pupil unit, where
the reference's 0.235 of the pupil is the target.

## Dec 15 03:0x - the pupil and the catchlight as one object: the bead is gone

Three knobs, one object: the pupil boundary 0.19..0.235 -> 0.58..0.64 rad, the catchlight cap 0.93..0.975 -> 0.975..0.995 (0.367 of the
eye's radius -> 0.207, the reference's own fraction of the eye's width), and the catchlight's emission multiplier 1.4 -> 0.25.

PREDICTED, THEN MEASURED:
  eyePupilShare   0.067 -> 0.600   (predicted 0.55..0.62, reference 0.586 +-0.04)   PASS
  pupil bbox      1x2   -> 9x8     (predicted ~9x9; width right, height overshoots by half - the elongation unit)
  catchlight      NONE  -> 3x3     = 0.333 of the pupil (predicted 0.15..0.25)      MISSED HIGH
  margin over iris mean  +0.45 -> +0.351 (predicted +0.06..+0.10)                   MISSED HIGH, badly
  bodyMed 0.7521 -> 0.7507, front and bodyPx unchanged.

FRAME: the bead is gone. A dark pupil with an amber ring around it, which is the reference's structure, where before it was a copper
bead with a pinhole. Main's frame-level acceptance is met.

### The margin miss is the finding, and it is not the emission
The emission multiplier was cut 5.6x and the margin only fell 0.45 -> 0.35. So the bright pixel inside the pupil is NOT the catchlight's
emission term. The shipped eye material is ROUGHNESS 0.05 and SPECULAR 1.0 - a mirror pointed at a bright tank - which is the same cause
already recorded in eye.gdshader for the interior rendering pale. THE CATCHLIGHT'S CONTRAST IS A ROUGHNESS PROBLEM, NOT AN EMISSION ONE,
and uEyeRough exists but is only honoured when uEyeVal is set, which the shipped build never does. That is the next unit and it needs the
shipped path to honour a roughness uniform.

### Two reference-anchored fields are now red, and the reason is the instrument
irisR 0.7203 -> 0.8063 and irisG 0.4511 -> 0.4925 with THE ALBEDO UNTOUCHED. The iris ring is sampled at 0.6..0.9 of the amber blob's
radius from its centroid; with a 9 px pupil inside a 15 px field the blob is a thin annulus whose centroid sits in the pupil, so the
sampled annulus lands on the annulus's inner, brightest edge. Same class as the pupil finding, now hitting the colour: THE IRIS COLOUR
FIELD CANNOT CERTIFY THE IRIS COLOUR ONCE THE PUPIL IS LARGE. It needs a sample taken from the amber pixels themselves, added as a new
field rather than redefining these two - and until it exists these two stay RED, on purpose, rather than being re-anchored to a build.

## Dec 15 03:1x - the roughness sweep falsifies my own hypothesis, and the margin's real lever falls out of it

Two changes, both reversible and both proved by a measurement:
1. The shipped path now honours its own uniforms: `ROUGHNESS = uEyeRough; SPECULAR = uEyeSpecP;` with the same defaults (0.05, 1.0), so
   nothing changes by itself - the frame hash is unmoved at the default - and FT_EYEROUGH becomes live on the path that ships. Before this
   both uniforms were dead unless uEyeVal was set, which the shipped build never sets.
2. The roughness sweep Main asked for, at 0.05 / 0.12 / 0.20 / 0.30:

     roughness   margin over iris mean   pupil   catchlight
       0.05            +0.351            9x8     3x3 = 0.333
       0.12            +0.350            9x8     2x4 = 0.222
       0.20            +0.342            8x8     3x3 = 0.375
       0.30            +0.323            8x8     3x3 = 0.375

THE MARGIN DOES NOT FOLLOW ROUGHNESS: +0.351 to +0.323 across a sixfold change, which is not a lever and not a cliff. MY ROUGHNESS
HYPOTHESIS IS FALSIFIED. It was plausible - ROUGHNESS 0.05 with SPECULAR 1.0 is a mirror - and it is wrong, and the sweep is what says so.

WHERE THE MARGIN ACTUALLY COMES FROM, read off the numbers already in hand: the emission multiplier is 0.25 in the shipped branch (grep
confirms it, and the shipped branch is the mix's FIRST argument) and the margin fell only 0.45 -> 0.35 when it went 1.4 -> 0.25. That is
consistent with clipping: at 1.4 the emission saturates the pixel to 1.0, at 0.25 the pixel is base + 0.25k = 0.912 with the local base
around 0.62. So the highlight is the emission PLUS a base that is already as bright as the iris - the reflection is the iris's own
specular, and the emission rides on top of it. To reach +0.08 the multiplier needs to be about 0.02, not 0.25. That is the next unit's
number and it is derived from two measurements rather than fitted.

## Dec 15 03:2x - a clipped channel reports insensitivity whatever drives it, and the shader's uniform census

### The generalisation, from Main, earned by the falsified roughness hypothesis
WHEN A LARGE PERTURBATION PRODUCES A SMALL CHANGE, CHECK WHETHER THE QUANTITY IS CLIPPED BEFORE CONCLUDING THE LEVER IS WEAK. The
emission multiplier went 1.4 -> 0.25, a 5.6x cut, and the margin moved only 0.45 -> 0.35, which reads as "not the emission". It was
the emission: at 1.4 the pixel was saturated at 1.0, so the channel could not respond at all, and at 0.25 it is base + 0.25k = 0.912.
A saturated channel is a number that is true and cannot respond - the same shape as a column sitting on its own resolution floor. The
measurement was right and the inference was wrong, and the only defence is to look for a ceiling before reading a small response as a
weak lever.

### The uniform census Main asked for, because this is the second dead parameter in this lane
Every uniform in eye.gdshader, and whether the SHIPPED path honours it. The shipped path never sets uEyeVal, so anything read only
inside `if (uEyeVal > 0.5) { ... }` (lines 112..136) or selected only by it does nothing in the build that ships.
  uPhase uAmp uBend uLimp uT uShim uLook uOut uCenter uChain   LIVE - vertex and the head's breathing
  uDark                                                        LIVE - line 149, tints the fish's dark morph
  uEyeRough uEyeSpecP                                          LIVE since Dec 15 03:1x (were DEAD before, honoured only under uEyeVal)
  uEyeVal                                                      the switch itself
  uEyeCut        line 113, INSIDE the block                    DEAD ON THE SHIPPED PATH
  uEyeArc        line 127, INSIDE the block                    DEAD ON THE SHIPPED PATH
  uEyeArcC       line 132, INSIDE the block                    DEAD ON THE SHIPPED PATH
  uEyeSpec       line 162, the SECOND argument of the emission mix, selected only when uEyeVal > 0.5   DEAD ON THE SHIPPED PATH
That is four uniforms that exist, are settable from main.gd, and do nothing in the build that ships, plus the two that did until today.
Two instances of this family in one lane is a pattern, not bad luck: THE SHIPPED PATH HAS PARAMETERS WIRED TO NOTHING, and any unit
spent tuning one is spent on nothing. Read this census before touching an eye uniform.

### The before image for the margin unit is kept in the repo, not in /downloads
shots/eye_margin_before_d14ba66.png is the eye at d14ba66, side by side with the reference at our magnification: the bead is gone but the
highlight is still about five times too bright, and that difference is subtle enough that it cannot be judged from memory a few runs
later. shots/eye_field_after_d86927f.png and shots/eye_radius_before_2dc0647.png are the two earlier states, so the whole eye sequence
travels in the bundle rather than depending on a scratch directory that may not survive the box.

## Dec 15 03:3x - the emission is not the lever either, and the "highlight five times too bright" was my own field's box

Three renders with the emission multiplier sweepable (uEyeEmit, default 0.02, hook FT_EYEEMIT; the three frame hashes all differ, so the
hook is live and the uniform is honoured):
  emission 0.02   margin inside the true pupil +0.083   (widened box: +0.354)
  emission 0.06   same fields as 0.02
  emission 0.50   margin inside the true pupil +0.071
The margin barely moves across a 25-fold change, and it is already at the reference's +0.08 +-0.02 at every value. SO THE CATCHLIGHT'S
CONTRAST WAS AT TARGET ALL ALONG AND THE EMISSION IS NOT THE LEVER.

### The cause: my own field widened the pupil's box by one pixel, and that pixel is the iris
Measured both ways on the same frame: inside the pupil's own box the brightest pixel is 0.641 against an iris mean of 0.558, a margin of
+0.083; the box widened by one pixel reports +0.354 and puts its brightest pixel at the box's TOP-RIGHT CORNER, off the pupil and on the
iris. A 9 px pupil inside a 15 px iris has the iris one pixel away. THREE UNITS CHASED A NUMBER THAT THIS LINE CREATED, and the lesson is
the same as the clipping one in a different dress: the field's own definition moved the measurement further than any knob in the shader.

### And the tight box breaks the other side, which is the part still open
With the box tightened, the reference reports NONE and ours reports 1x1. With it widened, the reference reports 4x2 = 0.235 and ours a
false 3x3 on the iris. THE FIELD CANNOT USE ONE BOX RULE FOR BOTH SIDES: the reference's highlight sits ON the pupil's rim, so the box
must reach the rim, and our iris is one pixel from the pupil, so reaching the rim reaches the iris. The next definition has to be
box-independent - the brightest pixel within 1.2x the pupil's own half-width, expressed against the pupil's own mean rather than the
iris's - and until it exists the catchlight size is NOT comparable across the two sides and the 0.15..0.25 acceptance cannot be judged.

KEPT: uEyeEmit at 0.02 with the FT_EYEEMIT hook. The choice is free on the measurement (both ends of the range land on the reference's
margin), so it is made for the dimmer highlight the reference shows rather than for a number, and it is reversible with one env var.

## Dec 15 03:4x - the field now passes a known-answer test, and the test then retired the acceptance it was built for

THE BOX-INDEPENDENT FIELD, third definition. It decides what counts as a highlight against the PUPIL'S OWN MEAN (uniformly dark on both
sides) and searches a disc of the pupil's own half-width plus two pixels around the pupil's own centroid, with one rule added because the
negative control failed in its first run: A COMPONENT THAT TOUCHES THE SEARCH DISC'S EDGE IS NOT A HIGHLIGHT, IT IS THE IRIS OR THE
BACKGROUND. Without it the field returned 21 x 21 - the whole disc - on all three synthetics.

tools/test_catchlight.py, three synthetics with known answers:
  S1 highlight well inside a dark pupil of known radius        -> 4 x 2   OK
  S3 NEGATIVE CONTROL, no highlight inside, bright ring outside -> NOTHING OK
  S2 highlight contiguous with the iris, on the pupil's rim     -> NOTHING, asserted as a DOCUMENTED LIMITATION: a patch brighter than
     the iris that touches it is one connected component and no brightness rule can separate them. The reference presents this case,
     which is why both earlier box rules broke on it in opposite directions.

### The test then retired the acceptance: THE REFERENCE HAS NO CATCHLIGHT INSIDE ITS PUPIL
Printed the luminance map of the reference's own pupil box, x 348..368 y 117..127. The interior is 0.00 to 0.04 across every row. The only
bright pixels are at the box's EDGE - 0.57 and 0.56 at the corners, 0.15 on the rim - and those are the iris. OURS is the same: interior
0.05 to 0.07, bright values only at the box's right edge, 0.91 and 0.83, the iris.
So the reference's "highlight", the +0.08 over its iris mean and the 4 x 2 at 0.235 of its pupil, WAS THE IRIS AT THE BOX'S RIM - the same
artifact as ours, on both sides, symmetrically. The reference eye in f_024 has a dark pupil with NO catchlight in it.
THE ACCEPTANCE "catchlight 0.15..0.25 of the pupil's width" IS WITHDRAWN. It was never a property of the reference; it was a property of a
box edge. Three units chased it. What the frame shows in both eyes is a soft sheen on the pupil's rim (0.15 on the reference, 0.23..0.30
on ours) and no interior highlight, which is what the build now draws.

## Dec 15 03:5x - the iris colour is not one number, and ours runs the gradient the wrong way

NEW FIELD: iris_outer_colour, sampled from the amber blob's OWN PIXELS in the outer half of the blob's own extent, so a disc and a ring of
the same material give the same answer. That invariance is the property the old irisR/G/B fields lack and it is asserted, not assumed:
tools/test_iris_colour.py draws a solid amber disc and the same amber as a ring around a big pupil and requires both to return
(0.720, 0.450, 0.260). Both do, to the digit.

AND THE REAL FRAMES SAY SOMETHING THE OLD FIELDS COULD NOT:
                          old field (annulus at 0.6..0.9 of the blob)      irisOuter (outer half of the amber pixels)
  reference at our scale        0.704 0.442 0.247                              0.782 0.572 0.470
  ours                          0.805 0.489 0.262                              0.677 0.453 0.309
THE TWO FIELDS DISAGREE IN SIGN. The old field says our iris is too BRIGHT by +0.10/+0.05; the new one says it is too DARK by
-0.11/-0.12/-0.16. Both are true because they sample different radii of a gradient:
  THE REFERENCE'S IRIS RUNS DARK INSIDE TO PALE OUTSIDE - 0.70/0.44/0.25 at the inner part, 0.78/0.57/0.47 at the rim, with blue more
  than doubling. That is the bright band along the top of its eye.
  OURS RUNS PALE INSIDE TO DARK OUTSIDE - 0.805/0.489/0.262 then 0.677/0.453/0.309. The ramp in eye.gdshader is
  mix(bright, dark, smoothstep(1.36, 1.50, ang)), i.e. darkening outward, which is the opposite of the reference.
So the iris's colour is NOT a scalar and the two red channels are not "the iris is the wrong colour": the direction of the gradient is
wrong. That is the unit, and it is the same area as the rim sheen Main flagged (0.15 on the reference against 0.23..0.30 on ours).
