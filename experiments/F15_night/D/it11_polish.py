r"""it11 [X]: are the D5-cone end-points 1.390907 / 1.390388 (it08, run 2) true local maxima of m, or artefacts of
the cone restriction (the ascent in it08 cannot leave the cone C(D5))? Free ascent on Sym(5): variables = the 15 entries
of P (Gram of L*), epigraph SLSQP with constraints log(v^T P v) - logdet/5 >= log tau, log(w^T P^-1 w) + logdet/5 >= log tau,
cutting planes on v, w, plus random restarts from small perturbations. Shells of the final L, L* are printed.
"""
import sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import perfect_forms, min_vectors, fincke_pohst
from it06_face import true_mm

iu = np.triu_indices(5)


def to_P(x):
    P = np.zeros((5, 5)); P[iu] = x; return P + np.triu(P, 1).T


def polish(P, rounds=15):
    x = P[iu].copy()
    Vp, Vd = [], []
    for _ in range(rounds):
        P = to_P(x); Q = np.linalg.inv(P)
        kp = {tuple(v) for v in Vp}; kd = {tuple(v) for v in Vd}
        Vp += [np.array(z) for q, z in fincke_pohst(P, 1.2 * min(np.diag(P)))[:30] if z not in kp]
        Vd += [np.array(z) for q, z in fincke_pohst(Q, 1.2 * min(np.diag(Q)))[:30] if z not in kd]
        Ap = np.array([np.outer(v, v).ravel() for v in Vp]); Ad = np.array([np.outer(w, w).ravel() for w in Vd])

        def cons(y):
            Py = to_P(y[:15]); s, ld = np.linalg.slogdet(Py)
            if s <= 0:
                return -np.ones(len(Vp) + len(Vd))
            Qy = np.linalg.inv(Py)
            return np.concatenate([np.log(np.maximum(Ap @ Py.ravel(), 1e-300)) - ld / 5,
                                   np.log(np.maximum(Ad @ Qy.ravel(), 1e-300)) + ld / 5]) - y[15]
        y0 = np.concatenate([x, [np.log(true_mm(P))]])
        r = minimize(lambda y: -y[15], y0, constraints=[{"type": "ineq", "fun": cons},
                     {"type": "eq", "fun": lambda y: np.linalg.slogdet(to_P(y[:15]))[1]}],
                     method="SLSQP", options={"maxiter": 400, "ftol": 1e-15})
        if true_mm(to_P(r.x[:15])) >= true_mm(P) - 1e-13:
            x = r.x[:15]
        else:
            break
    return to_P(x)


def shells(M, r2=2.7):
    sv = fincke_pohst(M, r2)
    u, c = np.unique(np.round([q for q, z in sv], 5), return_counts=True)
    return [(float(a), 2 * int(b)) for a, b in zip(u, c)]


if __name__ == "__main__":
    rng = np.random.default_rng(5)
    for f in sys.argv[1:]:
        G = perfect_forms(5)["D5"]
        _, S = min_vectors(G)
        dy = np.array([np.outer(v, v).astype(float) for v in S])
        lam = np.load(f)
        P = np.tensordot(lam, dy, axes=1); P /= np.linalg.det(P) ** 0.2
        m0 = true_mm(P)
        print(f"{f}: start m = {m0:.12f}; L* shells {shells(P)[:3]}; L shells {shells(np.linalg.inv(P))[:3]}")
        P1 = polish(P)
        print(f"  free ascent: m = {true_mm(P1):.12f}")
        best = true_mm(P1)
        for k in range(20):
            E = rng.normal(size=(5, 5)); E = (E + E.T) * 1e-3
            P2 = polish(P1 + E)
            best = max(best, true_mm(P2))
        print(f"  20 perturbed restarts (1e-3): best m = {best:.12f}")
        print(f"  shells after ascent: L* {shells(P1)[:4]}  L {shells(np.linalg.inv(P1))[:4]}")
