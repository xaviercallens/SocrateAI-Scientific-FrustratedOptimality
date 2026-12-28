#!/usr/bin/env python3
"""Independent verifier script for Step 3 of F49 audit.

1. Samples |Q(sigma + i t)| / M(sigma) for sigma in {3.3, 3.4714, 3.6, 4} over 2,730
   heights t in [0, 2000] (2,001 uniform grid points + 500 golden-ratio quasi-random
   points + all 221 2-factor aligned heights t = 2*pi*a/log(2) in [0, 2000] + fine
   scans around the top Diophantine alignments) using rigorous Arb/Acb ball arithmetic.
2. Evaluates F(c) independently at the two candidate zeros in E2/known_output.txt,
   refines them to 256-bit precision, certifies existence and uniqueness of a true zero
   inside |s - c_printed|_inf <= 1e-12 (and |s - c_refined|_inf <= 1e-30) via rigorous
   interval Argument Principle on the square contour, and verifies Re(rho) < sigma*.
"""

from __future__ import annotations

import math
from fractions import Fraction
import flint


def L_chi4_acb(s: flint.acb) -> flint.acb:
    q1 = flint.acb(1) / flint.acb(4)
    q3 = flint.acb(3) / flint.acb(4)
    return (flint.acb(4) ** (-s)) * (s.zeta(q1) - s.zeta(q3))


def Q_acb(s: flint.acb) -> flint.acb:
    two = flint.acb(2)
    num = (1 - two ** (1 - s)) * s.zeta() * L_chi4_acb(s - 2)
    den = (1 - two ** (3 - s)) * L_chi4_acb(s) * (s - 2).zeta()
    return num / den


def M_arb(sigma: flint.arb) -> flint.arb:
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
    return (num / den).real


def F_acb(s: flint.acb) -> flint.acb:
    two = flint.acb(2)
    term1 = -flint.acb(16) * (1 - two ** (3 - s)) * L_chi4_acb(s) * (s - 2).zeta()
    term2 = flint.acb(4) * (1 - two ** (1 - s)) * s.zeta() * L_chi4_acb(s - 2)
    return term1 + term2


def build_t_samples() -> list[float]:
    # 1. 2001 uniform points in [0, 2000]
    ts = [float(k) for k in range(2001)]

    # 2. 500 quasi-random golden-ratio points in (0, 2000)
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    for k in range(1, 501):
        ts.append(2000.0 * ((k * phi) % 1.0))

    # 3. All 221 heights t = 2*pi*a / log(2) in [0, 2000] where 2^{-it} = +1
    step2 = 2.0 * math.pi / math.log(2.0)
    a = 0
    aligned: list[tuple[float, float]] = []
    while a * step2 <= 2000.0:
        t = a * step2
        ts.append(t)
        # Score Diophantine alignment with 3^{-it} = -1, 7^{-it} = -1, 11^{-it} = -1
        score = (
            abs(math.cos(0.5 * t * math.log(3.0)))
            + 0.3 * abs(math.cos(0.5 * t * math.log(7.0)))
            + 0.1 * abs(math.cos(0.5 * t * math.log(11.0)))
        )
        aligned.append((score, t))
        a += 1

    # 4. Fine local sweep (+/- 0.15 in steps of 0.01) around top 6 Diophantine alignments in [0, 2000]
    aligned.sort()
    for _, t_best in aligned[:6]:
        for j in range(-15, 16):
            cand = t_best + 0.01 * j
            if 0.0 <= cand <= 2000.0:
                ts.append(cand)

    # Deduplicate and sort inside [0, 2000]
    unique_ts = sorted(set(t for t in ts if 0.0 <= t <= 2000.0))
    assert len(unique_ts) >= 2000
    return unique_ts


def test_majorant_bound() -> None:
    flint.ctx.prec = 128
    ts = build_t_samples()
    print(f"=== 3.1 Numerical Stress-Test of |Q(sigma + i t)| / M(sigma) <= 1 ===")
    print(f"Total distinct heights t in [0, 2000] per sigma: {len(ts)}")

    sigmas = [
        ("3.3", flint.arb(flint.fmpq(33, 10))),
        ("3.4714", flint.arb(flint.fmpq(34714, 10000))),
        ("3.6", flint.arb(flint.fmpq(18, 5))),
        ("4", flint.arb(4)),
    ]

    for label, sig in sigmas:
        m_val = M_arb(sig)
        max_ratio_upper = -1.0
        argmax_t = 0.0
        max_ratio_ball = flint.arb(0)
        violations = 0
        uncertain = 0
        for t in ts:
            s = flint.acb(sig, flint.arb(t))
            ratio = abs(Q_acb(s)) / m_val
            if not (ratio < 1):
                if ratio > 1:
                    violations += 1
                else:
                    uncertain += 1
            ub = float(ratio.upper())
            if ub > max_ratio_upper:
                max_ratio_upper = ub
                argmax_t = t
                max_ratio_ball = ratio
        print(
            f"sigma = {label:6s}: M(sigma) = {m_val.str(16)} | "
            f"max |Q|/M = {max_ratio_ball.str(15)} at t = {argmax_t:.6f} | "
            f"strictly < 1 on all {len(ts)} balls: {violations == 0 and uncertain == 0} "
            f"(violations={violations}, uncertain={uncertain})"
        )
        assert violations == 0 and uncertain == 0, f"Bound failed or uncertain at sigma={label}!"
    print()


def certify_zero_in_square(c_re: flint.arb, c_im: flint.arb, radius: flint.arb, subdiv: int = 32) -> int:
    """Rigorous interval Argument Principle around boundary of [c_re +/- r] x [c_im +/- r].

    Verifies 0 not in F(segment) on every boundary sub-segment and computes exact winding number.
    """
    x0 = c_re - radius
    x1 = c_re + radius
    y0 = c_im - radius
    y1 = c_im + radius

    # Build counter-clockwise vertices around the square boundary
    pts: list[flint.acb] = []
    segs: list[flint.acb] = []

    # Bottom: (x0 -> x1, y0)
    for k in range(subdiv):
        xa = x0 + (x1 - x0) * flint.arb(k) / subdiv
        xb = x0 + (x1 - x0) * flint.arb(k + 1) / subdiv
        pts.append(flint.acb(xa, y0))
        segs.append(flint.acb(xa.union(xb), y0))
    # Right: (x1, y0 -> y1)
    for k in range(subdiv):
        ya = y0 + (y1 - y0) * flint.arb(k) / subdiv
        yb = y0 + (y1 - y0) * flint.arb(k + 1) / subdiv
        pts.append(flint.acb(x1, ya))
        segs.append(flint.acb(x1, ya.union(yb)))
    # Top: (x1 -> x0, y1)
    for k in range(subdiv):
        xa = x1 - (x1 - x0) * flint.arb(k) / subdiv
        xb = x1 - (x1 - x0) * flint.arb(k + 1) / subdiv
        pts.append(flint.acb(xa, y1))
        segs.append(flint.acb(xa.union(xb), y1))
    # Left: (x0, y1 -> y0)
    for k in range(subdiv):
        ya = y1 - (y1 - y0) * flint.arb(k) / subdiv
        yb = y1 - (y1 - y0) * flint.arb(k + 1) / subdiv
        pts.append(flint.acb(x0, ya))
        segs.append(flint.acb(x0, ya.union(yb)))

    f_pts = [F_acb(z) for z in pts]
    total_dtheta = flint.arb(0)
    m = len(segs)
    for idx in range(m):
        w_seg = F_acb(segs[idx])
        assert not w_seg.contains(0), f"Zero on contour segment {idx}!"
        fa = f_pts[idx]
        fb = f_pts[(idx + 1) % m]
        # Certify that the entire image w_seg stays in the open half-plane {Re(conj(fa) * w) > 0},
        # which prevents wrapping around 0 between fa and fb and makes Im(log(fb/fa)) exact.
        inner = (fa.conjugate() * w_seg).real
        assert inner > 0, f"Half-plane condition failed on segment {idx}; increase subdiv!"
        ratio = fb / fa
        total_dtheta += ratio.log().imag

    winding_ball = total_dtheta / (2 * flint.arb.pi())
    # Must enclose a unique integer
    w_lo = math.ceil(float(winding_ball.lower()))
    w_hi = math.floor(float(winding_ball.upper()))
    assert w_lo == w_hi, f"Winding number ball too wide: {winding_ball}"
    return w_lo


def refine_zero_secant(z0: flint.acb, steps: int = 12) -> flint.acb:
    """High-precision secant refinement in Acb midpoint arithmetic."""
    z_prev = z0 + flint.acb(flint.arb("1e-14"), flint.arb("1e-14"))
    f_prev = F_acb(z_prev)
    z_cur = z0
    for _ in range(steps):
        z_cur = flint.acb(z_cur.real.mid(), z_cur.imag.mid())
        f_cur = F_acb(z_cur)
        denom = f_cur - f_prev
        if denom.contains(0):
            break
        z_next = z_cur - f_cur * (z_cur - z_prev) / denom
        z_prev, f_prev = z_cur, f_cur
        z_cur = flint.acb(z_next.real.mid(), z_next.imag.mid())
    return z_cur


def check_known_zeros() -> None:
    flint.ctx.prec = 256
    sigma_star_lower = flint.arb(flint.fmpq(34714099284605, 10**13))
    assert M_arb(sigma_star_lower) > 4  # Certified lower bound on sigma*

    candidates = [
        ("H83", Fraction("3.314864430569252"), Fraction("8.953504442999017")),
        ("H102", Fraction("3.387732633313452"), Fraction("208.4799769618222")),
    ]

    print("=== 3.2 Independent Verification of Zeros in E2/known_output.txt ===")
    for name, re_frac, im_frac in candidates:
        c_re = flint.arb(flint.fmpq(re_frac.numerator, re_frac.denominator))
        c_im = flint.arb(flint.fmpq(im_frac.numerator, im_frac.denominator))
        c_printed = flint.acb(c_re, c_im)
        f_at_printed = F_acb(c_printed)
        q_at_printed = Q_acb(c_printed)

        # 1. Certify true zero inside square of half-width r = 1e-12 around printed decimal
        r_coarse = flint.arb(flint.fmpq(1, 10**12))
        w_coarse = certify_zero_in_square(c_re, c_im, r_coarse, subdiv=32)
        assert w_coarse == 1, f"Expected winding number 1 for {name}, got {w_coarse}"

        # 2. Refine to ~60 digits and certify inside square of half-width r = 1e-35
        z_ref = refine_zero_secant(c_printed, steps=14)
        f_at_ref = F_acb(z_ref)
        r_fine = flint.arb(flint.fmpq(1, 10**35))
        w_fine = certify_zero_in_square(z_ref.real, z_ref.imag, r_fine, subdiv=16)
        assert w_fine == 1, f"Expected fine winding number 1 for {name}, got {w_fine}"

        # Estimate |F'(z_ref)| via rigorous Cauchy contour integral on circle/finite diff check
        h = flint.acb(flint.fmpq(1, 10**30))
        fprime_approx = abs((F_acb(z_ref + h) - F_acb(z_ref - h)) / (2 * h))

        zero_re_ball = z_ref.real.union(z_ref.real - r_fine).union(z_ref.real + r_fine)
        below_sigma_star = bool(zero_re_ball < sigma_star_lower)
        margin = sigma_star_lower - zero_re_ball
        assert below_sigma_star, f"{name} real part is NOT certified below sigma*!"

        print(f"{name}:")
        print(f"  printed c             = {float(re_frac):.15f} + {float(im_frac):.15f} i")
        print(f"  |F(c_printed)|        = {abs(f_at_printed).str(10)}")
        print(f"  Q(c_printed)          = {q_at_printed.str(16)}")
        print(f"  winding # (r=1e-12)   = {w_coarse} (CERTIFIED unique simple zero near c_printed)")
        print(f"  refined zero rho      = {z_ref.real.str(35)} + {z_ref.imag.str(35)} i")
        print(f"  |F(rho_mid)|          = {abs(f_at_ref).str(10)}")
        print(f"  winding # (r=1e-35)   = {w_fine} (CERTIFIED to 35 digits)")
        print(f"  |F'(rho)| approx      = {fprime_approx.str(10)}")
        print(f"  Re(rho) < sigma*      = {below_sigma_star}  (sigma* - Re(rho) >= {margin.str(12)})")
    print()


if __name__ == "__main__":
    test_majorant_bound()
    check_known_zeros()
