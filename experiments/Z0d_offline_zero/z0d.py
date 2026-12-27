#!/usr/bin/env python3
"""Z0-d : zéros hors droite de Z_{x²+5y²} dans la bande critique. python-flint."""
import math, cmath, json
from flint import acb, arb, ctx, dirichlet_char
def find(q,f):
    for n in range(1,q):
        if math.gcd(n,q)==1:
            ch=dirichlet_char(q,n)
            if all(abs(complex(ch(k))-f(k))<1e-12 for k in range(1,2*q)): return ch
c20=lambda d: 0 if math.gcd(d,20)>1 else (1 if d%20 in (1,3,7,9) else -1)
c4=lambda d: 0 if d%2==0 else (1 if d%4==1 else -1)
c5=lambda d: 0 if d%5==0 else (1 if d%5 in (1,4) else -1)
a,b,c=find(20,c20),find(4,c4),find(5,c5)
ZQ1=lambda s: s.zeta()*a.l(s)+b.l(s)*c.l(s)
ZK2=lambda s: 2*s.zeta()*a.l(s)
def C(F,z): return complex(F(acb(z.real,z.imag)))
def newton(F,z):
    for _ in range(80):
        f=C(F,z); h=1e-6; fp=(C(F,z+h)-C(F,z-h))/(2*h)
        if fp==0: break
        dz=f/fp
        if abs(dz)>0.2: dz*=0.2/abs(dz)
        z-=dz
        if abs(dz)<1e-13: break
    return z,abs(C(F,z))
def scan(F,sigs,tmax,step=0.05):
    ctx.prec=64; roots=[]
    n=int(tmax/step)
    for sg in sigs:
        prev2=prev1=None
        for k in range(1,n+1):
            v=abs(C(F,complex(sg,k*step)))
            if prev2 is not None and prev1<prev2 and prev1<v and prev1<0.5:   # minimum local en t
                z,res=newton(F,complex(sg,(k-1)*step))
                if res<1e-10 and 0<z.imag<=tmax and all(abs(z-r)>1e-6 for r in roots): roots.append(z)
            prev2,prev1=prev1,v
    return sorted(roots,key=lambda z:z.imag)
def winding(F,z0,h,nseg=200):
    ctx.prec=128; rad=h/nseg; corners=[(-1,-1),(1,-1),(1,1),(-1,1)]; mids=[]; worst=0.0
    for k in range(4):
        (x0,y0),(x1,y1)=corners[k],corners[(k+1)%4]
        for i in range(nseg):
            u=(i+0.5)/nseg
            cx=z0.real+h*(x0+(x1-x0)*u); cy=z0.imag+h*(y0+(y1-y0)*u)
            w=F(acb(arb(cx,rad*1.0000001),arb(cy,rad*1.0000001)))
            if (not w.is_finite()) or w.contains(acb(0)): return None,'0 dans une boule du bord'
            m=complex(w.mid()); r=float(w.real.rad())+float(w.imag.rad())
            if r>=0.5*abs(m): return None,'boule trop large'
            worst=max(worst,r/abs(m)); mids.append(m)
    tot=sum(cmath.phase(q/p) for p,q in zip(mids,mids[1:]+mids[:1]))
    return tot/(2*math.pi),worst
out={}
# contrôles
z0=complex(0.5,14.134725141734693)
out['temoin_positif_enroulement']=winding(ZK2,z0,0.005)
out['temoin_negatif_enroulement']=winding(ZK2,complex(z0.real+0.02,z0.imag),0.005)
nv=scan(ZK2,[0.5],30)
out['non_vacuite_zeros_somme_sigma_0.5_t<=30']=[[z.real,z.imag] for z in nv]
# balayage principal
sigs=[0.55+0.025*i for i in range(19)]
roots=scan(ZQ1,sigs,200)
allr=[[z.real,z.imag] for z in roots]
off=[z for z in roots if abs(z.real-0.5)>=0.03 and 0.53<=z.real<=1.0]
out['zeros_trouves_total']=len(roots); out['zeros_sur_la_droite_(|Re-1/2|<1e-6)']=sum(abs(z.real-0.5)<1e-6 for z in roots)
out['candidats_hors_droite']=[[z.real,z.imag] for z in off]
cert=[]
for z in off:
    w,info=winding(ZQ1,z,0.005); w0,_=winding(ZQ1,complex(z.real+0.02,z.imag),0.005)
    ctx.prec=64; partner=abs(C(ZQ1,complex(1-z.real,z.imag)))
    cert.append({'centre':[z.real,z.imag],'enroulement':w,'largeur_rel_max':info,'carre_decale':w0,'|Z(1-conj rho)|':partner})
out['certificats']=cert; out['tous_les_zeros']=allr
json.dump(out,open('RESULT_Z0d.json','w'),indent=1)
print(json.dumps({k:v for k,v in out.items() if k!='tous_les_zeros'},indent=1))
