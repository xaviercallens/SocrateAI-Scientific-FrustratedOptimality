"""it5 (single change: well-conditioned chart). c = 2 Narain lattices are tensor products L_T (x) L_U of two planar
unimodular lattices: M(G,B) ~ Q_T (x) Q_U, Q_tau = (1/tau2) [[1, tau1],[tau1, |tau|^2]], with
G = (T2/U2) [[1,U1],[U1,|U|^2]], B = T1 [[0,1],[-1,0]]. Both T and U are folded into the SL2(Z) fundamental domain
before evaluation, so cond(M) stays small.  (a) check of the identification; (b) 60-start local search per beta (it4 already ran 200 in the (G,B) chart);
(c) global grid scan of F x F (T2, U2 <= 3; outside, Lemma 2 of RESULT.md applies)."""
import numpy as np, json, time, sys
from scipy.optimize import minimize
from narain import *
BETAS = (1, 1.25, 1.5, 2, 3, 4, 6); NLOC = 60
def Q(t1, t2): return np.array([[1, t1], [t1, t1*t1 + t2*t2]])/t2
def fold(t1, t2):
    z = complex(t1, t2)
    for _ in range(10000):
        z = complex(z.real - np.rint(z.real), z.imag)
        if abs(z) < 1 - 1e-15: z = -1/z
        else: break
    return abs(z.real), z.imag
def th_TU(x, beta, tol=1e-17):
    T = fold(x[0], np.exp(x[1])); U = fold(x[2], np.exp(x[3]))
    if T[1] > 40 or U[1] > 40 or T[1]*U[1] > 200: return 10.0
    return theta(np.kron(Q(*T), Q(*U)), beta, minus1=True, tol=tol, cap=3_000_000)
out = {}
# (a) identification
rng = np.random.default_rng(5); w = 0
for i in range(30):
    T1, U1 = rng.uniform(-.5, .5, 2); T2, U2 = np.exp(rng.normal(0, .3, 2))
    G = T2/U2*np.array([[1, U1], [U1, U1*U1+U2*U2]]); B = T1*np.array([[0, 1], [-1, 0]])
    a = theta(M_of(G, B), 1.3, minus1=True); b = theta(np.kron(Q(T1, T2), Q(U1, U2)), 1.3, minus1=True)
    w = max(w, abs(a-b)/a)
out['max_rel_diff_M(G,B)_vs_QT_kron_QU'] = w
om = (0.5, np.sqrt(3)/2); x_ref = np.array([om[0], np.log(om[1]), om[0], np.log(om[1])])
refs = {b: th_TU(x_ref, b) for b in BETAS}
out['ref_theta_minus_1'] = {str(b): refs[b] for b in BETAS}
# named points
named = {'(i,i)=Z^4 [SU(2)^2... A1^4]': (0, 1, 0, 1), '(omega,i)': (.5, om[1], 0, 1), '(omega,omega)': (.5, om[1], .5, om[1]),
         '(i,2i)': (0, 1, 0, 2), '(omega,2omega...)(T=omega,U=i*sqrt3)': (.5, om[1], 0, np.sqrt(3))}
out['named_points_rel_excess'] = {k: {str(b): float(th_TU(np.array([v[0], np.log(v[1]), v[2], np.log(v[3])]), b)/refs[b] - 1) for b in BETAS} for k, v in named.items()}
print(json.dumps(out, indent=1), flush=True)
# (b) local search, 200 starts per beta
loc = {}
for b in BETAS:
    rng = np.random.default_rng(500 + int(b*100)); t0 = time.time(); gaps = []; n_at = 0; other = []
    for s in range(NLOC):
        x0 = np.array([rng.uniform(-.5, .5), rng.normal(0, .6), rng.uniform(-.5, .5), rng.normal(0, .6)])
        r = minimize(lambda x: th_TU(x, b)/refs[b], x0, method='BFGS', jac='3-point', options=dict(gtol=1e-9, maxiter=300))
        r = minimize(lambda x: th_TU(x, b)/refs[b], r.x, method='Nelder-Mead', options=dict(xatol=1e-9, fatol=1e-15, maxiter=600))
        gap = 1 - r.fun; gaps.append(gap)
        T = fold(r.x[0], np.exp(r.x[1])); U = fold(r.x[2], np.exp(r.x[3]))
        if abs(gap) < 1e-9: n_at += 1
        else: other.append((float(gap), T, U))
    loc[str(b)] = dict(metric_rel_gap=float(max(gaps)), n_at_ref=n_at, n_other=len(other), others=sorted(other)[-5:], seconds=time.time()-t0)
    print('local', b, loc[str(b)], flush=True)
out['local_search'] = loc
# (c) grid scan
h = 0.05; pts = []
for t1 in np.arange(0, 0.5 + 1e-9, h):
    for t2 in np.arange(np.sqrt(3)/2, 3 + 1e-9, h):
        if t1*t1 + t2*t2 >= 1 - 1e-12: pts.append((t1, t2))
Qs = [Q(*p) for p in pts]; grid = {}
for b in BETAS:
    t0 = time.time(); best = (np.inf, None); best_far = (np.inf, None); n = 0
    for i in range(len(pts)):
        for j in range(i, len(pts)):
            v = theta(np.kron(Qs[i], Qs[j]), b, minus1=True, tol=1e-13)/refs[b] - 1; n += 1
            if v < best[0]: best = (v, (pts[i], pts[j]))
            d = max(abs(pts[i][0]-.5), abs(pts[i][1]-om[1]), abs(pts[j][0]-.5), abs(pts[j][1]-om[1]))
            if d > 0.11 and v < best_far[0]: best_far = (v, (pts[i], pts[j]))
    grid[str(b)] = dict(n_pairs=n, min_rel_excess=float(best[0]), argmin=best[1], min_rel_excess_farther_than_0p11=float(best_far[0]),
                        argmin_far=best_far[1], seconds=time.time()-t0)
    print('grid', b, grid[str(b)], flush=True)
out['grid_scan'] = dict(step=h, n_points_per_factor=len(pts), results=grid)
json.dump(out, open('it05_tensor.json', 'w'), indent=1, default=float)
