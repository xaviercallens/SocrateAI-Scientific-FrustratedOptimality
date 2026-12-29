"""SIGMA-PC 1A: pad for the untrusted Rust search of strip [s1, s2] (frozen rule, PREREG_PC1A.md section 3).
The Rust search uses slack_search = NS(mid) + T(mid) + 1e-7 + pad; the checker uses slack = NS(s1) + T(s1) + E(s1, s2).
pad = slack_checker - (NS(mid) + T(mid)) + 0.01, in floating point (F42 lesson: the search must carry the checker's slack).
Prints the pad with 4 decimals. Usage: python -I pad_for.py s1 s2 [M N]"""
import sys, math
import numpy as np
s1, s2 = float(sys.argv[1]), float(sys.argv[2]); M = int(sys.argv[3]) if len(sys.argv) > 3 else 13; N = int(sys.argv[4]) if len(sys.argv) > 4 else 20000
mid = (s1 + s2) / 2
r1 = np.zeros(N + 1); k = np.arange(0, int(N ** .5) + 2); k = k[k * k <= N]; np.add.at(r1, k * k, np.where(k == 0, 1, 2))
L = 1 << int(np.ceil(np.log2(3 * (N + 1)))); r3 = np.rint(np.fft.irfft(np.fft.rfft(r1, L) ** 3, L)[:N + 1])
n = np.arange(N + 1); rest = n.copy()
for p in [p for p in range(2, M + 1) if all(p % q for q in range(2, int(p ** .5) + 1))]:
    for _ in range(40): m = (rest % p == 0) & (rest > 0); rest = np.where(m, rest // p, rest)
sm = (rest == 1) & (r3 > 0); ns = (rest != 1) & (r3 > 0); sm[0] = ns[0] = False
def T(s):
    R = math.sqrt(N); H = math.sqrt(3) / 2
    return (R / (R - H)) ** (2 * s) * 4 * math.pi * (R - H) ** (3 - 2 * s) / (2 * s - 3)
NS = lambda s: (r3[ns] * n[ns].astype(float) ** -s).sum()
E = (r3[sm] * n[sm].astype(float) ** -s1 * np.log(n[sm])).sum() * (s2 - s1) / 2
pad = NS(s1) + T(s1) + E - (NS(mid) + T(mid)) + 0.01
print("%.4f" % pad)
