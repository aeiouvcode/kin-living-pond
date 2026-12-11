import numpy as np, subprocess
from scipy import ndimage
src='/downloads/video-c0960ac6.mp4'; W,H=480,360; FPS=30.0
p=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf','fps=30,scale=%d:%d'%(W,H),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=10**8)
out=[];i=0
while True:
    buf=p.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    fr=np.frombuffer(buf,np.uint8).reshape(H,W,3).astype(np.float32)
    lum=0.299*fr[:,:,0]+0.587*fr[:,:,1]+0.114*fr[:,:,2]
    sat=fr.max(axis=2)-fr.min(axis=2)
    med=float(np.median(lum))
    mask=(lum<80)&(sat<110)
    er=ndimage.binary_erosion(mask,iterations=3)
    lab,n=ndimage.label(er)
    sizes=ndimage.sum(er,lab,range(1,n+1)) if n else np.array([])
    if n and sizes.max()>150:
        k=int(np.argmax(sizes))+1; area=float(sizes[k-1])
        ys,xs=np.nonzero(lab==k); cx,cy=float(xs.mean()),float(ys.mean())
        x0,y0=xs-cx,ys-cy
        cov=np.array([[(x0*x0).mean(),(x0*y0).mean()],[(x0*y0).mean(),(y0*y0).mean()]])
        ev,evec=np.linalg.eigh(cov); l1,l2=float(ev[1]),float(ev[0])
        ang=float(np.degrees(np.arctan2(evec[1,1],evec[0,1])))
        BL=4.0*np.sqrt(max(l1,1e-6)); el=l1/max(l2,1e-6)
        out.append((i,med,area,cx,cy,BL,ang,el))
    else:
        out.append((i,med,0,0,0,0,0,0))
    i+=1
p.stdout.close();p.wait()
A=np.array(out,float); np.save('/tmp/ref3.npy',A)
print('frames',len(A))
for i in range(0,len(A),30):
    r=A[i]; print('%4d %5.1f lum%4.0f area%6.0f BL%6.1f ang%7.1f el%5.2f'%(r[0],r[0]/30,r[1],r[2],r[5],r[6],r[7]))
