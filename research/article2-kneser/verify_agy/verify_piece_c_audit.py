#!/usr/bin/env python3
"""Audit of WENG6 frozen criteria (PREREG_WENG6 + 3 addenda), LOG.md, and every number in RESULT.md against out/*."""
import json
import math
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
ART2 = REPO / "research" / "article2-kneser"
MOY = ART2 / "moyennes"
W6 = MOY / "weng6_arb"
OUT = W6 / "out"

INV_SQRT2 = 2.0 ** -0.5


def aval(name: str) -> float:
    return INV_SQRT2 if name.startswith("2^") else float(name)


def main() -> int:
    fails: list[str] = []
    notes: list[str] = []

    def check(label: str, cond: bool, detail: str = "") -> None:
        st = "PASS" if cond else "FAIL"
        print(f"[{st}] {label}: {detail}")
        if not cond:
            fails.append(f"{label}: {detail}")

    A = json.loads((OUT / "mainA_result.json").read_text())
    B = json.loads((OUT / "mainB_result.json").read_text())
    C = json.loads((OUT / "fineC_result.json").read_text())
    W5 = json.loads((MOY / "RESULT_WENG5_check.json").read_text())

    print("=== 1. Dataset dimensions and weak-point numbers in RESULT.md / LOG.md ===")
    ncol_A = len(A["columns"])
    ncol_B = len(B["columns"])
    ncol_C = len(C["columns"])
    nl_A = (max(A["heights"]) - 1) * A["config"]["line_steps_per_unit"] + 1
    tot_line_pts_A = ncol_A * nl_A
    unsure_A = sum(c["unsure_sign_points"] for c in A["columns"])
    unsure_B = sum(c["unsure_sign_points"] for c in B["columns"])
    unsure_C = sum(c["unsure_sign_points"] for c in C["columns"])
    check("Setting A has 92 values of a", ncol_A == 92, f"ncol_A={ncol_A}")
    check("Setting B actually has 20 values of a (19 decimal + 2^(-1/2); RESULT.md erroneously says 19)", ncol_B == 20, f"ncol_B={ncol_B}")
    notes.append(
        "RESULT.md (lines 37, 39) states Setting B covers '19 values of a' / '19 x 5 windows' / '19 of the 92 values of a', "
        "whereas cfg_main_B.json (19 in a_millis + with_inv_sqrt2: true), mainB_result.json, and mainB_analysis_and_comparison.txt "
        "actually have 20 values of a (20 x 5 = 100 windows, covering 20 of the 92 values of a)."
    )
    check("Fine sweep C has 30 values of a (29 on 0.0005 grid + 2^(-1/2))", ncol_C == 30, f"ncol_C={ncol_C}")
    check("Setting A total line points ~ 1.47 million", round(tot_line_pts_A / 1e6, 2) == 1.47, f"exact={tot_line_pts_A}")
    check("Setting A unsure_sign_points == 332", unsure_A == 332, f"unsure_A={unsure_A}, unsure_B={unsure_B}, unsure_C={unsure_C}")
    unsure_cols = [(c["a"], c["unsure_sign_points"]) for c in A["columns"] if c["unsure_sign_points"] > 0]
    print(f"  Columns in A with unsure_sign_points > 0: {len(unsure_cols)} of {ncol_A}, min={min(x[1] for x in unsure_cols)}, max={max(x[1] for x in unsure_cols)}")

    check("LOG.md durations (3676 s, 927 s, 2970 s)", (A["seconds"], C["seconds"], B["seconds"]) == (3676, 927, 2970),
          f"A={A['seconds']}s, C={C['seconds']}s, B={B['seconds']}s")

    max_step_A = max(c["windows"][str(T)]["max_arg_step"] for c in A["columns"] for T in A["heights"])
    max_step_B = max(c["windows"][str(T)]["max_arg_step"] for c in B["columns"] for T in B["heights"])
    max_step_C = max(c["windows"][str(T)]["max_arg_step"] for c in C["columns"] for T in C["heights"])
    print(f"  Max phase steps: A={max_step_A}, B={max_step_B}, C={max_step_C} (RESULT.md states '1.5 rad')")
    check("Max phase step rounds to 1.5 rad", round(max(max_step_A, max_step_B, max_step_C), 1) == 1.5)

    print("\n=== 2. Winding integer closeness & parity across all runs ===")
    for tag, D in (("A", A), ("B", B), ("C", C)):
        max_int_gap = max(abs(c["windows"][str(T)]["total_raw"] - c["windows"][str(T)]["total"]) for c in D["columns"] for T in D["heights"])
        bad_off = [(c["a"], T, c["windows"][str(T)]["off_line"]) for c in D["columns"] for T in D["heights"]
                   if c["windows"][str(T)]["off_line"] < 0 or c["windows"][str(T)]["off_line"] % 2 != 0]
        rec_pairs = sum(c["windows"][str(T)]["recovered_pairs"] for c in D["columns"] for T in D["heights"])
        check(f"Run {tag}: winding totals integer to 4 decimals, no neg/odd off_line, recovered_pairs=0",
              max_int_gap == 0.0 and not bad_off and rec_pairs == 0,
              f"max_int_gap={max_int_gap}, bad_off={bad_off}, rec_pairs={rec_pairs}")

    print("\n=== 3. Table in RESULT.md (Setting A, 92 values of a) vs mainA_result.json ===")
    colsA = sorted(A["columns"], key=lambda c: aval(c["a"]))
    for T in A["heights"]:
        tots = sorted({c["windows"][str(T)]["total"] for c in colsA})
        offs_all = [c["windows"][str(T)]["off_line"] for c in colsA]
        offs_prereg = [c["windows"][str(T)]["off_line"] for c in colsA if 0.68 - 1e-9 <= aval(c["a"]) <= 0.80 + 1e-9]
        min_off_all = min(offs_all)
        max_off_all = max(offs_all)
        argmins_all = [c["a"] for c in colsA if c["windows"][str(T)]["off_line"] == min_off_all]
        zero_off_grid = [c["a"] for c in colsA if not c["a"].startswith("2^") and c["windows"][str(T)]["off_line"] == 0]
        print(f"  T={T:3d}: totals={tots}, zero_off_grid=({zero_off_grid[0]}..{zero_off_grid[-1]}, n={len(zero_off_grid)})" if zero_off_grid
              else f"  T={T:3d}: totals={tots}, zero_off_grid=NONE",
              f"| off_all=[{min_off_all}, {max_off_all}] at min={argmins_all} | off_[0.68,0.80]=[{min(offs_prereg)}, {max(offs_prereg)}]")

    # Specific checks on RESULT.md claims:
    # 1) At T=160, RESULT.md table says "6 (a = 0.772) to 20" — check which values achieve 6!
    t160_min_a = [c["a"] for c in colsA if c["windows"]["160"]["off_line"] == 6]
    print(f"  [FINDING CHECK] Values of a with minimum off_line=6 at T=160: {t160_min_a}")
    if t160_min_a != ["0.77200"]:
        notes.append(f"RESULT.md table says '6 (a = 0.772) to 20' at T=160, omitting that a = 0.774 ALSO achieves the minimum 6 ({t160_min_a}).")

    # 2) At T=320, percentage on the line across all 92 values
    ratios_320 = [c["windows"]["320"]["on_line"] / c["windows"]["320"]["total"] for c in colsA]
    print(f"  T=320 on-line fraction range: {min(ratios_320)*100:.2f}% to {max(ratios_320)*100:.2f}% (RESULT.md: '78 % to 89 %')")
    check("T=320 on-line share rounds to 78%..89%", round(min(ratios_320) * 100) == 78 and round(max(ratios_320) * 100) == 89)

    # 3) At a = 2^(-1/2), 0.74, 0.772
    by_a = {c["a"]: c for c in colsA}
    for key, exp in (("2^(-1/2)", (141, 123, 18)), ("0.74000", (141, 127, 14)), ("0.77200", (141, 135, 6))):
        w = by_a[key]["windows"]["160"]
        got = (w["total"], w["on_line"], w["off_line"])
        check(f"Producer T=160 counts for a={key}", got == exp, f"got={got}")
    check("Producer a=2^(-1/2) counts at T=80 and T=320",
          (by_a["2^(-1/2)"]["windows"]["80"]["on_line"], by_a["2^(-1/2)"]["windows"]["80"]["total"],
           by_a["2^(-1/2)"]["windows"]["320"]["on_line"], by_a["2^(-1/2)"]["windows"]["320"]["total"]) == (53, 53, 282, 352))

    # 4) Fine sweep C: left edge at T=80 and off-line range at T=160
    colsC = sorted(C["columns"], key=lambda c: aval(c["a"]))
    c80_zero = [c["a"] for c in colsC if not c["a"].startswith("2^") and c["windows"]["80"]["off_line"] == 0]
    c80_nonzero = [c["a"] for c in colsC if not c["a"].startswith("2^") and c["windows"]["80"]["off_line"] > 0]
    c160_offs = [c["windows"]["160"]["off_line"] for c in colsC]
    print(f"  Fine sweep C: T=80 off>0 up to {c80_nonzero[-1]}, off==0 from {c80_zero[0]} to {c80_zero[-1]}; T=160 off range=[{min(c160_offs)}, {max(c160_offs)}]")
    check("Fine sweep C left edge at T=80 between 0.7055 and 0.7060", c80_nonzero[-1] == "0.70550" and c80_zero[0] == "0.70600")
    check("Fine sweep C T=160 off-line range is 16 to 20", (min(c160_offs), max(c160_offs)) == (16, 20))

    print("\n=== 4. Setting A vs Setting B comparison ===")
    by_b = {c["a"]: c for c in B["columns"]}
    diffs_AB = []
    for k, cb in by_b.items():
        ca = by_a[k]
        for T in B["heights"]:
            wa, wb = ca["windows"][str(T)], cb["windows"][str(T)]
            if (wa["total"], wa["on_line"], wa["off_line"]) != (wb["total"], wb["on_line"], wb["off_line"]):
                diffs_AB.append((k, T, wa, wb))
    check("0 differing counts between A and B over 19x5 windows", len(diffs_AB) == 0, f"diffs={len(diffs_AB)}")

    worst_gap = 0.0
    idx_A = {c["a"]: i for i, c in enumerate(A["columns"])}
    idx_B = {c["a"]: i for i, c in enumerate(B["columns"])}
    for t_str, vals_B in B["samples"].items():
        vals_A = A["samples"][t_str]
        t_val = float(t_str)
        for k, jb in idx_B.items():
            ja = idx_A[k]
            la = math.log(abs(vals_A[ja])) - A["phi"] * t_val
            lb = math.log(abs(vals_B[jb])) - B["phi"] * t_val
            worst_gap = max(worst_gap, abs(math.expm1(la - lb)))
    print(f"  Max relative gap of |F_a| between A and B at sample heights: {worst_gap:.3e} (RESULT.md: 1.1e-13)")
    check("Sample height gap rounds to 1.1e-13", round(worst_gap * 1e13, 1) == 1.1)

    print("\n=== 5. Controls file (out/controls.txt) and WENG5 check vs RESULT.md / LOG.md ===")
    ctrl_txt = (OUT / "controls.txt").read_text()
    gaps = [float(x) for x in re.findall(r"relative gap ([0-9.]+e[+-]\d+)", ctrl_txt)]
    # first 6 are K3, 7th is K4 mutant
    k3_gaps, k4_gap = gaps[:6], gaps[6]
    print(f"  K3 relative gaps in out/controls.txt: {k3_gaps}")
    print(f"  True min K3 gap = {min(k3_gaps):.2e}, true max K3 gap = {max(k3_gaps):.2e}")
    print(f"  RESULT.md and LOG.md wrote: '5e-69 to 9e-76' (misordered/misread mantissas vs exponents!)")
    notes.append(
        f"RESULT.md (line 33) and LOG.md (line 10) quote K3 relative gaps as '5e-69 to 9e-76', whereas the 6 values in "
        f"out/controls.txt are {[f'{g:.2e}' for g in k3_gaps]}, whose actual range is 4.97e-76 to 6.29e-69 (~5e-76 to 6e-69)."
    )
    print(f"  K4 mutant gap = {k4_gap:.2e} (LOG.md: 0.56)")

    print("  RESULT_WENG5_check.json contents:", json.dumps(W5)[:300])

    print("\n=== 6. Notes / Wording discrepancies found in RESULT.md & LOG.md ===")
    for n in notes:
        print("  * " + n)

    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
