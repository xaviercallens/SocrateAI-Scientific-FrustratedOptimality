"""PB, NEGATIVE CONTROL for stage X: the hexagonal lattice A2, r(n) = 6 sum_{d|n} (d/3) (Euler product 6 zeta(s) L(s, chi_-3)).
Every +-1 twist keeps an Euler product, so no twisted series may change sign for sigma > 1 (prediction: none on [1.05, 2.4]).
A sign change here would mean the stage-X detector reports truncation artefacts. Derived from x_scan.py.
PB, stage X (floating point, NOT a certificate). Real configurations chi(p) = +-1 of the Bohr torus for a crystal sum
Z(s) = sum_n b(n) n^-s, n = |x|^2 (lab coordinates). For each configuration, the largest sigma in [1.55, 2.4] where
F_chi(sigma) = sum b(n) chi(n) n^-sigma changes sign. Truncation n <= N with a Riesz weight (1 - n/N)^2; stability is read by
comparing N and N/2 (column 'drift'). Usage: python -I x_a2.py [N]"""
import sys, itertools, time, json
import numpy as np
X = "a2"; N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
T0 = time.time()
def r3_upto(M):
    r1 = np.zeros(M + 1); k = np.arange(0, int(M ** .5) + 2); k = k[k * k <= M]
    np.add.at(r1, k * k, np.where(k == 0, 1, 2))
    L = 1 << int(np.ceil(np.log2(3 * (M + 1))))
    f = np.fft.rfft(r1, L); r = np.fft.irfft(f ** 3, L)[:M + 1]
    return np.rint(r).astype(np.int64)
n = np.arange(N + 1)
chi3 = np.array([0, 1, -1]); r = np.zeros(N + 1, dtype=np.int64)
for d in range(1, N + 1):
    r[d::d] += chi3[d % 3]
b = 6 * r
b[0] = 0
P = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
V = np.zeros((len(P), N + 1), dtype=np.int8)
m = n.copy(); m[0] = 1
for i, p in enumerate(P):
    while True:
        d = (m % p == 0) & (n > 0)
        if not d.any(): break
        V[i] += d; m = np.where(d, m // p, m)
SIG = np.round(np.arange(1.05, 2.4001, 0.0025), 4)
def table(M):
    w = (1 - n[1:M + 1] / M) ** 2
    return (np.exp(-np.outer(np.log(n[1:M + 1]), SIG)) * w[:, None]).astype(np.float64)
T = table(N); Th = table(N // 2)
def curve(par, M, Tm):
    v = b[1:M + 1] * np.where(par[1:M + 1] == 1, -1, 1)
    return v @ Tm
def top(c):
    s = np.sign(c); idx = np.nonzero(s[:-1] * s[1:] < 0)[0]
    if len(idx) == 0: return None
    i = idx[-1]; return float(SIG[i] - c[i] * (SIG[i + 1] - SIG[i]) / (c[i + 1] - c[i]))
def run(signs):
    par = (V[: len(signs)] * (np.array(signs)[:, None] == -1)).sum(0) % 2
    a, h = top(curve(par, N, T)), top(curve(par, N // 2, Th))
    return a, (None if a is None or h is None else a - h)
cnt = 0; worst = None
for signs in itertools.product([1, -1], repeat=10):
    a, d = run(signs)
    if a is not None:
        cnt += 1
        if worst is None or a > worst[0]: worst = (a, d, signs)
print(f"a2: {cnt} of 1024 real configurations on the first 10 primes change sign on [1.05, 2.4] (prediction 0), N = {N}")
if worst: print("  largest crossing", worst)
print(f"seconds {time.time() - T0:.0f}")
