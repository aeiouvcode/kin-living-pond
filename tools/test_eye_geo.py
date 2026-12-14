#!/usr/bin/env python3
"""FOUR KNOWN-ANSWER CONTROLS FOR THE GEOMETRIC EYE FIELD (Dec 15 06:0x), written BEFORE the field.

Why four and not three: v3 of the field passed a three-control set and then picked a 10 px dark blob in the tank against our eye's actual
4.5 px pupil. THE CONTROLS COULD NOT REPRESENT THE FAILURE MODE - each synthetic contained exactly one candidate, and a tank contains many.
A control that cannot fail the way the real input fails is passing for the wrong reason.

  A  a pupil of known radius on a round eye                    -> radius within 1 px, aspect within 0.15 of 1.0
  B  the same eye drawn twice as wide                          -> the ASPECT must double (a ratio, not a pixel count)
  C  NO PUPIL AT ALL: a dark band and a dark patch on dark      -> NOT FOUND
  D  a pupil plus THREE DISTRACTORS: a larger dark blob with a bright ring, a dark blob at the frame edge, and a dark blob beside the
     eye inside its own search radius                          -> still the true pupil
All quantities are reported in PUPIL DIAMETERS, because a measure that changes when the image is resized is not a measure of the object:
v5 of the field returned 15 x 6 on the reference scaled and 30 x 31 on the same eye raw.
"""
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import fingerprint as fp

AMBER = (0.72, 0.45, 0.26)
DOME = (0.75, 0.75, 0.75)
PUPIL = 0.03
R_PUPIL = 8.0
FACE = 10.8          # the amber ellipse's semi-axis against a pupil radius of 8: 1.35 pupil radii, the reference's own proportion


def eye_frame(width_mult=1.0, with_pupil=True, distractors=False):
    B = np.zeros((200, 200, 3), dtype=np.float32)
    B[:, :] = DOME
    yy, xx = np.mgrid[0:200, 0:200]
    a, b = FACE * width_mult, FACE
    in_eye = ((yy - 100.0) / b) ** 2 + ((xx - 100.0) / a) ** 2 <= 1.0
    B[in_eye] = AMBER
    if with_pupil:
        B[(yy - 100.0) ** 2 + (xx - 100.0) ** 2 <= R_PUPIL ** 2] = PUPIL
    if distractors:
        B[(yy - 40.0) ** 2 + (xx - 150.0) ** 2 <= 14.0 ** 2] = PUPIL     # LARGER than the pupil, on a bright field
        B[(yy - 8.0) ** 2 + (xx - 40.0) ** 2 <= 6.0 ** 2] = PUPIL       # at the frame edge
        B[(yy - 100.0) ** 2 + (xx - 132.0) ** 2 <= 5.0 ** 2] = PUPIL    # beside the eye
    L = 0.299 * B[:, :, 0] + 0.587 * B[:, :, 1] + 0.114 * B[:, :, 2]
    return B, L


def no_pupil_frame():
    B = np.zeros((200, 200, 3), dtype=np.float32)
    B[:, :] = DOME
    B[140:200, :] = 0.05
    B[25:75, 25:75] = 0.06
    B[40:60, 40:60] = 0.05
    L = 0.299 * B[:, :, 0] + 0.587 * B[:, :, 1] + 0.114 * B[:, :, 2]
    return B, L


def flat_iris_frame(distractor=False):
    """CONTROL E AND F (Dec 15 08:4x), Main's two, and they exist because the amber requirement was satisfied on the REFERENCE by its BODY:
    the reference's iris is 2.5 per cent amber against our 28.7, so the field has been demanding of our material a property the reference does
    not have. Both frames here are AMBER-FREE, so the amber gate cannot help either way.

      E  a pupil on a perfectly FLAT iris - a luminance step from face to body and no colour anywhere - MUST STILL DETECT
      F  the same frame plus a dark spot of pupil-like size on the BODY - MUST STILL PICK THE PUPIL

    F is the one that decides whether the replacement detector is real. If it detects F by finding the eye, fine. If it detects F by finding the
    BODY's dark spot, then the detector has merely moved from amber to darkness and the body will defeat it exactly as it defeated the amber."""
    B = np.zeros((200, 200, 3), dtype=np.float32)
    B[:, :] = 0.78                      # the body: pale, flat
    yy, xx = np.mgrid[0:200, 0:200]
    in_face = ((yy - 100.0) / (FACE * 1.1)) ** 2 + ((xx - 100.0) / (FACE * 1.6)) ** 2 <= 1.0
    B[in_face] = 0.50                   # the iris: a LUMINANCE step only, grey, no colour at all
    B[(yy - 100.0) ** 2 + (xx - 100.0) ** 2 <= R_PUPIL ** 2] = PUPIL
    if distractor:
        B[(yy - 100.0) ** 2 + (xx - 168.0) ** 2 <= 7.0 ** 2] = PUPIL   # pupil-like size, on the body, no face around it
    L = 0.299 * B[:, :, 0] + 0.587 * B[:, :, 1] + 0.114 * B[:, :, 2]
    return B, L


def show(tag, g, want):
    if want is None:
        ok = g is None
        print('  %-52s -> %-24s want NOT FOUND        %s' % (tag, 'NOT FOUND' if g is None else 'pupil_r %.1f' % g['pupil_r'], 'OK' if ok else 'FAIL'))
        return ok
    if g is None:
        print('  %-52s -> NOT FOUND              want %-24s FAIL' % (tag, 'r %.1f aspect %.2f' % (want['pupil_r'], want['aspect'])))
        return False
    okp = abs(g['pupil_r'] - want['pupil_r']) <= 1.0
    oka = g['aspect'] is not None and abs(g['aspect'] - want['aspect']) <= 0.15
    print('  %-52s -> r %.1f aspect %-6s want %-24s %s' % (
        tag, g['pupil_r'], 'n/a' if g['aspect'] is None else '%.2f' % g['aspect'],
        'r %.1f aspect %.2f' % (want['pupil_r'], want['aspect']), 'OK' if (okp and oka) else 'FAIL'))
    return okp and oka


if __name__ == '__main__':
    r = []
    r.append(show('A pupil r8 on a round eye', fp.eye_geo(*eye_frame(1.0)), {'pupil_r': R_PUPIL, 'aspect': 1.0}))
    r.append(show('B the same eye twice as wide', fp.eye_geo(*eye_frame(2.0)), {'pupil_r': R_PUPIL, 'aspect': 2.0}))
    r.append(show('C NO PUPIL - dark band and dark patch', fp.eye_geo(*no_pupil_frame()), None))
    r.append(show('D pupil + three distractors', fp.eye_geo(*eye_frame(1.0, distractors=True)), {'pupil_r': R_PUPIL, 'aspect': 1.0}))
    r.append(show('E pupil on a FLAT amber-free iris - must detect', fp.eye_geo(*flat_iris_frame()), {'pupil_r': R_PUPIL, 'aspect': 1.6}))
    r.append(show('F as E plus a pupil-sized dark spot on the body', fp.eye_geo(*flat_iris_frame(distractor=True)), {'pupil_r': R_PUPIL, 'aspect': 1.6}))
    print('  all six known answers reproduced' if all(r) else '  THE FIELD DOES NOT REPRODUCE ITS KNOWN ANSWERS (%d of %d)' % (sum(r), len(r)))
    sys.exit(0 if all(r) else 1)
