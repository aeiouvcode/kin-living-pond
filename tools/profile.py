import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
def lum(p):
    a=np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)/255.0
    return 0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]
def profile(p, thresh=0.45):
    L=lum(p)
    bright=ndi.binary_opening(L>thresh,np.ones((3,3)))
    lab,n=ndi.label(bright)
    if n==0: return None
    sizes=ndi.sum(bright,lab,range(1,n+1)); k=int(np.argmax(sizes))+1
    body=ndi.binary_fill_holes(lab==k)
    body=ndi.binary_erosion(body,np.ones((3,3)),iterations=2)
    ys,xs=np.where(body)
    x0,x1=xs.min(),xs.max()
    cols=[];heights=[]
    for x in range(x0,x1+1):
        col=np.where(body[:,x])[0]
        if len(col)<3: heights.append(0); cols.append(np.nan); continue
        heights.append(len(col)); cols.append(float(np.median(L[col,x])))
    cols=np.array(cols); heights=np.array(heights)
    keep=heights>=0.4*heights.max()
    c=cols[keep]; c=c[~np.isnan(c)]
    d=np.abs(np.diff(c))
    return dict(area=int(body.sum()), bbox=(int(x0),int(x1),int(ys.min()),int(ys.max())), n=len(c),
                mean=float(c.mean()), mn=float(c.min()), mx=float(c.max()), rng=float(c.max()-c.min()),
                meanstep=float(d.mean()), maxstep=float(d.max()))
for p in sys.argv[1:]:
    r=profile(p)
    if r is None: print(p,'no bright region'); continue
    print(f'{p:34s} area {r["area"]:6d} bbox x{r["bbox"][0]}-{r["bbox"][1]} y{r["bbox"][2]}-{r["bbox"][3]} n={r["n"]:3d} mean {r["mean"]:.3f} min {r["mn"]:.3f} max {r["mx"]:.3f} range {r["rng"]:.3f} mean|step| {r["meanstep"]:.4f} max|step| {r["maxstep"]:.3f}')
