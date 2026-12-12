import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
def measure(f):
    im=Image.open(f).convert('RGB'); W,H=im.size
    a=np.asarray(im,dtype=np.float32)/255.0
    R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; L=0.299*R+0.587*G+0.114*B
    ex,ey=188.9995*W/540.0, 167.8601*H/1199.0; er=29.3264*W/540.0
    wy0,wy1=int(ey-70),int(ey+70); wx0,wx1=int(ex-70),int(ex+70)
    sub=L[wy0:wy1,wx0:wx1]; out=[]
    for th in (0.72,0.73,0.74,0.75):
        m=sub>th; lab,n=ndi.label(m); cands=[]
        for k in range(1,n+1):
            mm=lab==k; sz=int(mm.sum())
            if sz<150: continue
            cy,cx=ndi.center_of_mass(mm); cands.append((max(abs(cx+wx0-ex),abs(cy+wy0-ey)),k,sz,cx,cy))
        if not cands: out.append(f'L>{th:.2f} FAIL'); continue
        cands.sort(); d,k,sz,cx,cy=cands[0]
        if d>12 or not 0.55<=sz/(np.pi*er*er)<=1.45: out.append(f'L>{th:.2f} ASSERT FAIL'); continue
        mm=lab==k; ths=np.linspace(0,2*np.pi,360,endpoint=False); rr=[]
        for t in ths:
            hit=0.0
            for r in np.arange(1,60,0.2):
                yy=int(round(cy+r*np.sin(t))); xx=int(round(cx+r*np.cos(t)))
                if yy<0 or xx<0 or yy>=mm.shape[0] or xx>=mm.shape[1]: break
                if mm[yy,xx]: hit=r
                else:
                    if hit>0: break
            rr.append(hit)
        rr=np.array(rr); rel=(rr-rr.mean())/rr.mean(); F=np.abs(np.fft.rfft(rel))/len(rel)
        out.append(f'L>{th:.2f} 5f {F[5]*2:.4f} 3f {F[3]*2:.4f} ({sz}px)')
    # wedge chroma: warm pixels inside the blossom box
    box=a[int(ey)-20:int(ey)+20, int(ex)-20:int(ex)+20].reshape(-1,3)
    mx=box.max(1); mn=box.min(1); sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0)
    lum=0.299*box[:,0]+0.587*box[:,1]+0.114*box[:,2]
    body=lum>0.80; warm=body&(box[:,0]-box[:,1]>0.06)
    print(f'{f}')
    print('  '+' | '.join(out))
    print(f'  body RGB {box[body].mean(0).round(3)} sat {sat[body].mean():.3f} | warm px {warm.sum()} R-G {(box[warm,0]-box[warm,1]).mean() if warm.sum() else 0:+.3f} sat {sat[warm].mean() if warm.sum() else 0:.3f}')
for f in sys.argv[1:]: measure(f)
