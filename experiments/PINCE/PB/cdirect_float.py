"""Floating reference for control C-direct of ADDENDUM_PB_B: truncated direct twisted sums at s = 3, N = 300000.
The truncation error is not bounded rigorously here (heuristically ~1e-8); this is a consistency check, not a certificate."""
import numpy as np
N = 300000
r1 = np.zeros(N + 1); k = np.arange(0, int(N ** .5) + 2); k = k[k * k <= N]
np.add.at(r1, k * k, np.where(k == 0, 1, 2))
L = 1 << int(np.ceil(np.log2(3 * (N + 1))))
r3 = np.rint(np.fft.irfft(np.fft.rfft(r1, L) ** 3, L)[:N + 1]).astype(np.int64)
n = np.arange(N + 1)
B = {"nacl": np.where(n % 2 == 0, 1, -1) * r3}
q = np.zeros(N + 1, dtype=np.int64); q[::4] = r3[: N // 4 + 1]; B["cscl"] = q - np.where(n % 8 == 3, r3, 0)
qz = q.copy(); qz[n % 8 != 0] = 0; B["zns"] = qz - np.where(n % 8 == 3, r3 // 2, 0)   # ADDENDUM_PB_ZNS (28 Dec)
for X, T in (("nacl", ()), ("nacl", (3, 5, 11, 17, 29)), ("cscl", (11,)), ("cscl", (7, 11, 19)), ("zns", ()), ("zns", (7, 11, 19))):
    b = B[X].astype(float); b[0] = 0; chi = np.ones(N + 1)
    for p in T:
        m = n.copy(); m[0] = 1; v = np.zeros(N + 1, dtype=int)
        while True:
            d = (m % p == 0) & (n > 0)
            if not d.any(): break
            v += d; m = np.where(d, m // p, m)
        chi *= np.where(v % 2 == 1, -1, 1)
    w = np.zeros(N + 1); w[1:] = n[1:] ** -3.0
    print(f"{X} T={T}: direct twisted sum at s = 3, N = {N}: {(b * chi * w).sum():+.12f}")
