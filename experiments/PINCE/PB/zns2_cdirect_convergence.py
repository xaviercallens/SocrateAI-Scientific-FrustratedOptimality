"""C-direct reference of ADDENDUM_PB_ZNS2b: sharp direct sums at s = 3 for N = 3e5, 1e6, 3e6 (float, no rigorous bound). Usage: python -I zns2_cdirect_convergence.py 2 | 2,3,17"""
import numpy as np
import sys
TT = [int(p) for p in sys.argv[1].split(",")]
for N in (300000, 1000000, 3000000):
    r1 = np.zeros(N + 1); k = np.arange(0, int(N ** .5) + 2); k = k[k * k <= N]
    np.add.at(r1, k * k, np.where(k == 0, 1, 2))
    L2 = 1 << int(np.ceil(np.log2(3 * (N + 1))))
    r3 = np.rint(np.fft.irfft(np.fft.rfft(r1, L2) ** 3, L2)[:N + 1]).astype(np.int64)
    n = np.arange(N + 1)
    qz = np.zeros(N + 1, dtype=np.int64); qz[::4] = r3[: N // 4 + 1]; qz[n % 8 != 0] = 0
    b = (qz - np.where(n % 8 == 3, r3 // 2, 0)).astype(float); b[0] = 0
    v = np.zeros(N + 1, dtype=int)
    for P in TT:
      m = n.copy(); m[0] = 1
      while True:
          d = (m % P == 0) & (n > 0)
          if not d.any(): break
          v += d; m = np.where(d, m // P, m)
    chi = np.where(v % 2 == 1, -1.0, 1.0)
    w = np.zeros(N + 1); w[1:] = n[1:] ** -3.0
    print(N, f"{(b * chi * w).sum():+.13f}", f"riesz {(b*chi*w*(1-n/N)**2).sum():+.13f}")
