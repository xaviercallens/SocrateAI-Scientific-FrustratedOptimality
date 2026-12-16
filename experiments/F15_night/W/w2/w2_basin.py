"""W2: certified basin lemma at the BCC / FCC chart points, uniform in a (Arb, python-flint).

Chart (F11 cert.rs): p = (g11, g22, g12, g13, g23), g33 = N/D (det G = 1), G^-1 = adj G.
X(p) in R^12 = (G entries, G^-1 entries) in the order (11, 22, 33, 12, 13, 23); for a +- pair v (integer z, one side)
m_v = (z1^2, z2^2, z3^2, 2 z1 z2, 2 z1 z3, 2 z2 z3) on that side, so q_v(p) = m_v . X_side(p).
Phi_a(p) = Psi(a X(p)),  Psi(Y) = log Z(Y),  Z(Y) = sum_v 2 exp(-pi m_v . Y)   (all pairs, both sides).

LEMMA W2 (proof in RESULT.md, [C]). Let p0 be a critical point of p -> Phi_a(p) (BCC and FCC chart points are, by
cubic symmetry, for every a), B a box containing p0, delta = p - p0, Y0 = a X(p0), Y1 = a X(p), S a finite set of pairs.
Then for every p in B:
  Phi_a(p) - Phi_a(p0) >= 1/2 delta^T [ M1 + pi^2 a^2 rho (1 - eta) P0 - pi^2 a^2 rho (1/eta - 1) K4 R^2 I ] delta
with  M1 = a sum_l u0_l X_l''(B)           (u0 = grad Psi(Y0), X_l'' enclosed over B),
      P0 = X'(p0)^T C_S X'(p0),            C_S = sum_{v in S} w_v (m_v - mu_S)(m_v - mu_S)^T, w_v = 2 e^{-pi m_v.Y0}/Z(Y0),
      rho = 2 (s - 1 + e^{-s}) / s^2,      s = span + log(1 + tau'),
      span = pi a (max_{v in S} dq_v - min_{v in S} dq_v) over B, dq_v = q_v(p) - q_v(p0),
      tau' = e^{min_S s_v} * sum_{v not in S} 2 e^{-pi a q_v^lo(B)} / Z(Y0)   (s_v = pi a dq_v),
      K4 = ||C_S||_F * (1/4) sum_l ||X_l''(B)||_F^2,  R^2 >= |delta|^2 on B,  0 < eta < 1.
If the bracket is positive definite for every a of an interval A_i, then Phi_a >= Phi_a(p0) on B for every a in A_i.

The script certifies the bracket PD (interval LDL^T in Arb) on a cover of A = [alo, ahi] by sub-intervals.
usage: w2_basin.py REP h alo_num alo_den ahi_num ahi_den npieces [eta]
   REP in BCC, FCC0..FCC5 ; h = box half-width (dyadic, e.g. 2^-9) ; the box is [p0 - h, p0 + h] snapped outward to
   the grid h/8 (exact dyadic floats printed for the Rust certifier).
"""
import sys, itertools, math
from fractions import Fraction
from flint import arb, fmpq, ctx

ctx.prec = 200
PI = arb.pi()

def fq(x):
    """exact rational value of a float"""
    n, d = Fraction(x).as_integer_ratio()
    return fmpq(n, d)

# ---------------------------------------------------------------- 2-jets over arb (value, gradient, Hessian in p)
class J:
    __slots__ = ("v", "g", "h")
    def __init__(self, v, g=None, h=None):
        self.v = v
        self.g = g if g is not None else [arb(0)] * 5
        self.h = h if h is not None else [[arb(0)] * 5 for _ in range(5)]
    @staticmethod
    def var(i, val):
        g = [arb(0)] * 5; g[i] = arb(1)
        return J(val, g)
    def __add__(s, o):
        o = o if isinstance(o, J) else J(arb(o))
        return J(s.v + o.v, [a + b for a, b in zip(s.g, o.g)], [[s.h[i][j] + o.h[i][j] for j in range(5)] for i in range(5)])
    __radd__ = __add__
    def __neg__(s):
        return J(-s.v, [-a for a in s.g], [[-x for x in r] for r in s.h])
    def __sub__(s, o):
        return s + (-(o if isinstance(o, J) else J(arb(o))))
    def __rsub__(s, o):
        return (-s) + o
    def __mul__(s, o):
        if not isinstance(o, J):
            o = arb(o)
            return J(s.v * o, [a * o for a in s.g], [[x * o for x in r] for r in s.h])
        return J(s.v * o.v, [s.g[i] * o.v + s.v * o.g[i] for i in range(5)],
                 [[s.h[i][j] * o.v + s.v * o.h[i][j] + s.g[i] * o.g[j] + s.g[j] * o.g[i] for j in range(5)] for i in range(5)])
    __rmul__ = __mul__
    def inv(s):
        iv = 1 / s.v
        g = [-a * iv * iv for a in s.g]
        h = [[(-s.h[i][j] * iv * iv + 2 * s.g[i] * s.g[j] * iv * iv * iv) for j in range(5)] for i in range(5)]
        return J(iv, g, h)
    def __truediv__(s, o):
        return s * o.inv()

def X_of(pv):
    """12 jets (G then G^-1, order 11,22,33,12,13,23) of the chart point pv (list of 5 arb, point or ball)."""
    g11, g22, g12, g13, g23 = [J.var(i, pv[i]) for i in range(5)]
    D = g11 * g22 - g12 * g12
    N = 1 + g11 * g23 * g23 + g22 * g13 * g13 - 2 * g12 * g13 * g23
    g33 = N / D
    i11 = g22 * g33 - g23 * g23
    i22 = g11 * g33 - g13 * g13
    i33 = g11 * g22 - g12 * g12
    i12 = g13 * g23 - g12 * g33
    i13 = g12 * g23 - g13 * g22
    i23 = g12 * g13 - g11 * g23
    return [g11, g22, g33, g12, g13, g23, i11, i22, i33, i12, i13, i23]

# ---------------------------------------------------------------- representatives (exact, as arb enclosures)
c = arb(2) ** (arb(1) / 3)
b = c * c / 4
h2 = c / 2
REPS = {
    "BCC": [3 * c * c / 4, 3 * c * c / 4, b, b, -b],
    "FCC0": [c, c, h2, h2, h2], "FCC1": [c, c, h2, h2, arb(0)], "FCC2": [c, c, h2, arb(0), h2],
    "FCC3": [c, c, h2, arb(0), -h2], "FCC4": [c, c, arb(0), h2, h2], "FCC5": [c, c, arb(0), h2, -h2],
}

R_SUM = 4
ZV = []
for z in itertools.product(range(-R_SUM, R_SUM + 1), repeat=3):
    if z <= (0, 0, 0):
        continue  # one vector per +- pair (z > 0 lexicographically)
    ZV.append(z)
def mvec(z):
    return [z[0] ** 2, z[1] ** 2, z[2] ** 2, 2 * z[0] * z[1], 2 * z[0] * z[2], 2 * z[1] * z[2]]
PAIRS = [(side, mvec(z), max(abs(t) for t in z)) for side in (0, 1) for z in ZV]

def qval(m, Xs):
    return sum(arb(m[k]) * Xs[k] for k in range(6) if m[k] != 0)

def tail_bound(a_lo, lam_lo):
    """bound of sum over pairs with |z|_inf > R_SUM, both sides, of 2 (1 + |m|) e^{-pi a q}, q >= lam_lo |z|^2 (lam_lo a lower
    bound of the smallest eigenvalue of G and G^-1). #{|z|_inf = n} <= 26 n^2 vectors, |m|_1 <= 3 n^2... use 2*26n^2*(1+9n^2)."""
    s = arb(0)
    for n in range(R_SUM + 1, R_SUM + 40):
        s += 2 * 26 * n * n * (1 + 9 * n * n) * (-PI * a_lo * lam_lo * n * n).exp()
    return s * 2  # remaining terms (n >= R_SUM + 40) are smaller than the last one by far; factor 2 covers them

def gersh_lo(M3):
    """lower bound of the smallest eigenvalue of a 3x3 symmetric arb matrix (Gershgorin)."""
    return min((M3[i][i] - sum(abs(M3[i][j]) for j in range(3) if j != i)).lower() for i in range(3))

def ldl_pd(M):
    """PD test of every symmetric matrix in the ball family M: Weyl, lambda_min(M') >= lambda_min(Mid) - r with
    r = max row sum of the radii (>= spectral norm of M' - Mid); then interval LDL^T of the point matrix Mid - r I
    (exact midpoints, 200-bit balls): all pivots > 0 means Mid - r I is PD."""
    n = len(M)
    r = max(sum(arb(M[i][j].rad()) for j in range(n)) for i in range(n))
    A = [[arb(M[i][j].mid()) - (r if i == j else 0) for j in range(n)] for i in range(n)]
    piv = []
    for k in range(n):
        d = A[k][k]
        if not (d > 0):
            return False, piv
        piv.append(d)
        for i in range(k + 1, n):
            f = A[i][k] / d
            for j in range(k + 1, n):
                A[i][j] = A[i][j] - f * A[k][j]
    return True, piv

def main():
    rep = sys.argv[1]
    h = float(sys.argv[2])
    alo = fmpq(int(sys.argv[3]), int(sys.argv[4])); ahi = fmpq(int(sys.argv[5]), int(sys.argv[6]))
    npieces = int(sys.argv[7])
    p0 = REPS[rep]
    # box: the largest union of cells of the branch-and-bound grid of the root box (root_lo + k w_j / 2^n_j, cell
    # <= h/4) inside [p0 - h, p0 + h]  (grid alignment: every B&B box is eventually inside or outside it)
    ROOT_LO = [1.14453125, 1.14453125, 0.0, 0.0, -0.8984375]
    ROOT_HI = [1.54296875, 1.796875, 0.7734375, 0.7734375, 0.8984375]
    lo = []; hi = []
    for j in range(5):
        wj = ROOT_HI[j] - ROOT_LO[j]
        n = 0
        while wj / 2 ** n > h / 4:
            n += 1
        st = wj / 2 ** n
        lo.append(ROOT_LO[j] + math.ceil((float(p0[j].mid()) - h - ROOT_LO[j]) / st) * st)
        hi.append(ROOT_LO[j] + math.floor((float(p0[j].mid()) + h - ROOT_LO[j]) / st) * st)
        assert Fraction(lo[j]) == Fraction(ROOT_LO[j]) + math.ceil((float(p0[j].mid()) - h - ROOT_LO[j]) / st) * Fraction(wj) / 2 ** n
    for j in range(5):
        assert arb(fq(lo[j])) < p0[j] and p0[j] < arb(fq(hi[j])), "p0 not inside the box"
    print(f"rep {rep} p0 ~ {[float(x.mid()) for x in p0]}\n box lo {lo!r}\n box hi {hi!r}")
    B = [arb((fq(lo[j]) + fq(hi[j])) / 2, (fq(hi[j]) - fq(lo[j])) / 2) for j in range(5)]
    # |delta_j| <= max(p0_j - lo_j, hi_j - p0_j)
    R2 = sum(max((p0[j] - arb(fq(lo[j]))).upper(), (arb(fq(hi[j])) - p0[j]).upper()) ** 2 for j in range(5))
    R2 = arb(R2)
    XB = X_of(B)          # jets over the box
    X0 = X_of(p0)         # jets at p0
    # D > 0 on the box (chart defined)
    DB = B[0] * B[1] - B[2] * B[2]
    assert DB > 0
    # smallest eigenvalue lower bounds of G and G^-1 over the box (Gershgorin), for the tails
    G3 = [[XB[0].v, XB[3].v, XB[4].v], [XB[3].v, XB[1].v, XB[5].v], [XB[4].v, XB[5].v, XB[2].v]]
    I3 = [[XB[6].v, XB[9].v, XB[10].v], [XB[9].v, XB[7].v, XB[11].v], [XB[10].v, XB[11].v, XB[8].v]]
    # det G = det G^-1 = 1 on the chart, so lambda_min >= 1/(lambda_1 lambda_2) >= 4/tr^2 (AM-GM)
    trG = (XB[0].v + XB[1].v + XB[2].v).upper(); trI = (XB[6].v + XB[7].v + XB[8].v).upper()
    lam_lo = arb(min((4 / arb(trG) ** 2).lower(), (4 / arb(trI) ** 2).lower()))
    assert lam_lo > 0
    # q_v at p0 and over B
    q0 = []; qB = []
    for side, m, n in PAIRS:
        o = 6 * side
        q0.append(qval(m, [X0[o + k].v for k in range(6)]))
        qB.append(qval(m, [XB[o + k].v for k in range(6)]))
    qmin = min(float(x.mid()) for x in q0)
    S = [i for i in range(len(PAIRS)) if float(q0[i].mid()) <= qmin + 0.2]
    print(f" |S| = {len(S)} pairs, qmin = {qmin:.6f}, lam_lo(box) = {float(lam_lo.lower()):.4f}")
    # mean-value form on S: dq_v = grad q_v(xi) . delta, |delta_j| <= dmax_j (first-order Taylor, Lagrange form)
    dmax = [max((p0[j] - arb(fq(lo[j]))).upper(), (arb(fq(hi[j])) - p0[j]).upper()) for j in range(5)]
    dq = [qB[i] - q0[i] for i in range(len(PAIRS))]
    for i in S:
        side, m, n = PAIRS[i]
        o = 6 * side
        rad = arb(0)
        for j in range(5):
            gj = sum(arb(m[k]) * XB[o + k].g[j] for k in range(6) if m[k] != 0)
            rad += arb(abs(gj).upper()) * arb(dmax[j])
        mv = arb(0, rad.upper())
        dq[i] = mv  # encloses q_v(p) - q_v(p0) for every p in B

    dqS_max = max(dq[i].upper() for i in S); dqS_min = min(dq[i].lower() for i in S)
    # X'' over B: magnitudes
    Xpp_F2 = []
    for l in range(12):
        f2 = arb(0)
        for i in range(5):
            for j in range(5):
                f2 += arb(abs(XB[l].h[i][j]).upper()) ** 2
        Xpp_F2.append(f2)
    worst_lam = None; worst_rho = None
    width = (ahi - alo) / npieces
    for k in range(npieces):
        a1 = alo + k * width; a2 = alo + (k + 1) * width
        a = arb((a1 + a2) / 2, (a2 - a1) / 2)
        # weights at Y0 = a X0 over all pairs (normalised by a reference to keep balls narrow)
        qref = arb(qmin)
        e = [2 * (-PI * a * (q0[i] - qref)).exp() for i in range(len(PAIRS))]
        Zr = sum(e) + arb(0, (tail_bound(arb(a.lower()), lam_lo) * (PI * arb(a.upper()) * qref).exp()).upper())
        # u0 = grad Psi(Y0) = -pi sum w m   (12-vector); tail part bounded crudely (included as radius)
        tail_u = (PI * tail_bound(arb(a.lower()), lam_lo) * (PI * arb(a.upper()) * qref).exp() / Zr).upper()
        u0 = [arb(0)] * 12
        for i, (side, m, n) in enumerate(PAIRS):
            for kk in range(6):
                if m[kk]:
                    u0[6 * side + kk] += -PI * e[i] * m[kk]
        u0 = [x / Zr + arb(0, tail_u) for x in u0]
        # C_S (normalised by Z(Y0)): sum_S w m m^T - (sum_S w m)(sum_S w m)^T / W_S
        WS = sum(e[i] for i in S)
        sm = [arb(0)] * 12
        smm = [[arb(0)] * 12 for _ in range(12)]
        for i in S:
            side, m, n = PAIRS[i]
            mm = [arb(0)] * 12
            for kk in range(6):
                mm[6 * side + kk] = arb(m[kk])
            for r in range(12):
                if mm[r] != 0:
                    sm[r] += e[i] * mm[r]
                    for s_ in range(12):
                        if mm[s_] != 0:
                            smm[r][s_] += e[i] * mm[r] * mm[s_]
        CS = [[(smm[r][s_] - sm[r] * sm[s_] / WS) / Zr for s_ in range(12)] for r in range(12)]
        CS_F = sum(CS[r][s_] * CS[r][s_] for r in range(12) for s_ in range(12)).sqrt()
        # P0 = X'^T C_S X'
        Xp = [[X0[l].g[j] for j in range(5)] for l in range(12)]
        CX = [[sum(CS[r][l] * Xp[l][j] for l in range(12)) for j in range(5)] for r in range(12)]
        P0 = [[sum(Xp[r][i] * CX[r][j] for r in range(12)) for j in range(5)] for i in range(5)]
        # M1 = a sum_l u0_l X_l''(B)
        M1 = [[a * sum(u0[l] * XB[l].h[i][j] for l in range(12)) for j in range(5)] for i in range(5)]
        # rho
        s_span = PI * arb(a.upper()) * arb(dqS_max - dqS_min)
        notS = [i for i in range(len(PAIRS)) if i not in set(S)]
        tau = sum(2 * (-PI * arb(a.lower()) * (arb(qB[i].lower()) - qref)).exp() for i in notS) + \
            tail_bound(arb(a.lower()), lam_lo) * (PI * arb(a.upper()) * qref).exp()
        smin = PI * arb(a.lower()) * arb(dqS_min) if dqS_min < 0 else PI * arb(a.upper()) * arb(dqS_min)
        taup = smin.exp() * tau / Zr
        s_tot = arb((s_span + (1 + taup).log()).upper())
        rho = arb((2 * (s_tot - 1 + (-s_tot).exp()) / (s_tot * s_tot)).lower())
        K4 = CS_F * sum(Xpp_F2) / 4
        coef = PI * PI * a * a * rho
        ok = False
        for eta in [arb(fmpq(1, 2 ** e)) for e in range(1, 9)]:
            T = [[M1[i][j] + coef * (1 - eta) * P0[i][j] - (coef * (1 / eta - 1) * K4 * R2 if i == j else 0) for j in range(5)] for i in range(5)]
            ok, piv = ldl_pd(T)
            if ok:
                break
        lam_mid = min(float(x.lower()) for x in piv) if ok else None
        if worst_rho is None or float(rho) < worst_rho:
            worst_rho = float(rho)
        if not ok and len(sys.argv) > 8:
            import json
            mid = lambda A: [[float(x.mid()) for x in r] for r in A]; rad = lambda A: [[float(x.rad()) for x in r] for r in A]
            json.dump({"M1m": mid(M1), "M1r": rad(M1), "P0m": mid(P0), "P0r": rad(P0), "coef": float(coef), "K4R2": float(K4 * R2)}, open(sys.argv[8], "w"))
            print("  DEBUG dumped to", sys.argv[8])
        if k == 0 or not ok or k == npieces - 1:
            print(f" piece {k}: a in [{float(a1):.12f}, {float(a2):.12f}] span s = {float(s_tot):.4f} rho = {float(rho):.4f} "
                  f"tau' = {float(taup.upper()):.2e} quartic = {float((coef * (1/eta - 1) * K4 * R2).upper()):.3e} "
                  f"LDL pivots > 0: {ok} (eta {float(eta)}) min pivot lower {lam_mid}")
        if not ok:
            print("FAILED"); sys.exit(1)
        worst_lam = lam_mid if worst_lam is None else min(worst_lam, lam_mid)
    print(f"W2 BASIN CERTIFIED: rep {rep}, box half-width {h}, a in [{float(alo)!r}, {float(ahi)!r}] ({npieces} pieces), "
          f"smallest pivot lower bound {worst_lam:.4e}, smallest rho {worst_rho:.4f}")
    print("BOX", rep, ",".join(repr(x) for x in lo + hi))

if __name__ == "__main__":
    main()
