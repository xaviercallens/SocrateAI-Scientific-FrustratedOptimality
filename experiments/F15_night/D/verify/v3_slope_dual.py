"""V3: (a) true first-order slope at Lambda^c_5: c_true = -max_{H in slice, |H|_F<=1} min_k l_k(H) (SLSQP, [X]),
to compare with the certified c = 0.00794. (b) exact dual minima of my perfect-form Grams (Lemma B input)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np
from fractions import Fraction as Fr
from scipy.optimize import minimize
from v1_cone_cert import minvecs, forms5
def inv(A):
    n=len(A); M=[list(A[i])+[Fr(int(i==j)) for j in range(n)] for i in range(n)]
    for c in range(n):
        p=next(r for r in range(c,n) if M[r][c]!=0); M[c],M[p]=M[p],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for r in range(n):
            if r!=c and M[r][c]!=0:
                f=M[r][c]; M[r]=[x-f*y for x,y in zip(M[r],M[c])]
    return [row[n:] for row in M]
def det(A): return Fr(round(np.linalg.det(np.array(A,float))*10**6),10**6)
for name,G in forms5().items():
    m,S=minvecs(G); ms,Ss=minvecs(inv(G)); D=np.linalg.det(np.array(G,float))
    print(f"{name}: N={m} N*={ms} det={D:.6f}  normalised N={float(m)/D**0.2:.6f} N*={float(ms)*D**0.2:.6f} pairs {len(S)}/{len(Ss)}")
Q0=[[Fr(x,5) for x in r] for r in [[7,-3,-3,2,2],[-3,7,2,-3,2],[-3,2,7,2,-3],[2,-3,2,7,-3],[2,2,-3,-3,7]]]
P0=inv(Q0); _,S=minvecs(Q0); _,W=minvecs(P0)
Pf=np.array(P0,float); F=[np.outer(v,v) for v in np.array(S,float)]+[-np.outer(Pf@w,Pf@w) for w in np.array(W,float)]
iu=np.triu_indices(5)
def H_of(x):
    H=np.zeros((5,5)); H[iu]=x; return H+H.T-np.diag(np.diag(H))
best=-1
rng=np.random.default_rng(3)
for s in range(60):
    x0=np.r_[rng.standard_normal(15)*0.3,-1.0]
    cons=[{'type':'ineq','fun':(lambda z,Fk=Fk: np.sum(Fk*H_of(z[:15]))-z[15])} for Fk in F]
    cons+=[{'type':'eq','fun':lambda z: np.sum(Pf*H_of(z[:15]))},{'type':'eq','fun':lambda z: 1-np.sum(H_of(z[:15])**2)}]
    r=minimize(lambda z:-z[15],x0,constraints=cons,method='SLSQP',options={'maxiter':500,'ftol':1e-12})
    if r.success: best=max(best,r.x[15])
print(f"max over unit tangent H of min_k l_k(H) = {best:.6f}  => true slope c_true ~ {-best:.6f} (certified c = 0.0079402)")
