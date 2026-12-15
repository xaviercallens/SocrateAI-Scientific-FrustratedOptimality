"""Machine-interval certificate of the far zone (float64, every operation rounded to nearest then widened by one
ulp outward; exp bounded below by (1 + x/2^20)^(2^20); cube roots checked by cubing). NOT Arb: tier "B*".
An Arb re-check of a random sample of leaves is done by audit_far.py.
Re-checks every leaf of far_bb.py with code written independently of the producer's bounds, and the exact coverage
of the root box by the bisection tree.
usage: cert_far.py far.npz EPS0_UPPER
"""
import sys, os, math, time, itertools
import numpy as np
dn = lambda x: np.nextafter(x, -np.inf)
up = lambda x: np.nextafter(x, np.inf)

class RI:
    __slots__ = ("lo", "hi")
    def __init__(s, lo, hi=None):
        s.lo = np.asarray(lo, dtype=float); s.hi = s.lo if hi is None else np.asarray(hi, dtype=float)
    def __add__(s, o):
        o = o if isinstance(o, RI) else RI(o)
        return RI(dn(s.lo + o.lo), up(s.hi + o.hi))
    __radd__ = __add__
    def __neg__(s): return RI(-s.hi, -s.lo)
    def __sub__(s, o):
        o = o if isinstance(o, RI) else RI(o)
        return RI(dn(s.lo - o.hi), up(s.hi - o.lo))
    def __rsub__(s, o): return RI(o) - s
    def __mul__(s, o):
        o = o if isinstance(o, RI) else RI(o)
        a, b, c, d = s.lo * o.lo, s.lo * o.hi, s.hi * o.lo, s.hi * o.hi
        return RI(dn(np.minimum(np.minimum(a, b), np.minimum(c, d))), up(np.maximum(np.maximum(a, b), np.maximum(c, d))))
    __rmul__ = __mul__
    def sq(s): return s * s
    def amax(s): return np.maximum(np.abs(s.lo), np.abs(s.hi))

def wide(x, k=4):
    lo = hi = x
    for _ in range(k): lo, hi = dn(lo), up(hi)
    return RI(lo, hi)

# constants with checked enclosures
SQ2 = wide(math.sqrt(2.0)); assert (SQ2 * SQ2).lo <= 2 <= (SQ2 * SQ2).hi and SQ2.lo ** 2 < 2 < SQ2.hi ** 2
N0 = (SQ2 + 1.0) * 0.5
PI = wide(math.pi, 2)                                   # math.pi is the float nearest to pi
R4 = wide(2 ** -0.25)                                   # 2^(-1/4) = 1/a
assert dn(dn(R4.lo ** 2) ** 2) < 0.5 < up(up(R4.hi ** 2) ** 2) and up(up(R4.lo ** 2) ** 2) < 0.5 < dn(dn(R4.hi ** 2) ** 2)
R2 = wide(math.sqrt(0.5)); assert up(R2.lo ** 2) < 0.5 < dn(R2.hi ** 2)     # 1/c
CMi = RI(dn(36.0 / up(PI.hi ** 2)), up(36.0 / dn(PI.lo ** 2)))             # (6/pi)^2
P_ = (2.0 - SQ2) * 0.25
SCALE = [P_, SQ2 * 0.25, SQ2 * 0.5, R4, R4]

def vec_list(n):
    out = []
    for z in itertools.product(range(-n, n + 1), repeat=3):
        if z == (0, 0, 0): continue
        if [c for c in z if c != 0][0] < 0: continue
        if math.gcd(math.gcd(abs(z[0]), abs(z[1])), abs(z[2])) != 1: continue
        out.append(z)
    return out

def box(lo, hi): return [RI(lo[:, i], hi[:, i]) for i in range(5)]

def det_adj(g):
    g22, g33, g12, g13, g23 = g
    D = g22 * g33 + 2.0 * (g12 * g13 * g23) - g23.sq() - g22 * g13.sq() - g33 * g12.sq()
    A = {(0, 0): g22 * g33 - g23.sq(), (1, 1): g33 - g13.sq(), (2, 2): g22 - g12.sq(),
         (0, 1): g13 * g23 - g12 * g33, (0, 2): g12 * g23 - g13 * g22, (1, 2): g12 * g13 - g23}
    return D, A

def check_infeasible(lo, hi):
    g = box(lo, hi); g22, g33, g12, g13, g23 = g
    D, A = det_adj(g)
    ok = g33.hi < g22.lo
    g23min = np.where((g23.lo <= 0) & (g23.hi >= 0), 0.0, np.minimum(np.abs(g23.lo), np.abs(g23.hi)))
    ok |= g23min > g22.hi * 0.5
    ok |= dn(g22.lo * g33.lo) > up(CMi.hi * D.hi)
    for s1 in (1.0, -1.0):
        for s2 in (1.0, -1.0):
            m3 = g22 + (2.0 * s1) * g13 + (2.0 * s2) * g23 + (2.0 * s1 * s2) * g12 + 1.0
            ok |= m3.hi < 0
    return ok

def exp_lower(x):
    """lower bound of exp(x) for an array of floats x > -2^19: (1 + x/n)^n <= e^x, n = 2^20."""
    y = dn(1.0 + x / 1048576.0)                 # x / 2^20 is exact
    assert (y > 0.5).all()
    for _ in range(20): y = dn(y * y)
    return y

def check_far(lo, hi, t0, eps_up, VP, VD):
    n = len(lo); g = box(lo, hi); g22, g33, g12, g13, g23 = g
    D, A = det_adj(g)
    c = (lo + hi) / 2
    dl = up(np.maximum(hi - c, c - lo))
    gc = [RI(c[:, i]) for i in range(5)]
    Dc, _ = det_adj(gc)
    slack = up(A[(1, 1)].amax() * dl[:, 0]) + up(A[(2, 2)].amax() * dl[:, 1])
    for (ab, i) in (((0, 1), 2), ((0, 2), 3), ((1, 2), 4)):
        slack = up(slack + up(2 * A[ab].amax() * dl[:, i]))
    Dlo = np.maximum(D.lo, dn(Dc.lo - up(slack)))
    good = Dlo > 1e-3
    Dlo = np.where(good, Dlo, 1.0)
    cb = np.cbrt(Dlo) * (1 - 1e-14)
    assert (up(up(cb * cb) * cb) <= Dlo).all()              # cb <= Dlo^(1/3)
    cb2 = dn(cb * cb)
    qs = []
    one = RI(np.ones(n))
    for v in VP:                                             # primal: numerator is affine in the box coordinates
        num = one * float(v[0] ** 2) + g22 * float(v[1] ** 2) + g33 * float(v[2] ** 2) + g12 * float(2 * v[0] * v[1]) + g13 * float(2 * v[0] * v[2]) + g23 * float(2 * v[1] * v[2])
        qs.append(up(num.hi / cb))
    g22c, g33c, g12c, g13c, g23c = gc
    Ac = det_adj(gc)[1]
    for w in VD:                                             # dual: mean-value form of w^T adj(G) w
        w1, w2, w3 = (float(x) for x in w)
        Pc = (Ac[(0, 0)] * (w1 * w1) + Ac[(1, 1)] * (w2 * w2) + Ac[(2, 2)] * (w3 * w3) + Ac[(0, 1)] * (2 * w1 * w2) + Ac[(0, 2)] * (2 * w1 * w3) + Ac[(1, 2)] * (2 * w2 * w3))
        grads = [g33 * (w1 * w1) + (w3 * w3) - g13 * (2 * w1 * w3),
                 g22 * (w1 * w1) + (w2 * w2) - g12 * (2 * w1 * w2),
                 g12 * (-2 * w3 * w3) - g33 * (2 * w1 * w2) + g23 * (2 * w1 * w3) + g13 * (2 * w2 * w3),
                 g13 * (-2 * w2 * w2) + g23 * (2 * w1 * w2) - g22 * (2 * w1 * w3) + g12 * (2 * w2 * w3),
                 g23 * (-2 * w1 * w1) + g13 * (2 * w1 * w2) + g12 * (2 * w1 * w3) - (2 * w2 * w3)]
        numhi = Pc.hi
        for i in range(5): numhi = up(numhi + up(grads[i].amax() * dl[:, i]))
        qs.append(up(numhi / cb2))
    q = np.sort(np.stack(qs, axis=1), axis=1)[:, :8]
    E = dn(N0.lo - q)
    x = dn(np.where(E >= 0, t0.lo, t0.hi) * E)
    x = np.maximum(x, -700.0)
    tot = np.zeros(n)
    for j in range(8): tot = dn(tot + exp_lower(x[:, j]))
    return good & (tot * 0.125 > up(1.0 + eps_up) * (1 + 1e-12))

def check_chart(lo, hi, t0, Us, Zbox):
    n = len(lo); g = box(lo, hi); g22, g33, g12, g13, g23 = g
    one = RI(np.ones(n))
    G = {(0, 0): one, (1, 1): g22, (2, 2): g33, (0, 1): g12, (0, 2): g13, (1, 2): g23}
    B0inv = [[R4, 0.0, 0.0], [0.0, R4, 0.0], [-R2, -R2, 2.0 * R2]]        # inverse of [[a,0,0],[0,a,0],[a/2,a/2,c/2]]
    okall = np.zeros(n, dtype=bool)
    for U in Us:
        Ui = np.round(np.linalg.inv(U)).astype(int)
        assert (Ui @ U == np.eye(3, dtype=int)).all()                    # exact integer inverse: U is unimodular
        # C = (U B0)^{-1} = B0^{-1} U^{-1}
        C = [[sum((B0inv[i][m] * float(Ui[m][j]) for m in range(3)), RI(0.0)) for j in range(3)] for i in range(3)]
        K = {}
        for i in range(3):
            for j in range(i, 3):
                s = RI(np.zeros(n))
                for a in range(3):
                    s = s + (C[i][a] * C[j][a]) * G[(a, a)]
                    for b in range(a + 1, 3):
                        s = s + (C[i][a] * C[j][b] + C[i][b] * C[j][a]) * G[(a, b)]
                K[(i, j)] = N0 * s - (1.0 if i == j else 0.0)
        k2 = np.zeros(n)
        for (i, j), v in K.items(): k2 = up(k2 + up(v.amax() ** 2) * (1 if i == j else 2))
        k = up(np.sqrt(k2))
        good = k < 0.5
        kk = np.where(good, k, 0.0)
        rem = up(up(kk * kk) / dn(2 * dn(1 - kk)))
        Tm = up((2.0 * K[(2, 2)] - K[(0, 0)] - K[(1, 1)]).amax() / 3.0) + rem
        Dm = (K[(0, 0)] - K[(1, 1)]).amax() + 2 * rem
        cm = [up(Tm), up(Dm), up(K[(0, 1)].amax() + rem), up(K[(0, 2)].amax() + rem), up(K[(1, 2)].amax() + rem)]
        ins = good.copy()
        for i in range(5):
            ins &= up(up(t0.hi * SCALE[i].hi) * cm[i]) <= Zbox[i]
        okall |= ins
    return okall

def coverage(lo, hi, root_lo, root_hi):
    """exact: replay the bisection tree from the root (split = first coordinate of maximal width)."""
    rows = np.ascontiguousarray(np.concatenate([lo, hi], axis=1))
    key = rows.view([('', rows.dtype)] * 10).ravel()
    assert len(np.unique(key)) == len(key)
    cl, ch = root_lo[None, :].copy(), root_hi[None, :].copy()
    used = 0
    while len(cl):
        r = np.ascontiguousarray(np.concatenate([cl, ch], axis=1)).view([('', rows.dtype)] * 10).ravel()
        isleaf = np.isin(r, key)
        used += int(isleaf.sum())
        cl, ch = cl[~isleaf], ch[~isleaf]
        if not len(cl): break
        wd = ch - cl
        if wd.max(axis=1).min() < 1e-9: return False, used
        j = np.argmax(wd, axis=1); idx = np.arange(len(cl)); mid = (cl[idx, j] + ch[idx, j]) / 2
        l2, h2 = cl.copy(), ch.copy(); ch[idx, j] = mid; l2[idx, j] = mid
        cl = np.concatenate([cl, l2]); ch = np.concatenate([ch, h2])
    return used == len(lo), used

def main():
    d = np.load(sys.argv[1]); lo, hi, code = d["lo"], d["hi"], d["code"]
    eps_up = float(sys.argv[2])
    a0 = float(d["a0"]); assert a0 == int(a0) and int(d["open"]) == 0
    t0 = PI * a0
    Zbox = [float(d["Zt"])] + [float(d["Zp"])] * 4
    ts = time.time()
    ok = np.zeros(len(lo), dtype=bool)
    VP, VD = vec_list(1), vec_list(2)
    for cd, fn in ((1, lambda l, h: check_infeasible(l, h)), (2, lambda l, h: check_far(l, h, t0, eps_up, VP, VD))):
        idx = np.where(code == cd)[0]
        for i in range(0, len(idx), 50000):
            ii = idx[i:i + 50000]; ok[ii] = fn(lo[ii], hi[ii])
        print(f"code {cd}: {len(idx)} leaves, failures {int((~ok[idx]).sum())}, {time.time() - ts:.0f}s", flush=True)
    idx = np.where(code == 3)[0]
    Us = np.load(sys.argv[1].replace(".npz", "_charts.npy"))
    for U in Us: assert abs(round(np.linalg.det(U))) == 1
    for i in range(0, len(idx), 50000):
        ii = idx[i:i + 50000]; ok[ii] = check_chart(lo[ii], hi[ii], t0, Us, Zbox)
    print(f"code 3: {len(idx)} leaves, failures {int((~ok[idx]).sum())}, {time.time() - ts:.0f}s", flush=True)
    # root box must contain every reduced form with det <= Dmax
    gam = up(math.log(up(8 * up(1 + eps_up))) * (1 + 1e-15)) / t0.lo
    Dmax = up(1 / dn(dn(N0.lo - up(gam)) ** 3 * (1 - 1e-15)))
    r_lo, r_hi = d["root_lo"], d["root_hi"]
    root_ok = (r_hi[0] ** 2 >= up(CMi.hi * Dmax)) and (r_hi[1] >= up(CMi.hi * Dmax)) and r_hi[2] == 0.5 and r_hi[3] == 0.5 and r_hi[4] >= r_hi[0] / 2 and r_lo[4] <= -r_hi[0] / 2 \
        and r_lo[0] == 1 and r_lo[1] == 1 and r_lo[2] == 0 and r_lo[3] == 0
    print(f"gamma0 <= {gam:.6f}, Dmax <= {Dmax:.6f}, root box hi = {r_hi}, contains the reduced domain with det <= Dmax: {root_ok}")
    cov, used = coverage(lo, hi, r_lo, r_hi)
    print(f"coverage of the root box by the bisection tree: {cov} ({used} of {len(lo)} leaves used), {time.time() - ts:.0f}s")
    allok = bool(ok.all()) and cov and root_ok
    print("FAR CERTIFICATE (machine intervals)", "PASSED" if allok else "FAILED", f"for a0 = {int(a0)}; leaves {len(lo)} = infeasible {int((code == 1).sum())} + far {int((code == 2).sum())} + near-chart {int((code == 3).sum())}")

if __name__ == "__main__":
    main()
