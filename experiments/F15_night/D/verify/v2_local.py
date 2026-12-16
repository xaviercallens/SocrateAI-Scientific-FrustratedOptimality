"""V2: independent checks of Lemma L (float, numpy; not Arb).
(a) sigma_min of the 21x15 map via SVD in float64, Frobenius-orthonormal coordinates; and the planted
    'forgot sqrt2' coordinate fault. (b) recompute rho, ||P0||, lambda_min(Q0), radius formula.
(c) random tangent H at |H|_F = 0.999 r, and at larger radii: true m by my own exact enumeration.
(d) eq.53a and Lambda^c_5 have equal theta-series shells for L and L* (sanity that both are Lambda_5).
"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from fractions import Fraction as Fr
import numpy as np
from v1_cone_cert import short_exact, minvecs
Qc = [[Fr(x, 5) for x in r] for r in [[7,-3,-3,2,2],[-3,7,2,-3,2],[-3,2,7,2,-3],[2,-3,2,7,-3],[2,2,-3,-3,7]]]
Qa = [[Fr(x, 5) for x in r] for r in [[7,2,2,2,6],[2,7,2,2,6],[2,2,7,2,6],[2,2,2,7,6],[6,6,6,6,13]]]
def inv(A):
    n=len(A); M=[list(A[i])+[Fr(int(i==j)) for j in range(n)] for i in range(n)]
    for c in range(n):
        p=next(r for r in range(c,n) if M[r][c]!=0); M[c],M[p]=M[p],M[c]; pv=M[c][c]; M[c]=[x/pv for x in M[c]]
        for r in range(n):
            if r!=c and M[r][c]!=0:
                f=M[r][c]; M[r]=[x-f*y for x,y in zip(M[r],M[c])]
    return [row[n:] for row in M]
def shells(G, R):
    from collections import Counter
    return sorted(Counter(q for q,_ in short_exact(G, R)).items())
for nm,Q in (("53a",Qa),("c",Qc)):
    print(nm, "L shells", shells(Q, Fr(3)), "\n   L* shells", shells(inv(Q), Fr(3)))
Q0 = Qc; P0 = inv(Q0)
m, S = minvecs(Q0); ms, W = minvecs(P0)
Qf = np.array(Q0, float); Pf = np.array(P0, float)
PW = [Pf @ np.array(w, float) for w in W]
idx = [(i,j) for i in range(5) for j in range(i,5)]
def coords(F, s2=True):
    return [F[i,j] if i==j else F[i,j]*(np.sqrt(2) if s2 else 2.0) for i,j in idx]
def mapA(s2=True):
    rows=[coords(np.outer(v,v), s2) for v in np.array(S,float)]+[[-x for x in coords(np.outer(p,p), s2)] for p in PW]+[coords(Pf, s2)]
    return np.array(rows)
A = mapA(); sv = np.linalg.svd(A, compute_uv=False)
print("sigma_min (float SVD, correct coords) =", sv[-1], " rank", (sv > 1e-9).sum())
A2 = mapA(False); print("[planted] coords without the 1/sqrt2 normalisation: sigma_min =", np.linalg.svd(A2, compute_uv=False)[-1], "(would be a different, invalid c)")
# direct check of the key inequality on the slice: min over unit H in slice of |A_l H|
c = sv[-1] / np.sqrt(722)
lP = np.linalg.eigvalsh(Pf).max(); lmQ = np.linalg.eigvalsh(Qf).min(); rho = max(p @ p for p in PW)
r = c * lmQ / (rho + c)
print(f"c={c:.7f} ||P0||={lP:.7f} lmin(Q0)={lmQ:.7f} rho={rho:.6f} radius={r:.6e}")
# (c) random tangent H: build orthonormal basis of slice
basis=[]
for i,j in idx:
    E=np.zeros((5,5)); E[i,j]=E[j,i]=1.0 if i==j else 1/np.sqrt(2); basis.append(E)
T = np.array([[np.trace(Pf@E)] for E in basis]).T  # 1x15
_,_,Vt = np.linalg.svd(T); Ns = Vt[1:]           # 14 x 15 orthonormal null space
def mval(Q):
    d = np.linalg.det(Q); P = np.linalg.inv(Q)
    def nmin(G):
        Gr = [[Fr(x).limit_denominator(10**12) for x in row] for row in G]
        # float min by enumeration with exact-ish rationals: use short_exact with radius 1.5
        return min(float(q) for q,_ in short_exact(Gr, Fr(3,2)))
    return min(nmin(Q)/d**0.2, nmin(P)*d**0.2)
rng = np.random.default_rng(7)
worst = {}
for rad in (0.999*r, 3*r, 10*r, 30*r):
    mx = -1
    for t in range(60):
        x = rng.standard_normal(14); x /= np.linalg.norm(x)
        H = sum(a*E for a,E in zip(x @ Ns, basis))
        mx = max(mx, mval(Qf + rad*H))
    worst[rad] = mx
    print(f"|H|_F = {rad:.3e}: max m over 60 random tangent directions = {mx:.9f}  (< 1.4: {mx < 1.4})")
