import numpy as np,csv,sys,json
CAMZ=3.2; HH=1.1647
def load(path):
    d={}
    for r in csv.reader(open(path)): d[(float(r[0]),int(r[1]))]=[float(x) for x in r[3:]]
    ts=sorted(set(k[0] for k in d)); return {fi:np.array([[t]+d[(t,fi)] for t in ts if (t,fi) in d]) for fi in sorted(set(k[1] for k in d))}
def flips(A,thr=np.deg2rad(20)):
    t=A[:,0]; dt=float(np.median(np.diff(t))); qy=A[:,8]; sp=A[:,6]; z=A[:,3]; cl=A[:,16]
    y=np.unwrap(qy); d=np.diff(y)
    idx=np.nonzero(np.abs(d)>thr)[0]
    return t,dt,y,d,idx,sp,cl,z
tag=sys.argv[1]; out={}
for m in [0,1,2,4,3]:
    for fi,A in load('/tmp/%s_m%d.csv'%(tag,m)).items():
        t,dt,y,d,idx,sp,cl,z=flips(A)
        BL=float(np.median(cl)); pz=(CAMZ-A[:,2])/CAMZ; yn=A[:,2]/(pz*HH)
        out['m%df%d'%(m,fi)]=dict(n=int(len(idx)),per_min=float(len(idx)/(len(t)*dt/60)),times=[float(t[i]) for i in idx],
                                  sizes=[float(np.degrees(d[i])) for i in idx], below055=float((yn<-0.55).mean()),
                                  yn_min=float(yn.min()), BL=BL, sp_p50=float(np.percentile(sp,50)))
        print('%s m%df%d  flips %2d (%.1f/min)  sizes %s  below055 %.3f'%(tag,m,fi,len(idx),out['m%df%d'%(m,fi)]['per_min'],
              ','.join('%.0f'%np.degrees(d[i]) for i in idx[:8]),out['m%df%d'%(m,fi)]['below055']))
json.dump(out,open('/tmp/flips_%s.json'%tag,'w'),indent=1)
# profile through the first flip of m0f1
A=load('/tmp/%s_m0.csv'%tag)[1]
t,dt,y,d,idx,sp,cl,z=flips(A)
if len(idx):
    i=int(idx[0]); print('\nfirst flip m0f1 at t=%.3f  jump %.0f deg'%(t[i],np.degrees(d[i])))
    lo,hi=max(0,i-24),min(len(t),i+30)
    print(' t      w(rad/s)  speed')
    for k in range(lo,hi,3):
        print('%7.3f  %+7.2f  %.3f'%(t[k],d[k]/dt,sp[k]))
