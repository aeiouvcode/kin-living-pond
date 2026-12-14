"""FIND A REFERENCE FRAME WHOSE PALE FIN'S FREE EDGE IS AGAINST PLAIN OR DARK WATER, NOT A BRIGHT VEIL.

WHY. The connected-region margin cannot be made to work on f_004 by better instrumentation: at a threshold between water and peak every
bright thing in that frame - the veil, the blossoms, the pale background - is one connected object, and the search box is currently the
only thing holding the region down. Enlarging the box moves the crop edge rather than removing it, and unclipped the region grows to 88,839
px. Main's instruction is therefore to change the FRAME rather than the instrument: find a frame where the fin's free edge meets plain or
dark water, so the threshold problem is gone by construction. If no such frame exists in the sequence, then the scallop comparison is
UNAVAILABLE at this instrument rather than pending a better box, and that is a different answer that has to be reported as such.

HOW EACH FRAME IS SCORED, with no per-frame box and no hand-placed root, so the search cannot be steered by either:

  (1) the threshold is Otsu's on the frame's own luma, so it adapts to each frame's exposure instead of being fixed at one frame's value;
  (2) the SUBJECT is the largest connected bright component, and its centroid is the root;
  (3) the WATER LEVEL is the median luma of the frame's blue-dominant pixels (B - R > 0.06), which is a frame-independent way of asking
      "what does the water look like here" and does not depend on a hand-picked patch that moves with the camera;
  (4) each boundary point is walked outward until its luma settles, and classified water / dark fish / other;
  (5) the two numbers reported are the fraction of the boundary that is water-facing and the LONGEST CONTIGUOUS water-facing run in
      degrees about the centroid - the run is the part that could actually serve as a free edge, and a high fraction made of scattered
      single points is not one.

A frame is a candidate when the longest run is wide enough to hold several folds and the water fraction is high. Whether a candidate is
REAL is then decided by an overlay, which is written for the best few and must be looked at before anything is measured.

USAGE
  python3 tools/framesearch.py --dir /tmp/ref --pattern 'f_*.png' --dump-dir /tmp/fs --top 3
"""

import argparse
import glob
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

WATER_CHROMA = 0.06
WATER_TOL = 0.10
DARK_DROP = 0.20
NB = 720


def luma_rgb(path):
    a = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0
    return a, 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]


def otsu(L):
    hist, edges = np.histogram(L, bins=128, range=(0.0, 1.0))
    centers = 0.5 * (edges[:-1] + edges[1:])
    total = hist.sum()
    w0 = np.cumsum(hist)
    w1 = total - w0
    m0 = np.cumsum(hist * centers)
    mt = m0[-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        mu0 = m0 / w0
        mu1 = (mt - m0) / w1
        var = w0 * w1 * (mu0 - mu1) ** 2
    var[~np.isfinite(var)] = 0
    return float(centers[int(np.argmax(var))])


def score(path, dump=None, label=None):
    rgb, L = luma_rgb(path)
    # THE THRESHOLD MUST SIT ABOVE THE WATER LEVEL, NOT AT OTSU'S CUT. The first version used Otsu, and on these frames Otsu lands at
    # 0.42 to 0.49 while the water's own median is 0.677 - so the "bright region" it found was the water itself and the largest component
    # came out with R 331 to 619 px and a 360 degree water-facing run, which is the whole scene rather than a fin. The threshold is now
    # the same rule margin2.py uses: half way from the water level to the frame's peak.
    blue0 = (rgb[:, :, 2] - rgb[:, :, 0]) > WATER_CHROMA
    bg0 = float(np.median(L[blue0])) if blue0.sum() > 500 else float(np.percentile(L, 30))
    thr = bg0 + 0.5 * (float(np.percentile(L, 99)) - bg0)
    m = L > thr
    m = ndi.binary_opening(m, np.ones((3, 3)))
    lab, n = ndi.label(m)
    if n == 0:
        return None
    sizes = ndi.sum(m, lab, range(1, n + 1))
    region = lab == (int(np.argmax(sizes)) + 1)
    area = int(region.sum())
    ys, xs = np.nonzero(region)
    root = np.array([xs.mean(), ys.mean()])
    R = float(np.hypot(xs - root[0], ys - root[1]).max())

    blue = (rgb[:, :, 2] - rgb[:, :, 0]) > WATER_CHROMA
    bg = float(np.median(L[blue])) if blue.sum() > 500 else float(np.percentile(L, 30))

    bnd = region & ~ndi.binary_erosion(region, np.ones((3, 3)))
    bys, bxs = np.nonzero(bnd)
    ang = np.arctan2(bys - root[1], bxs - root[0])
    cls = np.zeros(len(bys), dtype=np.int8)
    WALK = 0.35 * R
    for i in range(len(bys)):
        c, s_ = np.cos(ang[i]), np.sin(ang[i])
        lowest, run_ok, settled, rr = 1.0, 0, False, 1.0
        while rr < WALK:
            xi, yi = int(round(bxs[i] + rr * c)), int(round(bys[i] + rr * s_))
            if not (0 <= yi < L.shape[0] and 0 <= xi < L.shape[1]):
                break
            v = float(L[yi, xi])
            lowest = min(lowest, v)
            if abs(v - bg) <= WATER_TOL:
                run_ok += 1
                if run_ok >= 4:
                    settled = True
                    break
            else:
                run_ok = 0
            rr += 1.0
        cls[i] = 1 if settled else (2 if lowest < bg - DARK_DROP else 3)

    grid = np.linspace(-np.pi, np.pi, NB, endpoint=False)
    face = np.zeros(NB, dtype=bool)
    idx = np.digitize(ang, grid) % NB
    face[idx[cls == 1]] = True
    # longest circular run of water-facing bins
    best = run = 0
    for k in range(2 * NB):
        if face[k % NB]:
            run += 1
            best = max(best, run)
        else:
            run = 0
    best = min(best, NB)
    frac = 100.0 * (cls == 1).mean() if len(cls) else 0.0
    run_deg = best * 360.0 / NB

    if dump:
        im = Image.open(path).convert("RGB")
        d = ImageDraw.Draw(im)
        for i in range(len(bys)):
            col = (0, 255, 255) if cls[i] == 1 else ((255, 60, 60) if cls[i] == 2 else (255, 200, 0))
            d.point((int(bxs[i]), int(bys[i])), fill=col)
        im.save(dump)
    return dict(area=area, R=R, thr=thr, bg=bg, frac=frac, run_deg=run_deg, nb=len(cls))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--pattern", default="f_*.png")
    ap.add_argument("--dump-dir", default=None)
    ap.add_argument("--top", type=int, default=3)
    a = ap.parse_args()
    files = sorted(glob.glob(os.path.join(a.dir, a.pattern)))
    rows = []
    print("%-10s %7s %7s %6s %6s %8s %6s" % ("frame", "area", "R", "thr", "bg", "water%", "run deg"))
    for f in files:
        r = score(f)
        if r is None:
            print("%-10s no bright region" % os.path.basename(f)[:-4])
            continue
        rows.append((r["run_deg"], r["frac"], f, r))
        print("%-10s %7d %7.1f %6.3f %6.3f %7.1f %6.0f"
              % (os.path.basename(f)[:-4], r["area"], r["R"], r["thr"], r["bg"], r["frac"], r["run_deg"]))
    rows.sort(key=lambda t: (t[0], t[1]), reverse=True)
    print("\nRANKED BY LONGEST CONTIGUOUS WATER-FACING RUN")
    for run_deg, frac, f, r in rows[:a.top]:
        print("  %-10s run %3.0f deg  water %.1f%%  R %.1f" % (os.path.basename(f)[:-4], run_deg, frac, r["R"]))
    if a.dump_dir:
        os.makedirs(a.dump_dir, exist_ok=True)
        for run_deg, frac, f, r in rows[:a.top]:
            out = os.path.join(a.dump_dir, os.path.basename(f))
            score(f, dump=out)
            print("  overlay -> %s" % out)


if __name__ == "__main__":
    main()
