"""Verifier (F15-H): unit test of the producer's quad_lower on the real arguments met in closed leaves.
For each recorded call (g, H, h) -> Qlo, evaluate q(D) = g.D + D^T H D / 2 with g, H taken at random points of their
balls (mpmath), at all 32 vertices of the box |D_j| <= h_j and at 200 random D; every value must be >= Qlo.
Also the exact box minimum is >= Qlo for diagonal-dominant cases is NOT assumed; this is a sampled test ([X])."""
import sys, os, random, struct, itertools
sys.path.insert(0, os.path.abspath(sys.argv[1]))
import arbleaf as AL, check_leaves as CL
import mpmath as mp
mp.mp.dps = 40
rng = random.Random(int(sys.argv[3])); NL = int(sys.argv[2])
calls = []
orig = AL.quad_lower
def ql(g, H, h):
    r = orig(g, H, h); calls.append((g, H, h, r)); return r
AL.quad_lower = ql
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
viol = tests = 0; minslack = 1e9
for run in ["10.79296875_11.79296875", "19.25_23.25", "16_16.25"]:
    alo, ahi = [float(x) for x in run.split("_")]
    S = struct.Struct("<10dB"); data = open(os.path.join(HERE, f"scratch/leaves_{run}.bin"), "rb").read(); n = len(data) // S.size
    closed = [i for i in range(n) if data[i * S.size + 80] == 1]
    for idx in rng.sample(closed, NL) + ([190715] if run.startswith("10.79") else [23215, 31017] if run.startswith("19.25") else []):
        v = S.unpack_from(data, idx * S.size); calls.clear()
        CL.closed_rec(alo, ahi, tuple(v[:5]), tuple(v[5:10]), 0, 20, {}, {"nodes": 0, "minmargin": float("inf")}, None)
        for g, H, h, Q in calls[:8]:
            Qm = mp.mpf(Q.mid().str(45, radius=False))
            def pick(b):
                m, r = mp.mpf(b.mid().str(45, radius=False)), mp.mpf(b.rad().str(10, radius=False))
                return m + r * mp.mpf(rng.uniform(-1, 1)) * mp.mpf("0.999")
            gg = [pick(x) for x in g]; HH = [pick(x) for x in H]
            hh = [mp.mpf(x.mid().str(45, radius=False)) for x in h]
            Hm = [[None] * 5 for _ in range(5)]
            for k, (i, j) in enumerate(AL.PAIRS): Hm[i][j] = Hm[j][i] = HH[k]
            Ds = [[s[j] * hh[j] for j in range(5)] for s in itertools.product((-1, 1), repeat=5)]
            Ds += [[hh[j] * mp.mpf(rng.uniform(-1, 1)) for j in range(5)] for _ in range(200)]
            for D in Ds:
                q = sum(gg[j] * D[j] for j in range(5)) + sum(D[i] * Hm[i][j] * D[j] for i in range(5) for j in range(5)) / 2
                tests += 1; minslack = min(minslack, float(q - Qm))
                if q < Qm: viol += 1
    print(run, "tests", tests, "violations", viol, "min slack", minslack, flush=True)
print("FINAL tests", tests, "violations", viol)
