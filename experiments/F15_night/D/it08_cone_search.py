r"""it08 [X]: targeted multistart search for min(N, N*) > 7/5 inside the perfect cones that can carry a maximiser.
Reduction used (it05, [B+C+L]): if m(L) >= U then Gram(L*) is GL_5(Z)-equivalent to P(lam) = sum lam_i v_i v_i^T with
lam in the simplex and N(P(lam)) >= U^2/5, for the D5 cone or the A5^3 cone (the A5 cone gives m <= 1.29099).
Starts: random points of F_kappa (kappa = 0.392 = (7/5)^2/5), by random LP objectives with cutting planes (it06).
Ascent: SLSQP on (lam, log tau), constraints log(v^T P v) - logdet/5 >= log tau, log(w^T P^-1 w) + logdet/5 >= log tau,
lam >= 0, sum lam = 1, with v, w refreshed from short vectors of P and P^-1 (cutting planes). Final value = true m.
"""
import sys, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import perfect_forms, min_vectors, fincke_pohst
from it06_face import poly_cuts, true_mm


def ascent(dy, lam, rounds=12):
    m = len(dy)
    d = dy.shape[1]
    Vp, Vd = [], []
    for _ in range(rounds):
        P = np.tensordot(lam, dy, axes=1)
        if np.linalg.slogdet(P)[0] <= 0:
            return 0.0, lam
        Q = np.linalg.inv(P)
        kp = {tuple(v) for v in Vp}; kd = {tuple(v) for v in Vd}
        Vp += [np.array(z) for q, z in fincke_pohst(P, 1.15 * min(np.diag(P)))[:25] if z not in kp]
        Vd += [np.array(z) for q, z in fincke_pohst(Q, 1.15 * min(np.diag(Q)))[:25] if z not in kd]
        Ap = np.array([np.outer(v, v).ravel() for v in Vp]); Ad = np.array([np.outer(w, w).ravel() for w in Vd])
        D = dy.reshape(m, -1)

        def cons(x):
            l, lt = x[:m], x[m]
            Pl = np.tensordot(l, dy, axes=1)
            s, ld = np.linalg.slogdet(Pl)
            if s <= 0:
                return -np.ones(len(Vp) + len(Vd))
            Ql = np.linalg.inv(Pl)
            a = Ap @ Pl.ravel(); b = Ad @ Ql.ravel()
            return np.concatenate([np.log(np.maximum(a, 1e-300)) - ld / d, np.log(np.maximum(b, 1e-300)) + ld / d]) - lt
        x0 = np.concatenate([lam, [np.log(max(true_mm(P), 1e-3))]])
        r = minimize(lambda x: -x[m], x0, constraints=[{"type": "eq", "fun": lambda x: x[:m].sum() - 1},
                                                      {"type": "ineq", "fun": cons}],
                     bounds=[(0, 1)] * m + [(-3, 1)], method="SLSQP", options={"maxiter": 300, "ftol": 1e-14})
        lam_new = np.clip(r.x[:m], 0, None); lam_new /= lam_new.sum()
        if true_mm(np.tensordot(lam_new, dy, axes=1)) >= true_mm(P) - 1e-12:
            lam = lam_new
        else:
            break
    return true_mm(np.tensordot(lam, dy, axes=1)), lam


if __name__ == "__main__":
    name, nstarts, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    kappa = 0.392
    G = perfect_forms(5)[name]
    _, S = min_vectors(G)
    dy = np.array([np.outer(v, v).astype(float) for v in S])
    m = len(dy)
    rng = np.random.default_rng(seed)
    V = [np.array(v) for v in S]
    out = []
    t0 = time.time()
    for k in range(nstarts):
        try:
            r, V = poly_cuts(dy, kappa, rng.normal(size=m), V)
        except RuntimeError as e:
            print(f"{name} start {k}: FAILED in start generation ({e})", flush=True)
            continue
        if r is None:
            continue
        # random interior point: mix the LP vertex with a few others / the barycentre of earlier vertices
        lam0 = r[1]
        if out:
            other = out[rng.integers(len(out))][2]
            w = rng.uniform(0.2, 0.8)
            lam0 = w * lam0 + (1 - w) * other
        try:
            val, lam = ascent(dy, lam0)
        except (RuntimeError, np.linalg.LinAlgError) as e:   # it10/it11 fix: ill-conditioned P made the enumeration explode (D5 run, start 14)
            print(f"{name} start {k}: FAILED ({e})", flush=True)
            continue
        out.append((val, k, lam0, lam))
        print(f"{name} start {k}: m = {val:.12f}  ({time.time()-t0:.0f}s)", flush=True)
    vals = np.array([o[0] for o in out])
    best = out[int(vals.argmax())]
    np.save(f"scratch/it08_{name}_s{seed}_best.npy", best[3])
    print(f"SUMMARY {name}: starts {len(out)}, max m = {vals.max():.12f}, #(m > 7/5 + 1e-9) = {(vals > 1.4 + 1e-9).sum()}, "
          f"#(|m - 7/5| < 1e-6) = {(abs(vals - 1.4) < 1e-6).sum()}")
    u, c = np.unique(np.round(vals, 6), return_counts=True)
    print("  value classes (rounded 1e-6, top 8):", list(zip(u[::-1][:8], c[::-1][:8])))
