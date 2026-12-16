"""Verifier (F15-H): empirical soundness test of the producer's leaf bounds against an INDEPENDENT evaluation of
Phi_a(p) and Phi*(a) in mpmath (different library; G^{-1} by mpmath matrix inversion; plain lattice sums).
For sampled closed leaves we run the producer's closed_rec (arbleaf / check_leaves, read-only import), record every
closing affine bound B(a) (T2/T3/T4) with its node box and a-interval, and at random (p, a) in that node check:
  (1) B(a) <= Phi_a(p)             (the bound is a true lower bound)        -> violation = unsound code
  (2) Phi*(a) <= chord(a)          (chord above Phi*)
  (3) Phi_a(p) > Phi*(a)           (the claim itself, sampled)
  (4) producer phistar(a) encloses mpmath Phi*(a)
usage: v_bounds.py MODULE_DIR NLEAVES SEED [run ...]   (MODULE_DIR: directory holding arbleaf.py/check_leaves.py)
"""
import sys, os, random, struct, json, time
moddir = os.path.abspath(sys.argv[1]); sys.path.insert(0, moddir)
import arbleaf as AL
import check_leaves as CL
import mpmath as mp
mp.mp.dps = 40
NL, SEED = int(sys.argv[2]), int(sys.argv[3])
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RUNS = sys.argv[4:] or ["10.79296875_11.79296875", "11.79296875_13.79296875", "13.79296875_16", "16_16.25",
                        "16.25_17.25", "17.25_19.25", "19.25_23.25", "23.25_24"]
EXTRA = {"10.79296875_11.79296875": [190715], "19.25_23.25": [23215, 23226, 23227, 31017]}
R = 4
ZS = [(i, j, k) for i in range(-R, R + 1) for j in range(-R, R + 1) for k in range(-R, R + 1) if (i, j, k) != (0, 0, 0)]

def gram(p):
    g11, g22, g12, g13, g23 = [mp.mpf(x) for x in p]
    # g33 from det G = 1, solved independently: det is affine in g33
    M0 = mp.matrix([[g11, g12, g13], [g12, g22, g23], [g13, g23, 0]])
    M1 = mp.matrix([[g11, g12, g13], [g12, g22, g23], [g13, g23, 1]])
    d0, d1 = mp.det(M0), mp.det(M1)
    g33 = (1 - d0) / (d1 - d0)
    G = mp.matrix([[g11, g12, g13], [g12, g22, g23], [g13, g23, g33]])
    return G

def theta1(G, a):
    s = mp.mpf(0)
    for z in ZS:
        q = sum(z[i] * z[j] * G[i, j] for i in range(3) for j in range(3))
        s += mp.exp(-mp.pi * a * q)
    return s

def phi(p, a):
    G = gram(p)
    assert abs(mp.det(G) - 1) < mp.mpf(10) ** -30
    return mp.log(theta1(G, a) + theta1(G ** -1, a))

A2, C2 = mp.mpf(2) ** mp.mpf(0.25), mp.sqrt(2)
B0 = mp.matrix([[A2, 0, 0], [0, A2, 0], [A2 / 2, A2 / 2, C2 / 2]])
G0 = B0 * B0.T
def phistar(a):
    return mp.log(theta1(G0, a) + theta1(G0 ** -1, a))   # no isoduality assumed: primal + dual sums

rec = {"cur": None, "hits": []}
orig_beats = AL.Ctx.beats
def beats(self, B):
    ok, mg = orig_beats(self, B)
    if ok:
        rec["hits"].append((self, B, rec["cur"]))
    return ok, mg
AL.Ctx.beats = beats
orig_tc = CL.test_closed
def tc(ctx, lo, hi):
    rec["cur"] = (lo, hi)
    return orig_tc(ctx, lo, hi)
CL.test_closed = tc

rng = random.Random(SEED)
st = {"closures": 0, "points": 0, "viol_bound": 0, "viol_chord": 0, "viol_claim": 0, "viol_phistar": 0,
      "min_bound_slack": 1e9, "min_claim_margin": 1e9}
t0 = time.time()
for run in RUNS:
    alo, ahi = [float(x) for x in run.split("_")]
    S = struct.Struct("<10dB"); data = open(os.path.join(HERE, f"scratch/leaves_{run}.bin"), "rb").read()
    n = len(data) // S.size
    closed = [i for i in range(n) if data[i * S.size + 80] == 1]
    pick = rng.sample(closed, NL) + EXTRA.get(run, [])
    for idx in pick:
        v = S.unpack_from(data, idx * S.size); lo, hi = tuple(v[:5]), tuple(v[5:10])
        rec["hits"] = []
        ok = CL.closed_rec(alo, ahi, lo, hi, 0, 20, {}, {"nodes": 0, "minmargin": float("inf")}, None)
        assert ok, (run, idx)
        hits = rec["hits"] if len(rec["hits"]) <= 6 else rng.sample(rec["hits"], 6)
        for ctx, B, (blo, bhi) in hits:
            st["closures"] += 1
            for k in range(3):
                if k == 0:
                    p = [blo[j] if rng.random() < .5 else bhi[j] for j in range(5)]   # a corner
                else:
                    p = [rng.uniform(blo[j], bhi[j]) for j in range(5)]
                a = [ctx.flo, ctx.fhi, rng.uniform(ctx.flo, ctx.fhi)][k]
                aa = AL.arb(AL.fq(a))
                Bv = B(aa); Bup = mp.mpf(Bv.upper().str(45, radius=False)) if False else mp.mpf(str(Bv.mid().str(45, radius=False)))
                ph = phi(p, mp.mpf(a)); ps = phistar(mp.mpf(a))
                lam = (mp.mpf(a) - mp.mpf(ctx.flo)) / (mp.mpf(ctx.fhi) - mp.mpf(ctx.flo))
                ch = (1 - lam) * mp.mpf(ctx.ps_lo.mid().str(45, radius=False)) + lam * mp.mpf(ctx.ps_hi.mid().str(45, radius=False))
                pa = AL.phistar(aa)
                st["points"] += 1
                if Bup > ph + mp.mpf(10) ** -25: st["viol_bound"] += 1; print("BOUND VIOLATION", run, idx, p, a, float(Bup - ph), flush=True)
                if ps > ch + mp.mpf(10) ** -25: st["viol_chord"] += 1; print("CHORD VIOLATION", run, a, flush=True)
                if not ph > ps: st["viol_claim"] += 1; print("CLAIM VIOLATION", run, idx, p, a, flush=True)
                if not (mp.mpf(pa.lower().str(45, radius=False)) - mp.mpf(10) ** -35 <= ps <= mp.mpf(pa.upper().str(45, radius=False)) + mp.mpf(10) ** -35):
                    st["viol_phistar"] += 1; print("PHISTAR MISMATCH", a, float(ps), pa, flush=True)
                st["min_bound_slack"] = min(st["min_bound_slack"], float(ph - Bup))
                st["min_claim_margin"] = min(st["min_claim_margin"], float(ph - ps))
    print(run, json.dumps(st), f"{time.time() - t0:.0f}s", flush=True)
print("FINAL", json.dumps(st))
