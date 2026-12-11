import numpy as np, csv, sys, json
BL=0.64; CAMZ=3.2; HH=1.1647
def load(path):
    d={}
    for r in csv.reader(open(path)):
        d[(float(r[0]),int(r[1]))]=[float(x) for x in r[3:]]
    ts=sorted(set(k[0] for k in d)); fis=sorted(set(k[1] for k in d))
    return {fi:np.array([[t]+d[(t,fi)] for t in ts if (t,fi) in d]) for fi in fis}
def rate(ang,dt):
    return np.gradient(np.unwrap(ang))/dt
def analyze(A,label,quiet=False):
    t=A[:,0]; dt=float(np.median(np.diff(t)))
    x,y,z=A[:,1],A[:,2],A[:,3]; sp=A[:,6]; ry=A[:,7]; qy=A[:,8]
    st=[A[:,9],A[:,10],A[:,11],A[:,12]]
    wb=rate(qy,dt); wd=rate(ry,dt)
    ws=[rate(a,dt) for a in st]; wr=[ws[k]-wb for k in range(4)]
    pz=(CAMZ-z)/CAMZ
    yv={'raw':y,'norm':y/pz,'hh':y/(pz*HH)}
    R={}
    aw=np.abs(wb); ad=np.abs(wd)
    R['sp_p50']=float(np.percentile(sp,50)); R['sp_p90']=float(np.percentile(sp,90))
    for nm,w in (('body',aw),('dir',ad)):
        R[nm+'_p50']=float(np.percentile(w,50)); R[nm+'_p90']=float(np.percentile(w,90)); R[nm+'_p99']=float(np.percentile(w,99))
        R[nm+'_frac03']=float((w>0.3).mean()); R[nm+'_frac06']=float((w>0.6).mean()); R[nm+'_frac10']=float((w>1.0).mean())
    dyaw=np.abs(np.diff(np.unwrap(qy)))
    R['snap_frames']=int((dyaw>np.deg2rad(20)).sum()); R['snap_per_min']=float(R['snap_frames']/(len(t)*dt/60.0))
    for k,v in yv.items(): R['below055_'+k]=float((v<-0.55).mean())
    R['y_norm_min']=float(yv['norm'].min())
    thr=0.3; n=len(aw); i=0; evs=[]
    while i<n:
        if aw[i]>thr:
            j=i
            while j<n and aw[j]>thr*0.5: j+=1
            if (j-i)*dt>=0.10:
                seg=slice(i,j); pk=i+int(np.argmax(aw[seg]))
                pks=[i+int(np.argmax(np.abs(wr[k][seg]))) for k in range(4)]
                evs.append(dict(t0=float(t[i]),dur=(j-i)*dt,peak=float(aw[pk]),net=float(abs(np.sum(wb[seg])*dt)),
                    radius=float(sp[pk]/max(aw[pk],1e-6)/BL),
                    rel=[float(np.sum(wr[k][seg])*dt) for k in range(4)],
                    pkrel=[float(np.abs(wr[k][seg]).max()) for k in range(4)],
                    lag=float((pks[0]-pks[3])*dt), sp=float(np.median(sp[seg]))))
            i=j
        else: i+=1
    R['n_ev']=len(evs); R['evs']=evs
    if evs:
        for k in ['dur','peak','net','radius','lag']:
            v=np.array([e[k] for e in evs]); R[k+'_p50']=float(np.median(v)); R[k+'_p90']=float(np.percentile(v,90)); R[k+'_max']=float(v.max())
        rel=np.array([e['rel'] for e in evs]); pkr=np.array([e['pkrel'] for e in evs])
        R['rel_med']=[float(np.median(rel[:,k])) for k in range(4)]
        R['rel_absmed']=[float(np.median(np.abs(rel[:,k]))) for k in range(4)]
        R['pkrel_med']=[float(np.median(pkr[:,k])) for k in range(4)]
    if not quiet:
        print('== %s  dur %.1fs  speed p50 %.3f'%(label,len(t)*dt,R['sp_p50']))
        print('  |w_body| p50 %.2f p90 %.2f p99 %.2f  frac>0.3 %.3f >0.6 %.3f >1.0 %.3f'%(R['body_p50'],R['body_p90'],R['body_p99'],R['body_frac03'],R['body_frac06'],R['body_frac10']))
        print('  |w_dir | p50 %.2f p90 %.2f p99 %.2f  frac>0.3 %.3f >0.6 %.3f >1.0 %.3f'%(R['dir_p50'],R['dir_p90'],R['dir_p99'],R['dir_frac03'],R['dir_frac06'],R['dir_frac10']))
        print('  snaps >20deg/frame: %d (%.1f/min)  below-0.55 raw %.3f norm %.3f hh %.3f  y_norm_min %.3f'%(R['snap_frames'],R['snap_per_min'],R['below055_raw'],R['below055_norm'],R['below055_hh'],R['y_norm_min']))
        print('  turns %d  dur p50 %.2fs peak p50 %.2f net p50 %.0fdeg R p50 %.2fBL'%(R['n_ev'],R.get('dur_p50',0),R.get('peak_p50',0),np.degrees(R.get('net_p50',0)),R.get('radius_p50',0)))
        if evs:
            print('  station rel-net med (deg): nose %.1f  q1 %.1f  q2 %.1f  tail %.1f'%tuple(np.degrees(R['rel_med'])))
            print('  station peak rel w med  : nose %.2f  q1 %.2f  q2 %.2f  tail %.2f'%tuple(R['pkrel_med']))
            print('  nose-vs-tail peak lag p50 %+.3fs'%R['lag_p50'])
    return R
if __name__=='__main__':
    tag=sys.argv[1] if len(sys.argv)>1 else 'base'
    out={}
    for m in [0,1,2,4,3]:
        D=load('/tmp/ft_m%d_%s.csv'%(m,tag))
        for fi,A in D.items(): out['m%df%d'%(m,fi)]=analyze(A,'mode %d fish %d (%s)'%(m,fi,tag))
    json.dump(out,open('/tmp/%s_summary.json'%tag,'w'),indent=1)
