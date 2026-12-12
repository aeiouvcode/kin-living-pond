import numpy as np, hashlib, sys
from PIL import Image
from scipy import ndimage as ndi

def harmonic_profile(m, cy, cx, rmax=60):
    ths=np.linspace(0,2*np.pi,360,endpoint=False); rr=[]
    for t in ths:
        hit=0.0
        for rad in np.arange(1,rmax,0.2):
            yy=int(round(cy+rad*np.sin(t))); xx=int(round(cx+rad*np.cos(t)))
            if yy<0 or xx<0 or yy>=m.shape[0] or xx>=m.shape[1]: break
            if m[yy,xx]: hit=rad
            else:
                if hit>0: break
        rr.append(hit)
    rr=np.array(rr)
    if rr.mean()<3: return None
    rel=(rr-rr.mean())/rr.mean(); F=np.abs(np.fft.rfft(rel))/len(rel)
    return {k: F[k]*2 for k in (2,3,4,5,6)}, rr.mean(), (rr>0).mean()

def analyse(path, label):
    a=np.asarray(Image.open(path).convert('RGB'),dtype=np.float32)/255.0
    L=0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]
    # PRINCIPLED THRESHOLD, derived from the frame and not chosen: half-max between the
    # background's median luminance and the bright population's 99th percentile.
    bg=np.median(L); hi=np.percentile(L,99.5)
    th=bg+0.5*(hi-bg)
    m=L>th
    lab,n=ndi.label(m)
    out=[]
    for k in range(1,n+1):
        mm=lab==k; sz=int(mm.sum())
        if sz<120 or sz>4000: continue
        cy,cx=ndi.center_of_mass(mm)
        ys,xs=np.nonzero(mm)
        w=xs.max()-xs.min()+1; h=ys.max()-ys.min()+1
        if not (0.55<=w/h<=1.8): continue          # round-ish only: excludes the fish and the glass line
        res=harmonic_profile(mm,cy,cx)
        if res is None: continue
        H,rmean,cov=res
        # isolation: any OTHER kept blob within 1.6 x this radius?
        iso=True
        for k2 in range(1,n+1):
            if k2==k: continue
            if int((lab==k2).sum())<120: continue
            cy2,cx2=ndi.center_of_mass(lab==k2)
            if np.hypot(cy2-cy,cx2-cx)<1.6*rmean: iso=False; break
        out.append((cx,cy,sz,rmean,cov,H,iso))
    return a,L,bg,hi,th,out

frames=sys.argv[1:]
for p in frames:
    a,L,bg,hi,th,out=analyse(p,p)
    print(f'== {p}  sha256 {hashlib.sha256(open(p,"rb").read()).hexdigest()[:16]}')
    print(f'   water/background median {bg:.3f} | bright p99.5 {hi:.3f} | half-max cut {th:.3f}')
    print(f'   candidates {len(out)} (isolated {sum(1 for o in out if o[6])})')
    for cx,cy,sz,rmean,cov,H,iso in sorted(out,key=lambda t:-t[2])[:8]:
        peak=max(H,key=H.get)
        print(f'   blob {sz:5d}px r {rmean:5.1f} cov {cov*100:3.0f}% at ({cx:4.0f},{cy:4.0f}) iso {iso} | '
              f'2f {H[2]:.3f} 3f {H[3]:.3f} 4f {H[4]:.3f} 5f {H[5]:.3f} 6f {H[6]:.3f} | PEAK {peak}f')
