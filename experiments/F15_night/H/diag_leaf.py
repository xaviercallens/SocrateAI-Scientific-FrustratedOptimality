"""F15-H: diagnose one leaf that the Arb checker did not close: box, distance to mcc / FCC / BCC, true margin at sample
points (Arb, truncated sum, pool R = 3), tests at the root, and deeper refinement.
usage: diag_leaf.py LEAVES.bin ALO AHI INDEX [maxdepth]"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arbleaf import *
import check_leaves as CL
path, alo, ahi, idx = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
md = int(sys.argv[5]) if len(sys.argv) > 5 else 16
L = list(read_leaves(path))
i, lo, hi, kind = L[idx]
print("leaf", idx, "kind", kind)
print("lo", lo); print("hi", hi); print("widths", [h - l for l, h in zip(lo, hi)])
def phi(p, a):
    X, _ = forms([arb(x) for x in p], order2=False)
    X0 = [x.v for x in X]
    s = arb(0)
    for m in POOL:
        for side in (0, 1):
            s += 2 * (-PI * a * qv(m, X0, side)).exp()
    return s.log()
random.seed(1)
for a in (alo, ahi, 0.5 * (alo + ahi)):
    A = arb(fq(a))
    ms = []
    for t in range(6):
        p = [l + (h - l) * (random.random() if t else 0.5) for l, h in zip(lo, hi)]
        ms.append(float((phi(p, A) - phistar(A)).mid()))
    print("a", a, "true margins (Arb, truncated) at centre + 5 random points:", ["%.3e" % m for m in ms])
ctx = Ctx(alo, ahi)
print("root test:", test_closed(ctx, lo, hi)[:3])
for d in (10, 13, md):
    st = {"nodes": 0, "minmargin": float("inf")}
    ok = CL.closed_rec(alo, ahi, lo, hi, 0, d, {}, st, None)
    print("maxdepth", d, "closed:", ok, st)
    if ok: break
