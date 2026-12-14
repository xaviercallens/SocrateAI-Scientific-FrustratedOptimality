"""it1: exact checks (Tier C by exact arithmetic in Q(sqrt2) / Q).
BCT(A,C): basis b1=(sqrtA,0,0), b2=(0,sqrtA,0), b3=(sqrtA/2,sqrtA/2,sqrtC/2); A=a^2, C=c^2.
Gram G(A,C) = [[A,0,A/2],[0,A,A/2],[A/2,A/2,A/2+C/4]], det = A^2 C/4.
Claims checked:
 (i)  U^T G(A,C)^{-1} U = G(2/A, 4/C) for a fixed U in GL3(Z)  (Bain-path duality), on a 6x6 rational grid
      (both sides times A^2*C are polynomials of degree <= 2 in A and <= 1 in C, so 6x6 points prove the identity).
 (ii) mcc = BCT(sqrt2, 2): det 1, G^{-1} ~ G exactly in Q(sqrt2); minimal norm (1+sqrt2)/2 with 8 vectors.
 (iii) BCC = BCT(2^{2/3},2^{2/3}), FCC = BCT(2^{1/3},2^{4/3}): det 1 and shells (in the cube-root field, done with
      the norm form N(i,j,k)=A(i^2+j^2)+C k^2 on Z^3 u (Z+1/2)^3, symbolic in t=2^{1/3}).
Run: python -I it01_exact.py
"""
from fractions import Fraction as F
from itertools import product

def G(A, C):
    return [[A, 0, A/2], [0, A, A/2], [A/2, A/2, A/2 + C/4]]

def det3(M):
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1]) - M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
            + M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))

def adj(M):
    c = [[0]*3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            r = [x for x in range(3) if x != i]; s = [x for x in range(3) if x != j]
            c[j][i] = (-1)**(i+j) * (M[r[0]][s[0]]*M[r[1]][s[1]] - M[r[0]][s[1]]*M[r[1]][s[0]])
    return c

def mul(X, Y): return [[sum(X[i][k]*Y[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def tr(X): return [[X[j][i] for j in range(3)] for i in range(3)]

# search U with small entries at one rational sample, then verify on the grid
A0, C0 = F(3), F(5)
Ginv = [[x/det3(G(A0, C0)) for x in row] for row in adj(G(A0, C0))]
target = G(2/A0, 4/C0)
cands = [[], [], []]
for u in product(range(-2, 3), repeat=3):
    q = sum(u[i]*Ginv[i][j]*u[j] for i in range(3) for j in range(3))
    for k in range(3):
        if q == target[k][k]: cands[k].append(u)
U = None
for u1 in cands[0]:
    for u2 in cands[1]:
        for u3 in cands[2]:
            Um = tr([list(u1), list(u2), list(u3)])
            if abs(det3(Um)) == 1 and mul(mul(tr(Um), Ginv), Um) == target:
                U = Um; break
        if U: break
    if U: break
print("U =", U, "det", det3(U))
ok = True
for A in [F(1), F(2), F(3), F(5, 2), F(7, 3), F(11, 5)]:
    for C in [F(1), F(3), F(4), F(9, 2), F(5, 7), F(13, 3)]:
        Gi = [[x/det3(G(A, C)) for x in row] for row in adj(G(A, C))]
        ok &= mul(mul(tr(U), Gi), U) == G(2/A, 4/C)
        ok &= det3(G(A, C)) == A*A*C/4
print("(i) Bain duality  BCT(A,C)^* ~ BCT(2/A,4/C), det = A^2 C/4 on 6x6 grid:", ok)
assert ok

# (ii) Q(sqrt2) arithmetic: elements (p,q) = p + q sqrt2
class Q2:
    def __init__(s, p, q=0): s.p, s.q = F(p), F(q)
    def __add__(s, o): o = o if isinstance(o, Q2) else Q2(o); return Q2(s.p+o.p, s.q+o.q)
    __radd__ = __add__
    def __neg__(s): return Q2(-s.p, -s.q)
    def __sub__(s, o): return s + (-(o if isinstance(o, Q2) else Q2(o)))
    def __rsub__(s, o): return (-s) + o
    def __mul__(s, o): o = o if isinstance(o, Q2) else Q2(o); return Q2(s.p*o.p + 2*s.q*o.q, s.p*o.q + s.q*o.p)
    __rmul__ = __mul__
    def __truediv__(s, o):
        o = o if isinstance(o, Q2) else Q2(o); n = o.p*o.p - 2*o.q*o.q
        return s * Q2(o.p/n, -o.q/n)
    def __eq__(s, o): o = o if isinstance(o, Q2) else Q2(o); return s.p == o.p and s.q == o.q
    def __repr__(s): return f"({s.p}+{s.q}r2)"
r2 = Q2(0, 1)
A, C = r2, Q2(2)
Gm = G(A, C)
d = det3(Gm)
Gi = [[x/d for x in row] for row in adj(Gm)]
print("(ii) mcc: det =", d, "; U^T G^-1 U == G :", mul(mul(tr(U), Gi), U) == Gm)
assert d == 1 and mul(mul(tr(U), Gi), U) == Gm
# conjugating isometry is the rotation by 45 degrees about the c axis (see RESULT.md); here only the Gram identity.
# shells of mcc: N = sqrt2 (i^2+j^2) + 2 k^2 on Z^3 u (Z+1/2)^3 ; float listing + exact value of the minimum
import math
sh = {}
for h in (0, 1):
    for i, j, k in product(range(-4, 5), repeat=3):
        x, y, z = i + h/2, j + h/2, k + h/2
        if (x, y, z) == (0, 0, 0): continue
        key = (F(x*x + y*y).limit_denominator(4), F(2*z*z).limit_denominator(4))  # norm = key0*sqrt2 + key1
        sh[key] = sh.get(key, 0) + 1
lst = sorted(((float(k[0])*math.sqrt(2) + float(k[1]), k, v) for k, v in sh.items()))[:5]
print("     first shells of mcc (norm, (coef sqrt2, rational), count):", lst)
assert lst[0][1] == (F(1, 2), F(1, 2)) and lst[0][2] == 8     # (1+sqrt2)/2, 8 vectors
# (iii) BCC: A=C=t^2, t=2^{1/3}: det = t^6/4 = 1. FCC: A=t, C=2t: det = t^2*2t/4 = t^3/2 = 1.
# shells: BCC norm = t^2 (i^2+j^2+k^2): min 3/4 t^2 (8 vectors); FCC norm = t (i^2+j^2+2k^2): min t (4 + 8 = 12 vectors)
def shells(wA, wC):
    s = {}
    for h in (0, 1):
        for i, j, k in product(range(-4, 5), repeat=3):
            x, y, z = F(2*i + h, 2), F(2*j + h, 2), F(2*k + h, 2)
            n = wA*(x*x + y*y) + wC*z*z
            if n: s[n] = s.get(n, 0) + 1
    return sorted(s.items())[:4]
print("(iii) BCC shells (units of 2^{2/3}):", shells(1, 1))
print("      FCC shells (units of 2^{1/3}):", shells(1, 2))
t = 2 ** (1/3)
print("      min norms: BCC", 0.75*t*t, " mcc", (1 + math.sqrt(2))/2, " FCC", t)
