"""Verifier (F15-H): independent sampled check of the F12-H4 far-zone leaves at a0 = 24 (no producer code imported).
Leaf parameters (g22, g33, g12, g13, g23), g11 = 1, any determinant D; the lattice is G / D^{1/3}.
 code 1 (infeasible): every sampled point violates a necessary reduction condition (or G is not positive definite);
 code 2 (Lemma 7): with the 8 smallest TRUE squared norms among primitive vectors (entries <= 2) of L and L*,
         (1/8) sum e^{t0 (N0 - q)} > 1 + 8.27e-8 (>= eps(24));
 code 3 (zone): some chart C = (U B0)^{-1} gives S = traceless part of logm(C G C^T) with |tau| <= 3, others <= 4.
usage: v_far.py NSAMPLE SEED"""
import sys, os, random, struct, itertools, math, time
from fractions import Fraction as Fr
import mpmath as mp
mp.mp.dps = 30
NS, SEED = int(sys.argv[1]), int(sys.argv[2])
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
a_, c_ = mp.mpf(2) ** mp.mpf(0.25), mp.sqrt(2)
B0 = mp.matrix([[a_, 0, 0], [0, a_, 0], [a_ / 2, a_ / 2, c_ / 2]])
G0 = B0 * B0.T; N0 = (1 + mp.sqrt(2)) / 2
cand = [z for z in itertools.product(range(-2, 3), repeat=3) if z != (0, 0, 0)]
mins = [z for z in cand if abs(sum(z[i] * z[j] * G0[i, j] for i in range(3) for j in range(3)) - N0) < 1e-20]
assert len(mins) == 8
CH = [(mp.matrix([list(u) for u in U]) * B0) ** -1 for U in itertools.permutations(mins, 3)
      if abs(abs(mp.det(mp.matrix([list(u) for u in U]))) - 1) < 1e-20]
t0 = mp.pi * 24
p_, r_, q_ = (2 - mp.sqrt(2)) / 4, mp.sqrt(2) / 2, mp.mpf(2) ** mp.mpf(-0.25)
PRIM = [z for z in cand if math.gcd(math.gcd(abs(z[0]), abs(z[1])), abs(z[2])) == 1 and [c for c in z if c][0] > 0]
EPSUP = mp.mpf("8.27e-8")
C36 = Fr(36476, 10000)

def G_of(p):
    g22, g33, g12, g13, g23 = [mp.mpf(x) for x in p]
    return mp.matrix([[1, g12, g13], [g12, g22, g23], [g13, g23, g33]])

def code1(p):
    g22, g33, g12, g13, g23 = [Fr(x) for x in p]
    D = g22 * g33 + 2 * g12 * g13 * g23 - g23 ** 2 - g22 * g13 ** 2 - g33 * g12 ** 2
    if g22 - g12 ** 2 <= 0 or D <= 0: return True
    conds = [1 <= g22, g22 <= g33, 0 <= g12 <= Fr(1, 2), 0 <= g13 <= Fr(1, 2), 2 * abs(g23) <= g22, g22 * g33 <= C36 * D]
    conds += [1 + g22 + 2 * (s1 * g13 + s2 * g23 + s1 * s2 * g12) >= 0 for s1 in (1, -1) for s2 in (1, -1)]
    return not all(conds)

def code2(p):
    G = G_of(p); D = mp.det(G)
    if D <= 0: return False
    Gp = G / mp.cbrt(D); Gd = Gp ** -1
    qs = sorted([sum(z[i] * z[j] * M[i, j] for i in range(3) for j in range(3)) for M in (Gp, Gd) for z in PRIM])
    return sum(mp.exp(t0 * (N0 - q)) for q in qs[:8]) / 8 > 1 + EPSUP

def code3(p):
    G = G_of(p)
    for C in CH:
        L = mp.logm(C * G * C.T); L = (L + L.T) / 2
        tr = (L[0, 0] + L[1, 1] + L[2, 2]) / 3
        S = L - tr * mp.eye(3)
        T, Dd, u, v, w = S[0, 0] + S[1, 1], S[0, 0] - S[1, 1], S[0, 1], S[0, 2], S[1, 2]
        z = [t0 * p_ * T, t0 * mp.sqrt(2) / 4 * Dd, t0 * r_ * u, t0 * q_ * v, t0 * q_ * w]
        if abs(z[0]) <= 3 and all(abs(x) <= 4 for x in z[1:]): return True
    return False

R = struct.Struct("<11d"); data = open(os.path.join(HERE, "scratch/far_a24_all.bin"), "rb").read(); n = len(data) // R.size
rng = random.Random(SEED)
by = {1: [], 2: [], 3: []}
for i in range(n): by[int(R.unpack_from(data, i * R.size)[10])].append(i)
fn = {1: code1, 2: code2, 3: code3}
t = time.time()
for cd in (1, 2, 3):
    pts = fails = 0
    for idx in rng.sample(by[cd], NS):
        v = R.unpack_from(data, idx * R.size)
        for k in range(2):
            p = [v[j] if rng.random() < .5 else v[5 + j] for j in range(5)] if k == 0 else [rng.uniform(v[j], v[5 + j]) for j in range(5)]
            pts += 1
            if not fn[cd](p): fails += 1; print("FAIL code", cd, idx, p, flush=True)
    print(f"code {cd}: {NS} leaves, {pts} points, {fails} failures, {time.time() - t:.0f}s", flush=True)
# controls: mcc (scaled to g11 = 1) passes code 3 and fails code 2; a far-off form fails code 3
Gm = (CH[0] ** -1) * (CH[0] ** -1).T; Gm = Gm / Gm[0, 0]
pm = [Gm[1, 1], Gm[2, 2], Gm[0, 1], Gm[0, 2], Gm[1, 2]]
print("control mcc: code3", code3(pm), "code2 (must be False)", code2(pm))
print("control mcc + 0.2 in g33: code3 (must be False)", code3([pm[0], pm[1] + 0.2, pm[2], pm[3], pm[4]]))
