#!/usr/bin/env python3
"""N1 : masse du genre et moyenne pondérée du nombre de racines, en rationnels exacts."""
from fractions import Fraction as F
from math import factorial as f
import json,sys
def bern(n):
    B=[F(0)]*(n+1); B[0]=F(1)
    from math import comb
    for m in range(1,n+1):
        B[m]=-sum(comb(m+1,k)*B[k] for k in range(m))/(m+1)
    return B
B=bern(24)
mass=abs(B[12])/24
for j in range(1,12): mass*=abs(B[2*j])/(4*j)
W={'A':lambda n:f(n+1),'D':lambda n:2**(n-1)*f(n),'E':lambda n:{6:51840,7:2903040,8:696729600}[n]}
H={'A':lambda n:n+1,'D':lambda n:2*n-2,'E':lambda n:{6:12,7:18,8:30}[n]}
# (composantes, |G1|, |G2|) — DE MÉMOIRE (Conway–Sloane, table 16.1), à confronter à la source
T=[([('D',24,1)],1,1),([('D',16,1),('E',8,1)],1,1),([('E',8,3)],1,6),([('A',24,1)],2,1),
   ([('D',12,2)],1,2),([('A',17,1),('E',7,1)],2,1),([('D',10,1),('E',7,2)],1,2),([('A',15,1),('D',9,1)],2,1),
   ([('D',8,3)],1,6),([('A',12,2)],2,2),([('A',11,1),('D',7,1),('E',6,1)],2,1),([('E',6,4)],2,24),
   ([('A',9,2),('D',6,1)],2,2),([('D',6,4)],1,24),([('A',8,3)],2,6),([('A',7,2),('D',5,2)],2,(4 if '--a1' in sys.argv else 2)),
   ([('A',6,4)],2,12),([('A',5,4),('D',4,1)],2,24),([('D',4,6)],3,720),([('A',4,6)],2,120),
   ([('A',3,8)],2,1344),([('A',2,12)],2,95040),([('A',1,24)],1,244823040)]
rows=[]
for comp,g1,g2 in T:
    assert sum(n*k for _,n,k in comp)==24
    hs={H[t](n) for t,n,k in comp}; assert len(hs)==1, comp
    h=hs.pop(); w=1
    for t,n,k in comp: w*=W[t](n)**k
    roots=sum(k*n*H[t](n) for t,n,k in comp); assert roots==24*h
    rows.append((''.join(f"{t}{n}^{k} " for t,n,k in comp).strip(),h,w*g1*g2))
rows.append(('Leech',0,8315553613086720000))
def check(rows):
    S=sum(F(1,a) for _,_,a in rows); R=sum(F(24*h,a) for _,h,a in rows)
    return S==mass, R==F(65520,691)*S, S, R
i,ii,S,R=check(rows)
mut=list(rows); mut[5]=(mut[5][0],mut[5][1],2*mut[5][2]); mi,mii,_,_=check(mut)
out={'masse_Bernoulli':str(mass),'somme_1_sur_Aut':str(S),'(i)_tient':i,'(ii)_tient':ii,
     'moyenne_ponderee_racines':str(R/S),'65520/691':str(F(65520,691)),
     'mutant_(i)_echoue':not mi,'mutant_(ii)_echoue':not mii,'nb_reseaux':len(rows),
     'h_distincts':sorted({h for _,h,_ in rows}),
     'somme_c_sur_Aut':str(sum((F(24*h)-F(65520,691))/a for _,h,a in rows)),
     'table':[{'reseau':n,'h':h,'Aut':a} for n,h,a in rows]}
json.dump(out,open('RESULT_N1_a1.json' if '--a1' in sys.argv else 'RESULT_N1.json','w'),indent=1)
print({k:v for k,v in out.items() if k!='table'})
