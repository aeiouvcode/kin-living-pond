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
