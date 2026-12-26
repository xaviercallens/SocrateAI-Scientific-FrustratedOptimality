#!/usr/bin/env python3
"""N2, non-vacuité : un zéro certifié de Z_c pour h = 2 (24 A1), Re s > 12."""
import json, math, cmath, pickle, numpy as np
from flint import arb, acb, ctx
tau=pickle.load(open('tau.pkl','rb')); A=65520/691; h=2; c=24*h-A
NX=600; n=np.arange(1,NX+1,dtype=float); tn=np.array(tau[1:NX+1],dtype=float); ln=np.log(n)
def Lx(s): return np.sum(tn*np.exp(-s*ln))
ctx.prec=64
def Zx(z):
    s=acb(z.real,z.imag); return A*complex(s.zeta()*(s-11).zeta())+c*Lx(z)
def newton(z):
    for _ in range(80):
        f=Zx(z); hh=1e-6; fp=(Zx(z+hh)-Zx(z-hh))/(2*hh)
        if fp==0: break
        dz=f/fp
        if abs(dz)>0.2: dz*=0.2/abs(dz)
        z-=dz
        if abs(dz)<1e-12: break
    return z,abs(Zx(z))
roots=[]
for sg in [12.02+0.04*i for i in range(30)]:
    p2=p1=None
    for k in range(1,4001):
        t=0.05*k; v=abs(Zx(complex(sg,t)))
        if p2 is not None and p1<p2 and p1<v:
            z,res=newton(complex(sg,t-0.05))
            if res<1e-7 and z.real>12.0 and 0<z.imag<=200 and all(abs(z-r)>1e-5 for r in roots): roots.append(z)
        p2,p1=p1,v
roots.sort(key=lambda z:-z.real)
# étage B
N=3000; Aa=arb(65520)/691; ca=arb(24*h)-Aa
def ZB(s):
    tot=acb(0)
    for m in range(1,N+1): tot+=tau[m]*(acb(m)**(-s))
    sr=s.real; tail=2*arb(N)**(7-sr)/(sr-7); T=float(tail.upper())
    return Aa*s.zeta()*(s-11).zeta()+ca*(tot+acb(arb(0,T),arb(0,T)))
def winding(z0,hs,nseg=60):
    ctx.prec=128; rad=hs/nseg; cs=[(-1,-1),(1,-1),(1,1),(-1,1)]; mids=[]; worst=0
    for k in range(4):
        (x0,y0),(x1,y1)=cs[k],cs[(k+1)%4]
        for i in range(nseg):
            u=(i+0.5)/nseg; cx=z0.real+hs*(x0+(x1-x0)*u); cy=z0.imag+hs*(y0+(y1-y0)*u)
            w=ZB(acb(arb(cx,rad*1.0000001),arb(cy,rad*1.0000001)))
            if (not w.is_finite()) or w.contains(acb(0)): return None,'0 dans une boule'
            m=complex(w.mid()); r=float(w.real.rad())+float(w.imag.rad())
            if r>=0.5*abs(m): return None,'boule trop large'
            worst=max(worst,r/abs(m)); mids.append(m)
    return sum(cmath.phase(q/p) for p,q in zip(mids,mids[1:]+mids[:1]))/(2*math.pi),worst
out={'h':2,'fenetre':'12.02<=sigma<=13.18, 0<t<=200','candidats_X':[[z.real,z.imag] for z in roots]}
cert=[]
for z in roots[:3]:
    w,i1=winding(z,0.002); w0,_=winding(complex(z.real+0.008,z.imag),0.002)
    cert.append({'centre':[z.real,z.imag],'demi_cote':0.002,'enroulement':w,'info':i1,'carre_decale':w0})
out['certificats']=cert
json.dump(out,open('RESULT_N2_nonvac.json','w'),indent=1); print(json.dumps(out,indent=1)[:2500])
