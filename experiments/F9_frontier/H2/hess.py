"""Rigorous gradient and Hessian of T_a at a body-centred tetragonal lattice BCT(A,C) of covolume one.
Deformation: L_S = exp(S) L, S real symmetric traceless (5 dimensions; every covolume-one lattice near L is of this form
up to rotation, by polar decomposition). (exp(S) L)^* = exp(-S) L^*, and BCT(A,C)^* = R BCT(2/A,4/C), R = rotation by
45 degrees about the c axis (it01). Hence
   T_a(L_S) - 2 = E_{A,C}(S) + E_{2/A,4/C}(-R^T S R),   E_{A,C}(S) = sum_{x in BCT(A,C), x != 0} exp(-pi a x^T exp(2S) x).
With w(x) = exp(-pi a |x|^2), exp(2S) = 1 + 2S + 2S^2 + O(S^3):
   dE(S)      = -2 pi a sum_x w(x) x^T S x
   d2E(S,S')  = 4 pi^2 a^2 sum_x w(x) (x^T S x)(x^T S' x) - 2 pi a sum_x w(x) x^T (S S' + S' S) x.
x = (sqrtA i, sqrtA j, sqrtC k), (i,j,k) in Z^3 u (Z+1/2)^3, so all sums are products of the 1D moments of arbtheta.mu.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb
import arbtheta as T
PI = arb.pi()
h = arb(1) / 2
s2, s6 = arb(2).sqrt(), arb(6).sqrt()
Z = arb(0)
BASIS = [  # Frobenius-orthonormal basis of traceless symmetric matrices
    [[1/s6, Z, Z], [Z, 1/s6, Z], [Z, Z, -2/s6]],     # E1  Bain (A1g)
    [[1/s2, Z, Z], [Z, -1/s2, Z], [Z, Z, Z]],        # E2  x^2 - y^2 (B1g)
    [[Z, 1/s2, Z], [1/s2, Z, Z], [Z, Z, Z]],         # E3  xy (B2g)
    [[Z, Z, 1/s2], [Z, Z, Z], [1/s2, Z, Z]],         # E4  xz (Eg)
    [[Z, Z, Z], [Z, Z, 1/s2], [Z, 1/s2, Z]],         # E5  yz (Eg)
]
c45 = 1 / s2
R = [[c45, -c45, Z], [c45, c45, Z], [Z, Z, arb(1)]]
def mm(X, Y): return [[sum((X[i][k] * Y[k][j] for k in range(3)), Z) for j in range(3)] for i in range(3)]
def tr(X): return [[X[j][i] for j in range(3)] for i in range(3)]
def conj(S): return mm(mm(tr(R), S), R)

class Moments:
    def __init__(self, a, A, C):
        self.a, self.A, self.C = arb(a), A, C
        self.m = {}
        for hh in (0, 1):
            for p in (0, 2, 4):
                self.m[("A", p, hh)] = T.mu(self.a * A, p, hh, skip0=False) * A ** (p // 2)
                self.m[("C", p, hh)] = T.mu(self.a * C, p, hh, skip0=False) * C ** (p // 2)
    def M(self, e):
        """sum_x w(x) x1^e1 x2^e2 x3^e3 (the x = 0 term only matters for e = 0, never requested)."""
        if any(v % 2 for v in e): return Z
        assert sum(e) > 0
        return sum((self.m[("A", e[0], hh)] * self.m[("A", e[1], hh)] * self.m[("C", e[2], hh)] for hh in (0, 1)), Z)
    def grad(self, S):
        tot = Z
        for i in range(3):
            for j in range(3):
                e = [0, 0, 0]; e[i] += 1; e[j] += 1
                tot += S[i][j] * self.M(e)
        return -2 * PI * self.a * tot
    def hess(self, S, Sp):
        t4 = Z
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    for l in range(3):
                        e = [0, 0, 0]
                        for idx in (i, j, k, l): e[idx] += 1
                        if any(v % 2 for v in e): continue
                        t4 += S[i][j] * Sp[k][l] * self.M(e)
        Q = mm(S, Sp); Qt = mm(Sp, S)
        t2 = Z
        for i in range(3):
            e = [0, 0, 0]; e[i] = 2
            t2 += (Q[i][i] + Qt[i][i]) * self.M(e)       # off-diagonal second moments vanish
        return 4 * PI * PI * self.a * self.a * t4 - 2 * PI * self.a * t2

def T_grad_hess(a, A, C):
    """Gradient (5) and Hessian (5x5) of S -> T_a(exp(S) BCT(A,C)) at S = 0, as arb balls."""
    m1 = Moments(a, A, C); m2 = Moments(a, 2 / A, 4 / C)
    CB = [conj(S) for S in BASIS]
    g = [m1.grad(BASIS[i]) - m2.grad(CB[i]) for i in range(5)]
    H = [[m1.hess(BASIS[i], BASIS[j]) + m2.hess(CB[i], CB[j]) for j in range(5)] for i in range(5)]
    return g, H

def gershgorin_lower(H):
    """Certified lower bounds of the Gershgorin discs (a lower bound for every eigenvalue is their minimum)."""
    return [H[i][i] - sum((abs(H[i][j]) for j in range(5) if j != i), Z) for i in range(5)]
