"""A3 negative / positive controls (replaces the hard-coded 'exclusion fails at 12.7' of upper_bound.py).
Run (A3_NTAU defaults to 300000 in common.py):
  taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I controls.py R1
 1. A(12.7) vs M(12.7) evaluated directly in Arb: exclusion criterion A > M must be FALSE (A < M).
    (Lemma P2 is only proved for sigma >= 12.8, so this is a test of the criterion, not of a theorem.)
 2. Krawczyk at sigma = sneg - 1e-20 with the tail constant lT deliberately perturbed:
      dlT = +1e-18, +1e-12, +1e-6 (shifts Re F up past the deficit |h| ~ 3e-21): must FAIL;
      dlT = -1e-12 (shifts down; roots persist): diagnostic, expected success.
 3. Krawczyk at sigma = spos + 1e-20, +1e-12, +1e-6 with unperturbed lT: must FAIL (h > 0 there).
 4. Unperturbed Krawczyk at sneg - 1e-20 (positive control): must succeed.
Failure of Krawczyk is not a proof of non-existence; these controls only show the test does not pass vacuously.
"""
import sys, os, json
sys.argv = [sys.argv[0]] + (sys.argv[1:] or ["R1"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
import common as C
import lower_krawczyk as LK
ctx.prec = 256
SNEG = arb(os.environ.get("A3_SNEG", "12.926341700473371443327716103127603"))
SPOS = arb("12.926341700473371443327716103128569")
res = {}
a, m = C.A_of(arb("12.7")), C.M_of(arb("12.7"))
print(f"[1] A(12.7) = {a.str(15)}  M(12.7) = {m.str(15)}  A > M certified: {bool(a > m.upper())}  (expected False; A < M certified: {bool(a.upper() < m)})", flush=True)
res["A12.7"] = a.str(20); res["M12.7"] = m.str(20)
assert not bool(a > m.upper()) and bool(a.upper() < m.lower())
rows = []
def run(name, sig, dlT, expect, guess_sign=1):
    sq = 1e-10
    guess = (3.141592653589793 + 1.556 * sq, 2.405 * sq)   # Tier X warm start as in the main run (eps = 1e-20)
    ok, t2, t3, r = LK.attempt(sig, guess, dlT)
    print(f"{name}: dlT={dlT} Krawczyk {'SUCCEEDS' if ok else 'fails'} (expected {'success' if expect else 'failure'}) r={r}", flush=True)
    rows.append({"name": name, "dlT": str(dlT), "ok": ok, "expected": expect})
    assert ok == expect, "CONTROL FAILED: " + name
e20 = arb("1e-20")
run("[4] sneg-1e-20 unperturbed", SNEG - e20, 0, True)
for d in ("1e-18", "1e-12", "1e-6"):
    run(f"[2] sneg-1e-20 lT+{d}", SNEG - e20, arb(d), False)
run("[2] sneg-1e-20 lT-1e-12 (diagnostic)", SNEG - e20, arb("-1e-12"), True)
for d in ("1e-20", "1e-12", "1e-6"):
    run(f"[3] spos+{d}", SPOS + arb(d), 0, False)
res["rows"] = rows
json.dump(res, open("controls.json", "w"), indent=1)
print("all controls as expected")
