"""Phase 1 (PLANNER, Tier X): floating-point branch and bound that only *proposes* a subdivision
tree. Nothing it outputs is trusted: every leaf is re-checked in Arb by verifier.py, which also
re-creates the subdivision itself, so coverage of the domain does not depend on this file.

Parameters p = (a, b, g12, g13, g23); c is solved from det G = 1.
Domain D (see CERTIFICATE.md, Lemma 1-3):
  a in [A0, 4/3], b in [a, BMAX], g12 in [0, a/2], g13 in [0, a/2], |g23| <= b/2, c >= b.
Box test: max over beta in S of max(f_low, g_low) >= t + margin, where
  f_low = log sum_{z in Zk} exp(-pi beta qmax_G(z))  - log thFCC(beta)
  g_low = same with adj(G) = G^{-1}.

Tree encoding (preorder): list of ints, -1 = closed leaf, -2 = infeasible leaf, d>=0 = split on d.
Usage: planner.py config.json out_tree.json
"""
import itertools, json, math, sys, time
import numpy as np

PI = math.pi


def iv_mul(al, ah, bl, bh):
    c = np.stack([al * bl, al * bh, ah * bl, ah * bh])
    return c.min(0), c.max(0)


def iv_sq(l, h):
    lo = np.where((l <= 0) & (h >= 0), 0.0, np.minimum(l * l, h * h))
    return lo, np.maximum(l * l, h * h)


def gram_enclosure(lo, hi):
    """lo, hi: (n,5). returns (Glo, Ghi, Ilo, Ihi), each (n,6) in order
    (G11, G22, G33, G12, G13, G23) for G and for adj(G) = G^{-1}."""
    al, bl, xl, yl, wl = lo.T
    ah, bh, xh, yh, wh = hi.T
    # numerator N = 1 + a g23^2 + b g13^2 - 2 g12 g13 g23 ; D = a b - g12^2
    w2 = iv_sq(wl, wh); y2 = iv_sq(yl, yh); x2 = iv_sq(xl, xh)
    t1 = iv_mul(al, ah, *w2); t2 = iv_mul(bl, bh, *y2)
    t3 = iv_mul(*iv_mul(xl, xh, yl, yh), wl, wh)
    Nl = 1 + t1[0] + t2[0] - 2 * t3[1]; Nh = 1 + t1[1] + t2[1] - 2 * t3[0]
    ab = iv_mul(al, ah, bl, bh)
    Dl = ab[0] - x2[1]; Dh = ab[1] - x2[0]
    bad = Dl <= 0
    Dl = np.where(bad, 1e-300, Dl)
    cl = Nl / Dh; ch = np.where(bad, np.inf, Nh / Dl)
    Glo = np.stack([al, bl, cl, xl, yl, wl], 1); Ghi = np.stack([ah, bh, ch, xh, yh, wh], 1)
    # adj entries
    bc = iv_mul(bl, bh, cl, ch); ac = iv_mul(al, ah, cl, ch)
    I11 = (bc[0] - w2[1], bc[1] - w2[0])
    I22 = (ac[0] - y2[1], ac[1] - y2[0])
    I33 = (Dl, Dh)
    yw = iv_mul(yl, yh, wl, wh); xc = iv_mul(xl, xh, cl, ch)
    I12 = (yw[0] - xc[1], yw[1] - xc[0])
    xw = iv_mul(xl, xh, wl, wh); by = iv_mul(bl, bh, yl, yh)
    I13 = (xw[0] - by[1], xw[1] - by[0])
    xy = iv_mul(xl, xh, yl, yh); aw = iv_mul(al, ah, wl, wh)
    I23 = (xy[0] - aw[1], xy[1] - aw[0])
    Ilo = np.stack([I11[0], I22[0], I33[0], I12[0], I13[0], I23[0]], 1)
    Ihi = np.stack([I11[1], I22[1], I33[1], I12[1], I13[1], I23[1]], 1)
    return Glo, Ghi, Ilo, Ihi, cl, ch, bad


def monomials(Z):
    z1, z2, z3 = Z.T
    return np.stack([z1 * z1, z2 * z2, z3 * z3, 2 * z1 * z2, 2 * z1 * z3, 2 * z2 * z3], 1)


def theta_fcc_float(beta):
    q = math.exp(-PI * beta * 2 ** (-2 / 3))
    t3 = 1 + 2 * sum(q ** (n * n) for n in range(1, 30))
    t4 = 1 + 2 * sum((-1) ** n * q ** (n * n) for n in range(1, 30))
    return (t3 ** 3 + t4 ** 3) / 2


class Planner:
    def __init__(self, cfg):
        self.cfg = cfg
        R = cfg['R']
        Z = np.array([z for z in itertools.product(range(-R, R + 1), repeat=3) if any(z)], float)
        M = monomials(Z)
        self.Mp = np.maximum(M, 0).T.copy(); self.Mm = np.maximum(-M, 0).T.copy()
        self.S = cfg['S']
        self.logF = np.array([math.log(theta_fcc_float(b)) for b in self.S])
        self.t = cfg['t']; self.margin = cfg.get('margin', 1e-9)
        self.root_lo = np.array(cfg['root_lo'], float); self.root_hi = np.array(cfg['root_hi'], float)
        self.scale = self.root_hi - self.root_lo
        self.relmode = cfg.get('split', 'relwidth')

    def score(self, lo, hi):
        Glo, Ghi, Ilo, Ihi, cl, ch, bad = gram_enclosure(lo, hi)
        best = np.full(len(lo), -np.inf)
        qG = Ghi @ self.Mp - Glo @ self.Mm
        qI = Ihi @ self.Mp - Ilo @ self.Mm
        for k, be in enumerate(self.S):
            fG = np.log1p(np.exp(-PI * be * qG).sum(1)) - self.logF[k]
            fI = np.log1p(np.exp(-PI * be * qI).sum(1)) - self.logF[k]
            best = np.maximum(best, np.maximum(fG, fI))
        best[bad] = -np.inf
        return best, cl, ch

    def infeasible(self, lo, hi, cl, ch):
        a_l, b_l, x_l, y_l, w_l = lo.T
        a_h, b_h, x_h, y_h, w_h = hi.T
        inf = (b_h < a_l) | (x_l > a_h / 2) | (y_l > a_h / 2) | (w_l > b_h / 2) | (w_h < -b_h / 2)
        inf |= (ch < b_l)
        return inf

    def run(self, maxdepth=200, batch=200000, maxboxes=5e7, log=print):
        # nodes: arrays of lo, hi, and node id; tree stored as dict id -> code
        lo = self.root_lo[None, :].copy(); hi = self.root_hi[None, :].copy()
        ids = np.array([1], dtype=object)  # heap-like ids would overflow; use explicit children map
        code = {}
        children = {}
        nid = 1
        pending = [(lo, hi, np.array([0]))]
        nextid = 1
        code_arr = {}
        total = 0; closed = 0; infeas = 0; mins = []
        t0 = time.time()
        frontier = (lo, hi, np.array([0], np.int64))
        depth = 0
        while len(frontier[0]):
            lo, hi, nd = frontier
            sc, cl, ch = self.score(lo, hi)
            inf = self.infeasible(lo, hi, cl, ch)
            ok = (sc >= self.t + self.margin) & ~inf
            for i in nd[inf]: code_arr[int(i)] = -2
            for i in nd[ok]: code_arr[int(i)] = -1
            total += len(nd); closed += int(ok.sum()); infeas += int(inf.sum())
            op = ~(ok | inf)
            lo, hi, nd = lo[op], hi[op], nd[op]
            if len(nd) and depth >= maxdepth:
                log('depth cap reached with %d open boxes' % len(nd)); return None, dict(open=len(nd))
            if total > maxboxes:
                log('box cap reached'); return None, dict(open=len(nd))
            # split dim: widest relative width
            w = (hi - lo) / self.scale
            d = np.argmax(w, 1)
            mid = (lo[np.arange(len(lo)), d] + hi[np.arange(len(lo)), d]) / 2
            for i, dd in zip(nd, d): code_arr[int(i)] = int(dd)
            lo1, hi1 = lo.copy(), hi.copy(); hi1[np.arange(len(lo)), d] = mid
            lo2, hi2 = lo.copy(), hi.copy(); lo2[np.arange(len(lo)), d] = mid
            n = len(nd)
            c1 = np.arange(nextid, nextid + n, dtype=np.int64); c2 = c1 + n; nextid += 2 * n
            for i, a_, b_ in zip(nd, c1, c2): children[int(i)] = (int(a_), int(b_))
            frontier = (np.concatenate([lo1, lo2]), np.concatenate([hi1, hi2]), np.concatenate([c1, c2]))
            depth += 1
            log('depth %d: evaluated %d, closed %d, infeasible %d, open %d, %.1fs' % (
                depth, total, closed, infeas, len(frontier[0]), time.time() - t0))
        # preorder serialisation
        out = []
        stack = [0]
        while stack:
            i = stack.pop()
            cdv = code_arr[i]; out.append(cdv)
            if cdv >= 0:
                a_, b_ = children[i]; stack.append(b_); stack.append(a_)
        return out, dict(total=total, closed=closed, infeasible=infeas, seconds=time.time() - t0)


if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1]))
    P = Planner(cfg)
    tree, stats = P.run(maxdepth=cfg.get('maxdepth', 120), maxboxes=cfg.get('maxboxes', 3e7))
    print('STATS', stats)
    if tree is not None:
        json.dump(dict(cfg=cfg, tree=tree), open(sys.argv[2], 'w'))
        print('leaves', sum(1 for c in tree if c < 0))
