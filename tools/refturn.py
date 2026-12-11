import numpy as np, subprocess, sys, json
from scipy import ndimage

src = sys.argv[1] if len(sys.argv) > 1 else '/downloads/video-c0960ac6.mp4'
W, H = 480, 360
FPS = 30.0
cmd = ['ffmpeg','-v','error','-i',src,'-vf','fps=30,scale=%d:%d'%(W,H),'-f','rawvideo','-pix_fmt','rgb24','-']
p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10**8)
rows = []
i = 0
while True:
    buf = p.stdout.read(W*H*3)
    if len(buf) < W*H*3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
    lum = 0.299*fr[:,:,0] + 0.587*fr[:,:,1] + 0.114*fr[:,:,2]
    sat = fr.max(axis=2) - fr.min(axis=2)
    mask = (lum < 70) & (sat < 90)
    lab, n = ndimage.label(mask)
    if n == 0:
        rows.append((i, 0, np.nan, np.nan, 0, np.nan, np.nan, np.nan, np.nan)); i += 1; continue
    sizes = ndimage.sum(mask, lab, range(1, n+1))
    k = int(np.argmax(sizes)) + 1
    area = float(sizes[k-1])
    ys, xs = np.nonzero(lab == k)
    cx, cy = xs.mean(), ys.mean()
    x0, y0 = xs - cx, ys - cy
    mxx, myy, mxy = (x0*x0).mean(), (y0*y0).mean(), (x0*y0).mean()
    cov = np.array([[mxx, mxy], [mxy, myy]])
    ev, evec = np.linalg.eigh(cov)
    l1, l2 = float(ev[1]), float(ev[0])
    ang = float(np.degrees(np.arctan2(evec[1,1], evec[0,1])))  # major axis dir
    BL = 4.0*np.sqrt(max(l1, 1e-6))
    elong = l1/max(l2, 1e-6)
    rows.append((i, area, cx, cy, BL, ang, elong, float(lum[ys, xs].mean()), float(np.degrees(ang)%180)))
    i += 1
p.stdout.close(); p.wait()
np.save('/tmp/refturn_%s.npy' % src.split('/')[-1].split('.')[0], np.array(rows, dtype=object), allow_pickle=True)
print('frames', len(rows))
a = np.array([r[:8] for r in rows], dtype=float)
area = a[:,1]; BL = a[:,4]; elong = a[:,6]
print('area pct', np.nanpercentile(area,[5,50,95]).round(0), 'BL pct', np.nanpercentile(BL,[5,50,95]).round(1), 'elong pct', np.nanpercentile(elong,[5,50,95]).round(2))
