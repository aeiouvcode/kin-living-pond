# Reference composition measurement

Source: the user's 25 s RYUKIN clip, 960x720 (4:3 LANDSCAPE), sampled at 2 fps into 50 frames.

Run `ffmpeg -i <clip> -vf fps=2 /tmp/ref/f_%03d.png`, then `python3 refext.py`.

Segmentation, stated so the numbers can be argued with:
- moor: luminance < 0.30, opening 2, largest component with area >= 2500 and width >= 80.
  Skipped on frames whose median luminance < 0.40 (the dark scenes), where the background
  itself is below the threshold and the mask would be the whole frame.
- pale fish: R - B > 0.02 and R > 0.35, opening 2 then closing 4, largest component with
  area >= 2500, solidity <= 0.88, aspect <= 3.5. Solidity separates it from the blossom
  heads, which are near-circular.

Known bias: the pale fish's translucent fins fall below the colour threshold, so its measured
width is a slight UNDER-measure, and any size ratio computed from it is a slight over-estimate.

Results (median / p10-p90 / range), 50 frames:
- fish in shot: 2 in 23 frames, 1 in 26, 0 in 1
- moor width, fraction of frame width: 0.329 / 0.197-0.619 / 0.192-0.755
- pale width: 0.223 / 0.129-0.331 / 0.062-0.398
- moor vertical (0=bottom): 0.501 / 0.205-0.770
- pale vertical: 0.562 / 0.241-0.765
- separation, fraction of frame width: 0.251 / 0.106-0.406 / 0.006-0.459
- smaller-silhouette bbox overlap: 0.000 / 0.000-0.354 / 0-1.0
- frames with a fish at an edge: 10 of 50 (20 percent)

The consequence for the game: the reference's fish are about a third and a fifth of the frame
width; ours measure about a half. That is why two fit there and not here.
