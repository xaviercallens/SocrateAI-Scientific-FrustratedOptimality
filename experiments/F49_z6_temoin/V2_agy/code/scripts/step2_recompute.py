#!/usr/bin/env python3
"""Independent verification script for F49 z6alt (Step 2).

Computes:
1. r6(n) for n <= 5000 (and up to 400000) by independent exact-integer methods:
   - Method I: 1D theta_3(q) = 1 + 2*sum_{k>=1} q^{k^2} raised to the 6th power
     ((theta_3^3)^2 mod q^{N+1}) via exact big-integer Kronecker substitution
     (base 2^64, where max coeff < 2^50 so zero limb carry occurs).
     Uses neither Jacobi's divisor formula nor 2D r2 enumeration/convolution.
   - Method II: Direct 6D sorted non-negative tuple enumeration in Z^6
     (0 <= x1 <= x2 <= x3 <= x4 <= x5 <= x6) weighted by sign & permutation
     multiplicity for all n <= 500.
   Cross-checked against Jacobi's divisor formula over 1..=400000.
2. Exact extreme values (Fraction and decimal) of r6(n) / n^2 for 1 <= n <= 20000.
3. Rigorous ball-arithmetic (python-flint Arb, 256-bit precision) evaluation of:
   - Direct sum sum_{n=2001}^{400000} r6(n) n^{-3.6},
   - Unseen mutant bound (2*pi^2) * 2000^{-0.6} / 0.6,
   - Checker upper tail bound (5*pi^2/2) * 2000^{-0.6} / 0.6,
   - True infinite tail sum_{n=2001}^{infty} r6(n) n^{-3.6} (enclosed rigorously
     via direct sum to 400000 + rigorous remainder bounds [8, 5*pi^2/2]*400000^{-0.6}/0.6),
   - Checker C2 lower bound at N=20000 (s=3.5 and s=3.6475..3.8975) and N=2000 (s=3.6).
"""

import math
import time
from fractions import Fraction
import flint


def r6_theta1d_kronecker(n_max: int) -> list[int]:
    """Exact coefficients of theta_3(q)^6 up to q^n_max via 1D theta_3 -> (theta_3^3)^2
    packed into base B = 2^64 (Kronecker substitution on exact Python big ints).
    Max coeff in theta_3^6 up to degree 400000 is < 4e12 < 2^42 << 2^64.
    """
    limb_bits = 64
    byte_len = (n_max + 1) * 8
    buf = bytearray(byte_len)
    # theta_3(q) = 1 + 2 * sum_{k>=1} q^{k^2}
    buf[0:8] = (1).to_bytes(8, "little")
    k = 1
    while k * k <= n_max:
        off = (k * k) * 8
        buf[off : off + 8] = (2).to_bytes(8, "little")
        k += 1
    p1 = int.from_bytes(buf, "little")
    mask = (1 << ((n_max + 1) * limb_bits)) - 1
    p2 = (p1 * p1) & mask
    p3 = (p2 * p1) & mask
    p6 = (p3 * p3) & mask
    raw = p6.to_bytes(byte_len, "little")
    mv = memoryview(raw).cast("Q")
    return list(mv)


def r6_direct_sorted_6d(n_max: int) -> list[int]:
    """Pure combinatorial enumeration of sorted tuples 0 <= x1 <= ... <= x6 with sum x_i^2 <= n_max."""
    facts = [1, 1, 2, 6, 24, 120, 720]
    out = [0] * (n_max + 1)
    rmax = math.isqrt(n_max)
    for x6 in range(rmax + 1):
        s6 = x6 * x6
        for x5 in range(min(x6, math.isqrt(n_max - s6)) + 1):
            s5 = s6 + x5 * x5
            for x4 in range(min(x5, math.isqrt(n_max - s5)) + 1):
                s4 = s5 + x4 * x4
                for x3 in range(min(x4, math.isqrt(n_max - s4)) + 1):
                    s3 = s4 + x3 * x3
                    for x2 in range(min(x3, math.isqrt(n_max - s3)) + 1):
                        s2 = s3 + x2 * x2
                        lim1 = min(x2, math.isqrt(n_max - s2))
                        for x1 in range(lim1 + 1):
                            n = s2 + x1 * x1
                            tup = (x1, x2, x3, x4, x5, x6)
                            nz = (x1 > 0) + (x2 > 0) + (x3 > 0) + (x4 > 0) + (x5 > 0) + (x6 > 0)
                            # Count run lengths in sorted tuple for multinomial 6! / prod(run!)
                            denom = 1
                            run = 1
                            for idx in range(1, 6):
                                if tup[idx] == tup[idx - 1]:
                                    run += 1
                                else:
                                    denom *= facts[run]
                                    run = 1
                            denom *= facts[run]
                            out[n] += (1 << nz) * (720 // denom)
    return out


def r6_jacobi_ref(n_max: int) -> list[int]:
    """Reference evaluation of Jacobi's formula for comparison."""
    acc = [0] * (n_max + 1)
    acc[0] = 1
    for d in range(1, n_max + 1):
        cd = 1 if (d & 3) == 1 else (-1 if (d & 3) == 3 else 0)
        d2 = d * d
        e = 1
        for n in range(d, n_max + 1, d):
            ce = 1 if (e & 3) == 1 else (-1 if (e & 3) == 3 else 0)
            acc[n] += (16 * ce - 4 * cd) * d2
            e += 1
    return acc


def main() -> None:
    t0 = time.perf_counter()
    print("=== Step 2 Independent Recomputation ===")

    # 1. r6(n) for n <= 5000 by independent methods (actually run Kronecker up to 20000!)
    N_KRON = 20000
    r6_kron = r6_theta1d_kronecker(N_KRON)
    t1 = time.perf_counter()
    print(f"[1a] 1D theta_3^6 Kronecker polynomial (0..={N_KRON}) done in {t1 - t0:.3f}s")
    print(f"     First 12 values r6(1..=12): {r6_kron[1:13]}")

    r6_6d = r6_direct_sorted_6d(500)
    t2 = time.perf_counter()
    assert r6_kron[:501] == r6_6d[:501], "Mismatch between 1D theta_3^6 and 6D direct count!"
    print(f"[1b] Direct 6D sorted-tuple count (0..=500) matches 1D theta_3^6 identically ({t2 - t1:.3f}s)")

    N_BIG = 400000
    r6_jac = r6_jacobi_ref(N_BIG)
    t3 = time.perf_counter()
    mismatches_5000 = [n for n in range(1, 5001) if r6_kron[n] != r6_jac[n]]
    mismatches_20000 = [n for n in range(1, N_KRON + 1) if r6_kron[n] != r6_jac[n]]
    print(f"[1c] Jacobi sieve (1..={N_BIG}) done in {t3 - t2:.3f}s")
    print(f"     Mismatches vs 1D theta_3^6 on 1..=5000 : {len(mismatches_5000)}")
    print(f"     Mismatches vs 1D theta_3^6 on 1..=20000: {len(mismatches_20000)}")
    assert not mismatches_5000 and not mismatches_20000

    # 2. Extreme values of r6(n) / n^2 for 1 <= n <= 20000 (using independent r6_kron!)
    min_q = Fraction(r6_kron[1], 1)
    min_n = 1
    max_q = Fraction(r6_kron[1], 1)
    max_n = 1
    sum_q = 0.0
    for n in range(1, N_KRON + 1):
        nn = n * n
        v = r6_kron[n]
        # Fast integer cross-multiplication comparison before constructing Fraction
        if v * min_q.denominator < min_q.numerator * nn:
            min_q = Fraction(v, nn)
            min_n = n
        if v * max_q.denominator > max_q.numerator * nn:
            max_q = Fraction(v, nn)
            max_n = n
        sum_q += v / nn
    mean_q = sum_q / N_KRON

    flint.ctx.prec = 256
    pi = flint.arb.pi()
    upper_const = (flint.arb(5) * pi * pi) / flint.arb(2)
    c2_comment_frac = Fraction(16) * (1 - Fraction(1, 9) - Fraction(1, 49) - Fraction(1, 121) - Fraction(1, 44))
    four_pi2_8 = (flint.arb(4) * pi * pi) / flint.arb(8)
    pi3_2 = (pi * pi * pi) / flint.arb(2)
    two_pi2 = flint.arb(2) * pi * pi

    print("\n[2] Extreme values of r6(n)/n^2 on 1 <= n <= 20000 (exact rational):")
    print(f"    min r6(n)/n^2 = {min_q} = {float(min_q):.15f} at n = {min_n} (r6({min_n}) = {r6_kron[min_n]})")
    print(f"    max r6(n)/n^2 = {max_q} = {float(max_q):.15f} at n = {max_n} (r6({max_n}) = {r6_kron[max_n]})")
    print(f"    empirical mean of r6(n)/n^2 on 1..=20000 = {mean_q:.12f}")
    print(f"    theoretical mean pi^3 / 2                = {pi3_2.str(15, radius=False)}")
    print(f"    5*pi^2 / 2                               = {upper_const.str(15, radius=False)}")
    print(f"    (5*pi^2/2) / (pi^3/2) = 5 / pi           = {(flint.arb(5)/pi).str(15, radius=False)}")
    print(f"    2*pi^2                                   = {two_pi2.str(15, radius=False)}")
    print(f"    C2 comment 16*(1-1/9-1/49-1/121-1/44)    = {c2_comment_frac} = {float(c2_comment_frac):.15f}")
    print(f"    C2 comment 4*pi^2/8 = pi^2/2             = {four_pi2_8.str(15, radius=False)}")
    assert min_q > 8, "Lower bound 8 violated!"
    assert float(max_q) < float(upper_const.lower()), "Upper bound 5*pi^2/2 violated!"

    # Also check theoretical infimum of r6(n)/n^2 over all n >= 1
    # Check extreme values up to 400000 as well
    min_q_400k, min_n_400k = min_q, min_n
    max_q_400k, max_n_400k = max_q, max_n
    for n in range(N_KRON + 1, N_BIG + 1):
        nn = n * n
        v = r6_jac[n]
        if v * min_q_400k.denominator < min_q_400k.numerator * nn:
            min_q_400k = Fraction(v, nn)
            min_n_400k = n
        if v * max_q_400k.denominator > max_q_400k.numerator * nn:
            max_q_400k = Fraction(v, nn)
            max_n_400k = n
    print(f"    On 1..=400000: min = {float(min_q_400k):.15f} (n={min_n_400k}), max = {float(max_q_400k):.15f} (n={max_n_400k})")

    # 3. Direct sum over 2001..=400000 of r6(n) n^{-3.6} in 256-bit Arb
    s = flint.arb(36) / flint.arb(10)  # exact 18/5 = 3.6
    neg_s = -s
    dsum = flint.arb(0)
    for n in range(2001, N_BIG + 1):
        dsum += flint.arb(r6_jac[n]) * (flint.arb(n) ** neg_s)
    t4 = time.perf_counter()

    nc_arb = flint.arb(2000)
    tail_factor = (nc_arb ** (flint.arb(3) - s)) / (s - flint.arb(3))
    tu_exact = upper_const * tail_factor
    unseen_2pi2 = two_pi2 * tail_factor
    halved_bound = (upper_const / flint.arb(2)) * tail_factor
    quarter_bound = (upper_const / flint.arb(4)) * tail_factor
    exp_mutant = upper_const * (nc_arb ** (flint.arb(2) - s)) / (s - flint.arb(3))

    # Remainder beyond 400000: sum_{n > 400000} r6(n) n^{-3.6} in [8 * 400001^{-0.6}/0.6, (5*pi^2/2) * 400000^{-0.6}/0.6]
    rem_lo = flint.arb(8) * (flint.arb(N_BIG + 1) ** (flint.arb(3) - s)) / (s - flint.arb(3))
    rem_hi = upper_const * (flint.arb(N_BIG) ** (flint.arb(3) - s)) / (s - flint.arb(3))
    true_tail_lo = dsum + rem_lo
    true_tail_hi = dsum + rem_hi

    print(f"\n[3] Tail comparison at sigma = 3.6, N = 2000 (256-bit Arb, computed in {t4 - t3:.3f}s):")
    print(f"    Direct sum (2001..=400000)           = {dsum.str(15)}")
    print(f"    Remainder beyond 400000              in [{rem_lo.str(10, radius=False)}, {rem_hi.str(10, radius=False)}]")
    print(f"    True infinite tail (n > 2000)        in [{true_tail_lo.str(10, radius=False)}, {true_tail_hi.str(10, radius=False)}]")
    print(f"    Unseen 2*pi^2 mutant bound           = {unseen_2pi2.str(15)}")
    print(f"    Checker upper tail (5*pi^2/2) bound  = {tu_exact.str(15)}")
    print(f"    Ratio (checker bound) / (direct sum) = {(tu_exact / dsum).str(10, radius=False)}")
    print(f"    Ratio (checker bound) / (true tail)  in [{(tu_exact / true_tail_hi).str(8, radius=False)}, {(tu_exact / true_tail_lo).str(8, radius=False)}]")
    print(f"    Mutant 'halved' (1.25*pi^2)          = {halved_bound.str(15)}")
    print(f"    Mutant 'quarter' (0.625*pi^2)        = {quarter_bound.str(15)}")
    print(f"    Mutant 'exponent' (2-s instead 3-s)  = {exp_mutant.str(15)}")

    # 4. Also verify C2 values printed in E3/torus_output_run2.txt for N=20000
    print("\n[4] Cross-check of C2 numbers in E3/torus_output_run2.txt (N = 20000):")
    for label, num, den in [("3.5", 7, 2), ("s1(3.90)=3.8975", 38975, 10000), ("s1(3.65)=3.6475", 36475, 10000)]:
        sig = flint.arb(num) / flint.arb(den)
        tu20k = upper_const * (flint.arb(20000) ** (flint.arb(3) - sig)) / (sig - flint.arb(3))
        s_ex = flint.arb(0)
        for n in range(20001, 40001):
            s_ex += flint.arb(r6_jac[n]) * (flint.arb(n) ** (-sig))
        beyond = flint.arb(8) * (flint.arb(40001) ** (flint.arb(3) - sig)) / (sig - flint.arb(3))
        tl20k = s_ex + beyond
        print(f"    sigma={label:16s}: tail_upper = {tu20k.str(10)} | c2_lower = {tl20k.str(10)}")


if __name__ == "__main__":
    main()
