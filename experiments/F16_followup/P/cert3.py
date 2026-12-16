"""cert2.py -- second-order (Hessian) certifier for axis A2 (H2e).  Arb only (python-flint 0.9.0).
   taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I cert2.py config.json out.json

Same claim as certify.py: for the scale beta, F(G) = max(log th_G(beta), log th_{G^-1}(beta)) - log th_FCC(beta) >= t
on every box of a cover of the reduced domain (cover bookkeeping identical: exact 2^-depth sum).

New box test (replaces the first-order mean value form).  For a finite set Z of integer vectors (one per +-pair) let
  f(p) = log(1 + 2 sum_{z in Z} exp(s_z)),  s_z = -pi beta m_z.G(p)   (<= log theta_G(beta), all terms positive),
  Phi = lam f_G + (1-lam) f_I <= max(f_G, f_I)  (G -> adj G = G^-1, det 1).
Taylor with Lagrange remainder at the exact dyadic centre p0 of the box (xi in the box):
  Phi(p) = Phi(p0) + grad Phi(p0).D + 1/2 D^T Hess Phi(xi) D,    D = p - p0,  |D_j| <= w_j/2.
Hess f(xi) = (pi beta)^2 A^T Cov A + sum_k u_k Gpp_k   (A = dG/dp, Gpp = d2G/dp2, u = grad_G f, Cov = covariance of the
vectors m_z under the class weights w_z = 2 e^{s_z}/T, z=0 included with m=0).
[Tier C lemma] If w_z >= wlo_z >= 0 then Cov_w >= C_lo (Loewner), C_lo = sum wlo m m^T - (sum wlo m)(sum wlo m)^T/sum wlo,
because v^T Cov_w v = min_c sum w_z (v.m_z - c)^2 >= min_c sum wlo_z (v.m_z - c)^2.  Hence
  Hess f(xi) >= M(xi) := (pi beta)^2 A(xi)^T C_lo A(xi) + sum u_k(xi) Gpp_k(xi)  (Loewner), M(xi) in M(box) (entrywise
Arb enclosure from 2-jets over the box).  So  D^T Hess D >= D^T M D.  Let M' = scaled by (w_i w_j/4), mid + radii:
  delta^T M' delta >= mu |delta|^2, mu = lambda_lb(mid) - maxrowsum(rad)  (lambda_lb certified by an Arb LDL^T test of mid - lambda I).
Then min over |delta_j|<=1 of  g'.delta + mu/2 |delta|^2  is separable and explicit (mu>0), else -sum|g'| + 5 mu/2.
Floats choose only: vectors kept, lam, split coordinate, lambda_lb candidates (the LDL test is in Arb).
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


def setup(cfg):
    global CFG
    ctx.prec = cfg.get('prec', 80)
    CFG = dict(cfg)
    CFG['beta_f'] = float(cfg['beta'])
    CFG['beta'] = arb(float(cfg['beta']))
    if 't_exact' in cfg:        # fix G2 (VERIFY_global_code.md): exact rational threshold, e.g. "3/10000"
        num, den = cfg['t_exact'].split('/')
        CFG['t'] = arb(int(num)) / int(den)
        CFG['t_exact_val'] = int(num) / int(den)
    else:
        CFG['t'] = arb(float(cfg['t']))
        CFG['t_exact_val'] = float(cfg['t'])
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
    CFG['thF'] = theta_fcc_upper(CFG['beta'])
    CFG['logF'] = CFG['thF'].log() + arb(cfg.get('fault', 0.0)) * (-1)   # fault>0 LOWERS the comparator (planted fault)
    CFG['cut'] = cfg.get('cut', 1e-10)
    CFG['c1'] = -PI * CFG['beta']


def theta_fcc_upper(beta, N=12):
    q = (-PI * beta * arb(2) ** (arb(-2) / 3)).exp()
    s3 = arb(1); s4 = arb(1)
    for n in range(1, N + 1):
        t = q ** (n * n)
        s3 += 2 * t
        s4 += 2 * ((-1) ** n) * t
    tail = q ** ((N + 1) ** 2) / (1 - q ** (2 * N + 3))
    e = arb(0).union(tail)
    th3 = s3 + 2 * e
    th4 = s4 + 2 * (arb(0) - e).union(e)
    return (th3 ** 3 + th4 ** 3) / 2


def select(Gf, beta_f, cut):
    thr = -math.log(cut) / (math.pi * beta_f)
    return [m for z, m in CFG['pool'] if sum(m[k] * Gf[k] for k in range(6)) <= thr]


def lse_point(Gc, sel):
    """log T and u = dlogT/dG at the (point) Gram entries Gc (6 arb)."""
    c1 = CFG['c1']
    S = arb(0); M = [arb(0)] * 6
    for m in sel:
        q = m[0] * Gc[0] + m[1] * Gc[1] + m[2] * Gc[2] + m[3] * Gc[3] + m[4] * Gc[4] + m[5] * Gc[5]
        e = (c1 * q).exp()
        S += e
        for k in range(6):
            if m[k]:
                M[k] += m[k] * e
    T = 1 + 2 * S
    return T.log(), [2 * c1 * M[k] / T for k in range(6)]


def hess_form(Gj, Gc, sel, w):
    """Entrywise Arb enclosure (5x5) of a Loewner lower bound M(box) of Hess f over the box; Gj = box 2-jets."""
    c1 = CFG['c1']
    es = []
    dev = [arb(0, w[j] / 2) for j in range(5)]          # D_j in [-w_j/2, w_j/2]
    for m in sel:
        # mean value form along the segment p0 -> p:  q_z(p) in q_z(p0) + sum_j (m.A_j)(box) D_j
        q = m[0] * Gc[0] + m[1] * Gc[1] + m[2] * Gc[2] + m[3] * Gc[3] + m[4] * Gc[4] + m[5] * Gc[5]
        for j in range(5):
            dq = sum((m[k] * Gj[k].g[j] for k in range(6) if m[k]), arb(0))
            q = q + dq * dev[j]
        es.append((c1 * q).exp())
    Tb = 1 + 2 * sum(es, arb(0))
    Thi = Tb.upper()
    # u over box (interval weights)
    u = [arb(0)] * 6
    wlo = []
    Wsum = (1 / Thi).lower()
    mu_lo = [arb(0)] * 6
    C = [[arb(0)] * 6 for _ in range(6)]
    for m, e in zip(sel, es):
        wz = 2 * e / Tb
        for k in range(6):
            if m[k]:
                u[k] += m[k] * wz
        wl = (2 * e.lower() / Thi).lower()
        if wl < 0:          # fix F2 (verifier 2026-12-14): the true weight is >= 0, so 0 is a valid lower weight
            wl = arb(0)
        wlo.append(wl)
        Wsum = Wsum + wl
        for k in range(6):
            if m[k]:
                mu_lo[k] += m[k] * wl
                for l in range(k, 6):
                    if m[l]:
                        C[k][l] += m[k] * m[l] * wl
    Wl = Wsum.lower()
    if not (Wl > 0):        # fix F2: the covariance lemma needs a positive total lower weight; else no Hessian bound
        BAD = arb(0, float('inf'))
        C = [[BAD] * 6 for _ in range(6)]
    else:
        for k in range(6):
            for l in range(k, 6):
                C[k][l] = C[k][l] - mu_lo[k] * mu_lo[l] / Wl
                C[l][k] = C[k][l]
    u = [c1 * x for x in u]
    A = [Gj[k].g for k in range(6)]               # 6x5
    CA = [[sum((C[k][l] * A[l][j] for l in range(6)), arb(0)) for j in range(5)] for k in range(6)]
    c12 = c1 * c1
    M = [[None] * 5 for _ in range(5)]
    for k, (i, j) in enumerate(PAIRS):
        s = sum((A[l][i] * CA[l][j] for l in range(6)), arb(0)) * c12
        for l in range(6):
            s = s + u[l] * Gj[l].h[k]
        M[i][j] = s; M[j][i] = s
    return M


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
    m0 = mu.lower()             # fix G1: this bound needs mu <= 0; any lower bound of mu clipped at 0 is valid
    if m0 > 0:
        m0 = arb(0)
    tot = sum((-x for x in ga), arb(0)) + 5 * m0 / 2
    return tot, mu_f


def process(box, want_lb=False):
    lo, hi = box
    # F16-P shortcut (not in upstream cert2.py): a box fully inside the box already proved closed at
    # t_local by the F8-A2 local certificate (runs/fix_local_6.84e-4_out.json, complete=True, 0 failed,
    # citing that file's own lemmas, not re-derived here) is closed with no further work, PROVIDED the
    # global target t does not exceed that local certificate's own t_local. This does not change the
    # meaning of "closed" (F_S(G) >= t for every G of the box): it is still true for every sub-box of the
    # already-proved box. want_lb (interval lower bound mode, used only by controls) is not short-circuited.
    excl = CFG.get('exclude_lo')
    if excl is not None and not want_lb:
        assert float(CFG['t_exact_val']) <= CFG['exclude_t'] + 1e-18, 'exclude box needs t <= its own t_local'
        exhi = CFG['exclude_hi']
        if all(lo[j] >= excl[j] and hi[j] <= exhi[j] for j in range(5)):
            return ('closed', None, -2.0)   # sentinel: closed via the excluded (already-proved) box, not via a lemma here
    pv = [arb((lo[j] + hi[j]) / 2, (hi[j] - lo[j]) / 2) for j in range(5)]
    ia, ib, ix, iy, iw = pv
    if CFG.get('use_order', False) and hi[1] < lo[0]:
        return ('infeasible', None, 0)
    if lo[2] > hi[0] / 2 or lo[3] > hi[0] / 2 or lo[4] > hi[1] / 2 or hi[4] < -hi[1] / 2:
        return ('infeasible', None, 0)
    if arb(lo[0]) * arb(lo[1]) ** 2 > CFG['ab2max']:
        return ('infeasible', None, 0)
    if CFG.get('minkowski3', False):
        for s1 in (1, -1):
            for s2 in (1, -1):
                if (ia + ib + 2 * (s1 * iy + s2 * iw + s1 * s2 * ix)) < 0:
                    return ('infeasible', None, 0)
    D = ia * ib - ix * ix
    w = [hi[j] - lo[j] for j in range(5)]
    if D > 0 and CFG.get('poisson1d', True):
        thr = CFG['thF'] * CFG['t'].exp()
        if (CFG['beta'] * ia) ** arb(-0.5) > thr or (CFG['beta'] * D) ** arb(-0.5) > thr:
            return ('closed', None, 0.0)
    if not (D > 0):
        return ('split', max(range(5), key=lambda j: w[j] / CFG['scale'][j]), None)
    Gb, Ib, _ = forms(pv, True)
    if CFG.get('use_order', False) and Gb[2].v < arb(lo[1]):
        return ('infeasible', None, 0)
    if arb(lo[0]) * arb(lo[1]) * Gb[2].v > CFG['abcmax']:
        return ('infeasible', None, 0)
    p0 = [(lo[j] + hi[j]) / 2 for j in range(5)]
    p0a = [arb(v) for v in p0]
    Gp, Ip, _ = forms(p0a, False)
    Gc = [x.v for x in Gp]; Ic = [x.v for x in Ip]
    Gf = [float(x.v.mid()) for x in Gp]; If = [float(x.v.mid()) for x in Ip]
    bf = CFG['beta_f']
    selG = select(Gf, bf, CFG['cut']); selI = select(If, bf, CFG['cut'])
    lG, u = lse_point(Gc, selG)
    lI, v = lse_point(Ic, selI)
    gG = [sum((u[k] * Gp[k].g[j] for k in range(6)), arb(0)) for j in range(5)]
    gI = [sum((v[k] * Ip[k].g[j] for k in range(6)), arb(0)) for j in range(5)]
    lGf = float(lG.mid()); lIf = float(lI.mid()); logF = float(CFG['logF'].mid())
    gGm = [float(x.mid()) for x in gG]; gIm = [float(x.mid()) for x in gI]
    nl = CFG.get('nlam', 8)
    best = None
    for k in range(nl + 1):
        lam = k / nl
        loss = sum(abs(lam * gGm[j] + (1 - lam) * gIm[j]) * w[j] / 2 for j in range(5))
        val = lam * lGf + (1 - lam) * lIf - logF - loss
        if best is None or val > best[0]:
            best = (val, lam)
    lamn = int(round(best[1] * nl))
    cand_lams = [lamn] if CFG.get('one_lam', True) else sorted(set([lamn, 0, nl // 2, nl]))
    MG = hess_form(Gb, Gc, selG, w) if lamn > 0 else None
    MI = hess_form(Ib, Ic, selI, w) if lamn < nl else None
    bestLB = None
    for ln in cand_lams:
        lam = arb(ln) / nl; mu = 1 - lam
        g = [lam * gG[j] + mu * gI[j] for j in range(5)]
        if ln == nl:
            Mb = MG
        elif ln == 0:
            Mb = MI
        else:
            Mb = [[lam * MG[i][j] + mu * MI[i][j] for j in range(5)] for i in range(5)]
        Q, mu_f = quad_lower(g, Mb, w)
        LB = lam * lG + mu * lI - CFG['logF'] + Q
        if bestLB is None or float(LB.mid()) > float(bestLB[0].mid()):
            bestLB = (LB, mu_f, g)
    LB, mu_f, g = bestLB
    if want_lb:
        return LB
    if LB > CFG['t']:
        return ('closed', None, float(LB.mid()))
    score = [float(g[j].abs_upper()) * w[j] for j in range(5)]
    d = max(range(5), key=lambda j: score[j] + (0 if mu_f > 0 else 0) + 1e-3 * w[j] / CFG['scale'][j])
    if CFG.get('split', 'grad') != 'grad':
        d = max(range(5), key=lambda j: w[j] / CFG['scale'][j])
    return ('split', d, float(LB.mid()))


def run_chunk(chunk):
    return [process(b) for b in chunk]


def main(cfgfile, outfile):
    cfg = json.load(open(cfgfile))
    import hashlib                       # fix G3: record the exact code that runs
    CODE_SHA = hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()
    print('cert2.py sha256', CODE_SHA, flush=True)
    setup(cfg)
    CFG['scale'] = [cfg['root_hi'][j] - cfg['root_lo'][j] for j in range(5)]
    CFG['abcmax'] = arb(cfg.get('abcmax', 3.65))
    CFG['ab2max'] = CFG['abcmax']
    a0 = arb(cfg['root_lo'][0])
    excl_ok = ((CFG['beta'] * a0) ** arb(-0.5)) > CFG['thF'] * CFG['t'].exp()
    print('analytic exclusion a<%g : %s' % (cfg['root_lo'][0], excl_ok), flush=True)
    assert excl_ok or cfg.get('local', False)
    print('theta_FCC upper =', CFG['thF'], ' logF used =', CFG['logF'], 'fault', cfg.get('fault', 0.0), flush=True)
    for v in list(cfg['root_lo']) + list(cfg['root_hi']):
        assert (v * 2 ** 20) == int(v * 2 ** 20), 'root coordinates must be multiples of 2^-20'
    assert cfg.get('minwidth', 2.0 ** -30) >= 2.0 ** -30
    frontier = [(tuple(cfg['root_lo']), tuple(cfg['root_hi']))]
    depth = 0
    leaves = {}
    stats = dict(closed=0, infeasible=0, evaluated=0, failed=0)
    t0 = time.time()
    nproc = cfg.get('nproc', 2)
    pool = Pool(nproc, initializer=setup_worker, initargs=(cfg,))
    maxdepth = cfg.get('maxdepth', 200); maxboxes = cfg.get('maxboxes', 10 ** 8)
    open_remaining = None
    openlist = None
    ckpt = cfg.get('checkpoint')          # per-level checkpoint (LL-7); boxes are dyadic, so JSON floats are exact
    t_prev = 0.0
    if ckpt and os.path.exists(ckpt):
        ck = json.load(open(ckpt))
        keep = lambda c: {k: v for k, v in c.items() if k not in ('maxboxes', 'checkpoint', 'nproc')}
        assert keep(ck['config']) == keep(cfg), 'checkpoint was written with a different configuration'
        frontier = [(tuple(lo), tuple(hi)) for lo, hi in ck['frontier']]
        depth = ck['depth']; stats = ck['stats']; t_prev = ck['seconds']
        leaves = {int(k): tuple(v) for k, v in ck['leaves'].items()}
        print('resumed from checkpoint at level %d, %d open boxes, %d evaluated' % (depth, len(frontier), stats['evaluated']), flush=True)
    t0 = time.time() - t_prev
    while frontier:
        n = len(frontier)
        cs = max(1, min(500, n // (nproc * 8) + 1))
        chunks = [frontier[i:i + cs] for i in range(0, n, cs)]
        res = []
        for r in pool.imap(run_chunk, chunks):
            res.extend(r)
        nxt = []
        c_cl = c_in = c_ex = 0
        for bx, (st, d, info) in zip(frontier, res):
            if st == 'closed':
                c_cl += 1
                if info == -2.0:
                    c_ex += 1
            elif st == 'infeasible':
                c_in += 1
            else:
                lo, hi = bx
                if hi[d] - lo[d] < cfg.get('minwidth', 2.0 ** -30):
                    stats['failed'] += 1
                    continue
                mid = (lo[d] + hi[d]) / 2
                h1 = list(hi); h1[d] = mid
                l2 = list(lo); l2[d] = mid
                nxt.append((lo, tuple(h1))); nxt.append((tuple(l2), hi))
        stats['closed'] += c_cl; stats['infeasible'] += c_in; stats['evaluated'] += n
        stats['excluded'] = stats.get('excluded', 0) + c_ex
        leaves[depth] = (c_cl, c_in)
        Dm_ = max(leaves)
        cov_ = sum((cl + inf) * 2 ** (Dm_ - d) for d, (cl, inf) in leaves.items())
        print('level %d: eval %d closed %d (excl %d) infeasible %d split %d  total %d  open_vol %.3e  %.0fs' % (
            depth, n, c_cl, c_ex, c_in, len(nxt) // 2, stats['evaluated'], 1 - cov_ / 2 ** Dm_, time.time() - t0), flush=True)
        frontier = nxt
        depth += 1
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
    open_vol = None
    if open_remaining is not None:
        # open boxes have mixed depth (they are leaves of the frontier): volume = 1 - covered/2^Dm exactly
        open_vol = 1 - covered / 2 ** Dm
    out = dict(config=cfg, stats=stats, depth_levels=Dm, coverage_exact=complete,
               covered_numerator=covered, covered_denominator=2 ** Dm, open_boxes=open_remaining,
               open_volume_fraction=open_vol, seconds=time.time() - t0,
               thFCC_upper=str(CFG['thF']), t=cfg['t'], t_exact=cfg.get('t_exact'), t_arb=str(CFG['t']), beta=cfg['beta'], code_sha256=CODE_SHA)
    if open_remaining is not None and cfg.get('dump_open'):
        step = max(1, len(frontier) // cfg['dump_open'])
        out['open_sample'] = [list(map(list, b)) for b in frontier[::step]]
    json.dump(out, open(outfile, 'w'), indent=1)
    print('RESULT complete=%s closed=%d infeasible=%d evaluated=%d failed=%d seconds=%.1f' % (
        complete, stats['closed'], stats['infeasible'], stats['evaluated'], stats['failed'], time.time() - t0))
    if open_remaining:
        print('open boxes at stop: %d  open volume fraction %.3e' % (open_remaining, open_vol))
    return complete


def setup_worker(cfg):
    setup(cfg)
    CFG['scale'] = [cfg['root_hi'][j] - cfg['root_lo'][j] for j in range(5)]
    CFG['abcmax'] = arb(cfg.get('abcmax', 3.65))
    CFG['ab2max'] = CFG['abcmax']


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
