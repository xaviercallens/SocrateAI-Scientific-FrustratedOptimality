"""F20 addendum 7c: certify, at the 379 B2 grid points a = 11, 11.5, ..., 200, that the five diagonal Hessian entries of
T_a at m.c.c. are > 0 (with Lemma H: H_a PD) and D(a) > 0.  Reuses the frozen definitions of f20_e2.py (exec, unchanged).
Combined with the certified B2 signs of R - 1, this makes the statements of RESULT round 2 certified at those points.
Usage: python3 -I f20_e2c.py <out.json>
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "F9_frontier", "H2"))
from flint import arb, fmpq
import arbtheta as T
src = open(os.path.join(HERE, "f20_e2.py")).read()
ns = {"__file__": os.path.join(HERE, "f20_e2.py"), "__name__": "f20_e2_defs"}
exec(compile(src[:src.index("res = {")], "f20_e2.py(defs)", "exec"), ns)
diag = ns["diag"]
t0 = time.time(); OUT = sys.argv[1]
grid = [fmpq(22 + k, 2) for k in range(0, 379)]
bad = []; minrel = None
for a in grid:
    x = arb(a); d = diag(x); Da = T.D(x); sc = 2 * T.theta_m1(x, *T.LAT["mcc"])
    if not (Da > 0 and all(e > 0 for e in d)): bad.append(float(a))
    r = min(float((e / sc).lower()) for e in d)
    minrel = r if minrel is None else min(minrel, r)
res = {"points": len(grid), "failed": bad, "min_diag_over_scale": minrel, "ok": not bad}
print("METRICS:", json.dumps(res), f"elapsed {time.time()-t0:.1f}s", flush=True)
json.dump(res, open(OUT, "w"), indent=1)
