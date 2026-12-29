"""P-C stage 0, P3 (tier X, floating point, NOT a certificate). Method frozen in PREREG_PC0.md section 4.
sigma_max(P, N) = largest sigma found where F(sigma, phi) = sum_{n<=N} x(n) (1-n/N)^2 n^-sigma exp(i sum_{p<=P} phi_p v_p(n))
vanishes, phi on the torus of the primes <= P (2 included), chi(p) = 1 for p > P.
x = g (reduced series), b (NaCl, control C-Z) or a2 (6 zeta(s) L(s, chi_-3), negative control).
1. 64 random starts (seed 20261229): zero at sigma0 = 1.80 (fallback 1.70, 1.60) by minimum-norm Gauss-Newton (as PB2-X);
   for a2: sigma0 in 1.05, 1.2, 1.5, 1.8, and every zero found is a failure of the control.
2. SLSQP maximises sigma subject to Re F = Im F = 0, from each zero.
3. The reported value is the largest sigma, on a 1e-4 grid below the SLSQP value, where Gauss-Newton (warm start) reaches
   |F| < 1e-10 sum |x(n) w(n)| n^-sigma.
Usage: python -I pc_search.py g|b|a2 P N out.json"""
import sys, os, json, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pc_coef import nacl_b, reduced_g, spf_table

X, P, N, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
T0 = time.time()
spf = spf_table(N)
if X == "a2":
    chi3 = np.array([0, 1, -1]); x = np.zeros(N + 1, dtype=np.int64)
    for d in range(1, N + 1): x[d::d] += chi3[d % 3]
    x = 6 * x
else:
    x = nacl_b(N)
    if X == "g": x = reduced_g(x, spf)
x[0] = 0
primes = [p for p in range(2, P + 1) if all(p % q for q in range(2, int(p ** .5) + 1))]
keep = np.nonzero(x)[0]
nk = keep.astype(float); xw = x[keep] * (1 - nk / N) ** 2; logn = np.log(nk)
# P-smooth part of each kept n and its exponent vector
d = np.ones(len(keep), dtype=np.int64); rest = keep.copy()
for p in primes:
    while True:
        m = rest % p == 0
        if not m.any(): break
        rest = np.where(m, rest // p, rest); d = np.where(m, d * p, d)
D, grp = np.unique(d, return_inverse=True)
V = np.zeros((len(primes), len(D)))
for i, p in enumerate(primes):
    r = D.copy()
    while True:
        m = r % p == 0
        if not m.any(): break
        V[i] += m; r = np.where(m, r // p, r)
print("series %s P %d (%d primes) N %d: %d terms, %d torus classes" % (X, P, len(primes), N, len(keep), len(D)), flush=True)


def amps(s):
    e = xw * np.exp(-s * logn)
    A = np.bincount(grp, weights=e, minlength=len(D))
    dA = np.bincount(grp, weights=-e * logn, minlength=len(D))
    return A, dA, np.abs(e).sum()


def F(s, phi, A=None):
    if A is None: A = amps(s)[0]
    return (A * np.exp(1j * (phi @ V))).sum()


def gn(s, phi, iters=60):
    A, _, ref = amps(s); phi = phi.copy()
    for _ in range(iters):
        e = A * np.exp(1j * (phi @ V)); f = e.sum()
        if abs(f) < 1e-10 * ref: return phi, abs(f) / ref
        J = V @ (1j * e); M = np.vstack([J.real, J.imag])
        try: step = -M.T @ np.linalg.solve(M @ M.T, np.array([f.real, f.imag]))
        except np.linalg.LinAlgError: return None, None
        nr = np.linalg.norm(step)
        if nr > 0.5: step *= 0.5 / nr
        phi = phi + step
    return None, None


def cons(z):
    f = F(z[0], z[1:]); return np.array([f.real, f.imag])


def cons_jac(z):
    A, dA, _ = amps(z[0]); ph = np.exp(1j * (z[1:] @ V))
    ds = (dA * ph).sum(); dphi = V @ (1j * A * ph)
    return np.vstack([np.concatenate([[ds.real], dphi.real]), np.concatenate([[ds.imag], dphi.imag])])


rng = np.random.default_rng(20261229)
NSTART = int(sys.argv[5]) if len(sys.argv) > 5 else 64   # addendum a1: 16 starts for P >= 401 (same first 16 draws)
starts = [rng.uniform(-np.pi, np.pi, len(primes)) for _ in range(64)][:NSTART]
out = {"series": X, "P": P, "N": N, "primes": primes, "runs": []}

# certified PB2 point (code test, PREREG section 6)
if X in ("g", "b") and P >= 41:
    cert = {3: 2.2236327585565, 5: -3.1188028080534, 11: 3.063003, 17: 3.035994, 29: 3.110900, 41: 3.101266}
    phc = np.array([cert.get(p, 0.0) for p in primes]); A, _, ref = amps(1.855)
    out["cert_point_ratio"] = float(abs(F(1.855, phc, A)) / ref)
    print("certified PB2 point: |F|/ref = %.3e" % out["cert_point_ratio"], flush=True)

best = None
s0_list = [1.05, 1.2, 1.5, 1.8] if X == "a2" else [1.80, 1.70, 1.60]
for k, st in enumerate(starts):
    z0 = None
    for s0 in s0_list:
        phi, res = gn(s0, st)
        if phi is not None: z0 = (s0, phi); break
    if z0 is None:
        out["runs"].append({"start": k, "zero0": None}); continue
    if X == "a2":
        out["runs"].append({"start": k, "zero0": z0[0], "control_failure": True}); continue
    r = minimize(lambda z: -z[0], np.concatenate([[z0[0]], z0[1]]), jac=lambda z: np.concatenate([[-1.0], np.zeros(len(z) - 1)]),
                 constraints=[{"type": "eq", "fun": cons, "jac": cons_jac}],
                 bounds=[(1.5, 2.4)] + [(None, None)] * len(primes), method="SLSQP", options={"maxiter": 500, "ftol": 1e-12})
    s_hi = float(r.x[0]); phi = r.x[1:]
    s = np.floor(s_hi * 1e4) / 1e4; got = None
    for _ in range(200):                     # walk down the 1e-4 grid until a polished zero exists
        ph2, res = gn(s, phi)
        if ph2 is not None: got = (s, ph2, res); break
        s -= 1e-4
    rec = {"start": k, "zero0": z0[0], "slsqp_sigma": s_hi, "slsqp_status": int(r.status)}
    if got:
        rec.update({"sigma": round(got[0], 4), "rel_residual": got[2], "phi": got[1].tolist()})
        if best is None or got[0] > best["sigma"]: best = dict(rec)
    out["runs"].append(rec)
    print("start %2d: sigma0 %.2f -> SLSQP %.5f -> polished %s   (%.0f s)" % (k, z0[0], s_hi, rec.get("sigma"), time.time() - T0), flush=True)

out["n_zero0"] = sum(1 for r in out["runs"] if r.get("zero0") is not None)
out["sigma_max"] = best["sigma"] if best else None
out["best"] = best
out["seconds"] = time.time() - T0
if X == "a2":
    out["control_a2"] = "PASS (no zero)" if out["n_zero0"] == 0 else "FAIL"
    print("A2 negative control:", out["control_a2"])
print("sigma_max = %s, starts with a zero: %d/64, %.0f s" % (out["sigma_max"], out["n_zero0"], out["seconds"]))
json.dump(out, open(OUT, "w"), indent=1)
