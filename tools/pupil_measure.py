import numpy as np
from PIL import Image
from scipy import ndimage as ndi
im = Image.open('/tmp/WNF/f_23.50.png').convert('RGB')
a = np.asarray(im, dtype=np.float64)/255.0
L = 0.2126*a[:,:,0]+0.7152*a[:,:,1]+0.0722*a[:,:,2]
warm = ((a[:,:,0]-a[:,:,2]) > 0.02) & (L > 0.45)
warm[:int(0.33*a.shape[0]), :] = False
m = ndi.binary_opening(warm, np.ones((3,3)))
lab, n = ndi.label(m)
sizes = ndi.sum(m, lab, range(1, n+1))
body = ndi.binary_fill_holes(lab == (int(np.argmax(sizes)) + 1))
ys, xs = np.nonzero(body)
Lb = int(xs.max()-xs.min()+1)
print('OURS native body length %d px, area %d' % (Lb, int(body.sum())))
sub = L[332:366, 338:370]
dark = sub < 0.28
dark = ndi.binary_opening(dark, np.ones((2,2)))
lab2, k = ndi.label(dark)
if k:
    s2 = ndi.sum(dark, lab2, range(1, k+1))
    j = int(np.argmax(s2))
    yy, xx = np.nonzero(lab2 == j+1)
    w, h = xx.max()-xx.min()+1, yy.max()-yy.min()+1
    print('OURS pupil %dx%d px = %.1f px mean diameter -> %.3f of body length' % (w, h, (w+h)/2.0, ((w+h)/2.0)/Lb))
else:
    print('no pupil blob found at that threshold')
for t in (0.20, 0.24, 0.28, 0.32):
    d2 = ndi.binary_opening(L[332:366, 338:370] < t, np.ones((2,2)))
    l3, k3 = ndi.label(d2)
    if k3:
        s3 = ndi.sum(d2, l3, range(1, k3+1)); j3 = int(np.argmax(s3))
        yy, xx = np.nonzero(l3 == j3+1)
        print('  threshold %.2f -> %dx%d px (%.3f of body)' % (t, xx.max()-xx.min()+1, yy.max()-yy.min()+1,
              ((xx.max()-xx.min()+1)+(yy.max()-yy.min()+1))/2.0/Lb))
