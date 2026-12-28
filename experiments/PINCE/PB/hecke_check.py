"""Check, by brute force, the Hecke-type identity r3(p^2 n) = (p + 1 - (-n/p)) r3(n) - p r3(n/p^2) for odd p, and r3(4n) = r3(n).
These identities let a +-1 twist at a prime p be written through finitely many periodic lattice sums (design note EVALUATOR.md)."""
import sys
M = 4000
import numpy as np
K = 49 * M
r1 = np.zeros(K + 1); k = np.arange(0, int(K ** .5) + 2); k = k[k * k <= K]
np.add.at(r1, k * k, np.where(k == 0, 1, 2))
Lf = 1 << int(np.ceil(np.log2(3 * (K + 1))))
r = [int(v) for v in np.rint(np.fft.irfft(np.fft.rfft(r1, Lf) ** 3, Lf)[:K + 1])]
assert r[:7] == [1, 6, 12, 8, 6, 24, 24], r[:7]   # direct values of r3(0..6)
def leg(a, p):
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)
bad = 0
for n in range(1, M + 1):
    if r[4 * n] != r[n]: bad += 1
for p in (3, 5, 7):
    for n in range(1, M + 1):
        rhs = (p + 1 - leg(-n, p)) * r[n] - (p * r[n // (p * p)] if n % (p * p) == 0 else 0)
        if r[p * p * n] != rhs: bad += 1; print("FAIL", p, n, r[p * p * n], rhs)
print(f"n <= {M}, p in (2: r3(4n)=r3(n); 3, 5, 7: Hecke): failures = {bad}")
sys.exit(1 if bad else 0)
