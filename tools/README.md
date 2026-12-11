# Measurement harness

Scripts that instrument the game for headless measurement. They patch a copy of
this project (never this tree) and run it under xvfb with the software GL driver.

- `hookpatch.py DIR` - adds FT_SEED, FT_MODE, FT_WARP (fast-forward the sim
  without rendering), FT_SHOT/FT_SHOTS (save PNGs at given frame numbers).
- `ftv.py DIR` - same as hookpatch, plus copies the project into DIR first.
- `ftlog.py DIR` - fast-forwards the sim and logs, per frame per fish: time,
  fish index, kind, position, world scale, projected head-to-tail length in px,
  camera z.
- `ftcand.py DIR FS SEP` - builds a candidate with an overridden fish scale
  (`FS`, 0 = as-is) and a minimum fish separation (`SEP`, 0 = off), and logs a
  screen-space bounding box per fish per frame.

Rules that make the numbers comparable (see RECORD.md in the site repo):
- render at 390x760 with `--resolution 390x760`; the tank's world width is
  derived from the viewport, so a different aspect is a different simulation;
- fix the seed (FT_SEED) and warp to an absolute sim time (FT_WARP frames at
  1/60 s);
- headless render is about 1.4 fps at 540x960 under llvmpipe. Never claim phone
  frame rate or motion feel from a headless run.

## logs/
- `sim_scale_px.csv` - t, fish, kind, x, y, z, world scale, projected length px, cam z
- `sim_positions.csv` - t, fish, x, y, z, dir x, dir y, dir z

## Retired instruments

**Bounding-box overlap (worst frame).** Retired 2026-12-11. It was built three
ways: eight spine samples with a fixed body-thickness offset, then a widening
tail fan, then a wider fan again. All three reported 0.0% overlap for builds
where the frames plainly show the pearl's tail lying across the moor. A
parametric cloud is a guess about a shape that is rendered, so it under-reports
by construction and cannot be fixed by widening it. Do not use the overlap
column in `logs/box_*.csv`.

Replacement, not yet built: render each frame, difference it against the
empty-tank frame, threshold the result to get the two fish masks, and report
- percent of frames in contact (masks touching or one component instead of two)
- minimum pixel gap between the masks, per frame.
Contact from the rendered pixels has no parameter to get wrong.

**Worst-frame minimum gap.** Also retired as a headline number: a single worst
moment and a distribution of moments answer different questions, and the
worst-frame gap ranked a build the eye saw passing through contact as the
widest. Report percent of frames in contact instead.

## Mask contact instrument (built 2026-12-11)

Measures whether the two fish touch, from rendered pixels rather than a model.

Method: render the frame, render the same t with the fish hidden (`FT_NOFISH=1`),
difference the two, threshold. `masklib.py` holds the runner and the analysis,
`maskrun.py` renders a sweep, `maskan.py` reports it.

**Threshold: a pixel counts as fish if any channel differs from the same-t
fish-hidden background by more than 12 of 255.** Chosen once, before any
measurement, and not moved since. If a later sweep needs it moved, that is a
finding about the instrument and both numbers get reported.

**Control (proves the mask is the fish and not the water):** render the tank with
the fish hidden twice at the same t and difference the two. Measured
2026-12-11: max absolute difference 0 over the whole frame, 0 pixels over the
threshold. The background is bit-reproducible at a fixed t, so caustics and the
water gradient cannot enter the mask.

**Known weakness:** the analysis pairs the two largest components, so it
misreports when a fish is partly out of frame (the mask splits and the gap looks
large). Count every component over 300 px and flag any component touching the
frame edge before trusting a gap number.
