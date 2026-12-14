"""Tier X: Nelder-Mead minimisation of F_S over reduced params (a,b,g12,g13,g23). Not certified."""
import math, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from explore_float import F, gram, MCC, A, B

def feasible(p):
    a,b,g12,g13,g23 = p
    if a<=0 or b<a or abs(2*g12)>a or abs(2*g13)>a or abs(2*g23)>b: return False
    c = gram(p)[2,2]
    return c>=b

def obj(p,S):
    if not feasible(p): return 1.0
    return F(gram(p),S)

def nm(f,x0,step=0.05,it=3000,tol=1e-13):
    n=len(x0); pts=[np.array(x0,float)]
    for i in range(n):
        y=np.array(x0,float); y[i]+=step; pts.append(y)
    vals=[f(p) for p in pts]
    for k in range(it):
        o=np.argsort(vals); pts=[pts[i] for i in o]; vals=[vals[i] for i in o]
        if vals[-1]-vals[0]<tol: break
        cen=np.mean(pts[:-1],axis=0); xr=cen+(cen-pts[-1]); fr=f(xr)
        if fr<vals[0]:
            xe=cen+2*(cen-pts[-1]); fe=f(xe)
            if fe<fr: pts[-1],vals[-1]=xe,fe
            else: pts[-1],vals[-1]=xr,fr
        elif fr<vals[-2]: pts[-1],vals[-1]=xr,fr
        else:
            xc=cen+0.5*(pts[-1]-cen); fc=f(xc)
            if fc<vals[-1]: pts[-1],vals[-1]=xc,fc
            else:
                for i in range(1,n+1):
                    pts[i]=pts[0]+0.5*(pts[i]-pts[0]); vals[i]=f(pts[i])
    return pts[0],vals[0]

S=[float(x) for x in sys.argv[1].split(',')]
p0=np.array([A,A,.5,.5,-B]); print('mcc reduced c =',gram(p0)[2,2],'F=',obj(p0,S))
rng=np.random.default_rng(1)
best=(None,9)
starts=[p0]+[p0+rng.normal(0,0.05,5) for _ in range(6)]+[np.array([rng.uniform(.8,1.25),0,0,0,0]) for _ in range(6)]
for s in starts:
    if s[1]==0:
        a=s[0]; s=np.array([a,rng.uniform(a,1.5),rng.uniform(0,a/2),rng.uniform(0,a/2),0.0])
        s[4]=rng.uniform(-s[1]/2,s[1]/2)
    if not feasible(s): continue
    x,v=nm(lambda p:obj(p,S),s)
    x,v=nm(lambda p:obj(p,S),x,step=0.005)
    print('%.8e'%v, np.round(x,6))
    if v<best[1]: best=(x,v)
print('BEST',best)
