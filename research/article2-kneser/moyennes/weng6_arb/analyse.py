#!/usr/bin/env python3
"""Applies the frozen criteria (PREREG_WENG6.md and its three addenda) to a result file of weng6_arb.py, and compares two
settings. Written with AI assistance. Usage: analyse.py <resultA.json> [<resultB.json>]"""
import sys, json, math
A = json.load(open(sys.argv[1])); B = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
INV = 2 ** -0.5
def val(name): return INV if name.startswith("2^") else float(name)
cols = sorted(A["columns"], key=lambda c: val(c["a"]))
def runs(T, lo, hi):
    """Maximal runs of consecutive sweep values with no zero off the line, as (first a, last a, number of values)."""
    sw = [c for c in cols if not c["a"].startswith("2^") and lo - 1e-9 <= val(c["a"]) <= hi + 1e-9]
    out = []; cur = None
    for c in sw:
        if c["windows"][str(T)]["off_line"] == 0:
            cur = [val(c["a"]), val(c["a"]), 1] if cur is None else [cur[0], val(c["a"]), cur[2] + 1]
        elif cur: out.append(tuple(cur)); cur = None
    if cur: out.append(tuple(cur))
    return out, sw
def band(T, lo, hi):
    rs, sw = runs(T, lo, hi)
    main = next((r for r in rs if r[0] - 0.002 <= INV <= r[1] + 0.002), max(rs, key=lambda r: r[2]) if rs else None)
    return rs, main
print("totals and counts per window (total / on the line / off the line):")
for c in cols:
    w = c["windows"]; print(f"  a = {c['a']:<9}", "  ".join(f"T={T}: {w[str(T)]['total']}/{w[str(T)]['on_line']}/{w[str(T)]['off_line']}" for T in A["heights"]))
bad_int = max(abs(c["windows"][str(T)]["total_raw"] - c["windows"][str(T)]["total"]) for c in cols for T in A["heights"])
neg = [(c["a"], T) for c in cols for T in A["heights"] if c["windows"][str(T)]["off_line"] < 0 or c["windows"][str(T)]["off_line"] % 2]
print(f"\nlargest distance of a winding total from an integer: {bad_int:.4f}; negative or odd off-line counts: {neg}")
print(f"largest phase step on a contour: {max(c['windows'][str(T)]['max_arg_step'] for c in cols for T in A['heights'])}; "
      f"points of the line with unsure sign: {sum(c['unsure_sign_points'] for c in cols)}; pairs recovered by refinement: "
      f"{sum(c['windows'][str(max(A['heights']))]['recovered_pairs'] for c in cols)}")
res = {}
for T in A["heights"]:
    lo, hi = (0.74, 0.86) if T == 20 else (0.68, 0.80)
    rs, main = band(T, lo, hi); res[T] = main
    rs_all, main_all = band(T, 0.68, 0.86)
    print(f"T = {T}: sweep [{lo} ; {hi}]: runs with nothing off the line {rs}; band retained {main}; over the whole grid [0.68 ; 0.86]: {rs_all}")
g = {T: (res[T][0] if res[T] else None) for T in res}; d = {T: (res[T][1] if res[T] else None) for T in res}
def inside(x, lo, hi): return x is not None and lo - 1e-9 <= x <= hi + 1e-9
print("\nverdicts (criteria as frozen; edges are grid values, step 0.002):")
if 160 in res and 320 in res:
    if res[160] is None or res[320] is None: h6 = "REFUTED (the band has disappeared at one of the two heights)"
    elif g[160] > 0.715 or g[320] > 0.715: h6 = "REFUTED (left edge beyond 0.715)"
    elif inside(g[160], 0.700, 0.712) and inside(g[320], 0.700, 0.712): h6 = "HELD"
    else: h6 = "INCONCLUSIVE"
    print(f"  H6 (Xavier): g(160) = {g[160]}, g(320) = {g[320]} -> {h6}")
    if res[160] is None or res[320] is None: h6b = "INCONCLUSIVE (band gone: H6 speaks)"
    elif d[320] >= 0.770 - 1e-9 or (d.get(80) is not None and d[160] > d[80] + 1e-9): h6b = "REFUTED"
    elif d[160] <= 0.765 + 1e-9 and d[320] <= d[160] - 0.002 + 1e-9: h6b = "HELD"
    else: h6b = "INCONCLUSIVE"
    print(f"  H6b (Claude): d(80) = {d.get(80)}, d(160) = {d[160]}, d(320) = {d[320]} -> {h6b}")
    if res[160] is None or res[320] is None: out = "FONTE (to be confirmed at step 0.0005 around 2^(-1/2) before concluding, as the addendum requires)"
    else:
        w160 = d[160] - g[160]; w320 = d[320] - g[320]
        if w320 >= 0.7 * w160 - 1e-9: out = f"BANDE (w(160) = {w160:.3f}, w(320) = {w320:.3f})"
        elif w320 <= 0.5 * w160 + 1e-9 and g[320] - 0.005 <= INV <= d[320] + 0.005: out = f"GEL (w(160) = {w160:.3f}, w(320) = {w320:.3f})"
        else: out = f"NON TRANCHE (w(160) = {w160:.3f}, w(320) = {w320:.3f})"
    print(f"  three outcomes (second addendum): {out}")
if 20 in res:
    n20 = [c["windows"]["20"]["total"] for c in cols]
    if max(n20) < 8: h6c = f"INCONCLUSIVE (the window T = 20 holds {min(n20)} to {max(n20)} zeros, fewer than 8)"
    elif res[20] is None: h6c = "no band at T = 20"
    elif d[20] > 0.8165: h6c = "REFUTED (above 0.8165)"
    elif d[20] < 0.792 - 1e-9: h6c = "REFUTED (below 0.792)"
    else: h6c = "HELD"
    print(f"  H6c (Claude): d(20) = {d[20]} -> {h6c}")
# (the field "first_avoided_crossing" of the result file is not used: on unnormalised values it has false positives)
if B:
    cb = {c["a"]: c for c in B["columns"]}; diff = []
    for c in cols:
        for T in A["heights"]:
            if str(T) in cb[c["a"]]["windows"]:
                x, y = c["windows"][str(T)], cb[c["a"]]["windows"][str(T)]
                if (x["total"], x["on_line"], x["off_line"]) != (y["total"], y["on_line"], y["off_line"]): diff.append((c["a"], T, x["total"], x["on_line"], y["total"], y["on_line"]))
    print(f"\ncomparison of the two settings: {len(diff)} (a, T) pairs with different counts", diff[:10])
    worst = 0.0
    for t in A["samples"]:
        if t in B["samples"]:
            for i, c in enumerate(A["columns"]):
                jb = [k for k, cc in enumerate(B["columns"]) if cc["a"] == c["a"]][0]
                la = math.log(abs(A["samples"][t][i])) - A["phi"] * float(t); lb = math.log(abs(B["samples"][t][jb])) - B["phi"] * float(t)
                worst = max(worst, abs(math.expm1(la - lb)))
    print(f"largest relative gap of |F_a(3/4 + i t)| between the two settings at the sample heights: {worst:.3e}")
