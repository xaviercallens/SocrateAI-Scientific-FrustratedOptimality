"""H3 summary: certified (Arb) enclosures of u_k, u_inf, the metric, and first-order (Tier X) law.
Run: python -I summary.py"""
import json
from flint import arb, ctx
ctx.prec = 256
R = {}
for k in ("12", "16", "18", "20", "22", "26", "inf"):
    d = json.load(open(f"zk_{k}.json"))
    assert d["P2_at_UL"] and d["cover_ok"] and d["tail_infinity_ok"] and d["controls_all_as_expected"] and d["u_low"] and d["u_up"]
    R[k] = arb(d["u_low"]).union(arb(d["u_up"]))
    print(f"u_{k:3s} in [{d['u_low'][:34]}, {d['u_up'][:34]}]  width {(arb(d['u_up'])-arb(d['u_low'])).str(3)}  tau(2) = {d.get('tau_2_3_5',['-'])[0]}")
ui = R["inf"]
out = {}
print()
for k in ("12", "16", "18", "20", "22", "26"):
    dlt = R[k] - ui
    kk = int(k)
    tau2 = json.load(open(f"zk_{k}.json"))["tau_2_3_5"][0]
    pred = arb(tau2) / arb(2) ** (kk - 1)
    out[k] = {"u_k_minus_u_inf": dlt.str(25), "ratio_to_tau2_over_2^(k-1)": (dlt / pred).str(12),
              "abs_times_2^((k-1)/2)": (abs(dlt) * arb(2) ** (arb(kk - 1) / 2)).str(8)}
    print(f"k = {k}: u_k - u_inf = {dlt.str(25)};  (u_k-u_inf)/(tau_k(2) 2^-(k-1)) = {(dlt/pred).str(12)};  |.| 2^((k-1)/2) = {(abs(dlt)*arb(2)**(arb(kk-1)/2)).str(8)}")
m = abs(R["16"] - ui) / abs(R["12"] - ui)
m2 = abs(R["20"] - ui) / abs(R["16"] - ui)
print("\nMETRIC |u_16 - u_inf| / |u_12 - u_inf| =", m.str(30), " < 1:", bool(m < 1))
print("|u_20 - u_inf| / |u_16 - u_inf| =", m2.str(30))
b16 = bool(R["16"] > R["12"]) and bool(R["16"] < ui + arb("1e-3"))
b20 = bool(R["20"] > R["12"]) and bool(R["20"] < ui + arb("1e-3"))
print("kill (b) clause 'u_16 between u_12 and u_inf + 1e-3':", b16, "; certified u_16 > u_inf + 1e-3:", bool(R["16"] > ui + arb("1e-3")))
print("kill (b) clause 'u_20 between u_12 and u_inf + 1e-3':", b20, "; u_20 - u_inf =", (R["20"] - ui).str(20))
# defining equation of u_inf, checked in Arb at the two ends
for nm, key in (("u_low", "u_low"), ("u_up", "u_up")):
    u = arb(json.load(open("zk_inf.json"))[key])
    v = u.zeta() * (arb(2) ** u - 1) - (arb(2) ** u + 1)
    print(f"zeta(u)(2^u-1) - (2^u+1) at {nm}: {v.str(8)}")
out.update({"metric": m.str(30), "metric_lt_1": bool(m < 1), "ratio_20_16": m2.str(30), "b16_between": b16, "b20_between": b20,
            "u16_gt_uinf_plus_1e-3": bool(R["16"] > ui + arb("1e-3"))})
# F8 comparison (k = 12): F8 bracket for sigma* - 11
f8lo, f8hi = arb("1.926341700473371443327716103128143"), arb("1.926341700473371443327716103128569")
d12 = json.load(open("zk_12.json"))
out["k12_contains_F8"] = bool(arb(d12["u_low"]) < f8lo) and bool(arb(d12["u_up"]) > f8hi)
out["k12_width"] = (arb(d12["u_up"]) - arb(d12["u_low"])).str(5)
print("k = 12 bracket contains the F8 bracket:", out["k12_contains_F8"], " width", out["k12_width"])
for k in (12, 16, 20):
    n = 2 * k
    phi = R[str(k)] - 1
    print(f"rank {n}: sigma* = {k-1} + u_k, phi = {phi.str(20)}, phi/n = {(phi/n).str(10)}")
    out[f"phi_over_n_{n}"] = (phi / n).str(12)
json.dump(out, open("summary.json", "w"), indent=1)
