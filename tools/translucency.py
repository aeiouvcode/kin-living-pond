"""FIN VERSUS BODY BY A TRANSLUCENCY COORDINATE, NOT A THRESHOLD.

WHY. On f_021 to f_027 the pale fish is translucent against a plain blue field, which makes it the first setup where this is possible at all:
a fin's pixels are a BLEND of fish tissue and water, and the body's are not. So in colour space water and body are two points, the fin lies
on the segment between them, and position along that segment is a translucency coordinate - graded, physical, and monotone from the body
outward. The fin/body boundary is then where that coordinate saturates, not where a luma cut happens to fall, and the separation is a
projection instead of a threshold. Main's construction, built here.

THE COORDINATE. W is the water colour, taken as the median of the frame's blue-dominant pixels. B is the body colour, taken as the median of
the pixels in the fish region that lie furthest along the water-to-fish direction - the most opaque tissue present, which is the body. Every
pixel then gets t = <p - W, B - W> / |B - W|^2: 0 at pure water, 1 at body.

WHY IT CANNOT BE FOOLED BY THE CAPTION. The caption is white text, near-neutral, and would sit high on any brightness scale. The coordinate
is built from the median-filtered image (9 px), which removes text strokes and the fin's own ribs, so the text never enters the projection;
the unfiltered image is used for the final luma samples only.

WHAT IT REPORTS. The outer extent of any fish tissue (t above a small floor, connected to the root) is the FIN'S FREE EDGE; the region where
t saturates (t above the body floor) is the BODY CORE, and its outline is the seam that must NOT be counted as free edge. Both are drawn on
the overlay: cyan for the free edge, magenta for the body core. Nothing is measured here - the scallop comes after the overlay is checked.

USAGE
  python3 tools/translucency.py --image /tmp/ref/f_021.png --root 700 300 --dump /tmp/tl21.png
"""

import argparse

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

DENOISE_PX = 9
BLUE_CHROMA = 0.06
FIN_FLOOR = 0.10      # t above this is any fish tissue at all
BODY_FLOOR = 0.85     # t above this is opaque body
WATER_TOL = 0.10


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--root", type=float, nargs=2, default=None,
                    help="a point on the fish; default is the centroid of the tissue region")
    ap.add_argument("--dump", default=None)
    ap.add_argument("--label", default="image")
    ap.add_argument("--cream", type=float, nargs=3, default=(1.0, 0.94, 0.88),
                    help="the declared far end of the axis, in 0-1 RGB; default is the shader's pale-fin base albedo")
    a = ap.parse_args()

    im = Image.open(a.image).convert("RGB")
    rgb = np.asarray(im, dtype=np.float64) / 255.0
    L = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
    Ls = ndi.median_filter(L, size=DENOISE_PX)
    rgbs = np.stack([ndi.median_filter(rgb[:, :, k], size=DENOISE_PX) for k in range(3)], axis=2)

    blue = (rgb[:, :, 2] - rgb[:, :, 0]) > BLUE_CHROMA
    if blue.sum() < 500:
        print("%-8s no blue-dominant pixels - no water colour" % a.label)
        return
    W = np.median(rgbs[blue], axis=0)

    # THE BODY ANCHOR BY HUE, NOT BY DISTANCE FROM WATER (Dec 14 19:2x). The first version took the non-water pixels furthest from the
    # water colour, and on a pale fish those are nearly the same colour as the fin's brightest pixels: the line came out 0.567 long and
    # every tissue pixel saturated on it, t stuck between 0.55 and 0.71 with a body core of 1,393 px out of 101,393. The body of this fish
    # is warm cream and its fins are a cooler translucent white, so the anchor is the median of the tissue pixels with the HIGHEST R-B -
    # the warm core - and the projection is then onto the water-to-cream line.
    d0 = np.linalg.norm(rgbs - W, axis=2)
    tissue0 = ndi.binary_opening((~blue) & (d0 > 0.10), np.ones((3, 3)))
    rb = rgbs[:, :, 0] - rgbs[:, :, 2]
    if tissue0.sum() < 200:
        print("%-8s not enough non-water colour to anchor the body" % a.label)
        return
    # THE AXIS IS NOW EXTERNAL AND CONSTANT (Main, Dec 14 19:5x). Deriving the far end of the axis from the top decile of R-B WITHIN THE
    # TISSUE made t a coordinate whose origin and unit both came from the image being measured: when the fin's opacity changed, the body
    # anchor moved from t 1.013 to 0.352 and the fin/body overlap flipped sign, so "the fin's t went from A to B between two arms" was a
    # comparison between two different coordinate systems wearing the same name. The origin stays at the water, which is most of the frame
    # and moved by 0.001 across that same change, and the far end is a DECLARED CREAM - the pale fin's own base albedo in the shader,
    # (1.0, 0.94, 0.88) - so the unit is the same on every image and t is comparable across renders. The body's own colour is still
    # measured, but only as a LABEL for reporting, never as the axis.
    B = np.array(a.cream, dtype=float)
    v = B - W
    t = ((rgbs - W) @ v) / float(v @ v)
    # THE PERPENDICULAR RESIDUAL (Main, Dec 14 19:4x): if the fin is genuinely a blend of water and body its pixels lie ON the water-to-body
    # line and this is small, which makes t a true translucency coordinate. If the fin is a different colour in a different direction the
    # residual is large with t stuck in the middle, and then no projection along this axis can separate it.
    proj = np.einsum("ijk,k->ij", rgbs - W, v / np.linalg.norm(v))
    resid = np.linalg.norm((rgbs - W) - proj[:, :, None] * (v / np.linalg.norm(v)), axis=2) / np.linalg.norm(v)

    # THE TISSUE FLOOR HAS TO CLEAR THE WATER'S OWN t DISTRIBUTION (Dec 14 19:5x). A fixed floor of 0.10 is below the 99th percentile of
    # our water's t (0.142), so on a render with the blossoms hidden the "tissue" region became the whole water column and the boundary
    # traced the tank walls and the waterline instead of the fin. The floor is now set from the image's own water: water p99 plus a margin,
    # never below the old fixed floor. This is the same rule as the Otsu check - a cut has to be compared to a known class before it is used.
    # THE FLOOR CANNOT BE RAISED OUT OF THE PROBLEM. Setting it from the water's own p99 was tried and it overcorrects: on f_021 the water's
    # t p99 is 0.718, above the fin's own p10 of 0.365, so a floor that clears the water also cuts the fin away (17 boundary points left).
    # Water and fin OVERLAP on t on that frame and the separation there works only because the CONNECTED REGION does the work - the region
    # containing the root is the fish, and the water's bright tail is not connected to it. The floor stays fixed and the overlap is printed
    # instead, so a frame where no floor can separate water from fin says so rather than being tuned until it looks right.
    water_t = t[blue]
    floor = FIN_FLOOR
    print("  tissue floor %.3f   water t p99 %.3f" % (floor, float(np.percentile(water_t, 99.0))))
    fin = ndi.binary_opening(t > floor, np.ones((3, 3)))
    lab, n = ndi.label(fin)
    if n == 0:
        print("%-8s no tissue region at all" % a.label)
        return
    if a.root is not None:
        rid = lab[int(a.root[1]), int(a.root[0])]
        if rid == 0:
            # snap to the nearest labelled pixel
            ys, xs = np.nonzero(fin)
            j = int(np.argmin((xs - a.root[0]) ** 2 + (ys - a.root[1]) ** 2))
            rid = lab[ys[j], xs[j]]
    else:
        sizes = ndi.sum(fin, lab, range(1, n + 1))
        rid = int(np.argmax(sizes)) + 1
    tissue = lab == rid
    body = tissue & (t > BODY_FLOOR)
    ys, xs = np.nonzero(tissue)
    root = np.array([xs.mean(), ys.mean()])
    R = float(np.hypot(xs - root[0], ys - root[1]).max())

    bg = float(np.median(L[blue]))
    bnd = tissue & ~ndi.binary_erosion(tissue, np.ones((3, 3)))
    bys, bxs = np.nonzero(bnd)
    ang = np.arctan2(bys - root[1], bxs - root[0])
    cls = np.zeros(len(bys), dtype=np.int8)
    for i in range(len(bys)):
        c, s_ = np.cos(ang[i]), np.sin(ang[i])
        run_ok, settled, rr = 0, False, 1.0
        while rr < 0.35 * R:
            xi, yi = int(round(bxs[i] + rr * c)), int(round(bys[i] + rr * s_))
            if not (0 <= yi < L.shape[0] and 0 <= xi < L.shape[1]):
                break
            if abs(float(L[yi, xi]) - bg) <= WATER_TOL:
                run_ok += 1
                if run_ok >= 4:
                    settled = True
                    break
            else:
                run_ok = 0
            rr += 1.0
        cls[i] = 1 if settled else 3

    print("%-8s W %s  B %s  |B-W| %.3f  tissue %d px  body %d px  R %.1f px"
          % (a.label, np.round(W, 3), np.round(B, 3), np.linalg.norm(v), int(tissue.sum()), int(body.sum()), R))
    print("  free edge: %d boundary points, %d water-facing (%.1f%%)"
          % (len(bys), int((cls == 1).sum()), 100.0 * (cls == 1).mean()))

    # THE THREE-CLASS CHECK, BEFORE ANY BOUNDARY IS TRUSTED (Main, Dec 14 19:4x). Water, body and fin each get their own distribution of
    # t and of the perpendicular residual, and if the three overlap on BOTH the projection cannot separate them and the honest answer is to
    # stop rather than to tune a boundary until it looks right.
    warm = tissue & (rb > np.percentile(rb[tissue], 90.0))   # a LABEL for the report only; the axis above does not use it
    dist_body = ndi.distance_transform_edt(~warm) if warm.any() else np.zeros_like(L)
    fin_cls = tissue & (~warm) & (dist_body > 40.0)
    groups = (("water", blue), ("body", warm), ("fin", fin_cls))
    print("  %-6s %8s %-22s %-22s" % ("class", "n", "t median [p10-p90]", "residual median [p10-p90]"))
    stats = {}
    for nm, msk in groups:
        if msk.sum() < 50:
            print("  %-6s %8d  too few pixels" % (nm, int(msk.sum())))
            continue
        tv = t[msk]
        rv = resid[msk]
        stats[nm] = (tv, rv)
        print("  %-6s %8d  %6.3f [%6.3f-%6.3f]     %6.3f [%6.3f-%6.3f]"
              % (nm, int(msk.sum()), np.median(tv), np.percentile(tv, 10), np.percentile(tv, 90),
                 np.median(rv), np.percentile(rv, 10), np.percentile(rv, 90)))
    if "fin" in stats and "body" in stats:
        ft, fr = stats["fin"]
        bt, br = stats["body"]
        ov_t = min(np.percentile(ft, 90), np.percentile(bt, 90)) - max(np.percentile(ft, 10), np.percentile(bt, 10))
        ov_r = min(np.percentile(fr, 90), np.percentile(br, 90)) - max(np.percentile(fr, 10), np.percentile(br, 10))
        print("  SEPARATION: t overlap %+.3f, residual overlap %+.3f  -> %s"
              % (ov_t, ov_r, "BOTH AXES OVERLAP - a projection cannot separate fin from body here"
                 if (ov_t > 0 and ov_r > 0) else "at least one axis separates the two classes"))
    # the translucency profile: t binned by distance from the body core, which is what "graded" should look like
    if body.any():
        dist = ndi.distance_transform_edt(~body)[tissue]
        tb = t[tissue]
        edges = np.percentile(dist, [0, 20, 40, 60, 80, 100])
        print("  translucency against distance from the body core:")
        for k in range(5):
            m = (dist >= edges[k]) & (dist <= edges[k + 1])
            if m.sum() > 20:
                print("    %5.1f to %5.1f px   n %5d   t median %.3f" % (edges[k], edges[k + 1], int(m.sum()), float(np.median(tb[m]))))

    # THE SCALLOP, ON THE FIN'S OWN WATER-FACING EDGE ONLY. Each water-facing boundary point is assigned to fin or body by the MEDIAN t of
    # the tissue within 20 px INWARD of it - the body is warm and the fins are not, and t separates the two with no overlap on these frames
    # (fin p90 0.720 against body p10 0.810 on f_021). Only the fin-assigned points are measured, so the body's own smooth outline is out
    # of the statistic by construction rather than by a filter on the answer.
    fin_edge = []
    for i in range(len(bys)):
        if cls[i] != 1:
            continue
        c, s_ = np.cos(ang[i]), np.sin(ang[i])
        vals = []
        for rr in (6.0, 10.0, 14.0, 18.0):
            xi, yi = int(round(bxs[i] - rr * c)), int(round(bys[i] - rr * s_))
            if 0 <= yi < L.shape[0] and 0 <= xi < L.shape[1] and tissue[yi, xi]:
                vals.append(float(t[yi, xi]))
        if vals and np.median(vals) < 0.78:
            fin_edge.append((float(ang[i]), float(np.hypot(bxs[i] - root[0], bys[i] - root[1]))))
    if len(fin_edge) >= 60:
        fe = np.array(fin_edge)
        order = np.argsort(fe[:, 0])
        a_f, r_f = fe[order, 0], fe[order, 1]
        nb2 = 720
        gr = np.linspace(-np.pi, np.pi, nb2, endpoint=False)
        mg = np.full(nb2, np.nan)
        ii = np.digitize(a_f, gr) % nb2
        for k, rv in zip(ii, r_f):
            if np.isnan(mg[k]) or rv > mg[k]:
                mg[k] = rv
        okk = np.isfinite(mg)
        best = run = 0
        for k in range(2 * nb2):
            if okk[k % nb2]:
                run += 1
                best = max(best, run)
            else:
                run = 0
        best = min(best, nb2)
        sel = np.nonzero(okk)[0]
        ms = mg[sel]
        step2 = 2 * np.pi / nb2
        kk = max(3, int(round(np.radians(30.0) / step2)))
        if kk % 2 == 0:
            kk += 1
        env2 = np.convolve(np.pad(ms, kk // 2, mode="reflect"), np.ones(kk) / kk, mode="valid")
        res2 = ms - env2
        depth2 = float(np.percentile(res2, 95) - np.percentile(res2, 5))
        lobes2 = 0
        for j in range(1, len(res2) - 1):
            if res2[j] > res2[j - 1] and res2[j] >= res2[j + 1] and res2[j] - min(res2[j - 1], res2[j + 1]) > 0.5:
                lobes2 += 1
        print("  FIN EDGE ONLY: %d points, %.0f deg contiguous arc, scallop depth %.2f px = %.3f of R, lobes %d"
              % (len(fin_edge), best * 360.0 / nb2, depth2, depth2 / R, lobes2))
    else:
        print("  FIN EDGE ONLY: only %d fin-assigned boundary points - not enough for a scallop" % len(fin_edge))

    if a.dump:
        d = ImageDraw.Draw(im)
        for i in range(len(bys)):
            if cls[i] == 1:
                d.point((int(bxs[i]), int(bys[i])), fill=(0, 255, 255))
        if body.any():
            bb = body & ~ndi.binary_erosion(body, np.ones((3, 3)))
            yy, xx = np.nonzero(bb)
            for j in range(len(yy)):
                d.point((int(xx[j]), int(yy[j])), fill=(255, 0, 255))
        im.save(a.dump)
        print("  overlay -> %s   cyan = water-facing free edge, magenta = body core outline" % a.dump)


if __name__ == "__main__":
    main()
