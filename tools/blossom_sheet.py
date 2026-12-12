import numpy as np
from PIL import Image
from scipy import ndimage as ndi
# OUR side: accepted blob at L>0.74, centroid and mean radius known
our=Image.open('/tmp/Z5/f_15.10.png').convert('RGB')
oc=(144.2,128.1); orr=16.6   # measured mean radius of the accepted mask, px
# REFERENCE side: same procedure inside the clean crop f017 x150-250 y40-140
ref=Image.open('/tmp/ref/f_017.png').convert('RGB')
rc=ref.crop((150,40,250,140)); ra=np.asarray(rc,dtype=np.float32)/255.0
Lr=0.299*ra[:,:,0]+0.587*ra[:,:,1]+0.114*ra[:,:,2]
m=Lr>np.median(Lr)+0.05
lab,n=ndi.label(m); sizes=ndi.sum(m,lab,range(1,n+1)); k=int(np.argmax(sizes))+1
mm=lab==k; cy,cx=ndi.center_of_mass(mm)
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
rr=np.array(rr); rmean=rr.mean()
rel=(rr-rr.mean())/rr.mean(); F=np.abs(np.fft.rfft(rel))/len(rel)
print(f'REFERENCE same procedure: blob {int(mm.sum())}px centroid ({cx:.1f},{cy:.1f}) mean r {rmean:.1f} | 5-fold {F[5]*2:.4f} 3-fold {F[3]*2:.4f} 5/3 {F[5]/max(F[3],1e-9):.2f}')
S=420
def cut(img,cx,cy,r):
    b=2.7*r
    return img.crop((int(cx-b/2),int(cy-b/2),int(cx+b/2),int(cy+b/2))).resize((S,S),Image.NEAREST)
o=cut(our,oc[0],oc[1],orr)
r2=cut(ref,150+cx,40+cy,rmean)
sh=Image.new('RGB',(S*2+16,S),(30,30,30)); sh.paste(o,(0,0)); sh.paste(r2,(S+16,0))
sh.save('/downloads/SILHOUETTE_ours_vs_ref_1to1.png')
print(f'sheet: ours mean r {orr:.1f}px | reference mean r {rmean:.1f}px, both cut at 2.7r and shown at {S}px')
