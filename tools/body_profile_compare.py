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
import numpy as np
from PIL import Image, ImageDraw
POLY = [(300,352),(316,336),(350,328),(400,320),(450,316),(500,318),(540,326),(566,336),(585,350),
        (585,368),(560,380),(520,392),(470,404),(420,412),(380,408),(345,398),(318,382),(302,366)]
def ref_body_mask():
    im = Image.open('/tmp/ref/f_024.png').convert('RGB')
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).polygon(POLY, fill=255)
    return np.asarray(m) > 127
def profile(mask, stations=21):
    ys, xs = np.nonzero(mask)
    x0, x1 = xs.min(), xs.max()
    out = []
    for i in range(stations):
        x = int(round(x0 + i*(x1-x0)/float(stations-1)))
        col = np.nonzero(mask[:, x])[0]
        out.append(0.0 if len(col) == 0 else (col.max()-col.min()+1)/float(x1-x0+1))
    return np.array(out), (x1-x0+1)
m = ref_body_mask()
pr, Lr = profile(m)
print('REF hand-traced body: length %d px  max depth %.3f at station %d/20' % (Lr, pr.max(), int(np.argmax(pr))))
print('  %s' % ' '.join('%.2f' % v for v in pr))
so = sil('/tmp/OURNOFIN/f_23.50.png', drop_top=0.33)[0]
ys, xs = np.nonzero(so)
x0, x1 = xs.min(), xs.max()
po = []
for i in range(21):
    x = int(round(x0 + i*(x1-x0)/20.0))
    col = np.nonzero(so[:, x])[0]
    po.append(0.0 if len(col) == 0 else (col.max()-col.min()+1)/float(x1-x0+1))
po = np.array(po)
print('OURS body only: length %d px  max depth %.3f at station %d/20' % (x1-x0+1, po.max(), int(np.argmax(po))))
print('  %s' % ' '.join('%.2f' % v for v in po))
im = Image.open('/tmp/ref/f_024.png').convert('RGB')
d = ImageDraw.Draw(im)
d.line(POLY + [POLY[0]], fill=(255,0,0), width=2)
for p in POLY: d.ellipse([p[0]-2,p[1]-2,p[0]+2,p[1]+2], fill=(255,255,0))
im.save('/downloads/ref_f024_handtrace.png')
print('overlay saved')
