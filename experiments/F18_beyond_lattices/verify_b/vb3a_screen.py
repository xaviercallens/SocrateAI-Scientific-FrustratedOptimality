"""F18b verifier, adversarial search (screening step, numpy float64, system python).
Truncated model of the argument of H on Re s = 1.136:
  S(t) = sum_{inert p <= 200} Im Log((1-z)/(1+z)) + Im Log(1-w) - Im Log(1+3w),  z = p^-s, w = 5^-s,
for t = 0 .. T step 0.02.  Keeps the 300 heights with the largest |S| (local maxima, separated by >= 0.5).
The exact values are then computed by vb3b_exact.py; this file proves nothing by itself.
Usage: python3 -I vb3a_screen.py <T> <out.json>
"""
import sys, json, time
import numpy as np
t0 = time.time()
T = float(sys.argv[1]); SG = 1.136; DT = 0.02
P = [p for p in range(2, 200) if all(p % d for d in range(2, int(p ** 0.5) + 1)) and p % 5 in (2, 3)]
best = []
CH = 1_000_000
nt = int(T / DT)
for c0 in range(0, nt, CH):
    t = (np.arange(c0, min(c0 + CH, nt)) * DT)
    S = np.zeros_like(t)
    for p in P:
        z = p ** (-SG) * np.exp(-1j * t * np.log(p))
        S += np.angle((1 - z) / (1 + z))
    w = 5 ** (-SG) * np.exp(-1j * t * np.log(5))
    S += np.angle(1 - w) - np.angle(1 + 3 * w)
    a = np.abs(S)
    idx = np.argpartition(a, -400)[-400:]
    best += [(float(a[i]), float(t[i]), float(S[i])) for i in idx]
best.sort(reverse=True)
keep = []
for a, t, s in best:
    if all(abs(t - k[1]) >= 0.5 for k in keep):
        keep.append((a, t, s))
    if len(keep) == 300: break
print("inert primes used:", P)
print("T =", T, "points", nt, "top 5 (|S_trunc|, t, S_trunc):", keep[:5], f"[{time.time()-t0:.0f}s]")
json.dump({"T": T, "sigma": SG, "dt": DT, "primes": P, "candidates": keep}, open(sys.argv[2], "w"))
