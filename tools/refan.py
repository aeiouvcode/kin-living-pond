import numpy as np
A=np.load('/tmp/ref2.npy'); FPS=30.0
t=A[:,0]/FPS; med=A[:,1]; area=A[:,2]; cx=A[:,3]; cy=A[:,4]; BL=A[:,5]; ang=A[:,6]; el=A[:,7]; tot=A[:,8]
ok=(med>120)&(area>4000)&(area<60000)&(el>1.3)&(el<6)&(area>0.55*tot)
runs=[];s=None
for i in range(len(ok)):
    if ok[i] and s is None: s=i
    if (not ok[i]) and s is not None:
        if i-s>=45: runs.append((s,i))
        s=None
if s is not None and len(ok)-s>=45: runs.append((s,len(ok)))
print('usable runs:',[(round(a/FPS,2),round(b/FPS,2)) for a,b in runs])
res=[]
for a,b in runs:
    th=np.deg2rad(ang[a:b]); th2=np.unwrap(2*th); w=0.5*np.gradient(th2)*FPS
    x=cx[a:b]; y=cy[a:b]
    k=5; ker=np.ones(k)/k
    xs=np.convolve(x,ker,'same'); ys=np.convolve(y,ker,'same')
    vx=np.gradient(xs)*FPS; vy=np.gradient(ys)*FPS; sp=np.hypot(vx,vy)
    vdir=np.arctan2(vy,vx)
    ax=np.cos(th); ay=np.sin(th)
    sgn=np.sign(np.cos(vdir-th)); sgn[sgn==0]=1
    ax*=sgn; ay*=sgn
    slip=np.arctan2(ax*vy-ay*vx, ax*vx+ay*vy)
    bl=np.median(BL[a:b])
    res.append(dict(a=a,b=b,th=th,w=w,sp=sp,slip=slip,bl=bl,vdir=vdir,x=xs,y=ys))
    wdeg=np.degrees(w)
    print('run %.1f-%.1fs dur %.1fs  BL=%.0fpx  |w| p50/p90/max = %.1f / %.1f / %.1f deg/s'%(a/FPS,b/FPS,(b-a)/FPS,bl,np.percentile(abs(wdeg),50),np.percentile(abs(wdeg),90),abs(wdeg).max()))
    print('   speed p50/p90 %.2f/%.2f BL/s  slip |.| p50/p90 %.1f/%.1f deg  frac|w|>10=%.2f >20=%.2f'%(
        np.percentile(sp,50)/bl, np.percentile(sp,90)/bl, np.percentile(abs(np.degrees(slip)),50), np.percentile(abs(np.degrees(slip)),90),
        (abs(wdeg)>10).mean(), (abs(wdeg)>20).mean()))
evs=[]
for r in res:
    w=r['w']; sp=r['sp']; bl=r['bl']; slip=np.degrees(r['slip'])
    thr=0.15
    i=0; n=len(w)
    while i<n:
        if abs(w[i])>thr:
            j=i
            while j<n and abs(w[j])>thr*0.5: j+=1
            seg=slice(i,j); dur=(j-i)/FPS
            if dur>=0.2:
                pk=int(np.argmax(abs(w[seg])))+i
                net=np.degrees(np.sum(w[seg])/FPS)
                rad=(np.median(sp[seg])/max(abs(w[pk]),1e-6))/bl if abs(w[pk])>1e-3 else np.nan
                evs.append(dict(t0=r['a']/FPS+i/FPS,dur=dur,peak=np.degrees(abs(w[pk])),net=abs(net),rad=rad,
                                slipmax=float(np.nanmax(abs(slip[seg]))),sp=np.median(sp[seg])/bl))
            i=j
        else: i+=1
print('\nturn events:',len(evs))
for e in evs: print('  t=%5.2f dur=%.2f peak=%5.1f deg/s net=%5.1f deg R=%5.2f BL slipmax=%4.1f deg sp=%.2f BL/s'%(e['t0'],e['dur'],e['peak'],e['net'],e['rad'],e['slipmax'],e['sp']))
if evs:
    for k in ['dur','peak','net','rad','slipmax']:
        v=np.array([e[k] for e in evs],float)
        print('%-7s n=%d  p50=%.2f p90=%.2f max=%.2f'%(k,len(v),np.nanpercentile(v,50),np.nanpercentile(v,90),np.nanmax(v)))
