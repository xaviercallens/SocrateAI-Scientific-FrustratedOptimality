"""PB, stage X (floating point, NOT a certificate). Real configurations chi(p) = +-1 of the Bohr torus for a crystal sum
Z(s) = sum_n b(n) n^-s, n = |x|^2 (lab coordinates). For each configuration, the largest sigma in [1.55, 2.4] where
F_chi(sigma) = sum b(n) chi(n) n^-sigma changes sign. Truncation n <= N with a Riesz weight (1 - n/N)^2; stability is read by
comparing N and N/2 (column 'drift'). Usage: python -I x_scan.py nacl|cscl|zns [N]"""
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
res = {}
for k in (10, 12):
    best = []
    for signs in itertools.product([1, -1], repeat=k):
        a, d = run(signs)
        if a is not None: best.append((a, d, signs))
    best.sort(key=lambda r: -r[0]); res[k] = best[:8]
    print(f"{X}: real configurations on the first {k} primes (others +1), N = {N}: {len(best)} with a sign change", flush=True)
    for a, d, s in best[:8]:
        print(f"  sigma_R ~ {a:.4f}  drift(N vs N/2) {d:+.4f}  signs {''.join('+' if x > 0 else '-' for x in s)}")
a, d = run([1] * 12); print("theta = 0 (no twist): last sign change", a, "drift", d)
print(f"seconds {time.time() - T0:.0f}")
json.dump({"crystal": X, "N": N, "grid": [float(SIG[0]), float(SIG[-1]), 0.0025], "top": {str(k): [[a, d, list(s)] for a, d, s in v] for k, v in res.items()}},
          open(f"x_scan_{X}.json", "w"), indent=0)
