"""Floating check (not a certificate) of the multi-prime weight of ADDENDUM_PB_B section 2: for a set T of odd primes at -1,
sum_n b(n) chi_T(n) n^-s = sum_n b(n) W_s(n) n^-s with W_s(n) = prod_{p in T} l_p(n mod p). Truncated sums, N = 300000, s = 3 and 4."""
import numpy as np
N = 300000
r1 = np.zeros(N + 1); k = np.arange(0, int(N ** .5) + 2); k = k[k * k <= N]
np.add.at(r1, k * k, np.where(k == 0, 1, 2))
L = 1 << int(np.ceil(np.log2(3 * (N + 1))))
r3 = np.rint(np.fft.irfft(np.fft.rfft(r1, L) ** 3, L)[:N + 1]).astype(np.int64)
n = np.arange(N + 1)
B = {"nacl": np.where(n % 2 == 0, 1, -1) * r3}
q = np.zeros(N + 1, dtype=np.int64); q[::4] = r3[: N // 4 + 1]; B["cscl"] = q - np.where(n % 8 == 3, r3, 0)
def leg(a, p):
    a %= p
    return 0 if a == 0 else (1 if pow(int(a), (p - 1) // 2, p) == 1 else -1)
worst = 0
for X, T in (("nacl", (3, 5)), ("nacl", (3, 5, 11)), ("cscl", (7, 11)), ("cscl", (7, 11, 19))):
    b = B[X].astype(float); b[0] = 0
    chi = np.ones(N + 1)
    for p in T:
        m = n.copy(); m[0] = 1; v = np.zeros(N + 1, dtype=int)
        while True:
            d = (m % p == 0) & (n > 0)
            if not d.any(): break
            v += d; m = np.where(d, m // p, m)
        chi *= np.where(v % 2 == 1, -1, 1)
    for s in (3.0, 4.0):
        W = np.ones(N + 1)
        for p in T:
            x = p ** (-2 * s); D = (1 - x) * (1 - p * x)
            al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
            lp = np.array([al + be * (r == 0) + ga * leg(-r, p) for r in range(p)])
            W *= lp[n % p]
        w = np.zeros(N + 1); w[1:] = n[1:] ** -s
        F = (b * chi * w).sum(); G = (b * W * w).sum(); worst = max(worst, abs(F - G))
        print(f"{X} T={T} s={s}: twisted {F:+.12f}  weight formula {G:+.12f}  diff {F - G:+.2e}")
print(f"max |diff| = {worst:.2e}")
