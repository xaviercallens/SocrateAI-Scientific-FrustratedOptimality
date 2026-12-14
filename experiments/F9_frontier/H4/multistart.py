"""Multi-start minimisation of theta_M(beta) - 1 over the Narain moduli (chart G = L L^T, B). Tier X.
usage: multistart.py c nstarts seed sigma out.json beta1 beta2 ..."""
import sys, json, time, numpy as np
from scipy.optimize import minimize
from narain import *
c = int(sys.argv[1]); ns = int(sys.argv[2]); seed = int(sys.argv[3]); sigma = float(sys.argv[4]); outf = sys.argv[5]
betas = [float(x) for x in sys.argv[6:]]
name = {2: 'A2', 3: 'A3'}[c]
p0 = pack(*lambda_point(cartan_A(c))); npar = len(p0)
res = {}
for b in betas:
    rng = np.random.default_rng(seed*1000 + int(round(b*100)))
    ref = f_and_grad_red(p0, c, b)[0]
    t0 = time.time(); runs = []
    for s in range(ns):
        sg = sigma if s % 2 == 0 else 2*sigma        # half of the starts twice as wide
        p = rng.normal(0, sg, npar)
        fun = lambda x: f_and_grad_red(x, c, b)
        r = minimize(fun, p, jac=True, method='BFGS', options=dict(gtol=1e-13*ref, maxiter=400))
        r2 = minimize(fun, r.x, jac=True, method='BFGS', options=dict(gtol=1e-15*ref, maxiter=200))
        if r2.fun <= r.fun: r = r2
        M = Mp(r.x, c); sh = shells(M, 2.05)[:2] if np.isfinite(theta(M, 1.0)) else []
        runs.append(dict(start=s, f=float(r.fun), rel_gap=float((ref - r.fun)/ref), gnorm_rel=float(np.abs(r.jac).max()/ref),
                         shells=sh, p=[float(x) for x in r.x], nit=int(r.nit)))
    runs.sort(key=lambda d: d['f'])
    best = runs[0]
    # distinct local values
    vals = []
    for d in runs:
        if d['gnorm_rel'] < 1e-6 and not any(abs(d['f']-v[0]) < 1e-8*ref for v in vals): vals.append([d['f'], 1, d['shells']])
        elif d['gnorm_rel'] < 1e-6:
            for v in vals:
                if abs(d['f']-v[0]) < 1e-8*ref: v[1] += 1
    nbelow = sum(1 for d in runs if d['rel_gap'] > 1e-9)
    res[str(b)] = dict(ref_theta_minus_1=ref, best_f=best['f'], metric_rel_gap=best['rel_gap'], n_below=nbelow,
                       n_converged=sum(1 for d in runs if d['gnorm_rel'] < 1e-6), n_at_ref=sum(1 for d in runs if abs(d['rel_gap']) < 1e-9),
                       distinct_converged_values=[[v[0], v[0]/ref - 1, v[1], v[2]] for v in vals], seconds=time.time()-t0,
                       best_p=best['p'], below=[d for d in runs if d['rel_gap'] > 1e-9][:5])
    print(b, 'ref', ref, 'metric', best['rel_gap'], 'at_ref', res[str(b)]['n_at_ref'], 'conv', res[str(b)]['n_converged'],
          'below', nbelow, 'distinct', [(round(v[0]/ref-1, 10), v[1]) for v in vals], '%.0fs' % (time.time()-t0), flush=True)
    json.dump(dict(c=c, nstarts=ns, seed=seed, sigma=sigma, results=res), open(outf, 'w'), indent=1)
