#!/usr/bin/env python3
"""V2b P-A: Independent non-vacuity and exact threshold test for `ArgBound.q5_ne_zero_arctan` (lean/ArgBound/Q5.lean).

Tests the EXACT Lean hypothesis `hA` of `q5_ne_zero_arctan`:
  A_b(sigma) = 2 * sum_{p prime, p = 2,3 mod 5} arctan(p^{-sigma}) + arcsin(5^{-sigma}) + arcsin(3 * 5^{-sigma}) < pi
against the F18 thresholds (1.136 [F18b], 1.133 [F18c], 1.1323 [F18e]) using BOTH:
  (1) 200-bit Arb ball arithmetic (python-flint), and
  (2) 80-dps mpmath arithmetic (independent Hurwitz-zeta Dirichlet L-function).
Also computes the exact crossing roots sigma_0* (A_0 = pi), sigma_b* (A_b = pi), and sigma_c* (A_c = pi).
"""
import datetime
import math
import flint
from flint import acb, arb, ctx
import mpmath as mp

ctx.prec = 200
mp.mp.dps = 80


def sieve_primes(limit: int):
    is_p = bytearray(b"\x01") * (limit + 1)
    is_p[0] = is_p[1] = 0
    for i in range(2, int(math.isqrt(limit)) + 1):
        if is_p[i]:
            is_p[i * i : limit + 1 : i] = bytearray(len(range(i * i, limit + 1, i)))
    return [i for i, v in enumerate(is_p) if v]


def mobius_table(limit: int):
    mu = [1] * (limit + 1)
    is_p = [True] * (limit + 1)
    for p in range(2, limit + 1):
        if is_p[p]:
            for j in range(p, limit + 1, p):
                is_p[j] = False
                mu[j] = -mu[j]
            p2 = p * p
            for j in range(p2, limit + 1, p2):
                mu[j] = 0
    return mu


N_PRIME = 100_000
K_MOB = 200
INERT = [p for p in sieve_primes(N_PRIME) if p % 5 in (2, 3)]
MU = mobius_table(K_MOB)
CHI5 = flint.dirichlet_char(5, 4)


def arb_Ab_Ac(sig_str: str):
    """Rigorous 200-bit Arb balls for A_b(sigma) [q5_ne_zero_arctan] and A_c(sigma) [F18c joint 5-part]."""
    a = arb(sig_str)
    P = arb(0)
    Pc = arb(0)
    for k in range(1, K_MOB + 1):
        mk = MU[k]
        if not mk:
            continue
        ka = a * k
        zk = ka.zeta()
        P += mk * zk.log() / k
        if k % 2:
            lk = acb(ka).dirichlet_l(CHI5).real
            Pc += mk * lk.log() / k
        else:
            Pc += mk * (zk * (1 - arb(5) ** (-ka))).log() / k
    err = arb(0, 6 * arb(2) ** (-(K_MOB + 1)))
    P_in = ((P + err) - arb(5) ** (-a) - (Pc + err)) / 2
    corr = arb(0)
    for p in INERT:
        x = arb(p) ** (-a)
        corr += 2 * x.atan() - 2 * x
    # Tail correction in [-(2/3) * N^{1-3a}/(3a-1), 0]
    tail_hi = (arb(2) / 3) * (arb(N_PRIME) ** (1 - 3 * a)) / (3 * a - 1)
    tail_ball = arb(0).union(-tail_hi)
    inert_atan = 2 * P_in + corr + tail_ball
    r5 = arb(5) ** (-a)
    p5_sep = r5.asin() + (3 * r5).asin()
    p5_joint = (4 * r5 / (1 + 3 * r5 * r5)).asin()
    return inert_atan + p5_sep, inert_atan + p5_joint


def mp_dirichlet_L5(s: mp.mpf) -> mp.mpf:
    return mp.power(5, -s) * (
        mp.zeta(s, mp.mpf(1) / 5)
        - mp.zeta(s, mp.mpf(2) / 5)
        - mp.zeta(s, mp.mpf(3) / 5)
        + mp.zeta(s, mp.mpf(4) / 5)
    )


def mp_A0_Ab_Ac(a: mp.mpf):
    """80-dps mpmath evaluation of A_0 (arcsin), A_b (q5_ne_zero_arctan), A_c (F18c joint)."""
    P = mp.mpf(0)
    Pc = mp.mpf(0)
    for k in range(1, K_MOB + 1):
        mk = MU[k]
        if not mk:
            continue
        ka = k * a
        zk = mp.zeta(ka)
        P += mp.mpf(mk) / k * mp.log(zk)
        if k % 2:
            Pc += mp.mpf(mk) / k * mp.log(mp_dirichlet_L5(ka))
        else:
            Pc += mp.mpf(mk) / k * mp.log(zk * (1 - mp.power(5, -ka)))
    P_in = (P - mp.power(5, -a) - Pc) / 2
    corr_atan = mp.mpf(0)
    corr_asin = mp.mpf(0)
    for p in INERT:
        x = mp.power(p, -a)
        corr_atan += 2 * mp.atan(x) - 2 * x
        corr_asin += 2 * mp.asin(x) - 2 * x
    r5 = mp.power(5, -a)
    p5_sep = mp.asin(r5) + mp.asin(3 * r5)
    p5_joint = mp.asin(4 * r5 / (1 + 3 * r5 * r5))
    return (
        2 * P_in + corr_asin + p5_sep,
        2 * P_in + corr_atan + p5_sep,
        2 * P_in + corr_atan + p5_joint,
    )


def bisect_root(fn, lo: str, hi: str, iters: int = 55) -> mp.mpf:
    a, b = mp.mpf(lo), mp.mpf(hi)
    fa = fn(a) - mp.pi
    fb = fn(b) - mp.pi
    assert fa > 0 and fb < 0
    for _ in range(iters):
        m = (a + b) / 2
        if fn(m) - mp.pi > 0:
            a = m
        else:
            b = m
    return (a + b) / 2


def main():
    print(f"=== V2b P-A: NON-VACUITY & EXACT THRESHOLD AUDIT OF q5_ne_zero_arctan ===")
    print(f"UTC={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    PI_ARB = arb.pi()
    print(f"pi (Arb) = {PI_ARB.str(20)}\n")

    print("--- 1. Rigorous 200-bit Arb Evaluation of Lean Hypothesis hA = (A_b(sigma) < pi) ---")
    for label, sg in [
        ("F18b certified threshold", "1.1360"),
        ("Below F18b (grid -0.001)", "1.1350"),
        ("F18c certified threshold", "1.1330"),
        ("F18e certified threshold", "1.1323"),
        ("q5_ne_zero (arcsin) safe", "1.1510"),
        ("q5_ne_zero (arcsin) fail", "1.1504"),
    ]:
        ab, ac = arb_Ab_Ac(sg)
        hA_true = bool(ab < PI_ARB)
        hA_false = bool(ab > PI_ARB)
        ac_true = bool(ac < PI_ARB)
        ac_false = bool(ac > PI_ARB)
        print(
            f"  sigma={sg} ({label:25s}): "
            f"A_b={ab.str(14)} => hA(A_b<pi)={'TRUE' if hA_true else ('FALSE' if hA_false else 'AMB'):5s} (A_b-pi={(ab-PI_ARB).str(8)}) | "
            f"A_c={ac.str(14)} => A_c<pi:{'TRUE' if ac_true else ('FALSE' if ac_false else 'AMB')}"
        )

    print("\n--- 2. Independent 80-dps mpmath Crossing Roots (A(sigma*) = pi) ---")
    # Use a slightly lighter inert list for fast root refinement, then certify bracket in 200-bit Arb!
    sig_b = bisect_root(lambda x: mp_A0_Ab_Ac(x)[1], "1.1355", "1.1360", iters=30)
    sig_c = bisect_root(lambda x: mp_A0_Ab_Ac(x)[2], "1.1324", "1.1326", iters=30)
    sig_0 = bisect_root(lambda x: mp_A0_Ab_Ac(x)[0], "1.1503", "1.1506", iters=30)
    print(f"  sigma_0* (q5_ne_zero, arcsin)        = {mp.nstr(sig_0, 12)}")
    print(f"  sigma_b* (q5_ne_zero_arctan / F18b)  = {mp.nstr(sig_b, 12)}")
    print(f"  sigma_c* (F18c joint p=5 bound)      = {mp.nstr(sig_c, 12)}")

    # Rigorously bracket sigma_b* in 200-bit Arb
    lo_b = mp.nstr(sig_b - mp.mpf("1e-7"), 10)
    hi_b = mp.nstr(sig_b + mp.mpf("1e-7"), 10)
    ab_lo, _ = arb_Ab_Ac(lo_b)
    ab_hi, _ = arb_Ab_Ac(hi_b)
    print(f"  Arb bracket for sigma_b*: A_b({lo_b}) > pi is {bool(ab_lo > PI_ARB)}; A_b({hi_b}) < pi is {bool(ab_hi < PI_ARB)}")


if __name__ == "__main__":
    main()
