"""Frame registration by integer shift search + parabolic sub-pixel refinement, then residual motion.
Why: the reference is handheld and our camera is fixed, so a region MAD measures the camera as much as the fish.
Registration removes the camera and leaves the fish. Controls are mandatory before the reference number means
anything: a synthesised camera-only shift must register to ~0, and our own fixed-camera frames must keep their
measured motion.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def L(p):
    a=np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)/255.0
    return 0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]

def mad(a,b):
    return float(np.abs(a-b).mean())

def best_shift(A,B,rng=24):
    """Find the (dy,dx) that, applied to B, best matches A. Integer search then parabolic sub-pixel."""
    h,w=A.shape
    best=(1e9,0,0)
    for dy in range(-rng,rng+1,2):
        for dx in range(-rng,rng+1,2):
            ys=slice(max(0,dy),h+min(0,dy)); xs=slice(max(0,dx),w+min(0,dx))
            ys2=slice(max(0,-dy),h+min(0,-dy)); xs2=slice(max(0,-dx),w+min(0,-dx))
            d=np.abs(A[ys,xs]-B[ys2,xs2]).mean()
            if d<best[0]: best=(d,dy,dx)
    _,dy0,dx0=best
    def cost(dy,dx):
        ys=slice(max(0,dy),h+min(0,dy)); xs=slice(max(0,dx),w+min(0,dx))
        ys2=slice(max(0,-dy),h+min(0,-dy)); xs2=slice(max(0,-dx),w+min(0,-dx))
        return np.abs(A[ys,xs]-B[ys2,xs2]).mean()
    c0=cost(dy0,dx0); cy=cost(dy0+1,dx0); c_y=cost(dy0-1,dx0); cx=cost(dy0,dx0+1); c_x=cost(dy0,dx0-1)
    def parab(cm,c0,cp):
        den=(cm-2*c0+cp)
        return 0.0 if abs(den)<1e-9 else 0.5*(cm-cp)/den
    return dy0+parab(c_y,c0,cy), dx0+parab(c_x,c0,cx), c0

def residual(A,B,box=None):
    dy,dx,c0=best_shift(A,B)
    Bs=ndi.shift(B,(dy,dx),order=3,mode='nearest')
    if box is None:
        return mad(A,Bs),dy,dx
    return mad(A[box],Bs[box]),dy,dx
