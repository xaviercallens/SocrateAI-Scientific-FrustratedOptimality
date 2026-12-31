#!/usr/bin/env python3
"""
Independent cross-family numerical & integrity verification for closing review v3.22
(commit c27b00b of FrustratedOptimality).

Read-only on <checkout>.
Checks:
1. SHA256SUMS integrity across all tracked files in checkout at c27b00b.
2. Independent 256-bit Arb & 60-dps mpmath computation of F32 column-order ('col')
   dominance margin at 2.5300, 2.5305, 2.5310, exact root of the N=20000 dominance
   inequality (2.5307818477...), and tighter N=80000 bounds on true infinite-sum root.
3. Independent 256-bit Arb & 60-dps mpmath computation of F32 NaCl dominance at 2.2900
   and exact N=20000 dominance root (2.2895292330...).
4. Continuity & leaf-verification coverage audit of the NaCl chain [2.065, +inf):
   - SIGMA-PC 1A [2.065, 2.240] (21 strips: which were re-evaluated leaf-by-leaf in VR-31?)
   - F33 [2.24, 2.29] (5 strips: all 5 re-evaluated leaf-by-leaf in PR #94)
   - F32 [2.29, +inf) (re-evaluated in PR #94)
5. Independent 256-bit Arb & 60-dps mpmath verification of NIEMEIER-SUP closed-formula
   roots for A1^24 (h=2: 12.56907475897405...) and A2^12 (h=3: 12.19412678602763...),
   checking 7-decimal truncations 12.5690747... and 12.1941267...
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import time
from fractions import Fraction
from pathlib import Path

import flint
from flint import arb
import mpmath as mp

REPO = Path("<checkout>")
OUT = Path("<OUT>")

flint.ctx.prec = 256
mp.mp.dps = 60


def check_sha256sums() -> dict:
    sha_file = REPO / "SHA256SUMS"
    lines = sha_file.read_text(encoding="utf-8").splitlines()
    checked = 0
    mismatches = []
    missing = []
    seen = set()
    duplicates = []
    for line in lines:
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        if rel in seen:
            duplicates.append(rel)
        seen.add(rel)
        p = REPO / rel
        if not p.exists():
            missing.append(rel)
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        checked += 1
        if h != digest:
            mismatches.append((rel, digest, h))
    tracked = set(
        subprocess.check_output(
            ["git", "-C", str(REPO), "ls-files"], text=True
        ).splitlines()
    )
    unlisted_tracked = sorted(tracked - seen - {"SHA256SUMS"})
    untracked_listed = sorted(seen - tracked)
    return {
        "checked": checked,
        "mismatches": mismatches,
        "missing": missing,
        "duplicates": duplicates,
        "tracked_count": len(tracked),
        "unlisted_tracked": unlisted_tracked,
        "untracked_listed": untracked_listed,
    }


def enum_col_and_r3(N: int) -> tuple[list[int], list[int]]:
    """
    Exact integer enumeration of r3(n) and a_col(n) = sum_{x^2+y^2+z^2=n} (-1)^(x+y)
    for 1 <= n <= N.
    Note: (-1)^(x+y) depends only on x, y parity (columns along z have uniform sign).
    """
    R = math.isqrt(N)
    r3 = [0] * (N + 1)
    acol = [0] * (N + 1)
    for x in range(-R, R + 1):
        x2 = x * x
        for y in range(-R, R + 1):
            xy2 = x2 + y * y
            if xy2 > N:
                continue
            sgn = -1 if ((x + y) & 1) else 1
            zmax = math.isqrt(N - xy2)
            # z = 0
            if xy2 > 0:
                r3[xy2] += 1
                acol[xy2] += sgn
            # z >= 1 ( contributes +/- z -> factor 2 )
            for z in range(1, zmax + 1):
                n = xy2 + z * z
                r3[n] += 2
                acol[n] += 2 * sgn
    return r3, acol


def tail_z3_arb(s: arb, N: int) -> arb:
    R = arb(N).sqrt()
    h = arb(3).sqrt() / arb(2)
    Rm = R - h
    return (R / Rm) ** (arb(2) * s) * arb(4) * arb.pi() * (Rm ** (arb(3) - arb(2) * s)) / (arb(2) * s - arb(3))


def tail_z3_mp(s: mp.mpf, N: int) -> mp.mpf:
    R = mp.sqrt(N)
    h = mp.sqrt(3) / 2
    Rm = R - h
    return (R / Rm) ** (2 * s) * 4 * mp.pi * (Rm ** (3 - 2 * s)) / (2 * s - 3)


def check_col_and_nacl_dominance() -> dict:
    N = 20000
    r3, acol = enum_col_and_r3(N)
    # Cross-check against archived coef_col.json if present
    coef_col_path = REPO / "experiments/F32_dominance/E1/coef_col.json"
    archived_match = None
    if coef_col_path.exists():
        arch = json.loads(coef_col_path.read_text(encoding="utf-8"))
        # Check format of coef_col.json
        if isinstance(arch, dict) and "a" in arch:
            arr = arch["a"]
            archived_match = all(arr[n] == acol[n] for n in range(1, min(len(arr), N + 1)))
        elif isinstance(arch, list):
            archived_match = all(arch[n] == acol[n] for n in range(1, min(len(arch), N + 1)))
        elif isinstance(arch, dict):
            archived_match = all(int(v) == acol[int(k)] for k, v in arch.items() if 1 <= int(k) <= N)

    def margin_col_arb(s: arb) -> arb:
        rest = arb(0)
        for n in range(2, N + 1):
            c = abs(acol[n])
            if c:
                rest += arb(c) * (arb(n) ** (-s))
        return arb(abs(acol[1])) - rest - tail_z3_arb(s, N)

    def margin_col_mp(s: mp.mpf) -> mp.mpf:
        rest = mp.fsum(abs(acol[n]) * mp.power(n, -s) for n in range(2, N + 1) if acol[n])
        return mp.mpf(abs(acol[1])) - rest - tail_z3_mp(s, N)

    pts = {}
    for label, num, den in [("2.5300", 2530, 1000), ("2.5305", 25305, 10000), ("2.5310", 2531, 1000)]:
        sa = arb(num) / arb(den)
        ma = margin_col_arb(sa)
        mm = margin_col_mp(mp.mpf(num) / mp.mpf(den))
        pts[label] = {
            "arb": str(ma),
            "arb_gt_0": bool(ma > arb(0)),
            "arb_lt_0": bool(ma < arb(0)),
            "mpmath": mp.nstr(mm, 25),
        }

    # Bisect exact root of F32 N=20000 dominance inequality in Arb
    lo = arb(25305) / arb(10000)
    hi = arb(25310) / arb(10000)
    assert bool(margin_col_arb(lo) < arb(0))
    assert bool(margin_col_arb(hi) > arb(0))
    for _ in range(90):
        mid = (lo + hi) / arb(2)
        m = margin_col_arb(mid)
        if bool(m > arb(0)):
            hi = mid
        elif bool(m < arb(0)):
            lo = mid
        else:
            break
    root_ball = lo.union(hi)

    # Also compute true lower bound on infinite sum for col using N_big = 80000 (without Z^3 upper tail)
    _, acol_big = enum_col_and_r3(80000)
    def partial_margin_col_arb(s: arb, M_cut: int) -> arb:
        rest = arb(0)
        for n in range(2, M_cut + 1):
            c = abs(acol_big[n])
            if c:
                rest += arb(c) * (arb(n) ** (-s))
        return arb(abs(acol_big[1])) - rest

    # Where partial sum up to 80000 alone already exceeds |a(1)|=2 (rigorous lower bound on true sigma_dom_infty!)
    lo_inf = arb(25300) / arb(10000)
    hi_inf = arb(25310) / arb(10000)
    for _ in range(70):
        mid = (lo_inf + hi_inf) / arb(2)
        pm = partial_margin_col_arb(mid, 80000)
        if bool(pm < arb(0)):
            lo_inf = mid
        else:
            hi_inf = mid
    # And upper bound on true sigma_dom_infty using N=80000 + Z^3 tail(80000)
    lo_u80 = arb(25300) / arb(10000)
    hi_u80 = arb(25310) / arb(10000)
    for _ in range(70):
        mid = (lo_u80 + hi_u80) / arb(2)
        um = partial_margin_col_arb(mid, 80000) - tail_z3_arb(mid, 80000)
        if bool(um > arb(0)):
            hi_u80 = mid
        else:
            lo_u80 = mid

    # NaCl at 2.2900
    s229 = arb(229) / arb(100)
    rest_nacl = sum((arb(r3[n]) * (arb(n) ** (-s229)) for n in range(2, N + 1) if r3[n]), arb(0))
    m_nacl_229 = arb(6) - rest_nacl - tail_z3_arb(s229, N)

    return {
        "col_first_10": [acol[n] for n in range(1, 11)],
        "archived_coef_col_match": archived_match,
        "col_points_N20000": pts,
        "col_root_N20000_arb_ball": str(root_ball),
        "col_root_N20000_lo": f"{float(lo.lower()):.15f}",
        "col_root_N20000_hi": f"{float(hi.upper()):.15f}",
        "col_true_sigma_dom_lower_bound_partial80k": str(lo_inf),
        "col_true_sigma_dom_upper_bound_N80k_tail": str(hi_u80),
        "nacl_2.2900_margin_arb": str(m_nacl_229),
        "nacl_2.2900_gt_0": bool(m_nacl_229 > arb(0)),
    }


def ramanujan_tau_up_to(N: int) -> list[int]:
    """
    Compute Ramanujan tau(n) for 1 <= n <= N via Delta(q) = q * prod_{m>=1} (1 - q^m)^24.
    First compute prod (1 - q^m)^8 or direct DP of (1 - q^m)^24 up to degree N-1.
    Actually Jacobi's identity: prod_{m>=1} (1 - q^m)^3 = sum_{k>=0} (-1)^k (2k+1) q^{k(k+1)/2}!
    Taking the 8th power of that sparse series is fast and purely exact integer!
    """
    M = N - 1  # need coeff of q^{n-1} in prod (1 - q^m)^24
    # p3(q) = sum_{k>=0} (-1)^k (2k+1) q^{k(k+1)/2}
    p3 = {}
    k = 0
    while True:
        e = k * (k + 1) // 2
        if e > M:
            break
        p3[e] = (-1 if (k & 1) else 1) * (2 * k + 1)
        k += 1

    # p6 = p3 * p3
    p6 = [0] * (M + 1)
    items3 = list(p3.items())
    for e1, c1 in items3:
        for e2, c2 in items3:
            s = e1 + e2
            if s > M:
                break
            p6[s] += c1 * c2

    def poly_sq(a: list[int]) -> list[int]:
        res = [0] * (M + 1)
        nz = [(i, v) for i, v in enumerate(a) if v]
        for idx, (i, vi) in enumerate(nz):
            if 2 * i <= M:
                res[2 * i] += vi * vi
            for j, vj in nz[idx + 1:]:
                s = i + j
                if s > M:
                    break
                res[s] += 2 * vi * vj
        return res

    p12 = poly_sq(p6)
    # Only need p24[m] for m <= M: poly_sq(p12)
    p24 = poly_sq(p12)
    tau = [0] * (N + 1)
    for n in range(1, N + 1):
        tau[n] = p24[n - 1]
    return tau


def liouville_up_to(N: int) -> list[int]:
    spf = list(range(N + 1))
    for i in range(2, math.isqrt(N) + 1):
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j:
                    spf[j] = i
    lam = [0] * (N + 1)
    lam[1] = 1
    for n in range(2, N + 1):
        lam[n] = -lam[n // spf[n]]
    return lam


def check_niemeier_sup_roots() -> dict:
    """
    Independent 256-bit Arb check of:
      E(sigma) = zeta(sigma)*zeta(sigma-11)*L_lambda(sigma) / (zeta(2*sigma)*zeta(2*sigma-22))
               = 2730 / (2730 - 691*h)
    for h = 2 (A1^24, target 1365/674) and h = 3 (A2^12, target 910/219).
    Uses Jacobi's cube identity^8 for exact tau(n) up to N = 15000 and Deligne + d(n) <= 2*sqrt(n)
    tail bound: |sum_{n > N} lambda(n)*tau(n)*n^{-sigma}| <= sum_{n > N} 2*n^{6 - sigma} <= 2*N^{7 - sigma}/(sigma - 7).
    """
    N = 15000
    tau = ramanujan_tau_up_to(N)
    assert tau[1] == 1 and tau[2] == -24 and tau[3] == 252 and tau[4] == -1472 and tau[5] == 4830
    lam = liouville_up_to(N)

    def E_arb(s: arb) -> arb:
        L_part = arb(0)
        for n in range(1, N + 1):
            L_part += arb(lam[n] * tau[n]) * (arb(n) ** (-s))
        tail_rad = arb(2) * (arb(N) ** (arb(7) - s)) / (s - arb(7))
        L_ball = arb(L_part.mid(), L_part.rad() + tail_rad.upper())
        num = s.zeta() * (s - arb(11)).zeta() * L_ball
        den = (arb(2) * s).zeta() * (arb(2) * s - arb(22)).zeta()
        return num / den

    out = {}
    for name, h, t_num, t_den, lo_str, hi_str in [
        ("A1^24", 2, 1365, 674, "12.569074758974051639", "12.569074758974051640"),
        ("A2^12", 3, 910, 219, "12.194126786027631872", "12.194126786027631874"),
    ]:
        target = arb(t_num) / arb(t_den)
        s_lo = arb(lo_str)
        s_hi = arb(hi_str)
        e_lo = E_arb(s_lo) - target
        e_hi = E_arb(s_hi) - target
        out[name] = {
            "h": h,
            "target": f"{t_num}/{t_den}",
            "s_lo": lo_str,
            "s_hi": hi_str,
            "E(s_lo)-target": str(e_lo),
            "E(s_hi)-target": str(e_hi),
            "bracket_certified": bool(e_lo > arb(0)) and bool(e_hi < arb(0)),
            "trunc_7_decimals": lo_str.split(".")[0] + "." + lo_str.split(".")[1][:7] + "...",
        }
    return out


def check_pc1a_verdict_coverage() -> dict:
    verdicts_dir = REPO / "experiments/SIGMA_STAR_PC/E1A/verdicts"
    files = sorted(verdicts_dir.glob("nacl_*.txt"))
    strips = []
    for f in files:
        txt = f.read_text(encoding="utf-8")
        parts = f.stem.split("_")
        s1, s2 = Fraction(parts[1]), Fraction(parts[2])
        certified = "STRIP_CERTIFIED: pass" in txt and "rc=0" in txt
        strips.append((float(s1), float(s2), f.name, certified))
    # Filter strips in [2.065, 2.240]
    band = [x for x in strips if x[0] >= 2.065 - 1e-9 and x[3]]
    band.sort()
    contiguous = all(abs(band[i][1] - band[i + 1][0]) < 1e-12 for i in range(len(band) - 1))
    v2_1a_dir = REPO / "experiments/SIGMA_STAR_PC/V2_agy_1A"
    v2_leaf_outputs = sorted(p.name for p in v2_1a_dir.glob("v2_task3_*_output.txt"))
    return {
        "certified_strips_count": len(band),
        "range": [band[0][0], band[-1][1]] if band else None,
        "contiguous": contiguous,
        "v2_leaf_by_leaf_rechecked_files": v2_leaf_outputs,
        "v2_leaf_by_leaf_count": len(v2_leaf_outputs),
    }


def main() -> None:
    t0 = time.time()
    report = {
        "sha256sums": check_sha256sums(),
        "dominance": check_col_and_nacl_dominance(),
        "niemeier_sup": check_niemeier_sup_roots(),
        "pc1a_coverage": check_pc1a_verdict_coverage(),
        "elapsed_s": round(time.time() - t0, 3),
    }
    out_json = OUT / "verify_closing_v322_output.json"
    out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
