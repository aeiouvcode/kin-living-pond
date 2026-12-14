"""IS THERE FOLD-SCALE STRUCTURE IN THE FAN? MATCHED BY RESAMPLING THE FAN'S RADIUS TO A FIXED PIXEL COUNT.

WHY. The alongcorr high-pass was a 6 degree moving average, which is about 11 px at the reference's radius and about 7 px on ours because the fans are
different sizes in their frames. The fold scale is 15 to 29 px, so that window sat at the scale the result claimed was absent and it removed more on our
side than on theirs. Main's correction: a single angular width cannot fix this, because a window wide enough to clear the fold scale on the small fan is
wider than the fold scale on the large one. So the match is made by CONSTRUCTION - resample each fan so its radius is the same number of pixels, then
apply ONE window in pixels to both.

STATED BEFORE THE RUN, as Main requires:
  resample radius   200 px (the fan's radial extent R is scaled to 200 px on every image)
  profile radius    0.75 of R = 150 px, on every image, because R is 200 px on every image
  angular step      0.25 degrees, which at 150 px is 0.65 px of arc - the same on every image
  high-pass window  70 px moving average, about three times the fold period, so the fold passes at 82 per cent rather than being smoothed away
  fold period       9 degrees at 150 px = 23.6 px, identical on every image by construction

THE CRITERION, WRITTEN BEFORE ANY FRAME IS LOOKED AT:
  FOLD STRUCTURE PRESENT   first zero crossing of the angular autocorrelation at 10 px or more AND the autocorrelation at the fold period (24 px) at
                           0.25 or more
  ABSENT                   first zero crossing below 6 px, OR the autocorrelation at the fold period below 0.10
  UNDECIDABLE              anything in between

USAGE
  python3 tools/foldgate.py --image /tmp/ZBASE/f_23.50.png --label ours
"""

import argparse

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

TARGET_R = 200.0
PROFILE_R = 0.75
ANG_STEP_DEG = 0.25
WINDOW_PX = 70
FOLD_LAG_PX = 24
BLUE_CHROMA = 0.06


def luma(a):
    return 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]


def geometry(a):
    """Root, R and the water-facing angular span of the fan, from the frame's own water level."""
    L = luma(a)
    blue = (a[:, :, 2] - a[:, :, 0]) > BLUE_CHROMA
    if blue.sum() < 500:
        return None
    wp = float(np.percentile(L[blue], 99.0))
    m = ndi.binary_opening(L > wp, np.ones((3, 3)))
    lab, n = ndi.label(m)
    if n == 0:
        return None
    sizes = ndi.sum(m, lab, range(1, n + 1))
    reg = lab == (int(np.argmax(sizes)) + 1)
    ys, xs = np.nonzero(reg)
    root = np.array([xs.mean(), ys.mean()])
    R = float(np.hypot(xs - root[0], ys - root[1]).max())
    ang = np.arctan2(ys - root[1], xs - root[0])
    mean = float(np.arctan2(np.sin(ang).mean(), np.cos(ang).mean()))
    rel = np.angle(np.exp(1j * (ang - mean)))
    lo, hi = np.percentile(rel, 2), np.percentile(rel, 98)
    return root, R, mean, float(lo), float(hi)


def bilinear(L, x, y):
    x0, y0 = int(np.floor(x)), int(np.floor(y))
    fx, fy = x - x0, y - y0
    if x0 < 0 or y0 < 0 or x0 + 1 >= L.shape[1] or y0 + 1 >= L.shape[0]:
        return np.nan
    return (L[y0, x0] * (1 - fx) * (1 - fy) + L[y0, x0 + 1] * fx * (1 - fy)
            + L[y0 + 1, x0] * (1 - fx) * fy + L[y0 + 1, x0 + 1] * fx * fy)


def run(path, label):
    a0 = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64) / 255.0
    g = geometry(a0)
    if g is None:
        print("%-10s no fan geometry" % label)
        return
    root, R, mean, lo, hi = g
    s = TARGET_R / R
    im = Image.open(path).convert("RGB")
    im2 = im.resize((max(1, int(round(im.width * s))), max(1, int(round(im.height * s)))), Image.LANCZOS)
    a = np.asarray(im2, dtype=np.float64) / 255.0
    L = luma(a)
    root = root * s
    R = TARGET_R

    r = PROFILE_R * R
    angs = np.arange(mean + lo, mean + hi, np.radians(ANG_STEP_DEG))
    prof = np.array([bilinear(L, root[0] + r * np.cos(t), root[1] + r * np.sin(t)) for t in angs])
    ok = np.isfinite(prof)
    if ok.sum() < 100:
        print("%-10s profile too short (%d samples)" % (label, int(ok.sum())))
        return
    # keep the longest finite run
    best = cur = 0
    bs = cs = 0
    for i, v in enumerate(ok):
        if v:
            if cur == 0:
                cs = i
            cur += 1
            if cur > best:
                best, bs = cur, cs
        else:
            cur = 0
    prof = prof[bs:bs + best]
    arc_px_per_step = r * np.radians(ANG_STEP_DEG)
    k = max(3, int(round(WINDOW_PX / arc_px_per_step)))
    if k % 2 == 0:
        k += 1
    sm = np.convolve(np.pad(prof, k // 2, mode="reflect"), np.ones(k) / k, mode="valid")
    res = prof - sm
    res = res - res.mean()
    den = float(res @ res)
    if den <= 0:
        print("%-10s no variance in the profile" % label)
        return
    maxlag = 80
    ac = np.array([float(res[:-l or None] @ res[l:]) / den for l in range(maxlag)])
    zero = float("nan")
    for l in range(1, maxlag):
        if ac[l] <= 0:
            zero = l - 1 + ac[l - 1] / (ac[l - 1] - ac[l])
            break
    fold_steps = FOLD_LAG_PX / arc_px_per_step
    fold_ac = float(np.interp(fold_steps, np.arange(maxlag), ac))
    verdict = ("PRESENT" if (zero >= 10 and fold_ac >= 0.25) else
               "ABSENT" if (zero < 6 or fold_ac < 0.10) else "UNDECIDABLE")
    print("%-10s arc %5.0f deg  %4d samples  %.2f px/step  window %d px  fold %.1f steps  |  zero %5.2f px  ac(fold) %+.3f  -> %s"
          % (label, np.degrees(best * np.radians(ANG_STEP_DEG)), best, arc_px_per_step, WINDOW_PX, fold_steps, zero, fold_ac, verdict))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--label", default="image")
    a = ap.parse_args()
    run(a.image, a.label)


if __name__ == "__main__":
    main()
