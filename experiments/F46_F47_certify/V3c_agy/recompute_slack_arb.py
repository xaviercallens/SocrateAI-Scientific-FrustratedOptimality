"""Independent Arb recomputation of the three slack terms and pad check for cuprite [2.0975, 2.1025].
Written from scratch by the independent verifier (zero shared code with Rust frustopt).
Run with: PYTHON_ARB -I recompute_slack_arb.py
"""
import math
from fractions import Fraction
import flint
from flint import arb, ctx

PRIMES_13 = (2, 3, 5, 7, 11, 13)
N_MAX = 20000


def cuprite_weight_o_origin(x: int, y: int, z: int) -> int:
    """Cu2O (Pn-3m) in x4 cubic integer coordinates from Wyckoff 2a oxygen origin:
    O sites at (0,0,0) and (2,2,2) mod 4 carry weight +2;
    Cu sites at (1,1,1), (3,3,1), (3,1,3), (1,3,3) mod 4 carry weight -1.
    """
    m = (x & 3, y & 3, z & 3)
    if m == (0, 0, 0) or m == (2, 2, 2):
        return 2
    if m in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3)):
        return -1
    return 0


def enumerate_cuprite_shells_spatial(n_max: int) -> list[int]:
    a = [0] * (n_max + 1)
    r = math.isqrt(n_max)
    for x in range(-r, r + 1):
        x2 = x * x
        rem_x = n_max - x2
        ry = math.isqrt(rem_x)
        for y in range(-ry, ry + 1):
            xy2 = x2 + y * y
            rz = math.isqrt(n_max - xy2)
            for z in range(-rz, rz + 1):
                n = xy2 + z * z
                if n > 0:
                    w = cuprite_weight_o_origin(x, y, z)
                    if w:
                        a[n] += w
    return a


def poly_cube_trunc(c: list[int], n_max: int) -> list[int]:
    """Exact integer polynomial cube truncated at degree n_max."""
    nz = [(i, v) for i, v in enumerate(c) if v != 0 and i <= n_max]
    sq = [0] * (n_max + 1)
    for i, vi in nz:
        for j, vj in nz:
            ij = i + j
            if ij > n_max:
                break
            sq[ij] += vi * vj
    nz2 = [(i, v) for i, v in enumerate(sq) if v != 0]
    cb = [0] * (n_max + 1)
    for i, vi in nz2:
        for j, vj in nz:
            ij = i + j
            if ij > n_max:
                break
            cb[ij] += vi * vj
    return cb


def enumerate_cuprite_shells_theta(n_max: int) -> list[int]:
    """Completely independent algebraic route via Jacobi theta series in q:
    Theta_cuprite(q) = 2*(theta_3(q^16)^3 - 1 + theta_2(q^16)^3) - (1/2)*theta_2(q^4)^3.
    """
    th3_16 = [0] * (n_max + 1)
    th3_16[0] = 1
    k = 1
    while 16 * k * k <= n_max:
        th3_16[16 * k * k] += 2
        k += 1

    # theta_2(q^16) = sum_{m in Z} q^{16*(m + 1/2)^2} = sum_{m>=0} 2 * q^{4*(2m+1)^2}
    th2_16 = [0] * (n_max + 1)
    m = 0
    while True:
        deg = 4 * (2 * m + 1) ** 2
        if deg > n_max:
            break
        th2_16[deg] += 2
        m += 1

    # theta_2(q^4) = sum_{m in Z} q^{4*(m + 1/2)^2} = sum_{m>=0} 2 * q^{(2m+1)^2}
    th2_4 = [0] * (n_max + 1)
    m = 0
    while True:
        deg = (2 * m + 1) ** 2
        if deg > n_max:
            break
        th2_4[deg] += 2
        m += 1

    c3_16 = poly_cube_trunc(th3_16, n_max)
    c2_16 = poly_cube_trunc(th2_16, n_max)
    c2_4 = poly_cube_trunc(th2_4, n_max)

    a = [0] * (n_max + 1)
    for n in range(1, n_max + 1):
        assert c2_4[n] % 2 == 0, f"odd coefficient in theta_2(q^4)^3 at n={n}"
        a[n] = 2 * (c3_16[n] + c2_16[n]) - (c2_4[n] // 2)
    return a


def is_m_smooth(n: int, primes: tuple[int, ...] = PRIMES_13) -> bool:
    r = n
    for p in primes:
        while r % p == 0:
            r //= p
    return r == 1


def frac_to_arb(q: Fraction) -> arb:
    return arb(q.numerator) / arb(q.denominator)


def tail_cuprite_upper(sig: arb, n_max: int) -> arb:
    """2 * (sqrt(N)/(sqrt(N) - sqrt(3)/2))^(2*sig) * 4*pi*(sqrt(N) - sqrt(3)/2)^(3 - 2*sig) / (2*sig - 3)."""
    r = arb(n_max).sqrt()
    h = arb(3).sqrt() / arb(2)
    rmh = r - h
    two_s = arb(2) * sig
    return arb(2) * (r / rmh) ** two_s * (arb(4) * arb.pi() * rmh ** (arb(3) - two_s) / (two_s - arb(3)))


def tail_cuprite_c2_lower(sig: arb, n_max: int) -> arb:
    """C2 majorant-tail lower bound: 2 * sum_{N < n <= 2N} r3(n) n^{-sig} + 2 * 4*pi * int_{u0}^inf (u-h)^2 u^{-2*sig} du."""
    two_n = 2 * n_max
    r3 = [0] * (two_n + 1)
    lim = math.isqrt(two_n)
    for x in range(-lim, lim + 1):
        x2 = x * x
        ry = math.isqrt(two_n - x2)
        for y in range(-ry, ry + 1):
            xy2 = x2 + y * y
            rz = math.isqrt(two_n - xy2)
            for z in range(-rz, rz + 1):
                n = xy2 + z * z
                if n > n_max:
                    r3[n] += 1
    s_exact = arb(0)
    for n in range(n_max + 1, two_n + 1):
        if r3[n]:
            s_exact += arb(2 * r3[n]) * (arb(n) ** (-sig))
    h = arb(3).sqrt() / arb(2)
    u0 = arb(two_n).sqrt() + arb(2) * h
    two_s = arb(2) * sig
    t1 = u0 ** (arb(3) - two_s) / (two_s - arb(3))
    t2 = arb(2) * h * u0 ** (arb(2) - two_s) / (two_s - arb(2))
    t3 = (h * h) * u0 ** (arb(1) - two_s) / (two_s - arb(1))
    beyond = arb(2) * arb(4) * arb.pi() * (t1 - t2 + t3)
    return s_exact + beyond


def main() -> None:
    ctx.prec = 256
    print(f"python-flint version: {flint.__version__}, working precision: {ctx.prec} bits")

    a_spatial = enumerate_cuprite_shells_spatial(N_MAX)
    a_theta = enumerate_cuprite_shells_theta(N_MAX)
    assert a_spatial == a_theta, "MISMATCH between spatial Z^3 enumeration and Jacobi theta power series!"
    print(f"Algebraic cross-check PASS: spatial enumeration == Jacobi theta series for all 1 <= n <= {N_MAX}")

    smooth_shells = [(n, a_spatial[n]) for n in range(1, N_MAX + 1) if a_spatial[n] != 0 and is_m_smooth(n)]
    nonsmooth_shells = [(n, a_spatial[n]) for n in range(1, N_MAX + 1) if a_spatial[n] != 0 and not is_m_smooth(n)]
    print(f"Active 13-smooth shells <= {N_MAX}: {len(smooth_shells)} (first 6: {smooth_shells[:6]})")
    print(f"Active non-13-smooth shells <= {N_MAX}: {len(nonsmooth_shells)} (first 6: {nonsmooth_shells[:6]})")

    s1_q = Fraction(20975, 10000)
    s2_q = Fraction(21025, 10000)
    sm_q = (s1_q + s2_q) / 2
    hw_q = (s2_q - s1_q) / 2
    pad_q = Fraction(741, 100000)
    eps_search_q = Fraction(1, 10_000_000)  # 1e-7 in torus_g

    s1 = frac_to_arb(s1_q)
    sm = frac_to_arb(sm_q)
    hw = frac_to_arb(hw_q)
    pad = frac_to_arb(pad_q)
    eps_search = frac_to_arb(eps_search_q)

    # Three terms of the checker's strip slack on [2.0975, 2.1025]
    tail_s1 = tail_cuprite_upper(s1, N_MAX)
    ns_s1 = sum((arb(abs(c)) * (arb(n) ** (-s1)) for n, c in nonsmooth_shells), arb(0))
    e_mvt = sum((arb(abs(c)) * (arb(n) ** (-s1)) * arb(n).log() * hw for n, c in smooth_shells if n > 1), arb(0))
    e_convex = sum((arb(abs(c)) * (arb(n) ** (-s1) - arb(n) ** (-sm)) for n, c in smooth_shells if n > 1), arb(0))
    slack_check = tail_s1 + ns_s1 + e_mvt

    # Midpoint search terms at sigma = 2.10
    tail_sm = tail_cuprite_upper(sm, N_MAX)
    ns_sm = sum((arb(abs(c)) * (arb(n) ** (-sm)) for n, c in nonsmooth_shells), arb(0))
    slack_search_0 = tail_sm + ns_sm
    slack_search_padded = slack_search_0 + eps_search + pad

    # Three shift components of delta_slack = slack_check(s1, s2) - slack_0(sm)
    d_ns = ns_s1 - ns_sm
    d_tail = tail_s1 - tail_sm
    d_slack = e_mvt + d_ns + d_tail
    net_pad_margin = pad - d_slack
    full_search_minus_check = slack_search_padded - slack_check

    # C2 control reference values (sigma = 2.2 and sigma = s1 = 2.0975)
    s_ref = frac_to_arb(Fraction(22, 10))
    tail_22 = tail_cuprite_upper(s_ref, N_MAX)
    lower_22 = tail_cuprite_c2_lower(s_ref, N_MAX)
    lower_s1 = tail_cuprite_c2_lower(s1, N_MAX)

    # Also compute actual cuprite tail partial sum on 20000 < n <= 80000 to measure true tail conservatism
    a_80k = enumerate_cuprite_shells_spatial(80000)
    true_partial_tail_s1 = sum((arb(abs(a_80k[n])) * (arb(n) ** (-s1)) for n in range(N_MAX + 1, 80001) if a_80k[n]), arb(0))

    print("\n=== 1. Three terms of checker slack on [2.0975, 2.1025] (256-bit Arb) ===")
    print(f"  Term 1 - tail(s1=2.0975)       = {tail_s1.str(18)}")
    print(f"  Term 2 - NS(s1=2.0975)         = {ns_s1.str(18)}")
    print(f"  Term 3 - E_MVT(2.0975, 2.1025) = {e_mvt.str(18)}")
    print(f"           (exact convex E_sup   = {e_convex.str(18)}, MVT >= convex: {bool(e_mvt > e_convex)})")
    print(f"  TOTAL checker slack            = {slack_check.str(18)}")

    print("\n=== 2. Search slack at centre sm = 2.10 and pad 0.00741 check ===")
    print(f"  tail(sm=2.1000)                = {tail_sm.str(18)}")
    print(f"  NS(sm=2.1000)                  = {ns_sm.str(18)}")
    print(f"  unpadded search base (NS+tail) = {slack_search_0.str(18)}")
    print(f"  padded search slack (+1e-7+pad)= {slack_search_padded.str(18)}")
    print(f"  Shift 1: E(s1, s2)             = {e_mvt.str(18)}")
    print(f"  Shift 2: dNS = NS(s1)-NS(sm)   = {d_ns.str(18)}")
    print(f"  Shift 3: dtail = tail(s1)-t(sm)= {d_tail.str(18)}")
    print(f"  TOTAL delta_slack              = {d_slack.str(18)}")
    print(f"  pad                            = {pad.str(18)}")
    print(f"  pad - delta_slack              = {net_pad_margin.str(18)}")
    print(f"  slack_search - slack_check     = {full_search_minus_check.str(18)}")
    print(f"  ratio pad / delta_slack        = {(pad / d_slack).str(10)}")

    print("\n=== 3. C2 control cross-check and true partial tail (20001..80000) ===")
    print(f"  tail(2.2)                      = {tail_22.str(15)}")
    print(f"  C2 lower(2.2)                  = {lower_22.str(15)}")
    print(f"  tail(s1=2.0975)                = {tail_s1.str(15)}")
    print(f"  C2 lower(s1=2.0975)            = {lower_s1.str(15)}")
    print(f"  actual sum_{{20001<=n<=80000}} |a(n)| n^(-s1) = {true_partial_tail_s1.str(15)}")

    # Strict assertions against producer's printed cert_check_g balls
    rust_slack_ball = arb("0.1682787") + arb(0).union(arb("5.70e-7")) - arb(0).union(arb("5.70e-7"))
    # Note: fmt_iv(slack, 7) rounds mid to 7 sig digits (0.1682787, display rounding <= 5e-8) while +/- 5.70e-14 is the Iv radius!
    assert abs(slack_check - arb("0.1682787")) < arb("5e-8"), "slack_check disagrees with 7-digit printed midpoint!"
    assert pad > d_slack, "pad 0.00741 is NOT sufficient to cover delta_slack!"
    assert tail_22 > lower_22 and tail_s1 > lower_s1, "C2 inequality violated!"
    print("\nALL INDEPENDENT ARB ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
