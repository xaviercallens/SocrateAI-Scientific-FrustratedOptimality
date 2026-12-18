"""F21 verifier, checks 5 and 6: try to break the criteria numerically, and test the producer's "Reading".
Verifier's own double-precision code (numpy; own Euler-Maclaurin zeta; own tau table from v1_theta.py). Not a certificate.
For sigma in a list (all U(h) of the producer's table and extra lines) and t = 0.02 k <= 1500 (75000 points per line):
  - m(sigma) <= |G| <= M(sigma)?  (criteria ii, iii)
  - |Z_h(s)| >= 48h - Z_h(sigma) (h >= 1), |Z_0(s)| >= 2 a(2) 2^-sigma - Z_0(sigma)?  (criteria i, i0; true at every sigma)
  - for every h and every sampled sigma >= U(h): min_t |G - w_h| (must stay > 0)
  - range of arg G and min/max |G| (Reading), min_t |G - w_h| on every line for every h (is any zero close?)
  - per-prime Euler factor inequalities on a phase grid (Deligne both directions)
Usage: python3 -I v3_sample.py <tau.json> <producer e1b_results.json> <out.json>
"""
import sys, json, time
import numpy as np
t0 = time.time()
TAU = json.load(open(sys.argv[1])); PROD = json.load(open(sys.argv[2])); OUT = sys.argv[3]
N = 3000
n = np.arange(1, N + 1, dtype=np.float64); logn = np.log(n)
tau = np.array([float(TAU[i]) for i in range(1, N + 1)])
K = 65520 / 691
HS = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]
W = {h: 1 - 24 * h / K for h in HS}
U = {h: PROD["U"][str(h)]["U"] for h in HS}
B2J = [1 / 6, -1 / 30, 1 / 42, -1 / 30, 5 / 66, -691 / 2730, 7 / 6]

def em_tail(s):
    """Euler-Maclaurin correction for zeta(s) = sum_{n<N} n^-s + this (s scalar or array, s != 1)."""
    Nf = float(N)
    out = Nf ** (-s) / 2 + Nf ** (1 - s) / (s - 1)
    term = s * Nf ** (-s - 1); fact = 2.0
    for j, b in enumerate(B2J, start=1):
        out = out + b / fact * term
        term = term * (s + 2 * j - 1) * (s + 2 * j) / Nf ** 2
        fact *= (2 * j + 1) * (2 * j + 2)
    return out
def zeta_real(x):
    return float(np.sum(n[:-1] ** (-x)) + em_tail(np.float64(x)))
# self-test of my zeta: zeta(2) = pi^2/6, zeta(1.001), zeta(12)
assert abs(zeta_real(2.0) - np.pi ** 2 / 6) < 1e-13 and abs(zeta_real(12.0) - 691 * np.pi ** 12 / 638512875) < 1e-13
assert abs(zeta_real(1.001) - 1000.5772884760117) < 1e-9          # 1/(s-1) + gamma - gamma_1 (s-1) + ..., gamma_1 = -0.0728158455

SIGS = sorted(set([12.0005, 12.001, 12.003, 12.005, 12.01, 12.02, 12.03, 12.05, 12.1, 12.15, 12.25, 12.35, 12.45, 12.6, 12.8, 13.0]
                  + [U[h] for h in HS]))
DT = 0.02; TMAX = 1500.0
tt = DT * np.arange(1, int(round(TMAX / DT)) + 1)
stat = {sg: {"minG": np.inf, "maxG": 0.0, "maxarg": -np.inf, "minarg": np.inf, "t_minG": None, "t_maxarg": None,
             "min_i_slack": {h: np.inf for h in HS}, "minGw": {h: (np.inf, None) for h in HS}} for sg in SIGS}
real = {}
for sg in SIGS:
    z1, z11, z55 = zeta_real(sg), zeta_real(sg - 11), zeta_real(sg - 5.5)
    m = zeta_real(2 * sg) * zeta_real(2 * sg - 22) / (z1 * z11 * z55 ** 2)
    M = z1 * z11 * z55 ** 2 / zeta_real(2 * sg - 11) ** 2
    ld = float(np.sum(tau * n ** (-sg)))
    real[sg] = {"m": m, "M": M, "Zreal": {h: K * z1 * z11 + (24 * h - K) * ld for h in HS}}
CH = 1500
for c0 in range(0, len(tt), CH):
    t = tt[c0:c0 + CH]
    E = np.exp(-1j * np.outer(t, logn))                       # n^{-it}
    for sg in SIGS:
        s = sg + 1j * t
        wa = n ** (-sg); wb = n ** (-(sg - 11)); wa[-1] = 0; wb[-1] = 0          # sums over n < N
        zs = E @ wa + em_tail(s)
        zs11 = E @ wb + em_tail(s - 11)
        L = E @ (tau * n ** (-sg))
        G = zs * zs11 / L
        aG = np.abs(G); ar = np.angle(zs) + np.angle(zs11) - np.angle(L)        # continuous argument (each factor's is small)
        st = stat[sg]
        i = int(np.argmin(aG))
        if aG[i] < st["minG"]: st["minG"] = float(aG[i]); st["t_minG"] = float(t[i])
        st["maxG"] = max(st["maxG"], float(aG.max()))
        j = int(np.argmax(np.abs(ar)))
        if abs(ar[j]) > max(abs(st["maxarg"]), abs(st["minarg"])) or st["t_maxarg"] is None: st["t_maxarg"] = float(t[j])
        st["maxarg"] = max(st["maxarg"], float(ar.max())); st["minarg"] = min(st["minarg"], float(ar.min()))
        for h in HS:
            Zh = K * zs * zs11 + (24 * h - K) * L
            bound = (48 * h - real[sg]["Zreal"][h]) if h >= 1 else (2 * 196560 * 2.0 ** (-sg) - real[sg]["Zreal"][0])
            st["min_i_slack"][h] = min(st["min_i_slack"][h], float((np.abs(Zh) - bound).min()) / abs(real[sg]["Zreal"][h]))
            d = np.abs(G - W[h]); k = int(np.argmin(d))
            if d[k] < st["minGw"][h][0]: st["minGw"][h] = (float(d[k]), float(t[k]))
print(f"sampled {len(SIGS)} lines x {len(tt)} points (t <= {TMAX}, step {DT})  [{time.time()-t0:.0f}s]")

res = {"lines": {}, "violations": []}
print("\n sigma      m(sigma)   min|G|     max|G|     M(sigma)   arg G range (rad)     t(min|G|)  t(max|arg|)")
for sg in SIGS:
    st, r = stat[sg], real[sg]
    okm = st["minG"] >= r["m"] * (1 - 1e-9); okM = st["maxG"] <= r["M"] * (1 + 1e-9)
    if not okm: res["violations"].append(["ii", sg])
    if not okM: res["violations"].append(["iii", sg])
    print(f" {sg:<9} {r['m']:<10.6f} {st['minG']:<10.6f} {st['maxG']:<10.4f} {r['M']:<10.4f} [{st['minarg']:+.4f}, {st['maxarg']:+.4f}]"
          f"   {st['t_minG']:<10.2f} {st['t_maxarg']:<10.2f} {'' if okm and okM else 'VIOLATION'}")
    res["lines"][str(sg)] = {"m": r["m"], "M": r["M"], "minG": st["minG"], "maxG": st["maxG"], "arg_range": [st["minarg"], st["maxarg"]],
                             "t_minG": st["t_minG"], "min_i_slack_rel": {str(h): st["min_i_slack"][h] for h in HS},
                             "minGw": {str(h): list(st["minGw"][h]) for h in HS}}
    for h in HS:
        if st["min_i_slack"][h] < -1e-9: res["violations"].append(["i", sg, h])
print("\n criterion (i)/(i0) inequality |Z_h(s)| >= bound(sigma): min over all lines, t, h of (|Z_h| - bound)/Z_h(sigma) =",
      min(stat[sg]["min_i_slack"][h] for sg in SIGS for h in HS), "(must be >= 0)")
print("\n For each h: min over t <= 1500 of |G - w_h| on the line sigma = U(h) and on all sampled lines with sigma >= U(h)")
print("  (no zero allowed there), and on the sampled lines with sigma < U(h) (where zeros may exist)")
res["per_h"] = {}
for h in HS:
    above = [(stat[sg]["minGw"][h][0], sg, stat[sg]["minGw"][h][1]) for sg in SIGS if sg >= U[h] - 1e-12]
    below = [(stat[sg]["minGw"][h][0], sg, stat[sg]["minGw"][h][1]) for sg in SIGS if sg < U[h] - 1e-12]
    a = min(above); b = min(below) if below else None
    res["per_h"][str(h)] = {"w": W[h], "U": U[h], "min_absGw_sigma_ge_U": list(a), "min_absGw_sigma_lt_U": None if b is None else list(b)}
    print(f"  h={h:>2} w={W[h]:+.4f} U={U[h]:.3f}: sigma>=U: min|G-w| = {a[0]:.5f} ({a[0]/abs(W[h]):.3f}|w|) at sigma={a[1]}, t={a[2]:.2f}"
          + ("" if b is None else f" | sigma<U: min|G-w| = {b[0]:.5f} ({b[0]/abs(W[h]):.3f}|w|) at sigma={b[1]}, t={b[2]:.2f}"))

# ---- per-prime Euler factor inequalities (Deligne in both directions; zeta factors), phase grid
def primes(P):
    sv = np.ones(P + 1, bool); sv[:2] = False
    for i in range(2, int(P ** 0.5) + 1):
        if sv[i]: sv[i * i::i] = False
    return np.nonzero(sv)[0]
th = np.linspace(0, 2 * np.pi, 2880, endpoint=False); x = np.exp(-1j * th)
worst = {"L_low": np.inf, "L_up": np.inf, "z_low": np.inf, "z_up": np.inf}
for sg in (12.001, 12.1, 12.5, 13.4):
    for p in primes(N):
        p = int(p); tp = float(TAU[p])
        q = np.abs(1 - tp * p ** (-sg) * x + p ** (11 - 2 * sg) * x * x)       # 1/|L_p(s)|
        r = p ** (5.5 - sg)
        worst["L_up"] = min(worst["L_up"], float((q - (1 - r) ** 2).min()) / (1 - r) ** 2)   # |L_p| <= (1-r)^-2
        worst["L_low"] = min(worst["L_low"], float(((1 + r) ** 2 - q).min()) / (1 + r) ** 2)  # |L_p| >= (1+r)^-2
        for e in (sg, sg - 11):
            z = np.abs(1 - p ** (-e) * x)
            worst["z_low"] = min(worst["z_low"], float(((1 + p ** (-e)) - z).min()))
            worst["z_up"] = min(worst["z_up"], float((z - (1 - p ** (-e))).min()))
print("\n per-prime Euler factor inequalities, p <= 3000, 2880 phases, 4 sigmas: min slack (must be >= -1e-12):", worst)
res["euler_factor_slack"] = worst
if min(worst.values()) < -1e-12: res["violations"].append(["euler", worst])
# products: prod_p (1+p^-x)^-1 = zeta(2x)/zeta(x) (x = 1.5, primes <= 2e6: truncation error ~ 1e-3)
pp = primes(2000000).astype(np.float64)
print(" prod_{p<=2e6} (1+p^-1.5)^-1 =", float(np.exp(-np.sum(np.log1p(pp ** -1.5)))), " zeta(3)/zeta(1.5) =", zeta_real(3.0) / zeta_real(1.5))
# Reading: sum_p arcsin(p^-(1+eps)) partial sums: how many primes before the bound reaches pi?
for eps in (0.0, 0.03, 0.1):
    cs = np.cumsum(np.arcsin(pp ** (-(1 + eps))))
    idx = int(np.searchsorted(cs, np.pi))
    print(f" sum_p arcsin(p^-(1+{eps})): reaches pi after {idx if idx < len(pp) else '> %d' % len(pp)} primes"
          + (f" (p = {int(pp[idx])})" if idx < len(pp) else f" (sum over p <= 2e6 = {cs[-1]:.4f})"))
print("\nVIOLATIONS:", res["violations"])
json.dump(res, open(OUT, "w"), indent=1)
print(f"total {time.time()-t0:.0f}s")
