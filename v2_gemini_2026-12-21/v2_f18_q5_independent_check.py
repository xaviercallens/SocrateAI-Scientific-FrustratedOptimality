#!/usr/bin/env python3
"""Independent V2 reimplementation (mpmath 80 dps) of the four Q5 zero-free bounds (F18b/c/d/e & Q5.lean).

Written from the mathematical statements in PREREG.md (b.1, c.1, d.1) and Q5.lean without copying
producer code. Compares all four analytical levels on the critical thresholds:
  - Level 0 (Q5.lean `q5_ne_zero`, arcsin-only):       A0(sigma) < pi
  - Level 1 (Q5.lean `q5_ne_zero_arctan` / F18b):      Ab(sigma) < pi
  - Level 2 (F18c joint 5-part Moebius bound):         Ac(sigma) < pi
  - Level 3 (F18d/e support function at tilt phi):     D(sigma, phi) = pi*sin(phi) - R(sigma, phi) > 0
"""
import datetime
import math
import mpmath as mp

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


PRIMES_100K = sieve_primes(100_000)
INERT_100K = [p for p in PRIMES_100K if p % 5 in (2, 3)]
INERT_2000 = [p for p in INERT_100K if p <= 2000]
MU_220 = mobius_table(220)


def dirichlet_L_chi5(s: mp.mpf) -> mp.mpf:
    """L(s, (./5)) via Hurwitz zeta: 5^{-s} (zeta(s,1/5) - zeta(s,2/5) - zeta(s,3/5) + zeta(s,4/5))."""
    f5 = mp.power(5, -s)
    return f5 * (
        mp.zeta(s, mp.mpf(1) / 5)
        - mp.zeta(s, mp.mpf(2) / 5)
        - mp.zeta(s, mp.mpf(3) / 5)
        + mp.zeta(s, mp.mpf(4) / 5)
    )


def prime_zeta_inert(a: mp.mpf, K: int = 210) -> tuple[mp.mpf, mp.mpf]:
    """Return rigorous (lower, upper) enclosure of P_inert(a) = sum_{p=+-2 mod 5} p^{-a}."""
    P_all = mp.mpf(0)
    P_chi = mp.mpf(0)
    for k in range(1, K + 1):
        mk = MU_220[k]
        if mk == 0:
            continue
        ka = k * a
        zk = mp.zeta(ka)
        P_all += mp.mpf(mk) / k * mp.log(zk)
        if k % 2 == 1:
            lk = dirichlet_L_chi5(ka)
            P_chi += mp.mpf(mk) / k * mp.log(lk)
        else:
            P_chi += mp.mpf(mk) / k * mp.log(zk * (1 - mp.power(5, -ka)))
    err = mp.mpf(6) * mp.power(2, -(K + 1))
    val = (P_all - mp.power(5, -a) - P_chi) / 2
    return val - err, val + err


def eval_A0_Ab_Ac(sigma_str: str):
    """Return (lo, hi) intervals for A0 (Q5.lean arcsin), Ab (Q5.lean arctan / F18b), Ac (F18c)."""
    s = mp.mpf(sigma_str)
    pin_lo, pin_hi = prime_zeta_inert(s)
    # Exact correction up to N = 100_000:
    # For arctan: 2*arctan(x) - 2*x in [-(2/3)x^3, 0]
    # For arcsin: 2*arcsin(x) - 2*x in [0, +infty), specifically for 0 < x <= 0.5:
    #   arcsin(x) - x <= (x^3 / 6) / sqrt(1 - x^2)
    corr_atan = mp.mpf(0)
    corr_asin = mp.mpf(0)
    for p in INERT_100K:
        x = mp.power(p, -s)
        corr_atan += 2 * mp.atan(x) - 2 * x
        corr_asin += 2 * mp.asin(x) - 2 * x
    N = mp.mpf(100_000)
    tail_x3_hi = mp.power(N, 1 - 3 * s) / (3 * s - 1)
    # arctan sum enclosure
    s_atan_lo = 2 * pin_lo + corr_atan - (mp.mpf(2) / 3) * tail_x3_hi
    s_atan_hi = 2 * pin_hi + corr_atan
    # arcsin sum enclosure (N=100_000 => x < 10^{-5}, 1/sqrt(1-x^2) < 1.0001)
    s_asin_lo = 2 * pin_lo + corr_asin
    s_asin_hi = 2 * pin_hi + corr_asin + (mp.mpf(1) / 3) * mp.mpf("1.0001") * tail_x3_hi

    r5 = mp.power(5, -s)
    p5_sep = mp.asin(r5) + mp.asin(3 * r5)
    p5_joint = mp.asin(4 * r5 / (1 + 3 * r5 * r5))

    return {
        "A0": (s_asin_lo + p5_sep, s_asin_hi + p5_sep),
        "Ab": (s_atan_lo + p5_sep, s_atan_hi + p5_sep),
        "Ac": (s_atan_lo + p5_joint, s_atan_hi + p5_joint),
    }


def circle_max_Re_emiphi_g(r: mp.mpf, phi: mp.mpf, is_five: bool, M_grid: int = 4096) -> tuple[mp.mpf, mp.mpf]:
    """Rigorous (lower_sample, upper_taylor_bound) for max_{theta in [0,2pi]} Re(e^{-i*phi} g(r e^{i*theta})).

    Uses 2nd-order Taylor upper bound on M_grid uniform subintervals of [0, 2*pi]:
      f(theta) = Re(e^{-i*phi} G(r e^{i*theta})),
      |f''(theta)| <= |z G'(z)| + |z^2 G''(z)| uniformly on |z| = r.
      For G(z) = Log(1-z) - Log(1+z):
        z G'(z) = -2z/(1-z^2),  z^2 G''(z) = -4z^3/(1-z^2)^2  => B2 = 2r/(1-r^2) + 4r^3/(1-r^2)^2
      For G5(w) = Log(1-w) - Log(1+3w):
        w G5'(w) = -w/(1-w) - 3w/(1+3w), w^2 G5''(w) = -w^2/(1-w)^2 + 9w^2/(1+3w)^2
        => B2 = r/(1-r) + 3r/(1-3r) + r^2/(1-r)^2 + 9r^2/(1-3r)^2.
    """
    cphi = mp.cos(phi)
    sphi = mp.sin(phi)
    if not is_five:
        B2 = 2 * r / (1 - r * r) + 4 * (r**3) / ((1 - r * r) ** 2)
    else:
        B2 = r / (1 - r) + 3 * r / (1 - 3 * r) + (r * r) / ((1 - r) ** 2) + 9 * (r * r) / ((1 - 3 * r) ** 2)

    two_pi = 2 * mp.pi
    d = mp.pi / M_grid  # half-width of each of M_grid intervals
    best_lo = mp.mpf("-inf")
    best_hi = mp.mpf("-inf")
    emiphi = cphi - 1j * sphi
    for j in range(M_grid):
        th = (j + mp.mpf("0.5")) * (two_pi / M_grid)
        z = r * mp.exp(1j * th)
        if not is_five:
            gz = mp.log(1 - z) - mp.log(1 + z)
            zgp = -2 * z / (1 - z * z)
        else:
            gz = mp.log(1 - z) - mp.log(1 + 3 * z)
            zgp = -z / (1 - z) - 3 * z / (1 + 3 * z)
        # f(theta) = Re(e^{-i*phi} G(z)), f'(theta) = Re(e^{-i*phi} * i * z * G'(z))
        val = mp.re(emiphi * gz)
        deriv = mp.re(emiphi * 1j * zgp)
        if val > best_lo:
            best_lo = val
        up = val + abs(deriv) * d + mp.mpf("0.5") * B2 * d * d
        if up > best_hi:
            best_hi = up
    return best_lo, best_hi


def support_D_enclosure(sigma_str: str, j_milli: int) -> tuple[mp.mpf, mp.mpf, mp.mpf]:
    """Enclosure (D_lo, D_hi) of D(sigma, phi) = pi*sin(phi) - R(sigma, phi) for phi = pi/2 + j_milli/1000."""
    s = mp.mpf(sigma_str)
    phi = mp.pi / 2 + mp.mpf(j_milli) / 1000
    # Primes <= 2000 + p=5
    R_lo, R_hi = circle_max_Re_emiphi_g(mp.power(5, -s), phi, is_five=True, M_grid=2048)
    for p in INERT_2000:
        # Adaptive grid size: small for larger primes since B2 ~ 2 p^{-s}
        mg = 1024 if p < 50 else (256 if p < 300 else 64)
        lo, hi = circle_max_Re_emiphi_g(mp.power(p, -s), phi, is_five=False, M_grid=mg)
        R_lo += lo
        R_hi += hi
    # Tail p > 2000:
    # Upper bound on h_p: |g(z)| <= 2 artanh(|z|) = 2(|z| + |z|^3/3 + |z|^5/5 + ...) <= 2|z| + (2/3)|z|^3/(1 - |z|^2)
    # Lower bound on h_p: choose theta so -2 z e^{-i*phi} = 2|z| => Re(e^{-i*phi} g(z)) >= 2|z| - (2/3)|z|^3/(1 - |z|^2)
    pin_lo, pin_hi = prime_zeta_inert(s)
    head_p = sum((mp.power(p, -s) for p in INERT_2000), mp.mpf(0))
    tail_p_lo = pin_lo - head_p
    tail_p_hi = pin_hi - head_p
    r_max = mp.power(2000, -s)
    tail_cubic_hi = (mp.mpf(2) / 3) * (mp.power(2000, 1 - 3 * s) / (3 * s - 1)) / (1 - r_max * r_max)
    R_hi_total = R_hi + 2 * tail_p_hi + tail_cubic_hi
    R_lo_total = R_lo + 2 * tail_p_lo - tail_cubic_hi
    target = mp.pi * mp.sin(phi)
    # D = target - R => D_lo = target - R_hi_total, D_hi = target - R_lo_total
    return phi, target - R_hi_total, target - R_lo_total


def main():
    print(f"=== V2 INDEPENDENT MPMATH (80 dps) CHECK OF Q5 / F18b-e ===")
    print(f"UTC_TIMESTAMP={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    pi_val = mp.pi
    print(f"pi = {mp.nstr(pi_val, 25)}\n")

    print("--- 1. Four-Level Hierarchy Comparison (A0 vs Ab vs Ac vs pi) ---")
    test_sigmas = ["1.1733", "1.1510", "1.1504", "1.1503", "1.1500", "1.1360", "1.1350", "1.1330", "1.1325", "1.1323"]
    for sg in test_sigmas:
        res = eval_A0_Ab_Ac(sg)
        a0_lo, a0_hi = res["A0"]
        ab_lo, ab_hi = res["Ab"]
        ac_lo, ac_hi = res["Ac"]
        c0 = "CERT(<pi)" if a0_hi < pi_val else ("FAIL(>pi)" if a0_lo > pi_val else "AMB")
        cb = "CERT(<pi)" if ab_hi < pi_val else ("FAIL(>pi)" if ab_lo > pi_val else "AMB")
        cc = "CERT(<pi)" if ac_hi < pi_val else ("FAIL(>pi)" if ac_lo > pi_val else "AMB")
        print(
            f"  sigma={sg}: "
            f"A0=[{mp.nstr(a0_lo,10)}, {mp.nstr(a0_hi,10)}] {c0:9s} | "
            f"Ab=[{mp.nstr(ab_lo,10)}, {mp.nstr(ab_hi,10)}] {cb:9s} | "
            f"Ac=[{mp.nstr(ac_lo,10)}, {mp.nstr(ac_hi,10)}] {cc:9s}"
        )

    print("\n--- 2. Independent Tilted Support-Function Check (F18d phi<=pi/2 vs F18e phi>=pi/2) ---")
    for sg in ["1.1324", "1.1323", "1.1322"]:
        for j in [-10, 0, 25, 30, 35, 40, 45]:
            phi, d_lo, d_hi = support_D_enclosure(sg, j)
            verdict = "CERT(D>0)" if d_lo > 0 else ("FAIL(D<0)" if d_hi < 0 else "AMB")
            print(
                f"  sigma={sg}, phi=pi/2{j:+d}/1000 ({mp.nstr(phi,8)}): "
                f"D in [{mp.nstr(d_lo, 7)}, {mp.nstr(d_hi, 7)}] -> {verdict}"
            )


if __name__ == "__main__":
    main()
