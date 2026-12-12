import numpy as np, hashlib
from PIL import Image
from scipy import ndimage as ndi
p='/tmp/ref/f_017.png'
a=np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)/255.0
L=0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]
H,W=L.shape
picks=[('top-centre large',125,62,30),('left-middle',122,193,24),('left-lower',28,299,22),
       ('bottom-left',72,435,18),('bottom-centre',295,435,13)]
print(f'{p}  sha256 {hashlib.sha256(open(p,"rb").read()).hexdigest()[:16]}  {W}x{H}')
print(f'{"blossom":18} {"cut":>6} {"r":>5} {"cov":>4} | {"2f":>6} {"3f":>6} {"4f":>6} {"5f":>6} {"6f":>6} | peak')
peaks=[]
yy,xx=np.mgrid[0:H,0:W]
for name,cx,cy,r0 in picks:
    rad=np.hypot(yy-cy,xx-cx)
    win=rad<2.0*r0; inner=rad<0.6*r0; ann=(rad>1.25*r0)&(rad<2.0*r0)
    P=np.percentile(L[inner],85); B=np.median(L[ann]); cut=B+0.5*(P-B)
    m=win&(L>cut)
    lab,n=ndi.label(m); k=lab[int(cy),int(cx)]
    if k==0:
        vals=lab[win&m]
        k=vals[0] if len(vals) else 0
    mm=(lab==k)
    if mm.sum()<80:
        print(f'{name:18} no blob'); continue
    ths=np.linspace(0,2*np.pi,360,endpoint=False); rr=[]
    for t in ths:
        hit=0.0
        for s in np.arange(1,2.2*r0,0.2):
            y2=int(round(cy+s*np.sin(t))); x2=int(round(cx+s*np.cos(t)))
            if y2<0 or x2<0 or y2>=H or x2>=W: break
            if mm[y2,x2]: hit=s
            else:
                if hit>0: break
        rr.append(hit)
    rr=np.array(rr); cov=(rr>0).mean()
    rel=(rr-rr.mean())/rr.mean(); F=np.abs(np.fft.rfft(rel))/len(rel)
    Hh={k2:F[k2]*2 for k2 in (2,3,4,5,6)}; peak=max(Hh,key=Hh.get); peaks.append(peak)
    print(f'{name:18} {cut:6.3f} {rr.mean():5.1f} {cov*100:3.0f}% | {Hh[2]:6.3f} {Hh[3]:6.3f} {Hh[4]:6.3f} {Hh[5]:6.3f} {Hh[6]:6.3f} | {peak}f')
print(f'\npeaks: {peaks}   five-lobe agreement: {peaks.count(5)}/{len(peaks)}')
