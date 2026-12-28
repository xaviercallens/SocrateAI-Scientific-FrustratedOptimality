"""Floating check (s = 3 and 4, far from any root) of the 2-adic reduction of ADDENDUM_PB_ZNS2 for ZnS, T = {2} u T_odd:
F_chi(s) = sum_n b(n) chi(n) n^-s  =  sum_{r} r3(r) Vt(r) (4r)^-s  -  (1/2) sum_{n = 3 mod 8} r3(n) W(n) n^-s,
W = Hecke weight of the odd primes (periodic mod q), L = ord_q(4), D = 1 - 4^(-L s),
Vt(r) = [r odd] sum_{i<L} 4^(-(i+1)s) W(4^(i+2) r)/D  -  [r = 2 mod 4] sum_{i<L} 4^(-i s) W(4^(i+1) r)/D,  Vt = 0 on 4 | r.
Truncation N = 300000 on the left, r <= N/4 on the right; no rigorous bound (consistency only)."""
import numpy as np, sys
N = 300000
r1 = np.zeros(N + 1); k = np.arange(0, int(N ** .5) + 2); k = k[k * k <= N]
np.add.at(r1, k * k, np.where(k == 0, 1, 2))
L2 = 1 << int(np.ceil(np.log2(3 * (N + 1))))
r3 = np.rint(np.fft.irfft(np.fft.rfft(r1, L2) ** 3, L2)[:N + 1]).astype(np.int64)
n = np.arange(N + 1)
qz = np.zeros(N + 1, dtype=np.int64); qz[::4] = r3[: N // 4 + 1]; qz[n % 8 != 0] = 0
b = (qz - np.where(n % 8 == 3, r3 // 2, 0)).astype(float); b[0] = 0
def leg(a, p):
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)
def val(m, p):
    v = 0
    while m % p == 0: m //= p; v += 1
    return v
for Todd in ((), (3,), (3, 17), (7, 11, 19)):
    T = (2,) + Todd; q = int(np.prod(Todd)) if Todd else 1
    chi = np.array([1.0] + [(-1.0) ** sum(val(int(m), p) for p in T) for m in range(1, N + 1)])
    Lq = 1
    while pow(4, Lq, q) != 1 % q: Lq += 1
    for s in (3.0, 4.0):
        lhs = (b * chi * np.where(n > 0, n.astype(float), 1.0) ** -s)[1:].sum()
        def W(m):
            v = 1.0
            for p in Todd:
                x = p ** (-2 * s); D = (1 - x) * (1 - p * x)
                al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
                r = m % p; v *= al + (be if r == 0 else 0) + ga * leg(-r, p)
            return v
        Wq = np.array([W(m) for m in range(q)])
        D = 1 - 4.0 ** (-Lq * s)
        Vt = np.zeros(4 * q)
        for r in range(4 * q):
            if r % 2 == 1: Vt[r] = sum(4.0 ** (-(i + 1) * s) * Wq[(4 ** (i + 2) * r) % q] for i in range(Lq)) / D
            elif r % 4 == 2: Vt[r] = -sum(4.0 ** (-i * s) * Wq[(4 ** (i + 1) * r) % q] for i in range(Lq)) / D
        R = N // 4; rr = np.arange(1, R + 1)
        rhs1 = (r3[1:R + 1] * Vt[rr % (4 * q)] * (4.0 * rr) ** -s).sum()
        odd = n[(n % 8 == 3)]
        rhs2 = -0.5 * (r3[odd] * Wq[odd % q] * odd.astype(float) ** -s).sum()
        print(f"T={T} q={q} L={Lq} s={s}: direct {lhs:+.12f}  reduced {rhs1 + rhs2:+.12f}  diff {abs(lhs - rhs1 - rhs2):.2e}", flush=True)
