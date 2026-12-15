"""cert_s1.py -- F10 seed S1: certify log(T_a(L) - 2) >= log(T_a(mcc) - 2) on the reduced domain (branch and bound
copied from F8_decisive/A2_phi3/cert2.py, original untouched; single objective, no lambda; joint (G, G^-1) covariance
lemma; F1/F2 fixes kept; per-level checkpoint; local boxes around the mcc representatives certified by an Arb
Loewner-PD Hessian of the TRUE function (finite sum + tail bound)).
   taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python -I cert_s1.py config.json out.json
Original cert2 docstring (Taylor test, covariance lemma) applies to quad_lower / lam_lower / ldl_ok verbatim.
"""
import json
import os, math, sys, time, itertools
from multiprocessing import Pool
from flint import arb, ctx

PI = arb.pi()
CFG = {}
PAIRS = [(i, j) for i in range(5) for j in range(i, 5)]
NP = len(PAIRS)
PIDX = {}
for k, (i, j) in enumerate(PAIRS):
    PIDX[(i, j)] = k; PIDX[(j, i)] = k


class J:
    __slots__ = ('v', 'g', 'h')

    def __init__(s, v, g, h):
        s.v = v; s.g = g; s.h = h


def jvar(i, val, order2=True):
    g = [arb(0)] * 5
    g = list(g); g[i] = arb(1)
    h = [arb(0)] * NP if order2 else None
    return J(val, g, h)


def jconst(val, order2=True):
    return J(val, [arb(0)] * 5, [arb(0)] * NP if order2 else None)


def jadd(x, y):
    return J(x.v + y.v, [a + b for a, b in zip(x.g, y.g)],
             None if x.h is None else [a + b for a, b in zip(x.h, y.h)])


def jsub(x, y):
    return J(x.v - y.v, [a - b for a, b in zip(x.g, y.g)],
             None if x.h is None else [a - b for a, b in zip(x.h, y.h)])


def jscal(x, s):
    return J(x.v * s, [a * s for a in x.g], None if x.h is None else [a * s for a in x.h])


def jmul(x, y):
    v = x.v * y.v
    g = [x.g[i] * y.v + x.v * y.g[i] for i in range(5)]
    if x.h is None:
        return J(v, g, None)
    h = [x.h[k] * y.v + x.g[i] * y.g[j] + x.g[j] * y.g[i] + x.v * y.h[k] for k, (i, j) in enumerate(PAIRS)]
    return J(v, g, h)


def jsq(x):
    r = jmul(x, x)
    r.v = x.v ** 2
    return r


def jinv(x):
    r = 1 / x.v
    r2 = r * r
    g = [-a * r2 for a in x.g]
    if x.h is None:
        return J(r, g, None)
    r3 = r2 * r
    h = [-x.h[k] * r2 + 2 * x.g[i] * x.g[j] * r3 for k, (i, j) in enumerate(PAIRS)]
    return J(r, g, h)


def jdiv(x, y):
    return jmul(x, jinv(y))


def forms(pv, order2):
    """pv: 5 arb values (box balls or exact point).  returns (Gj, Ij): 6 jets each, order (11,22,33,12,13,23)."""
    a, b, x, y, w = [jvar(i, pv[i], order2) for i in range(5)]
    one = jconst(arb(1), order2)
    D = jsub(jmul(a, b), jsq(x))
    N = jsub(jadd(jadd(one, jmul(a, jsq(w))), jmul(b, jsq(y))), jscal(jmul(jmul(x, y), w), 2))
    c = jdiv(N, D)
    G = [a, b, c, x, y, w]
    I = [jsub(jmul(b, c), jsq(w)), jsub(jmul(a, c), jsq(y)), D, jsub(jmul(y, w), jmul(x, c)),
         jsub(jmul(x, w), jmul(b, y)), jsub(jmul(x, y), jmul(a, w))]
    return G, I, D


# ---------------------------------------------------------------------------------------------------------------
# F10_S1 single-objective version.  Phi(p) = log(T_a(G) - 2) = log sum_{k} 2 exp(c1 q_k(p)),  c1 = -pi a,
# k runs over half of Z^3\{0} for G (q = z^T G z) and for I = G^-1 = adj G (det 1).  Joint 12-dim vectors:
# G side mt = (m, 0), I side mt = (0, m), m = (z1^2, z2^2, z3^2, 2z1z2, 2z1z3, 2z2z3).  A finite subset gives
# Phi_trunc <= Phi.  Hess Phi = c1^2 A^T Cov_w(mt) A + c1 sum_k w_k mt_k . Jpp  (A = 12x5 jacobian of (G, I)).
# ---------------------------------------------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arbtheta as AT


def setup(cfg):
    global CFG
    ctx.prec = cfg.get('prec', 80)
    CFG = dict(cfg)
    CFG['a_f'] = float(cfg['a'])
    CFG['A'] = arb(cfg['a'])                          # a is an exact dyadic (16)
    CFG['c1'] = -arb.pi() * CFG['A']               # pi at the working precision (module PI is 53-bit)
    R = cfg.get('R', 4)
    pool = []
    for z in itertools.product(range(-R, R + 1), repeat=3):
        if z == (0, 0, 0):
            continue
        first = next(c for c in z if c != 0)
        if first < 0:
            continue
        z1, z2, z3 = z
        pool.append((z, (z1 * z1, z2 * z2, z3 * z3, 2 * z1 * z2, 2 * z1 * z3, 2 * z2 * z3)))
    CFG['pool'] = pool
    CFG['R'] = R
    # comparator Phi* = log(2 (theta_mcc(a) - 1)) (mcc isodual), Arb with enclosed tails (H2 arbtheta, copied)
    p0 = ctx.prec; ctx.prec = 200
    th = AT.theta_m1(CFG['A'], *AT.LAT['mcc'])
    ctx.prec = p0
    CFG['phistar'] = (2 * th).log()
    CFG['target'] = CFG['phistar'] + arb(cfg.get('delta', 0.0)) - arb(cfg.get('fault', 0.0))   # NC: delta>0; PF: fault>0
    CFG['tup'] = arb(CFG['target'].upper())
    CFG['thr'] = -math.log(cfg.get('cut', 1e-12)) / (math.pi * CFG['a_f'])
    CFG['local'] = [(tuple(b['lo']), tuple(b['hi'])) for b in cfg.get('local_boxes', [])]


def select(Gf, If):
    """vectors (side, m) whose float q at the centre is within thr of the smallest one (relative cut)."""
    qs = []
    for z, m in CFG['pool']:
        qs.append((0, m, sum(m[k] * Gf[k] for k in range(6))))
        qs.append((1, m, sum(m[k] * If[k] for k in range(6))))
    qmin = min(q for _, _, q in qs)
    return [(s, m) for s, m, q in qs if q <= qmin + CFG['thr']]


def qval(side, m, Gc, Ic):
    X = Gc if side == 0 else Ic
    return m[0] * X[0] + m[1] * X[1] + m[2] * X[2] + m[3] * X[3] + m[4] * X[4] + m[5] * X[5]


def lse_point(Gc, Ic, sel):
    """Phi_trunc and U = dPhi/d(G,I) (12) at a point."""
    c1 = CFG['c1']
    S = arb(0); M = [arb(0)] * 12
    for side, m in sel:
        e = 2 * (c1 * qval(side, m, Gc, Ic)).exp()
        S += e
        for k in range(6):
            if m[k]:
                M[6 * side + k] += m[k] * e
    return S.log(), [c1 * M[k] / S for k in range(12)]


def q_box(side, m, Jb, Xc, dev):
    """mean value enclosure of q over the box: q(p0) + sum_j (m . dX/dp_j)(box) D_j."""
    q = qval(side, m, Xc[0], Xc[1])
    J = Jb[side]
    for j in range(5):
        dq = sum((m[k] * J[k].g[j] for k in range(6) if m[k]), arb(0))
        q = q + dq * dev[j]
    return q


def tail_bounds(Jb):
    """Upper bounds, over the box, of  St = sum_{|z|_inf > R} exp(c1 q)  (both sides, full Z^3) and
    Ht = sum_{|z|_inf > R} exp(c1 q) * 3|z|^2  (bounds |m.h| <= 3|z|^2 max|h|).  q >= lam |z|^2 with lam the Arb
    Gershgorin lower bound of the smallest eigenvalue; #{|z|_inf = n} <= 26 n^2, |z|^2 in [n^2, 3n^2];
    sum_{n >= R+1} 78 n^4 e^{-c n^2} <= 2 * 78 (R+1)^4 e^{-c (R+1)^2} if the term ratio is < 1/2."""
    St = arb(0); Ht = arb(0)
    glo = []; ghi = []
    for side in (0, 1):
        X = [x.v for x in Jb[side]]          # (11,22,33,12,13,23)
        rows = [(X[0], X[3], X[4]), (X[1], X[3], X[5]), (X[2], X[4], X[5])]
        lo_ = None; hi_ = None
        for d, o1, o2 in rows:
            g = arb(arb(d.lower() - o1.abs_upper() - o2.abs_upper()).lower())     # Gershgorin, lower
            u = arb(arb(d.abs_upper() + o1.abs_upper() + o2.abs_upper()).upper())  # Gershgorin, upper
            lo_ = g if lo_ is None or g < lo_ else lo_
            hi_ = u if hi_ is None or u > hi_ else hi_
        glo.append(lo_); ghi.append(hi_)
    for side in (0, 1):
        # lambda_min(X) >= Gershgorin lower bound, and = 1/lambda_max(X^-1) >= 1/Gershgorin upper of the other side
        lam = glo[side]
        alt = arb((1 / ghi[1 - side]).lower())
        if alt > lam:
            lam = alt
        if not (lam > 0):
            return None, None
        c = -CFG['c1'] * lam
        c = arb(c.lower())
        n0 = CFG['R'] + 1
        r = (arb(n0 + 1) / n0) ** 4 * (-c * (2 * n0 + 1)).exp()
        if not (r < arb(0.5)):
            return None, None
        h = 2 * 78 * arb(n0) ** 4 * (-c * n0 * n0).exp()
        St = St + h; Ht = Ht + h
    return arb(St.upper()), arb(Ht.upper())


def hess_form(Jb, Xc, sel, w, with_tail=False):
    """Entrywise Arb enclosure (5x5) of a Loewner lower bound of Hess Phi_trunc (with_tail=False) or of the TRUE
    Hess Phi (with_tail=True: sel must be the whole pool, tail weights bounded) over the box."""
    c1 = CFG['c1']
    dev = [arb(0, w[j] / 2) for j in range(5)]
    es = [2 * (c1 * q_box(s, m, Jb, Xc, dev)).exp() for s, m in sel]
    Sb = sum(es, arb(0))
    Hmax = arb(0)
    if with_tail:
        St, Ht = tail_bounds(Jb)
        if St is None:
            return None
        Sb = Sb + arb(0).union(St)            # S over the box: pool part + tail in [0, St]
    Shi = arb(Sb.upper()); Slo = arb(Sb.lower())
    if not (Slo > 0):
        return None
    U = [arb(0)] * 12
    Wsum = arb(0); mu_lo = [arb(0)] * 12
    C = [[arb(0)] * 12 for _ in range(12)]
    for (s, m), e in zip(sel, es):
        wz = e / Sb
        wl = arb((e.lower() / Shi).lower())
        if wl < 0:                     # F2
            wl = arb(0)
        Wsum = Wsum + wl
        idx = [6 * s + k for k in range(6) if m[k]]
        for k in idx:
            mk = m[k - 6 * s]
            U[k] += mk * wz
            mu_lo[k] += mk * wl
            for l in idx:
                if l >= k:
                    C[k][l] += mk * m[l - 6 * s] * wl
    Wl = arb(Wsum.lower())
    if not (Wl > 0):                   # F2
        return None
    for k in range(12):
        for l in range(k, 12):
            C[k][l] = C[k][l] - mu_lo[k] * mu_lo[l] / Wl
            C[l][k] = C[k][l]
    U = [c1 * x for x in U]
    A = [Jb[0][k].g for k in range(6)] + [Jb[1][k].g for k in range(6)]
    H = [Jb[0][k].h for k in range(6)] + [Jb[1][k].h for k in range(6)]
    if with_tail:
        # tail of the curvature term: |c1 sum_tail w (m.h)| <= |c1| Ht max|h| / Slo
        hmax = arb(0)
        for row in H:
            for x in row:
                xu = x.abs_upper()
                if xu > hmax:
                    hmax = arb(xu)
        tcurv = -c1 * Ht * hmax / Slo
        tcurv = arb(0, tcurv.upper())
    nz = [k for k in range(12) if any(not (C[k][l] == 0) for l in range(12))]
    CA = {k: [sum((C[k][l] * A[l][j] for l in nz), arb(0)) for j in range(5)] for k in nz}
    c12 = c1 * c1
    M = [[None] * 5 for _ in range(5)]
    for kk, (i, j) in enumerate(PAIRS):
        s_ = sum((A[l][i] * CA[l][j] for l in nz), arb(0)) * c12
        for l in range(12):
            s_ = s_ + U[l] * H[l][kk]
        if with_tail:
            s_ = s_ + tcurv
        M[i][j] = s_; M[j][i] = s_
    return M


def inside(box, B):
    lo, hi = box; Bl, Bh = B
    return all(lo[j] >= Bl[j] and hi[j] <= Bh[j] for j in range(5))


def meets_interior(box, B):
    lo, hi = box; Bl, Bh = B
    return all(lo[j] < Bh[j] and hi[j] > Bl[j] for j in range(5))


def local_test(box):
    """Hess Phi (true function) Loewner-PD on the whole box (Arb)."""
    lo, hi = box
    pv = [arb((lo[j] + hi[j]) / 2, (hi[j] - lo[j]) / 2) for j in range(5)]
    w = [hi[j] - lo[j] for j in range(5)]
    D = pv[0] * pv[1] - pv[2] * pv[2]
    if not (D > 0):
        return False, None
    Gb, Ib, _ = forms(pv, True)
    p0a = [arb((lo[j] + hi[j]) / 2) for j in range(5)]
    Gp, Ip, _ = forms(p0a, False)
    Xc = ([x.v for x in Gp], [x.v for x in Ip])
    sel = [(s, m) for z, m in CFG['pool'] for s in (0, 1)]
    M = hess_form((Gb, Ib), Xc, sel, w, with_tail=True)
    if M is None:
        return False, None
    Mid = [[None] * 5 for _ in range(5)]
    rho = arb(0)
    for i in range(5):
        r = arb(0)
        for j in range(5):
            Mid[i][j] = M[i][j].mid()
            r = r + M[i][j].rad()
        ru = r.abs_upper()
        if ru > rho:
            rho = arb(ru)
    lam = lam_lower(Mid)
    mu = lam - rho
    return bool(mu > 0), float(mu.mid())


def process(box):
    lo, hi = box
    w = [hi[j] - lo[j] for j in range(5)]
    widest = max(range(5), key=lambda j: w[j] / CFG['scale'][j])
    for B in CFG['local']:
        if inside(box, B):
            ok, mu = local_test(box)
            return ('local', None, mu) if ok else ('split', widest, None)
        if meets_interior(box, B):
            return ('split', widest, None)     # forced split until every cell is inside or outside B
    pv = [arb((lo[j] + hi[j]) / 2, (hi[j] - lo[j]) / 2) for j in range(5)]
    ia, ib, ix, iy, iw = pv
    if CFG.get('use_order', True) and hi[1] < lo[0]:
        return ('infeasible', None, 0)
    if lo[2] > hi[0] / 2 or lo[3] > hi[0] / 2 or lo[4] > hi[1] / 2 or hi[4] < -hi[1] / 2:
        return ('infeasible', None, 0)
    if arb(lo[0]) * arb(lo[1]) ** 2 > CFG['abcmax']:
        return ('infeasible', None, 0)
    if CFG.get('minkowski3', True):
        for s1 in (1, -1):
            for s2 in (1, -1):
                if (ia + ib + 2 * (s1 * iy + s2 * iw + s1 * s2 * ix)) < 0:
                    return ('infeasible', None, 0)
    D = ia * ib - ix * ix
    if not (D > 0):
        return ('split', widest, None)
    # zeroth order: the single vector e1 (q = g11) alone already gives Phi >= log 2 + c1 g11
    if arb(2).log() + CFG['c1'] * arb(hi[0]) > CFG['tup']:
        return ('closed', None, 0.0)
    Gb, Ib, _ = forms(pv, True)
    if CFG.get('use_order', True) and Gb[2].v < arb(lo[1]):
        return ('infeasible', None, 0)
    if arb(lo[0]) * arb(lo[1]) * Gb[2].v > CFG['abcmax']:
        return ('infeasible', None, 0)
    p0a = [arb((lo[j] + hi[j]) / 2) for j in range(5)]
    Gp, Ip, _ = forms(p0a, False)
    Gc = [x.v for x in Gp]; Ic = [x.v for x in Ip]
    Gf = [float(x.mid()) for x in Gc]; If = [float(x.mid()) for x in Ic]
    sel = select(Gf, If)
    Xc = (Gc, Ic)
    # zeroth order interval test (mean value form of every q)
    dev = [arb(0, w[j] / 2) for j in range(5)]
    S0 = arb(0)
    for s, m in sel:
        S0 = S0 + arb((2 * (CFG['c1'] * q_box(s, m, (Gb, Ib), Xc, dev)).exp()).lower())
    if S0 > 0 and S0.log() > CFG['tup']:
        return ('closed', None, float(S0.log().mid()))
    lP, U = lse_point(Gc, Ic, sel)
    g = [sum((U[k] * Gp[k].g[j] for k in range(6)), arb(0)) + sum((U[6 + k] * Ip[k].g[j] for k in range(6)), arb(0))
         for j in range(5)]
    M = hess_form((Gb, Ib), Xc, sel, w)
    if M is None:
        return ('split', widest, None)
    Q, mu_f = quad_lower(g, M, w)
    LB = lP + Q
    if LB > CFG['tup']:
        return ('closed', None, float(LB.mid()))
    score = [float(g[j].abs_upper()) * w[j] for j in range(5)]
    d = max(range(5), key=lambda j: score[j] + 1e-3 * w[j] / CFG['scale'][j])
    if CFG.get('split', 'grad') != 'grad':
        d = widest
    return ('split', d, float(LB.mid()))


def ldl_ok(Mf, lam):
    """Arb test: Mf (5x5 arb exact) - lam I positive definite (all pivots > 0)."""
    n = 5
    L = [[arb(0)] * n for _ in range(n)]
    d = [arb(0)] * n
    for k in range(n):
        s = Mf[k][k] - lam
        for j in range(k):
            s = s - L[k][j] * L[k][j] * d[j]
        if not (s > 0):
            return False
        d[k] = s
        for i in range(k + 1, n):
            t = Mf[i][k]
            for j in range(k):
                t = t - L[i][j] * L[k][j] * d[j]
            L[i][k] = t / s
    return True


def float_chol_ok(Af, lam):
    n = 5
    L = [[0.0] * n for _ in range(n)]
    for k in range(n):
        s = Af[k][k] - lam - sum(L[k][j] ** 2 for j in range(k))
        if s <= 0:
            return False
        L[k][k] = math.sqrt(s)
        for i in range(k + 1, n):
            L[i][k] = (Af[i][k] - sum(L[i][j] * L[k][j] for j in range(k))) / L[k][k]
    return True


def lam_lower(Mid):
    """certified lower bound of lambda_min(Mid) (Mid: 5x5 exact arb).  float bisection proposes, Arb LDL certifies."""
    Af = [[float(Mid[i][j]) for j in range(5)] for i in range(5)]
    hi = max(Af[i][i] for i in range(5)); lo = -sum(abs(Af[i][j]) for i in range(5) for j in range(5)) - 1e-30
    if lo == 0:
        lo = -1e-30
    for _ in range(40):
        mid = (lo + hi) / 2
        if float_chol_ok(Af, mid):
            lo = mid
        else:
            hi = mid
    cand = lo
    for sh in (1e-9, 1e-7, 1e-5, 1e-3, 1e-2, 1e-1):
        lam = cand - sh * (abs(cand) + 1e-12)
        if ldl_ok(Mid, arb(lam)):
            return arb(lam)
    # Gershgorin fallback, in Arb (fix F1, verifier 2026-12-14: the earlier version used floats)
    gs = [Mid[i][i] - sum((Mid[i][j].abs_upper() for j in range(5) if j != i), arb(0)) for i in range(5)]
    m = gs[0].lower()
    for x in gs[1:]:
        xl = x.lower()          # exact Arb points: the comparison is exact
        if xl < m:
            m = xl
    return m


def quad_lower(g, Mbox, w):
    """certified lower bound of min_{|D_j|<=w_j/2} g.D + 1/2 D^T M D over M in Mbox (Loewner-lower enclosure)."""
    ga = [g[j].abs_upper() * (w[j] / 2) for j in range(5)]
    Mp = [[Mbox[i][j] * (arb(w[i]) * arb(w[j]) / 4) for j in range(5)] for i in range(5)]
    Mid = [[None] * 5 for _ in range(5)]
    rho = arb(0)
    for i in range(5):
        r = arb(0)
        for j in range(5):
            S = (Mp[i][j] + Mp[j][i]) / 2
            Mid[i][j] = S.mid()
            r = r + S.rad()
        ru = r.abs_upper()
        if ru > rho:
            rho = ru
    lam = lam_lower(Mid)
    mu = lam - rho
    mu_f = float(mu)
    if mu_f > 0 and mu > 0:
        tot = arb(0)
        for j in range(5):
            if ga[j] >= mu:
                tot = tot - ga[j] + mu / 2
            else:
                tot = tot - ga[j] * ga[j] / (2 * mu)
        return tot, mu_f
    tot = sum((-x for x in ga), arb(0)) + 5 * mu / 2
    return tot, mu_f


def run_chunk(chunk):
    return [process(b) for b in chunk]


def setup_worker(cfg):
    setup(cfg)
    CFG['scale'] = [cfg['root_hi'][j] - cfg['root_lo'][j] for j in range(5)]
    CFG['abcmax'] = arb(cfg.get('abcmax', 3.65))


def main(cfgfile, outfile):
    cfg = json.load(open(cfgfile))
    setup_worker(cfg)
    x0 = arb(cfg['root_lo'][0])
    # analytic exclusion g11 < x0:  Phi >= log 2 + c1 g11 > log 2 + c1 x0  (vector e1 alone)
    excl_ok = (arb(2).log() + CFG['c1'] * x0) > CFG['tup']
    print('Phi* =', CFG['phistar'], ' target used =', CFG['target'], ' delta', cfg.get('delta', 0), 'fault', cfg.get('fault', 0))
    print('analytic exclusion g11 < %g : %s' % (cfg['root_lo'][0], excl_ok), flush=True)
    assert excl_ok or cfg.get('local_root', False)   # controls on a small root box make no claim about g11 < root_lo
    for v in list(cfg['root_lo']) + list(cfg['root_hi']):
        assert (v * 2 ** 20) == int(v * 2 ** 20), 'root coordinates must be multiples of 2^-20'
    frontier = [(tuple(cfg['root_lo']), tuple(cfg['root_hi']))]
    depth = 0; leaves = {}
    stats = dict(closed=0, infeasible=0, local=0, evaluated=0, failed=0)
    nproc = cfg.get('nproc', 2)
    pool = Pool(nproc, initializer=setup_worker, initargs=(cfg,))
    maxdepth = cfg.get('maxdepth', 200); maxboxes = cfg.get('maxboxes', 10 ** 8)
    open_remaining = None
    ckpt = cfg.get('checkpoint'); t_prev = 0.0
    if ckpt and os.path.exists(ckpt):
        ck = json.load(open(ckpt))
        keep = lambda c: {k: v for k, v in c.items() if k not in ('maxboxes', 'checkpoint', 'nproc', 'maxdepth')}
        assert keep(ck['config']) == keep(cfg), 'checkpoint was written with a different configuration'
        frontier = [(tuple(lo), tuple(hi)) for lo, hi in ck['frontier']]
        depth = ck['depth']; stats = ck['stats']; t_prev = ck['seconds']
        leaves = {int(k): tuple(v) for k, v in ck['leaves'].items()}
        print('resumed at level %d, %d open boxes' % (depth, len(frontier)), flush=True)
    t0 = time.time() - t_prev
    minloc = None
    while frontier:
        n = len(frontier)
        cs = max(1, min(200, n // (nproc * 8) + 1))
        chunks = [frontier[i:i + cs] for i in range(0, n, cs)]
        res = []
        for r in pool.imap(run_chunk, chunks):
            res.extend(r)
        nxt = []; c_cl = c_in = c_lo = 0
        for bx, (st, d, info) in zip(frontier, res):
            if st == 'closed':
                c_cl += 1
            elif st == 'infeasible':
                c_in += 1
            elif st == 'local':
                c_lo += 1
                minloc = info if minloc is None else min(minloc, info)
            else:
                lo, hi = bx
                if hi[d] - lo[d] < cfg.get('minwidth', 2.0 ** -30):
                    stats['failed'] += 1
                    continue
                mid = (lo[d] + hi[d]) / 2
                h1 = list(hi); h1[d] = mid
                l2 = list(lo); l2[d] = mid
                nxt.append((lo, tuple(h1))); nxt.append((tuple(l2), hi))
        stats['closed'] += c_cl; stats['infeasible'] += c_in; stats['local'] += c_lo; stats['evaluated'] += n
        leaves[depth] = (c_cl + c_lo, c_in)
        Dm_ = max(leaves)
        cov_ = sum((cl + inf) * 2 ** (Dm_ - d) for d, (cl, inf) in leaves.items())
        print('level %d: eval %d closed %d infeasible %d local %d split %d  total %d  open_vol %.3e  %.0fs' % (
            depth, n, c_cl, c_in, c_lo, len(nxt) // 2, stats['evaluated'], 1 - cov_ / 2 ** Dm_, time.time() - t0), flush=True)
        frontier = nxt; depth += 1
        if ckpt:
            tmp = ckpt + '.tmp'
            json.dump(dict(config=cfg, depth=depth, stats=stats, leaves={str(k): list(v) for k, v in leaves.items()},
                           seconds=time.time() - t0, frontier=[[list(lo), list(hi)] for lo, hi in frontier]), open(tmp, 'w'))
            os.replace(tmp, ckpt)
        if stats['evaluated'] > maxboxes or depth > maxdepth:
            open_remaining = len(frontier)
            print('STOP: cap reached; open boxes', open_remaining, flush=True)
            break
    Dm = max(leaves) if leaves else 0
    covered = sum((cl + inf) * 2 ** (Dm - d) for d, (cl, inf) in leaves.items())
    complete = (open_remaining is None and stats['failed'] == 0 and covered == 2 ** Dm)
    open_vol = 1 - covered / 2 ** Dm
    out = dict(config=cfg, stats=stats, depth_levels=Dm, coverage_exact=complete, covered_numerator=covered,
               covered_denominator=2 ** Dm, open_boxes=open_remaining, open_volume_fraction=open_vol,
               seconds=time.time() - t0, phistar=str(CFG['phistar']), target=str(CFG['target']), min_local_mu=minloc)
    if open_remaining:
        step = max(1, len(frontier) // cfg.get('dump_open', 200))
        out['open_sample'] = [list(map(list, b)) for b in frontier[::step]]
    json.dump(out, open(outfile, 'w'), indent=1)
    print('RESULT complete=%s closed=%d infeasible=%d local=%d evaluated=%d failed=%d seconds=%.1f open_vol=%.3e' % (
        complete, stats['closed'], stats['infeasible'], stats['local'], stats['evaluated'], stats['failed'],
        time.time() - t0, open_vol))
    return complete


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main(sys.argv[1], sys.argv[2])
