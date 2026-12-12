import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
def candidates(p,minpx=120):
    a=np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)/255.0
    L=0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]
    R,B=a[:,:,0],a[:,:,2]
    m=ndi.binary_opening(((R-B)>0.02)&(L>0.45),np.ones((3,3)))
    m=ndi.binary_closing(m,np.ones((3,3)))
    lab,n=ndi.label(m)
    out=[]
    for k in range(1,n+1):
        mm=lab==k
        if mm.sum()<minpx: continue
        ys,xs=np.where(mm)
        if xs.min()<=1 or ys.min()<=1 or xs.max()>=L.shape[1]-2 or ys.max()>=L.shape[0]-2: continue
        w=xs.max()-xs.min()+1; h=ys.max()-ys.min()+1
        if h<6 or w<10: continue
        ar=w/h
        if not (1.1<=ar<=5.0): continue
        y0,y1=ys.min(),ys.max(); x0=xs.min()
        if x0-62>=0: wb=(slice(y0,y1+1),slice(x0-60,x0-19))
        else: wb=(slice(y0,y1+1),slice(min(xs.max()+20,L.shape[1]-1),min(xs.max()+60,L.shape[1])))
        wat=L[wb]
        out.append(dict(px=int(mm.sum()),bbox=(int(xs.min()),int(xs.max()),int(y0),int(y1)),ar=round(float(ar),2),
                        fish=float(L[mm].mean()),water=float(wat.mean()),sep=float(L[mm].mean()-wat.mean()),
                        fishsd=float(L[mm].std()),watsd=float(wat.std()),medL=float(np.median(L))))
    return out
for p in sys.argv[1:]:
    cs=candidates(p)
    if not cs: print(f'{p[-9:]}  no fish-shaped warm blob'); continue
    cs.sort(key=lambda c:-c['px']); c=cs[0]
    print(f"{p[-9:]}  medL {c['medL']:.3f} | {c['px']:5d}px x{c['bbox'][0]}-{c['bbox'][1]} y{c['bbox'][2]}-{c['bbox'][3]} ar {c['ar']} | fish {c['fish']:.3f} (sd {c['fishsd']:.3f}) water {c['water']:.3f} (sd {c['watsd']:.3f}) SEP {c['sep']:+.3f} | {len(cs)-1} other blobs")
