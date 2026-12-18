# Exploration (float, NOT a certificate) for round F21d: support-function criterion per Niemeier class h >= 4.
# log G(s) = sum_p f_p(u_p), u_p = p^{-it} on the torus, f_p(u) = -Log(1 - p^-s u) - Log(1 - p^{11-s} u)
#            + Log(1 - alpha_p p^-s u) + Log(1 - beta_p p^-s u)  (actual Satake angles from tau(p) for p <= 5000).
# Zero of Z_h <=> log G = log|w_h| + i pi (2k+1).  For phi in (0, pi):
#   D_h(sigma, phi) = pi sin(phi) + log|w_h| cos(phi) - R(sigma, phi) > 0  =>  no zero with Re s = sigma,
#   R = sum_p max_u Re(e^{-i phi} f_p(u)).  p > 5000: max ~ p^{11-sigma} (leading order, error ~1e-5).
import json, numpy as np, sys
K = 65520 / 691
H = [4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]
tau = {int(k): v for k, v in json.load(open("tau_primes.json")).items()}
P = np.array(sorted(tau)); NU = 2048
U = np.exp(2j * np.pi * np.arange(NU) / NU)
def sieve(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0]
BIG = sieve(20_000_000); BIG = BIG[BIG > P[-1]].astype(float)
def E1(x):
    g = 0.5772156649015329; t = 0.0; term = 1.0
    for k in range(1, 200):
        term *= -x / k; t += term / k
    return -g - np.log(x) - t
def tail(sig):
    a = sig - 11
    return np.sum(BIG ** -a) + E1((a - 1) * np.log(2e7))     # sum_{p > 2e7} p^-a ~ int x^-a / log x
def curves(sig):
    F = []
    for p in P:
        r = float(p) ** -sig; t = tau[int(p)]
        c = t / (2 * float(p) ** 5.5); c = max(-1.0, min(1.0, c)); th = np.arccos(c)
        a = float(p) ** 5.5 * np.exp(1j * th)
        z = r * U
        F.append(-np.log(1 - z) - np.log(1 - float(p) ** 11 * z) + np.log(1 - a * z) + np.log(1 - np.conj(a) * z))
    return np.array(F)
PHI = np.linspace(0.02, np.pi - 0.02, 315)
def Dtable(sig):
    F = curves(sig); tl = tail(sig)
    R = np.array([np.sum(np.max(np.cos(ph) * F.real + np.sin(ph) * F.imag, axis=1)) for ph in PHI]) + tl
    out = {}
    for h in H:
        w = 1 - 24 * h / K
        D = np.pi * np.sin(PHI) + np.log(abs(w)) * np.cos(PHI) - R
        j = int(np.argmax(D)); out[h] = (D[j], PHI[j])
    # the old argument criterion (phi = pi/2, but with joint per-prime maxima and actual angles)
    out["arg"] = np.pi - R[np.argmin(abs(PHI - np.pi / 2))]
    return out
res = {}
for sig in np.arange(12.000, 12.0361, 0.002):
    if sig <= 12.0005: continue
    res[round(sig, 4)] = Dtable(sig)
    print("%.3f" % sig, "arg: %+.4f" % res[round(sig, 4)]["arg"], " ".join("h%d:%+.3f" % (h, res[round(sig, 4)][h][0]) for h in H), flush=True)
print("float threshold per h (smallest grid sigma with D > 0 at it and above):")
sigs = sorted(res)
for h in H + ["arg"]:
    ok = [s for s in sigs if all((res[t][h][0] if h != "arg" else res[t][h]) > 0 for t in sigs if t >= s)]
    best = res[ok[0]][h] if ok and h != "arg" else None
    print(h, ok[0] if ok else "none <= 12.036", "" if best is None else "phi = %.3f" % best[1])
