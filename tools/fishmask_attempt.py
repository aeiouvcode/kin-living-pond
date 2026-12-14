import numpy as np
from PIL import Image
from scipy import ndimage as ndi
K = 4.0
SEED = {19:(0.02,0.05,0.18,0.42), 20:(0.02,0.10,0.20,0.50), 21:(0.02,0.35,0.22,0.72),
        22:(0.02,0.10,0.20,0.50), 23:(0.55,0.45,0.85,0.72), 24:(0.60,0.50,0.90,0.78),
        25:(0.60,0.45,0.90,0.70), 26:(0.02,0.30,0.25,0.70), 27:(0.02,0.35,0.25,0.75)}
NULL = {19:(0.70,0.05,0.95,0.25), 20:(0.72,0.06,0.95,0.26), 21:(0.72,0.05,0.95,0.25),
        22:(0.72,0.06,0.95,0.26), 23:(0.03,0.10,0.22,0.35), 24:(0.03,0.10,0.22,0.35),
        25:(0.03,0.12,0.22,0.38), 26:(0.70,0.10,0.95,0.35), 27:(0.70,0.10,0.95,0.35)}
def load(n, w=960):
    im = Image.open('/tmp/ref/f_%03d.png' % n).convert('RGB')
    if im.width != w:
        im = im.resize((w, max(1, int(round(im.height * w / im.width)))), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float64) / 255.0
    return a, 0.2126*a[:,:,0] + 0.7152*a[:,:,1] + 0.0722*a[:,:,2]
def boxmask(shape, f):
    h, w = shape
    m = np.zeros(shape, bool)
    m[int(f[1]*h):int(f[3]*h), int(f[0]*w):int(f[2]*w)] = True
    return m
def fit(L, m):
    ys, xs = np.nonzero(m)
    X = xs/float(L.shape[1]); Y = ys/float(L.shape[0])
    A = np.stack([np.ones(len(xs)), X, Y, X*X, Y*Y, X*Y], 1)
    coef, *_ = np.linalg.lstsq(A, L[ys, xs], rcond=None)
    gx = np.arange(L.shape[1])[None,:]/L.shape[1]; gy = np.arange(L.shape[0])[:,None]/L.shape[0]
    pred = coef[0] + coef[1]*gx + coef[2]*gy + coef[3]*gx*gx + coef[4]*gy*gy + coef[5]*gx*gy
    res = L[ys, xs] - (coef[0] + coef[1]*X + coef[2]*Y + coef[3]*X*X + coef[4]*Y*Y + coef[5]*X*Y)
    sig = 1.4826*np.median(np.abs(res - np.median(res)))
    return pred, max(float(sig), 1e-4)
def find(L, seed):
    m = boxmask(L.shape, seed)
    pred, sig = fit(L, m)
    det = np.abs(L - pred) > K*sig
    det = ndi.binary_opening(det, np.ones((3,3)))
    lab, n = ndi.label(det)
    if n == 0: return 0, det, sig
    sizes = ndi.sum(det, lab, range(1, n+1))
    return int(sizes.max()), det, sig
def assembled():
    blocks = []
    for n in sorted(SEED):
        a, L = load(n)
        h, w = L.shape
        f = SEED[n]
        x0, x1 = int(f[0]*w), int(f[2]*w); y0, y1 = int(f[1]*h), int(f[3]*h)
        for y in range(y0, y1-16, 16):
            for x in range(x0, x1-16, 16):
                blocks.append(L[y:y+16, x:x+16])
    h, w = 720, 960
    out = np.zeros((h, w)); i = 0
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            out[y:y+16, x:x+16] = blocks[i % len(blocks)]; i += 1
    return out
if __name__ == '__main__':
    print("frame  fish-px  share   sigma  spatial-null  seed-perturbation")
    tot = []
    for n in sorted(SEED):
        a, L = load(n)
        area, det, sig = find(L, SEED[n])
        share = area / float(L.size); tot.append(area)
        nm = boxmask(L.shape, NULL[n]); nullpx = int((det & nm).sum())
        rel = []
        for dx, dy in ((0.03,0),(-0.03,0),(0,0.03),(0,-0.03)):
            f = list(SEED[n]); f[0]+=dx; f[2]+=dx; f[1]+=dy; f[3]+=dy
            f = [min(max(v,0.0),1.0) for v in f]
            ar, _, _ = find(L, tuple(f))
            rel.append(abs(ar-area)/max(1.0,area))
        print("%3d   %7d  %.4f  %.4f  %5d px      %.1f%%" % (n, area, share, sig, nullpx, 100*max(rel)))
    print("recovery across the nine: min %d max %d mean %.0f spread %.0f%% of mean"
          % (min(tot), max(tot), np.mean(tot), 100*(max(tot)-min(tot))/np.mean(tot)))
    A = assembled()
    area, det, sig = find(A, (0.0,0.0,0.30,0.30))
    print("ASSEMBLED FISH-FREE FRAME: detections %d px, largest %d px, sigma %.4f" % (int(det.sum()), area, sig))
