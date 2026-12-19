# finer scan of one window for pent2, compare with hold zeros. usage: v_scan.py mat t0 t1
import sys, json, numpy as np
sys.path.insert(0,'/mnt/data/xdev-cache/f29verify/tag/experiments/F29_harmonic_holdout'); import harm
mat,t0,t1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
a=harm.coefs(mat,200000); Ns=20000
idx=np.nonzero(np.abs(a[1:Ns+1])>1e-9)[0]+1; ln=np.log(idx.astype(float)); an=a[idx]
idr=np.nonzero(np.abs(a[1:])>1e-9)[0]+1; lnr=np.log(idr.astype(float)); anr=a[idr]
def scan(step,sgs,frac):
    ts=np.arange(t0,t1,step); found=[]; ncand=0
    for sg in sgs:
        v=np.empty(len(ts))
        for i in range(0,len(ts),200):
            tt=ts[i:i+200][:,None]; v[i:i+200]=np.abs(np.sum(an*idx**(-sg)*np.exp(-1j*tt*ln),axis=1))
        thr=frac*np.median(v)
        for i in range(1,len(ts)-1):
            if v[i]<v[i-1] and v[i]<v[i+1] and v[i]<thr:
                ncand+=1; s=complex(sg,ts[i])
                for _ in range(40):
                    f,d=harm.Zd(anr,lnr,s)
                    if d==0:break
                    ds=f/d; s-=ds
                    if abs(ds)<1e-12:break
                f,_=harm.Zd(anr,lnr,s)
                if abs(f)<1e-6 and 1.5<s.real<2.6 and t0<=s.imag<t1 and all(abs(s-z)>1e-5 for z in found): found.append(s)
    return sorted(found,key=lambda z:z.imag),ncand
hold=[z for z in json.load(open(f'/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F29_harmonic_holdout/hold_{mat}.json'))['zeros'] if t0<=z[1]<t1]
print('hold zeros in window',len(hold))
for name,step,sgs,frac in [('baseline',0.04,np.arange(1.55,2.26,0.1),0.35),('fine',0.01,np.arange(1.50,2.31,0.05),0.35),('fine+thr1.0',0.01,np.arange(1.50,2.31,0.05),1.0)]:
    f,nc=scan(step,sgs,frac); new=[z for z in f if all(abs(z-complex(*h[:1],h[1]))>1e-4 for h in hold)]
    inwin=[z for z in f if 1.55<=z.real<=2.25]
    print(name,'cands',nc,'zeros',len(f),'with 1.55<=sigma<=2.25:',len(inwin),'not in hold list:',[(round(z.real,4),round(z.imag,4)) for z in new if 1.55<=z.real<=2.25])
