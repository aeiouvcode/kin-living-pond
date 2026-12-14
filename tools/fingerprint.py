#!/usr/bin/env python3
"""THE STRUCTURAL FINGERPRINT, BESIDE THE HASH GUARD (Dec 13 15:3x).

The shipped-frame hash in tools/check.sh answers one question: did any change reach the build. It cannot answer the
question that matters after a change - was it the change I meant - and on Dec 13 that cost an hour of attribution.
This records quantities that a viewer can name, each with a stated tolerance, so a change can be read rather than only
detected.

Definitions, fixed, and they must not be redefined to make a result pass:
  front   the rightmost column, in the head band y 300..380, holding a body-coloured pixel (R-B > 0.02 and L > 0.55).
          A silhouette measure: the scale texture cannot move it, a snout or a jaw can.
  bodyMed the median luminance of the box x 280..350, y 330..380 - the mid-flank, fan-free.
  bodyPx  the count of body-coloured pixels in the whole frame (same colour rule). This is the fish's share of the
          frame in pixels; it is not the fan's share, and it is NOT a fan measure.
  bodyRange the luminance at the 0.15 station minus the luminance at the 0.85 station down the body, where the body's vertical
          extent is found at the median column of the largest warm-and-bright blob inside the mid-body box x 230..380 y 250..430.
          bodyMed would not notice this: it records the middle of the flank, and the property the reference shows is that the two
          ENDS of the body differ in brightness. THE BOX MUST CONTAIN THE WHOLE BODY OR THE RANGE IS A LOWER BOUND - on the first
          six readings the extent came back as 290..401 with 290 being the box's own top edge on every frame, so those stations
          were box-relative and the figures were floors, not measurements. Check the top and bottom against the box edges before
          trusting a reading.
          Target: 0.40, PROVISIONAL, from one reference frame (f_004, swing 0.443 dorsal to belly). Tolerance +-0.05. Our first
          readings ran +0.178..+0.245, so the shortfall is roughly a factor of two rather than the total absence that the
          shader's own albedo stops implied - the rendered gradient comes from the lighting sweep, not from the albedo ramp, and
          a transform figure is not a frame figure.
  eyeIris the mean colour of the amber iris blob's ring, sampled at 0.6..0.9 of the blob's own radius. The blob is the
          warm-saturated component (R > 0.45, R-B > 0.22, R-G > 0.12) of at least 20 px whose ring luminance is BELOW
          0.60 - without that brightness gate the detector locked onto a pale background object on one frame of six,
          reporting ring 0.98 against the iris's 0.42. A frame where no such blob exists reports NOT FOUND rather than
          a false one.
  eyePupil the 5th percentile luminance inside that blob.
  eyeRad   the blob's radius in pixels, reported so the scale of the measurement is visible rather than assumed. Our eye's
           blob runs 3.6..4.7 px, and the reference's CLEAN frames have pupils at 10.0 and 10.1 px, so any comparison
           between the two is a comparison across magnifications and must say so.
The eye fields exist because front, bodyMed and bodyPx would all report a clean result while the eye changed hue.

TWO EYE GEOMETRIES, AND THEY ARE NOT INTERCHANGEABLE - the first version of this note put one size floor on both and made
our own field unmeasurable, which is the defect this lane keeps finding, an instrument broken by a rule aimed at something else.
  OURS (eyeIris/eyePupil above): the ring is sampled INSIDE the amber blob, at 0.6..0.9 of that blob's own radius, so it never
      reaches the surrounding face and has no size floor. Our blob runs 3.3..4.7 px.
  THE REFERENCE'S (tools/ ref_eyes method, hand seed plus local search): the annulus sits OUTSIDE the pupil, at 1.05..1.30 of the
      PUPIL radius, and needs a pupil radius of at least 9 px. Below that the annulus is about 2 px wide and takes in the face,
      which is how f_036 came out warm at +0.078 with a real blue-grey ring in the same crop. Below the floor the reference
      method reports NOT MEASURABLE with the radius stated, never a colour, because a future run that measures a 6 px eye will
      get a warm ring and, unless the instrument refuses, someone will record it as a finding about the fish.
Because the geometries differ, the two figures are NOT comparable numerically. Only the DIRECTION is comparable: the sign of
R-B. That is what the acceptance rests on, and it is why the acceptance is dominance and not a magnitude.

THE PUPIL'S BOX AND ITS SHARE OF THE IRIS (Dec 15 02:1x), added because eyeRad and irisRGB could not see a pupil change. Proven on
a render, not argued: moving the pupil boundary in eye.gdshader with the iris ALBEDO UNTOUCHED moved irisRGB 0.7203 -> 0.7569 and
eyeRad 6.08 -> 3.29. eyeRad is sqrt(area/pi) of the amber blob, so a pupil growing inside that blob shrinks it while the iris stands
still, and the iris ring is sampled at 0.6..0.9 of that blob's radius from its centroid, so the same change walks the sampled radius
onto the annulus's brightest inner edge. This is an ADDITION and the two existing definitions are untouched: redefining a field to make
a result pass is the defect this file exists to prevent.
  eyePupilW   the WIDTH in px of the largest connected dark region (luminance < 0.10) near the amber blob. A bbox, not an area,
              because the reference's pupil is an ellipse and sqrt(area/pi) would report it as a circle - the blindness that made
              eyeRad useless for shape.
  eyePupilH   its height in px.
  eyePupilShare  eyePupilW over the amber blob's own bbox width: the pupil's share of the iris, the quantity that decides whether an
              eye reads as an eye or as a bead. The reference measures 17 px inside a 29 px amber field, 0.59.
ALL THREE ARE PIXELS AT THE FRAME'S OWN MAGNIFICATION, so a reference comparison must use the reference frame scaled into our pixel
space, as the eyeRad note says. THE SCALE DIRECTION IS CHECKED, not assumed: the reference's raw f_024 amber box is 36 x 20 and the
frame divided by the measured body-area ratio 1.2155 gives 29 x 16, so 29 x 16 IS in our pixels and 15 x 13 is ours. Width is 52 per
cent of the reference, height 81 per cent, aspect 1.15 against the reference's 1.81 - the eye is nearly the right HEIGHT and half the
WIDTH, so a single radius cannot express the defect and the eye unit's acceptance is the bbox and the aspect, not eyeRad.

Tolerances: front +-3 px, bodyMed +-0.020, bodyPx +-4 per cent, bodyRange +-0.05, eyeIris +-0.05 per channel,
eyePupil +-0.04, eyePupilW/H +-1 px, eyePupilShare +-0.04.

THE EYE ACCEPTANCE, in the same sentence as its own caveat so the two cannot be read apart: our eyeIris must stop being R-dominant
and become B-dominant - the SIGN of R-B goes from positive to negative - with the pupil below 0.05. ONLY THE SIGN IS COMPARABLE
between our figure and the reference's, because the two annuli are defined against different radii: ours inside the amber blob at
0.6..0.9 of that blob's radius, the reference's outside the pupil at 1.05..1.30 of the pupil radius. A future run that compares
our +0.543 against the reference's -0.225 and concludes anything about overshoot is comparing two different measurements.
The reference's clean base is two frames and both are B-dominant (-0.038 and -0.225), so dominance is supported by 2 of 2; no
magnitude is supported, and none should be fitted.
A change outside a tolerance is a change to that property and has to be explained in LANE-RECORD, not absorbed.

Usage: python3 tools/fingerprint.py <frame dir>   (frames named f_<t>.png from FT_SHOTS=45,70,90,110,130,150)
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

TOL = {'front': 3, 'bodyMed': 0.020, 'bodyPx': 0.04, 'eyeIris': 0.05, 'eyePupil': 0.04}
MIN_PUPIL_RADIUS_PX = 9.0   # the REFERENCE annulus method's floor only; our own field has none - see the header


def measure(path):
    B = np.asarray(Image.open(path).convert('RGB'), dtype=np.float32) / 255.0
    L = 0.299 * B[:, :, 0] + 0.587 * B[:, :, 1] + 0.114 * B[:, :, 2]
    body = ((B[:, :, 0] - B[:, :, 2]) > 0.02) & (L > 0.55)
    cols = np.nonzero(body[300:380, :].any(0))[0]
    front = int(cols.max()) if len(cols) else -1
    body_med = float(np.median(L[330:380, 280:350]))
    body_px = int(body.sum())

    R, G, Bl = B[:, :, 0], B[:, :, 1], B[:, :, 2]
    amber = (R > 0.45) & ((R - Bl) > 0.22) & ((R - G) > 0.12)
    iris = None
    pupil = None
    radius = None
    icy = icx = None
    lab, n = ndi.label(amber)
    if n:
        sizes = ndi.sum(amber, lab, range(1, n + 1))
        order = np.argsort(sizes)[::-1]
        yy, xx = np.mgrid[0:B.shape[0], 0:B.shape[1]]
        for idx in order:
            blob = lab == (idx + 1)
            area = int(sizes[idx])
            if area < 20:
                break
            cy, cx = ndi.center_of_mass(blob)
            rad = max(1.0, np.sqrt(area / np.pi))
            d = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
            ring = (d > 0.6 * rad) & (d < 0.9 * rad) & blob
            if not ring.any():
                continue
            col = [float(B[:, :, c][ring].mean()) for c in range(3)]
            if sum(col) / 3.0 > 0.60:
                continue
            iris = col
            pupil = float(np.percentile(L[blob], 5))
            radius = float(rad)
            icy, icx = cy, cx
            break
    # bodyRange: the same station method, so our figure and the reference's are comparable
    x0, y0, x1, y1 = 230, 250, 380, 430
    sub = np.zeros(L.shape, dtype=bool)
    sub[y0:y1, x0:x1] = True
    warm = ((B[:, :, 0] - B[:, :, 2]) > 0.0) & (L > 0.55) & sub
    warm = ndi.binary_opening(warm, np.ones((3, 3)))
    lab, n = ndi.label(warm)
    body_range = None
    if n:
        sizes = ndi.sum(warm, lab, range(1, n + 1))
        blob = lab == (int(np.argmax(sizes)) + 1)
        ys, xs = np.nonzero(blob)
        xm = int(np.median(xs))
        yy = np.nonzero(blob[:, xm])[0]
        if len(yy) >= 20:
            top, bot = int(yy.min()), int(yy.max())
            h = bot - top
            l15 = float(L[int(round(top + 0.15 * h)), xm])
            l85 = float(L[int(round(top + 0.85 * h)), xm])
            body_range = (l15 - l85, top, bot, y0, y1)
    pw, ph, share = pupil_box(B, L, icy, icx, radius)
    cw, ch, csh = catchlight_box(B, L, icy, icx, radius, pw, iris)
    ioc = iris_outer_colour(B, L, icy, icx, radius)
    return front, body_med, body_px, iris, pupil, radius, body_range, pw, ph, share, cw, ch, csh, ioc


def catchlight_box(B, L, cy, cx, rad, pw, iris=None, margin=0.05, near_k=3.0):
    """THE CATCHLIGHT, BOX-INDEPENDENT (Dec 15 03:4x), the third definition and the first one tested on images whose answer is known.

    The first two definitions were both wrong in the same way and neither was caught until it had cost three units:
      v1 opened at 2x2 and reported NOT FOUND on a 2 px pupil - an instrument that erases the defect it aims at;
      v2 searched the pupil's box widened by one pixel, and on a 9 px pupil inside a 15 px iris that pixel IS THE IRIS, so the field
         reported a highlight five times too bright that did not exist. Tightening it then broke the other side, because the reference's
         highlight sits ON its pupil's rim.
    Both versions decided what counts as a highlight against the IRIS's mean, from a box whose size was a parameter. This one decides it
    against the PUPIL'S OWN MEAN - the pupil is uniformly dark on both sides, so the base is dark on both sides - and searches a disc of
    1.2x the pupil's own half-width around the pupil's own centroid, which has no free parameter and no box edge to fall off.

    Tested before use by tools/test_catchlight.py on three synthetic images: a highlight inside the pupil, a highlight ON the pupil's rim,
    and a NEGATIVE CONTROL with no highlight inside and a bright ring outside. The negative control is the one that matters: it is the exact
    case both earlier versions got wrong, and a field that has only ever been run on unknown inputs has unknown behaviour."""
    if cy is None:
        return None, None, None
    yy, xx = np.mgrid[0:B.shape[0], 0:B.shape[1]]
    near = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2) < near_k * rad
    dark = (L < 0.10) & near
    ld, nd = ndi.label(dark)
    if not nd:
        return None, None, None
    sz = ndi.sum(dark, ld, range(1, nd + 1))
    pys, pxs = np.nonzero(ld == (int(np.argmax(sz)) + 1))
    ph = (pys.max() - pys.min() + 1) / 2.0
    pwid = (pxs.max() - pxs.min() + 1) / 2.0
    pcy, pcx = (pys.min() + pys.max()) / 2.0, (pxs.min() + pxs.max()) / 2.0
    pupil_mean = float(L[pys, pxs].mean())
    # the search disc is the pupil's own, so no box edge can leak the iris in
    disc = np.sqrt((yy - pcy) ** 2 + (xx - pcx) ** 2) <= max(ph, pwid) + 2.0
    # A COMPONENT THAT TOUCHES THE SEARCH DISC'S EDGE IS NOT A HIGHLIGHT INSIDE THE PUPIL, IT IS THE IRIS OR THE BACKGROUND. The negative
    # control in tools/test_catchlight.py found this in one run: without the rule the field returned 21 x 21 on all three synthetics, i.e.
    # the whole disc, because the background is brighter than the pupil and the disc is wider than the pupil. This is the same failure as
    # both earlier versions in a third form - taking whatever is bright near the pupil - and the rule is what makes "near" mean "inside".
    edge = disc & ~ndi.binary_erosion(disc, np.ones((3, 3)))
    m = disc & (L > pupil_mean + margin)
    lab, n = ndi.label(m)
    if not n:
        return None, None, None
    keep = [k for k in range(1, n + 1) if not (lab[edge] == k).any()]
    if not keep:
        return None, None, None
    sz = ndi.sum(m, lab, keep)
    ys, xs = np.nonzero(lab == keep[int(np.argmax(sz))])
    cw = int(xs.max() - xs.min() + 1)
    ch = int(ys.max() - ys.min() + 1)
    return cw, ch, cw / float(pxs.max() - pxs.min() + 1)
    # THE CATCHLIGHT FIELD IS NOT SHIPPED, and the reason is a measurement rather than a lack of time (Dec 15 02:4x). A bright-region
    # bbox at luminance > 0.55 inside the eye's amber box returns 19 x 17 px on our eye (box 15 x 13) and 36 x 20 on the reference's
    # (box 29 x 16) - i.e. it returns THE WHOLE EYE on both sides. It cannot separate a catchlight from an iris with one absolute
    # threshold, because the two sides are lit differently: the reference's highlight is only slightly brighter than its own iris (8 x 4 px
    # at 0.45, 6 x 3 at 0.55, nothing at 0.70), while ours is emission and reads 0.91..0.98. A threshold that excludes our iris includes
    # the reference's whole eye and one that includes the reference's highlight includes our iris. The field needs a RELATIVE threshold
    # (the iris's own mean plus a margin), which is a different measurement and is the next instrument task.
    # MEASURED THE OTHER WAY, inside the PUPIL's box, where the iris cannot contaminate it: reference catchlight 6 x 3 px = 0.235 of its
    # pupil's width at our magnification (0.286 raw, so the ratio holds across scale), ours 1 x 1 = 1.000 - our catchlight is as wide as
    # our entire pupil. That is the finding the frame is showing.


def iris_outer_colour(B, L, cy, cx, rad, inner=0.5):
    """THE IRIS'S COLOUR, SAMPLED FROM THE AMBER PIXELS THEMSELVES (Dec 15 03:5x), added because the reference-anchored irisR/G/B fields
    stopped certifying the colour the moment the pupil grew. Those sample a radius annulus at 0.6..0.9 of the amber blob's EQUIVALENT
    radius from the blob's CENTROID - and once a 9 px pupil sits inside a 15 px iris the blob is a thin ring whose centroid is in the pupil,
    so the annulus lands on the ring's brightest inner edge and the channels read +0.09 bright with the ALBEDO UNTOUCHED.
    This one cannot move that way: it takes the amber blob's own pixels, keeps those in the OUTER part of the blob's own extent, and
    averages them. A disc and a ring of the same material therefore give the same answer, which is the property the old fields lack and
    the property tools/test_iris_colour.py asserts on synthetics before this is used on the fish.
    Returns (r, g, b) or None."""
    if cy is None:
        return None
    yy, xx = np.mgrid[0:B.shape[0], 0:B.shape[1]]
    near = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2) < 3.0 * rad
    amber = (B[:, :, 0] > 0.45) & ((B[:, :, 0] - B[:, :, 2]) > 0.22) & ((B[:, :, 0] - B[:, :, 1]) > 0.12) & near
    # THE ACCEPTED BLOB, NOT EVERY AMBER PIXEL IN THE DISC - and this was the same defect a third time. The first version took d.max()
    # over the whole amber mask inside the search disc, so on the REFERENCE, whose gold body is amber too, the outer radius was set by a
    # patch of body well outside the eye and the field read 0.782/0.572/0.470 while the eye's own outer band measures 0.702/0.493/0.373.
    # The blob is re-derived here with the instrument's own acceptance rule so the denominator is the eye's own extent.
    la, na = ndi.label(amber)
    if not na:
        return None
    best, bd = None, 1e18
    for k in range(1, na + 1):
        m = la == k
        if m.sum() < 20:
            continue
        ay, ax = ndi.center_of_mass(m)
        dd = (ay - cy) ** 2 + (ax - cx) ** 2
        if dd < bd:
            bd, best = dd, m
    if best is None or best.sum() < 20:
        return None
    ys, xs = np.nonzero(best)
    d = np.sqrt((ys - cy) ** 2 + (xs - cx) ** 2)
    keep = d > inner * d.max()
    if keep.sum() < 10:
        return None
    return tuple(float(B[:, :, c][ys[keep], xs[keep]].mean()) for c in range(3))


def pupil_box(B, L, cy, cx, rad, dark=0.10, near_k=3.0):
    """THE PUPIL'S WIDTH, HEIGHT AND SHARE (Dec 15 02:1x). Read only near the amber blob, so a dark patch elsewhere on the fish cannot
    become the pupil. NO BINARY OPENING: the first version opened at 2x2 and reported NOT FOUND on our own frame, where the pupil is a
    2x2 patch of near-black inside a 0.18 ring - an instrument that erases the defect it is aimed at. The largest-component rule does the
    same job without erasing small pupils, and the reference's 17 x 9 is unaffected either way.
    THE SHARE'S DENOMINATOR IS THE AMBER BLOB'S OWN BOX, not the search disc's: the first version divided by every amber pixel within
    3 radii and read 37 px for a blob whose box is 29 px, turning the reference's 0.586 into 0.459. Both are the reference's measured
    numbers, so the error was in the instrument and it is named here rather than tuned away.
    Returns (None, None, None) rather than a number when there is no pupil to measure."""
    if cy is None:
        return None, None, None
    yy, xx = np.mgrid[0:B.shape[0], 0:B.shape[1]]
    amber = (B[:, :, 0] > 0.45) & ((B[:, :, 0] - B[:, :, 2]) > 0.22) & ((B[:, :, 0] - B[:, :, 1]) > 0.12)
    la, na = ndi.label(amber)
    if not na:
        return None, None, None
    best, bd = None, 1e18
    for k in range(1, na + 1):
        m = la == k
        if m.sum() < 20:
            continue
        ay, ax = ndi.center_of_mass(m)
        dd = (ay - cy) ** 2 + (ax - cx) ** 2
        if dd < bd:
            bd, best = dd, m
    ys, xs = np.nonzero(best)
    aw = int(xs.max() - xs.min() + 1)
    near = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2) < near_k * rad
    d = (L < dark) & near
    lab, n = ndi.label(d)
    if not n:
        return None, None, None
    sz = ndi.sum(d, lab, range(1, n + 1))
    ys, xs = np.nonzero(lab == (int(np.argmax(sz)) + 1))
    pw = int(xs.max() - xs.min() + 1)
    ph = int(ys.max() - ys.min() + 1)
    return pw, ph, pw / float(aw)


def occlusion(clean_path, normal_path, tol=0.04):
    """HOW MUCH OF THE FISH THE CANOPY DISTURBS (Dec 14 23:5x).

    The fish fields are read on a CANOPY-FREE frame, so a canopy change cannot move them by construction; this field is the one
    that reports the canopy effect ON the fish, which is a real property and must be visible somewhere. It is the fraction of the
    fish own footprint - the largest warm component of the canopy-free frame - whose colour changes by more than tol on any
    channel when the canopy is drawn. Zero on a build with no canopy, which is what makes it a check rather than a coincidence.
    """
    C = np.asarray(Image.open(clean_path).convert("RGB"), dtype=np.float32) / 255.0
    N = np.asarray(Image.open(normal_path).convert("RGB"), dtype=np.float32) / 255.0
    Lc = 0.299 * C[:, :, 0] + 0.587 * C[:, :, 1] + 0.114 * C[:, :, 2]
    body = ((C[:, :, 0] - C[:, :, 2]) > 0.02) & (Lc > 0.55)
    lab, n = ndi.label(body)
    if not n:
        return None
    sizes = ndi.sum(body, lab, range(1, n + 1))
    body = lab == (int(np.argmax(sizes)) + 1)
    if body.sum() < 500:
        return None
    diff = np.abs(C - N).max(2)
    return float((body & (diff > tol)).sum()) / float(body.sum())


def main(d):
    print('%-10s %6s %9s %8s %-22s %8s %5s %-26s' % (
        'frame', 'front', 'bodyMed', 'bodyPx', 'eyeIris', 'eyePupil', 'eyeRad', 'bodyRange'))
    for f in sorted(glob.glob(os.path.join(d, '*.png'))):
        fr, bm, bp, ir, pu, rad, br, pw, ph, sh, cw, ch, csh, ioc = measure(f)
        if ir is None:
            irs, pus, rds = 'NOT FOUND', 'NOT FOUND', '-'
        else:
            irs = '%.3f %.3f %.3f' % tuple(ir)
            pus = '%.4f' % pu
            rds = '%.1f' % rad
        if br is None:
            brs = 'NOT MEASURABLE'
        else:
            rng, top, bot, by0, by1 = br
            clipped = (top <= by0 + 1) or (bot >= by1 - 1)
            brs = '%+.3f%s' % (rng, ' (CLIPPED: lower bound)' if clipped else '')
        print('%-10s %6d %9.4f %8d %-22s %8s %5s %-26s  pupil %sx%s share %s' % (
            os.path.basename(f)[:-4], fr, bm, bp, irs, pus, rds, brs,
            '-' if pw is None else pw, '-' if ph is None else ph, '-' if sh is None else '%.2f' % sh))
        print('           catchlight %sx%s  share of pupil %s' % (
            'NONE' if cw is None else cw, 'NONE' if ch is None else ch,
            'NONE' if csh is None else '%.3f' % csh))
        print('           irisOuter %s' % ('NONE' if ioc is None else '%.3f %.3f %.3f' % ioc))



if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')


def eye_geo(B, L, n_ang=72, step=0.25):
    """THE GEOMETRIC EYE FIELD (Dec 15 06:1x). The eye and the body are THE SAME COLOUR in a gold fish, so no colour gate separates the face
    from the body - that is a structural fact about the subject and it is why five versions of this instrument failed. What IS separable is
    the pupil, by darkness and compactness. So the pupil supplies the centre and the RADIAL FALLOFF supplies the shape: for each direction
    the luminance is walked outward from the pupil until it crosses the HALF-MAXIMUM between the face's own luminance and the body's, and an
    ellipse is fitted to those crossings. The semi-axes are then FIT PARAMETERS with a goodness measure, not a crossing point that happens to
    look plausible; a bad fit shows up as a bad fit.

    EVERYTHING IS REPORTED IN PUPIL DIAMETERS. v5 of this instrument returned 15 x 6 on the reference scaled and 30 x 31 on the same eye raw -
    a measure that changes when the image is resized is not a measure of the object. The aspect is a ratio and is scale-free; the semi-axes are
    divided by the pupil's own diameter so the size means the same thing at any resolution.

    THE HALF-MAXIMUM IS NOT A TUNED THRESHOLD: Lface and Lbody are both measured from the frame, so the crossing moves with the material instead
    of staying at a fixed 0.60 that silently became a different criterion on every build.

    Returns None when no pupil passes the v4 conditions - and the NO-PUPIL control is why that branch exists: absence must return NOT FOUND
    rather than locking onto whatever is darkest.
    """
    H, W = L.shape
    yy, xx = np.mgrid[0:H, 0:W]
    amber = (B[:, :, 0] > 0.45) & ((B[:, :, 0] - B[:, :, 2]) > 0.22) & ((B[:, :, 0] - B[:, :, 1]) > 0.12)
    dark = L < 0.10
    lab, n = ndi.label(dark)
    if not n:
        return None
    short = float(min(H, W))
    best = None
    for k in range(1, n + 1):
        m = lab == k
        npix = int(m.sum())
        if npix < 4:
            continue
        ys, xs = np.nonzero(m)
        if xs.min() == 0 or ys.min() == 0 or xs.max() == W - 1 or ys.max() == H - 1:
            continue                                   # touching the frame edge is not the eye
        rad = 0.5 * (xs.max() - xs.min() + 1 + ys.max() - ys.min() + 1) / 2.0
        if rad > 0.05 * short or rad < 0.6:
            continue
        fill = npix / ((xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1))
        if fill < 0.5:
            continue
        cy, cx = float(ys.mean()), float(xs.mean())
        rr = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
        ring = (rr >= 1.15 * rad) & (rr <= 1.9 * rad)
        if ring.sum() < 8:
            continue
        Lb = float(L[m].mean())
        if L[ring].mean() < 1.6 * Lb + 1e-6:
            continue                                   # a dark patch on a dark field, not a pupil in a face
        if not amber[rr < 3.2 * rad].any():
            continue                                   # no amber within reach: not the eye. THE DISTRACTOR TEST.
        score = npix
        if best is None or score > best[0]:
            best = (score, cy, cx, rad, npix)
    if best is None:
        return None
    _, cy, cx, prad, npix = best
    pdia = 2.0 * prad

    # the face's own luminance JUST outside the pupil, and the body's far from it - both measured, neither assumed. The band is tight
    # (1.05..1.30 pupil radii) because a wider one reaches past a small face and its median becomes the BODY's: at 1.05..1.50 on control A
    # the median landed on the dome and the field reported "no luminance step" on a frame that has one. Lmid's exact value matters for the
    # ellipse's SIZE and not for its ASPECT, because a wrong Lmid shifts every crossing along its own ray by a similar factor.
    rr = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
    fa = (rr >= 1.05 * prad) & (rr <= 1.30 * prad)
    Lface = float(np.median(L[fa])) if fa.any() else float(L[np.abs(L - 0.5).argmin() // W, 0])
    bd = (rr >= 5.0 * prad) & (rr <= 8.0 * prad)
    Lbody = float(np.median(L[bd])) if bd.sum() > 20 else float(np.median(L))
    if abs(Lbody - Lface) < 0.02:
        return {'pupil_r': prad, 'pupil_px': npix, 'aspect': None, 'a_pd': None, 'b_pd': None,
                'rms_pd': None, 'Lface': Lface, 'Lbody': Lbody, 'note': 'no luminance step between face and body'}
    Lmid = 0.5 * (Lface + Lbody)
    rising = Lbody > Lface

    pts = []
    ang = np.linspace(0.0, 2.0 * np.pi, n_ang, endpoint=False)
    for th in ang:
        r = 1.2 * prad
        hit = None
        while r < 6.0 * prad:
            y = int(round(cy + r * np.sin(th)))
            x = int(round(cx + r * np.cos(th)))
            if y < 0 or x < 0 or y >= H or x >= W:
                break
            if (L[y, x] > Lmid) if rising else (L[y, x] < Lmid):
                hit = r
                break
            r += step
        if hit is not None:
            pts.append((hit * np.cos(th), hit * np.sin(th)))
    if len(pts) < 12:
        return {'pupil_r': prad, 'pupil_px': npix, 'aspect': None, 'a_pd': None, 'b_pd': None,
                'rms_pd': None, 'Lface': Lface, 'Lbody': Lbody, 'note': 'only %d crossings' % len(pts)}

    # ellipse through the crossings with the centre FIXED at the pupil centroid: A x^2 + B xy + C y^2 = 1
    P = np.array(pts, dtype=float)
    M = np.stack([P[:, 0] ** 2, P[:, 0] * P[:, 1], P[:, 1] ** 2], axis=1)
    coef, *_ = np.linalg.lstsq(M, np.ones(len(P)), rcond=None)
    A, Bc, C = coef
    disc = np.sqrt(max((A - C) ** 2 + Bc ** 2, 0.0))
    l1, l2 = 0.5 * (A + C - disc), 0.5 * (A + C + disc)
    if l1 <= 1e-9 or l2 <= 1e-9:
        return {'pupil_r': prad, 'pupil_px': npix, 'aspect': None, 'a_pd': None, 'b_pd': None,
                'rms_pd': None, 'Lface': Lface, 'Lbody': Lbody, 'note': 'degenerate conic'}
    sa, sb = 1.0 / np.sqrt(l1), 1.0 / np.sqrt(l2)
    A_major, B_minor = max(sa, sb), min(sa, sb)
    pred = np.sqrt(M @ coef)
    rms = float(np.sqrt(np.mean((pred - 1.0) ** 2)) * 0.5 * (A_major + B_minor))
    return {'pupil_r': prad, 'pupil_px': npix,
            'aspect': A_major / B_minor, 'a_pd': A_major / pdia, 'b_pd': B_minor / pdia,
            'rms_pd': rms / pdia, 'Lface': Lface, 'Lbody': Lbody, 'n_cross': len(pts), 'note': 'fit'}


def eye_eccentricity(B, L):
    """IS THE PUPIL CONCENTRIC WITH ITS IRIS? (Dec 15 07:5x, Main's item one.) eye_geo fixes the ellipse's centre at the pupil's centroid,
    which makes eccentricity unmeasurable BY CONSTRUCTION - the instrument cannot see the thing being asked about. So this fits the same
    half-maximum crossings with the centre FREE: a general conic Ax^2+Bxy+Cy^2+Dx+Ey=1, whose centre falls out of the fit. The answer is the
    distance between that centre and the pupil's centroid, in PUPIL DIAMETERS, with the reference's own value beside it.
    Returns None when there is no pupil or too few crossings, never a zero."""
    g = eye_geo(B, L)
    if g is None or g.get('note') != 'fit':
        return None
    H, W = L.shape
    yy, xx = np.mgrid[0:H, 0:W]
    dark = L < 0.10
    lab, n = ndi.label(dark)
    best = None
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() < 4:
            continue
        ys, xs = np.nonzero(m)
        r = (xs.max() - xs.min() + ys.max() - ys.min() + 2) / 4.0
        if abs(r - g['pupil_r']) < 0.6 and (best is None or m.sum() > best[0]):
            best = (m.sum(), float(ys.mean()), float(xs.mean()))
    if best is None:
        return None
    _, cy, cx = best
    prad = g['pupil_r']
    rr = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
    fa = (rr >= 1.05 * prad) & (rr <= 1.30 * prad)
    Lface = float(np.median(L[fa]))
    bd = (rr >= 5.0 * prad) & (rr <= 8.0 * prad)
    Lbody = float(np.median(L[bd])) if bd.sum() > 20 else float(np.median(L))
    if abs(Lbody - Lface) < 0.02:
        return None
    Lmid = 0.5 * (Lface + Lbody)
    rising = Lbody > Lface
    P = []
    for th in np.linspace(0.0, 2.0 * np.pi, 72, endpoint=False):
        r = 1.2 * prad
        while r < 6.0 * prad:
            y = int(round(cy + r * np.sin(th))); x = int(round(cx + r * np.cos(th)))
            if y < 0 or x < 0 or y >= H or x >= W:
                break
            if (L[y, x] > Lmid) if rising else (L[y, x] < Lmid):
                P.append((r * np.cos(th), r * np.sin(th)))
                break
            r += 0.25
    if len(P) < 12:
        return None
    P = np.array(P, dtype=float)
    M = np.stack([P[:, 0] ** 2, P[:, 0] * P[:, 1], P[:, 1] ** 2, P[:, 0], P[:, 1]], axis=1)
    coef, *_ = np.linalg.lstsq(M, np.ones(len(P)), rcond=None)
    A, Bc, C, D, E = coef
    det = 4.0 * A * C - Bc * Bc
    if abs(det) < 1e-12:
        return None
    ex = (Bc * E - 2.0 * C * D) / det
    ey = (Bc * D - 2.0 * A * E) / det
    dist = float(np.hypot(ex, ey))
    return {'pupil_r': prad, 'centre_offset_px': dist, 'centre_offset_pd': dist / (2.0 * prad),
            'fit_centre': (cy + ey, cx + ex), 'pupil_centre': (cy, cx)}


def iris_transition_width(B, L, n_ang=24):
    """HOW MANY PIXELS DOES THE IRIS TAKE TO BECOME BODY? (Dec 15 07:5x, Main's item two.) In the reference the pale gold fades into the
    head over many pixels and there is no visible edge; in ours the amber stops in one or two pixels. "Hard edge" is therefore a number:
    along each ray from the pupil's centre, find where the luminance has covered 10 per cent and 90 per cent of the way from the face's own
    value to the body's, and report the gap. Reported in PIXELS and in PUPIL DIAMETERS, with the reference beside it.
    The 10-90 per cent definition is used because it does not depend on where a single threshold happens to sit."""
    g = eye_geo(B, L)
    if g is None or g.get('note') != 'fit':
        return None
    H, W = L.shape
    yy, xx = np.mgrid[0:H, 0:W]
    dark = L < 0.10
    lab, n = ndi.label(dark)
    best = None
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() < 4:
            continue
        ys, xs = np.nonzero(m)
        r = (xs.max() - xs.min() + ys.max() - ys.min() + 2) / 4.0
        if abs(r - g['pupil_r']) < 0.6 and (best is None or m.sum() > best[0]):
            best = (m.sum(), float(ys.mean()), float(xs.mean()))
    if best is None:
        return None
    _, cy, cx = best
    prad = g['pupil_r']
    rr = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
    fa = (rr >= 1.05 * prad) & (rr <= 1.30 * prad)
    Lface = float(np.median(L[fa]))
    bd = (rr >= 5.0 * prad) & (rr <= 8.0 * prad)
    Lbody = float(np.median(L[bd])) if bd.sum() > 20 else float(np.median(L))
    if abs(Lbody - Lface) < 0.02:
        return None
    lo, hi = Lface + 0.10 * (Lbody - Lface), Lface + 0.90 * (Lbody - Lface)
    widths = []
    for th in np.linspace(0.0, 2.0 * np.pi, n_ang, endpoint=False):
        r10 = r90 = None
        r = 1.0 * prad
        while r < 6.0 * prad:
            y = int(round(cy + r * np.sin(th))); x = int(round(cx + r * np.cos(th)))
            if y < 0 or x < 0 or y >= H or x >= W:
                break
            v = L[y, x]
            hit10 = v > lo if Lbody > Lface else v < lo
            hit90 = v > hi if Lbody > Lface else v < hi
            if hit10 and r10 is None:
                r10 = r
            if hit90 and r90 is None and r10 is not None:
                r90 = r
                break
            r += 0.25
        if r10 is not None and r90 is not None:
            widths.append(r90 - r10)
    if len(widths) < 6:
        return None
    w = float(np.median(widths))
    return {'width_px': w, 'width_pd': w / (2.0 * prad), 'n': len(widths), 'spread_px': (float(np.percentile(widths, 25)), float(np.percentile(widths, 75)))}
