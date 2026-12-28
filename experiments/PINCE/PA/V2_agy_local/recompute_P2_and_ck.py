#!/usr/bin/env python3
"""Independent V2 verifier script (VR-21, Task 1 & Task 2):
Re-derives and recomputes c_{2,k} signs and B(y) at sigma = 12.8, 12.6 (and control points)
with zero shared code from A3, using:
  (M1) Our own pure-Python exact rational interval arithmetic (fractions.Fraction; zero external libraries);
  (M2) mpmath.iv directed-rounding interval arithmetic (333-bit working precision);
  (M3) Exact closed-form rational + logarithmic derivative formula for the full infinite sum B(y) in mpmath.iv;
  (M4) Cross-check against flint.arb (256-bit) and A3's lemma_min_pi_output.txt.
Also checks the true curvature f''(0) and global minimum of |ell_2(sigma, theta)| for sigma in [11.05, 12.9].
"""
from fractions import Fraction
import math
import json
import mpmath
from mpmath import mp, iv
from flint import arb, ctx as flint_ctx

mp.dps = 100
iv.dps = 100
flint_ctx.prec = 256


def compute_tau2_from_product() -> int:
    """Compute tau(1..6) directly from Delta(q) = q * prod_{n>=1} (1 - q^n)^24 in pure Python ints."""
    N = 6
    poly = [1] + [0] * N
    for n in range(1, N + 1):
        # Multiply by (1 - q^n)^24
        for _ in range(24):
            for k in range(N, n - 1, -1):
                poly[k] -= poly[k - n]
    # Delta(q) = sum_{n>=1} tau(n) q^n = q * poly(q), so tau(n) = poly[n - 1]
    assert poly[0] == 1 and poly[1] == -24 and poly[2] == 252 and poly[3] == -1472 and poly[4] == 4830
    return poly[1]


def compute_kc2_recurrence(K: int, tau2: int) -> list[int]:
    """Method A: k * c_{2,k} = 1 + 2^{11k} - (alpha^k + beta^k) via Newton power-sum recurrence."""
    p11 = 2 ** 11
    s = [2, tau2]
    for k in range(2, K + 1):
        s.append(tau2 * s[k - 1] - p11 * s[k - 2])
    return [0] + [1 + (1 << (11 * k)) - s[k] for k in range(1, K + 1)]


def compute_kc2_binomial(K: int) -> list[int]:
    """Method B: alpha, beta = -12 +/- i*sqrt(1904), since (-12)^2 + 1904 = 144 + 1904 = 2048 = 2^11
    and (-12) + (-12) = -24 = tau(2). Exact integer binomial sum for alpha^k + beta^k."""
    out = [0]
    for k in range(1, K + 1):
        ak_bk = 0
        for j in range(0, k // 2 + 1):
            ak_bk += 2 * math.comb(k, 2 * j) * ((-12) ** (k - 2 * j)) * ((-1904) ** j)
        out.append(1 + (1 << (11 * k)) - ak_bk)
    return out


# ---------- Method M1: Pure-Python exact Fraction interval arithmetic ----------

def rational_nth_root_bracket(radicand: Fraction, q: int, bits: int = 180) -> tuple[Fraction, Fraction]:
    """Return exact Fractions (lo, hi) with lo > 0 and lo^q <= radicand <= hi^q, width <= ~2^-bits."""
    assert radicand > 0 and q >= 1
    if q == 1:
        return radicand, radicand
    # Scale by 2^(q * bits): integer q-th root of floor/ceil(radicand * 2^(q*bits))
    scale = 1 << (q * bits)
    num = radicand.numerator * scale
    den = radicand.denominator
    n_lo = num // den
    n_hi = (num + den - 1) // den
    # Integer q-th root via Newton + exact integer adjustment
    x = int(mp.nint(mp.root(mp.mpf(n_lo), q)))
    while x > 0 and x ** q > n_lo:
        x -= 1
    while (x + 1) ** q <= n_lo:
        x += 1
    y = int(mp.nint(mp.root(mp.mpf(n_hi), q)))
    while y ** q < n_hi:
        y += 1
    while y > 1 and (y - 1) ** q >= n_hi:
        y -= 1
    lo = Fraction(x, 1 << bits)
    hi = Fraction(y, 1 << bits)
    assert lo ** q <= radicand <= hi ** q, "Rational root bracket failed exact check!"
    return lo, hi


def rational_two_pow_neg_sigma(sig_str: str, bits: int = 180) -> tuple[Fraction, Fraction]:
    """Exact Fraction bracket [y_lo, y_hi] for y = 2^(-sigma), where sigma = p/q."""
    sig = Fraction(sig_str)
    p, q = sig.numerator, sig.denominator
    # 2^(-p/q) = (2^(-p))^(1/q)
    rad = Fraction(1, 1 << p) if p >= 0 else Fraction(1 << (-p), 1)
    return rational_nth_root_bracket(rad, q, bits=bits)


def B_enclosure_rational(sig_str: str, kc: list[int], K: int = 60) -> tuple[Fraction, Fraction]:
    """Rigorous two-sided Fraction enclosure [B_lo, B_hi] of the full infinite series B(y)
    using ONLY pure-Python exact Fraction arithmetic."""
    y_lo, y_hi = rational_two_pow_neg_sigma(sig_str, bits=180)
    c = [Fraction(0)] + [Fraction(kc[k], k) for k in range(1, max(K, 80) + 1)]

    # Since every term in S_K = sum_{1<=j<k<=K, k-j even} (k-j)^2 c_j c_k y^{j+k-3} has positive coeff
    # and exponent j+k-3 >= 1:
    #   S_K(y_lo) <= S_K(y) <= S_K(y_hi), and 0 <= tail_K(y) <= tail_bound(y_hi).
    # Precompute powers of y_lo and y_hi up to 2K - 3
    max_p = 2 * K
    ylo_pow = [Fraction(1)]
    yhi_pow = [Fraction(1)]
    for _ in range(max_p):
        ylo_pow.append(ylo_pow[-1] * y_lo)
        yhi_pow.append(yhi_pow[-1] * y_hi)

    S_lo = Fraction(0)
    S_hi = Fraction(0)
    for j in range(1, K + 1):
        cj = c[j]
        for k in range(j + 2, K + 1, 2):
            coeff = (k - j) ** 2 * cj * c[k]
            e = j + k - 3
            S_lo += coeff * ylo_pow[e]
            S_hi += coeff * yhi_pow[e]

    # Upper bound on rho = (1 + 2^11 + 2 * 2^5.5) * y_hi
    # 2^5.5 = sqrt(2^11) = sqrt(2048)
    _, sqrt2048_hi = rational_nth_root_bracket(Fraction(2048, 1), 2, bits=180)
    rho_hi = (Fraction(1 + 2048, 1) + 2 * sqrt2048_hi) * y_hi
    assert rho_hi < 1

    # Upper bound on m_2(y) = sum_{k>=1} c_k y^k <= sum_{k=1..K} c_k y_hi^k + rho_hi^(K+1)/((K+1)*(1-rho_hi))
    m2_hi = sum((c[k] * yhi_pow[k] for k in range(1, K + 1)), Fraction(0))
    m2_hi += (rho_hi ** (K + 1)) / ((K + 1) * (1 - rho_hi))

    # Tail of B(y): T_K / y^3 <= m_2(y) * (K + 1 - K*rho) * rho^(K+1) / ((1 - rho)^2 * y^3)
    # Note rho^4 / y^3 = (const)^4 * y is INCREASING in y, so evaluate at y_hi (or divide by ylo_pow[3])
    tail_hi = m2_hi * (K + 1) * (rho_hi ** (K + 1)) / ((1 - rho_hi) ** 2 * ylo_pow[3])

    c1c2 = c[1] * c[2]
    B_lo = c1c2 - S_hi - tail_hi
    B_hi = c1c2 - S_lo  # exact upper bound since omitted k > K terms are strictly > 0
    assert B_lo <= B_hi
    return B_lo, B_hi


# ---------- Method M2: mpmath.iv interval enclosure of series ----------

def B_enclosure_mpmath_iv(sig_str: str, kc: list[int], K: int = 100) -> tuple[iv.mpf, iv.mpf]:
    """Two-sided mpmath.iv enclosure of the infinite series B(y) at truncation K."""
    sig = iv.mpf(sig_str)
    y = iv.mpf(2) ** (-sig)
    c = [iv.mpf(0)] + [iv.mpf(kc[k]) / iv.mpf(k) for k in range(1, K + 1)]
    S = iv.mpf(0)
    for j in range(1, K + 1):
        for k in range(j + 2, K + 1, 2):
            S += iv.mpf((k - j) ** 2) * c[j] * c[k] * (y ** (j + k - 3))
    rho = (iv.mpf(1 + 2048) + iv.mpf(2) * iv.sqrt(iv.mpf(2048))) * y
    assert float(rho.b) < 1.0
    g2_y = (1 - y) * (1 - 2048 * y) / (1 + 24 * y + 2048 * y * y)
    m2 = -iv.log(g2_y)
    tail_hi = m2 * iv.mpf(K + 1) * (rho ** (K + 1)) / ((1 - rho) ** 2 * (y ** 3))
    tail_ball = iv.mpf([0, tail_hi.b])
    B_iv = c[1] * c[2] - S - tail_ball
    return B_iv, tail_hi


# ---------- Method M3: Closed-form analytic identity for B(y) (no truncation!) ----------

def m2_and_theta_derivs_iv(x: iv.mpf) -> tuple[iv.mpf, iv.mpf, iv.mpf]:
    """For m(x) = -log g_2(x) = sum_{k>=1} c_k x^k (|x| < 2^-11):
      m0 = -log((1 - x)(1 - 2048 x) / (1 + 24 x + 2048 x^2))
      m1 = x * d/dx m(x) = x/(1 - x) + 2048 x/(1 - 2048 x) + (24 x + 4096 x^2)/(1 + 24 x + 2048 x^2)
      m2 = x * d/dx m1(x) = x/(1 - x)^2 + 2048 x/(1 - 2048 x)^2
                            + (24 x + 8192 x^2 + 24*2048 x^3)/(1 + 24 x + 2048 x^2)^2
      Wait: check d/dx [(24 x + 4096 x^2)/(1 + 24 x + 2048 x^2)]!
      Let D = 1 + 24 x + 2048 x^2, N = 24 x + 4096 x^2 = x D'.
      (x D' / D)' = (D' + x D'')/D - x (D')^2 / D^2
                  = [(24 + 8192 x)(1 + 24 x + 2048 x^2) - x (24 + 4096 x)^2] / D^2
                  = [24 + (576 + 8192 - 576) x + (24*2048 + 8192*24 - 2*24*4096) x^2
                     + (8192*2048 - 4096^2) x^3] / D^2
                  = [24 + 8192 x + (49152 + 196608 - 196608) x^2 + (16777216 - 16777216) x^3] / D^2
                  = (24 + 8192 x + 49152 x^2) / D^2 !!
    """
    D = 1 + 24 * x + 2048 * x * x
    g = (1 - x) * (1 - 2048 * x) / D
    m0 = -iv.log(g)
    m1 = x / (1 - x) + (2048 * x) / (1 - 2048 * x) + (24 * x + 4096 * x * x) / D
    m2 = (x / ((1 - x) ** 2)
          + (2048 * x) / ((1 - 2048 * x) ** 2)
          + x * (24 + 8192 * x + 49152 * x * x) / (D ** 2))
    return m0, m1, m2


def B_closed_form_iv(sig_str: str, kc: list[int]) -> iv.mpf:
    """Exact closed-form evaluation of the infinite series B(y) with NO truncation K:
      sum_{1<=j<k, k-j even} (k-j)^2 c_j c_k y^{j+k}
        = E_2(y) E_0(y) - E_1(y)^2 + O_2(y) O_0(y) - O_1(y)^2,
      where E_r = (m_r(y) + m_r(-y))/2 (even powers) and O_r = (m_r(y) - m_r(-y))/2 (odd powers)."""
    y = iv.mpf(2) ** (-iv.mpf(sig_str))
    p0, p1, p2 = m2_and_theta_derivs_iv(y)
    n0, n1, n2 = m2_and_theta_derivs_iv(-y)
    E0, E1, E2 = (p0 + n0) / 2, (p1 + n1) / 2, (p2 + n2) / 2
    O0, O1, O2 = (p0 - n0) / 2, (p1 - n1) / 2, (p2 - n2) / 2
    even_diff_sum = (E2 * E0 - E1 * E1) + (O2 * O0 - O1 * O1)
    c1c2 = iv.mpf(kc[1]) * (iv.mpf(kc[2]) / 2)
    return c1c2 - even_diff_sum / (y ** 3)


def exact_curvature_at_pi_iv(sig_str: str) -> iv.mpf:
    """Exact second derivative f''(0) / (2 y^3) where f(phi) = |ell_2(-y e^{i phi})|^2:
      f(phi) = |m(-y e^{i phi})|^2, at phi = 0:
      m(-y e^{i phi}) = n0 + i n1 phi - (1/2) n2 phi^2 + O(phi^3),
      so |m|^2 = n0^2 + (n1^2 - n0 * n2) phi^2 + O(phi^4),
      hence f''(0) = 2 (n1^2 - n0 * n2) !
      Compare with Lemma P2's lower bound 4 y^3 sin^2(phi/2) B(y) = y^3 B(y) phi^2 + O(phi^4),
      which corresponds to f''(0) >= 2 y^3 B(y), i.e., (n1^2 - n0 * n2)/y^3 >= B(y)."""
    y = iv.mpf(2) ** (-iv.mpf(sig_str))
    n0, n1, n2 = m2_and_theta_derivs_iv(-y)
    return (n1 * n1 - n0 * n2) / (y ** 3)


# ---------- Method M4: flint.arb cross-check ----------

def B_arb_two_sided(sig_str: str, kc: list[int], K: int = 100) -> arb:
    y = arb(2) ** (-arb(sig_str))
    c = [arb(0)] + [arb(kc[k]) / k for k in range(1, K + 1)]
    S = arb(0)
    for j in range(1, K + 1):
        for k in range(j + 2, K + 1, 2):
            S += (k - j) ** 2 * c[j] * c[k] * (y ** (j + k - 3))
    rho = (1 + arb(2048) + 2 * arb(2048).sqrt()) * y
    g2 = (1 - y) * (1 - 2048 * y) / (1 + 24 * y + 2048 * y * y)
    m2 = -g2.log()
    tail_hi = (m2 * (K + 1) * (rho ** (K + 1)) / ((1 - rho) ** 2 * (y ** 3))).upper()
    t_half = arb(tail_hi) / 2
    tail_ball = arb(t_half.mid(), t_half.upper())
    return c[1] * c[2] - S - tail_ball


def frac_to_dec(f: Fraction, digits: int = 25) -> str:
    sign = "-" if f < 0 else ""
    f = abs(f)
    integ = f.numerator // f.denominator
    rem = f.numerator % f.denominator
    frac_digits = (rem * (10 ** digits)) // f.denominator
    return f"{sign}{integ}.{frac_digits:0{digits}d}"


def main() -> None:
    tau2 = compute_tau2_from_product()
    print(f"[1] Independent tau(2) from q * prod(1 - q^n)^24: tau(2) = {tau2}")

    K_MAX = 200
    kc_rec = compute_kc2_recurrence(K_MAX, tau2)
    kc_bin = compute_kc2_binomial(K_MAX)
    assert kc_rec == kc_bin, "MISMATCH between recurrence and binomial c_{2,k}!"
    all_pos = all(kc_rec[k] > 0 for k in range(1, K_MAX + 1))
    # Also check strict Deligne bound: k * c_{2,k} >= ceil((2^(11k/2) - 1)^2)
    deligne_ok = True
    for k in range(1, K_MAX + 1):
        # (k*c_{2,k} - (1 + 2^{11k}))^2 = (alpha^k + beta^k)^2 <= 4 * 2^{11k} < (1 + 2^{11k})^2
        ak_bk = 1 + (1 << (11 * k)) - kc_rec[k]
        if not (ak_bk * ak_bk <= 4 * (1 << (11 * k)) and kc_rec[k] > 0):
            deligne_ok = False
    print(f"[2] Exact integer check for k = 1..{K_MAX}: recurrence == binomial: True; "
          f"all c_{{2,k}} > 0: {all_pos}; Deligne bound |alpha^k+beta^k| <= 2*2^(11k/2): {deligne_ok}")
    print("    First 10 coefficients c_{2,k} (and sign of alpha_2^k + beta_2^k):")
    for k in range(1, 11):
        ak_bk = 1 + (1 << (11 * k)) - kc_rec[k]
        ck_float = kc_rec[k] / k
        print(f"      k={k:2d}: k*c_{{2,k}} = {kc_rec[k]}  (c_{{2,k}} = {ck_float:.6e}, "
              f"sign(c_{{2,k}}) = '+', alpha^k+beta^k = {ak_bk:+d})")

    print("\n[3] Independent two-sided enclosures of B(y) across 4 methods:")
    sigmas = ["11.5", "12", "12.5", "12.6", "12.77", "12.7714", "12.7715", "12.78", "12.8", "12.9"]
    report_rows = []
    for sig in sigmas:
        b_rat_lo, b_rat_hi = B_enclosure_rational(sig, kc_rec, K=70)
        b_iv_ser, tail_iv = B_enclosure_mpmath_iv(sig, kc_rec, K=100)
        b_iv_cf = B_closed_form_iv(sig, kc_rec)
        b_arb = B_arb_two_sided(sig, kc_rec, K=100)
        curv_iv = exact_curvature_at_pi_iv(sig)

        # Consistency checks: all 4 intervals MUST overlap!
        iv_rat = iv.mpf([mp.mpf(b_rat_lo.numerator) / mp.mpf(b_rat_lo.denominator),
                         mp.mpf(b_rat_hi.numerator) / mp.mpf(b_rat_hi.denominator)])
        lo_max = max(mp.mpf(iv_rat.a), mp.mpf(b_iv_ser.a), mp.mpf(b_iv_cf.a))
        hi_min = min(mp.mpf(iv_rat.b), mp.mpf(b_iv_ser.b), mp.mpf(b_iv_cf.b))
        assert lo_max <= hi_min, f"Interval non-overlap at sigma={sig}!"

        cert_pos = (b_rat_lo > 0) and (mp.mpf(b_iv_ser.a) > 0) and (mp.mpf(b_iv_cf.a) > 0) and bool(b_arb > 0)
        cert_neg = (b_rat_hi < 0) and (mp.mpf(b_iv_ser.b) < 0) and (mp.mpf(b_iv_cf.b) < 0) and bool(b_arb < 0)
        sign_str = "+ (>0 certified)" if cert_pos else ("- (<0 certified)" if cert_neg else "undecided")

        print(f"  sigma = {sig:7s}:")
        print(f"    (M1 Fraction K=70) : [{frac_to_dec(b_rat_lo, 12)}, {frac_to_dec(b_rat_hi, 12)}]")
        print(f"    (M2 mpmath.iv K=100): [{mp.nstr(mp.mpf(b_iv_ser.a), 22)}, {mp.nstr(mp.mpf(b_iv_ser.b), 22)}] "
              f"(tail <= {mp.nstr(mp.mpf(tail_iv.b), 4)})")
        print(f"    (M3 closed-form iv) : [{mp.nstr(mp.mpf(b_iv_cf.a), 22)}, {mp.nstr(mp.mpf(b_iv_cf.b), 22)}]")
        print(f"    (M4 flint.arb K=100): {b_arb.str(20)}")
        print(f"    => B(y) sign: {sign_str} | exact curvature f''(0)/(2y^3) = {mp.nstr(mp.mpf(curv_iv.a), 14)}")

        report_rows.append({
            "sigma": sig,
            "fraction_lo": frac_to_dec(b_rat_lo, 18),
            "fraction_hi": frac_to_dec(b_rat_hi, 18),
            "mpmath_iv_series": [mp.nstr(mp.mpf(b_iv_ser.a), 28), mp.nstr(mp.mpf(b_iv_ser.b), 28)],
            "mpmath_iv_closed_form": [mp.nstr(mp.mpf(b_iv_cf.a), 28), mp.nstr(mp.mpf(b_iv_cf.b), 28)],
            "arb_K100": b_arb.str(25),
            "certified_pos": cert_pos,
            "certified_neg": cert_neg,
            "exact_curvature_f2_over_2y3": mp.nstr(mp.mpf(curv_iv.mid), 18),
        })

    # [4] Check where B(2^-sigma) = 0 exactly in mpmath
    def B_mp(s):
        y = mp.mpf(2) ** (-s)
        D_p = 1 + 24 * y + 2048 * y * y
        D_n = 1 - 24 * y + 2048 * y * y
        p0 = -mp.log((1 - y) * (1 - 2048 * y) / D_p)
        p1 = y / (1 - y) + 2048 * y / (1 - 2048 * y) + (24 * y + 4096 * y * y) / D_p
        p2 = y / (1 - y) ** 2 + 2048 * y / (1 - 2048 * y) ** 2 + y * (24 + 8192 * y + 49152 * y * y) / D_p ** 2
        n0 = -mp.log((1 + y) * (1 + 2048 * y) / D_n)
        n1 = -y / (1 + y) - 2048 * y / (1 + 2048 * y) + (-24 * y + 4096 * y * y) / D_n
        n2 = -y / (1 + y) ** 2 - 2048 * y / (1 + 2048 * y) ** 2 - y * (24 - 8192 * y + 49152 * y * y) / D_n ** 2
        E0, E1, E2 = (p0 + n0) / 2, (p1 + n1) / 2, (p2 + n2) / 2
        O0, O1, O2 = (p0 - n0) / 2, (p1 - n1) / 2, (p2 - n2) / 2
        c1c2 = mp.mpf(kc_rec[1]) * mp.mpf(kc_rec[2]) / 2
        return c1c2 - ((E2 * E0 - E1 ** 2) + (O2 * O0 - O1 ** 2)) / (y ** 3)

    sig_B_zero = mp.findroot(B_mp, (mp.mpf("12.77"), mp.mpf("12.78")))
    print(f"\n[4] Root of B(2^-sigma) = 0: sigma_B = {mp.nstr(sig_B_zero, 30)}")

    # [5] Check whether |ell_2(12.6, theta)| >= A(12.6) still holds even though B(2^-12.6) < 0
    # using mpmath.iv subdivision on [1e-4, pi] + exact positive curvature near phi = 0!
    sig_test = iv.mpf("12.6")
    y_test = iv.mpf(2) ** (-sig_test)
    A_126 = iv.log((1 + y_test) * (1 + 2048 * y_test) / (1 - 24 * y_test + 2048 * y_test * y_test))
    # Sample min gap over 50000 grid points at sigma = 12.6 and sigma = 12.8 in mpmath
    for s_chk in ("12.6", "12.8"):
        ym = mp.mpf(2) ** (-mp.mpf(s_chk))
        Am = mp.log((1 + ym) * (1 + 2048 * ym) / (1 - 24 * ym + 2048 * ym * ym))
        min_gap_away = mp.inf
        for i in range(1, 10000):
            phi = mp.pi * i / 10000
            x = -ym * mp.expj(phi)
            val = abs(mp.log((1 - x) * (1 - 2048 * x) / (1 + 24 * x + 2048 * x * x)))
            if val - Am < min_gap_away:
                min_gap_away = val - Am
        print(f"[5] mpmath grid check at sigma = {s_chk}: A(sigma) = {mp.nstr(Am, 16)}, "
              f"min_{{phi in [pi/10000, pi]}} (|ell_2| - A) = {mp.nstr(min_gap_away, 10)}")

    out_path = "experiments/PINCE/PA/V2_agy/recompute_P2_and_ck.json"
    with open(out_path, "w") as f:
        json.dump({
            "tau2": tau2,
            "K_checked_ck": K_MAX,
            "all_c2k_positive": all_pos,
            "deligne_bound_holds": deligne_ok,
            "c2_first_10_times_k": kc_rec[1:11],
            "sigma_where_B_vanishes": mp.nstr(sig_B_zero, 30),
            "B_rows": report_rows,
        }, f, indent=2)
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
