"""Certifier for axis A2: Phi_3 >= t  (Arb, python-flint 0.9.0).  Run:
   taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I certify.py config.json out.json

Claim certified (see CERTIFICATE.md): for the scale beta (config "beta", an exact binary double),
   F(G) := max( log theta_G(beta), log theta_{G^-1}(beta) ) - log theta_FCC(beta)  >= t
for EVERY positive definite 3x3 Gram matrix G of determinant 1 whose reduced parameters
p = (a,b,g12,g13,g23) lie in the root box (a superset of the Minkowski/successive-minima domain),
plus the analytic exclusion of a < root_lo[0].  All inclusion tests are Arb ball tests (a > b is True
only if every point of ball a exceeds every point of ball b).  Floats are used ONLY to choose
(i) which integer vectors to keep, (ii) the weight lambda, (iii) the split coordinate: all heuristics,
any choice is valid, none enters the proof.

Box test (convexity of log-sum-exp + mean value form):
  for any PD G0:  log theta_G >= log T_Z(G) >= log T_Z(G0) + u.(G-G0)  (u = gradient, all terms positive).
  Phi_lam(p) = lam f_G(p) + (1-lam) f_I(p) <= max(f_G,f_I), lam in [0,1] dyadic;
  Phi_lam(p) >= lam lG0 + (1-lam) lI0 - logTh_FCC + H(p) - H(p0),   H = lam u.G(p) + (1-lam) v.adj(G)(p);
  H(p)-H(p0) in sum_j dH/dp_j (box) (p_j - p0_j)   (mean value theorem on the convex box, D>0 on box).
"""
import json, math, sys, time, itertools
from multiprocessing import Pool
from flint import arb, ctx

PI = arb.pi()
CFG = {}


def A(x):
    return arb(x)


def setup(cfg):
    global CFG
    ctx.prec = cfg.get('prec', 96)
    CFG = dict(cfg)
    CFG['beta_f'] = float(cfg['beta'])
    CFG['beta'] = arb(float(cfg['beta']))           # exact double
    CFG['t'] = arb(float(cfg['t']))
    R = cfg.get('R', 4)
    pool = []
    for z in itertools.product(range(-R, R + 1), repeat=3):
        if z == (0, 0, 0):
            continue
        # one representative per +-z pair
        first = next(c for c in z if c != 0)
        if first < 0:
            continue
        z1, z2, z3 = z
        pool.append((z, (z1 * z1, z2 * z2, z3 * z3, 2 * z1 * z2, 2 * z1 * z3, 2 * z2 * z3)))
    CFG['pool'] = pool
    CFG['thF'] = theta_fcc_upper(CFG['beta'])
    CFG['logF'] = CFG['thF'].log()
    CFG['cut'] = cfg.get('cut', 1e-11)


def theta_fcc_upper(beta, N=12):
    """theta_FCC(beta) = (th3(q)^3 + th4(q)^3)/2, q = exp(-pi beta 2^(-2/3)); covolume-1 FCC = 2^(-1/3) D3.
    Tail: sum_{n>N} q^(n^2) <= q^((N+1)^2) / (1 - q^(2N+3))  (since (N+1+k)^2 >= (N+1)^2 + k(2N+3))."""
    q = (-PI * beta * arb(2) ** (arb(-2) / 3)).exp()
    s3 = arb(1); s4 = arb(1)
    for n in range(1, N + 1):
        t = q ** (n * n)
        s3 += 2 * t
        s4 += 2 * ((-1) ** n) * t
    tail = q ** ((N + 1) ** 2) / (1 - q ** (2 * N + 3))
    e = arb(0).union(tail)  # ball containing [0, tail bound]
    # th3 in s3 + 2*[0,tail]; th4 in s4 + 2*[-tail,tail]
    th3 = s3 + 2 * e
    th4 = s4 + 2 * (arb(0) - e).union(e)
    return (th3 ** 3 + th4 ** 3) / 2


def center_forms(p0):
    a, b, x, y, w = [arb(v) for v in p0]
    D = a * b - x * x
    N = 1 + a * w * w + b * y * y - 2 * x * y * w
    c = N / D
    G = (a, b, c, x, y, w)
    I = (b * c - w * w, a * c - y * y, D, y * w - x * c, x * w - b * y, x * y - a * w)
    return G, I


def float_forms(p0):
    a, b, x, y, w = p0
    D = a * b - x * x
    N = 1 + a * w * w + b * y * y - 2 * x * y * w
    c = N / D
    return (a, b, c, x, y, w), (b * c - w * w, a * c - y * y, D, y * w - x * c, x * w - b * y, x * y - a * w)


def select(Gf, beta_f, cut):
    out = []
    thr = -math.log(cut) / (math.pi * beta_f)
    for z, m in CFG['pool']:
        q = sum(m[k] * Gf[k] for k in range(6))
        if q <= thr:
            out.append(m)
    return out


def lse(Gc, sel):
    """returns (log T, u[6]) for T = 1 + 2 sum_{z in sel} exp(-pi beta q_z(Gc)); u = d logT/dG_k."""
    beta = CFG['beta']
    c1 = -PI * beta
    S = arb(0); M = [arb(0)] * 6
    for m in sel:
        q = m[0] * Gc[0] + m[1] * Gc[1] + m[2] * Gc[2] + m[3] * Gc[3] + m[4] * Gc[4] + m[5] * Gc[5]
        e = (c1 * q).exp()
        S += e
        for k in range(6):
            if m[k]:
                M[k] += m[k] * e
    T = 1 + 2 * S
    u = [2 * c1 * M[k] / T for k in range(6)]
    return T.log(), u


def partials(ia, ib, ix, iy, iw):
    """interval partials of c and of adj entries wrt (a,b,x,y,w). Returns c, dc[5], I[6], dI[6][5]."""
    D = ia * ib - ix * ix
    N = 1 + ia * iw * iw + ib * iy * iy - 2 * ix * iy * iw
    c = N / D
    D2 = D * D
    ca = (iw * iw * D - N * ib) / D2
    cb = (iy * iy * D - N * ia) / D2
    cx = (-2 * iy * iw * D + 2 * ix * N) / D2
    cy = (2 * ib * iy - 2 * ix * iw) / D
    cw = (2 * ia * iw - 2 * ix * iy) / D
    dc = [ca, cb, cx, cy, cw]
    z = arb(0)
    I = [ib * c - iw * iw, ia * c - iy * iy, D, iy * iw - ix * c, ix * iw - ib * iy, ix * iy - ia * iw]
    dI11 = [ib * ca, c + ib * cb, ib * cx, ib * cy, ib * cw - 2 * iw]
    dI22 = [c + ia * ca, ia * cb, ia * cx, ia * cy - 2 * iy, ia * cw]
    dI33 = [ib, ia, -2 * ix, z, z]
    dI12 = [-ix * ca, -ix * cb, -c - ix * cx, iw - ix * cy, iy - ix * cw]
    dI13 = [z, -iy, iw, -ib, ix]
    dI23 = [-iw, z, iy, ix, -ia]
    dI = [dI11, dI22, dI33, dI12, dI13, dI23]
    return c, dc, I, dI


def process(box):
    """box = (lo tuple, hi tuple). returns ('closed'|'infeasible'|'split', split dim or None, info)"""
    lo, hi = box
    ia, ib, ix, iy, iw = [arb((lo[j] + hi[j]) / 2, (hi[j] - lo[j]) / 2) for j in range(5)]
    # --- analytic / reduction infeasibility (exact comparisons on doubles) ---
    if CFG.get('use_order', False) and hi[1] < lo[0]:
        return ('infeasible', None, 0)
    if lo[2] > hi[0] / 2 or lo[3] > hi[0] / 2 or lo[4] > hi[1] / 2 or hi[4] < -hi[1] / 2:
        return ('infeasible', None, 0)
    if arb(lo[0]) * arb(lo[1]) ** 2 > CFG['ab2max']:
        return ('infeasible', None, 0)
    if CFG.get('minkowski3', False):
        # |e3 + s1 e1 + s2 e2|^2 >= c  <=>  a + b + 2(s1 g13 + s2 g23 + s1 s2 g12) >= 0 for all sign choices
        for s1 in (1, -1):
            for s2 in (1, -1):
                if (ia + ib + 2 * (s1 * iy + s2 * iw + s1 * s2 * ix)) < 0:
                    return ('infeasible', None, 0)
    D = ia * ib - ix * ix
    w = [hi[j] - lo[j] for j in range(5)]
    if D > 0 and CFG.get('poisson1d', True):
        thr = CFG['thF'] * CFG['t'].exp()
        # primal: theta_L(beta) >= (beta a)^(-1/2) ; dual: theta_{L*}(beta) >= (beta D)^(-1/2), D = a b - g12^2 = (G^-1)_33
        if (CFG['beta'] * ia) ** arb(-0.5) > thr or (CFG['beta'] * D) ** arb(-0.5) > thr:
            return ('closed', None, 0.0)
    if not (D > 0):
        return ('split', max(range(5), key=lambda j: w[j] / CFG['scale'][j]), None)
    c, dc, I, dI = partials(ia, ib, ix, iy, iw)
    if CFG.get('use_order', False) and c < arb(lo[1]):
        return ('infeasible', None, 0)
    if arb(lo[0]) * arb(lo[1]) * c > CFG['abcmax']:
        return ('infeasible', None, 0)
    # --- base point = exact centre ---
    p0 = [(lo[j] + hi[j]) / 2 for j in range(5)]
    Gc, Ic = center_forms(p0)
    Gf, If = float_forms(p0)
    bf = CFG['beta_f']
    selG = select(Gf, bf, CFG['cut']); selI = select(If, bf, CFG['cut'])
    lG, u = lse(Gc, selG)
    lI, v = lse(Ic, selI)
    # gradients wrt params: dH_G/dp_j = u1 [j=a] + u2 [j=b] + u3 c_j + u4 [j=x] + u5 [j=y] + u6 [j=w]
    # mapping of G-entry order (G11,G22,G33,G12,G13,G23) -> params (a,b,[c],x,y,w)
    Aj = []
    for j in range(5):
        direct = [u[0], u[1], u[3], u[4], u[5]][j]
        Aj.append(direct + u[2] * dc[j])
    Bj = []
    for j in range(5):
        s = arb(0)
        for k in range(6):
            s = s + v[k] * dI[k][j]
        Bj.append(s)
    # float scan over lambda
    lGf = float(lG.mid()); lIf = float(lI.mid()); logF = float(CFG['logF'].mid())
    Am = [float(x.mid()) for x in Aj]; Ar = [float(x.rad()) for x in Aj]
    Bm = [float(x.mid()) for x in Bj]; Br = [float(x.rad()) for x in Bj]
    nl = CFG.get('nlam', 16)
    best = None
    for k in range(nl + 1):
        lam = k / nl
        loss = 0.0
        for j in range(5):
            loss += (abs(lam * Am[j] + (1 - lam) * Bm[j]) + lam * Ar[j] + (1 - lam) * Br[j]) * w[j] / 2
        val = lam * lGf + (1 - lam) * lIf - logF - loss
        if best is None or val > best[0]:
            best = (val, lam)
    lam = arb(int(round(best[1] * nl))) / nl     # exact dyadic
    lamf = best[1]
    # rigorous
    mu = 1 - lam
    loss = arb(0)
    split_score = []
    for j in range(5):
        g = lam * Aj[j] + mu * Bj[j]
        gm = (g.abs_upper()) * (arb(w[j]) / 2)
        loss = loss + gm
        split_score.append(float(gm.mid()) / 1.0)
    LB = lam * lG + mu * lI - CFG['logF'] - loss
    if LB > CFG['t']:
        return ('closed', None, float(LB.mid()))
    rule = CFG.get('split', 'grad')
    if rule == 'grad':
        d = max(range(5), key=lambda j: split_score[j])
    else:
        d = max(range(5), key=lambda j: w[j] / CFG['scale'][j])
    return ('split', d, best[0])


def run_chunk(chunk):
    return [process(b) for b in chunk]


def main(cfgfile, outfile):
    cfg = json.load(open(cfgfile))
    setup(cfg)
    CFG['scale'] = [cfg['root_hi'][j] - cfg['root_lo'][j] for j in range(5)]
    CFG['abcmax'] = arb(cfg.get('abcmax', 3.65))
    CFG['ab2max'] = CFG['abcmax']
    # analytic exclusion of a < root_lo[0] (1D Poisson): theta_L >= (beta a)^(-1/2) >= thF * e^t when a <= a0
    a0 = arb(cfg['root_lo'][0])
    excl_ok = ((CFG['beta'] * a0) ** arb(-0.5)) > CFG['thF'] * CFG['t'].exp()
    print('analytic exclusion a<%g : (beta a0)^-1/2 = %s > thF e^t = %s : %s' % (
        cfg['root_lo'][0], (CFG['beta'] * a0) ** arb(-0.5), CFG['thF'] * CFG['t'].exp(), excl_ok), flush=True)
    assert excl_ok or cfg.get('local', False)
    print('theta_FCC upper =', CFG['thF'], ' logF =', CFG['logF'], flush=True)
    for v in list(cfg['root_lo']) + list(cfg['root_hi']):
        assert (v * 2 ** 20) == int(v * 2 ** 20), 'root coordinates must be multiples of 2^-20 (exact midpoints)'
    assert cfg.get('minwidth', 2.0 ** -30) >= 2.0 ** -30
    frontier = [(tuple(cfg['root_lo']), tuple(cfg['root_hi']))]
    depth = 0
    leaves = {}                    # depth -> (closed, infeasible)
    stats = dict(closed=0, infeasible=0, evaluated=0, failed=0)
    t0 = time.time()
    nproc = cfg.get('nproc', 2)
    pool = Pool(nproc, initializer=setup_worker, initargs=(cfg,))
    maxdepth = cfg.get('maxdepth', 200); maxboxes = cfg.get('maxboxes', 10 ** 8)
    open_remaining = None
    while frontier:
        n = len(frontier)
        cs = max(1, min(2000, n // (nproc * 8) + 1))
        chunks = [frontier[i:i + cs] for i in range(0, n, cs)]
        res = []
        for r in pool.imap(run_chunk, chunks):
            res.extend(r)
        nxt = []
        c_cl = c_in = 0
        for bx, (st, d, info) in zip(frontier, res):
            if st == 'closed':
                c_cl += 1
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
        leaves[depth] = (c_cl, c_in)
        print('level %d: eval %d closed %d infeasible %d split %d  total %d  %.0fs' % (
            depth, n, c_cl, c_in, len(nxt) // 2, stats['evaluated'], time.time() - t0), flush=True)
        frontier = nxt
        depth += 1
        if stats['evaluated'] > maxboxes or depth > maxdepth:
            open_remaining = len(frontier)
            print('STOP: cap reached; open boxes', open_remaining, flush=True)
            break
    # exact coverage bookkeeping: each leaf at depth d has volume fraction 2^-d of the root
    Dm = max(leaves) if leaves else 0
    covered = sum((cl + inf) * 2 ** (Dm - d) for d, (cl, inf) in leaves.items())
    complete = (open_remaining is None and stats['failed'] == 0 and covered == 2 ** Dm)
    # open boxes' volume
    open_vol = None
    if open_remaining is not None:
        open_vol = sum(1 for _ in frontier) / 2 ** depth
    out = dict(config=cfg, stats=stats, depth_levels=Dm, coverage_exact=complete,
               covered_numerator=covered, covered_denominator=2 ** Dm, open_boxes=open_remaining,
               open_volume_fraction=open_vol, seconds=time.time() - t0,
               thFCC_upper=str(CFG['thF']), t=cfg['t'], beta=cfg['beta'])
    json.dump(out, open(outfile, 'w'), indent=1)
    print('RESULT complete=%s closed=%d infeasible=%d evaluated=%d failed=%d seconds=%.1f' % (
        complete, stats['closed'], stats['infeasible'], stats['evaluated'], stats['failed'], time.time() - t0))
    if open_remaining:
        print('open boxes at stop: %d (volume fraction %.3e)' % (open_remaining, open_vol))
    return complete


def setup_worker(cfg):
    setup(cfg)
    CFG['scale'] = [cfg['root_hi'][j] - cfg['root_lo'][j] for j in range(5)]
    CFG['abcmax'] = arb(cfg.get('abcmax', 3.65))
    CFG['ab2max'] = CFG['abcmax']


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
