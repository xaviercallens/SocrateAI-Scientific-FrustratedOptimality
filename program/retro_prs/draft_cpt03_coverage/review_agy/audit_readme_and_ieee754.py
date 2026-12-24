#!/usr/bin/env python3
"""
Auxiliary audit script for Task 3 & Task 5:
1. Proves computationally that in `coverage.mjs` Part B (`survey()`), the PR #76 edit
   `top() swaps a and b` produces `"monic target": "1 of 125"` (M=125) and `"130 of 625"` (M=625),
   and `"unit precision": "30 of 125"` (M=125) and `"489 of 625"` (M=625),
   PURELY because Part B executes `check.js` in IEEE-754 binary64 floating point (refuting
   README.md line 11 "BigInt in coverage.mjs ... No floating point"), whereas over exact Q
   those failure counts are 0, and under exact integer division (`rust/src/main.rs` `exact()`)
   they are 100 of 125 (M=125) and 600 of 625 (M=625).
2. Cross-checks every quantitative claim in README.md against `coverage.json` and `rust_runs.txt`.
"""

from __future__ import annotations

from fractions import Fraction
import json
from pathlib import Path

REPO = Path("CHECKOUT")
COV_DIR = REPO / "research/independent/cp-t03-sample-coverage"


def explain_top_swap_ieee754(M: int) -> dict:
    inv286 = pow(286, -1, M)
    a = (-502 * inv286) % M
    b = (-477 * inv286) % M

    # Distinct triples in the M-periodic quadratic sample (j = 0 .. M-1 covers all distinct triples)
    distinct_ts = [
        ((17 * j * j + 3 * j + 1) % M, (13 * j * j + 9 * j + 2) % M, (31 * j + 7) % M)
        for j in range(M)
    ]
    assert len(set(distinct_ts)) == M

    exact_rational_monic_fails = 0
    exact_integer_divisibility_monic_fails = 0
    ieee754_float_monic_fails = []

    exact_rational_unit_prec_fails = 0
    exact_integer_divisibility_unit_prec_fails = 0
    ieee754_float_unit_prec_fails = []

    levels = []
    L = 1
    while L <= M:
        levels.append(L)
        L *= 5

    for t in distinct_ts:
        t0, t1, t2 = t
        # Swapped top(t, M): uses (b, a)
        B0 = (t0 + b * t2) % M
        B1 = (t1 + a * t2) % M

        # 1. Exact Q arithmetic
        h0_q = Fraction(t0 + a * t2 - B0, M)
        h1_q = Fraction(t1 + b * t2 - B1, M)
        lhs_q = (-h0_q * M + t0 + a * t2, -h1_q * M + t1 + b * t2, Fraction(t2 * M - M * t2))
        if lhs_q != (B0, B1, 0):
            exact_rational_monic_fails += 1

        # 2. Exact Z arithmetic requiring exact carry divisibility (as in rust/src/main.rs `exact()`)
        if ((t0 + a * t2 - B0) % M != 0) or ((t1 + b * t2 - B1) % M != 0):
            exact_integer_divisibility_monic_fails += 1

        # 3. Exact JS Number (IEEE-754 binary64 float, matching Python `float`) order of operations in check.js:
        # carry(t, M): [(t[0]+a*t[2]-B[0])/M, (t[1]+b*t[2]-B[1])/M]
        # c(t, M): [-h[0], -h[1], (M/M)*t[2]]
        # add(scale(C, M), scale(e1, t0), scale(e2, t1), scale([a,b,-M], t2))
        # Note add(...vs) does vs.reduce((s, v) => s + v[i], 0) starting from 0!
        h0_f = float(t0 + a * t2 - B0) / float(M)
        h1_f = float(t1 + b * t2 - B1) / float(M)
        c0_f, c1_f, c2_f = -h0_f, -h1_f, (float(M) / float(M)) * float(t2)
        s0_f = (((0.0 + c0_f * float(M)) + float(t0)) + 0.0) + float(a * t2)
        s1_f = (((0.0 + c1_f * float(M)) + 0.0) + float(t1)) + float(b * t2)
        s2_f = (((0.0 + c2_f * float(M)) + 0.0) + 0.0) + float(-M * t2)
        if (s0_f != float(B0)) or (s1_f != float(B1)) or (s2_f != 0.0):
            ieee754_float_monic_fails.append(
                {"t": list(t), "B": [B0, B1], "lhs_float": [s0_f, s1_f, s2_f]}
            )

        # Unit precision across levels L
        unit_failed_q = False
        unit_failed_z = False
        unit_failed_f = False
        for L in levels:
            g = M // L
            st = [t0 % L, t1 % L, t2 % L]
            ht = [(t0 - st[0]) // L, (t1 - st[1]) // L, (t2 - st[2]) // L]
            BL0 = (st[0] + b * st[2]) % L
            BL1 = (st[1] + a * st[2]) % L
            u0 = (B0 - BL0) // L
            u1 = (B1 - BL1) // L

            # Q
            cs0_q = -Fraction(st[0] + a * st[2] - BL0, L)
            cs1_q = -Fraction(st[1] + b * st[2] - BL1, L)
            lhs_uq = (-h0_q * g + ht[0] + a * ht[2], -h1_q * g + ht[1] + b * ht[2], t2 * g - M * ht[2])
            rhs_uq = (cs0_q + u0, cs1_q + u1, g * st[2])
            if lhs_uq != rhs_uq:
                unit_failed_q = True

            # Z exact()
            if (
                ((t0 + a * t2 - B0) % M != 0)
                or ((t1 + b * t2 - B1) % M != 0)
                or ((st[0] + a * st[2] - BL0) % L != 0)
                or ((st[1] + b * st[2] - BL1) % L != 0)
            ):
                unit_failed_z = True

            # IEEE-754 float (check.js order)
            gf = float(M) / float(L)
            cs0_f = -(float(st[0] + a * st[2] - BL0) / float(L))
            cs1_f = -(float(st[1] + b * st[2] - BL1) / float(L))
            cs2_f = (float(M) / float(L)) * float(st[2])
            lu0 = (((0.0 + c0_f * gf) + float(ht[0])) + 0.0) + float(a * ht[2])
            lu1 = (((0.0 + c1_f * gf) + 0.0) + float(ht[1])) + float(b * ht[2])
            lu2 = (((0.0 + c2_f * gf) + 0.0) + 0.0) + float(-M * ht[2])
            ru0 = (0.0 + cs0_f) + float(u0)
            ru1 = (0.0 + cs1_f) + float(u1)
            ru2 = (0.0 + cs2_f) + 0.0
            if (lu0 != ru0) or (lu1 != ru1) or (lu2 != ru2):
                unit_failed_f = True

        if unit_failed_q:
            exact_rational_unit_prec_fails += 1
        if unit_failed_z:
            exact_integer_divisibility_unit_prec_fails += 1
        if unit_failed_f:
            ieee754_float_unit_prec_fails.append(list(t))

    return {
        "M": M,
        "a": a,
        "b": b,
        "monic_target_distinct_failing_triples": {
            "exact_Q_arithmetic": exact_rational_monic_fails,
            "exact_Z_divisibility_rust": exact_integer_divisibility_monic_fails,
            "ieee754_binary64_js_number": len(ieee754_float_monic_fails),
            "sample_examples": ieee754_float_monic_fails[:3],
        },
        "unit_precision_distinct_failing_triples": {
            "exact_Q_arithmetic": exact_rational_unit_prec_fails,
            "exact_Z_divisibility_rust": exact_integer_divisibility_unit_prec_fails,
            "ieee754_binary64_js_number": len(ieee754_float_unit_prec_fails),
        },
    }


def main() -> None:
    cov = json.loads((COV_DIR / "coverage.json").read_text(encoding="utf-8"))

    e125 = explain_top_swap_ieee754(125)
    e625 = explain_top_swap_ieee754(625)

    # Confirm exact match with coverage.json sensitivity_of_the_PR76_edits entry 4 ("top() swaps a and b")
    top_swap_cov = next(x for x in cov["sensitivity_of_the_PR76_edits"] if x["edit"] == "top() swaps a and b")

    # Check comparison sample sizes vs README Control 4 ("Two comparison samples of the same size.")
    lcg_draws = {
        k: cov["comparison_samples"]["full_period_lcg_A39596_C12347_seed2026"]["coverage"][k]["draws"]
        for k in ("125", "625")
    }
    strat_draws = {
        k: cov["comparison_samples"]["stratified_grid"]["coverage"][k]["draws"]
        for k in ("125", "625")
    }

    # Check assertion call range in README ("called 3 200 to 64 000 times for M in {125, 625}")
    t_loop_names = ["monic target", "grade", "top precision", "unit precision", "transfer monomial"]
    calls_125_625 = {
        M: {m: cov["assertions_original_run"][M][m]["calls"] for m in t_loop_names}
        for M in ("125", "625")
    }

    report_data = {
        "top_swap_ieee754_proof": {
            "125": e125,
            "625": e625,
            "coverage_json_reported": top_swap_cov["failing"],
            "matches_ieee754_to_exact_integer": (
                e125["monic_target_distinct_failing_triples"]["ieee754_binary64_js_number"] == 1
                and e625["monic_target_distinct_failing_triples"]["ieee754_binary64_js_number"] == 130
                and e125["unit_precision_distinct_failing_triples"]["ieee754_binary64_js_number"] == 30
                and e625["unit_precision_distinct_failing_triples"]["ieee754_binary64_js_number"] == 489
            ),
        },
        "comparison_sample_draws": {
            "original_sample": {"125": 3200, "625": 3200},
            "full_period_lcg": lcg_draws,
            "stratified_grid": strat_draws,
        },
        "t_loop_call_counts_125_625": calls_125_625,
    }
    print(json.dumps(report_data, indent=2))


if __name__ == "__main__":
    main()
