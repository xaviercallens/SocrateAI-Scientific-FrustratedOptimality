"""1D periodic crystal P = qZ ∪ (qZ+r). Average pair-sum zeta Z(s)=sum_n c(n) n^{-s} (c periodic mod q).
Decide whether Z = P(s) L(s,psi) for a single primitive psi (=> no zeros in Re s>1 beyond those of P),
else Saias–Weingartner 2009 gives infinitely many zeros in 1<Re s<1+eta."""
from math import gcd
from fractions import Fraction
import cmath, itertools
def coeffs(q,r):
    # count of points at distance n from a site, averaged over the 2 sites (n>=1), periodic in n mod q
    c=[0]*q
    for n in range(q):
        # from site 0: points qk (dist multiple of q), qk+r ; from site r: points qk, qk+r -> differences qk-r, qk
        cnt=0
        for site,others in ((0,(0,r)),(r,(0,r))):
            for o in others:
                for sgn in (1,-1):  # distance n>0: x - site = ±n
                    if (site+sgn*n - o) % q == 0: cnt+=1
        c[n]=Fraction(cnt,2)
    return c
def units(m): return [a for a in range(1,m+1) if gcd(a,m)==1] if m>1 else [1]
def char_support_dim(g,m):
    U=units(m)
    import numpy as np
    M=np.array([[float(g[(a*x)%m if m>1 else 0]) for x in U] for a in U])
    return int(np.linalg.matrix_rank(M,tol=1e-9))
res={}
for q in range(2,31):
    for r in range(1,q//2+1):
        if gcd(q,r)!=1: continue   # else it's a scaled smaller case
        c=coeffs(q,r)
        g=[c[x % q] for x in range(q)]
        k=char_support_dim(g,q)
        res[(q,r)]=k
        tag="single character on units (P*L candidate)" if k==1 else f"{k} characters -> zeros in Re s>1 (Saias-Weingartner)"
        if q<=12 or k==1: print(f"q={q:2d} r={r:2d} c(n mod q)={[str(x) for x in c]}  -> {tag}")
print("cases with single character among q<=30:",[k for k,v in res.items() if v==1])
