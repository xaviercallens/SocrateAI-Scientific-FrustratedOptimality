"""Push the Krawczyk lower bound ABOVE s_neg (the largest certified h<0 point): sigma = sneg + j*1e-32.
Tier X estimate of the root offset d = 6.2e-31 (from theta3 ~ 2.405 sqrt(d), theta3 = 1.8857e-15 in the main run) is used only
for the Newton warm start; certification is by Krawczyk in Arb. Usage: python -I push_above.py R1
Output: push_above_output.txt, push_above.json."""
import sys, os, json, math
sys.argv = [sys.argv[0]] + (sys.argv[1:] or ["R1"])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
import common as C
import lower_krawczyk as LK
ctx.prec = 256
SNEG = arb(os.environ.get("A3_SNEG", "12.926341700473371443327716103127603"))
D = 6.2e-31
rows, best = [], None
for j in range(0, 100):
    off = arb(j) * arb("1e-32")
    sig = SNEG + off
    d = max(D - j * 1e-32, 1e-34)
    sq = math.sqrt(d)
    ok, t2, t3, r = LK.attempt(sig, (math.pi + 1.556 * sq, 2.405 * sq))
    print(f"sigma = sneg + {j}e-32: {'certified' if ok else 'FAIL'} theta3 = {t3.str(8, radius=False)} r = {r}", flush=True)
    rows.append({"j": j, "ok": ok, "r": r})
    if ok:
        best = j
    else:
        break
print("largest certified j (sigma_low = sneg + j e-32):", best)
json.dump({"best_j": best, "rows": rows}, open("push_above.json", "w"), indent=1)
