r"""it04 [X]: the exact (nonconvex) dyadic bound on one perfect cone.

it03 relaxed  {N(P) >= U D^(1/d), D^(1/d) >= U/d}  to  {N(P) >= U^2/d, D^(1/d) >= U/d}, which is valid but loose
(in d = 3 it returns gamma'_3 = sqrt(3/2)). Here we compute
    B(Pi) = max over lam in simplex of  min( N(P)/D^(1/d), d * D^(1/d) / sum(lam) ),  P = sum lam_i v_i v_i^T,
by multistart SLSQP in epigraph form (variables lam, tau), cutting planes on the N constraints.
This is an upper bound for m(L) over P in C(Pi) (dyadic lemma) if the maximum is global (here [X] only).
"""
import sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import perfect_forms, min_vectors, fincke_pohst


def run_start(dy, l0, V, d):
    m = len(dy)

    def P(l):
        return np.tensordot(l, dy, axes=1)

    def ld(l):
        s, v = np.linalg.slogdet(P(l))
        return v if s > 0 else -50.0

    def cons_N(x):
        l, lt = x[:m], x[m]
        Pl = P(l)
        return np.array([np.log(max(v @ Pl @ v, 1e-300)) for v in V]) - ld(l) / d - lt

    def cons_D(x):
        l, lt = x[:m], x[m]
        return np.array([np.log(d) + ld(l) / d - lt])

    cons = [{"type": "eq", "fun": lambda x: np.sum(x[:m]) - 1},
            {"type": "ineq", "fun": cons_D}]
    if len(V):
        cons.append({"type": "ineq", "fun": cons_N})
    x0 = np.concatenate([l0, [-1.0]])
    r = minimize(lambda x: -x[m], x0, constraints=cons, bounds=[(0, 1)] * m + [(-5, 2)],
                 method="SLSQP", options={"maxiter": 1000, "ftol": 1e-12})
    return np.clip(r.x[:m], 0, None)


def true_bound(dy, l, d):
    P = np.tensordot(l, dy, axes=1)
    s, ldet = np.linalg.slogdet(P)
    if s <= 0:
        return 0.0, None
    D5 = np.exp(ldet / d)
    sv = fincke_pohst(P, min(P[i, i] for i in range(d)))
    N = sv[0][0]
    return min(N / D5, d * D5 / l.sum()), P


def best_on_cone(G, starts=30, seed=0, rounds=25):
    d = len(G)
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    m = len(dy)
    rng = np.random.default_rng(seed)
    best = (0, None)
    for s in range(starts):
        l = rng.dirichlet(np.ones(m) * rng.choice([0.3, 1, 3]))
        V = [np.array(v) for v in S]  # start with cone vectors
        for _ in range(rounds):
            l = run_start(dy, l, V, d)
            P = np.tensordot(l, dy, axes=1)
            if np.linalg.slogdet(P)[0] <= 0:
                break
            b, _ = true_bound(dy, l, d)
            # add short vectors of P violating the current level
            D5 = np.exp(np.linalg.slogdet(P)[1] / d)
            thr = min(P[i, i] for i in range(d))
            sv = fincke_pohst(P, thr)
            known = {tuple(v) for v in V}
            new = [np.array(z) for q, z in sv if tuple(z) not in known][:30]
            if not new:
                break
            V += new
        b, P = true_bound(dy, l, d)
        if b > best[0]:
            best = (b, l)
    return best


if __name__ == "__main__":
    d = int(sys.argv[1])
    starts = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    for name, G in perfect_forms(d).items():
        b, l = best_on_cone(G, starts=starts)
        print(f"d={d} cone {name}: best dyadic bound found (lower estimate of the cone max) = {b:.6f}", flush=True)
        np.save(f"scratch/it04_best_{name}.npy", l)
