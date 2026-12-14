"""Tier X (floating point, NOT certified): sup of u such that F(u, z) = sum_{n<=N} b(n) z(n) n^-u = 0 for some
completely multiplicative unimodular z with free angles at the primes p <= PMAX and z_p = +1 beyond.
Cases: zeta tails T_j (b(n) = 1 for n >= j, 0 below), j = 2, 3, 4; extremal theta series of ranks 24, 48, 72
(b from theta_b_*.json, exact coefficients exported as floats).  u = s - (k-1).
Method: (1) all sign patterns z_p = +-1 (F real): largest real root in u; (2) SLSQP max u s.t. F = 0 from the best
patterns and from random starts; (3) above the best value, multi-start minimisation of |F|^2 (must stay > 0).
Run: python torus_x.py   (numpy + scipy)
"""
import json, itertools, time, sys
import numpy as np
from scipy.optimize import minimize, brentq
rng = np.random.default_rng(20261214)
N = 20000
PR = [2, 3, 5, 7, 11, 13]
n = np.arange(1, N + 1)
V = np.zeros((N, len(PR)))
for i, p in enumerate(PR):
    q = p
    while q <= N:
        V[q - 1::q, i] += 1
        q *= p
logn = np.log(n)


def terms(u, th, b):
    return b * np.exp(-u * logn + 1j * (V @ th))


def F(u, th, b):
    return np.sum(terms(u, th, b))


def study(name, b, ulo=1.05, uhi=6.0):
    t0 = time.time()
    lead = int(np.nonzero(b)[0][0]) + 1
    us = np.linspace(uhi, ulo, 100)
    P = np.exp(-np.outer(us, logn))
    best = []
    for sg in itertools.product((0, 1), repeat=len(PR)):
        th = np.pi * np.array(sg, float)
        w = b * np.cos(V @ th)
        vals = P @ w
        f = lambda u: float(np.sum(w * np.exp(-u * logn)))
        for i in range(len(us) - 1):
            if vals[i] * vals[i + 1] < 0:
                best.append((brentq(f, us[i + 1], us[i], xtol=1e-13), sg))
                break
    if not best:
        out = {"name": name, "u_sign_patterns": None, "note": "no real root for any sign pattern in [1.05, 6]"}
        print(json.dumps(out), flush=True)
        return out
    best.sort(reverse=True)
    u_sign, sg_best = best[0]
    sc = float(lead) ** u_sign          # fixed scale (Tier X conditioning only)

    def cfun(x):
        v = F(x[0], x[1:], b) * sc
        return np.array([v.real, v.imag])

    def cjac(x):
        t = terms(x[0], x[1:], b) * sc
        cols = [-(t * logn).sum()] + [(1j * t * V[:, i]).sum() for i in range(len(PR))]
        return np.array([[c.real for c in cols], [c.imag for c in cols]])

    obj_grad = np.concatenate(([-1.0], np.zeros(len(PR))))
    bnds = [(ulo, uhi)] + [(None, None)] * len(PR)
    starts = [np.concatenate(([u0 - 0.02], np.pi * np.array(sg, float) + 0.05 * rng.standard_normal(len(PR)))) for u0, sg in best[:4]]
    starts += [np.concatenate(([rng.uniform(ulo + 0.1, min(uhi, u_sign + 0.5))], rng.uniform(0, 2 * np.pi, len(PR)))) for _ in range(12)]
    u_slsqp = -1.0; x_best = None; nconv = 0
    for x0 in starts:
        r = minimize(lambda x: -x[0], x0, jac=lambda x: obj_grad, bounds=bnds,
                     constraints=[{"type": "eq", "fun": cfun, "jac": cjac}], method="SLSQP", options={"maxiter": 200, "ftol": 1e-13})
        res = abs(F(r.x[0], r.x[1:], b)) * sc
        if res < 1e-9:
            nconv += 1
            if r.x[0] > u_slsqp:
                u_slsqp, x_best = float(r.x[0]), r.x.copy()
    ub = max(u_sign, u_slsqp)
    above = {}
    for d in (0.01, 0.05):
        def g(th):
            t = terms(ub + d, th, b) * sc
            v = t.sum()
            gr = np.array([2 * (np.conj(v) * (1j * t * V[:, i]).sum()).real for i in range(len(PR))])
            return abs(v) ** 2, gr
        mn = 1e9
        for t in range(12):
            x0 = rng.uniform(0, 2 * np.pi, len(PR)) if t else np.pi * np.array(sg_best, float)
            r = minimize(g, x0, jac=True, method="L-BFGS-B")
            mn = min(mn, float(np.sqrt(r.fun)))
        above[str(d)] = mn
    out = {"name": name, "u_sign_patterns": u_sign, "best_pattern_minus_at": [PR[i] for i in range(len(PR)) if sg_best[i]],
           "second_pattern": [best[1][0], [PR[i] for i in range(len(PR)) if best[1][1][i]]] if len(best) > 1 else None,
           "u_slsqp": u_slsqp, "slsqp_converged": nconv, "slsqp_starts": len(starts),
           "theta_slsqp_mod_2pi": [float(v) for v in np.mod(x_best[1:], 2 * np.pi)] if x_best is not None else None,
           "min_absF_scaled_above": above, "seconds": time.time() - t0}
    print(json.dumps(out), flush=True)
    return out


if __name__ == "__main__":
    res = []
    for j in (2, 3, 4):
        b = np.where(n >= j, 1.0, 0.0)
        res.append(study(f"zeta tail T_{j}", b))
    for rank in (24, 48, 72):
        d = json.load(open(f"theta_b_{rank}.json"))
        b = np.array(d["b"][1:N + 1])
        res.append(study(f"extremal theta rank {rank}", b))
    # negative control: E_8-type series b(n) = sigma_3(n)/n^3 (pure Euler product, no zero for u > 1)
    s3 = np.zeros(N + 1)
    for dd in range(1, N + 1):
        s3[dd::dd] += float(dd) ** 3
    b = s3[1:] / n.astype(float) ** 3
    res.append(study("control: sigma_3(n)/n^3 (E_8), expect no root", b))
    json.dump(res, open("torus_x.json", "w"), indent=1)
