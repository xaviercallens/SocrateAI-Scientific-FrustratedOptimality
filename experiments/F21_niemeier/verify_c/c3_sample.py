"""F21c verifier: try to break |Im log G(s)| <= A(sigma) numerically (numpy floats, own code; NOT a certificate).
G(s) = zeta(s) zeta(s-11) / L(Delta, s). On a line Re s = sigma > 12, G has no zero or pole, G(sigma) > 0 and
log G(sigma) is real, so Im log G(sigma + it) is the continuous argument of G along the line starting from 0 at t = 0.
 - tau(n), n <= 400, from Delta = q prod (1 - q^n)^24 (exact integers);
 - zeta(s), L(Delta, s): Dirichlet sums over n <= 400 (tails < 1e-13 at sigma >= 12);
 - zeta(s - 11): Euler-Maclaurin, N = 2000, 6 Bernoulli terms.
Part 2: for the worst t of each line, the branch is re-derived by continuation in sigma from sigma = 40 (where
|log G| <= A(40) ~ 1e-9, so the principal argument is the right one), step 0.005.
Usage: python3 -I c3_sample.py <out.json>
"""
import sys, json, math, time
import numpy as np
t0 = time.time()
NT = 400; NZ = 2000; TMAX = 1500.0; DT = 0.01
SIGS = [12.035, 12.04, 12.05, 12.06, 12.08, 12.10, 12.15, 12.20]
A_REF = {12.035: 3.134569545248775, 12.04: 3.006780827078834, 12.05: 2.794978239105512, 12.06: 2.623811019474283,
         12.08: 2.357904357510089, 12.10: 2.155866209808570, 12.15: 1.800518331792826, 12.20: 1.559632218000024}  # c1_recompute.py
# tau
c = [0] * (NT + 1); c[0] = 1
for n in range(1, NT + 1):
    for _ in range(24):
        for k in range(NT, n - 1, -1): c[k] -= c[k - n]
tau = [0] + c[:NT]          # tau[n] = coefficient of q^(n-1) in prod
assert tau[1:8] == [1, -24, 252, -1472, 4830, -6048, -16744] and tau[11] == 534612
TAU = np.array(tau[1:], dtype=float); LN = np.log(np.arange(1, NZ)); LNT = LN[:NT]
B = [1 / 6, -1 / 30, 1 / 42, -1 / 30, 5 / 66, -691 / 2730]

def G_of(sig, t):
    """t: 1-d array. returns G(sig + i t)."""
    E = np.exp(-1j * np.outer(t, LN))                         # n^{-it}, n < NZ
    return G_from_E(sig, t, E)

def G_from_E(sig, t, E):
    s = sig + 1j * t
    z12 = E[:, :NT] @ np.exp(-sig * LNT)
    L = E[:, :NT] @ (TAU * np.exp(-sig * LNT))
    u = s - 11.0
    z1 = E @ np.exp(-(sig - 11.0) * LN)
    Nu = np.exp(-u * math.log(NZ))
    z1 = z1 + NZ * Nu / (u - 1) + Nu / 2
    term = u * Nu / NZ; fact = 2.0
    for k in range(1, 7):
        z1 = z1 + B[k - 1] / fact * term
        term = term * (u + 2 * k - 1) * (u + 2 * k) / NZ ** 2; fact *= (2 * k + 1) * (2 * k + 2)
    return z12 * z1 / L

res = {"lines": {}, "test_points": []}
npts = int(round(TMAX / DT)) + 1
tt = np.arange(npts) * DT
Gall = {s: np.empty(npts, dtype=complex) for s in SIGS}
CH = 2000
for i in range(0, npts, CH):
    t = tt[i:i + CH]; E = np.exp(-1j * np.outer(t, LN))
    for s in SIGS: Gall[s][i:i + CH] = G_from_E(s, t, E)
print(f"evaluated {len(SIGS)} lines x {npts} points [{time.time()-t0:.0f}s]", flush=True)
worst = {}
for s in SIGS:
    g = Gall[s]; ang = np.angle(g); th = np.unwrap(ang)
    assert abs(th[0]) < 1e-12 and g[0].real > 0
    step = np.max(np.abs(np.diff(th))); wraps = int(np.sum(np.abs(np.diff(ang)) > math.pi))
    k = int(np.argmax(np.abs(th))); big = np.where(tt > 1.0)[0]; k2 = int(big[np.argmax(np.abs(th[big]))])
    kmin = int(np.argmin(g.real)); 
    d = {"A": A_REF[s], "max_abs_ImlogG": float(abs(th[k])), "at_t": float(tt[k]), "signed": float(th[k]),
         "max_abs_for_t_gt_1": float(abs(th[k2])), "at_t_gt_1": float(tt[k2]), "max_pos": float(th.max()), "t_max_pos": float(tt[int(np.argmax(th))]),
         "max_step_between_samples": float(step), "principal_wraps": wraps,
         "ratio_to_A": float(abs(th[k]) / A_REF[s]), "min_Re_G": float(g.real[kmin]), "t_min_Re_G": float(tt[kmin]),
         "min_absG": float(np.abs(g).min()), "max_absG": float(np.abs(g).max())}
    res["lines"][f"{s:.3f}"] = d; worst[s] = [float(tt[k]), float(tt[k2]), float(tt[int(np.argmax(th))])]
    print(f"sigma={s:.3f} A={A_REF[s]:.6f} max|Im log G|={d['max_abs_ImlogG']:.6f} at t={d['at_t']:.2f} ; for t>1: {d['max_abs_for_t_gt_1']:.6f} at t={d['at_t_gt_1']:.2f} ; "
          f"max(+)={d['max_pos']:.6f} at t={d['t_max_pos']:.2f} ; max step={step:.4f} wraps={wraps} ; min Re G={d['min_Re_G']:.5f} ; |G| in [{d['min_absG']:.4f},{d['max_absG']:.3f}] ; "
          f"violation of A: {d['max_abs_ImlogG'] > A_REF[s]} ; reaches pi: {d['max_abs_ImlogG'] >= math.pi}", flush=True)
# Part 2: continuation in sigma from 40 for the worst t
sg = np.arange(40.0, 12.035 - 1e-9, -0.005); sg = np.append(sg, 12.035)
for s in SIGS:
    for tw in worst[s]:
        path = np.array([s2 for s2 in sg if s2 > s] + [s])
        g = np.array([G_of(float(s2), np.array([tw]))[0] for s2 in path])
        th = np.unwrap(np.angle(g)); assert abs(th[0]) < 1e-6
        k = int(round(tw / DT)); line = float(np.unwrap(np.angle(Gall[s]))[k])
        print(f"continuation in sigma: sigma={s:.3f} t={tw:.2f}  Im log G = {th[-1]:+.9f}  along-the-line value {line:+.9f}  diff {th[-1]-line:.1e}")
        res.setdefault("continuation", []).append({"sigma": s, "t": tw, "from_sigma_40": float(th[-1]), "along_line": line})
# test points for an external check of G (flint acb), written to JSON
for s, tw in [(12.035, 0.0), (12.035, 0.37), (12.035, 14.0), (12.035, 1083.42), (12.2, 1499.99), (12.05, 777.77)]:
    g = G_of(s, np.array([tw]))[0]; res["test_points"].append({"sigma": s, "t": tw, "re": float(g.real), "im": float(g.imag)})
res["tau"] = tau[1:NT + 1]
json.dump(res, open(sys.argv[1], "w"), indent=1); print(f"total {time.time()-t0:.0f}s")
