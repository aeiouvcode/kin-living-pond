import numpy as np,csv,json,sys
CAMZ=3.2; HH=1.1647
def load(path):
    d={}
    for r in csv.reader(open(path)): d[(float(r[0]),int(r[1]))]=[float(x) for x in r[3:]]
    ts=sorted(set(k[0] for k in d)); return {fi:np.array([[t]+d[(t,fi)] for t in ts if (t,fi) in d]) for fi in sorted(set(k[1] for k in d))}
def mets(A):
    t=A[:,0]; dt=float(np.median(np.diff(t)))
    x,y,z=A[:,1],A[:,2],A[:,3]; sp=A[:,6]; ry=A[:,7]; qy=A[:,8]
    a0,a3=A[:,9],A[:,12]; ch=A[:,15]; cl=A[:,16]
    BL=float(np.median(cl))
    w=np.gradient(np.unwrap(qy))/dt
    aw=np.abs(w)
    cd=np.angle(np.exp(1j*(ch-a0)))
    k=max(1,int(0.25/dt)); ker=np.ones(k)/k
    wl=np.convolve(w,ker,'same'); cdl=np.convolve(cd,ker,'same')
    R={}
    R['BL']=BL; R['dur']=len(t)*dt
    R['sp_p50']=float(np.percentile(sp,50)); R['sp_p90']=float(np.percentile(sp,90))
    for nm,a in (('p50',50),('p90',90),('p99',99)): R['w_'+nm]=float(np.percentile(aw,a))
    for th in (0.3,0.6,1.0): R['frac_%.1f'%th]=float((aw>th).mean())
    pz=(CAMZ-z)/CAMZ; yn=y/(pz*HH)
    R['below055']=float((yn<-0.55).mean()); R['yn_min']=float(yn.min())
    # chord follow-through regression
    m=np.abs(wl)>0.25
    if m.sum()>50:
        A1=np.vstack([wl[m],np.ones(m.sum())]).T
        sol,*_=np.linalg.lstsq(A1,cdl[m],rcond=None); pred=A1@sol
        R['cd_slope']=float(np.degrees(sol[0])); R['cd_R2']=float(1-((cdl[m]-pred)**2).sum()/((cdl[m]-cdl[m].mean())**2).sum())
        R['cd_trail_frac']=float((np.sign(cdl[m])==-np.sign(wl[m])).mean())
        R['cd_abs_p50']=float(np.degrees(np.percentile(np.abs(cdl[m]),50)))
        R['cd_abs_p90']=float(np.degrees(np.percentile(np.abs(cdl[m]),90)))
    # events
    evs=[]; i=0; n=len(aw)
    while i<n:
        if aw[i]>0.3:
            j=i
            while j<n and aw[j]>0.15: j+=1
            if (j-i)*dt>=0.10:
                seg=slice(i,j); pk=i+int(np.argmax(aw[seg]))
                evs.append(dict(t0=float(t[i]),dur=(j-i)*dt,peak=float(aw[pk]),net=float(abs(np.sum(w[seg])*dt)),
                  radius=float(sp[pk]/max(aw[pk],1e-6)/BL),cd_mean=float(np.degrees(np.mean(cd[seg]))),
                  trail=bool(np.sign(np.mean(cd[seg]))!=np.sign(np.sum(w[seg])))))
            i=j
        else: i+=1
    R['n_ev']=len(evs); R['evs']=evs
    if evs:
        for kk in ['dur','peak','net','radius']:
            v=np.array([e[kk] for e in evs]); R[kk+'_p50']=float(np.median(v)); R[kk+'_p90']=float(np.percentile(v,90))
        R['trail_frac']=float(np.mean([e['trail'] for e in evs]))
        R['cd_ev_p50']=float(np.median([abs(e['cd_mean']) for e in evs]))
    return R
tag=sys.argv[1]
out={}
for m in [0,1,2,4,3]:
    for fi,A in load('/tmp/%s_m%d.csv'%(tag,m)).items():
        out['m%df%d'%(m,fi)]=mets(A)
json.dump(out,open('/tmp/%s_mets.json'%tag,'w'),indent=1)
for k,v in out.items():
    print('%-6s sp %.2f/%.2f BL/s | |w| %.2f/%.2f/%.2f  >0.3 %.2f >1.0 %.2f | R %.2f BL | chord slope %+6.1f R2 %.2f trail %.2f |dev| %.1f/%.1f deg | below055 %.3f | ev %d trailfrac %.2f devEv %.1f'%(
      k,v['sp_p50']/v['BL'],v['sp_p90']/v['BL'],v['w_p50'],v['w_p90'],v['w_p99'],v['frac_0.3'],v['frac_1.0'],v.get('radius_p50',0),
      v.get('cd_slope',0),v.get('cd_R2',0),v.get('cd_trail_frac',0),v.get('cd_abs_p50',0),v.get('cd_abs_p90',0),v['below055'],v['n_ev'],v.get('trail_frac',0),v.get('cd_ev_p50',0)))
