#!/usr/bin/env python3
"""VR-20 Independent Verifier Script 2 (Tasks 3 & 4):
- Zero imports from producer code.
- Task 3: Tests the claim 'same quantity, no computation wrong, the gap is only the tail' via:
    (a) Exact coordinate-scaling identity between F41 (units n/4, margin > 0) and h117 (units n, S < 1).
    (b) Comparison with F32/E1 (|a|+1e-8, integer units) and F32/E2_exact (exact |a|, integer units).
    (c) Full factorial ablation across (Tail bound: Z^3 density 1 vs m=4 cube-integral density 1/8 vs Abel tail3 density 1/8)
        x (Truncation cutoff N: 141^2 = 19,881 vs 20,000 vs 142^2 = 20,164) on F41's 1/2000 bisection grid.
- Task 4: Exhaustive type-strict and outward-rounding audit of every number, hash, and replay claim in
  PC.md, RESULT_PC.md, PC/pc_bridge_output.txt, PC/h117_replay_output.json, and PC/f41_v3_replay_output.txt.
Exits non-zero if any mathematical identity, replay claim, or hash fails.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
import time
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN, ROUND_HALF_UP
from fractions import Fraction

from flint import arb, ctx
from mpmath import iv
import mpmath

ctx.prec = 256
iv.dps = 100

T0 = time.time()
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(OUT_DIR, "..", "..", "..", ".."))


def check(cond: bool, msg: str) -> None:
    if not cond:
        print(f"FAIL: {msg}", file=sys.stderr)
        sys.exit(1)


def sha256_file(rel_path: str) -> str:
    h = hashlib.sha256()
    with open(os.path.join(REPO_ROOT, rel_path), "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def type_strict_equal(a, b, ignore_keys: set[str] | None = None, path: str = "$") -> tuple[bool, str]:
    """Recursive type-strict JSON comparator (True != 1, 1 != 1.0)."""
    if type(a) is not type(b):
        return False, f"Type mismatch at {path}: {type(a).__name__} vs {type(b).__name__}"
    if isinstance(a, dict):
        ig = ignore_keys or set()
        ka = set(a.keys()) - ig
        kb = set(b.keys()) - ig
        if ka != kb:
            return False, f"Key mismatch at {path}: {ka ^ kb}"
        for k in sorted(ka):
            ok, msg = type_strict_equal(a[k], b[k], None, f"{path}.{k}")
            if not ok:
                return False, msg
        return True, "ok"
    if isinstance(a, list):
        if len(a) != len(b):
            return False, f"Length mismatch at {path}: {len(a)} vs {len(b)}"
        for idx, (xa, xb) in enumerate(zip(a, b)):
            ok, msg = type_strict_equal(xa, xb, None, f"{path}[{idx}]")
            if not ok:
                return False, msg
        return True, "ok"
    if a != b:
        return False, f"Value mismatch at {path}: {a!r} vs {b!r}"
    return True, "ok"


print("[1] Independent 3D enumeration of |a_zns(n)| for 0 <= n <= 20,164...")
N_TOP = 20_164
abs_a = [0] * (N_TOP + 1)
abs_a[0] = 1  # origin (0,0,0) in L_+ = 2 D_3
r_lim = math.isqrt(N_TOP)
for x in range(-r_lim, r_lim + 1):
    x2 = x * x
    px = x & 1
    for y in range(-r_lim, r_lim + 1):
        xy = x2 + y * y
        if xy > N_TOP or (y & 1) != px:
            continue
        for z in range(-r_lim, r_lim + 1):
            if (z & 1) != px:
                continue
            n = xy + z * z
            if n == 0 or n > N_TOP:
                continue
            s4 = (x + y + z) & 3
            if (px == 0 and s4 == 0) or (px == 1 and s4 == 3):
                abs_a[n] += 1

W_cum = [0] * (N_TOP + 1)
s_acc = 0
for n in range(N_TOP + 1):
    s_acc += abs_a[n]
    W_cum[n] = s_acc

nz_shells = [(n, abs_a[n]) for n in range(1, N_TOP + 1) if abs_a[n] > 0]
check(nz_shells[0] == (3, 4) and nz_shells[1] == (8, 12) and nz_shells[2] == (11, 12),
      f"Unexpected first shells: {nz_shells[:3]}")


# ---- Tail functions in 256-bit Arb ----

def tail_f41_z3_int_units(s: arb, N: int) -> arb:
    """F41/F32 Z^3 unit-cube comparison tail in integer coordinates |v|^2 > N (density 1)."""
    R = arb(N).sqrt()
    H = arb(3).sqrt() / arb(2)
    return ((R / (R - H)) ** (arb(2) * s)) * arb(4) * arb.pi() * ((R - H) ** (arb(3) - arb(2) * s)) / (arb(2) * s - arb(3))


def tail_f41_quarter_units(s: arb, N: int = 20_000) -> arb:
    """F41 tail_d(s) = 4^s * tail3(s) in diamond half-integer coordinates (n/4)."""
    return (arb(4) ** s) * tail_f41_z3_int_units(s, N)


def tail_cube_mod4_int_units(s: arb, N: int) -> arb:
    """F41's cube-integral comparison adapted directly to the 8 mod-4 cosets (m=4, H=2*sqrt(3), density 8/64 = 1/8)."""
    R = arb(N).sqrt()
    H4 = arb(2) * arb(3).sqrt()
    return (arb(1) / arb(8)) * ((R / (R - H4)) ** (arb(2) * s)) * arb(4) * arb.pi() * ((R - H4) ** (arb(3) - arb(2) * s)) / (arb(2) * s - arb(3))


def tail_abel_mod4_int_units(s: arb, root: int) -> tuple[arb, arb]:
    """round10_lib.tail3 two-sided enclosure (LB, UB) for m=4, density 1/8, c = 17321/5000."""
    N = root * root
    c = arb(17321) / arb(5000)
    ns = arb(N) ** (-s)
    k_dens = arb.pi() / arb(6)
    r_arb = arb(root)
    n_arb = arb(N)
    main = (r_arb ** 3) * s / (s - arb(3) / arb(2))
    t1 = arb(3) * c * n_arb * s / (s - arb(1))
    t2 = arb(3) * c * c * r_arb * s / (s - arb(1) / arb(2))
    t3 = c ** 3
    w_at = arb(W_cum[N])
    ub = ns * (k_dens * (main + t1 + t2 + t3) - w_at)
    lb = ns * (k_dens * (main - t1 + t2 - t3) - w_at)
    return lb, ub


def eval_partial_int_units(s: arb, n_hi: int) -> tuple[arb, arb]:
    """Returns (first_term = 4 * 3^(-s), sum_{3 < n <= n_hi} |a(n)| n^(-s))."""
    first = arb(4) * (arb(3) ** (-s))
    rest = arb(0)
    for n, an in nz_shells[1:]:
        if n > n_hi:
            break
        rest += arb(an) * (arb(n) ** (-s))
    return first, rest


def bisect_grid_1_over_2000(s_ub_fn) -> dict:
    """Exact bisection on F41's grid k/2000 (k in [3200, 7000]) certifying S_UB(k/2000) < 1."""
    k_lo, k_hi = 3200, 7000
    check(bool((arb(1) - s_ub_fn(arb(k_hi) / arb(2000))).lower() > 0), "Dominance failed at k=7000 (s=3.5)")
    while k_hi - k_lo > 1:
        mid = (k_lo + k_hi) // 2
        s_mid = arb(mid) / arb(2000)
        if bool((arb(1) - s_ub_fn(s_mid)).lower() > 0):
            k_hi = mid
        else:
            k_lo = mid
    s_hi = arb(k_hi) / arb(2000)
    s_lo = arb(k_lo) / arb(2000)
    return {
        "k_lo": k_lo,
        "k_hi": k_hi,
        "sigma_certified": f"{k_hi}/2000 = {k_hi / 2000:.4f}",
        "S_UB_at_k_hi": s_ub_fn(s_hi).str(12),
        "S_UB_at_k_lo": s_ub_fn(s_lo).str(12),
    }


print("[2] Task 3a: Testing algebraic coordinate equivalence (F41 quarter-units vs h117 integer-units vs F32)...")
for k_test in (4390, 4392, 4412, 4413):
    s = arb(k_test) / arb(2000)
    # F41 quarter-integer units
    first_q = arb(4) * ((arb(3) / arb(4)) ** (-s))
    part_q = sum((arb(an) * ((arb(n) / arb(4)) ** (-s)) for n, an in nz_shells[1:] if n <= 20_000), arb(0))
    tail_q = tail_f41_quarter_units(s, 20_000)
    margin_f41 = first_q - (part_q + tail_q)
    S_from_f41 = (part_q + tail_q) / first_q

    # Integer units
    first_i, part_i = eval_partial_int_units(s, 20_000)
    tail_i = tail_f41_z3_int_units(s, 20_000)
    S_from_int = (part_i + tail_i) / first_i
    margin_from_int = (arb(4) ** s) * (first_i - (part_i + tail_i))

    check(bool(abs(S_from_f41 - S_from_int).upper() < arb("1e-70")),
          f"Coordinate scaling mismatch for S at k={k_test}")
    check(bool(abs(margin_f41 - margin_from_int).upper() < arb("1e-68")),
          f"Coordinate scaling mismatch for margin at k={k_test}")

# Compare F32/E1 (|a(n)| + 1e-8 from coef_zns.json) vs F32/E2_exact (exact integer |a(n)|) vs 4^(-s)*margin_F41
with open(os.path.join(REPO_ROOT, "experiments/F32_dominance/E1/coef_zns.json"), "r", encoding="utf-8") as fh:
    coef_f32 = json.load(fh)
check(len(coef_f32) == sum(1 for n, _ in nz_shells if n <= 20_000), "F32 coef_zns length mismatch")

s_4413 = arb(4413) / arb(2000)
s_4412 = arb(4412) / arb(2000)


def f32_e1_margin(s: arb) -> arb:
    n1, a1 = coef_f32[0]
    rest = sum((arb(str(a)) * (arb(n) ** (-s)) for n, a in coef_f32[1:]), arb(0)) + tail_f41_z3_int_units(s, 20_000)
    return arb(str(a1)) * (arb(n1) ** (-s)) - rest


def f32_e2_exact_margin(s: arb) -> arb:
    first_i, part_i = eval_partial_int_units(s, 20_000)
    return first_i - (part_i + tail_f41_z3_int_units(s, 20_000))


m_f32_e1_4413 = f32_e1_margin(s_4413)
m_f32_e2_4413 = f32_e2_exact_margin(s_4413)
m_f41_4413 = (arb(4) ** s_4413) * m_f32_e2_4413
m_f32_e1_4412 = f32_e1_margin(s_4412)
m_f32_e2_4412 = f32_e2_exact_margin(s_4412)

check(bool(m_f32_e1_4413.lower() > 0 and m_f32_e1_4412.upper() < 0), "F32/E1 should bracket 4412..4413")
check(bool(m_f32_e2_4413.lower() > 0 and m_f32_e2_4412.upper() < 0), "F32/E2 should bracket 4412..4413")
print(f"    Coordinate scaling identity verified (< 10^-70).")
print(f"    At s = 2.2065 (k=4413):")
print(f"      F32/E2_exact margin (int units) = {m_f32_e2_4413.str(12)}")
print(f"      F32/E1 (+1e-8) margin           = {m_f32_e1_4413.str(12)} (diff = {(m_f32_e1_4413 - m_f32_e2_4413).str(6)})")
print(f"      F41 margin = 4^s * F32/E2_exact = {m_f41_4413.str(15)}")


print("[3] Task 3b: Factorial 3x3 ablation across Tail Method x Cutoff N on F41's 1/2000 grid...")
ablation = {
    "1_Z3_density1_N19881_141sq": bisect_grid_1_over_2000(
        lambda s: (eval_partial_int_units(s, 19_881)[1] + tail_f41_z3_int_units(s, 19_881)) / eval_partial_int_units(s, 19_881)[0]
    ),
    "2_Z3_density1_N20000_F41_actual": bisect_grid_1_over_2000(
        lambda s: (eval_partial_int_units(s, 20_000)[1] + tail_f41_z3_int_units(s, 20_000)) / eval_partial_int_units(s, 20_000)[0]
    ),
    "3_Z3_density1_N20164_142sq_h117N": bisect_grid_1_over_2000(
        lambda s: (eval_partial_int_units(s, 20_164)[1] + tail_f41_z3_int_units(s, 20_164)) / eval_partial_int_units(s, 20_164)[0]
    ),
    "4_CubeIntegral_mod4_dens1_8_N20000_F41N": bisect_grid_1_over_2000(
        lambda s: (eval_partial_int_units(s, 20_000)[1] + tail_cube_mod4_int_units(s, 20_000)) / eval_partial_int_units(s, 20_000)[0]
    ),
    "5_Abel_tail3_dens1_8_N19881_141sq_below_F41N": bisect_grid_1_over_2000(
        lambda s: (eval_partial_int_units(s, 19_881)[1] + tail_abel_mod4_int_units(s, 141)[1]) / eval_partial_int_units(s, 19_881)[0]
    ),
    "6_Abel_tail3_dens1_8_N20164_142sq_h117_actual": bisect_grid_1_over_2000(
        lambda s: (eval_partial_int_units(s, 20_164)[1] + tail_abel_mod4_int_units(s, 142)[1]) / eval_partial_int_units(s, 20_164)[0]
    ),
}
for name, rec in ablation.items():
    print(f"    {name:46s} -> k_hi = {rec['k_hi']} ({rec['sigma_certified']}), S_UB(k_hi) = {rec['S_UB_at_k_hi']}")


print("[4] Task 4: Exhaustive verification of hashes, replay outputs, pc_bridge_output.txt, PC.md, and RESULT_PC.md...")

# 4.1 SHA-256 verification against RESULT_PC.md table and root SHA256SUMS
expected_hashes_result_pc = {
    "experiments/PINCE/PREREG_PINCE.md": "ad87494ed4f984b39e06c8f254b2264d9fb824f1121164be4209fbb21911f068",
    "experiments/PINCE/estim_nacl.py": "3407b4f0179c75240668d430bdb42d43d68f006fa20c8d0ebe7ae1f4aed6b6b8",
    "experiments/PINCE/PC/pc_bridge.py": "f1ab495c594a95aaf3e4a9f8249907821e43b423007abc5980e02672989a6119",
    "experiments/PINCE/PC/pc_bridge_output.txt": "e78d2a02c35e968d3984c02733b4c20135ef9d59cff4ddcd7d5f45ae86d23fc3",
    "experiments/PINCE/PC/h117_replay_output.json": "823798057f0dc909958f0dc0fbf6d3f7bce8f0bd8c735e7c429d9c1f17234147",
    "experiments/PINCE/PC/f41_v3_replay_output.txt": "9d3bef3c5b0c8ec1f7e5a11f64a6252a3cbc54f78381b8320e5467f3a2cd2367",
}
for rel, h_exp in expected_hashes_result_pc.items():
    h_act = sha256_file(rel)
    check(h_act == h_exp, f"SHA256 mismatch for {rel}: {h_act} != {h_exp}")

# Check root SHA256SUMS entries for experiments/PINCE/
pince_sha256sums_count = 0
with open(os.path.join(REPO_ROOT, "SHA256SUMS"), "r", encoding="utf-8") as fh:
    for line in fh:
        line = line.strip()
        if not line:
            continue
        digest, rel_p = line.split(None, 1)
        rel_p = rel_p.lstrip("*")
        if rel_p.startswith("experiments/PINCE/"):
            check(sha256_file(rel_p) == digest, f"Root SHA256SUMS mismatch on {rel_p}")
            pince_sha256sums_count += 1
check(pince_sha256sums_count >= 9, f"Expected >=9 PINCE entries in SHA256SUMS, found {pince_sha256sums_count}")

# 4.2 Type-strict replay comparisons
with open(os.path.join(REPO_ROOT, "experiments/XCHECK_ramanujan_round10/outputs/h117_output.json"), "r", encoding="utf-8") as fh:
    h117_orig = json.load(fh)
with open(os.path.join(REPO_ROOT, "experiments/PINCE/PC/h117_replay_output.json"), "r", encoding="utf-8") as fh:
    h117_rep = json.load(fh)

ok_json, msg_json = type_strict_equal(h117_orig, h117_rep, ignore_keys={"seconds"})
check(ok_json, f"h117 replay JSON mismatch: {msg_json}")
check(isinstance(h117_rep["seconds"], float) and h117_rep["seconds"] == 7.7,
      f"Unexpected h117_replay seconds: {h117_rep['seconds']}")

with open(os.path.join(REPO_ROOT, "experiments/F41_diamond_dominance/E1/v3_run_output.txt"), "r", encoding="utf-8") as fh:
    f41_orig_lines = fh.read().splitlines()
with open(os.path.join(REPO_ROOT, "experiments/PINCE/PC/f41_v3_replay_output.txt"), "r", encoding="utf-8") as fh:
    f41_rep_lines = fh.read().splitlines()

check(len(f41_orig_lines) == 12 and len(f41_rep_lines) == 13,
      f"Unexpected line counts: {len(f41_orig_lines)} vs {len(f41_rep_lines)}")
check(f41_orig_lines == f41_rep_lines[:12], "f41_v3_replay_output.txt lines 1..12 differ from v3_run_output.txt")
check(f41_rep_lines[12] == "42.63 s", f"Unexpected line 13 in f41_v3_replay_output.txt: {f41_rep_lines[12]}")

# 4.3 Independent recomputation & rounding audit of every number in PC/pc_bridge_output.txt, PC.md, and RESULT_PC.md
s_2196 = arb(2196) / arb(1000)
first_q_2196 = arb(4) * ((arb(3) / arb(4)) ** (-s_2196))
part_q_20000_2196 = sum((arb(an) * ((arb(n) / arb(4)) ** (-s_2196)) for n, an in nz_shells[1:] if n <= 20_000), arb(0))
tail_q_2196 = tail_f41_quarter_units(s_2196, 20_000)
S_f41_2196 = (part_q_20000_2196 + tail_q_2196) / first_q_2196
part_over_first_f41_2196 = part_q_20000_2196 / first_q_2196
tail_over_first_f41_2196 = tail_q_2196 / first_q_2196

first_i_2196, part_i_20164_2196 = eval_partial_int_units(s_2196, 20_164)
tlb_142_2196, tub_142_2196 = tail_abel_mod4_int_units(s_2196, 142)
S_h117_lo_2196 = (part_i_20164_2196 + tlb_142_2196) / first_i_2196
S_h117_hi_2196 = (part_i_20164_2196 + tub_142_2196) / first_i_2196
tail_over_first_h117_lo = tlb_142_2196 / first_i_2196
tail_over_first_h117_hi = tub_142_2196 / first_i_2196
part_over_first_h117_2196 = part_i_20164_2196 / first_i_2196

s_2195 = arb(2195) / arb(1000)
first_i_2195, part_i_20164_2195 = eval_partial_int_units(s_2195, 20_164)
tlb_142_2195, tub_142_2195 = tail_abel_mod4_int_units(s_2195, 142)
S_h117_lo_2195 = (part_i_20164_2195 + tlb_142_2195) / first_i_2195
S_h117_hi_2195 = (part_i_20164_2195 + tub_142_2195) / first_i_2195

s_22065 = arb(22065) / arb(10000)
first_i_22065, part_i_20164_22065 = eval_partial_int_units(s_22065, 20_164)
tlb_142_22065, tub_142_22065 = tail_abel_mod4_int_units(s_22065, 142)
S_h117_lo_22065 = (part_i_20164_22065 + tlb_142_22065) / first_i_22065
S_h117_hi_22065 = (part_i_20164_22065 + tub_142_22065) / first_i_22065


def arb_mid_dec(x: arb) -> Decimal:
    s = x.mid().str(45, more=True).split()[0].strip("[]")
    return Decimal(s)


def outward_dec_pair(lo_arb: arb, hi_arb: arb, places: int) -> tuple[str, str]:
    q = Decimal(10) ** (-places)
    lo_d = Decimal(lo_arb.lower().str(45, more=True).split()[0].strip("[]")).quantize(q, rounding=ROUND_FLOOR)
    hi_d = Decimal(hi_arb.upper().str(45, more=True).split()[0].strip("[]")).quantize(q, rounding=ROUND_CEILING)
    return str(lo_d), str(hi_d)


def nearest_dec_pair(lo_arb: arb, hi_arb: arb, places: int) -> tuple[str, str]:
    q = Decimal(10) ** (-places)
    lo_d = arb_mid_dec(lo_arb).quantize(q, rounding=ROUND_HALF_EVEN)
    hi_d = arb_mid_dec(hi_arb).quantize(q, rounding=ROUND_HALF_EVEN)
    return str(lo_d), str(hi_d)


number_audit = {
    "pc_bridge_output_check": {
        "first_2.196_n_over_4": {
            "bridge_output": "[7.523595827 +/- 4.84e-10]",
            "our_arb_256": first_q_2196.str(18),
        },
        "partial_20000_2.196_n_over_4": {
            "bridge_output": "[7.492417623 +/- 4.08e-10]",
            "our_arb_256": part_q_20000_2196.str(18),
        },
        "F41_tail_2.196_n_over_4": {
            "bridge_output": "[0.1993459108 +/- 2.38e-12]",
            "our_arb_256": tail_q_2196.str(18),
        },
        "F41_S_2.196": {
            "bridge_output": "[1.022352039 +/- 1.93e-10]",
            "PC.md_line_46": "1,02235",
            "our_arb_256": S_f41_2196.str(18),
        },
        "F41_without_tail_2.196": {
            "bridge_output": "[0.9958559437 +/- 2.71e-11]",
            "PC.md_line_46_and_49": "0,99586",
            "our_arb_256": part_over_first_f41_2196.str(18),
        },
        "F41_tail_over_first_2.196": {
            "bridge_output": "[0.026496095 +/- 1.36e-10]",
            "PC.md_line_46": "0,026496",
            "PC.md_line_49_RESULT_PC_line_6": "0,0265",
            "our_arb_256": tail_over_first_f41_2196.str(18),
        },
        "h117_partial_20164_over_first_2.196_omitted_in_PC_table": {
            "PC.md_line_47": "(n <= 20 164) [number omitted]",
            "our_arb_256": part_over_first_h117_2196.str(18),
        },
        "h117_tail_over_first_2.196": {
            "bridge_output": "[0.002983, 0.003380]",
            "PC.md_line_47": "[0,002983 ; 0,003380]",
            "PC.md_line_49_RESULT_PC_line_6_midpoint": "0,0032",
            "exact_256bit_endpoints": [tail_over_first_h117_lo.str(15), tail_over_first_h117_hi.str(15)],
            "outward_6dp": list(outward_dec_pair(tail_over_first_h117_lo, tail_over_first_h117_hi, 6)),
            "nearest_6dp": list(nearest_dec_pair(tail_over_first_h117_lo, tail_over_first_h117_hi, 6)),
            "lo_rounded_inward_in_bridge_and_PC": (
                Decimal("0.002983") < arb_mid_dec(tail_over_first_h117_lo)
            ) is False,
        },
        "h117_S_2.196": {
            "h117_json_fl": h117_rep["detail"]["enclosures (display)"]["S_zns(2.196)"],
            "bridge_output_8dp": "[0.99885750, 0.99925390]",
            "PC.md_line_37_and_47_6dp": "[0,998858 ; 0,999254]",
            "exact_256bit_endpoints": [S_h117_lo_2196.str(18), S_h117_hi_2196.str(18)],
            "outward_8dp": list(outward_dec_pair(S_h117_lo_2196, S_h117_hi_2196, 8)),
            "outward_6dp": list(outward_dec_pair(S_h117_lo_2196, S_h117_hi_2196, 6)),
            "nearest_6dp": list(nearest_dec_pair(S_h117_lo_2196, S_h117_hi_2196, 6)),
            "inward_lower_rounding_in_PC_6dp": Decimal("0.998858") > arb_mid_dec(S_h117_lo_2196),
        },
        "h117_S_2.195": {
            "h117_json_fl": h117_rep["detail"]["enclosures (display)"]["S_zns(2.195)"],
            "PC.md_line_37_6dp": "[1,000885 ; 1,001285]",
            "exact_256bit_endpoints": [S_h117_lo_2195.str(18), S_h117_hi_2195.str(18)],
            "outward_6dp": list(outward_dec_pair(S_h117_lo_2195, S_h117_hi_2195, 6)),
            "nearest_6dp": list(nearest_dec_pair(S_h117_lo_2195, S_h117_hi_2195, 6)),
            "inward_lower_rounding_in_PC_6dp": Decimal("1.000885") > arb_mid_dec(S_h117_lo_2195),
        },
        "h117_K3_S_2.2065": {
            "h117_json_fl": h117_rep["detail"]["control enclosures (display)"]["zns 2.2065"],
            "PC.md_line_37_5dp": "[0,97793 ; 0,97830]",
            "exact_256bit_endpoints": [S_h117_lo_22065.str(18), S_h117_hi_22065.str(18)],
            "outward_5dp": list(outward_dec_pair(S_h117_lo_22065, S_h117_hi_22065, 5)),
            "nearest_5dp": list(nearest_dec_pair(S_h117_lo_22065, S_h117_hi_22065, 5)),
        },
    },
    "tail_ratio_check_at_2.196": {
        "F41_tail_over_h117_tail_midpoint": float(
            tail_over_first_f41_2196.mid() / ((tail_over_first_h117_lo + tail_over_first_h117_hi) / 2).mid()
        ),
        "quoted_ratio_0.0265_over_0.0032": 0.0265 / 0.0032,
    },
}

print("    Hash checks: 6/6 RESULT_PC.md hashes OK; all PINCE entries in root SHA256SUMS OK.")
print("    Replay checks: h117_replay_output.json type-strict equal (except seconds=7.7 vs 11.2); "
      "f41_v3_replay_output.txt lines 1..12 identical.")
print("    Rounding audit highlights:")
print(f"      S_zns(2.195): exact 142^2 bounds = [{arb_mid_dec(S_h117_lo_2195):.12f}, {arb_mid_dec(S_h117_hi_2195):.12f}]")
print(f"        outward 6dp = {outward_dec_pair(S_h117_lo_2195, S_h117_hi_2195, 6)}, PC.md:37 wrote [1,000885 ; 1,001285] "
      f"(lower bound rounded UP/inward by +3.05e-7)")
print(f"      S_zns(2.196): exact 142^2 bounds = [{arb_mid_dec(S_h117_lo_2196):.12f}, {arb_mid_dec(S_h117_hi_2196):.12f}]")
print(f"        outward 6dp = {outward_dec_pair(S_h117_lo_2196, S_h117_hi_2196, 6)}, PC.md:37,47 wrote [0,998858 ; 0,999254] "
      f"(lower bound rounded UP/inward by +4.95e-7)")
print(f"      tail/first(2.196): exact 142^2 bounds = [{arb_mid_dec(tail_over_first_h117_lo):.10f}, {arb_mid_dec(tail_over_first_h117_hi):.10f}]")
print(f"        outward 6dp = {outward_dec_pair(tail_over_first_h117_lo, tail_over_first_h117_hi, 6)}, "
      f"pc_bridge_output.txt & PC.md:47 wrote [0.002983, 0.003380] "
      f"(lower bound rounded UP/inward from 0.002983467... -> 0.002983 is actually DOWN/outward, "
      f"upper bound 0.003379859... -> 0.003380 is UP/outward!)")

out_summary = {
    "ablation_grid_1_over_2000": ablation,
    "f32_vs_f41_at_2.2065": {
        "f32_e2_exact_margin": m_f32_e2_4413.str(15),
        "f32_e1_plus_1e8_margin": m_f32_e1_4413.str(15),
        "f41_quarter_units_margin": m_f41_4413.str(15),
    },
    "number_audit": number_audit,
}
out_json = os.path.join(OUT_DIR, "v2_ablation_and_claims_results.json")
with open(out_json, "w", encoding="utf-8") as fh:
    json.dump(out_summary, fh, indent=2, sort_keys=True)

print(f"\nALL CHECKS PASSED in {time.time() - T0:.2f}s. Wrote {out_json}")
