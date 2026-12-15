"""Localisation, float interval branch and bound (Tier X; hints for the Arb certificate loc_arb.py).
Domain: reduced parameters P = (t2, t3, a, b, c) (Lemma 1 of F12-H1) with N(L) >= m0, i.e. D <= Dmcc = 40 sqrt2 - 56.
Root box [0,1/2]^2 x [3/4, 871/1000] x [3/4, 1011/1000] x [-871/2000, 871/2000] (Lemma 2 of F12-H1).
A box is closed when, on the whole box, one of:
  1      D > Dmcc                         (N < m0)
  5      D < 1/2                          (N > N(FCC): impossible, Gauss [L])
  2      a > b or |c| > a/2               (not reduced)
  10+i   A_x < 1, x in XS                 (v1 not minimal: not reduced)
  100+j  R_y^3 < Garc(tau') D^2 with Darc(tau') <= D   (strictly dominated by the arc lattice tau')
  3, 4   M = C^-T G C^-1 in the region R_sym of the U-lemma, frame C0 (3) or C1 (4)
R_sym (eta, Xmax, sigma^3 = (2+tau1)^3/(4 tau1)): with d = diag(M) sorted d1 >= d2 >= d3 and o = off-diagonal entries,
  d1 <= Xmax d3,  (d2 + d3)^3 >= sigma^3 d1 d2 d3,  |o| <= eta d3.
Output: per BFS level the array of codes (0 = split), scratch/loc_tree.npz.  Usage: loc_float.py eta Xmax tau1 maxboxes"""
import numpy as np, sys, itertools, time
from fractions import Fraction as Fr
eta, Xmax, tau1 = [float(Fr(a)) for a in sys.argv[1:4]]; maxb = int(float(sys.argv[4]))
sig3 = (2 + tau1) ** 3 / (4 * tau1)
s2 = 2 ** .5; Dmcc = 40 * s2 - 56
XS = [v for v in itertools.product((-1, 0, 1), repeat=3) if v > (0, 0, 0) and v != (1, 0, 0)]
YS = [v for v in itertools.product((-2, -1, 0, 1, 2), repeat=3) if v > (0, 0, 0) and np.gcd.reduce(v) == 1 and sum(abs(k) for k in v) <= 4]
EPS = 1e-10
Darc = lambda t: 16 * t / (2 + t) ** 3
Garc = lambda t: (t + 1) ** 3 / (4 * t * t)
def tau_of_D(D):
    lo = np.ones_like(D); hi = np.full_like(D, 2.0)
    for _ in range(52):
        mid = (lo + hi) / 2; big = Darc(mid) > D
        lo = np.where(big, mid, lo); hi = np.where(big, hi, mid)
    return hi
def imul(al, ah, bl, bh):
    p = np.stack([al * bl, al * bh, ah * bl, ah * bh]); return p.min(0), p.max(0)
def isq(l, h):
    return np.where((l <= 0) & (h >= 0), 0.0, np.minimum(l * l, h * h)), np.maximum(l * l, h * h)
def iadd(*xs): return sum(x[0] for x in xs), sum(x[1] for x in xs)
def iscale(k, x): return (k * x[0], k * x[1]) if k >= 0 else (k * x[1], k * x[0])
def inv3(C):
    C = [[Fr(x) for x in r] for r in C]
    det = (C[0][0] * (C[1][1] * C[2][2] - C[1][2] * C[2][1]) - C[0][1] * (C[1][0] * C[2][2] - C[1][2] * C[2][0]) + C[0][2] * (C[1][0] * C[2][1] - C[1][1] * C[2][0]))
    return [[(C[(j + 1) % 3][(i + 1) % 3] * C[(j + 2) % 3][(i + 2) % 3] - C[(j + 1) % 3][(i + 2) % 3] * C[(j + 2) % 3][(i + 1) % 3]) / det for j in range(3)] for i in range(3)]
def cols_to_K(cols):  # C has the frame vectors as columns; K = C^-1
    C = [[cols[j][i] for j in range(3)] for i in range(3)]; return inv3(C)
FRAMES = [cols_to_K([(1, 0, 1), (0, 1, 1), (0, -1, 1)]), cols_to_K([(-1, -1, 0), (-1, 0, -1), (0, -1, -1)])]
def gram_iv(lo, hi):
    t2, t3, a, b, c = [(lo[:, k], hi[:, k]) for k in range(5)]
    one = (np.ones(len(lo)), np.ones(len(lo)))
    G = {(0, 0): one, (0, 1): t2, (0, 2): t3, (1, 1): iadd(a, isq(*t2)), (2, 2): iadd(b, isq(*t3)), (1, 2): iadd(c, imul(*t2, *t3))}
    return G
def Mframe(G, K):
    """M = K^T G K entries (k <= l), interval, grouping by G entry"""
    out = {}
    for k in range(3):
        for l in range(k, 3):
            acc = []
            for (p, q), g in G.items():
                coef = K[p][k] * K[q][l] + (K[q][k] * K[p][l] if p != q else 0)
                if coef != 0: acc.append(iscale(float(coef), g))
            out[(k, l)] = iadd(*acc)
    return out
def in_R(M):
    dl = np.stack([M[(k, k)][0] for k in range(3)]); dh = np.stack([M[(k, k)][1] for k in range(3)])
    dmin = dl.min(0); ok = dmin > 0
    ok &= dh.max(0) <= Xmax * dmin * (1 - 1e-9)
    sl = np.sort(dl, 0); two = sl[0] + sl[1]
    ok &= two ** 3 >= sig3 * dh.prod(0) * (1 + 1e-9)
    for (k, l) in [(0, 1), (0, 2), (1, 2)]:
        ok &= np.maximum(abs(M[(k, l)][0]), abs(M[(k, l)][1])) <= eta * dmin * (1 - 1e-9)
    return ok
def classify(lo, hi):
    n = len(lo); code = np.zeros(n, dtype=np.int32); taus = np.zeros(n)
    t2l, t3l, al, bl, cl = lo.T; t2h, t3h, ah, bh, ch = hi.T
    c2l, c2h = isq(cl, ch); Dl = al * bl - c2h; Dh = ah * bh - c2l
    code[Dl > Dmcc + EPS] = 1
    code[(code == 0) & (Dh < 0.5 - EPS)] = 5
    absc_lo = np.where((cl <= 0) & (ch >= 0), 0, np.minimum(abs(cl), abs(ch)))
    code[(code == 0) & ((al > bh + EPS) | (absc_lo > ah / 2 + EPS))] = 2
    for i, (x1, x2, x3) in enumerate(XS):
        Ll = x1 + np.minimum(t2l * x2, t2h * x2) + np.minimum(t3l * x3, t3h * x3)
        Lh = x1 + np.maximum(t2l * x2, t2h * x2) + np.maximum(t3l * x3, t3h * x3)
        qh = isq(Ll, Lh)[1] + ah * x2 * x2 + np.maximum(2 * cl * x2 * x3, 2 * ch * x2 * x3) + bh * x3 * x3
        code[(code == 0) & (qh < 1 - EPS)] = 10 + i
    okD = (code == 0) & (Dl >= 0.5)
    if okD.any():
        tp = np.minimum(tau_of_D(np.clip(Dl, 0.5, 0.6)) * (1 + 1e-12), 2.0)
        rhs = Garc(tp) * np.maximum(Dl, 0) ** 2
        for j, (y1, y2, y3) in enumerate(YS):
            z2l = y2 - np.maximum(t2l * y1, t2h * y1); z2h = y2 - np.minimum(t2l * y1, t2h * y1)
            z3l = y3 - np.maximum(t3l * y1, t3h * y1); z3h = y3 - np.minimum(t3l * y1, t3h * y1)
            zzl, zzh = imul(z2l, z2h, z3l, z3h); czl, czh = imul(cl, ch, zzl, zzh)
            Rh = y1 * y1 * Dh + bh * isq(z2l, z2h)[1] - 2 * czl + ah * isq(z3l, z3h)[1]
            sel = (code == 0) & okD & (Rh > 0) & (Rh ** 3 < rhs * (1 - 1e-9))
            code[sel] = 100 + j; taus[sel] = tp[sel]
    und = code == 0
    if und.any():
        G = gram_iv(lo[und], hi[und]); cu = np.zeros(und.sum(), dtype=np.int32)
        for f, K in enumerate(FRAMES):
            cu[(cu == 0) & in_R(Mframe(G, K))] = 3 + f
        code[und] = cu
    return code, taus
if __name__ == '__main__':
    lo = np.array([[0, 0, .75, .75, -.4355]]); hi = np.array([[.5, .5, .871, 1.011, .4355]])
    levels = []; t0 = time.time(); nproc = 0; counts = {}
    while len(lo):
        code, taus = classify(lo, hi); nproc += len(lo); levels.append(code)
        for c in np.unique(code): counts[int(c)] = counts.get(int(c), 0) + int((code == c).sum())
        keep = code == 0; lo, hi = lo[keep], hi[keep]
        if len(lo) == 0: break
        w = hi - lo; k = w.argmax(1); mid = (lo + hi) / 2; idx = np.arange(len(lo))
        lo2 = lo.copy(); hi1 = hi.copy(); lo2[idx, k] = mid[idx, k]; hi1[idx, k] = mid[idx, k]
        lo = np.vstack([lo, lo2]); hi = np.vstack([hi1, hi])
        print(f'level {len(levels)} open {len(lo)} processed {nproc} t {time.time()-t0:.1f}s', flush=True)
        if len(lo) > maxb: print('ABORT: too many open boxes'); break
        if len(levels) > 200: print('ABORT: depth'); break
    np.savez_compressed('scratch/loc_tree.npz', *levels)
    counts.pop(0, None)
    print('closed' if len(lo) == 0 else 'NOT CLOSED', 'leaves', sum(counts.values()), 'processed', nproc, 'time', round(time.time() - t0, 1))
    print('codes', dict(sorted(counts.items())))
    if len(lo):
        c = (lo + hi) / 2; np.save('scratch/loc_open.npy', np.hstack([lo, hi])); print('open centres min', c.min(0), 'max', c.max(0))
