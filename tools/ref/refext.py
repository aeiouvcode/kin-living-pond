import glob, json
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import ConvexHull
W,H=960,720
def sol(m):
    ys,xs=np.nonzero(m)
    if len(xs)<10: return 0.0
    try: return len(xs)/ConvexHull(np.column_stack([xs,ys])).volume
    except Exception: return 0.0
def pick(m,minarea,maxsolid,minw=60,minh=40):
    lab,n=ndimage.label(m); best=None
    for k in range(1,n+1):
        ys,xs=np.nonzero(lab==k)
        if len(xs)<minarea: continue
        w=xs.max()-xs.min()+1; hh=ys.max()-ys.min()+1
        if w<minw or hh<minh or w>3.5*hh: continue
        if sol(lab==k)>maxsolid: continue
        if best is None or len(xs)>best['area']:
            best=dict(x0=int(xs.min()),x1=int(xs.max()),y0=int(ys.min()),y1=int(ys.max()),w=int(w),h=int(hh),
                      cx=float(xs.mean()),cy=float(ys.mean()),area=int(len(xs)))
    return best
rows=[]
for f in sorted(glob.glob('/tmp/ref/f_*.png')):
    a=np.asarray(Image.open(f).convert('RGB'),dtype=np.float32)/255.0
    R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]
    mx=a.max(axis=2); mn=a.min(axis=2); V=mx
    dark_bg=float(np.median(V))<0.40
    moor=None if dark_bg else pick(ndimage.binary_opening(V<0.30,iterations=2),2500,0.95,80,50)
    warm=ndimage.binary_closing(ndimage.binary_opening((R-B>0.02)&(R>0.35),iterations=2),iterations=4)
    pearl=pick(warm,2500,0.88)
    rows.append(dict(frame=f.split('/')[-1],dark_bg=dark_bg,moor=moor,pearl=pearl))
json.dump(rows,open('/tmp/ref_stats4.json','w'),indent=1)
def st(v):
    v=sorted(x for x in v if x is not None)
    if not v: return None
    n=len(v)
    return dict(n=n,median=round(v[n//2],3),p10=round(v[max(0,int(0.1*n))],3),p90=round(v[min(n-1,int(0.9*n))],3),min=round(v[0],3),max=round(v[-1],3))
cnt=[(1 if r['moor'] else 0)+(1 if r['pearl'] else 0) for r in rows]
print('frames',len(rows),'dark scenes',sum(r['dark_bg'] for r in rows))
print('fish per frame',{c:cnt.count(c) for c in sorted(set(cnt))})
for nm in ('moor','pearl'):
    print(nm,'width frac  ',st([r[nm]['w']/W for r in rows if r[nm]]))
    print(nm,'vertical pos',st([1.0-(r[nm]['cy']/H) for r in rows if r[nm]]))
both=[r for r in rows if r['moor'] and r['pearl']]
print('separation frac',st([abs(r['moor']['cx']-r['pearl']['cx'])/W for r in both]))
print('size ratio     ',st([max(r['moor']['w'],r['pearl']['w'])/min(r['moor']['w'],r['pearl']['w']) for r in both]))
print('overlap (bbox) ',st([ (max(0,min(r['moor']['x1'],r['pearl']['x1'])-max(r['moor']['x0'],r['pearl']['x0']))*max(0,min(r['moor']['y1'],r['pearl']['y1'])-max(r['moor']['y0'],r['pearl']['y0']))) / max(1,min((r['moor']['x1']-r['moor']['x0'])*(r['moor']['y1']-r['moor']['y0']),(r['pearl']['x1']-r['pearl']['x0'])*(r['pearl']['y1']-r['pearl']['y0']))) for r in both]))
edge=[r['frame'] for r in rows if any(v and (v['x0']<=1 or v['x1']>=W-2 or v['y0']<=1 or v['y1']>=H-2) for v in (r['moor'],r['pearl']))]
print('frames with a detected fish at an edge:',len(edge),'of',len(rows))
