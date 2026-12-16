"""F15-H: Arb check of the run-level facts of each F13-T1 a-interval run (lemma R and the root box), from the
re-run JSON lines (runs/rerun_*.line):
  (R1) ln 2 - pi a g - Phi*(a) > 0 at a = alo and a = ahi, g = g11lo (then on A by concavity), Phi* from arbleaf.py;
  (R2) root box: g11 in [g, 1.54296875] with 1.54296875^3 > 36/pi^2; g22 <= g22max with g g22max^2 >= 36/pi^2;
       g12, g13 in [0, 0.7734375] with 0.7734375 >= 1.54296875/2; |g23| <= g22max/2;
  (R3) the eight intervals are contiguous and cover [10.79296875, 24] (exact rationals);
  (R4) the re-run counts equal the F13-T1 sweep log (runs/sweep_log.jsonl), complete, 0 failed, 0 open;
  (R5) Rust phistar(.).hi values in the line are >= the Arb enclosure of Phi* (they must be upper bounds).
"""
import sys, os, json, glob
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arbleaf import *

HERE = os.path.dirname(os.path.abspath(__file__))
sweep = [json.loads(l.replace("NaN", "null")) for l in open(os.path.join(HERE, "../../F13_conjectures/T1/runs/sweep_log.jsonl"))]
sweep = {(s["alo"], s["ahi"]): s for s in sweep if s.get("complete")}
lines = []
for p in sorted(glob.glob(os.path.join(HERE, "runs/rerun_*.line"))):
    lines.append(json.loads(open(p).read().replace("NaN", "null")))
lines.sort(key=lambda r: r["alo"])
M2 = 36 / PI ** 2
allok = True
for r in lines:
    alo, ahi, g = arb(fq(r["alo"])), arb(fq(r["ahi"])), arb(fq(r["g11lo"]))
    lo, hi = r["root"]
    r1 = all(bool(LN2 - PI * a * g - phistar(a) > 0) for a in (alo, ahi))
    r2 = (lo[0] == r["g11lo"] and lo[1] == r["g11lo"] and hi[0] == 1.54296875 and bool(arb(1.54296875) ** 3 > M2)
          and bool(g * arb(fq(hi[1])) ** 2 >= M2) and lo[2] == 0 and lo[3] == 0 and hi[2] == hi[3] == 0.7734375
          and 0.7734375 >= 1.54296875 / 2 and lo[4] == -hi[1] / 2 and hi[4] == hi[1] / 2)
    s = sweep.get((r["alo"], r["ahi"]))
    r4 = (s is not None and r["complete"] and r["failed"] == 0 and r["open"] == 0
          and all(r[k] == s[k] for k in ("closed", "infeasible", "local", "evaluated", "g11lo", "root")))
    r5 = bool(arb(r["phistar_lo_hi"]) >= phistar(alo)) and bool(arb(r["phistar_hi_hi"]) >= phistar(ahi))
    ok = r1 and r2 and r4 and r5
    allok &= ok
    print(f"[{r['alo']}, {r['ahi']}] g11lo={r['g11lo']} R1 {r1} R2 {r2} R4 {r4} R5 {r5} "
          f"(closed {r['closed']}, infeasible {r['infeasible']}, near {r['local']}, boxes {r['evaluated']})")
iv = [(Fraction(r["alo"]), Fraction(r["ahi"])) for r in lines]
r3 = (len(iv) == 8 and iv[0][0] == Fraction(10.79296875) and iv[-1][1] == 24
      and all(iv[i][1] == iv[i + 1][0] for i in range(len(iv) - 1)))
print("R3 contiguous cover of [10.79296875, 24]:", r3, "| 10.79296875 =", Fraction(10.79296875))
print("ALL RUN-LEVEL CHECKS:", allok and r3)
