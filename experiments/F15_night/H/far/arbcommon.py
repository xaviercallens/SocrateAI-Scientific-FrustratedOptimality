"""Arb (python-flint) definitions shared by the certificates. Everything here is rigorous ball arithmetic."""
import itertools
from flint import arb, ctx
ctx.prec = 200

SQ2 = arb(2).sqrt()
N0 = (1 + SQ2) / 2
A_ = SQ2.sqrt()                 # a = 2^(1/4)
C_ = SQ2                        # c = sqrt2
P_ = (2 - SQ2) / 4
HALF = arb(1) / 2
# minimal vectors (one per +- pair): primal (s1 a/2, s2 a/2, c/2); dual (s a/sqrt2, 0, c/2), (0, s a/sqrt2, c/2)
YP = [(s1 * A_ / 2, s2 * A_ / 2, C_ / 2) for s1 in (1, -1) for s2 in (1, -1)]
ZD = [(s * A_ / SQ2, arb(0), C_ / 2) for s in (1, -1)] + [(arb(0), s * A_ / SQ2, C_ / 2) for s in (1, -1)]
SCALE = [P_, SQ2 / 4, SQ2 / 2, 1 / A_, 1 / A_]          # z_i = t0 * SCALE_i * (T, D, u, v, w)_i

def S_basis(i):
    z, o, h = arb(0), arb(1), HALF
    return [[[h, z, z], [z, h, z], [z, z, -o]],          # T
            [[h, z, z], [z, -h, z], [z, z, z]],          # D
            [[z, o, z], [o, z, z], [z, z, z]],           # u
            [[z, z, o], [z, z, z], [o, z, z]],           # v
            [[z, z, z], [z, z, o], [z, o, z]]][i]        # w

def matvec(Mx, y): return tuple(sum((Mx[r][c] * y[c] for c in range(3)), arb(0)) for r in range(3))
def dot(x, y): return sum((x[i] * y[i] for i in range(len(x))), arb(0))

def forms():
    """X[k][i] (8x5) and M[k][i] (3-vectors): X_k(z) = sum_i X[k][i] z_i,  t0 S y_k = sum_i z_i M[k][i]."""
    X, M = [], []
    for k, y in enumerate(YP + ZD):
        sgn = -1 if k < 4 else 1
        row, mrow = [], []
        for i in range(5):
            Ey = matvec(S_basis(i), y)
            row.append(sgn * dot(y, Ey) / SCALE[i]); mrow.append(tuple(e / SCALE[i] for e in Ey))
        X.append(row); M.append(mrow)
    return X, M

def ub(x): return x.upper() if hasattr(x, "upper") else arb(x)
def absub(x): return abs(x).upper()

def mcc_norms(nmax):
    """squared norms |y|^2 of all nonzero y in mcc with coordinates |n_i| <= nmax in the superlattice
    (a/2)Z x (a/2)Z x (c/2)Z; mcc = points (i a/2, j a/2, k c/2) with i = j = k mod 2."""
    out = []
    for i, j, k in itertools.product(range(-nmax, nmax + 1), repeat=3):
        if (i - j) % 2 or (i - k) % 2 or (i, j, k) == (0, 0, 0): continue
        out.append((i * i + j * j) * SQ2 / 4 + k * k * HALF)
    return out

def shell_constants(a0, nmax=8):
    """rigorous upper bounds of eps(a0) = sum_{|y|^2 > N0} e^{-t(|y|^2 - N0)} / 8 and
    Ttilde(a0) = 2 sum_{|y|^2 > N0} |y|^2 e^{-t(|y|^2 - N0)},  t = pi a0, sums over mcc (same for mcc*)."""
    t = arb.pi() * a0
    eps, Tt, n8 = arb(0), arb(0), 0
    for r2 in mcc_norms(nmax):
        if r2 < N0 + arb(1) / 100:
            n8 += 1; continue
        assert r2 > N0 + arb(1) / 10
        e = (-t * (r2 - N0)).exp(); eps += e; Tt += r2 * e
    assert n8 == 8
    # tail: points of the superlattice with max(|i|,|j|,|k|) > nmax; |y|^2 e^{-t|y|^2} <= e^{-(t-1)|y|^2}
    s = t - 1
    def theta(h2, n):                       # sum_{|k|<=n} e^{-s h2 k^2}, and an upper bound of the full sum
        part = sum(((-s * h2 * k * k).exp() for k in range(-n, n + 1)), arb(0))
        tail = 2 * (-s * h2 * (n + 1) ** 2).exp() / (1 - (-s * h2 * (2 * n + 3)).exp())
        return part, part + tail
    pa, fa = theta(SQ2 / 4, nmax); pc, fc = theta(HALF, nmax)
    tail = (fa * fa * fc - pa * pa * pc) * (t * N0).exp()
    return ub((eps + tail) / 8), ub(2 * (Tt + tail))
