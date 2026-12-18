"""F20 round 2b (PREREG section 7b): crossover brackets of R(a, b) = delta_FB/delta_loc without full interval covers.

Round 2 (f20_e2.py) completed Part A but timed out in Part B: interval-a covers of R need ~1e4-1e5 pieces per b
because the Bain Hessian entry over a ball of width w has relative radius ~160 w (cancellation).  Section 7b replaces
Part B by:
  B1 (existence): rational bisection on [30, 200] -> [a_lo, a_hi], width <= 1e-4, certified R(a_lo) < 1 < R(a_hi),
      plus ONE interval-a evaluation per bracket (subdivided at most to 1e-9) certifying H_a PD and D(a) > 0 on
      [a_lo, a_hi]; then R is continuous on the bracket and has a zero of R - 1 in it (intermediate value theorem).
  B2 (point grid, no claim between points): certified sign of R - 1 at a = 11, 11.5, ..., 200 (379 points).
      Reported: the number of sign changes along the grid (1 expected) and where.
  C3 as in section 7 (it did not run in round 2).
Usage: python3 -I f20_e2b.py <out.json>
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "F9_frontier", "H2"))
from flint import arb, fmpq
import arbtheta as T

# reuse the frozen round-2 helpers without running its main body: exec only the definitions up to "res = "
src = open(os.path.join(HERE, "f20_e2.py")).read()
defs = src[:src.index("res = {")]
ns = {"__file__": os.path.join(HERE, "f20_e2.py"), "__name__": "f20_e2_defs"}
sys.argv = [sys.argv[0], sys.argv[1]]
exec(compile(defs, "f20_e2.py(defs)", "exec"), ns)
R, bd, diag, ball, MINW = ns["R"], ns["bd"], ns["diag"], ns["ball"], ns["MINW"]

t0 = time.time()
OUT = sys.argv[1]
B2 = ["1", "2", "3", "6", "9", "9.5", "9.8"]
res = {"B1": [], "B2": [], "controls": {}}

r30 = R(arb(30), "1")[0]
c1 = {"R(30,1)": r30.str(15), "ok": abs(float(r30.mid()) / 0.8273390290222981 - 1) < 1e-12}
print("C1:", c1, flush=True); res["controls"]["C1"] = c1

def pd_cover(lo, hi):
    stack = [(lo, hi)]; n = 0
    while stack:
        u, v = stack.pop(); x = ball(u, v)
        if T.D(x) > 0 and all(e > 0 for e in diag(x)): n += 1; continue
        if v - u < MINW: return n, (str(u), str(v))
        m = (u + v) / 2; stack += [(m, v), (u, m)]
    return n, None

for b in B2:
    lo, hi = fmpq(30), fmpq(200)
    rec = {"b": b}
    if not (R(arb(lo), b)[0] < 1 and R(arb(hi), b)[0] > 1):
        rec["verdict"] = "UNDECIDED: no certified sign change at 30, 200"
    else:
        while hi - lo > fmpq(1, 10 ** 4):
            m = (lo + hi) / 2; rm = R(arb(m), b)[0]
            if rm < 1: lo = m
            elif rm > 1: hi = m
            else: break
        n, fail = pd_cover(lo, hi)
        ok = hi - lo <= fmpq(1, 10 ** 4) and fail is None
        rec.update({"a_lo": str(lo), "a_hi": str(hi), "a_lo_dec": float(lo), "a_hi_dec": float(hi), "pd_pieces": n,
                    "pd_fail": fail, "verdict": "crossing certified in bracket" if ok else "UNDECIDED"})
    res["B1"].append(rec)
    print(f"B1: b={b}: a* in [{rec.get('a_lo_dec', float('nan')):.6f}, {rec.get('a_hi_dec', float('nan')):.6f}] "
          f"-> {rec['verdict']}  [{time.time()-t0:.0f}s]", flush=True)

grid = [fmpq(22 + k, 2) for k in range(0, 379)]          # 11, 11.5, ..., 200
for b in B2:
    signs = []
    for a in grid:
        r = R(arb(a), b)[0]
        signs.append(-1 if r < 1 else (1 if r > 1 else 0))
    changes = [float(grid[i + 1]) for i in range(len(grid) - 1) if signs[i] != signs[i + 1]]
    rec = {"b": b, "points": len(grid), "undecided": signs.count(0), "n_minus": signs.count(-1),
           "n_plus": signs.count(1), "sign_changes_at_right_point": changes}
    res["B2"].append(rec)
    print(f"B2: b={b}: R<1 at {rec['n_minus']} points, R>1 at {rec['n_plus']}, undecided {rec['undecided']}, "
          f"sign changes (right grid point) {changes}  [{time.time()-t0:.0f}s]", flush=True)

# C3 (independent of hess.py), as frozen in PREREG section 7
Db, hb = bd("1"); da = diag(arb(60)); Da = T.D(arb(60))
dFB = Da / (-Db); dloc = da[0] / (-hb); delta = (dFB + dloc) / 2
h = arb(10) ** -25; s6 = arb(6).sqrt(); u0 = arb(2).root(4)
def Tm2(c, u):
    Aa, Cc = T.bain(u); return T.theta_m1(arb(c), Aa, Cc) + T.theta_m1(arb(c), 2 / Aa, 4 / Cc)
f = lambda t: Tm2(60, u0 * (-3 * t / s6).exp()) + delta * Tm2(1, u0 * (-3 * t / s6).exp())
sec = (f(h) - 2 * f(arb(0)) + f(-h)) / (h * h)
Dtot = Da + delta * Db
c3 = {"delta_loc": dloc.str(10), "delta_FB": dFB.str(10), "bain_second_derivative": sec.str(8),
      "D_total": Dtot.str(8), "ok": bool(sec < 0 and Dtot > 0)}
print("C3:", c3, flush=True); res["controls"]["C3"] = c3

res["metrics"] = {"B1_certified": sum(1 for r in res["B1"] if r["verdict"].startswith("crossing")),
                  "B2_single_sign_change": sum(1 for r in res["B2"] if len(r["sign_changes_at_right_point"]) == 1
                                               and r["undecided"] == 0),
                  "controls_ok": bool(c1["ok"] and c3["ok"])}
print("METRICS:", json.dumps(res["metrics"]), flush=True)
print(f"total elapsed {time.time()-t0:.1f}s", flush=True)
json.dump(res, open(OUT, "w"), indent=1)
