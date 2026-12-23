#!/usr/bin/env python3
"""Independent 60-digit radix-10 Decimal cross-check (pure Python stdlib `decimal`,
completely independent of binary IEEE-754 f64 and `frustopt::interval::Iv`) of
every interval printed by `cert_check_g` (PI, C2 tail_ref/lower_ref/tail_s1/lower_s1,
and full slack = tail(s1) + NS(s1) + E(s1, s2)) for:
  - W3: e8 on [4.4475, 4.4525] (M=13, N=20000)
  - W2: cb2dshift on [2.0475, 2.0525] and [1.9950, 2.0050] (M=13, N=20000)
"""
from decimal import Decimal, getcontext
import math
import sys

getcontext().prec = 65

PRIMES_13 = [2, 3, 5, 7, 11, 13]


def dec_pi() -> Decimal:
    # Machin's formula: pi = 16 atan(1/5) - 4 atan(1/239) to 65 decimal digits
    def atan_inv(m: int) -> Decimal:
        inv_m = Decimal(1) / Decimal(m)
        inv_m2 = inv_m * inv_m
        term = inv_m
        total = term
        k = 1
        eps = Decimal("1e-63")
        while abs(term) > eps:
            term = -term * inv_m2
            k += 2
            total += term / Decimal(k)
        return total

    return Decimal(16) * atan_inv(5) - Decimal(4) * atan_inv(239)


def dec_zeta3() -> Decimal:
    # Amdeberhan-Zeilberger fast series:
    # zeta(3) = (1/64) * sum_{k>=0} (-1)^k (205 k^2 + 250 k + 77) (k!)^10 / ((2k+1)!)^5
    total = Decimal(0)
    num_fact = 1
    den_fact = 1
    for k in range(35):
        if k > 0:
            num_fact *= k
            den_fact *= (2 * k) * (2 * k + 1)
        poly = 205 * k * k + 250 * k + 77
        term = Decimal(poly) * (Decimal(num_fact) ** 10) / (Decimal(den_fact) ** 5)
        if k % 2 == 1:
            term = -term
        total += term
        if abs(term) < Decimal("1e-63"):
            break
    return total / Decimal(64)


PI = dec_pi()
ZETA3 = dec_zeta3()


def dpow(base: Decimal, exp: Decimal) -> Decimal:
    return (base.ln() * exp).exp()


def is_13_smooth(n: int) -> bool:
    r = n
    for p in PRIMES_13:
        while r % p == 0:
            r //= p
    return r == 1


def coefs_e8(n_max: int) -> list[int]:
    m_max = n_max // 2
    sig3 = [0] * (m_max + 1)
    for d in range(1, m_max + 1):
        d3 = d * d * d
        for mult in range(d, m_max + 1, d):
            sig3[mult] += d3
    a = [0] * (n_max + 1)
    for m in range(1, m_max + 1):
        a[2 * m] = 240 * sig3[m]
    return a


def coefs_cb2dshift(n_max: int) -> list[int]:
    r2 = [0] * (n_max + 1)
    lim = math.isqrt(n_max) + 1
    for x in range(-lim, lim + 1):
        x2 = x * x
        if x2 > n_max:
            continue
        for y in range(-lim, lim + 1):
            n = x2 + y * y
            if 0 < n <= n_max:
                r2[n] += 1
    a = [0] * (n_max + 1)
    for n in range(1, n_max + 1):
        if r2[n]:
            a[n] = -3 * r2[n] if (n % 2 == 0) else r2[n]
    return a


def tail_upper_e8(sig: Decimal, n_max: int) -> Decimal:
    m0 = Decimal(n_max // 2)
    return Decimal(240) * dpow(Decimal(2), -sig) * ZETA3 * dpow(m0, Decimal(4) - sig) / (sig - Decimal(4))


def lower_c2_e8(sig: Decimal, n_max: int, a_2n: list[int]) -> Decimal:
    s_exact = sum(
        (Decimal(abs(a_2n[n])) * dpow(Decimal(n), -sig) for n in range(n_max + 1, 2 * n_max + 1) if a_2n[n]),
        Decimal(0),
    )
    n1 = Decimal(n_max + 1)
    beyond = Decimal(240) * dpow(Decimal(2), -sig) * dpow(n1, Decimal(4) - sig) / (sig - Decimal(4))
    return s_exact + beyond


def tail_upper_cb2dshift(sig: Decimal, n_max: int) -> Decimal:
    r = Decimal(n_max).sqrt()
    h = Decimal(2).sqrt() / Decimal(2)
    rmh = r - h
    two_s = Decimal(2) * sig
    return Decimal(3) * dpow(r / rmh, two_s) * Decimal(2) * PI * dpow(rmh, Decimal(2) - two_s) / (two_s - Decimal(2))


def lower_c2_cb2dshift(sig: Decimal, n_max: int) -> Decimal:
    two_n = 2 * n_max
    r2 = [0] * (two_n + 1)
    lim = math.isqrt(two_n) + 1
    for x in range(-lim, lim + 1):
        x2 = x * x
        if x2 > two_n:
            continue
        for y in range(-lim, lim + 1):
            n = x2 + y * y
            if n_max < n <= two_n:
                r2[n] += 1
    s_exact = sum(
        (Decimal(3 * r2[n]) * dpow(Decimal(n), -sig) for n in range(n_max + 1, two_n + 1) if r2[n]),
        Decimal(0),
    )
    h = Decimal(2).sqrt() / Decimal(2)
    u0 = Decimal(two_n).sqrt() + Decimal(2) * h
    two_s = Decimal(2) * sig
    t1 = dpow(u0, Decimal(2) - two_s) / (two_s - Decimal(2))
    t2 = h * dpow(u0, Decimal(1) - two_s) / (two_s - Decimal(1))
    return s_exact + Decimal(3) * (Decimal(2) * PI * (t1 - t2))


def slack_exact(a: list[int], n_max: int, s1_str: str, s2_str: str, tail_fn) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    s1 = Decimal(s1_str)
    s2 = Decimal(s2_str)
    hw = (s2 - s1) / Decimal(2)
    ns = Decimal(0)
    e = Decimal(0)
    for n in range(1, n_max + 1):
        if a[n] == 0:
            continue
        aa = Decimal(abs(a[n]))
        npw = Decimal(1) if n == 1 else dpow(Decimal(n), -s1)
        if is_13_smooth(n):
            if n > 1:
                e += aa * npw * Decimal(n).ln() * hw
        else:
            ns += aa * npw
    t_s1 = tail_fn(s1, n_max)
    return t_s1, ns, e, t_s1 + ns + e


def check_ball(name: str, true_val: Decimal, mid_str: str, rad_str: str) -> None:
    mid = Decimal(mid_str)
    rad = Decimal(rad_str)
    s_clean = mid_str.lstrip("+-")
    if "e" in s_clean or "E" in s_clean:
        mant, exp = s_clean.lower().split("e")
        dec = len(mant.split(".")[1]) if "." in mant else 0
        print_half_ulp = Decimal("0.5") * (Decimal(10) ** (int(exp) - dec))
    else:
        dec = len(s_clean.split(".")[1]) if "." in s_clean else 0
        print_half_ulp = Decimal("0.5") * (Decimal(10) ** (-dec))
    diff = abs(true_val - mid)
    tol = rad + print_half_ulp
    ok = diff <= tol
    print(
        f"{name}: 60d_dec={true_val:.18g} | printed=[{mid_str} +/- {rad_str}] "
        f"| |diff|={diff:.3e} <= rad+0.5ulp_print={tol:.3e} -> {'PASS' if ok else 'FAIL'}"
    )
    if not ok:
        sys.exit(1)


def main() -> None:
    n_max = 20000
    print("=== Independent 65-digit radix-10 Decimal cross-check of W3 and W2 intervals ===")
    check_ball("PI", PI, "3.141592653589793", "4.44e-16")

    a_e8_2n = coefs_e8(2 * n_max)
    s_ref_e8 = Decimal("4.5")
    s1_e8 = Decimal("4.4475")
    check_ball("W3 tail_4.5", tail_upper_e8(s_ref_e8, n_max), "0.25499478", "1.14e-13")
    check_ball("W3 lower_4.5", lower_c2_e8(s_ref_e8, n_max, a_e8_2n), "0.21723916", "7.02e-14")
    check_ball("W3 tail_s1(4.4475)", tail_upper_e8(s1_e8, n_max), "0.47919505", "2.15e-13")
    check_ball("W3 lower_s1(4.4475)", lower_c2_e8(s1_e8, n_max, a_e8_2n), "0.40738481", "1.17e-13")
    t_e8, ns_e8, e_e8, sl_e8 = slack_exact(a_e8_2n, n_max, "4.4475", "4.4525", tail_upper_e8)
    print(f"W3 decomposition (radix-10): tail={t_e8:.12g}, NS={ns_e8:.12g}, E={e_e8:.12g}")
    check_ball("W3 slack([4.4475,4.4525])", sl_e8, "4.503944", "4.46e-12")

    _, _, _, sl_e8_neg = slack_exact(a_e8_2n, n_max, "4.3975", "4.4025", tail_upper_e8)
    check_ball("W3 neg slack([4.3975,4.4025])", sl_e8_neg, "6.290172", "8.55e-12")

    a_cb = coefs_cb2dshift(n_max)
    s_ref_cb = Decimal("1.5")
    s1_cb = Decimal("2.0475")
    check_ball("W2 tail_1.5", tail_upper_cb2dshift(s_ref_cb, n_max), "0.13598588", "3.64e-15")
    check_ball("W2 lower_1.5", lower_c2_cb2dshift(s_ref_cb, n_max), "0.13243351", "2.09e-14")
    check_ball("W2 tail_s1(2.0475)", tail_upper_cb2dshift(s1_cb, n_max), "2.8991007e-4", "1.07e-17")
    check_ball("W2 lower_s1(2.0475)", lower_c2_cb2dshift(s1_cb, n_max), "2.7864124e-4", "7.99e-17")
    t_cb, ns_cb, e_cb, sl_cb = slack_exact(a_cb, n_max, "2.0475", "2.0525", tail_upper_cb2dshift)
    print(f"W2 decomposition (radix-10): tail={t_cb:.12g}, NS={ns_cb:.12g}, E={e_cb:.12g}")
    check_ball("W2 slack([2.0475,2.0525])", sl_cb, "0.1299643", "7.13e-14")

    _, _, _, sl_cb_neg = slack_exact(a_cb, n_max, "1.9950", "2.0050", tail_upper_cb2dshift)
    check_ball("W2(b) slack([1.9950,2.0050])", sl_cb_neg, "0.1745525", "1.40e-13")

    print("ALL 13 INDEPENDENT 65-DIGIT RADIX-10 DECIMAL ENCLOSURE CHECKS PASSED")


if __name__ == "__main__":
    main()
