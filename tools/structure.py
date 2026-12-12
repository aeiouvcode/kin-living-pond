import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi

def lum(im):
    a = np.asarray(im.convert('RGB'), dtype=np.float64)/255.0
    return 0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]

def report(path, label):
    L = lum(Image.open(path))
    dark = L < 0.45
    lab, n = ndi.label(dark)
    if n == 0: print(label,'no dark region'); return
    sizes = ndi.sum(dark, lab, range(1,n+1))
    blob = (lab == (np.argmax(sizes)+1))
    interior = ndi.binary_erosion(blob, iterations=4)
    if interior.sum() < 30:
        print(f'{label}: interior only {int(interior.sum())} px - cannot measure internal structure'); return
    # local structure: 5x5 local std (ray-vs-gap amplitude), and residual after a 9x9 blur
    m = interior.astype(np.float64)
    cnt = ndi.uniform_filter(m, 5)*25
    s1 = ndi.uniform_filter(L*m, 5)*25; s2 = ndi.uniform_filter(L*L*m, 5)*25
    var = np.maximum(s2/np.maximum(cnt,1) - (s1/np.maximum(cnt,1))**2, 0)
    lstd = np.sqrt(var)[interior]
    res = np.abs(L - ndi.uniform_filter(L, 9))[interior]
    v = L[interior]
    ys, xs = np.where(interior); y0, y1 = ys.min(), ys.max()
    finband = interior & (np.arange(L.shape[0])[:,None] > y0 + 0.55*(y1-y0))
    fv = L[finband] if finband.sum() > 30 else np.array([])
    print(f'{label:22s} n={int(interior.sum()):5d}  mean {v.mean():.3f}  sd {v.std():.3f}  p10-p90 {np.percentile(v,10):.3f}-{np.percentile(v,90):.3f}  '
          f'local5sd(med) {np.median(lstd):.4f}  resid9(med) {np.median(res):.4f}' + (f'  finband n={finband.sum()} mean {fv.mean():.3f} sd {fv.std():.3f}' if fv.size else '  finband too small'))

for arg in sys.argv[1:]:
    p, l = arg.split(',')
    report(p, l)
