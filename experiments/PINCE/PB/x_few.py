"""PB, stage X, few twisted primes (configurations with RMIN..RMAX (default 1..3) primes at -1 among the first 10). Derived from x_scan.py.
PB, stage X (floating point, NOT a certificate). Real configurations chi(p) = +-1 of the Bohr torus for a crystal sum
Z(s) = sum_n b(n) n^-s, n = |x|^2 (lab coordinates). For each configuration, the largest sigma in [1.55, 2.4] where
F_chi(sigma) = sum b(n) chi(n) n^-sigma changes sign. Truncation n <= N with a Riesz weight (1 - n/N)^2; stability is read by
comparing N and N/2 (column 'drift'). Usage: python -I x_few.py nacl|cscl|zns [N]"""
import sys, itertools, time, json
import numpy as np
X = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 400000
T0 = time.time()
def r3_upto(M):
    r1 = np.zeros(M + 1); k = np.arange(0, int(M ** .5) + 2); k = k[k * k <= M]
    np.add.at(r1, k * k, np.where(k == 0, 1, 2))
    L = 1 << int(np.ceil(np.log2(3 * (M + 1))))
    f = np.fft.rfft(r1, L); r = np.fft.irfft(f ** 3, L)[:M + 1]
    return np.rint(r).astype(np.int64)
r3 = r3_upto(N); n = np.arange(N + 1)
if X == "nacl":   # rock salt, unit spacing: q(x) = (-1)^(x1+x2+x3) = (-1)^n
    b = np.where(n % 2 == 0, 1, -1) * r3
elif X == "cscl":  # lab coords of h117: |a_cscl(n)| = [4|n] r3(n/4) + [n=3 mod 8] r3(n); sign + on 4|n, - on 3 mod 8
    q = np.zeros(N + 1, dtype=np.int64); q[::4] = r3[: N // 4 + 1]; b = q - np.where(n % 8 == 3, r3, 0)
elif X == "zns":
    q = np.zeros(N + 1, dtype=np.int64); q[::4] = r3[: N // 4 + 1]; q[n % 8 != 0] = 0; b = q - np.where(n % 8 == 3, r3 // 2, 0)
b[0] = 0
P = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
V = np.zeros((len(P), N + 1), dtype=np.int8)
m = n.copy(); m[0] = 1
for i, p in enumerate(P):
    while True:
        d = (m % p == 0) & (n > 0)
        if not d.any(): break
        V[i] += d; m = np.where(d, m // p, m)
SIG = np.round(np.arange(1.55, 2.4001, 0.0025), 4)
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
import itertools as it, os
RMIN, RMAX = int(os.environ.get("RMIN", 1)), int(os.environ.get("RMAX", 3))
out = []
for r in range(RMIN, RMAX + 1):
    for S in it.combinations(range(10), r):
        signs = [1] * 12
        for i in S: signs[i] = -1
        a, d = run(signs)
        out.append((a if a is not None else -1, d, [P[i] for i in S]))
out.sort(key=lambda r: -r[0])
print(f"{X}: configurations with {RMIN} to {RMAX} primes at -1 among the first 10, N = {N}")
for a, d, S in out[:12]:
    print(f"  twisted {S}: sigma_R ~ {a:.4f}  drift(N vs N/2) {d if d is None else round(d, 4)}")
for r in range(RMIN, RMAX + 1):
    b_ = max((o for o in out if len(o[2]) == r), key=lambda o: o[0]); print(f"best with {r} twisted: {b_[2]} sigma_R ~ {b_[0]:.4f}")
print(f"seconds {time.time() - T0:.0f}")
json.dump({"crystal": X, "N": N, "rows": out}, open(f"x_few_{X}_r{RMIN}{RMAX}.json" if (RMIN, RMAX) != (1, 3) else f"x_few_{X}.json", "w"), indent=0)
