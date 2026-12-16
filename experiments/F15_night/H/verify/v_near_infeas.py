"""Verifier (F15-H): independent sampled checks of the near-zone and infeasible leaves (no producer code imported).
near: at sampled points G of a near leaf, S = logm(C G C^T) in mpmath for EVERY chart C = (U B0)^{-1}, U a unimodular
      triple of minimal vectors of mcc (built here); the leaf claim holds at G if for some chart the scaled
      coordinates satisfy |tau| <= 0.4, |d|,|alpha|,|beta|,|gamma| <= 1, or max_k |X_k| <= 0.04 (X_k from y_k^T S y_k).
infeasible: at sampled points (exact rationals) some necessary condition of Minkowski reduction fails (or G is not
      positive definite), with 36/pi^2 < 3.6476.
usage: v_near_infeas.py NNEAR NINF SEED
"""
import sys, os, random, struct, itertools, time
from fractions import Fraction as Fr
import mpmath as mp
mp.mp.dps = 30
NN, NI, SEED = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RUNS = ["10.79296875_11.79296875", "11.79296875_13.79296875", "13.79296875_16", "16_16.25", "16.25_17.25",
        "17.25_19.25", "19.25_23.25", "23.25_24"]
a_, c_ = mp.mpf(2) ** mp.mpf(0.25), mp.sqrt(2)
B0 = mp.matrix([[a_, 0, 0], [0, a_, 0], [a_ / 2, a_ / 2, c_ / 2]])
# integer coordinates (in basis B0) of the 8 minimal vectors: check norms here
cand = [z for z in itertools.product(range(-2, 3), repeat=3) if z != (0, 0, 0)]
G0 = B0 * B0.T
N0 = (1 + mp.sqrt(2)) / 2
mins = [z for z in cand if abs(sum(z[i] * z[j] * G0[i, j] for i in range(3) for j in range(3)) - N0) < 1e-20]
assert len(mins) == 8, len(mins)
CH = []
for U in itertools.permutations(mins, 3):
    M = mp.matrix([list(u) for u in U])
    if abs(abs(mp.det(M)) - 1) > 1e-20: continue
    CH.append((M * B0) ** -1)
yP = [mp.matrix([[s1 * a_ / 2, s2 * a_ / 2, c_ / 2]]) for s1 in (1, -1) for s2 in (1, -1)][:4]
yP = [yP[0], yP[1], yP[2], yP[3]]
# one per +- pair: (s1, s2) in {++, +-, -+, --} are already distinct pairs
yD = [mp.matrix([[s * a_ / mp.sqrt(2), 0, c_ / 2]]) for s in (1, -1)] + [mp.matrix([[0, s * a_ / mp.sqrt(2), c_ / 2]]) for s in (1, -1)]
t0 = mp.pi * mp.mpf(10.79296875)
p_, r_, q_ = (2 - mp.sqrt(2)) / 4, mp.sqrt(2) / 2, mp.mpf(2) ** mp.mpf(-0.25)

def gram(p):
    g11, g22, g12, g13, g23 = [mp.mpf(x) for x in p]
    d = g11 * g22 - g12 ** 2
    g33 = (1 + g11 * g23 ** 2 + g22 * g13 ** 2 - 2 * g12 * g13 * g23) / d
    return mp.matrix([[g11, g12, g13], [g12, g22, g23], [g13, g23, g33]])

def in_zone(G):
    best = None
    for C in CH:
        P = C * G * C.T
        S = mp.logm(P)
        S = (S + S.T) / 2
        T, D, u, v, w = S[0, 0] + S[1, 1], S[0, 0] - S[1, 1], S[0, 1], S[0, 2], S[1, 2]
        z = [t0 * p_ * T, t0 * mp.sqrt(2) / 4 * D, t0 * r_ * u, t0 * q_ * v, t0 * q_ * w]
        if abs(z[0]) <= 0.4 and all(abs(x) <= 1 for x in z[1:]): return True
        X = [-t0 * (y * S * y.T)[0, 0] for y in yP] + [t0 * (y * S * y.T)[0, 0] for y in yD]
        if max(abs(x) for x in X) <= mp.mpf(1) / 25: return True
    return False

C36 = Fr(36476, 10000)   # > 36/pi^2 = 3.64756...
def infeasible_point(p):
    g11, g22, g12, g13, g23 = [Fr(x) for x in p]
    d = g11 * g22 - g12 ** 2
    if d <= 0: return True
    g33 = (1 + g11 * g23 ** 2 + g22 * g13 ** 2 - 2 * g12 * g13 * g23) / d
    if g33 <= 0: return True
    conds = [g11 <= g22, g22 <= g33, 0 <= g12, 0 <= g13, 2 * g12 <= g11, 2 * g13 <= g11, 2 * abs(g23) <= g22,
             g11 * g22 * g33 <= C36]
    conds += [g11 + g22 + 2 * (s1 * g13 + s2 * g23 + s1 * s2 * g12) >= 0 for s1 in (1, -1) for s2 in (1, -1)]
    return not all(conds)

rng = random.Random(SEED)
assert float(C36) > 36 / 3.141592653589793 ** 2
tot = {"near_pts": 0, "near_fail": 0, "inf_pts": 0, "inf_fail": 0}
t = time.time()
for run in RUNS:
    S = struct.Struct("<10dB"); data = open(os.path.join(HERE, f"scratch/leaves_{run}.bin"), "rb").read()
    n = len(data) // S.size
    near = [i for i in range(n) if data[i * S.size + 80] == 3]; inf = [i for i in range(n) if data[i * S.size + 80] == 2]
    for idx in rng.sample(near, min(NN, len(near))):
        v = S.unpack_from(data, idx * S.size)
        for k in range(2):
            p = [v[j] if rng.random() < .5 else v[5 + j] for j in range(5)] if k == 0 else [rng.uniform(v[j], v[5 + j]) for j in range(5)]
            tot["near_pts"] += 1
            if not in_zone(gram(p)): tot["near_fail"] += 1; print("NEAR FAIL", run, idx, p, flush=True)
    for idx in rng.sample(inf, min(NI, len(inf))):
        v = S.unpack_from(data, idx * S.size)
        for k in range(3):
            if k == 0: p = [v[j] if rng.random() < .5 else v[5 + j] for j in range(5)]
            else: p = [v[j] + (v[5 + j] - v[j]) * Fr(rng.randrange(1 << 20), 1 << 20) for j in range(5)]
            tot["inf_pts"] += 1
            if not infeasible_point(p): tot["inf_fail"] += 1; print("INFEASIBLE FAIL", run, idx, p, flush=True)
    print(run, tot, f"{time.time() - t:.0f}s", flush=True)
# controls: mcc representatives must be in the zone and feasible; a point 0.05 away in g12 must not be in zone
for C in CH[:6]:
    G = (C ** -1) * (C ** -1).T
    p = [G[0, 0], G[1, 1], G[0, 1], G[0, 2], G[1, 2]]
    print("control mcc chart form in zone:", in_zone(gram([float(x) for x in p])), flush=True)
    q = [float(x) for x in p]; q[2] += 0.05
    print("control mcc form + 0.05 in g12 in zone (must be False):", in_zone(gram(q)), flush=True)
# control: interior points of closed leaves of the hardest run: how many are called infeasible / in zone (informative)
S = struct.Struct("<10dB"); data = open(os.path.join(HERE, f"scratch/leaves_{RUNS[0]}.bin"), "rb").read(); n = len(data) // S.size
cl = [i for i in range(n) if data[i * S.size + 80] == 1]; ci = cz = 0
for idx in rng.sample(cl, 100):
    v = S.unpack_from(data, idx * S.size); p = [rng.uniform(v[j], v[5 + j]) for j in range(5)]
    ci += infeasible_point(p); cz += in_zone(gram(p))
print("control closed-leaf points: infeasible", ci, "/100, in zone", cz, "/100", flush=True)
print("FINAL", tot, "charts", len(CH))
