"""it11: float interval branch and bound for (b), FCC half (N >= N*), outside a tube around the arc (exploration; the
certificate is it12). Usage: it11_bnb_b.py max_boxes
Candidates: P in the root box of it05 representing a Pareto-optimal lattice with N >= N* (then N >= m0, i.e. D <= Dmax).
A box is discarded when, on the whole box, one of:
  1      : D > Dmax
  2      : a > b or |c| > a/2
  10 + i : x_i^T G x_i < 1
  100 + j: D >= 1/2 and the lattice is STRICTLY DOMINATED by the arc lattice tau' in [sqrt2, 2]:
           Darc(tau') <= D (so N(arc) >= N) and 4 tau'^2 R_{y_j}^3 < (tau'+1)^3 D^2 (so N*(arc) > N*), tau' = tau*(lower bound of D)
  3      : box inside P(tau_i) + [-r, r]^5, tau_i = sqrt2 + i h <= TAUG  (tube; handled by the tube lemma it10)
  4      : box inside Q0 + [-delta, delta]^5 or Q1 + [-delta, delta]^5 (the two representatives of FCC; NOT resolved)
Leaves -> leavesb.raw (float64) rows (lo[5], hi[5], code, tau')."""
import numpy as np, sys, itertools, time
maxb = int(float(sys.argv[1])); from fractions import Fraction as Fr
R_TUBE = float(Fr(sys.argv[2])); DELTA = float(Fr(sys.argv[3])); TAUG = 1.955; H = 0.0005
s2 = 2 ** .5; m0 = (1 + s2) / 2; Dmax = 1 / m0 ** 3
AMAX, BMAX = 0.871, 1.011
Q0 = np.array([.5, .5, .75, .75, -.25]); Q1 = np.array([.5, .5, .75, .75, .25])
XS = [v for v in itertools.product((-1, 0, 1), repeat=3) if v > (0, 0, 0) and v != (1, 0, 0)]
YS = [v for v in itertools.product((-2, -1, 0, 1, 2), repeat=3) if v > (0, 0, 0) and np.gcd.reduce(v) == 1 and sum(abs(k) for k in v) <= 4]
EPS = 1e-11
def arcP(tau):
    s = 2 + tau; return np.stack([tau / s, tau / s, 4 * (1 + tau) / s ** 2, 4 * (1 + tau) / s ** 2, -4 / s ** 2], -1)
def tau_of_D(D):
    lo = np.ones_like(D); hi = np.full_like(D, 2.0)          # Darc decreasing on [1, 2]
    for _ in range(50):
        mid = (lo + hi) / 2; big = 16 * mid / (2 + mid) ** 3 > D
        lo = np.where(big, mid, lo); hi = np.where(big, hi, mid)
    return hi
def imul(al, ah, bl, bh):
    p = np.stack([al * bl, al * bh, ah * bl, ah * bh]); return p.min(0), p.max(0)
def isq(l, h):
    lo = np.where((l <= 0) & (h >= 0), 0.0, np.minimum(l * l, h * h)); return lo, np.maximum(l * l, h * h)
def classify(lo, hi):
    n = len(lo); code = np.zeros(n, dtype=np.int32); taus = np.zeros(n)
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
    okD = Dl >= 0.5 + 1e-12
    tp = np.minimum(tau_of_D(np.clip(Dl, 0.5, 0.6)) + 1e-9, 2.0)
    rhs = (tp + 1) ** 3 * np.maximum(Dl, 0) ** 2 / (4 * tp * tp)
    for j, (y1, y2, y3) in enumerate(YS):
        z2l = y2 - np.maximum(t2l * y1, t2h * y1); z2h = y2 - np.minimum(t2l * y1, t2h * y1)
        z3l = y3 - np.maximum(t3l * y1, t3h * y1); z3h = y3 - np.minimum(t3l * y1, t3h * y1)
        zzl, zzh = imul(z2l, z2h, z3l, z3h)
        czl, czh = imul(cl, ch, zzl, zzh)
        Rh = y1 * y1 * Dh + bh * isq(z2l, z2h)[1] - 2 * czl + ah * isq(z3l, z3h)[1]
        sel = (code == 0) & okD & (Rh > 0) & (Rh ** 3 < rhs - EPS)
        code[sel] = 100 + j; taus[sel] = tp[sel]
    und = code == 0
    if und.any():
        c = (lo[und] + hi[und]) / 2; tc = np.clip(c[:, 0], 0.3, 0.4999); tau_c = 2 * tc / (1 - tc)
        idx = np.rint((tau_c - s2) / H); ins = np.zeros(und.sum(), bool); imax = int((TAUG - s2) / H)
        for sh in (-1, 0, 1):
            ti = s2 + np.clip(idx + sh, 0, imax) * H; Pc = arcP(ti)
            ins |= np.all((lo[und] >= Pc - R_TUBE) & (hi[und] <= Pc + R_TUBE), axis=1)
        e = np.zeros(und.sum(), bool)
        for Q in (Q0, Q1): e |= np.all((lo[und] >= Q - DELTA) & (hi[und] <= Q + DELTA), axis=1)
        cu = np.where(ins, 3, np.where(e, 4, 0)); code[und] = cu
    return code, taus
lo = np.array([[0, 0, .75, .75, -AMAX / 2]]); hi = np.array([[.5, .5, AMAX, BMAX, AMAX / 2]])
leaves = []; t0 = time.time(); nproc = 0; depth = 0
while len(lo):
    code, taus = classify(lo, hi); nproc += len(lo)
    done = code > 0
    leaves.append(np.hstack([lo[done], hi[done], code[done][:, None], taus[done][:, None]]))
    lo, hi = lo[~done], hi[~done]
    if len(lo) == 0: break
    w = hi - lo; k = w.argmax(1); mid = (lo + hi) / 2; idx = np.arange(len(lo))
    lo2 = lo.copy(); hi1 = hi.copy(); lo2[idx, k] = mid[idx, k]; hi1[idx, k] = mid[idx, k]
    lo = np.vstack([lo, lo2]); hi = np.vstack([hi1, hi]); depth += 1
    if depth % 5 == 0: print(f'depth {depth} open {len(lo)} processed {nproc} minwidth {w.max(1).min():.2e} t {time.time()-t0:.1f}s', flush=True)
    if len(lo) > maxb or w.max(1).min() < 2e-6:
        print('ABORT: open boxes', len(lo)); c = (lo + hi) / 2
        np.save('open_b.npy', np.hstack([lo, hi])); print('open-box centres: min', c.min(0), 'max', c.max(0)); break
L = np.vstack(leaves); L.tofile('leavesb.raw')
codes, cnt = np.unique(L[:, 10].astype(int), return_counts=True)
print('leaves', len(L), 'open', len(lo), 'processed', nproc, 'time', round(time.time() - t0, 1))
print('codes', dict(zip(codes.tolist(), cnt.tolist())))
