"""THE WATER'S OWN BRIGHT TAIL, MEASURED ON WATER PIXELS ONLY.

WHY. Main's question is whether the recorded reference water band - p75 170.7, p90 207.3, glint above 220 in 5.6 per cent of the band - was
taken over a region that contains BLOSSOMS. Pale pink-white petals are exactly a bright tail with a fat upper quartile, and if they were in
the band then "our water is compressed against the reference's" is a mixture: two classes on their side, one on ours.

THE FIX IS A CONSTRUCTION, NOT A REGION. A blossom is not blue-dominant and water is: on these frames water has B - R of about +0.19 and
the pale petals are near zero or negative. So the statistic is taken over BLUE-DOMINANT PIXELS ONLY (B - R > 0.06), which cannot contain a
petal, a fish or a caption, and needs no horizon, no band and no box. Every frame is measured the same way, so the six setups the contact
sheet revealed can be compared to each other and to our render on one rule.

WHAT IT PRINTS, per image: the pixel count, the median, p75, p90, p99, and the fraction above 220/255. The fraction is the number the
"glint" claim is about; the percentiles are the ones already on the record. Values are on the 0-255 scale to match the recorded figures.

USAGE
  python3 tools/watertail.py '/tmp/ref/f_*.png' /tmp/ZBASE/f_23.50.png
"""

import glob
import sys

import numpy as np
from PIL import Image

CHROMA = 0.06
GLINT = 220.0 / 255.0


def stat(path):
    a = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0
    blue = (a[:, :, 2] - a[:, :, 0]) > CHROMA
    if blue.sum() < 500:
        return None
    L = (0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2])[blue]
    return dict(n=int(blue.sum()), share=100.0 * blue.mean(),
                p50=255 * np.percentile(L, 50), p75=255 * np.percentile(L, 75),
                p90=255 * np.percentile(L, 90), p99=255 * np.percentile(L, 99),
                glint=100.0 * (L > GLINT).mean())


def main():
    paths = []
    for arg in sys.argv[1:]:
        paths.extend(sorted(glob.glob(arg)) or [arg])
    print("%-12s %7s %6s %7s %7s %7s %7s %7s" % ("image", "px", "blue%", "p50", "p75", "p90", "p99", ">220%"))
    rows = []
    for p in paths:
        s = stat(p)
        name = p.split("/")[-1][:-4]
        if s is None:
            print("%-12s no blue-dominant pixels" % name)
            continue
        rows.append((name, s))
        print("%-12s %7d %6.1f %7.1f %7.1f %7.1f %7.1f %7.2f"
              % (name, s["n"], s["share"], s["p50"], s["p75"], s["p90"], s["p99"], s["glint"]))
    if rows:
        for key in ("p75", "p90", "p99", "glint"):
            v = np.array([r[1][key] for r in rows])
            print("  %-5s across %d images: median %.1f   range %.1f to %.1f" % (key, len(v), np.median(v), v.min(), v.max()))


if __name__ == "__main__":
    main()
