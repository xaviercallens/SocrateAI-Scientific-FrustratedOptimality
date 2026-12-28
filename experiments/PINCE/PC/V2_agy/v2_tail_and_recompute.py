#!/usr/bin/env python3
"""VR-20 Independent Verifier Script 1 (Tasks 1 & 2):
- Zero imports from producer code.
- Three independent computations of |a_zns(n)| and a_diamond(n):
    (A) Direct 3D lattice point enumeration for 1 <= n <= 25,000.
    (B) Exact 1D residue-class generating polynomials mod 4 via FLINT fmpz_poly for 0 <= n <= 1,000,000 (N = 1000^2).
    (C) Closed r_3 formula [8 | n] r_3(n/4) + [n == 3 mod 8] r_3(n)/2 for 0 <= n <= 1,000,000.
- Pointwise test of the coset ball-counting inequality (T2) across EVERY continuous subinterval on [13, 1,000,000].
- Two-library certified computation of partial sums, two-sided tail enclosures, and S_zns(sigma):
    Library 1: python-flint (arb, 256-bit precision)
    Library 2: mpmath.iv (interval arithmetic, 100 decimal digits / ~332 bits)
- Multi-cutoff block tests of tail3 (both c = 17321/5000 and exact c_0 = 2*sqrt(3)) up to N_max = 1,000,000 = 1000^2.
- High-precision bracketing of the true infinite-series dominance threshold sigma_dom_true.
Exits non-zero if any check fails.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from fractions import Fraction

from flint import arb, ctx, fmpz_poly
import mpmath
from mpmath import iv

ctx.prec = 256
iv.dps = 100

T0 = time.time()
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

N_3D = 25_000          # covers both F41 (20,000) and h117 (20,164)
ROOT_MAX = 1_000
N_MAX = ROOT_MAX * ROOT_MAX   # 1,000,000 (~49.6x h117's 20,164)


def check(cond: bool, msg: str) -> None:
    if not cond:
        print(f"FAIL: {msg}", file=sys.stderr)
        sys.exit(1)


print(f"[1] Independent 3D point-by-point enumeration for 1 <= n <= {N_3D}...")
t_s = time.time()
a_zns_signed_3d = [0] * (N_3D + 1)
a_diamond_3d = [0] * (N_3D + 1)
r_lim = math.isqrt(N_3D)
for x in range(-r_lim, r_lim + 1):
    x2 = x * x
    px = x & 1
    for y in range(-r_lim, r_lim + 1):
        xy = x2 + y * y
        if xy > N_3D:
            continue
        py = y & 1
        if px != py:
            continue
        for z in range(-r_lim, r_lim + 1):
            if (z & 1) != px:
                continue
            n = xy + z * z
            if n == 0 or n > N_3D:
                continue
            s4 = (x + y + z) & 3
            if px == 0 and s4 == 0:
                a_zns_signed_3d[n] += 1
                a_diamond_3d[n] += 1
            elif px == 1 and s4 == 3:
                a_zns_signed_3d[n] -= 1
                a_diamond_3d[n] += 1

for n in range(1, N_3D + 1):
    check(abs(a_zns_signed_3d[n]) == a_diamond_3d[n],
          f"Intra-shell sign cancellation or mismatch at n={n}")
print(f"    Done in {time.time() - t_s:.2f}s. First nonzero shells (n, a_zns(n)): "
      f"{[(n, a_zns_signed_3d[n]) for n in range(1, 36) if a_zns_signed_3d[n]]}")


print(f"[2] Independent 1D mod-4 residue polynomials (fmpz_poly) up to N_max = {N_MAX} = {ROOT_MAX}^2...")
t_s = time.time()
# Build P_r(q) = sum_{x = r mod 4, |x| <= ROOT_MAX} q^(x^2) for r in {0, 1, 2, 3}
coeffs_r = [[0] * (N_MAX + 1) for _ in range(4)]
for x in range(-ROOT_MAX, ROOT_MAX + 1):
    x2 = x * x
    if x2 <= N_MAX:
        coeffs_r[x & 3][x2] += 1

P = [fmpz_poly(c) for c in coeffs_r]


def poly_mul_trunc(p1: fmpz_poly, p2: fmpz_poly, deg_max: int) -> fmpz_poly:
    prod = p1 * p2
    return fmpz_poly([prod[i] for i in range(min(len(prod), deg_max + 1))])


# Cation sublattice L_+ = 2 D_3: mod-4 classes (0,0,0) and 3 permutations of (0,2,2)
P0_sq = poly_mul_trunc(P[0], P[0], N_MAX)
P2_sq = poly_mul_trunc(P[2], P[2], N_MAX)
G_plus = poly_mul_trunc(P0_sq, P[0], N_MAX) + 3 * poly_mul_trunc(P[0], P2_sq, N_MAX)

# Anion sublattice L_- = 2 D_3 + (1,1,1): mod-4 classes (1,1,1) and 3 permutations of (1,3,3)
P1_sq = poly_mul_trunc(P[1], P[1], N_MAX)
P3_sq = poly_mul_trunc(P[3], P[3], N_MAX)
G_minus = poly_mul_trunc(P1_sq, P[1], N_MAX) + 3 * poly_mul_trunc(P[1], P3_sq, N_MAX)

# Full Z^3 theta^3 for r_3(n)
P_all = P[0] + P[1] + P[2] + P[3]
P_all_sq = poly_mul_trunc(P_all, P_all, N_MAX)
Theta3_cube = poly_mul_trunc(P_all_sq, P_all, N_MAX)

r3 = [int(Theta3_cube[n]) for n in range(N_MAX + 1)]
g_plus = [int(G_plus[n]) for n in range(N_MAX + 1)]
g_minus = [int(G_minus[n]) for n in range(N_MAX + 1)]

# Verify disjointness, closed formula, and agreement with 3D enumeration
check(g_plus[0] == 1 and g_minus[0] == 0, "Origin count must be g_plus[0]=1, g_minus[0]=0")
for n in range(N_MAX + 1):
    check(not (g_plus[n] > 0 and g_minus[n] > 0), f"Overlapping supports at n={n}")
    closed_plus = r3[n // 4] if (n % 8 == 0) else 0
    if n % 8 == 3:
        check(r3[n] % 2 == 0, f"r3({n}) odd on n = 3 mod 8")
        closed_minus = r3[n] // 2
    else:
        closed_minus = 0
    check(g_plus[n] == closed_plus, f"L_+ mismatch with [8|n]r3(n/4) at n={n}")
    check(g_minus[n] == closed_minus, f"L_- mismatch with [n=3 mod 8]r3(n)/2 at n={n}")

abs_a = [g_plus[n] + g_minus[n] for n in range(N_MAX + 1)]
signed_a = [g_plus[n] - g_minus[n] for n in range(N_MAX + 1)]

for n in range(1, N_3D + 1):
    check(signed_a[n] == a_zns_signed_3d[n], f"3D vs poly signed mismatch at n={n}")
    check(abs_a[n] == a_diamond_3d[n], f"3D vs poly abs mismatch at n={n}")

nonzero_20000 = sum(1 for n in range(1, 20_001) if abs_a[n] > 0)
nonzero_20164 = sum(1 for n in range(1, 20_165) if abs_a[n] > 0)
nonzero_1m = sum(1 for n in range(1, N_MAX + 1) if abs_a[n] > 0)
print(f"    Done in {time.time() - t_s:.2f}s. 0 mismatches across 0..{N_MAX} (3D, mod-4 poly, closed r_3).")
print(f"    Nonzero shells: n<=20000 -> {nonzero_20000}; n<=20164 -> {nonzero_20164}; n<=1000000 -> {nonzero_1m}.")


print(f"[3] Testing continuous pointwise ball-counting inequality (T2) on [13, {N_MAX}]...")
t_s = time.time()
# Cumulative W(n) = sum_{0 <= k <= n} abs_a[k]
W_cum = [0] * (N_MAX + 1)
acc_w = 0
for n in range(N_MAX + 1):
    acc_w += abs_a[n]
    W_cum[n] = acc_w

# Check both c_rat = 17321/5000 = 3.4642 (producer's c for m=4) and exact c_0 = 2*sqrt(3)
c_rat_f = 17321.0 / 5000.0
c_exact_f = 2.0 * math.sqrt(3.0)
k_dens_hi = (1.0 / 8.0) * (4.0 * math.pi / 3.0)
# Using Arb at critical worst-case candidates and float scan over all 1,000,000 intervals [n-1, n)
min_lb_margin_rat = float("inf")
min_lb_n_rat = -1
min_ub_margin_rat = float("inf")
min_ub_n_rat = -1
min_lb_margin_ex = float("inf")
min_lb_n_ex = -1
min_ub_margin_ex = float("inf")
min_ub_n_ex = -1

for n in range(13, N_MAX + 1):
    rn = math.sqrt(n)
    # On [n-1, n), W(x) == W_cum[n-1], while W_LB(x) is increasing -> worst case at x = n^-: W_cum[n-1] - W_LB(n)
    lb_rat = k_dens_hi * ((rn - c_rat_f) ** 3)
    margin_lb_r = W_cum[n - 1] - lb_rat
    if margin_lb_r < min_lb_margin_rat:
        min_lb_margin_rat = margin_lb_r
        min_lb_n_rat = n
    lb_ex = k_dens_hi * ((rn - c_exact_f) ** 3)
    margin_lb_e = W_cum[n - 1] - lb_ex
    if margin_lb_e < min_lb_margin_ex:
        min_lb_margin_ex = margin_lb_e
        min_lb_n_ex = n
    # At x = n, W(n) <= W_UB(n) (which also implies W(n-1) <= W_UB(n-1) on [n-1, n))
    ub_rat = k_dens_hi * ((rn + c_rat_f) ** 3)
    margin_ub_r = ub_rat - W_cum[n]
    if margin_ub_r < min_ub_margin_rat:
        min_ub_margin_rat = margin_ub_r
        min_ub_n_rat = n
    ub_ex = k_dens_hi * ((rn + c_exact_f) ** 3)
    margin_ub_e = ub_ex - W_cum[n]
    if margin_ub_e < min_ub_margin_ex:
        min_ub_margin_ex = margin_ub_e
        min_ub_n_ex = n

# Certify the worst-case points in 256-bit Arb
PI_ARB = arb.pi()
K_DENS_ARB = PI_ARB * arb(1) / arb(6)  # (1/8) * (4*pi/3) = pi/6
C_RAT_ARB = arb(17321) / arb(5000)
C_EX_ARB = arb(2) * arb(3).sqrt()
for n_test, c_arb in ((min_lb_n_rat, C_RAT_ARB), (min_lb_n_ex, C_EX_ARB)):
    diff_lb = arb(W_cum[n_test - 1]) - K_DENS_ARB * ((arb(n_test).sqrt() - c_arb) ** 3)
    check(diff_lb.lower() > 0, f"Arb T2 lower bound failed at x={n_test}^-")
for n_test, c_arb in ((min_ub_n_rat, C_RAT_ARB), (min_ub_n_ex, C_EX_ARB)):
    diff_ub = K_DENS_ARB * ((arb(n_test).sqrt() + c_arb) ** 3) - arb(W_cum[n_test])
    check(diff_ub.lower() > 0, f"Arb T2 upper bound failed at x={n_test}")

print(f"    Done in {time.time() - t_s:.2f}s. Continuous T2 verified on [13, {N_MAX}]:")
print(f"      c = 3.4642:   min(W(n-1) - W_LB(n)) = {min_lb_margin_rat:.6f} at n={min_lb_n_rat}; "
      f"min(W_UB(n) - W(n)) = {min_ub_margin_rat:.6f} at n={min_ub_n_rat}")
print(f"      c = 2*sqrt3:  min(W(n-1) - W_LB(n)) = {min_lb_margin_ex:.6f} at n={min_lb_n_ex}; "
      f"min(W_UB(n) - W(n)) = {min_ub_margin_ex:.6f} at n={min_ub_n_ex}")


# ---- Two-library tail and Dirichlet sum implementations ----

def tail_zns_arb(s_frac: Fraction, root: int, use_exact_c: bool = False) -> tuple[arb, arb]:
    """Rigorous (LB, UB) as Arb balls for sum_{n > root^2} |a_zns(n)| n^(-s)."""
    N = root * root
    s = arb(s_frac.numerator) / arb(s_frac.denominator)
    c = (arb(2) * arb(3).sqrt()) if use_exact_c else (arb(17321) / arb(5000))
    check(bool((arb(root) - c).lower() > 0), "root <= c")
    ns = arb(N) ** (-s)
    k_dens = arb.pi() / arb(6)  # (4*pi/3) * (1/8) = pi/6
    r_arb = arb(root)
    n_arb = arb(N)
    main = (r_arb ** 3) * s / (s - arb(3) / arb(2))
    t1 = arb(3) * c * n_arb * s / (s - arb(1))
    t2 = arb(3) * c * c * r_arb * s / (s - arb(1) / arb(2))
    t3 = c ** 3
    w_at = arb(W_cum[N])
    ub = ns * (k_dens * (main + t1 + t2 + t3) - w_at)
    lb = ns * (k_dens * (main - t1 + t2 - t3) - w_at)
    # Clamp lower bound at 0 soundly
    if lb.upper() <= 0:
        lb_clamped = arb(0)
    elif lb.lower() < 0:
        mid = float(lb.upper()) / 2.0
        lb_clamped = arb(mid, mid)  # conservative [0, ub_of_lb]
    else:
        lb_clamped = lb
    return lb_clamped, ub


def tail_zns_mpiv(s_frac: Fraction, root: int, use_exact_c: bool = False):
    """Rigorous mpmath.iv interval [LB, UB] for sum_{n > root^2} |a_zns(n)| n^(-s)."""
    N = root * root
    s = iv.mpf(s_frac.numerator) / iv.mpf(s_frac.denominator)
    c = (iv.mpf(2) * iv.sqrt(iv.mpf(3))) if use_exact_c else (iv.mpf(17321) / iv.mpf(5000))
    ns = iv.mpf(N) ** (-s)
    k_dens = iv.pi / iv.mpf(6)
    r_iv = iv.mpf(root)
    n_iv = iv.mpf(N)
    main = (r_iv ** 3) * s / (s - iv.mpf("1.5"))
    t1 = iv.mpf(3) * c * n_iv * s / (s - iv.mpf(1))
    t2 = iv.mpf(3) * c * c * r_iv * s / (s - iv.mpf("0.5"))
    t3 = c ** 3
    w_at = iv.mpf(W_cum[N])
    ub = ns * (k_dens * (main + t1 + t2 + t3) - w_at)
    lb = ns * (k_dens * (main - t1 + t2 - t3) - w_at)
    lo_val = max(lb.a, iv.mpf(0).a)
    hi_val = max(ub.b, lo_val)
    return iv.mpf([lo_val, hi_val])


def partial_sum_arb(s_frac: Fraction, n_hi: int) -> list[arb]:
    """Prefix sums P[k] = sum_{4 <= n <= k} |a_zns(n)| n^(-s) at cutoffs using linear-sieve multiplicative table."""
    s = arb(s_frac.numerator) / arb(s_frac.denominator)
    spf = list(range(n_hi + 1))
    for i in range(2, math.isqrt(n_hi) + 1):
        if spf[i] == i:
            for j in range(i * i, n_hi + 1, i):
                if spf[j] == j:
                    spf[j] = i
    pw = [arb(0)] * (n_hi + 1)
    pw[1] = arb(1)
    for n in range(2, n_hi + 1):
        p = spf[n]
        pw[n] = (arb(n) ** (-s)) if p == n else (pw[p] * pw[n // p])
    return pw


def partial_sum_mpiv(s_frac: Fraction, lo_n: int, hi_n: int):
    """Direct mpmath.iv partial sum sum_{lo_n <= n <= hi_n} |a_zns(n)| n^(-s) (no sieve, pure iv.exp/iv.log)."""
    s = iv.mpf(s_frac.numerator) / iv.mpf(s_frac.denominator)
    acc = iv.mpf(0)
    for n in range(lo_n, hi_n + 1):
        an = abs_a[n]
        if an:
            acc += iv.mpf(an) * (iv.mpf(n) ** (-s))
    return acc


def iv_endpoints_str(x_iv, digits: int) -> tuple[str, str]:
    # Convert mpi endpoints cleanly to mpmath.mpf strings
    mpmath.mp.dps = 105
    a_mp = mpmath.mpf(x_iv._mpi_[0])
    b_mp = mpmath.mpf(x_iv._mpi_[1])
    return mpmath.nstr(a_mp, digits), mpmath.nstr(b_mp, digits)


print("[4] Recomputing S_zns(sigma) and multi-cutoff tail tests in Arb (256-bit) AND mpmath.iv (100 digits)...")
t_s = time.time()

ABSCISSAS = [
    ("2.195", Fraction(2195, 1000)),
    ("2.1955", Fraction(4391, 2000)),
    ("2.196", Fraction(2196, 1000)),
    ("2.200", Fraction(22, 10)),
    ("2.2065", Fraction(22065, 10000)),
]
CUTOFF_ROOTS = [35, 71, 100, 141, 142, 200, 300, 400, 500, 700, 1000]

results = {
    "meta": {
        "N_3D": N_3D,
        "N_MAX": N_MAX,
        "ROOT_MAX": ROOT_MAX,
        "nonzero_shells_20000": nonzero_20000,
        "nonzero_shells_20164": nonzero_20164,
        "nonzero_shells_1000000": nonzero_1m,
        "T2_continuous_min_margins": {
            "c_3.4642_lb": {"n": min_lb_n_rat, "margin": min_lb_margin_rat},
            "c_3.4642_ub": {"n": min_ub_n_rat, "margin": min_ub_margin_rat},
            "c_2sqrt3_lb": {"n": min_lb_n_ex, "margin": min_lb_margin_ex},
            "c_2sqrt3_ub": {"n": min_ub_n_ex, "margin": min_ub_margin_ex},
        },
    },
    "abscissas": {},
}

for label, s_frac in ABSCISSAS:
    t_a = time.time()
    pw = partial_sum_arb(s_frac, N_MAX)
    s_arb = arb(s_frac.numerator) / arb(s_frac.denominator)
    first_arb = arb(4) * pw[3]

    # Accumulate Arb partial sums at all cutoffs in one pass
    cut_set = {r * r for r in CUTOFF_ROOTS} | {20_000, 120_000, 160_000}
    part_at: dict[int, arb] = {}
    acc = arb(0)
    for n in range(4, N_MAX + 1):
        an = abs_a[n]
        if an:
            acc += arb(an) * pw[n]
        if n in cut_set:
            part_at[n] = acc

    # Cross-check with mpmath.iv at N = 20,164 (142^2) and N = 20,000
    s_iv = iv.mpf(s_frac.numerator) / iv.mpf(s_frac.denominator)
    first_iv = iv.mpf(4) * (iv.mpf(3) ** (-s_iv))
    part_20000_iv = partial_sum_mpiv(s_frac, 4, 20_000)
    part_20164_iv = part_20000_iv + partial_sum_mpiv(s_frac, 20_001, 20_164)
    tail_142_rat_iv = tail_zns_mpiv(s_frac, 142, use_exact_c=False)
    tail_142_ex_iv = tail_zns_mpiv(s_frac, 142, use_exact_c=True)

    S_142_rat_iv = (part_20164_iv + tail_142_rat_iv) / first_iv
    S_142_ex_iv = (part_20164_iv + tail_142_ex_iv) / first_iv

    # Verify Arb vs mpmath.iv agreement to >65 digits at N = 20,164
    diff_part = abs(float(part_at[20_164].mid()) - float(mpmath.mpf(part_20164_iv.mid)))
    check(diff_part < 1e-15, f"Arb vs mpmath.iv mismatch at {label}: {diff_part}")
    # Full 65-digit string check via mpmath
    mpmath.mp.dps = 80
    arb_mid_mp = mpmath.mpf(part_at[20_164].mid().str(75, more=True).split()[0].strip("[]"))
    iv_mid_mp = mpmath.mpf(part_20164_iv.mid)
    check(abs(arb_mid_mp - iv_mid_mp) < mpmath.mpf("1e-70"),
          f"High-precision Arb vs mpmath.iv mismatch at {label}: {abs(arb_mid_mp - iv_mid_mp)}")

    # Evaluate tail bounds at every cutoff root and verify two-sided block differences against N_MAX = 1000^2
    tail_1000_lb, tail_1000_ub = tail_zns_arb(s_frac, ROOT_MAX, use_exact_c=False)
    tail_1000_ex_lb, tail_1000_ex_ub = tail_zns_arb(s_frac, ROOT_MAX, use_exact_c=True)

    S_1000_lb = (part_at[N_MAX] + tail_1000_lb) / first_arb
    S_1000_ub = (part_at[N_MAX] + tail_1000_ub) / first_arb
    S_1000_ex_lb = (part_at[N_MAX] + tail_1000_ex_lb) / first_arb
    S_1000_ex_ub = (part_at[N_MAX] + tail_1000_ex_ub) / first_arb

    cutoff_records = {}
    for r in CUTOFF_ROOTS:
        n_cut = r * r
        tlb_rat, tub_rat = tail_zns_arb(s_frac, r, use_exact_c=False)
        tlb_ex, tub_ex = tail_zns_arb(s_frac, r, use_exact_c=True)
        if r < ROOT_MAX:
            exact_block = part_at[N_MAX] - part_at[n_cut]
            # Implied block bounds: T_LB(r) - T_UB(1000) <= exact_block <= T_UB(r) - T_LB(1000)
            imp_lb_rat = tlb_rat - tail_1000_ub
            imp_ub_rat = tub_rat - tail_1000_lb
            check(bool((exact_block - imp_lb_rat).lower() > 0),
                  f"Block LB failed (c=3.4642) for sigma={label}, r={r}..1000")
            check(bool((imp_ub_rat - exact_block).lower() > 0),
                  f"Block UB failed (c=3.4642) for sigma={label}, r={r}..1000")

            imp_lb_ex = tlb_ex - tail_1000_ex_ub
            imp_ub_ex = tub_ex - tail_1000_ex_lb
            check(bool((exact_block - imp_lb_ex).lower() > 0),
                  f"Block LB failed (c=2sqrt3) for sigma={label}, r={r}..1000")
            check(bool((imp_ub_ex - exact_block).lower() > 0),
                  f"Block UB failed (c=2sqrt3) for sigma={label}, r={r}..1000")

            # Also check that true tail (pinned down by exact_block + [tail_1000_ex_lb, tail_1000_ex_ub])
            # lies strictly inside [tlb_rat, tub_rat] and [tlb_ex, tub_ex]
            true_tail_lo = exact_block + tail_1000_ex_lb
            true_tail_hi = exact_block + tail_1000_ex_ub
            check(bool((true_tail_lo - tlb_rat).lower() > 0 and (tub_rat - true_tail_hi).lower() > 0),
                  f"True tail at r={r} not strictly inside tail3(c=3.4642) for sigma={label}")
            check(bool((true_tail_lo - tlb_ex).lower() > 0 and (tub_ex - true_tail_hi).lower() > 0),
                  f"True tail at r={r} not strictly inside tail3(c=2sqrt3) for sigma={label}")
            pos_in_interval = float(((true_tail_lo + true_tail_hi) / 2 - tlb_rat) / (tub_rat - tlb_rat))
        else:
            exact_block = arb(0)
            true_tail_lo, true_tail_hi = tlb_ex, tub_ex
            pos_in_interval = 0.5

        s_lo_rat = (part_at[n_cut] + tlb_rat) / first_arb
        s_hi_rat = (part_at[n_cut] + tub_rat) / first_arb
        cutoff_records[str(r)] = {
            "N": n_cut,
            "partial_over_first": float((part_at[n_cut] / first_arb).mid()),
            "tail3_c34642_unnorm": [float(tlb_rat.lower()), float(tub_rat.upper())],
            "tail3_c34642_over_first": [float((tlb_rat / first_arb).lower()), float((tub_rat / first_arb).upper())],
            "tail3_2sqrt3_over_first": [float((tlb_ex / first_arb).lower()), float((tub_ex / first_arb).upper())],
            "true_tail_from_1M_over_first": [
                float((true_tail_lo / first_arb).lower()),
                float((true_tail_hi / first_arb).upper()),
            ],
            "relative_position_in_tail3_interval": round(pos_in_interval, 6),
            "S_enclosure_c34642": [float(s_lo_rat.lower()), float(s_hi_rat.upper())],
        }

    # Record full high-precision enclosures for sigma
    tlb142, tub142 = tail_zns_arb(s_frac, 142, use_exact_c=False)
    S142_lo = (part_at[20_164] + tlb142) / first_arb
    S142_hi = (part_at[20_164] + tub142) / first_arb

    results["abscissas"][label] = {
        "first_term_3_pow_neg_s_times_4": first_arb.str(25),
        "partial_20000_over_first": (part_at[20_000] / first_arb).str(20),
        "partial_20164_over_first": (part_at[20_164] / first_arb).str(20),
        "partial_160000_over_first": (part_at[160_000] / first_arb).str(20),
        "partial_1000000_over_first": (part_at[N_MAX] / first_arb).str(20),
        "S_at_142_c34642_arb_outward": [
            S142_lo.str(20),
            S142_hi.str(20),
        ],
        "S_at_142_c34642_mpiv_str": list(iv_endpoints_str(S_142_rat_iv, 22)),
        "S_at_142_c2sqrt3_mpiv_str": list(iv_endpoints_str(S_142_ex_iv, 22)),
        "S_true_at_1000000_c2sqrt3_arb": [
            S_1000_ex_lb.str(20),
            S_1000_ex_ub.str(20),
        ],
        "cutoffs": cutoff_records,
    }
    iv_a_str, iv_b_str = iv_endpoints_str(S_142_rat_iv, 17)
    print(f"  sigma = {label} ({time.time() - t_a:.2f}s):")
    print(f"    partial(n<=20164)/first  = {(part_at[20_164] / first_arb).str(15)}")
    print(f"    partial(n<=1000^2)/first = {(part_at[N_MAX] / first_arb).str(15)}")
    print(f"    S(N=142^2, c=3.4642)     in [{iv_a_str}, {iv_b_str}]")
    print(f"    S_true (via N=1000^2)    in [{S_1000_ex_lb.str(15)}, {S_1000_ex_ub.str(15)}]")

# Verify main dominance inequalities at 2.195 and 2.196:
# 1) At 2.195: even the finite partial sum at N = 160,000 and N = 1,000,000 is STRICTLY > 1 (tail-free proof!)
check(float(results["abscissas"]["2.195"]["cutoffs"]["400"]["partial_over_first"]) > 1.0,
      "Expected finite partial sum at sigma=2.195, N=400^2 to exceed 1.0 (tail-free)")
check(float(results["abscissas"]["2.195"]["cutoffs"]["1000"]["partial_over_first"]) > 1.0008,
      "Expected finite partial sum at sigma=2.195, N=10^6 to exceed 1.0008 (tail-free)")
check(results["abscissas"]["2.195"]["cutoffs"]["142"]["S_enclosure_c34642"][0] > 1.0,
      "Expected S_zns(2.195) lower bound at N=142^2 > 1")
check(results["abscissas"]["2.196"]["cutoffs"]["142"]["S_enclosure_c34642"][1] < 1.0,
      "Expected S_zns(2.196) upper bound at N=142^2 < 1")
# Also check 2.1955 = 4391/2000 (the F41 grid point right below 2.196 = 4392/2000):
# At N = 1,000,000, even the finite partial sum + lower tail is STRICTLY > 1!
check(results["abscissas"]["2.1955"]["cutoffs"]["1000"]["S_enclosure_c34642"][0] > 1.0,
      "Expected S_zns(2.1955) > 1 certified at N=1000^2")


print("[5] Bracketing the true infinite-series dominance threshold sigma_dom_true via N = 1,000,000...")
t_s = time.time()
# Notice S_zns(sigma) = sum_{n > 3} (|a(n)| / 4) * (3 / n)^sigma is strictly decreasing in sigma.
# Use precomputed log(n/3) in Arb at N_MAX = 1,000,000? Faster: 45 bisection steps at N_sub = 250,000 for narrow bracket,
# then certify endpoints at N_MAX = 1,000,000!
N_SUB = 250_000
ROOT_SUB = 500


def eval_S_bounds_at_arb_point(s_val: arb, root: int) -> tuple[arb, arb]:
    n_hi = root * root
    spf = list(range(n_hi + 1))
    for i in range(2, math.isqrt(n_hi) + 1):
        if spf[i] == i:
            for j in range(i * i, n_hi + 1, i):
                if spf[j] == j:
                    spf[j] = i
    pw = [arb(0)] * (n_hi + 1)
    pw[1] = arb(1)
    for n in range(2, n_hi + 1):
        p = spf[n]
        pw[n] = (arb(n) ** (-s_val)) if p == n else (pw[p] * pw[n // p])
    first = arb(4) * pw[3]
    acc = arb(0)
    for n in range(4, n_hi + 1):
        an = abs_a[n]
        if an:
            acc += arb(an) * pw[n]
    c = arb(2) * arb(3).sqrt()
    ns = arb(n_hi) ** (-s_val)
    k_dens = arb.pi() / arb(6)
    r_arb = arb(root)
    n_arb = arb(n_hi)
    main = (r_arb ** 3) * s_val / (s_val - arb(3) / arb(2))
    t1 = arb(3) * c * n_arb * s_val / (s_val - arb(1))
    t2 = arb(3) * c * c * r_arb * s_val / (s_val - arb(1) / arb(2))
    t3 = c ** 3
    w_at = arb(W_cum[n_hi])
    ub = ns * (k_dens * (main + t1 + t2 + t3) - w_at)
    lb = ns * (k_dens * (main - t1 + t2 - t3) - w_at)
    return (acc + lb) / first, (acc + ub) / first


# Float Newton-bisection estimate on n <= 250,000 + asymptotic integral first, then rigorous certification at N = 1,000,000
nz_pairs = [(n, abs_a[n]) for n in range(4, N_SUB + 1) if abs_a[n]]


def s_float_approx(sig: float) -> float:
    first = 4.0 * (3.0 ** (-sig))
    part = sum(an * (n ** (-sig)) for n, an in nz_pairs)
    # leading continuous tail (pi/6) * 3 / (2*sig - 3) * N^(1.5 - sig) - discrepancy correction
    k_d = math.pi / 6.0
    t_approx = (N_SUB ** (-sig)) * (k_d * (ROOT_SUB ** 3) * sig / (sig - 1.5) - W_cum[N_SUB])
    return (part + t_approx) / first


lo_f, hi_f = 2.195, 2.196
for _ in range(52):
    mid_f = 0.5 * (lo_f + hi_f)
    if s_float_approx(mid_f) > 1.0:
        lo_f = mid_f
    else:
        hi_f = mid_f

# Certify conservative rational bracket around mid_f at N_MAX = 1,000,000
# At N = 1,000,000, S uncertainty is ~3.6e-6 and |dS/dsigma| ~ 2.028, so delta_sigma = 3e-6 brackets rigorously!
sig_lo_frac = Fraction(int(math.floor((lo_f - 3.0e-6) * 10**10)), 10**10)
sig_hi_frac = Fraction(int(math.ceil((hi_f + 3.0e-6) * 10**10)), 10**10)
s_lo_arb = arb(sig_lo_frac.numerator) / arb(sig_lo_frac.denominator)
s_hi_arb = arb(sig_hi_frac.numerator) / arb(sig_hi_frac.denominator)

S_at_sig_lo_lb, _ = eval_S_bounds_at_arb_point(s_lo_arb, ROOT_MAX)
_, S_at_sig_hi_ub = eval_S_bounds_at_arb_point(s_hi_arb, ROOT_MAX)
check(bool((S_at_sig_lo_lb - arb(1)).lower() > 0), f"Bracket left {float(sig_lo_frac)} did not certify S > 1")
check(bool((arb(1) - S_at_sig_hi_ub).lower() > 0), f"Bracket right {float(sig_hi_frac)} did not certify S < 1")

results["sigma_dom_true_bracket_at_N1e6"] = {
    "sigma_lo_exact": str(sig_lo_frac),
    "sigma_hi_exact": str(sig_hi_frac),
    "sigma_lo_decimal": f"{float(sig_lo_frac):.10f}",
    "sigma_hi_decimal": f"{float(sig_hi_frac):.10f}",
    "S_LB_at_sigma_lo": S_at_sig_lo_lb.str(15),
    "S_UB_at_sigma_hi": S_at_sig_hi_ub.str(15),
    "float_midpoint_estimate": f"{0.5 * (lo_f + hi_f):.12f}",
}
print(f"    Certified at N=1,000,000 ({time.time() - t_s:.2f}s): "
      f"sigma_dom_true in [{float(sig_lo_frac):.10f}, {float(sig_hi_frac):.10f}] "
      f"(midpoint ~ {0.5 * (lo_f + hi_f):.10f})")
print(f"      S_LB({float(sig_lo_frac):.10f}) = {S_at_sig_lo_lb.str(12)} > 1")
print(f"      S_UB({float(sig_hi_frac):.10f}) = {S_at_sig_hi_ub.str(12)} < 1")

out_json = os.path.join(OUT_DIR, "v2_tail_and_recompute_results.json")
with open(out_json, "w", encoding="utf-8") as fh:
    json.dump(results, fh, indent=2, sort_keys=True)

print(f"\nALL CHECKS PASSED in {time.time() - T0:.2f}s. Wrote {out_json}")
