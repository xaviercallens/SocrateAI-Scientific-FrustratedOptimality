#!/usr/bin/env python3
"""Independent verifier script for Step 2 of F49 audit.

Does NOT import any producer module. Uses exact Python Fractions, FLINT fmpz_poly
for exact integer convolution (cross-checked against pure-Python convolution),
and python-flint Arb/Acb ball arithmetic at 256-bit precision.
"""

from __future__ import annotations

import math
from fractions import Fraction
import flint


def taylor_rat_quad(num_coeffs: list[Fraction], den_coeffs: list[Fraction], max_n: int) -> list[Fraction]:
    """Exact Taylor coefficients r[0..max_n] of (p0 + p1 x + p2 x^2) / (1 + q1 x + q2 x^2)."""
    assert den_coeffs[0] == Fraction(1)
    p0, p1, p2 = num_coeffs
    _, q1, q2 = den_coeffs
    r: list[Fraction] = []
    for n in range(max_n + 1):
        val = p0 if n == 0 else (p1 if n == 1 else (p2 if n == 2 else Fraction(0)))
        if n >= 1:
            val -= q1 * r[n - 1]
        if n >= 2:
            val -= q2 * r[n - 2]
        r.append(val)
    return r


def check_step2_coefficients() -> None:
    print("=== 2.1 Exact rational Taylor coefficients (n = 0..12) ===")
    max_n = 12

    # f_2(z) = (1 - 2z)(1 - 4z) / ((1 - 8z)(1 - z)) = (1 - 6z + 8z^2) / (1 - 9z + 8z^2)
    f2_series = taylor_rat_quad(
        [Fraction(1), Fraction(-6), Fraction(8)],
        [Fraction(1), Fraction(-9), Fraction(8)],
        max_n,
    )
    f2_closed = [Fraction(1)] + [Fraction(3 * (8**n - 1), 7) for n in range(1, max_n + 1)]
    assert f2_series == f2_closed, f"f_2 mismatch: {f2_series} vs {f2_closed}"
    assert all(c > 0 for c in f2_series[1:]), "f_2 positivity failed"
    print("f_2(z) n=0..12 exact match: PASS")
    for n, c in enumerate(f2_series):
        print(f"  [z^{n:2d}] f_2 = {c}")

    for p in (3, 7):
        # g_p(y) = (1 - y)(1 + p^2 y) / ((1 + y)(1 - p^2 y))
        #        = (1 + (p^2 - 1)y - p^2 y^2) / (1 - (p^2 - 1)y - p^2 y^2)
        p2 = p * p
        gp_series = taylor_rat_quad(
            [Fraction(1), Fraction(p2 - 1), Fraction(-p2)],
            [Fraction(1), Fraction(-(p2 - 1)), Fraction(-p2)],
            max_n,
        )
        gp_closed = [Fraction(1)] + [
            Fraction(2 * (p2 - 1) * (p ** (2 * n) - ((-1) ** n)), p2 + 1)
            for n in range(1, max_n + 1)
        ]
        assert gp_series == gp_closed, f"g_{p} mismatch: {gp_series} vs {gp_closed}"
        assert all(c > 0 for c in gp_series[1:]), f"g_{p} positivity failed"
        print(f"g_{p}(y) n=0..12 exact match: PASS")
        for n, c in enumerate(gp_series):
            print(f"  [y^{n:2d}] g_{p} = {c}")
    print()


def L_chi4_acb(s: flint.acb) -> flint.acb:
    """L(s, chi_{-4}) = 4^{-s} (zeta(s, 1/4) - zeta(s, 3/4)) in Acb ball arithmetic."""
    q1 = flint.acb(1) / flint.acb(4)
    q3 = flint.acb(3) / flint.acb(4)
    return (flint.acb(4) ** (-s)) * (s.zeta(q1) - s.zeta(q3))


def M_closed_arb(sigma: flint.arb) -> flint.arb:
    """Closed form of M(sigma) in Arb ball arithmetic."""
    s = flint.acb(sigma)
    two = flint.acb(2)
    num = (
        (1 - two ** (1 - s))
        * ((1 - two ** (2 - s)) ** 2)
        * (s - 2).zeta()
        * L_chi4_acb(s)
    )
    den = (
        (1 - two ** (3 - s))
        * ((1 - two ** (-s)) ** 2)
        * L_chi4_acb(s - 2)
        * s.zeta()
    )
    res = num / den
    assert res.imag.contains(0)
    return res.real


def sieve_primes_3mod4(limit: int) -> list[int]:
    """Simple odd-only sieve of Eratosthenes returning all primes p <= limit with p == 3 (mod 4)."""
    is_prime = bytearray(b"\x01") * (limit + 1)
    is_prime[0] = 0
    is_prime[1] = 0
    for k in range(4, limit + 1, 2):
        is_prime[k] = 0
    r = math.isqrt(limit)
    for p in range(3, r + 1, 2):
        if is_prime[p]:
            step = 2 * p
            start = p * p
            is_prime[start : limit + 1 : step] = b"\x00" * (((limit - start) // step) + 1)
    return [p for p in range(3, limit + 1, 4) if is_prime[p]]


def euler_tail_log_upper(sigma: flint.arb, P: int) -> flint.arb:
    """Rigorous elementary upper bound on log R_P(sigma) = sum_{p > P, p=3(4)} log g_p(p^{-sigma}).

    For p > P >= 13 with p == 3 (mod 4), p is coprime to 2*3*5*7*11*13 = 30030 and == 3 (mod 4),
    so p lies in one of phi(30030)/2 = 2880 residue classes modulo 60060.
    For each class, the smallest m_r > P satisfies:
      sum_{j>=0} (m_r + 60060 j)^{2-sigma} <= P^{2-sigma} + P^{3-sigma} / (60060 * (sigma - 3)).
    Summing over all 2880 classes (2880 / 60060 = 48 / 1001) and using
      log g_p(p^{-sigma}) < g_p(p^{-sigma}) - 1 < 2 * p^{2-sigma} / (1 - P^{2-sigma})
    yields a completely elementary upper bound on log R_P(sigma).
    """
    assert P >= 13
    P_arb = flint.arb(P)
    prime_sum_upper = flint.arb(2880) * (P_arb ** (2 - sigma)) + (
        flint.arb(48) / flint.arb(1001)
    ) * (P_arb ** (3 - sigma)) / (sigma - 3)
    return flint.arb(2) * prime_sum_upper / (1 - P_arb ** (2 - sigma))


def M_euler_product_arb(sigma: flint.arb, primes_3mod4: list[int], P: int) -> tuple[flint.arb, flint.arb]:
    """Compute truncated Euler product M_P(sigma) and rigorous enclosure [M_P, M_P * exp(log_tail_upper)]."""
    two = flint.arb(2)
    z = two ** (-sigma)
    prod = (1 - 2 * z) * (1 - 4 * z) / ((1 - 8 * z) * (1 - z))
    for p in primes_3mod4:
        pa = flint.arb(p)
        y = pa ** (-sigma)
        p2y = (pa * pa) * y
        prod *= (1 - y) * (1 + p2y) / ((1 + y) * (1 - p2y))
    log_tail_ub = euler_tail_log_upper(sigma, P)
    tail_factor_enclosure = flint.arb(1).union(log_tail_ub.exp())
    return prod, prod * tail_factor_enclosure


def check_step2_majorant_and_root() -> None:
    flint.ctx.prec = 256
    P = 2_000_000
    print(f"=== 2.2 Majorant M(sigma): closed form vs Euler product (P = {P}) ===")
    primes_3mod4 = sieve_primes_3mod4(P)
    print(f"Count of primes p <= {P} with p == 3 (mod 4): {len(primes_3mod4)}")

    test_sigmas = [
        ("3.2", flint.arb(flint.fmpq(16, 5))),
        ("3.47141", flint.arb(flint.fmpq(347141, 100000))),
        ("3.5", flint.arb(flint.fmpq(7, 2))),
        ("4", flint.arb(4)),
        ("6", flint.arb(6)),
    ]

    for label, sig in test_sigmas:
        m_closed = M_closed_arb(sig)
        m_trunc, m_encl = M_euler_product_arb(sig, primes_3mod4, P)
        log_ub = euler_tail_log_upper(sig, P)
        tail_mult_ub = log_ub.exp() - 1
        actual_rel_diff = (m_closed - m_trunc) / m_trunc
        enclosed = m_encl.overlaps(m_closed) and (m_trunc < m_closed) and (m_closed < m_trunc * log_ub.exp())
        assert enclosed, f"Enclosure failed at sigma={label}!"
        print(f"sigma = {label}:")
        print(f"  M_closed(sigma)      = {m_closed.str(30)}")
        print(f"  M_Euler_P(sigma)     = {m_trunc.str(30)}")
        print(f"  actual (M - M_P)/M_P = {actual_rel_diff.str(10)}")
        print(f"  rigorous tail bound  = 0 < (M - M_P)/M_P <= {tail_mult_ub.str(10)}")
        print(f"  certified M in [M_P, M_P * (1 + tail_ub)]: PASS")
    print()

    print("=== 2.3 Root sigma* of M(sigma) = 4 ===")
    lo_claim = flint.arb(flint.fmpq(34714099284605, 10**13))
    hi_claim = flint.arb(flint.fmpq(34714099284611, 10**13))
    m_lo = M_closed_arb(lo_claim)
    m_hi = M_closed_arb(hi_claim)
    print(f"M(3.4714099284605) = {m_lo.str(30)}  (> 4: {bool(m_lo > 4)})")
    print(f"M(3.4714099284611) = {m_hi.str(30)}  (< 4: {bool(m_hi < 4)})")
    assert m_lo > 4 and m_hi < 4, "Producer interval for sigma* did not bracket M=4!"

    # Refine sigma* to ~45 decimal digits by exact rational bisection
    a = Fraction(34, 10)
    b = Fraction(35, 10)
    for _ in range(160):
        mid = (a + b) / 2
        m_mid = M_closed_arb(flint.arb(flint.fmpq(mid.numerator, mid.denominator)))
        if m_mid > 4:
            a = mid
        elif m_mid < 4:
            b = mid
        else:
            break
    sig_star_ball = flint.arb(flint.fmpq(a.numerator, a.denominator)).union(
        flint.arb(flint.fmpq(b.numerator, b.denominator)),
    )
    print(f"Refined certified sigma* = {sig_star_ball.str(40)}")
    print(f"Producer bracket [3.4714099284605, 3.4714099284611] contains sigma*: PASS")
    print()


def F_zeta_L_arb(s_int: int) -> flint.arb:
    """F(s) = -16(1 - 2^{3-s}) L(s,chi) zeta(s-2) + 4(1 - 2^{1-s}) zeta(s) L(s-2,chi)."""
    s = flint.acb(s_int)
    two = flint.acb(2)
    term1 = -flint.acb(16) * (1 - two ** (3 - s)) * L_chi4_acb(s) * (s - 2).zeta()
    term2 = flint.acb(4) * (1 - two ** (1 - s)) * s.zeta() * L_chi4_acb(s - 2)
    val = term1 + term2
    assert val.imag.contains(0)
    return val.real


def r6_pure_python_conv(limit: int) -> list[int]:
    """Compute r_6(0..limit) purely via 1D integer array convolutions r1 -> r2 -> r3 -> r6 = r3 * r3 (or *r1)."""
    r1_sparse: list[tuple[int, int]] = [(0, 1)]
    k = 1
    while k * k <= limit:
        r1_sparse.append((k * k, 2))
        k += 1

    cur = [0] * (limit + 1)
    cur[0] = 1
    for _ in range(6):
        nxt = [0] * (limit + 1)
        for sq, mult in r1_sparse:
            for m in range(limit - sq + 1):
                nxt[m + sq] += mult * cur[m]
        cur = nxt
    return cur


def r6_flint_poly_conv(limit: int) -> list[int]:
    """Compute r_6(0..limit) via exact polynomial convolution (theta(x))^6 mod x^{limit+1}."""
    coeffs = [0] * (limit + 1)
    coeffs[0] = 1
    k = 1
    while k * k <= limit:
        coeffs[k * k] = 2
        k += 1
    p1 = flint.fmpz_poly(coeffs)
    p2 = p1.mul_low(p1, limit + 1)
    p3 = p2.mul_low(p1, limit + 1)
    p6 = p3.mul_low(p3, limit + 1)
    return [int(p6[n]) for n in range(limit + 1)]


def direct_sum_tail_bound(s_int: int, N: int) -> flint.arb:
    """Rigorous upper bound on sum_{n > N} r_6(n) n^{-s} via 6-ball volume packing + Abel summation.

    S(x) <= (pi^3 / 6) * (sqrt(x) + sqrt(6)/2)^6.
    Expand (sqrt(x) + c)^6 = sum_{j=0}^6 binom(6,j) c^{6-j} x^{j/2};
    integral_N^infty s * x^{j/2 - s - 1} dx = s * N^{j/2 - s} / (s - j/2) for s > 3.
    """
    pi = flint.arb.pi()
    c = flint.arb(6).sqrt() / 2
    vol6 = (pi**3) / 6
    s_arb = flint.arb(s_int)
    N_arb = flint.arb(N)
    total = flint.arb(0)
    for j in range(7):
        binom = math.comb(6, j)
        exponent = s_arb - flint.arb(j) / 2
        term = flint.arb(binom) * (c ** (6 - j)) * s_arb * (N_arb ** (-exponent)) / exponent
        total += term
    return vol6 * total


def check_step2_F_values() -> None:
    flint.ctx.prec = 256
    N_py = 25_000
    N_big = 200_000
    print(f"=== 2.4 F(5) and F(9): zeta/L formula vs direct sum with convolution r_6(n) ===")
    r6_py = r6_pure_python_conv(N_py)
    r6_big = r6_flint_poly_conv(N_big)
    assert r6_py == r6_big[: N_py + 1], "Pure-Python convolution and FLINT polynomial convolution differed!"
    print(f"Pure-Python 6-fold convolution matches FLINT polynomial convolution for all n <= {N_py}: PASS")
    print(f"Sample r_6(1..8) = {r6_py[1:9]}")

    for s_int in (5, 9):
        f_formula = F_zeta_L_arb(s_int)
        partial = flint.arb(0)
        for n in range(1, N_big + 1):
            term = flint.arb(r6_big[n]) * (flint.arb(n) ** (-s_int))
            if n & 1:
                partial -= term
            else:
                partial += term
        tail_ub = direct_sum_tail_bound(s_int, N_big)
        abs_diff = abs(f_formula - partial)
        assert abs_diff <= tail_ub, f"F({s_int}) difference exceeded rigorous tail bound!"
        print(f"F({s_int}):")
        print(f"  zeta/L formula       = {f_formula.str(35)}")
        print(f"  direct sum (N={N_big}) = {partial.str(35)}")
        print(f"  |formula - partial|  = {abs_diff.str(10)}")
        print(f"  rigorous tail bound  = {tail_ub.str(10)}")
        print(f"  certified |formula - partial| <= tail_ub: PASS")
    print()


if __name__ == "__main__":
    check_step2_coefficients()
    check_step2_majorant_and_root()
    check_step2_F_values()
