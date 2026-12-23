#!/usr/bin/env python3
"""
Independent cross-model verification of CP-T03 sample coverage and t-loop assertions.
Written from computations/CP-T03/check.js lines 3-41 directly, before reading coverage.mjs or main.rs.
Strictly uses Python exact integers (no floats, no true division `/`).
"""

from __future__ import annotations

import ast
import json
from collections import Counter
from pathlib import Path
import time


def assert_no_floats_in_self() -> None:
    """Self-audit: verify this file contains no float literals, float() calls, or `/` division."""
    src = Path(__file__).read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Div):
            raise AssertionError(f"Forbidden float division `/` at line {node.lineno}")
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            raise AssertionError(f"Forbidden float constant at line {node.lineno}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "float":
            raise AssertionError(f"Forbidden float() call at line {node.lineno}")


def exact_div(num: int, den: int) -> int:
    if num % den != 0:
        raise AssertionError(f"Non-exact division: {num} / {den}")
    return num // den


def constants_for_modulus(M: int) -> tuple[int, int]:
    inv_286 = pow(286, -1, M)
    assert (286 * inv_286) % M == 1
    a = (-502 * inv_286) % M
    b = (-477 * inv_286) % M
    assert (10 * a + 4 * b - 2) % M == 0, f"Valuation relation failed for M={M}"
    return a, b


def top_fn(t0: int, t1: int, t2: int, a: int, b: int, N: int) -> tuple[int, int]:
    return ((t0 + a * t2) % N, (t1 + b * t2) % N)


def carry_fn(t0: int, t1: int, t2: int, a: int, b: int, N: int) -> tuple[int, int]:
    b0, b1 = top_fn(t0, t1, t2, a, b, N)
    return (exact_div(t0 + a * t2 - b0, N), exact_div(t1 + b * t2 - b1, N))


def c_fn(t0: int, t1: int, t2: int, a: int, b: int, M: int, N: int) -> tuple[int, int, int]:
    h0, h1 = carry_fn(t0, t1, t2, a, b, N)
    return (-h0, -h1, exact_div(M, N) * t2)


def draw_sample_line23(M: int, n_draws: int = 3200) -> list[tuple[int, int, int]]:
    out: list[tuple[int, int, int]] = []
    for j in range(n_draws):
        x = (17 * j * j + 3 * j + 1) % M
        y = (13 * j * j + 9 * j + 2) % M
        z = (31 * j + 7) % M
        out.append((x, y, z))
    return out


def v5_label(x: int, M: int) -> str:
    if x == 0:
        # M = 5^k
        k = 0
        tmp = M
        while tmp > 1:
            tmp = exact_div(tmp, 5)
            k += 1
        return f">={k} (zero mod {M})"
    v = 0
    while x % 5 == 0:
        x //= 5
        v += 1
    return str(v)


def analyze_sample(M: int) -> dict:
    a, b = constants_for_modulus(M)
    ts = draw_sample_line23(M, 3200)

    # Periodicity check: t_j == t_{j % M} for all j in 0..3199, and exact minimal period in 0..3199
    periodic_mod_M = all(ts[j] == ts[j % M] for j in range(len(ts)))
    min_period = None
    for p in range(1, M + 1):
        if all(ts[j] == ts[j % p] for j in range(len(ts))):
            min_period = p
            break

    triple_counts = Counter(ts)
    mult_hist = dict(sorted(Counter(triple_counts.values()).items()))

    distinct_c0 = len({t[0] for t in ts})
    distinct_c1 = len({t[1] for t in ts})
    distinct_c2 = len({t[2] for t in ts})

    tops = [top_fn(t[0], t[1], t[2], a, b, M) for t in ts]
    distinct_tops = len(set(tops))

    zero_triple_drawn = (0, 0, 0) in triple_counts
    second_coord_div_by_5_count = sum(1 for t in ts if t[1] % 5 == 0)
    mod5_table_second_coord = {r: (13 * r * r + 9 * r + 2) % 5 for r in range(5)}

    distinct_triples_list = list(triple_counts.keys())
    val5_distinct = {
        f"coord_{idx}": dict(sorted(Counter(v5_label(t[idx], M) for t in distinct_triples_list).items()))
        for idx in range(3)
    }
    zero_in_coords = [any(t[idx] == 0 for t in ts) for idx in range(3)]

    # Run the 5 assertions on the 3200 draws
    check_res = check_triples(M, ts)

    return {
        "M": M,
        "M_squared": M * M,
        "M_cubed": M * M * M,
        "a": a,
        "b": b,
        "draws": len(ts),
        "distinct_triples": len(triple_counts),
        "multiplicity_values": sorted(set(triple_counts.values())),
        "multiplicity_histogram": mult_hist,
        "distinct_residues_per_coordinate": [distinct_c0, distinct_c1, distinct_c2],
        "distinct_top_values": distinct_tops,
        "periodic_mod_M_all_3200": periodic_mod_M,
        "minimal_period": min_period,
        "zero_triple_drawn": zero_triple_drawn,
        "second_coord_divisible_by_5_draws": second_coord_div_by_5_count,
        "second_coord_ever_divisible_by_5": second_coord_div_by_5_count > 0,
        "second_coord_mod5_values": mod5_table_second_coord,
        "zero_residue_hit_per_coordinate": zero_in_coords,
        "v5_distribution_on_distinct_triples": val5_distinct,
        "assertions_on_sample": check_res,
    }


def powers_of_5_up_to(M: int) -> list[int]:
    ls: list[int] = []
    L = 1
    while L <= M:
        ls.append(L)
        L *= 5
    return ls


def check_triples(
    M: int,
    triples,
    *,
    swap_ab_in_top: bool = False,
    perturb_grade: bool = False,
    perturb_unit_prec: bool = False,
) -> dict:
    a, b = constants_for_modulus(M)
    ls = powers_of_5_up_to(M)
    l_info = []
    for L in ls:
        g = exact_div(M, L)
        js = [0, min(L - 1, 1), min(L - 1, 2), L - 1]
        l_info.append((L, g, js))

    monic_calls = 0
    monic_fails = 0
    grade_calls = 0
    grade_fails = 0
    top_prec_calls = 0
    top_prec_fails = 0
    unit_prec_calls = 0
    unit_prec_fails = 0
    transfer_calls = 0
    transfer_fails = 0

    ta, tb = (b, a) if swap_ab_in_top else (a, b)

    for t0, t1, t2 in triples:
        # top(t, M) and c(t, M)
        b0 = (t0 + ta * t2) % M
        b1 = (t1 + tb * t2) % M
        # Note: if swap_ab_in_top is True, carry uses top(t, M) as in check.js:
        # carry(t, N) = [(t[0] + a*t[2] - B[0])/N, (t[1] + b*t[2] - B[1])/N]
        # Wait: if swap_ab_in_top is True, t0 + a*t2 - b0 need not be divisible by M!
        # In check.js `/` produces a non-integer float when not divisible, whereas in exact Z we check:
        num0 = t0 + a * t2 - b0
        num1 = t1 + b * t2 - b1
        # Check monic target without float by multiplying through by M:
        # C = [-num0/M, -num1/M, t2], so M*C = [-num0, -num1, M*t2].
        # Wait: ONLY if carry divides by M cleanly! If num0 % M != 0, in IEEE-754 (-num0/M)*M == -num0 up to rounding,
        # Wait: let's check what happens if top swaps a,b in check.js!
        # In check.js: carry computes (t0 + a*t2 - B0)/M, then scale(C, M) multiplies by M!
        # Hold on! In exact arithmetic (-num0/M)*M = -num0 ALWAYS, so M*C + t0*e1 + t1*e2 + t2*(a,b,-M)
        # would ALWAYS equal (B0, B1, 0) in Q, and ONLY fail in JS because of IEEE-754 float rounding `(num0/M)*M !== num0`!!
        # Let's keep pure integer division for unmutated checks, and for swap_ab_in_top check divisibility of carry!
        if not swap_ab_in_top:
            c0 = -exact_div(num0, M)
            c1 = -exact_div(num1, M)
            c2 = t2
            lhs_monic = (
                c0 * M + t0 + a * t2,
                c1 * M + t1 + b * t2,
                c2 * M - M * t2,
            )
            monic_ok = lhs_monic == (b0, b1, 0)
        else:
            # In Z, carry is in Z^2 iff num0 % M == 0 and num1 % M == 0
            monic_ok = (num0 % M == 0) and (num1 % M == 0)
        monic_calls += 1
        if not monic_ok:
            monic_fails += 1

        grade_val = (10 * t0 + 4 * t1 + 2 * t2 - 10 * b0 - 4 * b1 + (1 if perturb_grade else 0)) % M
        grade_calls += 1
        if grade_val != 0:
            grade_fails += 1

        if swap_ab_in_top:
            continue

        for L, g, js in l_info:
            s0 = t0 % L
            s1 = t1 % L
            s2 = t2 % L
            h0 = (t0 - s0) // L
            h1 = (t1 - s1) // L
            h2 = (t2 - s2) // L

            bl0 = (s0 + a * s2) % L
            bl1 = (s1 + b * s2) % L

            top_prec_calls += 1
            if (b0 % L != bl0) or (b1 % L != bl1):
                top_prec_fails += 1
                continue

            u0 = (b0 - bl0) // L
            u1 = (b1 - bl1) // L

            # c(s, L) = [-(s0 + a*s2 - bl0)//L, -(s1 + b*s2 - bl1)//L, (M//L)*s2]
            cs0 = -((s0 + a * s2 - bl0) // L)
            cs1 = -((s1 + b * s2 - bl1) // L)
            cs2 = g * s2

            lhs_u = (
                c0 * g + h0 + a * h2,
                c1 * g + h1 + b * h2,
                c2 * g - M * h2,
            )
            rhs_u = (
                cs0 + u0 + (1 if perturb_unit_prec else 0),
                cs1 + u1,
                cs2,
            )
            unit_prec_calls += 1
            if lhs_u != rhs_u:
                unit_prec_fails += 1

            for j in js:
                lhs_tr = (lhs_u[0] * (-j), lhs_u[1] * (-j), lhs_u[2] * (-j))
                rhs_tr = (rhs_u[0] * (-j), rhs_u[1] * (-j), rhs_u[2] * (-j))
                transfer_calls += 1
                if lhs_tr != rhs_tr:
                    transfer_fails += 1

    return {
        "monic_target": {"calls": monic_calls, "fails": monic_fails},
        "grade": {"calls": grade_calls, "fails": grade_fails},
        "top_precision": {"calls": top_prec_calls, "fails": top_prec_fails},
        "unit_precision": {"calls": unit_prec_calls, "fails": unit_prec_fails},
        "transfer_monomial": {"calls": transfer_calls, "fails": transfer_fails},
    }


def full_enumeration(M: int, all_five: bool = True) -> dict:
    t_start = time.monotonic_ns()
    a, b = constants_for_modulus(M)
    if all_five:
        gen = ((x, y, z) for x in range(M) for y in range(M) for z in range(M))
        res = check_triples(M, gen)
        # Also verify fiber assertions for M <= 25 just like check.js lines 40-44
        fiber_checks = None
        if M <= 25:
            fiber_checks = {}
            for L in powers_of_5_up_to(M):
                g = exact_div(M, L)
                counts: Counter[tuple[int, int, int, int, int]] = Counter()
                for x in range(M):
                    for y in range(M):
                        for z in range(M):
                            b0 = (x + a * z) % M
                            b1 = (y + b * z) % M
                            key = (x % L, y % L, z % L, b0, b1)
                            counts[key] += 1
                comp_ok = len(counts) == M * M * L
                bad_fibers = sum(1 for v in counts.values() if v != g)
                fiber_checks[str(L)] = {
                    "components": len(counts),
                    "expected_components": M * M * L,
                    "component_count_ok": comp_ok,
                    "branch_count_calls": len(counts),
                    "bad_fibers": bad_fibers,
                }
        elapsed_ms = (time.monotonic_ns() - t_start) // 1_000_000
        return {
            "M": M,
            "a": a,
            "b": b,
            "mode": "all_five_assertions",
            "triples": M * M * M,
            "assertions": res,
            "fiber_checks": fiber_checks,
            "elapsed_ms": elapsed_ms,
        }
    else:
        monic_calls = 0
        monic_fails = 0
        grade_calls = 0
        grade_fails = 0
        for x in range(M):
            for y in range(M):
                for z in range(M):
                    b0 = (x + a * z) % M
                    b1 = (y + b * z) % M
                    c0 = -((x + a * z - b0) // M)
                    c1 = -((y + b * z - b1) // M)
                    c2 = z
                    if (c0 * M + x + a * z != b0) or (c1 * M + y + b * z != b1) or (c2 * M - M * z != 0):
                        monic_fails += 1
                    monic_calls += 1
                    if (10 * x + 4 * y + 2 * z - 10 * b0 - 4 * b1) % M != 0:
                        grade_fails += 1
                    grade_calls += 1
        elapsed_ms = (time.monotonic_ns() - t_start) // 1_000_000
        return {
            "M": M,
            "a": a,
            "b": b,
            "mode": "monic_and_grade",
            "triples": M * M * M,
            "assertions": {
                "monic_target": {"calls": monic_calls, "fails": monic_fails},
                "grade": {"calls": grade_calls, "fails": grade_fails},
            },
            "elapsed_ms": elapsed_ms,
        }


def main() -> None:
    assert_no_floats_in_self()

    # Negative self-tests on M = 5 to prove our checker is live
    neg_grade = check_triples(5, ((x, y, z) for x in range(5) for y in range(5) for z in range(5)), perturb_grade=True)
    assert neg_grade["grade"]["fails"] == 125
    neg_unit = check_triples(5, ((x, y, z) for x in range(5) for y in range(5) for z in range(5)), perturb_unit_prec=True)
    assert neg_unit["unit_precision"]["fails"] == 250
    # Note: for j=0 transfer monomial multiplies both sides by 0 so j=0 doesn't fail; for L=5, j in [0,1,2,4] has 3 nonzero j's -> 3*125 = 375 fails!
    assert neg_unit["transfer_monomial"]["fails"] == 375

    out = {
        "ast_no_float_audit": "PASS",
        "negative_self_tests_M5": {
            "perturb_grade_fails": neg_grade["grade"]["fails"],
            "perturb_unit_prec_fails": neg_unit["unit_precision"]["fails"],
            "perturb_unit_prec_transfer_fails": neg_unit["transfer_monomial"]["fails"],
        },
        "sample_analysis": {
            "25": analyze_sample(25),
            "125": analyze_sample(125),
            "625": analyze_sample(625),
        },
        "full_enumeration": {
            "5": full_enumeration(5, all_five=True),
            "25": full_enumeration(25, all_five=True),
            "125": full_enumeration(125, all_five=True),
        },
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
