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


def synth_groove(R=60.0, a5=0.11, groove=0.0, sigma_deg=4.0, n=320):
    """A five-lobe whose LUMA dips in a narrow groove at each seam. The shape's scallop is fixed, so the only thing
    that changes between cases is the groove's own depth."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); c = n / 2.0
    dx, dy = xx - c, yy - c; t = np.arctan2(dy, dx); rr = np.hypot(dx, dy)
    r = R * (1.0 + a5 * np.cos(5 * t))
    inside = np.clip((r - rr) + 0.5, 0.0, 1.0)
    seam = np.abs(np.angle(np.exp(1j * 5 * (t - np.pi / 5))))     # 0 at each seam, pi/5 at each tip
    dip = 1.0 - groove * np.exp(-pow(seam / np.deg2rad(sigma_deg), 2.0))
    body = np.array([0.96, 0.90, 0.93], np.float32) * dip[:, :, None]
    comp = body * inside[:, :, None] + WATER * (1.0 - inside[:, :, None])
    return luma(comp), c, c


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
    # GROOVE DEPTH: a broad gradient must read ~0 and a known narrow dip must read its own amplitude, because that
    # separation is the whole reason the metric exists.
    # A REAL SEAM IS NARROW: at r 30 px a groove two pixels wide subtends about four degrees, so the calibration case
    # is a 4 degree sigma. The 12 degree case is kept and printed because it shows the metric's known bias - the
    # linear fit absorbs part of a groove that is wide relative to its flank window - and a reader should see both.
    # THE METRIC UNDER-READS AND THAT IS ASSERTED AS A RANGE, not hidden. A seam at the field's sizes is one to two
    # pixels wide, so even sampling the three nearest samples cannot recover the full dip: a 0.10 synthetic reads
    # about 0.08. What is asserted is that a broad gradient reads zero, that a real dip reads positive, and that the
    # reading is monotonic in the dip - because every comparison this metric makes is between two objects read the
    # same way, and an under-read of the same fraction on both leaves the comparison honest.
    for g, sig, lo, hi in ((0.00, 4.0, 0.00, 0.010), (0.10, 4.0, 0.055, 0.105), (0.20, 4.0, 0.110, 0.205),
                           (0.10, 12.0, 0.055, 0.105)):
        L, cx, cy = synth_groove(groove=g, sigma_deg=sig)
        o = measure(L, cx, cy, name=f'groove {g:.2f}/{sig:.0f}deg')
        got = o.get("groove_depth", float('nan'))
        good = lo <= got <= hi
        ok &= good
        note = '' if sig < 10 else '  (wide groove)'
        print(f'groove synthetic g {g:.2f} sigma {sig:4.1f}  groove_depth {got:+.3f} (accept {lo:.3f} to {hi:.3f})  {"OK" if good else "FAIL"}{note}')
    print("ALL OK" if ok else "SOMETHING FAILED")
    sys.exit(0 if ok else 1)
