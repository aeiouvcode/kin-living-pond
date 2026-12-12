import numpy as np
from PIL import Image
from scipy import ndimage as ndi
def sil_from_mask(m, cy, cx, tag):
    th=np.linspace(0,2*np.pi,180,endpoint=False); rr=[]
    for t in th:
        hit=0.0
        for r in np.arange(1, 0.6*m.shape[0], 0.5):
            yy=int(round(cy+r*np.sin(t))); xx=int(round(cx+r*np.cos(t)))
            if yy<0 or xx<0 or yy>=m.shape[0] or xx>=m.shape[1]: break
            if m[yy,xx]: hit=r
            else:
                if hit>0: break
        rr.append(hit)
    rr=np.array(rr)
    if (rr>0).mean()<0.95:
        print(f'{tag}: profile incomplete ({(rr>0).mean()*100:.0f}%)'); return
    mr=rr.mean(); rel=(rr-mr)/mr
    F=np.abs(np.fft.rfft(rel))/len(rel)
    print(f'{tag:34s} mean radius {mr:.1f} px | 5-fold {F[5]*2:.4f} | 3-fold {F[3]*2:.4f} | 5/3 {F[5]/max(F[3],1e-9):.2f}')
im=Image.open('/tmp/flower.png').convert('RGBA')
a=np.asarray(im,dtype=np.float32)/255.0
m=a[:,:,3]>0.5
lab,n=ndi.label(m); sizes=ndi.sum(m,lab,range(1,n+1)); k=int(np.argmax(sizes))+1
mm=lab==k; cy,cx=ndi.center_of_mass(mm)
print(f'texture {im.size}, blob {int(mm.sum())} px')
sil_from_mask(mm,cy,cx,'OURS single blossom (texture)')
ref=Image.open('/tmp/ref/f_017.png').convert('RGB')
for (x0,y0,x1,y1,tag) in ((30,80,130,180,'REF flower A'),(150,40,250,140,'REF flower B'),(830,150,930,250,'REF flower C')):
    crop=np.asarray(ref.crop((x0,y0,x1,y1)),dtype=np.float32)/255.0
    L=0.299*crop[:,:,0]+0.587*crop[:,:,1]+0.114*crop[:,:,2]
    mm=ndi.binary_opening(L>0.82,np.ones((3,3)))
    if mm.sum()<100: print(f'{tag}: too few px ({int(mm.sum())})'); continue
    lab,n=ndi.label(mm); sizes=ndi.sum(mm,lab,range(1,n+1)); k=int(np.argmax(sizes))+1
    mm=lab==k; cy,cx=ndi.center_of_mass(mm)
    sil_from_mask(mm,cy,cx,f'{tag} ({int(mm.sum())} px)')
