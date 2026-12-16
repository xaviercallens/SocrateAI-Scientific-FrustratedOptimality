r"""it03 [X]: dyadic-trace bound for m(L) = min(N(L), N(L*)), covolume one, dimension d.

Lemma (hand, see RESULT.md). Let Q = Gram(L), P = Q^{-1} = Gram(L*) (dual basis), det Q = 1.
If P = sum_i lam_i v_i v_i^T with lam_i >= 0 and v_i in Z^d \ 0, then
    d = tr(Q P) = sum lam_i v_i^T Q v_i >= N(L) * sum lam_i,  so  N(L) <= d / sum lam_i.
By Voronoi [L], up to GL_d(Z) the form P lies in the cone C(Pi) = cone{v v^T : v in S(Pi)} of a perfect form Pi.
Homogeneous form: for P = sum lam_i v_i v_i^T in C(Pi) with sum lam_i = 1 and D = det P,
    m(L) <= min( N(P) / D^(1/d), d * D^(1/d) ).
If both exceed U then N(P) > U^2/d and D^(1/d) > U/d. Hence U is a valid upper bound for m on C(Pi) if
    g(U^2/d) < U/d,   g(c) := max { det(P(lam))^(1/d) : lam in simplex, v^T P(lam) v >= c for all v in Z^d }.
(The other value of D only makes it easier: g decreasing.) The set in lam is convex and log det is concave.
Here: float64 computation of the smallest U passing the test, cutting-plane on the v-constraints.
"""
import sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import perfect_forms, min_vectors, fincke_pohst


def solve_g(dy, c, V, lam0=None):
    """max log det sum lam_i dy_i  s.t. lam in simplex, v^T P v >= c (v in V). Returns (val, lam)."""
    m = len(dy)
    d = dy[0].shape[0]
    Avc = np.array([[v @ D @ v for D in dy] for v in V]) if len(V) else np.zeros((0, m))

    def P(l):
        return np.tensordot(l, dy, axes=1)

    def f(l):
        s, ld = np.linalg.slogdet(P(l))
        return 1e6 if s <= 0 else -ld

    def gr(l):
        Pl = P(l)
        try:
            Pi = np.linalg.inv(Pl)
        except np.linalg.LinAlgError:
            return np.zeros(m)
        return -np.array([np.sum(Pi * D) for D in dy])

    cons = [{"type": "eq", "fun": lambda l: np.sum(l) - 1, "jac": lambda l: np.ones(m)}]
    if len(V):
        cons.append({"type": "ineq", "fun": lambda l: Avc @ l - c, "jac": lambda l: Avc})
    best = None
    starts = [lam0] if lam0 is not None else []
    starts += [np.ones(m) / m]
    rng = np.random.default_rng(0)
    starts += [rng.dirichlet(np.ones(m)) for _ in range(3)]
    for l0 in starts:
        r = minimize(f, l0, jac=gr, constraints=cons, bounds=[(0, 1)] * m, method="SLSQP",
                     options={"maxiter": 500, "ftol": 1e-13})
        l = np.clip(r.x, 0, None)
        viol = (c - Avc @ l).max() if len(V) else -1
        if viol > 1e-7 or abs(l.sum() - 1) > 1e-7:
            continue
        val = -f(l)
        if best is None or val > best[0]:
            best = (val, l)
    return best


def g_cut(dy, c, maxit=60):
    """cutting plane: returns (log det max, lam, V) with N(P) >= c (approx) at the optimum."""
    d = dy[0].shape[0]
    V = []
    lam = None
    for it in range(maxit):
        res = solve_g(dy, c, V, lam)
        if res is None:
            return -np.inf, None, V
        val, lam = res
        P = np.tensordot(lam, dy, axes=1)
        sv = fincke_pohst(P, c * (1 - 1e-9))
        new = [np.array(z) for q, z in sv if q < c * (1 - 1e-8)]
        if not new:
            return val, lam, V
        known = {tuple(v) for v in V}
        V += [v for v in new[:40] if tuple(v) not in known]
    return val, lam, V


def bound_for_cone(name, G, lo=1.0, hi=None, tol=1e-6):
    d = len(G)
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    hi = hi or 2.0
    # test U: feasible (counterexample region nonempty) iff g(U^2/d) >= U/d, i.e. logdet >= d log(U/d)
    info = {}
    while hi - lo > tol:
        U = (lo + hi) / 2
        val, lam, V = g_cut(dy, U * U / d)
        feas = val >= d * np.log(U / d)
        info[U] = (val, d * np.log(U / d), len(V)); print(f"  {name} U={U:.7f} logdet={val:.6f} need={d*np.log(U/d):.6f} |V|={len(V)}", flush=True)
        if feas:
            lo = U
        else:
            hi = U
    return hi, info


if __name__ == "__main__":
    for d in [int(x) for x in sys.argv[1].split(",")]:
        for name, G in perfect_forms(d).items():
            U, info = bound_for_cone(name, G, lo=0.8, hi=2.0, tol=1e-6)
            print(f"d={d} cone {name}: U* = {U:.6f}", flush=True)
