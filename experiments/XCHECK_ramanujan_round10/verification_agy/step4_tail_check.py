#!/usr/bin/env python3
"""Step 4 numerical tail-bound verification (Gemini 4 Carbon).

Tests round10_lib.tail3 against the exact 256-bit Arb block sums computed
independently in Step 3 (verification_agy/step3_results.json), AND computes
independent 256-bit Arb upper bounds for all five 'S(...) < 1' claims.

Checks two block ranges for all 5 materials:
  1. Block (71^2, 142^2] = (5041, 20164]:
     - tail3(71).hi > exact_block(5041..20164)
     - tail3(71).hi - tail3(142).lo >= exact_block(5041..20164) >= max(0, tail3(71).lo - tail3(142).hi)
  2. Block (142^2, 400^2] = (20164, 160000]:
     - tail3(142).hi > exact_block(20164..160000)
     - tail3(142).hi - tail3(400).lo >= exact_block(20164..160000) >= max(0, tail3(142).lo - tail3(400).hi)
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from pathlib import Path

from flint import arb, ctx, fmpq

ctx.prec = 256

VDIR = Path(__file__).resolve().parent
R10_DIR = VDIR.parent
sys.path.insert(0, str(R10_DIR))

import round10_lib as r10  # imported ONLY to test round10_lib.tail3 itself in Step 4


def ri_to_floats(iv) -> tuple[float, float]:
    # Exact conversion to 256-bit arb via dyadic rational lo / 2^128, hi / 2^128
    P = 128
    scale = arb(2) ** (-P)
    return arb(iv.lo) * scale, arb(iv.hi) * scale


def arb_frac(q: F) -> arb:
    return arb(fmpq(q.numerator, q.denominator))


def indep_arb_tail3_upper(s_str: str, root: int, m: int, dens_hi: F, w_hi_at: F) -> arb:
    """Independent 256-bit Arb upper bound for sum_{n > root^2} w(n) n^(-s) using exact sqrt(3)."""
    qf = F(s_str)
    s = arb_frac(qf)
    N = arb(root * root)
    R = arb(root)
    c = arb(3).sqrt() * arb(m) / arb(2)
    ns = N ** (-s)
    k = arb.pi() * arb(4) / arb(3)
    main = ns * (R ** 3) * s / (s - arb_frac(F(3, 2)))
    t1 = ns * arb(3) * c * N * s / (s - arb(1))
    t2 = ns * arb(3) * (c ** 2) * R * s / (s - arb_frac(F(1, 2)))
    t3 = ns * (c ** 3)
    return k * (main + t1 + t2 + t3) * arb_frac(dens_hi) - ns * arb_frac(w_hi_at)


def main() -> None:
    step3 = json.loads((VDIR / "step3_results.json").read_text(encoding="utf-8"))
    blocks = step3["block_sums_for_step4"]

    N_MAX = 400 * 400
    r3 = r10.r_list(3, N_MAX + 1)
    KCOL = (F(1), F(1, 3), F(1, 3), F(1))

    def nine(n: int) -> int:
        return r3[n // 9] if n % 9 == 0 else 0

    w_lo: dict[str, list[F]] = {}
    w_hi: dict[str, list[F]] = {}
    w_lo["nacl"] = w_hi["nacl"] = [F(v) for v in r3]
    w_lo["col"] = w_hi["col"] = [r3[n] * KCOL[n % 4] for n in range(N_MAX + 1)]
    abs_tri3 = [
        F(r3[n], 2) if n % 3 == 1 else F(r3[n], 4) if n % 3 == 2 else abs(F(9 * nine(n) - r3[n], 8))
        for n in range(N_MAX + 1)
    ]
    w_hi["tri3"] = [abs_tri3[n] if n % 3 else nine(n) + F(r3[n] - nine(n), 8) for n in range(N_MAX + 1)]
    w_lo["tri3"] = [abs_tri3[n] if n % 3 else F(0) for n in range(N_MAX + 1)]
    w_lo["cscl"] = w_hi["cscl"] = [
        F((r3[n // 4] if n % 4 == 0 else 0) + (r3[n] if n % 8 == 3 else 0)) for n in range(N_MAX + 1)
    ]
    w_lo["zns"] = w_hi["zns"] = [
        (r3[n // 4] if n % 8 == 0 else 0) + (F(r3[n], 2) if n % 8 == 3 else 0) for n in range(N_MAX + 1)
    ]

    params = {
        "nacl": (1, F(1), F(1)),
        "col": (2, F(1, 2), F(1, 2)),
        "tri3": (3, F(6, 27), F(8, 27)),
        "cscl": (2, F(1, 4), F(1, 4)),
        "zns": (4, F(1, 8), F(1, 8)),
    }

    # Precompute cumulative W_lo(root^2), W_hi(root^2) for root in (71, 142, 400)
    W_lo_at = {k: {} for k in params}
    W_hi_at = {k: {} for k in params}
    for k in params:
        for rt in (71, 142, 400):
            W_lo_at[k][rt] = sum(w_lo[k][: rt * rt + 1], F(0))
            W_hi_at[k][rt] = sum(w_hi[k][: rt * rt + 1], F(0))

    def call_tail3(k: str, s_str: str, rt: int):
        m, dlo, dhi = params[k]
        return r10.tail3(F(s_str), rt, m, dlo, dhi, W_lo_at[k][rt], W_hi_at[k][rt])

    all_ok = True
    report_rows = []
    for k in ("nacl", "col", "tri3", "cscl", "zns"):
        for sig, bdata in blocks[k].items():
            t71_lo, t71_hi = ri_to_floats(call_tail3(k, sig, 71))
            t142_lo, t142_hi = ri_to_floats(call_tail3(k, sig, 142))
            t400_lo, t400_hi = ri_to_floats(call_tail3(k, sig, 400))

            ex_71_142_lo, ex_71_142_hi = [arb(str(x)) for x in bdata["sum_71sq_to_142sq_lo_hi"]]
            ex_142_400_lo, ex_142_400_hi = [arb(str(x)) for x in bdata["sum_142sq_to_400sq_lo_hi"]]

            # Block (71^2, 142^2]:
            blk1_ub = t71_hi - t142_lo
            blk1_lb = t71_lo - t142_hi
            ok_blk1_raw = bool(t71_hi > ex_71_142_hi)
            ok_blk1_ub = bool(blk1_ub > ex_71_142_hi)
            ok_blk1_lb = bool(blk1_lb < ex_71_142_lo)

            # Block (142^2, 400^2]:
            blk2_ub = t142_hi - t400_lo
            blk2_lb = t142_lo - t400_hi
            ok_blk2_raw = bool(t142_hi > ex_142_400_hi)
            ok_blk2_ub = bool(blk2_ub > ex_142_400_hi)
            ok_blk2_lb = bool(blk2_lb < ex_142_400_lo)

            row_ok = ok_blk1_raw and ok_blk1_ub and ok_blk1_lb and ok_blk2_raw and ok_blk2_ub and ok_blk2_lb
            all_ok = all_ok and row_ok
            row = {
                "material": k,
                "sigma": sig,
                "block_71_142": {
                    "exact": bdata["sum_71sq_to_142sq_str"],
                    "tail3_71_hi": t71_hi.str(10),
                    "tail3_block_ub": blk1_ub.str(10),
                    "tail3_block_lb": blk1_lb.str(10),
                    "ub_exceeds_exact": ok_blk1_ub,
                    "lb_below_exact": ok_blk1_lb,
                },
                "block_142_400": {
                    "exact": bdata["sum_142sq_to_400sq_str"],
                    "tail3_142_hi": t142_hi.str(10),
                    "tail3_block_ub": blk2_ub.str(10),
                    "tail3_block_lb": blk2_lb.str(10),
                    "ub_exceeds_exact": ok_blk2_ub,
                    "lb_below_exact": ok_blk2_lb,
                },
                "all_checks_pass": row_ok,
            }
            report_rows.append(row)
            print(
                f"{k:5s} s={sig:5s} | (71^2..142^2]: lb={blk1_lb.str(6)} < exact={bdata['sum_71sq_to_142sq_str'][:10]} < ub={blk1_ub.str(6)} ({ok_blk1_ub and ok_blk1_lb})"
                f" | (142^2..400^2]: lb={blk2_lb.str(6)} < exact={bdata['sum_142sq_to_400sq_str'][:10]} < ub={blk2_ub.str(6)} ({ok_blk2_ub and ok_blk2_lb})"
            )

    # Independent 256-bit Arb upper bound certification of all 5 "S(...) < 1" claims at N = 400^2 = 160000
    print("\n=== Independent 256-bit Arb Upper Bounds at N = 400^2 = 160,000 ===")
    lt1_checks = []
    s_partials = {r["quantity"]: r for r in step3["S_partial_sums"]}
    for k, n1, a1, sig in (
        ("nacl", 1, F(6), "2.290"),
        ("col", 1, F(2), "2.531"),
        ("tri3", 1, F(3), "1.955"),
        ("cscl", 3, F(8), "2.362"),
        ("zns", 3, F(4), "2.196"),
    ):
        m, _, dhi = params[k]
        tup = indep_arb_tail3_upper(sig, 400, m, dhi, W_hi_at[k][400])
        s_val = arb_frac(F(sig))
        first = arb_frac(a1) * (arb(n1) ** (-s_val))
        norm_tail_up = tup / first
        qname = f"S_{k}({sig})"
        p_hi = arb(str(s_partials[qname]["partial_N160000_lo_hi"][1]))
        total_up = p_hi + norm_tail_up
        cert_lt1 = bool(total_up < arb(1))
        all_ok = all_ok and cert_lt1
        lt1_checks.append(
            {
                "quantity": qname,
                "partial_N160000_hi": p_hi.str(12),
                "indep_arb_norm_tail_up_N160000": norm_tail_up.str(10),
                "indep_arb_total_upper_bound": total_up.str(12),
                "certified_lt_1": cert_lt1,
            }
        )
        print(
            f"{qname:14s}: partial(160000) <= {p_hi.str(10)}, indep_norm_tail <= {norm_tail_up.str(8)} "
            f"=> S <= {total_up.str(10)} (< 1: {cert_lt1})"
        )

    out = {"all_ok": all_ok, "block_checks": report_rows, "indep_arb_upper_bounds_N160000": lt1_checks}
    (VDIR / "step4_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"\nStep 4 overall all_ok = {all_ok}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
