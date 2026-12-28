"""Floating check (not a certificate) of the one-prime reduction used in EVALUATOR.md: for an odd prime p and the real twist
chi(p) = -1 (chi = +1 elsewhere),  F_chi(s) = Z(s) - 2 E_1(s) / ((1 - p^-2s)(1 - p^(1-2s))),  E_1 = sum over p || n of b(n) n^-s.
Direct truncated sums at sigma = 3 and 4, N = 300000 (truncation error ~ 1e-7 at sigma 3)."""
import numpy as np
N = 300000
r1 = np.zeros(N + 1); k = np.arange(0, int(N ** .5) + 2); k = k[k * k <= N]
np.add.at(r1, k * k, np.where(k == 0, 1, 2))
L = 1 << int(np.ceil(np.log2(3 * (N + 1))))
r3 = np.rint(np.fft.irfft(np.fft.rfft(r1, L) ** 3, L)[:N + 1]).astype(np.int64)
n = np.arange(N + 1)
B = {"nacl": np.where(n % 2 == 0, 1, -1) * r3}
q = np.zeros(N + 1, dtype=np.int64); q[::4] = r3[: N // 4 + 1]; B["cscl"] = q - np.where(n % 8 == 3, r3, 0)
worst = 0
for X, b in B.items():
    b = b.astype(float); b[0] = 0
    for p in (3, 7, 11):
        v = np.zeros(N + 1, dtype=int); m = n.copy(); m[0] = 1
        while True:
            d = (m % p == 0) & (n > 0)
            if not d.any(): break
            v += d; m = np.where(d, m // p, m)
        for s in (3.0, 4.0):
            w = np.zeros(N + 1); w[1:] = n[1:] ** -s
            Z = (b * w).sum(); F = (b * w * np.where(v % 2 == 1, -1, 1)).sum(); E1 = (b * w * (v == 1)).sum()
            x = p ** (-2 * s); pred = Z - 2 * E1 / ((1 - x) * (1 - p * x))
            worst = max(worst, abs(F - pred)); print(f"{X} p={p} s={s}: direct {F:+.12f}  formula {pred:+.12f}  diff {F - pred:+.2e}")
print("max |diff| =", f"{worst:.2e}")
