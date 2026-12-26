#!/usr/bin/env python3
"""Z0-c : témoin exact en nombre de classes 2 (D = -20). Python + python-flint."""
import json, sys, math
from flint import acb, arb, ctx, dirichlet_char
ctx.prec = 128
N = 10**4
def rep(a,b,c,N):
    R=[0]*(N+1); B=int(math.isqrt(4*N))+3
    for x in range(-B,B+1):
        for y in range(-B,B+1):
            v=a*x*x+b*x*y+c*y*y
            if 0<v<=N: R[v]+=1
    return R
def kron(D):
    # caractère de Kronecker (D/.) pour D discriminant fondamental, par les tables explicites
    if D==-20: return lambda d: 0 if math.gcd(d,20)>1 else (1 if d%20 in (1,3,7,9) else -1)
    if D==-4:  return lambda d: 0 if d%2==0 else (1 if d%4==1 else -1)
    if D==5:   return lambda d: 0 if d%5==0 else (1 if d%5 in (1,4) else -1)
c20,c4,c5=kron(-20),kron(-4),kron(5)
R1=rep(1,0,5,N); R2=rep(2,2,3,N); Rm=rep(2,0,3,N)
divs=[[] for _ in range(N+1)]
for d in range(1,N+1):
    for m in range(d,N+1,d): divs[m].append(d)
A=[0]+[sum(c20(d) for d in divs[n]) for n in range(1,N+1)]          # coeff. de zeta_K
G=[0]+[sum(c4(d)*c5(n//d) for d in divs[n]) for n in range(1,N+1)]   # coeff. de L(chi-4)L(chi5)
out={}
out['c1_identity']=all(R1[n]+R2[n]==2*A[n] for n in range(1,N+1))
out['c1_mutant_fails']=not all(R1[n]+Rm[n]==2*A[n] for n in range(1,N+1))
out['genus_split_Q1']=all(R1[n]==A[n]+G[n] for n in range(1,N+1))   # valide l'évaluateur
out['genus_split_Q2']=all(R2[n]==A[n]-G[n] for n in range(1,N+1))
# caractères flint : retrouver les indices par comparaison des valeurs
def find(q,f):
    for n in range(1,q):
        if math.gcd(n,q)==1:
            ch=dirichlet_char(q,n)
            if all(abs(complex(ch(k))-f(k))<1e-12 for k in range(1,2*q)): return ch
ch20,ch4,ch5=find(20,c20),find(4,c4),find(5,c5)
def ZQ1(s): return s.zeta()*ch20.l(s)+ch4.l(s)*ch5.l(s)
def ZK2(s): return 2*s.zeta()*ch20.l(s)
# contrôle de l'évaluateur contre la série directe à sigma=3
s0=acb(3,7); direct=sum(R1[n]*complex(n)**(-complex(3,7)) for n in range(1,N+1))
out['evaluator_vs_series_abs_diff']=abs(complex(ZQ1(s0))-direct)
# étage X : balayage
import cmath
cands=[]
ctx.prec=64
best=None
sig=[1.0+0.02*i for i in range(1,31)]
t=0.05
prev={}
grid=[]
while t<=200:
    for sg in sig:
        v=abs(complex(ZQ1(acb(sg,t))))
        grid.append((v,sg,t))
    t+=0.05
grid.sort(); seen=[]
for v,sg,tt in grid[:400]:
    if all(abs(tt-u[1])>0.3 or abs(sg-u[0])>0.1 for u in seen): seen.append((sg,tt,v))
    if len(seen)>=12: break
# Newton en complexes ordinaires
def newton(z):
    for _ in range(60):
        f=complex(ZQ1(acb(z.real,z.imag))); h=1e-6
        fp=(complex(ZQ1(acb(z.real+h,z.imag)))-complex(ZQ1(acb(z.real-h,z.imag))))/(2*h)
        if fp==0: break
        dz=f/fp; z-=dz
        if abs(dz)<1e-13: break
    return z,abs(complex(ZQ1(acb(z.real,z.imag))))
roots=[]
for sg,tt,v in seen:
    z,res=newton(complex(sg,tt))
    if res<1e-9 and z.real>1 and 0<z.imag<=200 and all(abs(z-r)>1e-6 for r in roots): roots.append(z)
roots.sort(key=lambda z:-z.real)
out['X_candidates']=[[z.real,z.imag] for z in roots]
# étage B : principe de l'argument sur un carré de demi-côté h
ctx.prec=128
def winding(F,z0,h,nseg=200):
    pts=[]; rad=h/nseg
    corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
    tot=arb(0); worst=0.0; prevmid=None
    segs=[]
    for k in range(4):
        (x0,y0),(x1,y1)=corners[k],corners[(k+1)%4]
        for i in range(nseg):
            u=(i+0.5)/nseg
            cx=z0.real+h*(x0+(x1-x0)*u); cy=z0.imag+h*(y0+(y1-y0)*u)
            s=acb(arb(cx,rad*1.0000001),arb(cy,rad*1.0000001))   # boule couvrant le segment
            w=F(s)
            if w.contains(acb(0)) or not w.is_finite(): return None,'zero dans une boule'
            # largeur angulaire : rayon/|centre|
            m=complex(w.mid()); r=float(w.real.rad())+float(w.imag.rad())
            if r>=0.5*abs(m): return None,'boule trop large (%.2g)'%(r/abs(m))
            worst=max(worst,r/abs(m)); segs.append(m)
    tot=0.0
    for a,b in zip(segs,segs[1:]+segs[:1]): tot+=cmath.phase(b/a)
    return tot/(2*math.pi),worst
cert=[]
for z in roots[:3]:
    w,info=winding(ZQ1,z,0.005)
    w0,info0=winding(ZQ1,complex(z.real+0.02,z.imag),0.005)   # carré voisin : doit donner 0
    cert.append({'centre':[z.real,z.imag],'demi_cote':0.005,'enroulement':w,'largeur_relative_max':info,'temoin_carre_decale':w0})
out['B_certificats']=cert
# Z0-c3 : borne inférieure du produit eulérien à sigma=1.05 : |zeta_K(s)| >= zeta_K(2σ)/zeta_K(σ)
def zK(x): 
    s=acb(x); return (s.zeta()*ch20.l(s)).real
def zQi(x):
    s=acb(x); return (s.zeta()*ch4.l(s)).real
lb=zK(arb('2.1'))/zK(arb('1.05')); lbi=zQi(arb('2.1'))/zQi(arb('1.05'))
out['c3_lower_bound_zetaK_sigma_1.05']=str(lb); out['c3_lower_bound_gauss_sigma_1.05']=str(lbi)
out['c3_positive']=bool(lb>0) and bool(lbi>0)
# plus petit |somme| observé sur la grille (information, étage X)
ctx.prec=64
mn=min(abs(complex(ZK2(acb(1.05,0.05*k)))) for k in range(1,4001))
out['c3_min_abs_sum_on_line_1.05_X']=mn
json.dump(out,open('RESULT_Z0c.json','w'),indent=1); print(json.dumps(out,indent=1))
