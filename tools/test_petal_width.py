"""ASSERTIONS ON tools/petal_width.py, because an instrument that has not been shown to read a known shape is a
plausible number rather than a measurement.

Three synthetics, all on the build's own water colour, all at r 60 in a 320 square:
  circle          r(t) = 60                    must DECLINE: a round outline has no seams, so it has no petal
                                                width, and the mid-level sits inside the noise band where half
                                                the angles fall above it by construction
  five-lobe       r(t) = 60 * (1 + 0.15 cos5t)  width must be 0.50 (the cosine is positive half the period),
                                                scallop depth 2*0.15/1.15 = 0.261
  five-lobe deep  r(t) = 60 * (1 + 0.34 cos5t)  width must still be 0.50 and depth 2*0.34/1.34 = 0.507
Width is a property of the LEVEL, not the depth: the level is the midpoint of the object's own extremes, so a
deeper scallop changes the depth and the contrast but not the fraction of the period above the midpoint.
"""
import sys
import numpy as np
sys.path.insert(0, '/home/sandbox/godot/fishp/tools')
from petal_width import measure, luma

WATER = np.array([0.637, 0.675, 0.841], np.float32)


def synth(kind, R=60.0, amp=0.0, n=320):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    cx = cy = n / 2.0
    dx, dy = xx - cx, yy - cy
    t = np.arctan2(dy, dx); rr = np.hypot(dx, dy)
    r = R * (1.0 + amp * np.cos(5 * t)) if kind == 'lobe' else np.full_like(rr, R)
    inside = (rr <= r).astype(np.float32)
    # a soft edge, like a real petal's anti-aliasing: one pixel of linear ramp
    inside = np.clip((r - rr) + 0.5, 0.0, 1.0)
    body = np.array([0.96, 0.90, 0.93], np.float32)
    comp = body * inside[:, :, None] + WATER * (1.0 - inside[:, :, None])
    return luma(comp), cx, cy


if __name__ == "__main__":
    ok = True
    cases = [("circle", 'circ', 0.0, None, None),
             ("five-lobe 0.15", 'lobe', 0.15, 0.50, 0.261),
             ("five-lobe 0.34", 'lobe', 0.34, 0.50, 0.507)]
    for name, kind, amp, want_w, want_d in cases:
        L, cx, cy = synth(kind, amp=amp)
        o = measure(L, cx, cy, name=name)
        if want_w is None:
            good = o["verdict"] == "DECLINE"
            ok &= good
            print(f'{name:16} {o["verdict"]}  {o.get("reason", "")[:70]}  {"OK" if good else "FAIL"}')
            continue
        w, d = o["width_frac"], o["scallop_depth"]
        good = abs(w - want_w) <= 0.04 and abs(d - want_d) <= 0.03
        ok &= good
        print(f'{name:16} width {w:.2f} (want {want_w:.2f})  scallop {d:.3f} (want {want_d:.3f})  '
              f'{"OK" if good else "FAIL"}')
    print("ALL OK" if ok else "SOMETHING FAILED")
    sys.exit(0 if ok else 1)
