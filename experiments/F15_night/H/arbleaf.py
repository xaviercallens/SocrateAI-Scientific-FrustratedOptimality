"""F15-H (H2): independent Arb re-certification of the leaves of the F13-T1 a-interval certificates.

Written from the statements in F13_conjectures/T1/RESULT.md (lemmas R, A1-A4; F12-H4 lemmas 1, 8 for the near-zone
chart test) and the definitions in certa.rs; no Rust code is called. Arithmetic: Arb balls (python-flint), 128 bits,
plus exact rationals (fmpq) for the infeasibility tests. Every comparison is a certain Arb comparison.

Claim for a closed leaf b (box in p = (g11, g22, g12, g13, g23), g33 from det G = 1) and A = [alo, ahi]:
    Phi_a(p) > Phi*(a) for all p in b and all a in A,
    Phi_a(p) = log sum_{z != 0} [e^{-pi a z.G z} + e^{-pi a z.G^{-1} z}],  Phi*(a) = log(2 (theta_mcc(a) - 1)).
Tests (any one suffices; each is a lower bound of a TRUNCATED sum, which is below Phi_a since all terms are > 0):
  chord: Phi*(a) <= ch(a) on A, ch = chord through the upper ends of Arb enclosures of Phi* at alo, ahi (Phi* convex).
  T3:  Phi_a(p) >= log 2 - pi a g11  (pair +-e1); affine in a, so check > ch at alo and ahi.
  T4:  q_v(p) <= qhi_v on b (mean value form, gradient enclosed over b); Z(a) = log sum 2 e^{-pi a qhi_v} is convex
       in a, so Z(a) >= Z(am) + Z'(am)(a - am) (affine); check > ch at alo and ahi.
  T2:  Psi(Y) = log sum_v 2 e^{-pi m_v . Y_side} is convex in Y; with Y0 = am X(p0), u = grad Psi(Y0):
       Psi(a X(p)) >= Psi(Y0) + (a - am) u.X(p0) + a u.(X(p) - X(p0)),
       u.(X(p) - X(p0)) = g.D + D^T H(xi) D / 2 >= Qlo (g = grad of u.X at p0, H enclosed over b, |D_j| <= h_j);
       the bound is affine in a; check > ch at alo and ahi.
  If no test closes, the leaf is split (box or A) and the pieces are tested again (refinement, depth-capped).
"""
import struct
import math
from fractions import Fraction
import flint
from flint import arb, fmpq, arb_mat

PREC = 128
flint.ctx.prec = PREC
PI = arb.pi()
LN2 = arb(2).log()
PAIRS = [(i, j) for i in range(5) for j in range(i, 5)]  # 15
PIDX = {}
for k, (i, j) in enumerate(PAIRS):
    PIDX[(i, j)] = k
    PIDX[(j, i)] = k


def fq(x):
    """exact fmpq of a float or Fraction"""
    x = Fraction(x)
    return fmpq(x.numerator, x.denominator)


def amin(x, y):
    """min of two exact arbs"""
    return x if x <= y else y


def amax(x, y):
    return x if x >= y else y


def ab(lo, hi):
    """exact ball [lo, hi] for dyadic floats lo <= hi"""
    m = (fq(lo) + fq(hi)) / 2
    r = (fq(hi) - fq(lo)) / 2
    return arb(m, r)


def upper(x):
    return arb(x.upper())


def lower(x):
    return arb(x.lower())


# ---------------------------------------------------------------------------------------------------------------
# Phi*(a): own Arb evaluation of theta_mcc by direct lattice summation with a certified tail bound
# ---------------------------------------------------------------------------------------------------------------
def mcc_gram():
    A = arb(2).root(4)
    C = arb(2).sqrt()
    B = [[A, 0, 0], [0, A, 0], [A / 2, A / 2, C / 2]]  # rows = basis vectors (F12-H4 far.rs B0), det = A^2 C/2 = 1
    return [[sum(B[i][k] * B[j][k] for k in range(3)) for j in range(3)] for i in range(3)]


G0 = mcc_gram()
LAM0 = arb("0.3")  # G0 - 0.3 I positive definite (checked below by leading minors)


def _check_lam():
    M = [[G0[i][j] - (LAM0 if i == j else 0) for j in range(3)] for i in range(3)]
    m1 = M[0][0]
    m2 = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    m3 = arb_mat(M).det()
    assert m1 > 0 and m2 > 0 and m3 > 0


_check_lam()
_PS_CACHE = {}


def phistar(a, R=5):
    """enclosure of Phi*(a) = log(2 (theta_mcc(a) - 1)), a an exact arb"""
    key = (a.mid().str(50), a.rad().str(5))
    if key in _PS_CACHE:
        return _PS_CACHE[key]
    s = arb(0)
    rng = range(-R, R + 1)
    for z1 in rng:
        for z2 in rng:
            for z3 in rng:
                if z1 == 0 and z2 == 0 and z3 == 0:
                    continue
                z = (z1, z2, z3)
                q = sum(z[i] * z[j] * G0[i][j] for i in range(3) for j in range(3))
                s += (-PI * a * q).exp()
    # tail: sum over |z|_inf > R of e^{-pi a q} <= (S_R + t)^3 - S_R^3, S_R = sum_{|n|<=R} e^{-c n^2}, c = pi a LAM0
    c = PI * a * LAM0
    SR = sum((-c * n * n).exp() for n in rng)
    t = 2 * (-c * (R + 1) ** 2).exp() / (1 - (-c * (2 * R + 3)).exp())
    tail = t * (3 * SR * SR + 3 * SR * t + t * t)  # = (SR + t)^3 - SR^3, factored (no cancellation)
    s = s + arb(0, upper(tail))  # superset of [s, s + tail]
    v = (2 * s).log()
    _PS_CACHE[key] = v
    return v


def phistar_bct(a):
    """second, independent formula: mcc = BCT(A = sqrt2, C = 2) by the product formula over the two cosets
    theta = th(A)^2 th(C) + th_half(A)^2 th_half(C), th(x) = sum_n e^{-pi a x n^2}, th_half over n + 1/2;
    theta - 1 = (2 eA + eA^2)(1 + eC) + eC + hA^2 hC with th = 1 + e (no cancellation)."""
    def e(x, half, N=12):
        s = arb(0)
        for n in range(0 if half else 1, N + 1):
            v = (n + arb(1) / 2) if half else arb(n)
            s += 2 * (-PI * a * x * v * v).exp()
        v = (N + 1 + arb(1) / 2) if half else arb(N + 1)
        # tail n > N: 2 sum_{k>=0} e^{-pi a x (v + k)^2} <= 2 e^{-pi a x v^2} / (1 - e^{-pi a x (2v + 1)})
        t = 2 * (-PI * a * x * v * v).exp() / (1 - (-PI * a * x * (2 * v + 1)).exp())
        return s + arb(0, upper(t))
    sA = arb(2).sqrt()
    eA, eC = e(sA, False), e(arb(2), False)
    hA, hC = e(sA, True), e(arb(2), True)
    return (2 * ((2 * eA + eA * eA) * (1 + eC) + eC + hA * hA * hC)).log()


# ---------------------------------------------------------------------------------------------------------------
# Second-order jets in p (5 variables)
# ---------------------------------------------------------------------------------------------------------------
class J:
    __slots__ = ("v", "g", "h")

    def __init__(self, v, g, h):
        self.v, self.g, self.h = v, g, h

    @staticmethod
    def var(i, val, order2=True):
        g = [arb(0)] * 5
        g[i] = arb(1)
        return J(val, g, [arb(0)] * 15 if order2 else None)

    @staticmethod
    def cst(val, order2=True):
        return J(val, [arb(0)] * 5, [arb(0)] * 15 if order2 else None)

    def __add__(s, o):
        return J(s.v + o.v, [s.g[i] + o.g[i] for i in range(5)],
                 None if s.h is None else [s.h[k] + o.h[k] for k in range(15)])

    def __sub__(s, o):
        return J(s.v - o.v, [s.g[i] - o.g[i] for i in range(5)],
                 None if s.h is None else [s.h[k] - o.h[k] for k in range(15)])

    def scal(s, c):
        return J(s.v * c, [x * c for x in s.g], None if s.h is None else [x * c for x in s.h])

    def __mul__(s, o):
        v = s.v * o.v
        g = [s.v * o.g[i] + o.v * s.g[i] for i in range(5)]
        h = None
        if s.h is not None:
            h = [s.v * o.h[k] + o.v * s.h[k] + s.g[i] * o.g[j] + s.g[j] * o.g[i] for k, (i, j) in enumerate(PAIRS)]
        return J(v, g, h)

    def inv(s):
        r = 1 / s.v
        r2 = r * r
        g = [-x * r2 for x in s.g]
        h = None
        if s.h is not None:
            r3 = r2 * r
            h = [-s.h[k] * r2 + 2 * s.g[i] * s.g[j] * r3 for k, (i, j) in enumerate(PAIRS)]
        return J(r, g, h)


def forms(pv, order2=True):
    """X(p) = (G11, G22, G33, G12, G13, G23, I11, I22, I33, I12, I13, I23) with I = G^{-1} = adj G (det G = 1)."""
    a, b, x, y, w = (J.var(i, pv[i], order2) for i in range(5))
    one = J.cst(arb(1), order2)
    d = a * b - x * x
    n = one + a * (w * w) + b * (y * y) - (x * y * w).scal(2)
    c = n * d.inv()
    i11 = b * c - w * w
    i22 = a * c - y * y
    i33 = d
    i12 = y * w - x * c
    i13 = x * w - b * y
    i23 = x * y - a * w
    return [a, b, c, x, y, w, i11, i22, i33, i12, i13, i23], d


def pool(R):
    out = []
    for z1 in range(-R, R + 1):
        for z2 in range(-R, R + 1):
            for z3 in range(-R, R + 1):
                z = (z1, z2, z3)
                nz = [c for c in z if c != 0]
                if not nz or nz[0] < 0:
                    continue
                out.append((z1 * z1, z2 * z2, z3 * z3, 2 * z1 * z2, 2 * z1 * z3, 2 * z2 * z3))
    return out


POOL = pool(3)


def qv(m, X, side):
    o = 6 * side
    s = arb(0)
    for k in range(6):
        if m[k]:
            s += m[k] * X[o + k]
    return s


# ---------------------------------------------------------------------------------------------------------------
# Leaf tests
# ---------------------------------------------------------------------------------------------------------------
class Ctx:
    """one a-interval A = [alo, ahi] (exact dyadics), with the chord of Phi*"""

    def __init__(self, alo, ahi):
        self.alo = arb(fq((alo)))
        self.ahi = arb(fq((ahi)))
        self.am = (self.alo + self.ahi) / 2
        self.ps_lo = upper(phistar(self.alo))
        self.ps_hi = upper(phistar(self.ahi))
        self.flo, self.fhi = alo, ahi
        self.thr = arb("1.3")

    def beats(self, B):
        """B(a) affine lower bound given as function of a (arb) -> arb; check B > chord at both ends; return margin"""
        m1 = B(self.alo) - self.ps_lo
        m2 = B(self.ahi) - self.ps_hi
        ok = bool(m1 > 0) and bool(m2 > 0)
        return ok, min(float(m1.mid()), float(m2.mid()))


def test_closed(ctx, lo, hi):
    """returns (closed?, test name, margin estimate, split hint)"""
    # T3
    g11hi = arb(fq(hi[0]))
    ok, mg = ctx.beats(lambda a: LN2 - PI * a * g11hi)
    if ok:
        return True, "T3", mg, None
    c = [Fraction(lo[j]) / 2 + Fraction(hi[j]) / 2 for j in range(5)]
    hw = [Fraction(hi[j]) / 2 - Fraction(lo[j]) / 2 for j in range(5)]
    pc = [arb(fq(x)) for x in c]
    pb = [ab(lo[j], hi[j]) for j in range(5)]
    h = [arb(fq(x)) for x in hw]
    Xp, _ = forms(pc, order2=False)
    Xb, db = forms(pb, order2=True)
    if not (db.v > 0):
        return False, "d", -1.0, None
    X0 = [j.v for j in Xp]
    # selection of terms in floats (any subset gives a lower bound; only the selected q_v are enclosed in Arb)
    x0f = [float(x.mid()) for x in X0]
    qf = []
    for m in POOL:
        for side in (0, 1):
            o = 6 * side
            qf.append((m[0] * x0f[o] + m[1] * x0f[o + 1] + m[2] * x0f[o + 2] + m[3] * x0f[o + 3] + m[4] * x0f[o + 4]
                       + m[5] * x0f[o + 5], side, m))
    qmin = min(t[0] for t in qf)
    sel = [(side, m, qv(m, X0, side)) for q, side, m in qf if q <= qmin + 1.0]
    am = ctx.am
    # T2
    S = arb(0)
    U = [arb(0)] * 12
    for side, m, q0 in sel:
        e = 2 * (-PI * am * q0).exp()
        S += e
        o = 6 * side
        for k in range(6):
            if m[k]:
                U[o + k] = U[o + k] + e * m[k]
    u = [-PI * U[l] / S for l in range(12)]
    psi0 = S.log()
    K = sum((u[l] * X0[l] for l in range(12)), arb(0))
    gF = [sum((u[l] * Xp[l].g[j] for l in range(12)), arb(0)) for j in range(5)]
    HF = [sum((u[l] * Xb[l].h[k] for l in range(12)), arb(0)) for k in range(15)]
    Qlo = quad_lower(gF, HF, h)
    ok, mg2 = ctx.beats(lambda a: psi0 + (a - am) * K + a * Qlo)
    if ok:
        return True, "T2", mg2, None
    # T4: qhi_v = q_v(p0) + sum_j |dq_v/dp_j (box)| h_j
    S = arb(0)
    T = arb(0)
    for side, m, q0 in sel:
        o = 6 * side
        qh = q0
        for j in range(5):
            dq = arb(0)
            for k in range(6):
                if m[k]:
                    dq += m[k] * Xb[o + k].g[j]
            qh += abs(dq) * h[j]
        qh = upper(qh)
        e = 2 * (-PI * am * qh).exp()
        S += e
        T += e * qh
    Z0 = S.log()
    Zp = -PI * T / S
    ok, mg4 = ctx.beats(lambda a: Z0 + Zp * (a - am))
    if ok:
        return True, "T4", mg4, None
    # split hint: dimension with the largest first+second order variation
    sc = []
    for j in range(5):
        v = float(abs(gF[j]).upper()) * float(h[j].mid())
        for i in range(5):
            v += 0.5 * float(abs(HF[PIDX[(i, j)]]).upper()) * float(h[i].mid()) * float(h[j].mid())
        sc.append(v)
    return False, "none", max(mg2, mg4), sc


def quad_lower(g, H, h):
    """lower bound of g.D + D^T H D / 2 over |D_j| <= h_j, H given entrywise (15 balls, over the box)."""
    # bound 1: plain interval evaluation
    b1 = arb(0)
    for j in range(5):
        b1 -= abs(g[j]) * h[j]
    for k, (i, j) in enumerate(PAIRS):
        if i == j:
            b1 += amin(lower(H[k]), arb(0)) * h[i] * h[i] / 2
        else:
            b1 -= upper(abs(H[k])) * h[i] * h[j]
    best = lower(b1)
    # bound 2: H = M + E (M = float midpoint matrix, exact), M + lam I positive definite (Sylvester criterion):
    #   g.D + D^T (M + lam I) D / 2 >= -g^T (M + lam I)^{-1} g / 2 ; -lam |D|^2/2 ; -sum |E_ij| h_i h_j / 2
    M = [[0.0] * 5 for _ in range(5)]
    E = arb(0)
    for k, (i, j) in enumerate(PAIRS):
        mid = float(H[k].mid())
        M[i][j] = M[j][i] = mid
        e = upper(abs(H[k] - arb(mid)))
        E += e * h[i] * h[j] * (1 if i == j else 2)
    h2 = sum((x * x for x in h), arb(0))
    scale = max(abs(M[i][i]) for i in range(5)) + 1e-300
    for lam in [0.0] + [scale * 2.0 ** (-k) for k in range(20, -1, -4)]:
        Ml = [[arb(M[i][j]) + (arb(lam) if i == j else 0) for j in range(5)] for i in range(5)]  # exact: M + lam I
        if not pd(Ml):
            continue
        try:
            x = arb_mat(Ml).solve(arb_mat([[gi] for gi in g]))
        except Exception:
            continue
        val = -sum((g[i] * x[i, 0] for i in range(5)), arb(0)) / 2 - arb(lam) * h2 / 2 - E / 2
        if lower(val) > best:
            best = lower(val)
        break
    return best


def pd(Ml):
    """certified positive definiteness by leading principal minors (Arb)"""
    for n in range(1, 6):
        d = arb_mat([[Ml[i][j] for j in range(n)] for i in range(n)]).det()
        if not (d > 0):
            return False
    return True


# ---------------------------------------------------------------------------------------------------------------
# Infeasible leaves: exact rational interval arithmetic (inf-sup on fmpq endpoints)
# ---------------------------------------------------------------------------------------------------------------
class Q:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi

    def __add__(s, o):
        o = o if isinstance(o, Q) else Q(fmpq(o))
        return Q(s.lo + o.lo, s.hi + o.hi)

    def __sub__(s, o):
        o = o if isinstance(o, Q) else Q(fmpq(o))
        return Q(s.lo - o.hi, s.hi - o.lo)

    def __mul__(s, o):
        o = o if isinstance(o, Q) else Q(fmpq(o))
        c = [s.lo * o.lo, s.lo * o.hi, s.hi * o.lo, s.hi * o.hi]
        return Q(min(c), max(c))

    def sq(s):
        if s.lo >= 0:
            return Q(s.lo * s.lo, s.hi * s.hi)
        if s.hi <= 0:
            return Q(s.hi * s.hi, s.lo * s.lo)
        return Q(fmpq(0), max(s.lo * s.lo, s.hi * s.hi))

    def div(s, o):
        assert o.lo > 0
        c = [s.lo / o.lo, s.lo / o.hi, s.hi / o.lo, s.hi / o.hi]
        return Q(min(c), max(c))


ABCMAX = fmpq(365, 100)  # 3.65 > 36/pi^2 (checked in check_constants)


def infeasible_exact(lo, hi):
    """True if the box certainly contains no Minkowski-reduced covolume-one form (necessary conditions:
    g11 <= g22 <= g33; 0 <= 2 g12, 2 g13 <= g11 (sign normalisation), 2|g23| <= g22; g11 + g22 +- 2 g13 +- 2 g23 +- 2 g12
    >= 0 (|e3 + s1 e1 + s2 e2|^2 >= g33); g11 g22 g33 <= (6/pi)^2 < 3.65 (Minkowski II, reduced basis = successive
    minima in dimension 3) [L])."""
    L = [fq((x)) for x in lo]
    H = [fq((x)) for x in hi]
    if H[1] < L[0]:
        return "g22<g11"
    if L[2] > H[0] / 2 or L[3] > H[0] / 2 or L[4] > H[1] / 2 or H[4] < -H[1] / 2:
        return "offdiag"
    if L[0] > 0 and L[1] > 0 and L[0] * L[1] * L[1] > ABCMAX:
        return "g11g22^2"
    pv = [Q(L[j], H[j]) for j in range(5)]
    for s1 in (1, -1):
        for s2 in (1, -1):
            v = pv[0] + pv[1] + (pv[3] * fmpq(s1) + pv[4] * fmpq(s2) + pv[2] * fmpq(s1 * s2)) * fmpq(2)
            if v.hi < 0:
                return "mink3"
    a, b, x, y, w = pv
    d = a * b - x.sq()
    if not (d.lo > 0):
        return None
    n = Q(fmpq(1)) + a * w.sq() + b * y.sq() - x * y * w * fmpq(2)
    c = n.div(d)
    if c.hi < L[1]:
        return "g33<g22"
    if L[0] > 0 and L[1] > 0 and c.lo > 0 and L[0] * L[1] * c.lo > ABCMAX:
        return "g11g22g33"
    return None


# ---------------------------------------------------------------------------------------------------------------
# Near-zone leaves: H4 Lemma 1 + Lemma 8 chart test in Arb (zone |tau| <= 0.4, |d|, |alpha|, |beta|, |gamma| <= 1,
# centre region xi = 1/25, t0 = pi a0, a0 = 10.79296875); 6 charts C = B0^{-1} U^{-1}
# ---------------------------------------------------------------------------------------------------------------
NEAR_U = [
    [[0, 0, 1], [1, 1, -1], [0, -1, 1]], [[0, 0, 1], [1, 1, -1], [-1, 0, 1]],
    [[0, 0, 1], [0, -1, 1], [1, 1, -1]], [[0, 0, 1], [-1, 0, 1], [1, 1, -1]],
    [[0, 0, 1], [0, -1, 1], [-1, 0, 1]], [[0, 0, 1], [-1, 0, 1], [0, -1, 1]],
]


def int_inv3(u):
    det = (u[0][0] * (u[1][1] * u[2][2] - u[1][2] * u[2][1]) - u[0][1] * (u[1][0] * u[2][2] - u[1][2] * u[2][0])
           + u[0][2] * (u[1][0] * u[2][1] - u[1][1] * u[2][0]))
    assert abs(det) == 1
    adj = [[0] * 3 for _ in range(3)]
    for r in range(3):
        for c in range(3):
            minor = [[u[i][j] for j in range(3) if j != c] for i in range(3) if i != r]
            adj[c][r] = (-1) ** (r + c) * (minor[0][0] * minor[1][1] - minor[0][1] * minor[1][0])
    inv = [[adj[i][j] * det for j in range(3)] for i in range(3)]
    for i in range(3):
        for j in range(3):
            assert sum(inv[i][k] * u[k][j] for k in range(3)) == (1 if i == j else 0)
    return inv


R2 = 1 / arb(2).sqrt()
R4 = R2.sqrt()
B0INV = [[R4, arb(0), arb(0)], [arb(0), R4, arb(0)], [-R2, -R2, 2 * R2]]
CHARTS = []
for _u in NEAR_U:
    _ui = int_inv3(_u)
    CHARTS.append([[sum((B0INV[r][m] * _ui[m][c] for m in range(3)), arb(0)) for c in range(3)] for r in range(3)])
S2 = arb(2).sqrt()
NEAR_SCALE = [(2 - S2) / 4, S2 / 4, S2 / 2, (1 / S2).sqrt(), (1 / S2).sqrt()]
NEAR_ZB = [arb("0.4"), arb(1), arb(1), arb(1), arb(1)]
NEAR_XI = arb(1) / 25
T0 = PI * arb(fq((10.79296875)))


def near_ok(lo, hi):
    pb = [ab(lo[j], hi[j]) for j in range(5)]
    X, d = forms(pb, order2=False)
    if not (d.v > 0):
        return False
    g33 = X[2].v
    G = [[pb[0], pb[2], pb[3]], [pb[2], pb[1], pb[4]], [pb[3], pb[4], g33]]
    for C in CHARTS:
        K = [[None] * 3 for _ in range(3)]
        k2 = arb(0)
        for i in range(3):
            for j in range(3):
                s = arb(0)
                for a_ in range(3):
                    for b_ in range(3):
                        s += C[i][a_] * C[j][b_] * G[a_][b_]
                K[i][j] = s - (1 if i == j else 0)
                k2 += upper(abs(K[i][j])) ** 2
        kk = upper(k2.sqrt())
        if not (kk < arb("0.5")):
            continue
        rem = upper(kk * kk / (2 * (1 - kk)))
        cmb = [upper(abs((2 * K[2][2] - K[0][0] - K[1][1]) / 3)) + rem,
               upper(abs(K[0][0] - K[1][1])) + 2 * rem,
               upper(abs(K[0][1])) + rem, upper(abs(K[0][2])) + rem, upper(abs(K[1][2])) + rem]
        zu = [upper(T0 * NEAR_SCALE[i] * cmb[i]) for i in range(5)]
        if all(zu[i] <= NEAR_ZB[i] for i in range(5)):
            return True
        xp = zu[0] + zu[2] + zu[3] + zu[4]
        xd = zu[0] + zu[1] + S2 * amax(zu[3], zu[4])
        if xp <= NEAR_XI and xd <= NEAR_XI:
            return True
    return False


# ---------------------------------------------------------------------------------------------------------------
def read_leaves(path):
    rec = struct.Struct("<10dB")
    with open(path, "rb") as f:
        data = f.read()
    n = len(data) // rec.size
    assert n * rec.size == len(data)
    for i in range(n):
        v = rec.unpack_from(data, i * rec.size)
        yield i, tuple(v[:5]), tuple(v[5:10]), v[10]
