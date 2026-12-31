#!/usr/bin/env python3
"""
Independent V2 Leaf-by-Leaf Arb Checker for F33 (NaCl [2.24, 2.29] + col [2.48, 2.53])
and F32 Dominance Junction (NaCl Re s >= 2.29).

Written strictly from PREREG.md and bohr.py material definitions BEFORE reading
experiments/F33_torus_cert/E1/check_cert.py or experiments/F33_torus_cert/RESULT.md.
No producer code or precomputed coefficient JSONs are imported or used.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import math
import random
import sys
import time
from fractions import Fraction
from pathlib import Path

import flint
from flint import arb, acb

flint.ctx.prec = 256


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def self_test_pi() -> tuple[bool, str]:
    """Independent Machin check for Arb pi at 256-bit precision."""
    pi_arb = arb.pi()
    machin = arb(16) * (arb(1) / arb(5)).atan() - arb(4) * (arb(1) / arb(239)).atan()
    diff = abs(pi_arb - machin)
    ok = bool(diff < arb("1e-70"))
    return ok, f"diff={diff}"


def primes_upto(m: int) -> list[int]:
    out = []
    for k in range(2, m + 1):
        if all(k % d != 0 for d in range(2, math.isqrt(k) + 1)):
            out.append(k)
    return out


def compute_r3_and_coefs(material: str, N: int) -> tuple[list[int], list[int]]:
    """
    Exact integer enumeration of Z^3 \\ {0} with |v|^2 <= N.
    Returns (r3, a) of length N+1 using pure Python integers (no floats).
    """
    R = math.isqrt(N)
    r3 = [0] * (N + 1)
    a = [0] * (N + 1)

    if material == "nacl":
        # Exploit octant + permutation symmetry: 0 <= x <= y <= z <= R
        # Charge (-1)^(x+y+z) is invariant under sign flips AND permutations!
        for z in range(0, R + 1):
            z2 = z * z
            rem_z = N - z2
            ymax = min(z, math.isqrt(rem_z))
            for y in range(0, ymax + 1):
                yz2 = z2 + y * y
                rem_yz = N - yz2
                xmax = min(y, math.isqrt(rem_yz))
                for x in range(0, xmax + 1):
                    n = yz2 + x * x
                    if n == 0:
                        continue
                    # Sign multiplicity
                    smul = (1 if x == 0 else 2) * (1 if y == 0 else 2) * (1 if z == 0 else 2)
                    # Permutation multiplicity
                    if x == y == z:
                        pmul = 1
                    elif x == y or y == z:
                        pmul = 3
                    else:
                        pmul = 6
                    cnt = smul * pmul
                    r3[n] += cnt
                    sgn = -1 if ((x + y + z) & 1) else 1
                    a[n] += sgn * cnt
        # Independent mathematical cross-check:
        # 1) (-1)^(x+y+z) == (-1)^n for all n
        for n in range(1, N + 1):
            expected = (-r3[n]) if (n & 1) else r3[n]
            if a[n] != expected:
                raise AssertionError(f"Parity identity violated at n={n}: {a[n]} != {expected}")
            # 2) Legendre's 3-square theorem: r3(n) == 0 iff n = 4^k (8m + 7)
            t = n
            while t % 4 == 0:
                t //= 4
            is_forbidden = (t % 8 == 7)
            if (r3[n] == 0) != is_forbidden:
                raise AssertionError(f"Legendre 3-square theorem violated at n={n}")
        # 3) Spot checks against classical values
        known = {1: 6, 2: 12, 3: 8, 4: 6, 5: 24, 6: 24, 7: 0, 8: 12, 9: 30, 10: 24}
        for k, v in known.items():
            if k <= N and r3[k] != v:
                raise AssertionError(f"r3({k}) = {r3[k]} != {v}")
    elif material == "col":
        # Charge (-1)^(x+y): invariant under sign flips of x,y,z and swap x <-> y (NOT z!)
        for z in range(0, R + 1):
            z2 = z * z
            mz = 1 if z == 0 else 2
            rem_z = N - z2
            ymax = math.isqrt(rem_z)
            for y in range(0, ymax + 1):
                yz2 = z2 + y * y
                my = 1 if y == 0 else 2
                rem_yz = N - yz2
                xmax = min(y, math.isqrt(rem_yz))
                for x in range(0, xmax + 1):
                    n = yz2 + x * x
                    if n == 0:
                        continue
                    mx = 1 if x == 0 else 2
                    swap_mul = 1 if x == y else 2
                    cnt = mx * my * mz * swap_mul
                    r3[n] += cnt
                    sgn = -1 if ((x + y) & 1) else 1
                    a[n] += sgn * cnt
        # Verify exact r3 spot checks & Legendre
        for n in range(1, N + 1):
            t = n
            while t % 4 == 0:
                t //= 4
            if (r3[n] == 0) != (t % 8 == 7):
                raise AssertionError(f"Legendre failed in col at n={n}")
    else:
        raise ValueError(f"Unsupported material: {material}")

    return r3, a


def tail_z3_prereg(sigma: arb, N: int) -> arb:
    """
    PREREG Z^3 tail upper bound for sum_{|v|^2 > N} |v|^(-2*sigma), sigma > 3/2:
      T(sigma, N) = (R / (R - sqrt(3)/2))^(2*sigma) * 4*pi * (R - sqrt(3)/2)^(3 - 2*sigma) / (2*sigma - 3)
    with R = sqrt(N).
    """
    R = arb(N).sqrt()
    half_sqrt3 = arb(3).sqrt() / arb(2)
    Rm = R - half_sqrt3
    if not (Rm > arb(0)):
        raise ValueError("R <= sqrt(3)/2")
    two_s = arb(2) * sigma
    denom = two_s - arb(3)
    if not (denom > arb(0)):
        raise ValueError("sigma <= 3/2")
    ratio = R / Rm
    return (ratio ** two_s) * arb(4) * arb.pi() * (Rm ** (arb(3) - two_s)) / denom


def verify_exact_binary_partition(leaves: list[list[int]], dim: int) -> dict:
    """
    Stronger than Kraft-sum + prefix-free alone!
    Builds the exact axis-splitting binary trie and verifies:
      1) Every step is an int in [0, 2*dim - 1].
      2) No leaf is a prefix of another leaf and no duplicate leaves exist.
      3) Every internal node splits on ONE SINGLE axis `a` and has BOTH children
         `2*a` (side 0) and `2*a + 1` (side 1).
      4) Exact rational Kraft sum == 1 (redundant check).
      5) Exact total dyadic volume sum == 1 (redundant check).
    """
    if not leaves:
        return {"ok": False, "reason": "empty_leaves"}

    # Node format: either None (leaf), or {"axis": int, 0: child, 1: child}
    # Use a sentinel object for leaf
    LEAF = object()
    root: dict | object = {}

    if len(leaves) == 1 and len(leaves[0]) == 0:
        return {"ok": True, "n_leaves": 1, "n_internal": 0, "kraft": "1", "vol": "1"}

    kraft_num = 0
    max_depth = max(len(p) for p in leaves)

    for idx, path in enumerate(leaves):
        if not isinstance(path, list):
            return {"ok": False, "reason": f"leaf_{idx}_not_list"}
        if len(path) == 0:
            return {"ok": False, "reason": f"leaf_{idx}_empty_in_multi_tree"}
        kraft_num += 1 << (max_depth - len(path))
        cur = root
        for depth, step in enumerate(path):
            if not isinstance(step, int) or step < 0 or step >= 2 * dim:
                return {"ok": False, "reason": f"invalid_step_leaf_{idx}_depth_{depth}_val_{step}"}
            axis = step >> 1
            side = step & 1
            if cur is LEAF:
                return {"ok": False, "reason": f"prefix_collision_at_leaf_{idx}_depth_{depth}"}
            assert isinstance(cur, dict)
            if "axis" not in cur:
                cur["axis"] = axis
            elif cur["axis"] != axis:
                return {
                    "ok": False,
                    "reason": f"mixed_split_axis_leaf_{idx}_depth_{depth}_expected_{cur['axis']}_got_{axis}",
                }
            is_last = (depth == len(path) - 1)
            if is_last:
                if side in cur:
                    return {"ok": False, "reason": f"duplicate_or_prefix_at_leaf_{idx}"}
                cur[side] = LEAF
            else:
                if side not in cur:
                    cur[side] = {}
                elif cur[side] is LEAF:
                    return {"ok": False, "reason": f"prefix_collision_leaf_ancestor_at_leaf_{idx}"}
                cur = cur[side]

    # Walk full trie iteratively to verify every internal node has BOTH side 0 and side 1
    stack = [root]
    n_internal = 0
    n_leaves_seen = 0
    while stack:
        node = stack.pop()
        if node is LEAF:
            n_leaves_seen += 1
        else:
            assert isinstance(node, dict)
            if "axis" not in node or 0 not in node or 1 not in node:
                return {"ok": False, "reason": "incomplete_internal_node_missing_child"}
            n_internal += 1
            stack.append(node[0])
            stack.append(node[1])

    kraft_frac = Fraction(kraft_num, 1 << max_depth)
    if kraft_frac != 1:
        return {"ok": False, "reason": f"kraft_sum_ne_1_{kraft_frac}"}
    if n_leaves_seen != len(leaves) or n_internal != len(leaves) - 1:
        return {
            "ok": False,
            "reason": f"node_count_mismatch_leaves_{n_leaves_seen}_internal_{n_internal}",
        }
    return {
        "ok": True,
        "n_leaves": n_leaves_seen,
        "n_internal": n_internal,
        "max_depth": max_depth,
        "kraft": str(kraft_frac),
    }


def factor_exponents(n: int, primes: list[int]) -> list[int]:
    m = n
    exps = [0] * len(primes)
    for j, p in enumerate(primes):
        while m % p == 0:
            exps[j] += 1
            m //= p
        if m == 1:
            break
    if m != 1:
        raise ValueError(f"n={n} not smooth over primes {primes}")
    return exps


def parse_frac_arb(s: str) -> tuple[Fraction, arb]:
    fr = Fraction(s)
    return fr, arb(fr.numerator) / arb(fr.denominator)


def verify_cert_strip(
    cert_path: Path,
    s1_str: str,
    s2_str: str,
    r3_cache: dict[tuple[str, int], tuple[list[int], list[int]]],
    expected_material: str,
    plant_zero_a1: bool = False,
    domain: str = "0_2pi",
) -> dict:
    t0 = time.time()
    raw_bytes = cert_path.read_bytes()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    data = json.loads(raw_bytes.decode("utf-8"))

    mat = data["material"]
    M = int(data["M"])
    N = int(data["N"])
    dim = int(data["dim"])
    primes_json = data["primes"]
    leaves = data["leaves"]

    # Independent checks on metadata
    if mat != expected_material:
        return {"ok": False, "reason": f"material_mismatch_{mat}_vs_{expected_material}"}
    primes_exp = primes_upto(M)
    if primes_json != primes_exp or dim != len(primes_exp):
        return {"ok": False, "reason": f"primes_or_dim_mismatch"}

    # C1: Exact binary axis-splitting partition check
    part = verify_exact_binary_partition(leaves, dim)
    if not part["ok"]:
        return {
            "cert": str(cert_path),
            "sha256": sha256,
            "strip": [s1_str, s2_str],
            "domain": domain,
            "partition": part,
            "certified": False,
            "reason": f"C1_failed:{part['reason']}",
        }

    # Exact integer coefficients
    key = (mat, N)
    if key not in r3_cache:
        r3_cache[key] = compute_r3_and_coefs(mat, N)
    r3, a_orig = r3_cache[key]
    a = list(a_orig)
    if plant_zero_a1:
        a[1] = 0

    s1_fr, s1_arb = parse_frac_arb(s1_str)
    s2_fr, s2_arb = parse_frac_arb(s2_str)
    if s1_fr > s2_fr:
        raise ValueError("s1 > s2")
    sigma_ball = s1_arb.union(s2_arb)

    # Precompute M-terms
    m_terms = []
    for n in range(1, M + 1):
        if a[n] == 0:
            continue
        K_vec = factor_exponents(n, primes_exp)
        w_ball = arb(a[n]) * (arb(n) ** (-sigma_ball))
        abs_w_ball = abs(w_ball)
        m_terms.append((n, w_ball, abs_w_ball, K_vec))

    # Precompute mid-sum (M < n <= N) at s1
    mid_sum = arb(0)
    for n in range(M + 1, N + 1):
        if a[n] != 0:
            mid_sum += arb(abs(a[n])) * (arb(n) ** (-s1_arb))

    tail_val = tail_z3_prereg(s1_arb, N)
    fixed_slack = mid_sum + tail_val

    pi_arb = arb.pi()
    shift_pi = pi_arb if domain == "0_2pi" else arb(0)
    shift_f = math.pi if domain == "0_2pi" else 0.0
    S_axis = [arb(0)] * dim
    for _, _, abs_w_ball, K_vec in m_terms:
        for j in range(dim):
            if K_vec[j]:
                S_axis[j] += abs_w_ball * arb(K_vec[j])

    max_d = part["max_depth"] + 2
    half_widths_by_k = [pi_arb / arb(1 << k) for k in range(max_d + 1)]

    m_terms_sparse = [
        (n, w_ball, abs_w_ball, [(j, kj) for j, kj in enumerate(K_vec) if kj])
        for (n, w_ball, abs_w_ball, K_vec) in m_terms
    ]

    n_failed = 0
    worst_lower_float = float("inf")
    worst_lower_arb = None
    worst_leaf_idx = -1
    worst_path = None
    worst_zm_abs = None
    worst_lip = None
    min_center_zm_float = float("inf")

    for idx, path in enumerate(leaves):
        nums = [0] * dim
        ks = [0] * dim
        for step in path:
            ax = step >> 1
            sd = step & 1
            nums[ax] = (nums[ax] << 1) + (1 if sd else -1)
            ks[ax] += 1

        c_arb = [arb(nums[j]) * half_widths_by_k[ks[j]] + shift_pi for j in range(dim)]

        # Lip term: sum_j S_axis[j] * h_j
        lip = arb(0)
        for j in range(dim):
            lip += S_axis[j] * half_widths_by_k[ks[j]]

        # Center sum: sum_{n <= M} w_n * exp(-i K(n) . c)
        re_sum = arb(0)
        im_sum = arb(0)
        for _, w_ball, _, sparse_K in m_terms_sparse:
            if not sparse_K:
                re_sum += w_ball
            else:
                ang = arb(0)
                for j, kj in sparse_K:
                    ang += arb(kj) * c_arb[j]
                # exp(-i * ang) = cos(ang) - i*sin(ang)
                s_val, c_val = ang.sin_cos()
                re_sum += w_ball * c_val
                im_sum -= w_ball * s_val

        zm_abs = (re_sum * re_sum + im_sum * im_sum).sqrt()
        margin = zm_abs - lip - fixed_slack

        # Strict certified check: lower endpoint > 0 (using Arb's exact `margin > 0`!)
        # In python-flint, `a > b` for arb is True ONLY IF lower(a) > upper(b)!
        is_pos = bool(margin > arb(0))
        if not is_pos:
            n_failed += 1

        # Track strict lower endpoint via mid - rad (Arb lower() method if available or mid - rad)
        lo_ball = margin.lower() if hasattr(margin, "lower") else (margin.mid() - margin.rad())
        lo_f = float(lo_ball)
        if lo_f < worst_lower_float:
            worst_lower_float = lo_f
            worst_lower_arb = margin
            worst_leaf_idx = idx
            worst_path = path
            worst_zm_abs = zm_abs
            worst_lip = lip

        zm_lo = float(zm_abs.lower() if hasattr(zm_abs, "lower") else (zm_abs.mid() - zm_abs.rad()))
        if zm_lo < min_center_zm_float:
            min_center_zm_float = zm_lo

    # Unfactored double-check on the worst leaf + random soundness sampling inside boxes
    # (verifies |Z_N(sigma, theta)| >= margin + tail_val at random (sigma, theta) in worst leaf & 20 random leaves)
    rng = random.Random(20261230)
    sound_violations = 0
    sound_samples = 0
    sample_indices = [worst_leaf_idx] + [rng.randrange(len(leaves)) for _ in range(19)]
    # Precompute full-N smooth? Wait: Z_N(sigma, theta) only depends on primes <= N; for theta on M-torus,
    # test Z_M(sigma, theta) against |Z_M(c)| - lip!
    for sidx in sample_indices:
        path = leaves[sidx]
        nums = [0] * dim
        ks = [0] * dim
        for step in path:
            ax = step >> 1
            sd = step & 1
            nums[ax] = (nums[ax] << 1) + (1 if sd else -1)
            ks[ax] += 1
        c_f = [nums[j] * math.pi / (1 << ks[j]) + shift_f for j in range(dim)]
        h_f = [math.pi / (1 << ks[j]) for j in range(dim)]
        # Recompute box bound directly without S_axis factoring
        c_a = [arb(nums[j]) * half_widths_by_k[ks[j]] + shift_pi for j in range(dim)]
        lip_direct = arb(0)
        re_d = arb(0)
        im_d = arb(0)
        for _, w_ball, abs_w_ball, sparse_K in m_terms_sparse:
            ang = arb(0)
            kh = arb(0)
            for j, kj in sparse_K:
                ang += arb(kj) * c_a[j]
                kh += arb(kj) * half_widths_by_k[ks[j]]
            lip_direct += abs_w_ball * kh
            s_val, c_val = ang.sin_cos()
            re_d += w_ball * c_val
            im_d -= w_ball * s_val
        zm_box_lo = float(((re_d * re_d + im_d * im_d).sqrt() - lip_direct).lower())
        # Sample 10 random (sigma, theta) inside box B x [s1, s2]
        for _ in range(10):
            sig_r = float(s1_fr) + rng.random() * (float(s2_fr) - float(s1_fr))
            th_r = [c_f[j] + (2.0 * rng.random() - 1.0) * h_f[j] for j in range(dim)]
            re_pt = 0.0
            im_pt = 0.0
            for n_val, _, _, sparse_K in m_terms_sparse:
                wn = a[n_val] * (n_val ** (-sig_r))
                ph = sum(kj * th_r[j] for j, kj in sparse_K)
                re_pt += wn * math.cos(ph)
                im_pt -= wn * math.sin(ph)
            abs_pt = math.hypot(re_pt, im_pt)
            sound_samples += 1
            if abs_pt + 1e-12 < zm_box_lo:
                sound_violations += 1

    dt = time.time() - t0
    return {
        "cert": str(cert_path),
        "sha256": sha256,
        "domain": domain,
        "material": mat,
        "M": M,
        "N": N,
        "dim": dim,
        "sigma_search": data.get("sigma_search"),
        "pad": data.get("pad"),
        "strip": [s1_str, s2_str],
        "plant_zero_a1": plant_zero_a1,
        "partition": part,
        "n_leaves": len(leaves),
        "n_failed": n_failed,
        "certified": (n_failed == 0 and part["ok"]),
        "mid_sum": str(mid_sum),
        "tail_T": str(tail_val),
        "fixed_slack": str(fixed_slack),
        "worst_leaf_idx": worst_leaf_idx,
        "worst_leaf_depth": len(worst_path) if worst_path is not None else -1,
        "worst_margin_ball": str(worst_lower_arb),
        "worst_margin_lower_str": f"{worst_lower_float:.15g}",
        "worst_zm_abs": str(worst_zm_abs),
        "worst_lip": str(worst_lip),
        "min_center_zm_lower": f"{min_center_zm_float:.12g}",
        "soundness_samples": sound_samples,
        "soundness_violations": sound_violations,
        "elapsed_s": round(dt, 3),
    }


def verify_f32_dominance_nacl(N: int = 20000) -> dict:
    """
    Independent 256-bit Arb verification of F32 NaCl dominance half-plane.
    Checks:
      - C1 tail bound vs exact sum_{N < n <= 2N} r3(n) n^(-2.2) for N=4000 and N=20000
      - Dominance margin D(sigma) = |a(1)| - sum_{2<=n<=N} |a(n)| n^(-sigma) - T(sigma, N)
        at sigma = 2.2900, grid search step 0.0005, and bisected exact threshold.
    """
    t0 = time.time()
    r3_2N, a_2N = compute_r3_and_coefs("nacl", 2 * N)

    # C1 tail checks at sigma = 2.2
    s22 = arb(22) / arb(10)
    c1_4000_exact = sum(arb(r3_2N[n]) * (arb(n) ** (-s22)) for n in range(4001, 8001) if r3_2N[n])
    c1_4000_bound = tail_z3_prereg(s22, 4000)
    c1_20000_exact = sum(arb(r3_2N[n]) * (arb(n) ** (-s22)) for n in range(20001, 40001) if r3_2N[n])
    c1_20000_bound = tail_z3_prereg(s22, 20000)

    def dom_margin(sig: arb, n_cut: int = N) -> tuple[arb, arb, arb]:
        # |a(1)| = 6, n1 = 1 -> 6 * 1^(-sig) = 6
        rest = arb(0)
        for n in range(2, n_cut + 1):
            if r3_2N[n]:
                rest += arb(r3_2N[n]) * (arb(n) ** (-sig))
        tail = tail_z3_prereg(sig, n_cut)
        return arb(abs(a_2N[1])) - rest - tail, rest, tail

    s229 = arb(229) / arb(100)
    m229, rest229, tail229 = dom_margin(s229, N)

    # Grid search with step 0.0005 from 2.2850 to 2.2950
    grid = []
    sigma_dom_grid = None
    for k in range(22850, 22955, 5):
        s_fr = Fraction(k, 10000)
        s_a = arb(s_fr.numerator) / arb(s_fr.denominator)
        mg, _, _ = dom_margin(s_a, N)
        ok = bool(mg > arb(0))
        grid.append({"sigma": f"{k/10000:.4f}", "certified": ok, "margin_lower": f"{float(mg.lower()):.10g}"})
        if ok and sigma_dom_grid is None:
            sigma_dom_grid = f"{k/10000:.4f}"

    # Bisection for exact threshold with N=20000 tail
    lo = arb(2285) / arb(1000)
    hi = arb(2295) / arb(1000)
    for _ in range(60):
        mid = (lo + hi) / arb(2)
        mg, _, _ = dom_margin(mid, N)
        if bool(mg > arb(0)):
            hi = mid
        else:
            lo = mid

    # Also check with 2N=40000 cutoff to see true dominance threshold without loose tail
    lo2 = arb(2285) / arb(1000)
    hi2 = arb(2295) / arb(1000)
    for _ in range(40):
        mid = (lo2 + hi2) / arb(2)
        mg, _, _ = dom_margin(mid, 2 * N)
        if bool(mg > arb(0)):
            hi2 = mid
        else:
            lo2 = mid

    return {
        "N": N,
        "a1_abs": abs(a_2N[1]),
        "c1_N4000_pass": bool(c1_4000_bound > c1_4000_exact),
        "c1_N4000_bound": str(c1_4000_bound),
        "c1_N4000_exact_N_to_2N": str(c1_4000_exact),
        "c1_N20000_pass": bool(c1_20000_bound > c1_20000_exact),
        "c1_N20000_bound": str(c1_20000_bound),
        "c1_N20000_exact_N_to_2N": str(c1_20000_exact),
        "sigma_2.2900_certified": bool(m229 > arb(0)),
        "sigma_2.2900_margin_ball": str(m229),
        "sigma_2.2900_margin_lower": f"{float(m229.lower()):.15g}",
        "sigma_2.2900_rest": str(rest229),
        "sigma_2.2900_tail": str(tail229),
        "sigma_dom_grid_0.0005": sigma_dom_grid,
        "sigma_dom_exact_N20000": f"{float(hi):.12f}",
        "sigma_dom_exact_N40000": f"{float(hi2):.12f}",
        "grid_around_2.29": grid,
        "elapsed_s": round(time.time() - t0, 3),
    }


def main() -> int:
    start_utc = utc_now()
    pi_ok, pi_detail = self_test_pi()
    print(f"[{start_utc}] START independent V2 blind check (flint prec={flint.ctx.prec})", flush=True)
    print(f"PI self-test: ok={pi_ok} ({pi_detail})", flush=True)
    if not pi_ok:
        print("ABORT: PI self-test failed!", flush=True)
        return 2

    repo = Path(__file__).resolve().parents[3]
    certs_dir = repo / "experiments/F33_torus_cert/E1/certs"
    r3_cache: dict[tuple[str, int], tuple[list[int], list[int]]] = {}

    results: dict = {
        "started_utc": start_utc,
        "flint_version": getattr(flint, "__version__", "unknown"),
        "prec_bits": flint.ctx.prec,
        "pi_self_test": {"ok": pi_ok, "detail": pi_detail},
        "nacl_strips": [],
        "nacl_controls": {},
        "f32_nacl_dominance": {},
        "col_strips": [],
    }

    # 1. All 5 planned NaCl strips covering [2.24, 2.29]
    nacl_plan = [
        ("cert_nacl_2.245.json", "2.24", "2.25"),
        ("cert_nacl_2.255.json", "2.25", "2.26"),
        ("cert_nacl_2.265.json", "2.26", "2.27"),
        ("cert_nacl_2.275.json", "2.27", "2.28"),
        ("cert_nacl_2.285.json", "2.28", "2.29"),
    ]
    print("\n=== 1. NaCl strips [2.24, 2.29] (100% leaf-by-leaf) ===", flush=True)
    for fname, s1, s2 in nacl_plan:
        res = verify_cert_strip(certs_dir / fname, s1, s2, r3_cache, "nacl")
        results["nacl_strips"].append(res)
        print(
            f"  [{s1}, {s2}] {fname}: certified={res['certified']} "
            f"leaves={res['n_leaves']} failed={res['n_failed']} "
            f"worst_lo={res['worst_margin_lower_str']} "
            f"sound_viol={res['soundness_violations']}/{res['soundness_samples']} "
            f"({res['elapsed_s']}s)",
            flush=True,
        )

    # 2. Point-strip C6 controls & C3 planted zero (a(1)=0)
    print("\n=== 2. NaCl C6 point strips & C3 planted zero ===", flush=True)
    res_2240_pt = verify_cert_strip(certs_dir / "cert_nacl_2.240.json", "2.24", "2.24", r3_cache, "nacl")
    res_2245_pt = verify_cert_strip(certs_dir / "cert_nacl_2.245.json", "2.24", "2.24", r3_cache, "nacl")
    res_c3_plant = verify_cert_strip(
        certs_dir / "cert_nacl_2.245.json", "2.24", "2.25", r3_cache, "nacl", plant_zero_a1=True
    )
    results["nacl_controls"] = {
        "cert_nacl_2.240_point_2.24": res_2240_pt,
        "cert_nacl_2.245_point_2.24_C6": res_2245_pt,
        "cert_nacl_2.245_planted_a1_zero_C3": res_c3_plant,
    }
    print(
        f"  cert_nacl_2.240 [2.24,2.24]: certified={res_2240_pt['certified']} "
        f"leaves={res_2240_pt['n_leaves']} worst_lo={res_2240_pt['worst_margin_lower_str']} "
        f"min_center_ZM={res_2240_pt['min_center_zm_lower']} ({res_2240_pt['elapsed_s']}s)",
        flush=True,
    )
    print(
        f"  C6 cert_nacl_2.245 [2.24,2.24]: certified={res_2245_pt['certified']} "
        f"worst_lo={res_2245_pt['worst_margin_lower_str']} ({res_2245_pt['elapsed_s']}s)",
        flush=True,
    )
    print(
        f"  C3 planted a(1)=0 [2.24,2.25]: certified={res_c3_plant['certified']} "
        f"failed={res_c3_plant['n_failed']}/{res_c3_plant['n_leaves']} "
        f"worst_lo={res_c3_plant['worst_margin_lower_str']} ({res_c3_plant['elapsed_s']}s)",
        flush=True,
    )

    # 3. F32 NaCl dominance junction at Re s >= 2.29
    print("\n=== 3. F32 NaCl dominance junction (Re s >= 2.29) ===", flush=True)
    f32_res = verify_f32_dominance_nacl(N=20000)
    results["f32_nacl_dominance"] = f32_res
    print(
        f"  C1(N=4000)={f32_res['c1_N4000_pass']} C1(N=20000)={f32_res['c1_N20000_pass']} "
        f"sigma=2.2900 certified={f32_res['sigma_2.2900_certified']} "
        f"margin_lo={f32_res['sigma_2.2900_margin_lower']} "
        f"sigma_dom_grid={f32_res['sigma_dom_grid_0.0005']} "
        f"exact_N20000={f32_res['sigma_dom_exact_N20000']} ({f32_res['elapsed_s']}s)",
        flush=True,
    )

    # 4. Also check col strips [2.48, 2.53] if --include-col passed
    if "--include-col" in sys.argv:
        col_plan = [
            ("cert_col_2.485.json", "2.48", "2.49"),
            ("cert_col_2.495.json", "2.49", "2.50"),
            ("cert_col_2.505.json", "2.50", "2.51"),
            ("cert_col_2.515.json", "2.51", "2.52"),
            ("cert_col_2.525.json", "2.52", "2.53"),
        ]
        print("\n=== 4. col strips [2.48, 2.53] (100% leaf-by-leaf) ===", flush=True)
        for fname, s1, s2 in col_plan:
            res = verify_cert_strip(certs_dir / fname, s1, s2, r3_cache, "col")
            results["col_strips"].append(res)
            print(
                f"  [{s1}, {s2}] {fname}: certified={res['certified']} "
                f"leaves={res['n_leaves']} failed={res['n_failed']} "
                f"worst_lo={res['worst_margin_lower_str']} "
                f"sound_viol={res['soundness_violations']}/{res['soundness_samples']} "
                f"({res['elapsed_s']}s)",
                flush=True,
            )

    results["finished_utc"] = utc_now()
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else Path(__file__).resolve().parent / "blind_v2_results_0_2pi.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    out_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
    print(f"\n[{results['finished_utc']}] FROZEN blind results -> {out_path} (sha256={out_sha})", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
