"""F18b verifier, adversarial search (exact step, python-flint 64 bits). For each candidate height t0 of vb3a and
t in t0-0.02 .. t0+0.02 step 0.004: principal argument of H(1.136 + it) (the truncated model, whose error is below
2*sum_{inert p>200} p^-1.136 < 1.3 < pi... is only used to flag a branch change: |arg_exact - S_trunc| reported),
|F|, |1+H|.  Reports the largest |arg H| and the smallest |F| found.
Usage: python3 -I vb3b_exact.py <cands.json> <out.json>
"""
import sys, json, time, cmath, math
import flint
from flint import acb, ctx
ctx.prec = 64
CHI = flint.dirichlet_char(5, 4)
t0 = time.time()
c = json.load(open(sys.argv[1])); SG = c["sigma"]
best_arg = (0.0, None); best_F = (float("inf"), None); maxdev = 0.0; n = 0; rows = []
for a_tr, tc, s_tr in c["candidates"]:
    loc = (0.0, None, None)
    for j in range(-5, 6):
        t = tc + 0.004 * j
        if t < 0: continue
        s = acb(SG, t); w = acb(5) ** (-s); Z = s.zeta(); Lv = s.dirichlet_l(CHI)
        H = complex((Lv / Z) / (1 + 3 * w)); F = abs(complex(((1 + 3 * w) * Z + Lv) / 2)); ph = cmath.phase(H); n += 1
        if j == 0: maxdev = max(maxdev, abs(ph - s_tr))
        if abs(ph) > loc[0]: loc = (abs(ph), t, F)
        if abs(ph) > best_arg[0]: best_arg = (abs(ph), t)
        if F < best_F[0]: best_F = (F, t)
    rows.append([tc, s_tr, loc[0], loc[1], loc[2]])
    if time.time() - t0 > 900: print("time guard reached after", len(rows), "candidates"); break
rows.sort(key=lambda r: -r[2])
print("candidates evaluated:", len(rows), "evaluations:", n)
print("largest |principal arg H| found: %.9f at t = %.3f" % best_arg, "  (pi = %.9f)" % math.pi)
print("smallest |F| found: %.9f at t = %.3f" % best_F)
print("max |arg_exact - S_trunc| at the candidate centres: %.4f (branch flag: must be < pi)" % maxdev)
print("top 10 [t_cand, S_trunc, max|arg| near, t, |F| there]:")
for r in rows[:10]: print("  ", r)
print(f"elapsed {time.time()-t0:.0f}s")
json.dump({"best_arg": best_arg, "best_F": best_F, "maxdev": maxdev, "rows": rows}, open(sys.argv[2], "w"), indent=1)
