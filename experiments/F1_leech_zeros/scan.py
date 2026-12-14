import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
import time, json
from mpmath import mp, mpc, mpf, fabs, findroot
import leech_zeta as L
mp.dps = 30
t0=time.time(); L.Z(mpc(13,10)); print("one eval s:", round(time.time()-t0,3), flush=True)
sig = [mpf(12.1)+mpf(0.2)*i for i in range(21)]      # 12.1 .. 16.1
ts  = [mpf(0.25)*j for j in range(1, 241)]           # 0.25 .. 60
grid = [[fabs(L.Z(mpc(s,t))) for t in ts] for s in sig]
print("scan done", round(time.time()-t0,1), "s", flush=True)
cands=[]
for i in range(1,len(sig)-1):
    for j in range(1,len(ts)-1):
        v=grid[i][j]
        if all(v<=grid[i+di][j+dj] for di in(-1,0,1) for dj in(-1,0,1) if (di,dj)!=(0,0)):
            cands.append((sig[i],ts[j],v))
print("local minima:",len(cands), flush=True)
mp.dps=50
roots=[]
for s,t,v in cands:
    try:
        r=findroot(L.Z, mpc(s,t), tol=mpf(10)**-35, maxsteps=60)
    except Exception as e:
        continue
    if r.real>12 and all(fabs(r-q)>1e-8 for q in roots):
        roots.append(r)
roots.sort(key=lambda z: z.imag)
for r in roots:
    print("zero: s = %s   |Z(s)| = %s" % (mp.nstr(r,25), mp.nstr(fabs(L.Z(r)),3)), flush=True)
json.dump([[str(r.real),str(r.imag)] for r in roots], open("zeros_re_gt_12.json","w"), indent=1)
print("total time", round(time.time()-t0,1))
