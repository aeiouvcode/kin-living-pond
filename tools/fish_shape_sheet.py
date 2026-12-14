import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
def crop_fish(path, width=960):
    im = Image.open(path).convert('RGB')
    if im.width != width:
        im = im.resize((width, max(1, int(round(im.height*width/im.width)))), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float64)/255.0
    L = 0.2126*a[:,:,0] + 0.7152*a[:,:,1] + 0.0722*a[:,:,2]
    warm = ((a[:,:,0]-a[:,:,2]) > 0.02) & (L > 0.45)
    m = ndi.binary_opening(warm, np.ones((3,3)))
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, n+1))
    comp = lab == (int(np.argmax(sizes)) + 1)
    ys, xs = np.nonzero(comp)
    pad = 12
    y0, y1 = max(0, ys.min()-pad), min(a.shape[0], ys.max()+pad)
    x0, x1 = max(0, xs.min()-pad), min(a.shape[1], xs.max()+pad)
    return Image.fromarray((a[y0:y1, x0:x1]*255).astype(np.uint8))
def tile(im, size=400, label=''):
    sc = size/float(max(im.size))
    im2 = im.resize((max(1,int(im.size[0]*sc)), max(1,int(im.size[1]*sc))), Image.LANCZOS)
    out = Image.new('RGB', (size, size+18), (12,12,12))
    out.paste(im2, ((size-im2.size[0])//2, 18+(size-im2.size[1])//2))
    ImageDraw.Draw(out).text((4,3), label, fill=(255,255,0))
    return out
rows = [('/tmp/ref/f_020.png','REF f020 flat water','/tmp/OURPLAIN/f_23.50.png','OURS plain water'),
        ('/tmp/ref/f_024.png','REF f024 at surface','/tmp/OURPLAIN/f_23.50.png','OURS plain water'),
        ('/tmp/ref/f_004.png','REF f004 canopy','/tmp/BS150s7/f_23.50.png','OURS canopy')]
S=400
sheet = Image.new('RGB',(2*S, 3*(S+18)),(10,10,10))
for i,(rp,rl,op,ol) in enumerate(rows):
    sheet.paste(tile(crop_fish(rp), S, rl), (0, i*(S+18)))
    sheet.paste(tile(crop_fish(op), S, ol), (S, i*(S+18)))
sheet.save('/downloads/fish_shape_compare.png')
print('saved', sheet.size)
