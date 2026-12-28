"""Check in integers (r3 by a rounded float FFT, recoupled to a direct integer convolution on a prefix; V2 VR-26 F3) of the Hecke relation proved in HECKE.md, with its false arms.
r3(p^2 n) = (p + 1 - (-n/p)) r3(n) - p r3(n/p^2) for every odd prime p <= 47 and every n with p^2 n <= M, and the same relation for
the three crystal weights b(n) of NaCl, CsCl, ZnS (doubled coordinates). Mutants that must FAIL: (n/p) in place of (-n/p),
+p in place of -p, p - 1 in place of p + 1, -(n/p) in place of (-n/p) (sign outside the symbol, VR-26), and p = 2 (where the relation is not claimed). Usage: python -I hecke_proof_check.py [M]"""
import sys
import numpy as np
M = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000
r1 = np.zeros(M + 1, dtype=np.int64); k = np.arange(0, int(M ** .5) + 2); k = k[k * k <= M]
np.add.at(r1, k * k, np.where(k == 0, 1, 2))
L = 1 << int(np.ceil(np.log2(3 * (M + 1))))
r3 = np.rint(np.fft.irfft(np.fft.rfft(r1.astype(float), L) ** 3, L)[:M + 1]).astype(np.int64)
# exact cross-check of the FFT on a prefix by direct convolution
K = min(20001, M + 1); r2 = np.convolve(r1[:K], r1[:K])[:K]; assert (np.convolve(r2, r1[:K])[:K] == r3[:K]).all()
n = np.arange(M + 1)
def q8(x): z = np.zeros_like(x); z[::4] = x[: M // 4 + 1]; return z
W = {"r3": r3, "nacl": np.where(n % 2 == 0, 1, -1) * r3,
     "cscl": q8(r3) - np.where(n % 8 == 3, r3, 0)}
assert (r3[n % 8 == 3] % 2 == 0).all()   # r3(n) is even for n = 3 mod 8, so b_ZnS is an integer
zq = q8(r3); zq[n % 8 != 0] = 0; W["zns"] = zq - np.where(n % 8 == 3, r3 // 2, 0)
v2 = np.zeros(M + 1, dtype=np.int64); t = n.copy(); t[0] = 1
while True:
    e = t % 2 == 0
    if not e.any(): break
    v2 += e; t = np.where(e, t // 2, t)
W["zns_chi2"] = np.where(v2 % 2 == 0, 1, -1) * W["zns"]   # the 2-twisted ZnS weight of Z2
def leg(a, p): a %= p; return 0 if a == 0 else (1 if pow(int(a), (p - 1) // 2, p) == 1 else -1)
P = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
def rhs(b, p, sym, sgn, base):
    m = np.arange(1, M // (p * p) + 1); ch = np.array([sym(int(x), p) for x in m % p])
    prev = np.where(m % (p * p) == 0, b[m // (p * p)], 0)
    return b[p * p * m], (base(p) - ch) * b[m] + sgn * p * prev
TRUE = (lambda a, p: leg(-a, p), -1, lambda p: p + 1)
true = lambda b, p: bool((lambda l, r: (l == r).all())(*rhs(b, p, *TRUE)))
MUT = {"(n/p) for (-n/p)": (lambda a, p: leg(a, p), -1, lambda p: p + 1),
       "+p for -p": (lambda a, p: leg(-a, p), +1, lambda p: p + 1),
       "p-1 for p+1": (lambda a, p: leg(-a, p), -1, lambda p: p - 1),
       "-(n/p) for (-n/p)": (lambda a, p: -leg(a, p), -1, lambda p: p + 1)}
ok = True
for name, b in W.items():
    t = all(true(b, p) for p in P); ok &= t
    print(f"{name}: relation holds for all p in {P[0]}..{P[-1]}, p^2 n <= {M}: {t}")
    for mn, spec in MUT.items():
        # a mutant is a false arm only where its prediction differs from the true one on the tested range (first runs of this
        # script counted (n/p) for p = 1 mod 4, where (n/p) = (-n/p), and +p where b(n/p^2) never occurs: equivalent mutants)
        live, bad = [], []
        for p in P:
            l, r = rhs(b, p, *spec); _, r0 = rhs(b, p, *TRUE)
            if (r != r0).any():
                live.append(p)
                if (l == r).all(): bad.append(p)
        ok &= not bad and len(live) >= 3
        print(f"   false arm {mn}: non-equivalent on p in {live}; holds for {bad} (must be empty)")
# p = 2 is not claimed: the naive formula with (-n/2) := Kronecker fails
m = np.arange(1, M // 4 + 1); kr = np.array([0 if x % 2 == 0 else (1 if x % 8 in (1, 7) else -1) for x in (-m) % 8])
f2 = bool((r3[4 * m] == (3 - kr) * r3[m] - 2 * np.where(m % 4 == 0, r3[m // 4], 0)).all()); ok &= not f2
print("p = 2 control (not claimed; r3(4n) = r3(n) instead): naive formula holds:", f2, "| r3(4n) == r3(n):", bool((r3[4 * m] == r3[m]).all()))
print("ALL AS PREDICTED" if ok else "SOMETHING FAILED")
sys.exit(0 if ok else 1)   # VR-26 F1
