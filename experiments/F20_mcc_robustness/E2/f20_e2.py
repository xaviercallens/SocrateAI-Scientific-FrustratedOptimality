"""F20 round 2 (E2): certify the failure of H-meta beyond the round-1 grid and the crossover curve a*(b).

Same objects as round 1 (E1/f20_e1.py, PREREG section 6), same certified F9-H2 code imported read-only (arbtheta.py,
hess.py); a may now be an Arb BALL (interval in a), as in F9-H2 it05_hessian.py diag_cover.

  R(a, b) = delta_FB / delta_loc = [D(a)/(-D(b))] / [h_a / (-h_b)] = D(a) h_b / (D(b) h_a)   (h = Bain diagonal entry)
  (valid where h_b < 0 is the only negative diagonal entry of H_b, h_a > 0; H-meta at (a, b) <=> R < 1.)

Part A (H-fail): certified R >= 1 (lower(delta_FB) >= upper(delta_loc)) at (50,1), (60,1), (60,3), (100,9);
                 reference points (40,1), (100,9.8) expected R < 1.
Part B (H-cross): for b in B2, rational bisection gives [a_lo, a_hi], a_hi - a_lo <= 1e-4, with certified R(a_lo) < 1 <
                 R(a_hi); then interval covers certify on [A0, a_lo]: R < 1, on [a_hi, A1]: R > 1, and on all of
                 [A0, A1] (bracket included): all five diagonal entries of H_a > 0 and D(a) > 0 (so R is continuous
                 and every crossing of R = 1 in [A0, A1] lies in [a_lo, a_hi]).  A0 = 10.8, A1 = 200.
Control C3: at (60, 1), delta = (delta_loc + delta_FB)/2: Bain second derivative of T_60 + delta T_1 at mcc by finite
                 differences of the certified theta (independent of hess.py) is < 0, and T(FCC) - T(mcc) of the
                 total energy is > 0 (m.c.c. a Bain saddle that still beats FCC/BCC).
Usage: python3 -I f20_e2.py <out.json>
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "F9_frontier", "H2"))
from flint import arb, fmpq
import arbtheta as T, hess as Hs

t0 = time.time()
OUT = sys.argv[1]
A, C = T.LAT["mcc"]
CB = [Hs.conj(S) for S in Hs.BASIS]
A0, A1 = fmpq(108, 10), fmpq(200)
PART_A = [("50", "1"), ("60", "1"), ("60", "3"), ("100", "9"), ("40", "1"), ("100", "9.8")]
B2 = ["1", "2", "3", "6", "9", "9.5", "9.8"]
MINW = fmpq(1, 10 ** 9)

def diag(a):
    m1 = Hs.Moments(a, A, C); m2 = Hs.Moments(a, 2 / A, 4 / C)
    return [m1.hess(Hs.BASIS[i], Hs.BASIS[i]) + m2.hess(CB[i], CB[i]) for i in range(5)]

def ball(u, v): return arb((u + v) / 2, (v - u) / 2)
def q(s): return fmpq(*[int(x) for x in (s.split(".")[0] + s.split(".")[1], 10 ** len(s.split(".")[1]))]) if "." in s else fmpq(int(s))

bdata = {}
def bd(b):
    if b not in bdata:
        d = diag(arb(q(b))); Db = T.D(arb(q(b)))
        assert Db < 0 and d[0] < 0 and all(x > 0 for x in d[1:]), ("b data not as required", b)
        bdata[b] = (Db, d[0])
    return bdata[b]

def R(a, b):
    Db, hb = bd(b); d = diag(a); Da = T.D(a)
    return Da * hb / (Db * d[0]), d, Da

res = {"partA": [], "partB": [], "controls": {}}

# ---- control C1: reproduce round 1 at (30, 1): R = 0.8273390290222981 (E1/e1_results.json)
r30, _, _ = R(arb(30), "1")
c1 = {"R(30,1)": r30.str(15), "ok": abs(float(r30.mid()) / 0.8273390290222981 - 1) < 1e-12}
print("C1 (round-1 value at (30,1)):", c1, flush=True); res["controls"]["C1"] = c1

# ---- Part A
for a, b in PART_A:
    r, d, Da = R(arb(q(a)), b)
    ok_pre = bool(Da > 0 and all(x > 0 for x in d))
    v = "R >= 1 certified (H-meta fails)" if r >= 1 else ("R < 1 certified (H-meta holds)" if r < 1 else "UNDECIDED")
    res["partA"].append({"a": a, "b": b, "R": r.str(12), "H_a_PD_and_D_pos": ok_pre, "verdict": v})
    print(f"A: (a,b)=({a},{b}) R={r.str(10)} H_a PD & D(a)>0: {ok_pre} -> {v}  [{time.time()-t0:.0f}s]", flush=True)

# ---- Part B
def cover(lo, hi, b, want):
    """Certify on [lo, hi] (interval a): five diag entries of H_a > 0, D(a) > 0, and R < 1 (want='lt'), R > 1 ('gt'),
    or nothing about R (want=None).  Returns (pieces, None) or (pieces, failing interval)."""
    stack = [(lo, hi)]; n = 0
    while stack:
        u, v = stack.pop()
        r, d, Da = R(ball(u, v), b)
        good = Da > 0 and all(x > 0 for x in d) and (want is None or (r < 1 if want == "lt" else r > 1))
        if good: n += 1; continue
        if v - u < MINW: return n, (str(u), str(v), r.str(6))
        m = (u + v) / 2; stack += [(m, v), (u, m)]
    return n, None

for b in B2:
    t1 = time.time()
    lo, hi = fmpq(30), fmpq(200)
    rlo, rhi = R(arb(lo), b)[0], R(arb(hi), b)[0]
    rec = {"b": b}
    if not (rlo < 1 and rhi > 1):
        rec["verdict"] = f"UNDECIDED: no certified sign change on [30, 200] (R(30)={rlo.str(5)}, R(200)={rhi.str(5)})"
        res["partB"].append(rec); print("B:", rec, flush=True); continue
    while hi - lo > fmpq(1, 10 ** 4):
        m = (lo + hi) / 2; rm = R(arb(m), b)[0]
        if rm < 1: lo = m
        elif rm > 1: hi = m
        else: break
    rec.update({"a_lo": str(lo), "a_hi": str(hi), "a_lo_dec": float(lo), "a_hi_dec": float(hi), "width": float(hi - lo)})
    nL, fL = cover(A0, lo, b, "lt"); nR, fR = cover(hi, A1, b, "gt"); nM, fM = cover(lo, hi, b, None)
    rec.update({"pieces_left": nL, "pieces_right": nR, "pieces_bracket": nM, "fail_left": fL, "fail_right": fR,
                "fail_bracket": fM})
    if hi - lo > fmpq(1, 10 ** 4): rec["verdict"] = "UNDECIDED: bisection stalled"
    elif fL or fR or fM: rec["verdict"] = "UNDECIDED: cover stalled (see fail_*)"
    else: rec["verdict"] = "H-cross holds: every crossing of R = 1 in [10.8, 200] lies in [a_lo, a_hi]"
    rec["seconds"] = time.time() - t1
    res["partB"].append(rec)
    print(f"B: b={b}: a* in [{float(lo):.6f}, {float(hi):.6f}]  pieces L/R/M = {nL}/{nR}/{nM}  -> {rec['verdict']}  "
          f"[{rec['seconds']:.0f}s, total {time.time()-t0:.0f}s]", flush=True)

# ---- control C3 (independent of hess.py): Bain saddle that beats FCC/BCC at (60, 1)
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
print("C3 (Bain saddle beating FCC/BCC at (60,1)):", c3, flush=True); res["controls"]["C3"] = c3

A_fail = sum(1 for r in res["partA"][:4] if r["verdict"].startswith("R >= 1"))
A_ref = sum(1 for r in res["partA"][4:] if r["verdict"].startswith("R < 1"))
B_ok = sum(1 for r in res["partB"] if r["verdict"].startswith("H-cross holds"))
res["metrics"] = {"H_fail_certified": f"{A_fail}/4", "reference_points_R_lt_1": f"{A_ref}/2",
                  "H_cross_certified": f"{B_ok}/{len(B2)}", "a_star": {r["b"]: [r.get("a_lo_dec"), r.get("a_hi_dec")]
                                                                       for r in res["partB"]},
                  "controls_ok": bool(c1["ok"] and c3["ok"])}
print("METRICS:", json.dumps(res["metrics"]), flush=True)
print(f"total elapsed {time.time()-t0:.1f}s", flush=True)
json.dump(res, open(OUT, "w"), indent=1)
