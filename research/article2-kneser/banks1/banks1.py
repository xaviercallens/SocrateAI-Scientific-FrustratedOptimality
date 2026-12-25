from fractions import Fraction as Fr
from math import log, factorial
import json
J=201; K=J//2+6
g2,g3=Fr(4),Fr(0)
c={2:g2/20,3:g3/28}
for k in range(4,K+1): c[k]=Fr(3,(2*k+1)*(k-3))*sum(c[m]*c[k-m] for m in range(2,k-1))
N=J+4
# z^2 P = 1 + sum c_k z^{2k} ;  z^3 P' = -2 + sum (2k-2) c_k z^{2k}
A=[Fr(0)]*(N+1); B=[Fr(0)]*(N+1); A[0]=Fr(1); B[0]=Fr(-2)
for k in range(2,K+1):
    if 2*k<=N: A[2*k]=c[k]; B[2*k]=(2*k-2)*c[k]
# u = -2 z A/B
Q=[Fr(0)]*(N+1)
for n in range(N+1):
    Q[n]=(A[n]-sum(B[i]*Q[n-i] for i in range(1,n+1)))/B[0]
a={j:-2*Q[j-1] for j in range(1,J+1)}
def v(x,p):
    if x==0: return None
    n,d=x.numerator,x.denominator; e=0
    while n%p==0: n//=p; e+=1
    while d%p==0: d//=p; e-=1
    return e
nz=[j for j in a if a[j]!=0]
res={"a1":str(a[1]),"non_nuls":len(nz),"hors_1mod4":[j for j in nz if j%4!=1][:5]}
inert=[7,11,19,23,31]; split=[5,13,17]
res["P1_violations"]={p:[j for j in nz if v(a[j],p) < -Fr(j-1,p*p-1)] for p in inert}
res["P2_viol_borne_inerte"]={p:len([j for j in nz if v(a[j],p) < -Fr(j-1,p*p-1)]) for p in split}
res["P2_viol_hauteur_un"]={p:[j for j in nz if v(a[j],p) < -Fr(j-1,p-1)] for p in split}
res["min_marge_inerte"]={p:str(min(v(a[j],p)+Fr(j-1,p*p-1) for j in nz)) for p in inert}
pr=[p for p in range(5,J+1) if all(p%q for q in range(2,int(p**.5)+1))]
def S(j):
    al=a[j]*factorial(j); num=sum(v(al,p)*log(p) for p in pr if p%4==3)
    den=log(abs(al.numerator))-log(al.denominator); return num/den, sum(v(al,p)*log(p) for p in pr if p%4==1)/den
res["S"]={j:[round(x,4) for x in S(j)] for j in nz if j in (41,81,121,161,201)}
print(json.dumps(res,indent=1)); json.dump(res,open("RESULT_BANKS1.json","w"),indent=1)
