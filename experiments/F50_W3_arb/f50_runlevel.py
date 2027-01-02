"""F50 S3: run-level facts of the W3 re-run (runs/s1_rerun.line), in Arb / exact rationals. Same checks as
F15_night/H/check_runlevel.py (R1, R2, R5), plus: the counts equal F15_night/W/runs/w3.line; alo is the stated
dyadic; a0 (near zone) <= alo; alo < a_c < ahi with a_c = 10.74452094275914230... cited from F9-H2 (not re-derived).
"""
import sys, os, json
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "F15_night", "H"))
from arbleaf import *  # noqa

r = json.loads(open(os.path.join(HERE, "runs/s1_rerun.line")).read().replace("NaN", "null"))
w = json.loads(open(os.path.join(HERE, "../F15_night/W/runs/w3.line")).read().replace("NaN", "null"))
alo, ahi, g = arb(fq(r["alo"])), arb(fq(r["ahi"])), arb(fq(r["g11lo"]))
lo, hi = r["root"]
M2 = 36 / PI ** 2
keys = ("closed", "infeasible", "local", "evaluated", "basin_leaves", "asplit_closed", "failed", "open", "covered",
        "g11lo", "root", "alo", "ahi", "complete")
res = {
    "R1 ln2 - pi a g11lo - Phi*(a) > 0 at both ends": all(bool(LN2 - PI * a * g - phistar(a) > 0) for a in (alo, ahi)),
    "R2 root box": (lo[0] == r["g11lo"] and lo[1] == r["g11lo"] and hi[0] == 1.54296875 and bool(arb(1.54296875) ** 3 > M2)
                    and bool(g * arb(fq(hi[1])) ** 2 >= M2) and lo[2] == 0 and lo[3] == 0 and hi[2] == hi[3] == 0.7734375
                    and 0.7734375 >= 1.54296875 / 2 and lo[4] == -hi[1] / 2 and hi[4] == hi[1] / 2),
    "R4 counts equal F15-W w3.line": all(r[k] == w[k] for k in keys) and r["failed"] == 0 and r["open"] == 0,
    "R5 Rust phistar.hi above Arb": bool(arb(r["phistar_lo_hi"]) >= phistar(alo)) and bool(arb(r["phistar_hi_hi"]) >= phistar(ahi)),
    "alo = 11813725711446 / 2^40": Fraction(r["alo"]) == Fraction(11813725711446, 2 ** 40),
    "a0 near = 10.744140625 <= alo": Fraction(10.744140625) <= Fraction(r["alo"]),
    "alo < 10.74452094275914 (< a_c, cited) < ahi": Fraction(r["alo"]) < Fraction("10.74452094275914") < Fraction(r["ahi"]),
}
for k, v in res.items():
    print(v, "|", k)
print("ALL RUN-LEVEL CHECKS:", all(res.values()))
