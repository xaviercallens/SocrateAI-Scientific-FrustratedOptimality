r"""it07 [B]: explicit neighbourhood of Bavard's Lambda_5 where m(L) = min(N(L), N(L*)) < 7/5 (except at Lambda_5).

Setting (scale-free). Q0 = Gram of Lambda_5 (Bavard eq. 53), det Q0 = 1, P0 = Q0^{-1}. For H in Sym(5) with
tr(P0 H) = 0 (tangent slice; every form near the ray R+ Q0 is a positive multiple of exactly one Q0 + H) put
Q = Q0 + H and m(Q) = min( N(Q)/det(Q)^(1/5), N(Q^{-1}) det(Q)^(1/5) ) (scale invariant).
Active functionals (first order): l_v(H) = v^T H v (v in S(Q0), 10 pairs), l_w(H) = -(P0 w)^T H (P0 w)
(w in S(P0), 10 pairs). Exact facts checked here:
 (E1) sum_v v v^T = sum_w (P0 w)(P0 w)^T, so sum_k l_k(H) = 0 for every H;
 (E2) the 21 functionals l_k, tr(P0 .) have rank 15 on Sym(5).
Hand lemma (RESULT.md, Lemma L): let s = sigma_min of the map A: H -> (l_k(H))_k, tr(P0 H)) on Sym(5) with the
Frobenius norm (Arb). If tr(P0 H) = 0 and |H|_F = h > 0, then min_k l_k(H) <= -c h with c = s / sqrt(722) (|x|_2^2 <= |x|_1 |x|_inf <= 38 eps * 19 eps).
Remainders, for h <= h1 := lambda_min(Q0)/2:
  det: log det(Q0 + H) <= 0 (concavity) and >= -||P0||^2 h^2 (log(1+x) >= x - x^2 for |x| <= 1/2,
       |x| <= ||P0|| h <= 1/2 needs h <= 1/(2||P0||));
  dual: w^T (Q0+H)^{-1} w <= w^T P0 w - (P0w)^T H (P0w) + |P0 w|^2 h^2 / (lambda_min(Q0) - h).
Hence m(Q) <= max( (7/5 - c h) exp(||P0||^2 h^2 / 5),  7/5 - c h + rho h^2 / (lambda_min(Q0) - h) ), rho = max |P0 w|^2,
and m(Q) < 7/5 for 0 < h < r, r computed below in Arb.
"""
from fractions import Fraction as Fr
from itertools import product
import flint
from flint import arb, arb_mat, fmpq_mat, fmpq

flint.ctx.prec = 200

import sys
_BASIS = sys.argv[1] if len(sys.argv) > 1 else "c"
if _BASIS == "53a":   # Bavard eq. (53), Lambda_5
    Q0 = [[Fr(x, 5) for x in r] for r in [[7, 2, 2, 2, 6], [2, 7, 2, 2, 6], [2, 2, 7, 2, 6], [2, 2, 2, 7, 6], [6, 6, 6, 6, 13]]]
else:                # Bavard eq. (53), Lambda^c_5 (equivalent to Lambda_5 per Bavard; isometry re-checked in F13-T2 VERIFY V1 via shells)
    Q0 = [[Fr(x, 5) for x in r] for r in [[7, -3, -3, 2, 2], [-3, 7, 2, -3, 2], [-3, 2, 7, 2, -3], [2, -3, 2, 7, -3], [2, 2, -3, -3, 7]]]
n = 5


def to_fmpq(M):
    return fmpq_mat(n, n, [fmpq(x.numerator, x.denominator) for r in M for x in r])


def from_fmpq(M):
    return [[Fr(int(M[i, j].p), int(M[i, j].q)) for j in range(n)] for i in range(n)]


def qf(M, z):
    return sum(z[i] * M[i][j] * z[j] for i in range(n) for j in range(n))


def min_vecs(M, box=3):
    Mi = from_fmpq(to_fmpq(M).inv())
    r2 = min(M[i][i] for i in range(n))
    for i in range(n):  # Cauchy-Schwarz: z_i^2 <= r2 (M^-1)_ii, so the box |z_i| <= box is complete
        assert Fr((box + 1) ** 2) > r2 * Mi[i][i]
    best, vs = None, []
    for z in product(range(-box, box + 1), repeat=n):
        if not any(z) or next(x for x in z if x) < 0:
            continue
        q = qf(M, z)
        if best is None or q < best:
            best, vs = q, [z]
        elif q == best:
            vs.append(z)
    return best, vs


assert to_fmpq(Q0).det() == 1
P0 = from_fmpq(to_fmpq(Q0).inv())
N, S = min_vecs(Q0)
Ns, Ss = min_vecs(P0)
print("N(Q0) =", N, " pairs", len(S), "| N(P0) =", Ns, " pairs", len(Ss))
assert N == Fr(7, 5) and Ns == Fr(7, 5)

# (E1)
def outer(a, b):
    return [[a[i] * b[j] for j in range(n)] for i in range(n)]

PW = [[sum(P0[i][j] * w[j] for j in range(n)) for i in range(n)] for w in Ss]
SV = [[sum(Fr(v[i] * v[j]) for v in S) for j in range(n)] for i in range(n)]
SW = [[sum(p[i] * p[j] for p in PW) for j in range(n)] for i in range(n)]
print("(E1) sum v v^T == sum (P0 w)(P0 w)^T :", SV == SW)
assert SV == SW

# orthonormal basis of Sym(5) (Frobenius): E_ii, (E_ij + E_ji)/sqrt2. Functional f(H) = tr(F H) -> coordinates
idx = [(i, j) for i in range(n) for j in range(i, n)]
sq2 = arb(2).sqrt()


def coords(F):  # F symmetric (Fractions) -> row vector of tr(F E) over the orthonormal basis
    out = []
    for i, j in idx:
        if i == j:
            out.append(arb(F[i][i].numerator) / F[i][i].denominator)
        else:
            out.append((arb(F[i][j].numerator) / F[i][j].denominator) * 2 / sq2)
    return out

rows = [coords(outer(v, v)) for v in [[Fr(x) for x in v] for v in S]]
rows += [[-x for x in coords(outer(p, p))] for p in PW]
rows += [coords(P0)]
A = arb_mat(rows)          # 21 x 15
ATA = A.transpose() * A    # 15 x 15, symmetric PSD
# rigorous eigenvalue bounds by certified LDL^T (all pivots > 0 in Arb  =>  matrix positive definite)
def is_pd(M):
    m = M.nrows()
    L = [[M[i, j] for j in range(m)] for i in range(m)]
    for k in range(m):
        if not (L[k][k] > 0):
            return False
        for i in range(k + 1, m):
            f = L[i][k] / L[k][k]
            for j in range(k + 1, m):
                L[i][j] = L[i][j] - f * L[k][j]
    return True


def eye(m, x):
    return arb_mat([[x if i == j else arb(0) for j in range(m)] for i in range(m)])


def lam_min_lower(M, lo=0.0, hi=100.0, it=40):
    # largest x (bisection) with M - x I certified PD; returns certified lower bound
    best = None
    for _ in range(it):
        mid = (lo + hi) / 2
        if is_pd(M - eye(M.nrows(), arb(mid))):
            best, lo = mid, mid
        else:
            hi = mid
    return best

lmin = lam_min_lower(ATA)
print("lambda_min(A^T A) >= ", lmin)
assert lmin is not None and lmin > 0
s = arb(lmin).sqrt()
c = s / arb(722).sqrt()   # Lemma L: sum x = 0, x_k >= -eps => |x|_inf <= 19 eps, |x|_1 <= 38 eps, |x|_2 <= sqrt(722) eps
P0a = arb_mat([[arb(x.numerator) / x.denominator for x in r] for r in P0])
# upper bound on lambda_max(P0): smallest y with y I - P0 PD
lo, hi = 0.0, 100.0
for _ in range(40):
    mid = (lo + hi) / 2
    if is_pd(eye(5, arb(mid)) - P0a):
        hi = mid
    else:
        lo = mid
lP = arb(hi)                  # certified: lambda_max(P0) < hi
lmQ = 1 / lP                  # certified lower bound for lambda_min(Q0)
rho = max(sum(x * x for x in p) for p in PW)
rho = arb(rho.numerator) / rho.denominator
print("sigma_min >=", s.str(8), " c =", c.str(8), " ||P0|| <=", lP.str(8), " lambda_min(Q0) >=", lmQ.str(8), " rho =", rho.str(8))

# radius: need for 0<h<r: (a) (7/5 - c h) exp(||P0||^2 h^2/5) < 7/5 and (b) 7/5 - c h + rho h^2/(lmQ - h) < 7/5,
# plus h <= 1/(2||P0||) and h <= lmQ/2.
# (b) <=> rho h/(lmQ - h) < c  <=> h < c lmQ/(rho + c)
rb = c * lmQ / (rho + c)
# (a): exp(x) <= 1 + 2x for 0 <= x <= 1; (7/5 - ch)(1 + 2 a h^2) < 7/5 <= (14/5) a h^2 < c h + ... sufficient: h < c / ((14/5) a)
a = lP * lP / 5
ra = c / (arb(14) / 5 * a)
cands = [rb, ra, 1 / (2 * lP), lmQ / 2, arb(1) / 2]
print("radius candidates:", [x.str(6) for x in cands])
r_lower = min(float(x.lower()) for x in cands)
print(f"RESULT: for every H in Sym(5) with tr(P0 H) = 0 and 0 < |H|_F < r = {r_lower:.6e}: m(Q0 + H) < 7/5 [B + Lemma L (C)]")
