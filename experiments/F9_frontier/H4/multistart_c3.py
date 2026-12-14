"""c = 3 multi-start (Tier X), two charts.
chart 'GB'   : p -> (G = L L^T, B), 9 parameters (same chart as c = 2), stage 1 tol 1e-11, stage 2 tol 1e-17.
chart 'wedge': Narain c = 3 lattices are the exterior squares of unimodular lattices L of rank 4 (Chu-Jung, Lemma 7):
               Gram of wedge^2 L in the basis e_i ^ e_j is Q_ik Q_jl - Q_il Q_jk, Q = Gram(L), det Q = 1. 9 parameters.
               Q is LLL-reduced before the exterior square, so the 6x6 Gram stays well conditioned; derivative-free
               polish (the gradient is by finite differences of theta).
usage: multistart_c3.py chart nstarts seed out.json beta..."""
import sys, json, time, itertools, numpy as np
from scipy.optimize import minimize
from narain import *
chart = sys.argv[1]; ns = int(sys.argv[2]); seed = int(sys.argv[3]); outf = sys.argv[4]; betas = [float(x) for x in sys.argv[5:]]
c = 3; p0 = pack(*lambda_point(cartan_A(3)))
PAIRS = list(itertools.combinations(range(4), 2))
def wedge(Q):
    W = np.empty((6, 6))
    for a, (i, j) in enumerate(PAIRS):
        for b, (k, l) in enumerate(PAIRS):
            W[a, b] = Q[i, k]*Q[j, l] - Q[i, l]*Q[j, k]
    return W
def Q_of(x):
    L = np.zeros((4, 4)); k = 0; d = list(x[:3]) + [-sum(x[:3])]
    for i in range(4): L[i, i] = np.exp(d[i])
    for i in range(4):
        for j in range(i):
            L[i, j] = x[3+k]; k += 1
    return L @ L.T
def th_wedge(x, b, tol=1e-17):
    if np.abs(x).max() > 30: return 1e6
    Q = Q_of(x); U = lll_gram(Q); Q = U.T @ Q @ U
    v = theta(wedge(Q), b, minus1=True, tol=tol, cap=3_000_000)
    return v if np.isfinite(v) else 1e6
def named():
    D4 = np.array([[2, -1, 0, 0], [-1, 2, -1, -1], [0, -1, 2, 0], [0, -1, 0, 2.]])
    A4 = np.array([[2, -1, 0, 0], [-1, 2, -1, 0], [0, -1, 2, -1], [0, 0, -1, 2.]])
    A2A2 = np.kron(np.eye(2), np.array([[2, -1], [-1, 2.]]))
    out = {}
    for nm, Q in (('D4', D4), ('A4', A4), ('Z4', np.eye(4)), ('A2+A2', A2A2), ('A4*', np.linalg.inv(A4)), ('A2xA2(tensor)', np.kron(A2A2[:2, :2], A2A2[:2, :2]))):
        Q = Q/np.linalg.det(Q)**0.25; out[nm] = wedge(Q)
    return out
res = {'chart': chart, 'nstarts': ns, 'seed': seed, 'results': {}}
NM = named()
res['shells_wedge_D4'] = shells(NM['D4'], 2.05); res['shells_Lambda_A3'] = shells(M_of(*lambda_point(cartan_A(3))), 2.05)
for b in betas:
    ref = f_and_grad_red(p0, c, b)[0]; t0 = time.time(); rng = np.random.default_rng(seed*1000 + int(b*100)); runs = []
    nmv = {k: float(theta(W, b, minus1=True)/ref - 1) for k, W in NM.items()}
    for s in range(ns):
        if chart == 'GB':
            p = rng.normal(0, 0.5 if s % 2 == 0 else 1.0, 9)
            r = minimize(lambda x: f_and_grad_red(x, c, b, tol=1e-11), p, jac=True, method='BFGS', options=dict(gtol=1e-9*ref, maxiter=300))
            r = minimize(lambda x: f_and_grad_red(x, c, b), r.x, jac=True, method='BFGS', options=dict(gtol=1e-14*ref, maxiter=200))
            M = Mp(r.x, c); condM = float(np.linalg.cond(M)); f = float(r.fun); gn = float(np.abs(r.jac).max()/ref)
            U = lll_gram(M); sh = shells(U.T @ M @ U, 2.05)[:2] if condM < 1e8 else []
        else:
            x = rng.normal(0, 0.4 if s % 2 == 0 else 0.8, 9)
            r = minimize(lambda y: th_wedge(y, b, tol=1e-11)/ref, x, method='BFGS', jac='3-point', options=dict(gtol=1e-7, maxiter=200))
            r = minimize(lambda y: th_wedge(y, b)/ref, r.x, method='BFGS', jac='3-point', options=dict(gtol=1e-10, maxiter=100))
            f = float(th_wedge(r.x, b)); gn = float(np.abs(r.jac).max()); Q = Q_of(r.x); U = lll_gram(Q); Q = U.T @ Q @ U
            condM = float(np.linalg.cond(wedge(Q))); sh = shells(wedge(Q), 2.05)[:2]
        runs.append(dict(start=s, f=f, rel_gap=(ref - f)/ref, gnorm_rel=gn, cond=condM, shells=sh, p=[float(t) for t in r.x]))
    runs.sort(key=lambda d: d['f'])
    vals = []
    for d in runs:
        if d['gnorm_rel'] < 1e-5:
            for v in vals:
                if abs(d['f'] - v[0]) < 1e-7*ref: v[1] += 1; break
            else: vals.append([d['f'], 1, d['shells']])
    below = [d for d in runs if d['rel_gap'] > 1e-9]
    res['results'][str(b)] = dict(ref_theta_minus_1=ref, metric_rel_gap=runs[0]['rel_gap'], n_below=len(below), n_at_ref=sum(1 for d in runs if abs(d['rel_gap']) < 1e-9),
                                  n_converged=sum(1 for d in runs if d['gnorm_rel'] < 1e-5), distinct_converged=[[v[0]/ref - 1, v[1], v[2]] for v in vals],
                                  named_rel_excess=nmv, below=below[:5], max_cond_at_ref=max([d['cond'] for d in runs if abs(d['rel_gap']) < 1e-9] or [0]), seconds=time.time()-t0)
    r_ = res['results'][str(b)]
    print(chart, b, 'ref', ref, 'metric', r_['metric_rel_gap'], 'at_ref', r_['n_at_ref'], 'conv', r_['n_converged'], 'below', len(below),
          'distinct', [(float('%.3e' % v[0]), v[1]) for v in r_['distinct_converged']], 'named', {k: float('%.3e' % v) for k, v in nmv.items()}, '%.0fs' % (time.time()-t0), flush=True)
    json.dump(res, open(outf, 'w'), indent=1)
