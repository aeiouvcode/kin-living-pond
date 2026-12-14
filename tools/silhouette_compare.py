import numpy as np
from PIL import Image
from scipy import ndimage as ndi
def sil(path, width=960, drop_top=0.0):
    im = Image.open(path).convert('RGB')
    if im.width != width:
        im = im.resize((width, max(1, int(round(im.height*width/im.width)))), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float64)/255.0
    L = 0.2126*a[:,:,0] + 0.7152*a[:,:,1] + 0.0722*a[:,:,2]
    warm = ((a[:,:,0]-a[:,:,2]) > 0.02) & (L > 0.45)
    if drop_top > 0: warm[:int(drop_top*a.shape[0]), :] = False
    m = ndi.binary_opening(warm, np.ones((3,3)))
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, n+1))
    comp = lab == (int(np.argmax(sizes)) + 1)
    comp = ndi.binary_fill_holes(comp)
    ys, xs = np.nonzero(comp)
    y0,y1,x0,x1 = ys.min(), ys.max(), xs.min(), xs.max()
    sub = comp[y0:y1+1, x0:x1+1]
    H, W = sub.shape
    prof = []
    for i in range(21):
        c = int(round(i*(W-1)/20.0))
        col = np.nonzero(sub[:, c])[0]
        prof.append(0.0 if len(col) == 0 else (col.max()-col.min()+1)/float(W))
    return sub, np.array(prof), (W, H)
rows = [('/tmp/ref/f_024.png','REF f024',0.0,'/tmp/OURPLAIN/f_23.50.png','OURS plain',0.33)]
out = []
for rp, rl, rd, op, ol, od in rows:
    sr, pr, (wr, hr) = sil(rp, drop_top=rd)
    so, po, (wo, ho) = sil(op, drop_top=od)
    print('%-10s box %dx%d aspect %.2f max depth %.3f at station %d/20' % (rl, wr, hr, hr/float(wr), pr.max(), int(np.argmax(pr))))
    print('%-10s box %dx%d aspect %.2f max depth %.3f at station %d/20' % (ol, wo, ho, ho/float(wo), po.max(), int(np.argmax(po))))
    print('  %s: %s' % (rl, ' '.join('%.2f' % v for v in pr)))
    print('  %s: %s' % (ol, ' '.join('%.2f' % v for v in po)))
    out.append((sr, so, rl, ol))
L = 420
sheet = Image.new('RGB', (2*(L+10), 300), (0,0,0))
for k,(sr, so, rl, ol) in enumerate(out):
    for j,(s,col) in enumerate(((sr,(230,120,60)), (np.fliplr(so),(70,160,240)))):
        h, w = s.shape
        sc = L/float(w)
        im = Image.fromarray((s*255).astype(np.uint8)).resize((L, max(1,int(round(h*sc)))), Image.NEAREST)
        m = np.asarray(im) > 127
        arr = np.zeros((m.shape[0], m.shape[1], 3), np.uint8)
        for c in range(3): arr[:,:,c] = np.where(m, col[c], 0)
        sheet.paste(Image.fromarray(arr), (j*(L+10), 0))
sheet.save('/downloads/fish_silhouettes.png')
print('saved silhouettes')
