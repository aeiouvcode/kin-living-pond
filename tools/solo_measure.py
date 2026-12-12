import numpy as np
from PIL import Image
from scipy import ndimage as ndi
im=Image.open('/tmp/Z5/f_15.10.png').convert('RGB'); W,H=im.size
a=np.asarray(im,dtype=np.float32)/255.0
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; L=0.299*R+0.587*G+0.114*B
ex,ey=188.9995*W/540.0, 167.8601*H/1199.0; er=29.3264*W/540.0
wy0,wy1=int(ey-70),int(ey+70); wx0,wx1=int(ex-70),int(ex+70)
sub=L[wy0:wy1,wx0:wx1]
print(f'expected centroid ({ex:.1f},{ey:.1f}) radius {er:.1f} px -> implied area {np.pi*er*er:.0f} px')
for th in (0.72,0.73,0.74,0.75,0.76):
    m=sub>th; lab,n=ndi.label(m); cands=[]
    for k in range(1,n+1):
        mm=lab==k; sz=int(mm.sum())
        if sz<150: continue
        cy,cx=ndi.center_of_mass(mm); cands.append((max(abs(cx+wx0-ex),abs(cy+wy0-ey)),k,sz,cx,cy))
    if not cands: print(f'L>{th:.2f}: FAIL no blob >=150 px'); continue
    cands.sort(); d,k,sz,cx,cy=cands[0]
    if d>12: print(f'L>{th:.2f}: ASSERTION FAIL nearest blob {d:.0f} px away'); continue
    mm=lab==k; ar=sz/(np.pi*er*er)
    if not 0.55<=ar<=1.45: print(f'L>{th:.2f}: ASSERTION FAIL area {sz} px is {ar:.2f}x implied'); continue
    ths=np.linspace(0,2*np.pi,360,endpoint=False); rr=[]
    for t in ths:
        hit=0.0
        for r in np.arange(1,60,0.2):
            yy=int(round(cy+r*np.sin(t))); xx=int(round(cx+r*np.cos(t)))
            if yy<0 or xx<0 or yy>=mm.shape[0] or xx>=mm.shape[1]: break
            if mm[yy,xx]: hit=r
            else:
                if hit>0: break
        rr.append(hit)
    rr=np.array(rr); cov=(rr>0).mean()
    rel=(rr-rr.mean())/rr.mean(); F=np.abs(np.fft.rfft(rel))/len(rel)
    print(f'L>{th:.2f}: ACCEPT {sz}px ({ar:.2f}x implied) centroid off {d:.0f}px cov {cov*100:.0f}% r {rr.min():.1f}-{rr.max():.1f} mean {rr.mean():.1f} | 5-fold {F[5]*2:.4f} 3-fold {F[3]*2:.4f} 5/3 {F[5]/max(F[3],1e-9):.2f}')
print('REFERENCE one clean blossom (f017): 5-fold 0.1080 | 3-fold 0.1588 | 5/3 0.68')
