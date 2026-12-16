#!/usr/bin/env python3
"""NAME-KEYED MASKS WITH PROVENANCE (Dec 16 15:2x, Main's decision).

THE DEFECT THIS REPLACES: the matidx pass assigned each class an integer index from its POSITION IN A SORTED LIST, so a
legend printed by one run mislabelled another frame - applying the desktop run's legend to a web capture reported
"pearl/eye.gdshader 440,086 px", which is impossible for a pair of eyes and is the tell. A position is a derived value and
breaks when the set it derives from changes.

THE DECISION, in Main's words: do not hash, key the legend by the class NAME itself and stop using an index at all. A name
is stable under reordering and insertion, and it is readable, which a hash is not; under a rename both fail, and that is
correct, because a renamed class IS a different class.

WHAT IS STORED: one boolean array per class name, plus a provenance record. There is no integer anywhere in the path, so
there is no position to shift.

THE SECOND HALF, WHICH MATTERS MORE THAN THE KEY: a legend that travels without its frame is worse than no legend, so the
provenance is checked and a mismatch RAISES, naming both sides. A silent success is the only way this goes wrong, so it is
made impossible rather than discouraged.

Usage:
    python3 tools/maskio.py selftest        # runs both plant arms and exits non-zero if either is wrong
    python3 tools/maskio.py show FILE       # prints the class names, counts and provenance of a saved mask
"""
import json
import sys
import hashlib
import numpy as np

PROVENANCE_KEYS = ('build', 'width', 'height', 'frame', 'timestamp')


class ProvenanceMismatch(Exception):
    pass


def save(path, masks, provenance):
    """masks: {class_name: 2-D boolean array}. provenance: the five keys above, all required."""
    missing = [k for k in PROVENANCE_KEYS if k not in provenance]
    if missing:
        raise ValueError('provenance is missing %s' % missing)
    arrays = {}
    for name, m in masks.items():
        a = np.asarray(m)
        if a.dtype != bool:
            raise TypeError('mask for %s is %s, not bool' % (name, a.dtype))
        arrays['mask__' + name] = a
    arrays['provenance'] = np.array(json.dumps({k: provenance[k] for k in PROVENANCE_KEYS}, sort_keys=True))
    np.savez_compressed(path, **arrays)
    return {n: int(m.sum()) for n, m in masks.items()}


def load(path, expect):
    """Returns {class_name: bool array}. RAISES ProvenanceMismatch if `expect` disagrees with what was saved."""
    z = np.load(path, allow_pickle=False)
    saved = json.loads(str(z['provenance']))
    diffs = ['%s: legend %r vs frame %r' % (k, saved.get(k), expect.get(k))
             for k in PROVENANCE_KEYS if saved.get(k) != expect.get(k)]
    if diffs:
        raise ProvenanceMismatch('refusing to apply this legend: ' + '; '.join(diffs))
    return {k[len('mask__'):]: z[k] for k in z.files if k.startswith('mask__')}


# ---------------------------------------------------------------- plant arms

def _fake_masks():
    h, w = 8, 8
    a = np.zeros((h, w), bool); a[0:4, :] = True
    b = np.zeros((h, w), bool); b[4:6, :] = True
    c = np.zeros((h, w), bool); c[6:8, :] = True
    return {'moor/proc': a, 'pearl/proc': b, 'world/water': c}


PROV_A = {'build': 'aaa1111', 'width': 8, 'height': 8, 'frame': 1, 'timestamp': '2026-12-16T15:20:00'}
PROV_B = {'build': 'bbb2222', 'width': 8, 'height': 8, 'frame': 1, 'timestamp': '2026-12-16T15:41:00'}


def arm_key(tmp):
    """Add a class whose name sorts in the MIDDLE, so every position after it shifts.
    Name-keyed: every existing class keeps its array and its count.
    Position-keyed: the counts move to their neighbours, which is the failure being designed out."""
    masks = _fake_masks()
    save(tmp, masks, PROV_A)
    before = load(tmp, PROV_A)

    shifted = dict(masks)
    shifted['pearl/eye'] = np.zeros((8, 8), bool)   # sorts between 'moor/proc' and 'pearl/proc'
    save(tmp, shifted, PROV_A)
    after = load(tmp, PROV_A)

    bad = []
    for name, arr in masks.items():
        if name not in after:
            bad.append('%s vanished' % name)
        elif not np.array_equal(after[name], arr):
            bad.append('%s moved' % name)

    # what a POSITION-keyed legend would have done, shown so the plant has something to fail against
    names = sorted(masks)
    pos_before = {n: i for i, n in enumerate(names)}
    names2 = sorted(shifted)
    pos_after = {n: i for i, n in enumerate(names2)}
    moved = [n for n in names if pos_before[n] != pos_after[n]]

    ok = not bad
    print('  KEY ARM: %s' % ('PASS' if ok else 'FAIL - ' + '; '.join(bad)))
    print('           a position-keyed legend would have moved %d of %d classes: %s'
          % (len(moved), len(names), ', '.join(moved) if moved else 'none'))
    return ok


def arm_provenance(tmp):
    """A legend from run A applied to a frame from run B must be REFUSED, naming both."""
    save(tmp, _fake_masks(), PROV_A)
    try:
        load(tmp, PROV_B)
    except ProvenanceMismatch as e:
        msg = str(e)
        ok = 'aaa1111' in msg and 'bbb2222' in msg
        print('  PROVENANCE ARM: %s' % ('PASS - refused, naming both runs' if ok else 'FAIL - refused without naming both: ' + msg))
        return ok
    print('  PROVENANCE ARM: FAIL - the foreign legend was accepted silently')
    return False


def selftest():
    import tempfile, os
    tmp = os.path.join(tempfile.mkdtemp(), 'm.npz')
    print('maskio selftest')
    a = arm_key(tmp)
    b = arm_provenance(tmp)
    print('\n%s' % ('BOTH ARMS PASS' if (a and b) else 'AT LEAST ONE ARM FAILS'))
    return 0 if (a and b) else 1


def show(path):
    z = np.load(path, allow_pickle=False)
    prov = json.loads(str(z['provenance']))
    print('provenance: %s' % json.dumps(prov, sort_keys=True))
    for k in sorted(k for k in z.files if k.startswith('mask__')):
        print('  %-34s %d px' % (k[len('mask__'):], int(z[k].sum())))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'selftest':
        sys.exit(selftest())
    if len(sys.argv) > 2 and sys.argv[1] == 'show':
        show(sys.argv[2])
        sys.exit(0)
    print(__doc__)
    sys.exit(2)
