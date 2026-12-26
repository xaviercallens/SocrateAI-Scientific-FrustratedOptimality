#!/usr/bin/env python3
"""N2 : borne de dominance sigma_dom(h) pour la famille E12 + c*Delta. python-flint (Arb)."""
import json, math, cmath, sys
from fractions import Fraction as Fr
from flint import arb, acb, ctx, fmpq
ctx.prec=160
N=3000
# tau(n) par q*prod(1-q^n)^24, entiers exacts
def tau_list(N):
    P=[0]*(N+1); P[0]=1
    for n in range(1,N+1):
        for _ in range(24):
            for k in range(N,n-1,-1): P[k]-=P[k-n]
    return [0]+P[:N]   # tau(n)=coeff q^(n-1)
import os,pickle
if os.path.exists('tau.pkl'): tau=pickle.load(open('tau.pkl','rb'))
else: tau=tau_list(N); pickle.dump(tau,open('tau.pkl','wb'))
assert tau[1:8]==[1,-24,252,-1472,4830,-6048,-16744]
sig11=[0]*(N+1)
for d in range(1,N+1):
    for m in range(d,N+1,d): sig11[m]+=d**11
assert all(abs(tau[n])<=sig11[n] for n in range(1,N+1))
A=arb(65520)/691
def Ldelta(s):           # s : arb ou acb, Re s > 7
    tot=acb(0)
    for n in range(1,N+1): tot+=tau[n]*(acb(n)**(-s))
    sr=acb(s).real
    tail=2*arb(N)**(7-sr)/(sr-7)
    return tot+acb(arb(0,float(tail.upper())),arb(0,float(tail.upper())))
def Zc(s,c): 
    s=acb(s); return A*s.zeta()*(s-11).zeta()+c*Ldelta(s)
def toarb(x): return arb(x.numerator)/x.denominator
def g(sig,c,a1):         # somme_{n>=2} a(n) n^-sig  -  a1   (décroissante en sig)
    return (Zc(toarb(sig),c).real-a1)-a1
def bracket(c,a1,lo,hi,it=40):
    assert g(lo,c,a1)>0 and g(hi,c,a1)<0, (float(g(lo,c,a1).mid()),float(g(hi,c,a1).mid()))
    for _ in range(it):
        mid=(lo+hi)/2; v=g(mid,c,a1)
        if v>0: lo=mid
        elif v<0: hi=mid
        else: break
    return float(lo),float(hi)
out={}
H=[2,3,4,5,6,7,8,9,10,12,13,14,16,18,22,25,30,46]
res={}
for h in H:
    c=arb(24*h)-A; res[h]=bracket(c,arb(24*h),Fr(1201,100),Fr(14))
out['sigma_dom']={str(h):res[h] for h in H}
# miroir c=+A : a(1)=2A
out['sigma_dom_miroir_c=+A']=bracket(A,2*A,Fr(1201,100),Fr(14))
# Leech : somme_{n>=3} a(n) n^-s = a(2) 2^-s  <=>  Z(sig) - 2*a(2)*2^-sig = 0, a(1)=0
def gL(sig):
    s=toarb(sig); return Zc(s,-A).real-2*196560*(arb(2)**(-s))
lo,hi=Fr(13),Fr(14); assert gL(lo)>0 and gL(hi)<0
for _ in range(40):
    m=(lo+hi)/2; v=gL(m)
    if v>0: lo=m
    elif v<0: hi=m
out['sigma_dom_Leech_temoin_positif']=[float(lo),float(hi)]
vals=[res[h][1] for h in H]
out['N2-a']={'intervalle':[12.30,12.55],'tenue':12.30<=out['sigma_dom_miroir_c=+A'][0] and out['sigma_dom_miroir_c=+A'][1]<=12.55}
out['N2-b']={'decroissante':all(res[H[i]][0]>res[H[i+1]][1] for i in range(len(H)-1)),'h46_dans_[12.03,12.15]':12.03<=res[46][0] and res[46][1]<=12.15}
out['N2-c']={'sigma_dom(2)<=12.95':res[2][1]<=12.95,'saut_Leech_moins_h2':out['sigma_dom_Leech_temoin_positif'][0]-res[2][1]}
# témoin négatif c=0 : |zeta(s)zeta(s-11)| >= zeta(2σ)zeta(2σ-22)/(zeta(σ)zeta(σ-11)) à σ=12.05
z=lambda x: acb(x).zeta().real
out['temoin_negatif_borne_inf_c=0_sigma_12.05']=str(z(arb('24.1'))*z(arb('2.1'))/(z(arb('12.05'))*z(arb('1.05'))))
json.dump(out,open('RESULT_N2.json','w'),indent=1); print(json.dumps(out,indent=1))
