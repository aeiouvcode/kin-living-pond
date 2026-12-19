# Provenance of the served Godot pages

## /goldfish-godot-proc/ - the pack in this repo, and the source that built it

- The served page loads `goldfish-godot-proc/gdd82b1d.pck`, 253,056 bytes,
  sha256 `99218993f64dc6bc...`.
- That pack was built from commit `dd82b1d` (2026-12-18 07:13:51Z, "the
  perturbation arm cannot be asked for a displacement that skips the pale
  fish"). The export name `gdd82b1d` is that sha with a `g` prefix.
- `dd82b1d` is on branch `comp-restore-fixed`, the only branch whose history
  contains it: `compare/dd82b1d...comp-restore-fixed` is ahead 2, behind 0.
  `arm-isomask` is behind it by 2, `comp-restore` diverged, and neither `main`
  nor `godot-prototype` contains it.
- Evidence rather than inference: `res://main.gdc` in that pack (83,659 bytes)
  decompresses from its zstd frame to a 285,724-byte constant buffer that
  contains 1.45, 0.16, -7.8 and -7.2 once each, and contains 0.5247, 0.4329,
  -5.8 and -2.9 zero times. Those four absent numbers are introduced by the two
  commits after `dd82b1d` - `SC_MOOR` 0.5247, `SC_PEARL` 0.4329, `NEAR_Z` -5.8,
  the pearl's station at -2.9 - and 1.45 is the pale lever those commits delete.
  So the served pack is the pre-composition build.
- Tag `served-pack-2026-12-18` points at `dd82b1d`. `git checkout
  served-pack-2026-12-18` gives the exact tree that produced the served pack.
- `_source/godot/` was taken from `dd82b1d`, not from a branch tip, so the
  source here and the served pack agree exactly. `comp-restore-fixed`'s tip is
  two commits newer and rebuilds a different aquarium: the composition change
  moves both fish and replaces the pale's 1.45 lever with a single scale factor
  per fish.
- Negative result worth keeping: all twelve `.gdshader` and `.json` entries in
  the pack are byte-identical at `dd82b1d`, at the `comp-restore-fixed` tip and
  at the `arm-isomask` tip. The shaders discriminate nothing; only the compiled
  script does. That is why numeric constants were the instrument here rather
  than file hashes.

## /goldfish-godot/ - not reproducible

Its `main.gd` was never committed on any branch. The pack carries it only as
`main.gdc`, compiled then zstd, and no decompiler was available. Its two
shaders are recovered in `_recovery/goldfish-godot-2026-12-03/`; its assets and
project settings match commit `98f93c6` byte for byte. A rebuild would be a near
match, not the page that is served. See that directory's README for the full
account and the extraction recipe.

## Why the source was copied rather than merged

`main` and the source branches share no common ancestor: `compare/main...comp-restore-fixed`
and `compare/main...arm-isomask` both return 404. Their trees overlap on exactly
two paths, `.gitignore` and `LANE-RECORD.md`, and the branch tree carries 172
files including a 1.4 MB `LANE-RECORD.md`, `tools/` and `shots/`. Merging would
need `--allow-unrelated-histories`, would conflict on both shared paths, and
would publish the lane record and its screenshots from the site root. Copying
the build commit's source into `_source/` puts the same files in the repository
without any of that. The leading underscore keeps Jekyll from publishing them:
there is no `.nojekyll` on `main`, which is also why `_recovery/` is not served.
