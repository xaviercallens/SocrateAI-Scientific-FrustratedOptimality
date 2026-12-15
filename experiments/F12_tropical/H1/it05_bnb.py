"""it05: float interval branch and bound for (a) on the reduced domain (exploration; the certificate is it06, which
re-checks every leaf with Arb). Usage: it05_bnb.py r_local max_boxes
Domain Omega (see RESULT.md, Lemma 1): t2, t3 in [0, 1/2], a in [3/4, AMAX], b in [3/4, BMAX], |c| <= a/2, a <= b.
A box is discarded when one NECESSARY condition for min(N, N*) >= m0 fails on the whole box:
  code 1      : D = ab - c^2 > Dmax = m0^-3                (v1 has norm 1, so N = D^(-1/3) < m0)
  code 2      : a > b  or |c| > a/2                         (outside Omega)
  code 10 + i : x_i^T G x_i < 1                             (v1 would not be minimal: outside Omega)
  code 100 + j: (D q_{y_j})^3 < m0^3 D^2                    (N* <= q_y D^(1/3) < m0)
  code 3      : box inside the local box B = P0 + [-r, r]^5 (handled by the local lemma, it07)
Leaves are written to leaves_<r>.npy as rows (lo[5], hi[5], code)."""
import numpy as np, sys, itertools, time
r_loc = float(sys.argv[1]); maxb = int(float(sys.argv[2]))
s2 = 2 ** .5; m0 = (1 + s2) / 2; m03 = m0 ** 3; Dmax = 1 / m03
AMAX, BMAX = 0.871, 1.011
P0 = np.array([s2 - 1, s2 - 1, 2 * s2 - 2, 2 * s2 - 2, 4 * s2 - 6])
XS = [v for v in itertools.product((-1, 0, 1), repeat=3) if v > (0, 0, 0) and v != (1, 0, 0)]
YS = [v for v in itertools.product((-2, -1, 0, 1, 2), repeat=3) if v > (0, 0, 0) and np.gcd.reduce(v) == 1 and sum(abs(k) for k in v) <= 4]
EPS = 1e-11
def imul(al, ah, bl, bh):
    p = np.stack([al * bl, al * bh, ah * bl, ah * bh]); return p.min(0), p.max(0)
def isq(l, h):
    lo = np.where((l <= 0) & (h >= 0), 0.0, np.minimum(l * l, h * h)); return lo, np.maximum(l * l, h * h)
def classify(lo, hi):
    n = len(lo); code = np.zeros(n, dtype=np.int32)
    t2l, t3l, al, bl, cl = lo.T; t2h, t3h, ah, bh, ch = hi.T
    c2l, c2h = isq(cl, ch)
    Dl = al * bl - c2h; Dh = ah * bh - c2l
    code[Dl > Dmax + EPS] = 1
    absc_lo = np.where((cl <= 0) & (ch >= 0), 0, np.minimum(abs(cl), abs(ch)))
    code[(code == 0) & ((al > bh + EPS) | (absc_lo > ah / 2 + EPS))] = 2
    for i, (x1, x2, x3) in enumerate(XS):
        Ll = x1 + np.minimum(t2l * x2, t2h * x2) + np.minimum(t3l * x3, t3h * x3)
        Lh = x1 + np.maximum(t2l * x2, t2h * x2) + np.maximum(t3l * x3, t3h * x3)
        qh = isq(Ll, Lh)[1] + ah * x2 * x2 + np.maximum(2 * cl * x2 * x3, 2 * ch * x2 * x3) + bh * x3 * x3
        code[(code == 0) & (qh < 1 - EPS)] = 10 + i
    Dl0 = np.maximum(Dl, 0)
    for j, (y1, y2, y3) in enumerate(YS):
        z2l = y2 - np.maximum(t2l * y1, t2h * y1); z2h = y2 - np.minimum(t2l * y1, t2h * y1)
        z3l = y3 - np.maximum(t3l * y1, t3h * y1); z3h = y3 - np.minimum(t3l * y1, t3h * y1)
        zzl, zzh = imul(z2l, z2h, z3l, z3h)
        czl, czh = imul(cl, ch, zzl, zzh)
        Rh = y1 * y1 * Dh + bh * isq(z2l, z2h)[1] - 2 * czl + ah * isq(z3l, z3h)[1]
        code[(code == 0) & (Rh > 0) & (Rh ** 3 < m03 * Dl0 ** 2 - EPS)] = 100 + j
    inside = np.all((lo >= P0 - r_loc) & (hi <= P0 + r_loc), axis=1)
    code[(code == 0) & inside] = 3
    return code
lo = np.array([[0, 0, .75, .75, -AMAX / 2]]); hi = np.array([[.5, .5, AMAX, BMAX, AMAX / 2]])
leaves = []; t0 = time.time(); nproc = 0; depth = 0
while len(lo):
    code = classify(lo, hi); nproc += len(lo)
    done = code > 0
    leaves.append(np.hstack([lo[done], hi[done], code[done][:, None]]))
    lo, hi = lo[~done], hi[~done]
    if len(lo) == 0: break
    w = hi - lo; k = w.argmax(1); mid = (lo + hi) / 2; idx = np.arange(len(lo))
    lo2 = lo.copy(); hi1 = hi.copy(); lo2[idx, k] = mid[idx, k]; hi1[idx, k] = mid[idx, k]
    lo = np.vstack([lo, lo2]); hi = np.vstack([hi1, hi]); depth += 1
    if depth % 5 == 0: print(f'depth {depth} open {len(lo)} processed {nproc} minwidth {w.max(1).min():.2e} t {time.time()-t0:.1f}s', flush=True)
    if len(lo) > maxb:
        print('ABORT: too many open boxes', len(lo)); c = (lo + hi) / 2
        print('open boxes: centre mean', c.mean(0), 'std', c.std(0), 'dist to P0 (max-norm) quantiles', np.quantile(abs(c - P0).max(1), [0, .5, 1]))
        break
L = np.vstack(leaves); np.save(f'leaves_{r_loc}.npy', L)
codes, cnt = np.unique(L[:, 10].astype(int), return_counts=True)
print('leaves', len(L), 'open', len(lo), 'processed', nproc, 'time', round(time.time() - t0, 1))
print('codes', dict(zip(codes.tolist(), cnt.tolist())))
