"""LOBE COUNT ON A BAKED FLOWER TEXTURE, PLACED IN WATER AT A STATED APPARENT RADIUS.

WHY THIS EXISTS, and what it is not. The field does not draw a flower per blossom: main.gd bakes FOUR flower
textures at startup (flower_tex[0..3]) and each blossom draws one of them as a quad. So the petal count in the
tank is set by the bake, not by the render, and it can be measured on the object itself.

THE FIRST ATTEMPT FAILED AND ITS FAILURE IS THE POINT. petal_count.py derives its cut from the water: "not water"
is the frame's own water median plus a multiple of the water's own 20-80 percentile spread. Run directly on a bake
that fills its own 256 px frame, the median luminance comes out as the FLOWER (0.88), the spread as the flower's
own petal-to-water range (0.23), and the cut lands at 1.11 against a frame maximum of 0.94 - nothing is above the
cut, and the instrument reports an empty object. That is not a bug in the cut: the bake has no water in it, so the
denominator the instrument needs does not exist there. The fix is to give it water, not to loosen the cut.

SO each bake is composited into a water field at a NAMED apparent radius, premultiplied so a shrinking petal does
not pick up a dark fringe it never had, and the same luminance, cut, centroid and r0 convention as scan_frame.py
are used unchanged:

  A  r ~115 px in a 768 square      the object's own shape, well inside the operating range
  B  r ~ 30 px in a 412x915 frame   the render's own frame, just above MIN_RESOLVABLE_R = 25

WHAT COULD MAKE THESE NUMBERS FAIL, stated because it bounds what they mean: the water here is a FLAT colour with
no texture, no ripples, no neighbouring blossoms and no mip chain. That makes B an OPTIMISTIC analogue of the
render, not a measurement of it. On the actual field render the same counter scores NOTHING: the blossoms merge
into clumps (shared perimeter 74-89 per cent) or sit below r 25. The bake table is the instrument; the render is a
sanity check that the field was not broken.

USAGE  python3 tools/bake_lobes.py /tmp/fl_v0.png /tmp/fl_v1.png ...
       (dump the bakes with FT_DUMPFLOWER=/tmp/fl.png, which writes fl.png plus fl_v0..fl_v3)
"""
import sys
import numpy as np
sys.path.insert(0, '/home/sandbox/godot/fishp/tools')
from PIL import Image
from scipy import ndimage as ndi
from petal_count import water_cut, score

WATER = np.array([0.637, 0.675, 0.841], np.float32)   # the build's own water colour


def load_premul(path):
    a = np.asarray(Image.open(path).convert('RGBA'), dtype=np.float32) / 255.0
    return a[:, :, :3] * a[:, :, 3][:, :, None], a[:, :, 3]


def tex_radius(al):
    ys, xs = np.nonzero(al > 0.5)
    return 0.5 * ((xs.max() - xs.min() + 1) + (ys.max() - ys.min() + 1)) / 2.0


def place(path, R, canvas=(768, 768)):
    """Composite the bake into a water field at apparent radius R. Returns luminance and the paste size."""
    pre, al = load_premul(path)
    r_tex = tex_radius(al)
    n = max(8, int(round(256 * R / r_tex)))
    # resize each plane as float ('F') rather than packing to uint8, so premultiplied values keep precision
    pr = np.stack([np.asarray(Image.fromarray(pre[:, :, c], 'F').resize((n, n), Image.LANCZOS), np.float32)
                   for c in range(3)], axis=2)
    pa = np.clip(np.asarray(Image.fromarray(al, 'F').resize((n, n), Image.LANCZOS), np.float32), 0.0, 1.0)
    H, W = canvas[1], canvas[0]
    comp = np.tile(WATER, (H, W, 1)).astype(np.float32)
    y0, x0 = H // 2 - n // 2, W // 2 - n // 2
    comp[y0:y0 + n, x0:x0 + n] = pr + comp[y0:y0 + n, x0:x0 + n] * (1.0 - pa[:, :, None])
    L = 0.299 * comp[:, :, 0] + 0.587 * comp[:, :, 1] + 0.114 * comp[:, :, 2]
    return L, r_tex, n


def place_centred(path, R, canvas=(768, 768)):
    """place(), but returns the paste's EXACT centre instead of leaving the caller to assume the canvas centre.

    THE HALF-PIXEL MATTERED (Dec 13 03:5x). n is round(256*R/r_tex), which is often ODD - 63 at R 30 - so the
    pasted block spans an odd number of pixels from an integer offset and its centre lands on a half pixel. A
    caller sampling the canvas centre is then 0.5 px off in x and in y, which in texture units is about 0.016, and
    the lopsidedness signal being measured is 0.016 to 0.047. That offset was cancelling most of the shift on the
    axis-aligned variants: v0's a1 read 0.004 for a 0.0162 shift, and the four variants' a1 came out monotonic in
    the shift but with a slope near 1.34 and an intercept near -0.018 instead of the slope of 1 the geometry
    requires.
    """
    pre, al = load_premul(path)
    r_tex = tex_radius(al)
    n = max(8, int(round(256 * R / r_tex)))
    pr = np.stack([np.asarray(Image.fromarray(pre[:, :, c], 'F').resize((n, n), Image.LANCZOS), np.float32)
                   for c in range(3)], axis=2)
    pa = np.clip(np.asarray(Image.fromarray(al, 'F').resize((n, n), Image.LANCZOS), np.float32), 0.0, 1.0)
    H, W = canvas[1], canvas[0]
    comp = np.tile(WATER, (H, W, 1)).astype(np.float32)
    y0, x0 = H // 2 - n // 2, W // 2 - n // 2
    comp[y0:y0 + n, x0:x0 + n] = pr + comp[y0:y0 + n, x0:x0 + n] * (1.0 - pa[:, :, None])
    L = 0.299 * comp[:, :, 0] + 0.587 * comp[:, :, 1] + 0.114 * comp[:, :, 2]
    return L, x0 + n / 2.0, y0 + n / 2.0


def measure(path, R, canvas=(768, 768), mult=1.0):
    L, r_tex, n = place(path, R, canvas)
    cut, med, spread = water_cut(L, mult)
    M = L > cut
    ys, xs = np.nonzero(M)
    if len(xs) == 0:
        return {"file": path, "verdict": "DECLINE", "reason": "nothing above the water cut", "bbox": (0, 0), "r0": 0.0}
    w = xs.max() - xs.min() + 1; h = ys.max() - ys.min() + 1
    cy, cx = ndi.center_of_mass(M)
    r0 = 0.5 * (w + h) / 2.0
    res = score(L, cx, cy, r0, mult=mult)
    res.update({"file": path.split('/')[-1], "R_asked": R, "r_tex": float(r_tex), "pasted_px": n,
                "water_med": float(med), "water_spread": float(spread), "cut": float(cut),
                "bbox": (int(w), int(h)), "area_px": int(M.sum()), "r0": float(r0)})
    return res


def show(res, tag):
    amps = res.get("amps") or {}
    top = sorted(amps.items(), key=lambda kv: -kv[1])[:3]
    print(f'{tag:3} {res["file"]:18} bbox {res["bbox"][0]:3d}x{res["bbox"][1]:3d} r0 {res["r0"]:5.1f} '
          f'cov {res.get("cov", 0) * 100:3.0f}% intr {res.get("intrusion", 1) * 100:3.0f}%  '
          f'{res["verdict"]:9} lobes {str(res.get("lobes")):>4}  '
          + ' '.join(f'{k}f {v:.3f}' for k, v in top))
    if res.get("reason"):
        print(f'{"":3} {"":18} reason: {res["reason"]}')


if __name__ == "__main__":
    files = sys.argv[1:]
    print("== A: object at r~115 px in a 768 square (the bake's own shape) ==")
    for f in files:
        show(measure(f, 115.0), "A")
    print("== B: object at r~30 px in the render's 412x915 frame ==")
    for f in files:
        show(measure(f, 30.0, canvas=(412, 915)), "B")
