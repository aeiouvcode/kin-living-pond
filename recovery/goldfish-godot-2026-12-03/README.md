# Source recovered from the served goldfish-godot build (3 December 2026)

## Which of the two Godot pages can be rebuilt, and which cannot

These are two different statements and only one of them is true.

- **`/goldfish-godot-proc/` IS rebuildable.** Its source is on the branches
  `arm-isomask`, `comp-restore` and `comp-restore-fixed` - `project.godot`,
  `main.gd`, `main.tscn`, `procfish.gd`, `export_presets.cfg`, eleven shaders,
  `fish.json`, `fish_moor.json`, `scale.png`. The pack committed in this repo,
  `goldfish-godot-proc/gdd82b1d.pck` (253,056 bytes), is that source's output.
  What is wrong is placement, not existence: the source is on branches and the
  published site is on `main`, which carries only the packs.
- **`/goldfish-godot/` is NOT reproducible from anything we hold.** Its
  `main.gd` was never committed on any branch, and the pck carries it only as
  `main.gdc` - compiled, then zstd. Without a GDScript decompiler that text
  cannot be recovered, and no reconstruction from the token buffer was
  attempted. What has been recovered is its `water.gdshader` and
  `post.gdshader` (this directory), plus the fact that its assets and project
  settings match `98f93c6` byte for byte. A rebuild would be a near match, not
  the page that is served.

A future reader should take both statements together: the branch line is
rebuildable, the served glb page is not.

---

These two files are the water and post shaders that the live page at
`/goldfish-godot/` actually loads. They exist in no branch of this repository:
the build was pushed on 3 December with its artifacts only, and the project's
source first appears here on 11 December (commit `98f93c6`, "fishp source
snapshot") already carrying the water and post work that these two files
predate. They were recovered from the deployed build itself.

## What they are

| file | bytes | sha256 |
| --- | --- | --- |
| `water.gdshader` | 1,179 | `17c32427b875a22e644019e0d98ea2ba07850ce1a8f68d0892f3833cd63f180b` |
| `post.gdshader` | 2,877 | `84c54659b411c166c66ef235c4b47a601da27e6949c2bc44941d2cdb0da9e0bf` |

Both are byte for byte the entries `res://water.gdshader` and
`res://post.gdshader` inside
`https://aeiouvcode.github.io/kin-living-pond/goldfish-godot/index.pck`
(14,430,528 bytes, sha256 `06111085f4ddfe0042e148bd57d6b410cbce3e77617f444158ae369d6ba2cd3f`).

## How they were recovered

1. Download the pck.
2. Parse the file table: magic `GDPC`, pack format 2, Godot 4.3.0, 27 files, all
   flags 0 (uncompressed), `file_base` 2128. After the header and 16 reserved
   words comes a file count, then per file: path length, path, offset (relative
   to `file_base`), size, 16-byte md5, flags.
3. Shaders are stored as plain text, so those entries are the source as written.
4. `main.gdc` is not text. It is `GDSCd` followed by a zstd frame at offset 12;
   `zlib.zstdDecompressSync` (Node 22.24) takes it to a 118,764-byte token
   buffer. That buffer's string table contains `They come whimsically` once and
   `Feed them` once, and contains no `uNet`, `uCau` or `uWaterGrade` - which is
   what identifies the shipped script as predating `98f93c6` rather than merely
   differing from it.

## How the rest of the build lines up with `98f93c6`

- Identical: `body`, `eye`, `fin`, `ball`, `model` and `ripple` `.gdshader`,
  plus `fish.json` and `fish_moor.json`.
- Differ, and these files are the whole difference: `water.gdshader`
  (1,179 here against 1,886 at `98f93c6`) and `post.gdshader` (2,877 against
  4,103).
- `project.godot` at `98f93c6` matches the build's `project.binary`: name
  "KIN Goldfish", 4.3, GL Compatibility, viewport 540x960,
  canvas_items/expand, msaa 2.
- Not recoverable: the build's exact `main.gd` text, which ships compiled.
  The nearest committed source is `98f93c6`'s (40,208 bytes). Its only
  additions over the build are the `uNet` and `uWaterGrade` calls that these
  two shaders do not declare.

## Rebuilding or changing the served page

Use `98f93c6`'s `main.gd` with these two files in place of the snapshot's water
and post shaders. Godot will warn that `uNet` and `uWaterGrade` are unknown
uniforms; those effects do not exist in this pair, which is the point.

CAPTION TRAP: the captions live in `main.gd`'s scene table. `98f93c6` line 18
reads `"caps": ["They come whimsically", "Feed them"]`, which is the line the
live page shows. Every branch tip now reads "Here they come" instead, so a
rebuild from any descendant ships the new line, not the one on the page. Take
the caption from `98f93c6`, not from the newest branch.

## The waterline

The top edge in the served frame is this file's `uSurf` branch: `wl = uSurf +
sin(uv.x*14+t*1.3)*0.002 + sin(uv.x*31-t*0.9)*0.0012 + tilt*(uv.x-0.5)*0.03`, a
bright line `smoothstep(0.006,0.0,abs(uv.y-wl))*0.55`, and an air colour mixed
above it. The wave's spread comes from the two sine terms; the hard edge comes
from the 0.006 width of the line.

## Open follow-up

A lane with Godot can close the last gap: rebuild from `98f93c6`'s `main.gd`
plus these two files and diff the result against the served page. If it matches,
the build is fully reproducible; if it does not, the diff says what else differs.
