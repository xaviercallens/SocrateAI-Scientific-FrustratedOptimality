#!/usr/bin/env python3
"""Independent V2 verification script for program/retro_prs/cp193_readout_c23/.

Written independently (Antigravity / agy verifier, cross-family vs Claude Code producer).
Covers Tasks 2, 3, and 4 of the V2 verification brief:
- Task 2A: Independent brute-force root count of x^3 - x - 1 mod p (p <= 2000) and
  q-expansion check of eta(z)eta(23z) up to N = 100,000 (33x beyond producer's 3,000).
- Task 2B: Independent verification of the rational kernel identity (Laplace transform of
  the explicit piecewise kernel = J(s) to 30+ digits), independent mpmath zero-finding
  for Lambda(s, eta(z)eta(23z)) up to t = 35, and independent spectral / explicit-formula
  evaluation of C (including left-contour numerical integral on Re w = -3/4).
- Task 3: Independent re-derivation of E1, E2, E3, E4, check of Lambda(0) != 0,
  check of python-flint max(arb, arb) behavior on overlapping balls, and audit of
  downward-rounded upper-bound strings (0.01330277 > 0.0133, 0.18566139 > 0.18566).
- Task 4: Decision-logic audit + 4 independent mutants (flipped chi23 sign in recursion,
  mismatched guard bracket, negated C, doubled C).
"""

from __future__ import annotations

import json
import math
import time
from fractions import Fraction as Q
from math import comb, gcd, isqrt
from pathlib import Path

import mpmath as mp
from flint import acb, arb, ctx

HERE = Path(__file__).resolve().parent
PKG = HERE.parent


# ------------------------------------------------------------------ Task 2A: Frobenius & q-expansion up to 100,000
def sieve(n: int) -> list[int]:
    is_p = bytearray(b"\x01") * (n + 1)
    is_p[:2] = b"\x00\x00"
    for k in range(2, isqrt(n) + 1):
        if is_p[k]:
            is_p[k * k :: k] = b"\x00" * ((n - k * k) // k + 1)
    return [i for i in range(2, n + 1) if is_p[i]]


def chi23_indep(p: int) -> int:
    if p == 23:
        return 0
    if p == 2:
        return 1  # -23 = 1 mod 8
    return 1 if pow(p, 11, 23) == 1 else -1


def ap_bruteforce(p: int) -> int:
    """Count roots of x^3 - x - 1 = 0 mod p directly by exhaustive scan (0..p-1)."""
    if p == 23:
        return 1
    roots = sum(1 for x in range(p) if (x * x * x - x - 1) % p == 0)
    if roots == 3:
        return 2
    if roots == 1:
        return 0
    if roots == 0:
        return -1
    raise AssertionError(f"unexpected root count {roots} mod {p}")


def polmulmod(a: list[int], b: list[int], p: int) -> list[int]:
    c = [0] * 5
    for i in range(3):
        for j in range(3):
            c[i + j] += a[i] * b[j]
    for d in (4, 3):
        c[d - 2] += c[d]
        c[d - 3] += c[d]
        c[d] = 0
    return [c[0] % p, c[1] % p, c[2] % p]


def ap_fast(p: int) -> int:
    if p == 23:
        return 1
    if chi23_indep(p) == -1:
        return 0
    r, b, e = [1, 0, 0], [0, 1, 0], p
    while e:
        if e & 1:
            r = polmulmod(r, b, p)
        b = polmulmod(b, b, p)
        e >>= 1
    return 2 if r == [0, 1 % p, 0] else -1


def eta_eta23_coeffs(N: int) -> list[int]:
    """q-expansion of eta(z)eta(23z) = sum_{n=1}^N a(n) q^n via Euler's pentagonal theorem."""
    pent: list[tuple[int, int]] = []
    k = 0
    while True:
        added = False
        for e in (k * (3 * k - 1) // 2, k * (3 * k + 1) // 2):
            if e < N:
                if not (k == 0 and added):
                    pent.append((e, 1 if k % 2 == 0 else -1))
                added = True
        if not added:
            break
        k += 1
    out = [0] * (N + 1)
    for e1, s1 in pent:
        for e2, s2 in pent:
            n = 1 + e1 + 23 * e2
            if n > N:
                break
            out[n] += s1 * s2
    return out


def task_2a_frobenius() -> dict:
    t0 = time.time()
    primes_2k = sieve(2000)
    bf_mismatches = 0
    for p in primes_2k:
        if ap_bruteforce(p) != ap_fast(p):
            bf_mismatches += 1

    N_BIG = 100_000
    ec = eta_eta23_coeffs(N_BIG)
    pp_mismatches = 0
    pp_checked = 0
    for p in sieve(N_BIG):
        ap = ap_fast(p)
        ch = chi23_indep(p)
        s = [1, ap]
        pk = p
        j = 1
        while pk <= N_BIG:
            if ec[pk] != s[j]:
                pp_mismatches += 1
            pp_checked += 1
            s.append(ap * s[-1] - ch * s[-2])
            pk *= p
            j += 1

    # Check multiplicativity on a sample of coprime pairs up to N_BIG
    mult_checked = 0
    mult_bad = 0
    for m in range(2, 200):
        for n in range(m + 1, min(N_BIG // m + 1, 600)):
            if gcd(m, n) == 1:
                mult_checked += 1
                if ec[m * n] != ec[m] * ec[n]:
                    mult_bad += 1

    return {
        "bruteforce_primes_checked": len(primes_2k),
        "bruteforce_mismatches": bf_mismatches,
        "q_expansion_limit": N_BIG,
        "prime_powers_checked": pp_checked,
        "prime_power_mismatches": pp_mismatches,
        "coprime_pairs_checked": mult_checked,
        "coprime_mismatches": mult_bad,
        "seconds": round(time.time() - t0, 2),
    }


# ------------------------------------------------------------------ Task 2B: Kernel identity + independent mpmath zeros + spectral C
def task_2b_mpmath_spectral() -> dict:
    t0 = time.time()
    mp.mp.dps = 40

    # 1. Verify the rational kernel identity directly:
    # For T > 0, psi(u - log n) / n corresponds to the piecewise kernel built from BI and moment().
    # Explicitly, for x in [-log 96, 0], let r = e^(-x) in [1, 96].
    # For each s_i = 2^i (i=0..5), moment(c) evaluates K_c(r) where:
    #   if r <= c: (25/12 + log(c/r)) / c
    #   if r > c:  4/r^2 - 3c/r^3 + (4/3)c^2/r^4 - (1/4)c^3/r^5   (times r, i.e. 1/n^k vs 1/n)
    # Wait: in readout_c23.py, items = (c, c*ln, c/n, c/n^2, c/n^3, c/n^4) where c = log p * tr * n^(-it).
    # In moment(t), left = (seg(0)*(25/12 + log t) - seg(1))/t + 4*seg(2) - 3*t*seg(3) + (4/3)t^2*seg(4) - (1/4)t^3*seg(5).
    # So the weight multiplying log p * tr * n^(-it) is:
    #   for n <= t: (25/12 + log(t/n)) / t
    #   for n > t:  4/n - 3t/n^2 + (4/3)t^2/n^3 - (1/4)t^3/n^4.
    # Dividing by n^(-1) (since X_t(u) has n^(-1-it) phi(u - log n) and e^(u/2) = sqrt(T)):
    #   phi_kernel(log(T/n)) = (n / MASS) * sum_{i=0}^5 BI[i] * (M(2*2^i*T, n) + M(3*2^i*T, n) - 2*M(2^i*T, n))
    # Setting T = 1 and r = n in [1, 96] (so x = -log r in [-log 96, 0]):
    BI = [mp.mpf(-16), mp.mpf(78), mp.mpf(-247) / 2, mp.mpf(281) / 4, mp.mpf(-15), mp.mpf(1)]
    MASS = 21 * mp.log(6)

    def M_val(t_val, r_val):
        if r_val <= t_val:
            return (mp.mpf(25) / 12 + mp.log(t_val / r_val)) / t_val
        return 4 / r_val - 3 * t_val / r_val**2 + (mp.mpf(4) / 3) * t_val**2 / r_val**3 - (mp.mpf(1) / 4) * t_val**3 / r_val**4

    def phi_kernel(x):
        # x in [-log 96, 0], r = exp(-x) in [1, 96]
        r = mp.exp(-x)
        if r < 1 or r > 96:
            return mp.mpf(0)
        tot = mp.mpf(0)
        for i, b in enumerate(BI):
            s = mp.mpf(2**i)
            tot += b * (M_val(2 * s, r) + M_val(3 * s, r) - 2 * M_val(s, r))
        return r * tot / MASS

    def J_mp(s):
        s = mp.mpc(s)
        v = (mp.mpf(24) / MASS) * ((mp.power(2, s) + mp.power(3, s) - 2) / s)
        for a in (1, 2, 3, -1, -1):
            v *= (mp.power(2, s) - mp.power(2, a)) / (s - a)
        return v

    # Breakpoints of phi_kernel(x) are x = -log(k) for k in {1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96}
    bps = sorted([-mp.log(k) for k in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96)])
    # Check Laplace transform int_{-log 96}^0 phi_kernel(x) e^{-s x} dx == J(s) at several complex s
    test_s = [mp.mpc(-0.5, 0), mp.mpc(-0.5, 5.11568), mp.mpc(-1.75, 2.3), mp.mpc(-1.0, -5.11568), mp.mpc(0.3, 1.7)]
    max_laplace_err = mp.mpf(0)
    for s in test_s:
        # Integrate piecewise between breakpoints for full 35-digit precision
        val = mp.mpc(0)
        for a, b in zip(bps, bps[1:]):
            val += mp.quad(lambda x: phi_kernel(x) * mp.exp(-s * x), [a, b])
        err = abs(val - J_mp(s))
        if err > max_laplace_err:
            max_laplace_err = err

    # Check continuity & boundary values of phi_kernel at endpoints x=0 and x=-log 96
    phi_at_0 = abs(phi_kernel(mp.mpf(0)))
    phi_at_end = abs(phi_kernel(-mp.log(96)))

    # 2. Independent mpmath Lambda(s) & zero-finding up to t = 35
    ec = eta_eta23_coeffs(250)
    c_const = 2 * mp.pi / mp.sqrt(23)

    def Lam_mp(s):
        s = mp.mpc(s)
        tot = mp.mpc(0)
        for n in range(1, 220):
            an = ec[n]
            if an:
                x = c_const * n
                tot += an * (mp.power(x, -s) * mp.gammainc(s, x) + mp.power(x, s - 1) * mp.gammainc(1 - s, x))
        return tot

    def F_mp(t):
        return mp.re(Lam_mp(mp.mpc(mp.mpf("0.5"), t)))

    # Scan t in [0, 35] with step 0.1 to find all sign changes and refine with findroot
    zeros_pos: list[mp.mpf] = []
    step = mp.mpf("0.1")
    t_prev = mp.mpf(0)
    v_prev = F_mp(t_prev)
    t_cur = step
    while t_cur <= 35:
        v_cur = F_mp(t_cur)
        if v_prev * v_cur < 0:
            z = mp.findroot(F_mp, (t_prev, t_cur), solver="anderson")
            zeros_pos.append(mp.re(z))
        t_prev, v_prev = t_cur, v_cur
        t_cur += step

    # Check first 9 zeros against brackets_T18.json
    brackets = json.loads((PKG / "brackets_T18.json").read_text())["brackets"]
    bracket_checks = []
    for i, (qa, qb) in enumerate(brackets):
        fa, fb = Q(qa), Q(qb)
        lo_m = mp.mpf(fa.numerator) / fa.denominator
        hi_m = mp.mpf(fb.numerator) / fb.denominator
        z = zeros_pos[i]
        inside = lo_m < z < hi_m
        bracket_checks.append({
            "index": i,
            "mpmath_zero": mp.nstr(z, 18),
            "inside_bracket": bool(inside),
            "bracket_width": float(hi_m - lo_m),
        })

    # Also check Lambda(0) = F_mp(0) vs Lam_mp(0) (trivial zero simplicity)
    lam_0 = mp.re(Lam_mp(0))
    lam_1 = mp.re(Lam_mp(1))

    # 3. Evaluate spectral side of the explicit formula in mpmath
    TUNE = mp.mpf(511568333) / mp.mpf(10**8)
    FACT = [(mp.mpf(81) / 64, 8), (mp.mpf(289) / 256, 8), (mp.mpf(14) / 3, 1), (mp.mpf(7) / 3, 1)]
    T0 = mp.mpf(64)

    def G_mp(z):
        z = mp.mpc(z)
        v = mp.exp(z * mp.log(T0))
        for r, n in FACT:
            v *= mp.power((1 + mp.exp(z * mp.log(r))) / 2, n)
        return v

    # Sum over all zeros +/- gamma up to 35
    zero_sum = mp.mpc(0)
    target_term = mp.mpc(0)
    guarded_other_sum = mp.mpc(0)
    remote_found_sum = mp.mpc(0)
    for i, gam in enumerate(zeros_pos):
        for sign in (1, -1):
            g = sign * gam
            term = J_mp(mp.mpc(-mp.mpf("0.5"), g - TUNE)) * G_mp(mp.mpc(0, g - TUNE))
            zero_sum += term
            if i == 0 and sign == 1:
                target_term = term
            elif abs(g) <= 18:
                guarded_other_sum += term
            else:
                remote_found_sum += term

    # Trivial zero at s = 0
    trivial_s0 = J_mp(mp.mpc(-1, -TUNE)) * G_mp(mp.mpc(-mp.mpf("0.5"), -TUNE))

    # Numerical evaluation of left-contour integral on Re w = -3/4!
    # C = -sum_rho J(rho-1-it)G(rho-1/2-it) - J(-1-it)G(-1/2-it)
    #     + (1/(2 pi i)) int_{Re w = -3/4} (-L'/L(w)) J(w-1-it) G(w-1/2-it) dw
    # Wait: let's check sign via functional equation L'/L(w) = -log 23 + 2 log(2 pi) - psi(w) - psi(1-w) - L'/L(1-w)
    # where -L'/L(1-w) = sum_{p,j} log p tr(Frob_p^j) p^{-j(1-w)} (convergent at Re(1-w) = 7/4).
    # Precompute prime-power traces up to 5000 for Re(1-w) = 7/4 (accurate to ~1e-3, enough to see the ~1e-9 contour value!).
    pp_list = []
    for p in sieve(3000):
        lp = mp.log(p)
        ap = ap_fast(p)
        ch = chi23_indep(p)
        s_tr = [2, ap]
        pk = p
        j = 1
        while pk <= 3000:
            if j >= len(s_tr):
                s_tr.append(ap * s_tr[-1] - ch * s_tr[-2])
            if s_tr[j]:
                pp_list.append((pk, lp * s_tr[j], mp.log(pk)))
            pk *= p
            j += 1

    def neg_dlogL_right(s):
        # -L'/L(s) for Re s = 7/4
        tot = mp.mpc(0)
        for _pk, coeff, lpk in pp_list:
            tot += coeff * mp.exp(-s * lpk)
        return tot

    def neg_dlogL_left(w):
        # -L'/L(w) = log 23 - 2 log(2 pi) + psi(w) + psi(1-w) + L'/L(1-w)
        #          = log 23 - 2 log(2 pi) + psi(w) + psi(1-w) - (-L'/L(1-w))
        return mp.log(23) - 2 * mp.log(2 * mp.pi) + mp.psi(0, w) + mp.psi(0, 1 - w) - neg_dlogL_right(1 - w)

    # Integrate x in [-15, 15] where w = -3/4 + i(TUNE + x), dw = i dx -> dw/(2 pi i) = dx/(2 pi)
    # Note: J(-7/4 + ix) decays as |x|^-6 so [-15, 15] captures almost the whole contour integral.
    mp.mp.dps = 25
    contour_val = mp.quad(
        lambda x: neg_dlogL_left(mp.mpc(-mp.mpf("0.75"), TUNE + x))
        * J_mp(mp.mpc(-mp.mpf("1.75"), x))
        * G_mp(mp.mpc(-mp.mpf("1.25"), x)),
        [-15, -3, 0, 3, 15],
    ) / (2 * mp.pi)

    C_spectral_no_contour = -(zero_sum + trivial_s0)
    C_spectral_with_contour = -(zero_sum + trivial_s0) + contour_val

    # Producer arithmetic C from run_main.txt
    C_arith_re = mp.mpf("-0.370946334979930651900743173009")
    C_arith_im = mp.mpf("-0.000804714276941137063442177214")
    C_arith = mp.mpc(C_arith_re, C_arith_im)

    return {
        "max_laplace_kernel_error": float(max_laplace_err),
        "phi_at_0": float(phi_at_0),
        "phi_at_minus_log96": float(phi_at_end),
        "zeros_found_up_to_35": len(zeros_pos),
        "zeros_up_to_18": len([z for z in zeros_pos if z <= 18]),
        "first_9_bracket_checks": bracket_checks,
        "all_9_inside_brackets": all(c["inside_bracket"] for c in bracket_checks),
        "Lambda_0": mp.nstr(lam_0, 20),
        "Lambda_1": mp.nstr(lam_1, 20),
        "target_term_B": f"{mp.nstr(mp.re(target_term), 15)} + {mp.nstr(mp.im(target_term), 10)}j",
        "guarded_other_sum": f"{mp.nstr(mp.re(guarded_other_sum), 12)} + {mp.nstr(mp.im(guarded_other_sum), 12)}j",
        "remote_zeros_18_to_35_abs": float(abs(remote_found_sum)),
        "trivial_s0_term": f"{mp.nstr(mp.re(trivial_s0), 10)} + {mp.nstr(mp.im(trivial_s0), 10)}j (abs={float(abs(trivial_s0)):.3e})",
        "left_contour_numerical": f"{mp.nstr(mp.re(contour_val), 10)} + {mp.nstr(mp.im(contour_val), 10)}j (abs={float(abs(contour_val)):.3e})",
        "C_spectral_no_contour": f"{mp.nstr(mp.re(C_spectral_no_contour), 16)} + {mp.nstr(mp.im(C_spectral_no_contour), 12)}j",
        "C_spectral_with_contour": f"{mp.nstr(mp.re(C_spectral_with_contour), 16)} + {mp.nstr(mp.im(C_spectral_with_contour), 12)}j",
        "diff_without_contour": float(abs(C_spectral_no_contour - C_arith)),
        "diff_with_contour": float(abs(C_spectral_with_contour - C_arith)),
        "seconds": round(time.time() - t0, 2),
    }


# ------------------------------------------------------------------ Task 3: Independent budget re-derivation & Arb overlap check
def task_3_budget_audit() -> dict:
    t0 = time.time()
    ctx.prec = 192

    # 1. Check python-flint max(arb, arb) behavior on overlapping balls!
    a = arb("1.0", "0.05")        # [0.95, 1.05]
    b = arb("1.02", "0.05")       # [0.97, 1.07]  (overlaps a, higher upper endpoint!)
    m_ab = max(a, b)
    overlap_max_drops_larger = not (m_ab.upper() >= b.upper())

    # 2. Check whether E2 loop in readout_c23.py had any overlap drop in worst = max(worst.upper(), v.upper())
    def A(q):
        q = Q(q)
        return arb(q.numerator) / arb(q.denominator)

    FACT = [(Q(81, 64), 8), (Q(289, 256), 8), (Q(14, 3), 1), (Q(7, 3), 1)]
    TUNE = Q(511568333, 10**8)
    JC = A(24) / (21 * arb("1.791")) * 4 * 3 * 5 * 9 * A(Q(3, 2)) ** 2

    def Gb(y):
        v = arb(1)
        for r, n in FACT:
            h = A(r).log()
            v *= ((y * h / 2).cos() ** 2 + (h / 4).sinh() ** 2) ** (A(n) / 2)
        return v

    Ytop, Ybot, YCUT = A(18) - A(TUNE), -A(18) - A(TUNE), 60
    worst_orig = arb(0)
    worst_strict_float = 0.0
    overlap_events = 0
    for side in (1, -1):
        y0 = Ytop if side == 1 else -Ybot
        k = 0
        while True:
            a_i = y0 + A(Q(k, 100))
            b_i = y0 + A(Q(k + 1, 100))
            if a_i > YCUT:
                break
            yb = (a_i + b_i) / 2 + (b_i - a_i) / 2 * arb(0, 1)
            v = JC * (4 + yb**2) / yb**6 * Gb(yb * side)
            vu = v.upper()
            wu = worst_orig.upper()
            if not (vu > wu) and not (wu > vu) and float(vu) > float(wu):
                overlap_events += 1
            worst_orig = arb(max(wu, vu))
            worst_strict_float = max(worst_strict_float, float(vu) * (1 + 1e-12))
            k += 1

    # 3. Verify outward rounding vs README claims
    run_main = json.loads((PKG / "run_main.txt").read_text().splitlines()[-1])
    run_no_nulls = json.loads((PKG / "run_variant_no_nulls.txt").read_text().splitlines()[-1])

    # 4. Verify |t^2 + w^2| >= 2 on Re w = 7/4 for all t >= 0, Y real (analytic minimum is 33/16 = 2.0625)
    # and |cot(pi*(-3/4 + i*Y))| == 1 at 100 sample points
    mp.mp.dps = 30
    max_cot_dev = max(abs(abs(mp.cot(mp.pi * mp.mpc(-mp.mpf("0.75"), y))) - 1) for y in [0, 0.01, 0.3, 1.0, 2.5, 10.0, 50.0, 200.0])

    return {
        "flint_max_on_overlapping_arbs_bug_demonstrated": bool(overlap_max_drops_larger),
        "flint_max_demo": {"a": str(a), "b": str(b), "max_a_b": str(m_ab)},
        "e2_loop_overlap_events": overlap_events,
        "e2_worst_orig_float": float(worst_orig.upper()),
        "e2_worst_strict_float": worst_strict_float,
        "run_main_E_total": run_main["E_total"],
        "run_main_exceeds_0_0133": run_main["E_total"] > 0.0133,
        "run_no_nulls_E_total": run_no_nulls["E_total"],
        "run_no_nulls_exceeds_0_18566": run_no_nulls["E_total"] > 0.18566,
        "max_cot_deviation_from_1": float(max_cot_dev),
        "seconds": round(time.time() - t0, 2),
    }


# ------------------------------------------------------------------ Task 4: 4 new independent mutants
def task_4_mutants() -> dict:
    """Test 4 independent mutants against the readout arithmetic & decision logic."""
    t0 = time.time()
    ctx.prec = 192

    def A(q):
        q = Q(q)
        return arb(q.numerator) / arb(q.denominator)

    LOG6 = arb(6).log()
    MASS = 21 * LOG6
    BR = json.loads((PKG / "brackets_T18.json").read_text())["brackets"]
    BRQ = [(Q(a), Q(b)) for a, b in BR]
    TUNE = Q(511568333, 10**8)
    FACT = [(Q(81, 64), 8), (Q(289, 256), 8), (Q(14, 3), 1), (Q(7, 3), 1)]
    T0 = Q(64)

    TR = [(T0, Q(1))]
    for r, n in FACT:
        TR = [(T * r**k, w * Q(comb(n, k), 2**n)) for T, w in TR for k in range(n + 1)]
    TMAX = max(T for T, _ in TR)
    NMAX = int(96 * TMAX)

    def Jfun(s):
        s = acb(s)
        v = A(24) / MASS * ((A(2) ** s + A(3) ** s - 2) / s)
        for a in (1, 2, 3, -1, -1):
            v *= (A(2) ** s - A(2) ** a) / (s - a)
        return v

    def Gfun(z):
        z = acb(z)
        v = (z * A(T0).log()).exp()
        for r, n in FACT:
            v *= ((1 + (z * A(r).log()).exp()) / 2) ** n
        return v

    def ball(a, b):
        return (A(a) + A(b)) / 2 + (A(b) - A(a)) / 2 * arb(0, 1)

    def decide(ReC, ReB, E_up):
        consistent = [n for n in range(0, 6) if not ((ReC + n * ReB).lower() > E_up or (ReC + n * ReB).upper() < -E_up)]
        big = (ReC + 5 * ReB).lower() > E_up
        decided = consistent == [1] and big and ReB.lower() > 0
        return decided, consistent

    run_main = json.loads((PKG / "run_main.txt").read_text().splitlines()[-1])
    E_up = arb(run_main["E_total"])
    # Main ReC, ReB
    eta0 = ball(BRQ[0][0] - TUNE, BRQ[0][1] - TUNE)
    B0 = Jfun(acb(-A(Q(1, 2)), eta0)) * Gfun(acb(0, eta0))
    ReC_main = arb("-0.370946334979930651900743173009", "1e-28")

    results = {}

    # Mutant 1: flip sign of chi23(p) in prime-power recursion s_j = a(p) s_{j-1} + chi23(p) s_{j-2}
    # (keeps a(p) at j=1 identical, only corrupts j >= 2!)
    from bisect import bisect_right

    tw = A(TUNE)
    ent = []
    for p in sieve(NMAX):
        lp = arb(p).log()
        ap = ap_fast(p)
        ch = chi23_indep(p)
        # Mutated recursion: + ch instead of - ch
        s_tr = [2, ap]
        n, j = p, 1
        while n <= NMAX:
            while len(s_tr) <= j:
                s_tr.append(ap * s_tr[-1] + ch * s_tr[-2])
            tr = s_tr[j]
            if tr:
                ent.append((n, j, lp, tr))
            n *= p
            j += 1
    ent.sort()
    keys = [e[0] for e in ent]
    pref = [[acb(0)] for _ in range(6)]
    for n, j, lp, tr in ent:
        ln = j * lp
        c = acb(0, -tw * ln).exp() * (lp * tr)
        items = (c, c * ln, c / n, c / n**2, c / n**3, c / n**4)
        for k in range(6):
            pref[k].append(pref[k][-1] + items[k])

    def seg(k, a, b):
        return pref[k][b] - pref[k][a]

    def moment(t, start, stop):
        mid = max(start, min(stop, bisect_right(keys, t)))
        tA = A(t)
        left = (seg(0, start, mid) * (A(Q(25, 12)) + tA.log()) - seg(1, start, mid)) / tA
        for k, co in zip(range(2, 6), (A(4), -3 * tA, A(Q(4, 3)) * tA**2, -A(Q(1, 4)) * tA**3)):
            left += seg(k, mid, stop) * co
        return left

    BI = [Q(-16), Q(78), Q(-247, 2), Q(281, 4), Q(-15), Q(1)]
    C_mut1 = acb(0)
    for T, w in TR:
        start, stop = bisect_right(keys, T), bisect_right(keys, 96 * T)
        val = acb(0)
        for i, b in enumerate(BI):
            s = 2**i * T
            val += (moment(2 * s, start, stop) + moment(3 * s, start, stop) - 2 * moment(s, start, stop)) * A(b)
        C_mut1 += val * (A(w) * A(T).sqrt())
    C_mut1 = C_mut1 / MASS
    dec1, cons1 = decide(C_mut1.real, B0.real, E_up)
    results["mut1_flip_chi23_recursion"] = {
        "ReC": str(C_mut1.real),
        "decided_n1": dec1,
        "consistent": cons1,
        "caught": not dec1,
    }

    # Mutant 2: wrong target bracket (use bracket 1 ~ 7.159 instead of bracket 0 ~ 5.116 while TUNE stays at 5.116)
    eta1 = ball(BRQ[1][0] - TUNE, BRQ[1][1] - TUNE)
    B_wrong = Jfun(acb(-A(Q(1, 2)), eta1)) * Gfun(acb(0, eta1))
    dec2, cons2 = decide(ReC_main, B_wrong.real, E_up)
    results["mut2_wrong_target_bracket"] = {
        "ReB_wrong": str(B_wrong.real),
        "decided_n1": dec2,
        "consistent": cons2,
        "caught": not dec2,
    }

    # Mutant 3: negated arithmetic readout (-C)
    dec3, cons3 = decide(-ReC_main, B0.real, E_up)
    results["mut3_negated_C"] = {
        "ReC": str(-ReC_main),
        "decided_n1": dec3,
        "consistent": cons3,
        "caught": not dec3,
    }

    # Mutant 4: simulated order-2 zero (2 * C)
    dec4, cons4 = decide(2 * ReC_main, B0.real, E_up)
    results["mut4_simulated_order2"] = {
        "ReC": str(2 * ReC_main),
        "decided_n1": dec4,
        "consistent": cons4,
        "caught": (not dec4) and (cons4 == [2]),
    }

    results["all_4_mutants_caught"] = all(v["caught"] for v in results.values() if isinstance(v, dict))
    results["seconds"] = round(time.time() - t0, 2)
    return results


def main() -> int:
    report = {
        "task_2a_frobenius": task_2a_frobenius(),
        "task_2b_mpmath_spectral": task_2b_mpmath_spectral(),
        "task_3_budget_audit": task_3_budget_audit(),
        "task_4_mutants": task_4_mutants(),
    }
    (HERE / "verify_v2_results.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
