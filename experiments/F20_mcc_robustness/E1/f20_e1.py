"""F20 round 1 (E1): global vs local thresholds of the m.c.c. lattice for T_a + delta*T_b (self-dual three-scale family).

Reuses, unchanged and imported read-only, the certified F9-H2 code: arbtheta.py (theta_m1, D, LAT, bain) and hess.py
(T_grad_hess, Lemma H basis).  Every quantity below is an Arb ball (ctx.prec = 300, set in arbtheta).

For a > a_c, b in (1/a_c, a_c), delta >= 0, write T = T_a + delta*T_b (a radial, self-dual, completely monotone energy):
  delta_FB(a,b)  = D(a) / (-D(b)), D = T(FCC) - T(mcc) = theta_FCC + theta_BCC - 2 theta_mcc (FCC* = BCC).
                   For delta > delta_FB, FCC and BCC have lower energy than mcc: mcc is no longer the global lattice
                   minimiser.  (An UPPER bound on the true global threshold: another lattice could win earlier.)
  delta_loc(a,b) = min over the diagonal entries i of the Hessian at mcc with h_b,i < 0 of h_a,i / (-h_b,i)
                   (Lemma H: the Hessian at mcc is diagonal in E1..E5 for every scale, so H_a + delta H_b is PD iff all
                   five diagonal entries are > 0).  For delta < delta_loc mcc is a strict local minimiser; at delta_loc
                   it stops being one.  +inf if no h_b,i < 0.
H-meta (PREREG section 0b/4): upper(delta_FB) < lower(delta_loc) at every grid point.

Usage: python3 -I f20_e1.py <out.json>
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "F9_frontier", "H2"))
from flint import arb
import arbtheta as T, hess as Hs

t0 = time.time()
OUT = sys.argv[1]
A_GRID = ["10.8", "11", "12", "13", "16", "20", "24", "30"]
B_GRID = ["1", "1.25", "1.5", "2", "3", "4", "5", "6", "8", "9", "9.5", "9.8", "10", "10.5", "10.7"]
B_DUAL = ["0.5", "0.2"]          # control C2 only: b and 1/b give T_{1/b} = b^{3/2} T_b
NAMES = ["Bain", "x2-y2", "xy", "xz", "yz"]
MCC = T.LAT["mcc"]

def fl(x): return float(x.mid())
def lo(x): return float(x.lower())
def up(x): return float(x.upper())
def s(x, n=6): return x.str(n)

cache = {}
def data(c):
    """D(c), scale T_c(mcc) - 2, gradient and Hessian of T_c at mcc."""
    if c not in cache:
        D = T.D(arb(c))
        scale = 2 * T.theta_m1(arb(c), *MCC)          # mcc is isodual: theta_mcc* = theta_mcc
        g, H = Hs.T_grad_hess(arb(c), *MCC)
        offmax = max(up(abs(H[i][j])) for i in range(5) for j in range(5) if i != j)
        gmax = max(up(abs(x)) for x in g)
        cache[c] = {"D": D, "scale": scale, "g": g, "H": H, "diag": [H[i][i] for i in range(5)],
                    "offmax": offmax, "gmax": gmax}
        print(f"  computed c={c}: D={s(D)} scale={s(scale)} diag/scale="
              + ", ".join(f"{n}:{fl(H[i][i]/scale):.6g}" for i, n in enumerate(NAMES))
              + f" |offdiag|<={offmax:.1e} |grad|<={gmax:.1e}  [{time.time()-t0:.0f}s]", flush=True)
    return cache[c]

res = {"controls": {}, "grid": [], "a_grid": A_GRID, "b_grid": B_GRID}

# ---- control C1: delta = 0 reproduces F9-H2 (it02: D(12) = 9.804381e-21; it05: a = 12 diag/scale 13.6193, 657.719, 1945.15)
d12 = data("12")
c1 = {"D12": s(d12["D"], 10), "D12_expected": "9.804381e-21",
      "diag_over_scale": [fl(x / d12["scale"]) for x in d12["diag"]], "expected": [13.6193, 657.719, 657.719, 1945.15, 1945.15]}
c1["ok"] = abs(fl(d12["D"]) / 9.804381e-21 - 1) < 1e-6 and all(
    abs(u / v - 1) < 1e-5 for u, v in zip(c1["diag_over_scale"], c1["expected"]))
print("C1 (reproduce F9-H2 at a = 12):", c1["ok"], flush=True)
res["controls"]["C1"] = c1

# ---- control C2: T_{1/b} = b^{3/2} T_b  =>  D(1/b) = b^{3/2} D(b), H_{1/b} = b^{3/2} H_b
c2 = []
for bd, bb in (("0.5", "2"), ("0.2", "5")):
    x, y = data(bd), data(bb)
    f = arb(bb) ** arb("1.5")
    okD = (x["D"] - f * y["D"]).contains(0)
    okH = all((x["diag"][i] - f * y["diag"][i]).contains(0) for i in range(5))
    c2.append({"b": bb, "1/b": bd, "D_identity": bool(okD), "H_identity": bool(okH)})
print("C2 (duality b <-> 1/b):", c2, flush=True)
res["controls"]["C2"] = c2

# ---- control C3: Lemma H and criticality at every scale used (off-diagonal and gradient enclose 0, tiny radius)
# (checked after the grid, on every cached scale)

# ---- grid
for a in A_GRID:
    da = data(a)
    assert da["D"] > 0, ("D(a) not certified > 0", a)
    assert all(x > 0 for x in da["diag"]), ("Hessian of T_a at mcc not certified PD", a)
    for b in B_GRID:
        db = data(b)
        rec = {"a": a, "b": b}
        if not (db["D"] < 0):
            rec["status"] = "D(b) not certified < 0: excluded"; res["grid"].append(rec); continue
        dFB = da["D"] / (-db["D"])
        neg = [i for i in range(5) if db["diag"][i] < 0]
        und = [i for i in range(5) if not (db["diag"][i] < 0) and not (db["diag"][i] > 0)]
        ratios = [da["diag"][i] / (-db["diag"][i]) for i in neg]
        if ratios:
            loc_lo = min(lo(r) for r in ratios); loc_up = min(up(r) for r in ratios)
            which = NAMES[neg[min(range(len(ratios)), key=lambda k: fl(ratios[k]))]]
        else:
            loc_lo = loc_up = float("inf"); which = None
        if und:
            verdict = "UNDECIDED (a diagonal entry of H_b has no certified sign)"
        elif up(dFB) < loc_lo:
            verdict = "H-meta holds"
        elif lo(dFB) >= loc_up:
            verdict = "H-meta FALSIFIED"
        else:
            verdict = "UNDECIDED (balls overlap)"
        rec.update({"delta_FB": s(dFB, 8), "delta_FB_lo": lo(dFB), "delta_FB_up": up(dFB),
                    "delta_loc_lo": loc_lo, "delta_loc_up": loc_up, "local_direction": which,
                    "neg_directions_of_H_b": [NAMES[i] for i in neg],
                    "ratio_FB_over_loc": (fl(dFB) / ((loc_lo + loc_up) / 2)) if ratios else 0.0,
                    "delta_FB_normalised": fl(dFB * db["scale"] / da["scale"]),
                    "verdict": verdict})
        res["grid"].append(rec)
        print(f"a={a:>5} b={b:>5}: delta_FB={dFB.str(5)}  delta_loc in [{loc_lo:.6g}, {loc_up:.6g}] ({which})  "
              f"FB/loc={rec['ratio_FB_over_loc']:.4g}  normalised delta_FB={rec['delta_FB_normalised']:.4g}  -> {verdict}",
              flush=True)

c3 = {c: {"offdiag_max": v["offmax"], "grad_max": v["gmax"], "scale": s(v["scale"], 4),
          "rel_off": v["offmax"] / fl(v["scale"]), "rel_grad": v["gmax"] / fl(v["scale"])} for c, v in cache.items()}
c3_ok = all(x["rel_off"] < 1e-60 and x["rel_grad"] < 1e-60 for x in c3.values())
print("C3 (Lemma H and criticality, relative off-diagonal and gradient < 1e-60 at every scale):", c3_ok, flush=True)
res["controls"]["C3"] = {"ok": c3_ok, "per_scale": c3}

# ---- control C4 (independent of hess.py): Bain second derivative of T_12 + delta T_3 by finite differences of the
# certified theta changes sign across delta_loc(12, 3) (Bain direction), as predicted.
rec = next(r for r in res["grid"] if r["a"] == "12" and r["b"] == "3")
c4 = {"available": rec.get("local_direction") == "Bain"}
if c4["available"]:
    dl = arb((rec["delta_loc_lo"] + rec["delta_loc_up"]) / 2)
    h = arb(10) ** -25; s6 = arb(6).sqrt(); u0 = arb(2).root(4)
    def Tm2(c, u):
        A, C = T.bain(u); return T.theta_m1(arb(c), A, C) + T.theta_m1(arb(c), 2 / A, 4 / C)
    def second(delta):
        f = lambda t: Tm2("12", u0 * (-3 * t / s6).exp()) + delta * Tm2("3", u0 * (-3 * t / s6).exp())
        return (f(h) - 2 * f(arb(0)) + f(-h)) / (h * h)
    below, above = second(dl * arb("0.99")), second(dl * arb("1.01"))
    c4.update({"at_0.99": below.str(8), "at_1.01": above.str(8), "ok": bool(below > 0 and above < 0)})
print("C4 (finite differences across delta_loc(12,3)):", c4, flush=True)
res["controls"]["C4"] = c4

# ---- metrics
decided = [r for r in res["grid"] if "verdict" in r]
M1 = sum(1 for r in decided if r["verdict"] == "H-meta FALSIFIED")
und = sum(1 for r in decided if r["verdict"].startswith("UNDECIDED"))
held = sum(1 for r in decided if r["verdict"] == "H-meta holds")
fin = [r for r in decided if r["delta_loc_lo"] != float("inf")]
absv = [r["delta_FB_up"] for r in decided]; nrm = [abs(r["delta_FB_normalised"]) for r in decided]
res["metrics"] = {"points": len(res["grid"]), "decided": len(decided), "held": held, "falsified": M1, "undecided": und,
                  "max_ratio_FB_over_loc": max((r["ratio_FB_over_loc"] for r in fin), default=None),
                  "abs_spread": max(absv) / min(absv), "normalised_spread": max(nrm) / min(nrm),
                  "controls_ok": bool(c1["ok"] and all(x["D_identity"] and x["H_identity"] for x in c2) and c3_ok
                                      and c4.get("ok", False))}
print("METRICS:", json.dumps(res["metrics"]), flush=True)
print(f"total elapsed {time.time()-t0:.1f}s", flush=True)
json.dump(res, open(OUT, "w"), indent=1)
