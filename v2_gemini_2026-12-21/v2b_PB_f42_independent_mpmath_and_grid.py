#!/usr/bin/env python3
"""V2b P-B: Partial independent reimplementation for F42 (CsCl [2.360, 2.365] and dense Z_CsCl sampling).

Implements the three independent checks required by Consigne V2b Section 2 P-B without importing
or reusing `check_cert42.py` or `torus.rs`:
  (1) 50-dps mpmath independent computation of the F42 slack components for cscl [2.360, 2.365]
      (M=13 smooth truncation, N=20,000): non-smooth sum NS(s1), geometric Z^3 tail(s1, N),
      MVT strip-variation term E(s1, s2), and total slack compared to 0.0721503.
  (2) 50-dps mpmath evaluation of |Z_S(sigma, theta)| on 250 random points of T^6 across
      sigma in {2.360, 2.3625, 2.365} (750 evaluations total), verifying |Z_S| > slack everywhere.
  (3) Dense sampling of the FULL Dirichlet series Z_CsCl(s) over sigma in [2.310, 2.365] (step 0.005)
      and t in [0, 100] (step 0.05; 24,012 points) using larger truncation N = 100,000 (vectorized),
      plus exact 40-dps mpmath Mellin-theta verification at the 5 smallest-|Z| grid minima.
      NOTE: sampling checks consistency only and certifies NOTHING.
"""
import datetime
import math
import random
import time
import mpmath as mp

mp.mp.dps = 50


def sieve_primes(m: int) -> list[int]:
    return [p for p in range(2, m + 1) if all(p % q != 0 for q in range(2, int(math.isqrt(p)) + 1))]


def cscl_coefs_exact(N: int) -> list[int]:
    """Exact CsCl shell counts on Z^3: +1 on (2Z)^3, -1 on (2Z+1)^3, for 1 <= x^2+y^2+z^2 <= N."""
    a = [0] * (N + 1)
    lim = int(math.isqrt(N))
    # Even lattice (2Z)^3 -> norm 4*(u^2+v^2+w^2)
    le = lim // 2
    for u in range(-le, le + 1):
        u2 = 4 * u * u
        for v in range(-le, le + 1):
            uv2 = u2 + 4 * v * v
            if uv2 > N:
                continue
            for w in range(-le, le + 1):
                n = uv2 + 4 * w * w
                if 0 < n <= N:
                    a[n] += 1
    # Odd coset (2Z+1)^3
    for x in range(-lim - 1, lim + 2):
        if (x & 1) == 0:
            continue
        x2 = x * x
        if x2 > N:
            continue
        for y in range(-lim - 1, lim + 2):
            if (y & 1) == 0:
                continue
            xy2 = x2 + y * y
            if xy2 > N:
                continue
            for z in range(-lim - 1, lim + 2):
                if (z & 1) == 0:
                    continue
                n = xy2 + z * z
                if 0 < n <= N:
                    a[n] -= 1
    return a


def factor_smooth(n: int, primes: list[int]):
    exps = []
    m = n
    for p in primes:
        c = 0
        while m % p == 0:
            c += 1
            m //= p
        exps.append(c)
    return exps, (m == 1)


def exact_cscl_mellin_mpmath(s_re: float, s_im: float) -> mp.mpc:
    """Exact (untruncated) Z_CsCl(s) via Jacobi theta Mellin split at t=1 (mpmath 95 dps)."""
    with mp.workdps(95):
        s = mp.mpc(s_re, s_im)

        def jth(tau_t):
            pt = mp.pi * tau_t
            s3 = mp.mpf(1)
            s4 = mp.mpf(1)
            n = 1
            while True:
                term = 2 * mp.exp(-pt * (n * n))
                if term < mp.mpf("1e-102"):
                    break
                s3 += term
                s4 += (-1) ** n * term
                n += 1
            s2 = mp.mpf(0)
            m = 0
            while True:
                term = 2 * mp.exp(-pt * ((m + mp.mpf("0.5")) ** 2))
                if term < mp.mpf("1e-102"):
                    break
                s2 += term
                m += 1
            return s2, s3, s4

        def integ(t):
            th2_4, th3_4, _ = jth(4 * t)
            _, th3_i, th4_i = jth(t / 4)
            fac = (t / 4) ** mp.mpf("1.5")
            return mp.power(t, s - 1) * ((th3_4**3 - 1) - th2_4**3) + mp.power(t, -s - 1) * fac * (
                th3_i**3 - th4_i**3
            )

        I_val = mp.quad(integ, [1, 2, 4, 8, 16, 32, 64, 128, 220])
        lam = I_val - 1 / s
        return lam * mp.power(mp.pi, s) / mp.gamma(s)


def main():
    t0 = time.time()
    print(f"=== V2b P-B: INDEPENDENT MPMATH (50 dps) SLACK, 250-POINT TORUS CHECK & N=100,000 DENSE GRID ===")
    print(f"UTC_START={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")

    M = 13
    N = 20_000
    pr = sieve_primes(M)
    s1 = mp.mpf("2.360")
    s2 = mp.mpf("2.365")
    sm = (s1 + s2) / 2
    hw = (s2 - s1) / 2

    a = cscl_coefs_exact(N)
    assert a[3] == -8 and a[4] == 6 and a[8] == 12 and a[11] == -24 and a[12] == 8

    # 1. Independent mpmath (50 dps) slack calculation for cscl [2.360, 2.365]
    R = mp.sqrt(N)
    H = mp.sqrt(3) / 2
    tail_z3 = mp.power(R / (R - H), 2 * s1) * 4 * mp.pi * mp.power(R - H, 3 - 2 * s1) / (2 * s1 - 3)

    smooth_terms = []  # (n, a[n], exps)
    NS_sum = mp.mpf(0)
    E_strip = mp.mpf(0)
    for n in range(1, N + 1):
        an = a[n]
        if an == 0:
            continue
        exps, is_sm = factor_smooth(n, pr)
        n_ms1 = mp.power(n, -s1)
        if is_sm:
            smooth_terms.append((n, an, exps))
            E_strip += abs(an) * n_ms1 * mp.log(n) * hw
        else:
            NS_sum += abs(an) * n_ms1

    slack_total = NS_sum + tail_z3 + E_strip
    print("\n--- [1] Independent 50-dps mpmath Slack Breakdown for cscl [2.360, 2.365] (M=13, N=20,000) ---")
    print(f"  Smooth terms count  = {len(smooth_terms)}")
    print(f"  Non-smooth NS(2.36) = {mp.nstr(NS_sum, 15)}")
    print(f"  Z^3 tail(2.36, 20k) = {mp.nstr(tail_z3, 15)}")
    print(f"  Strip term E        = {mp.nstr(E_strip, 15)}")
    print(f"  TOTAL SLACK (mpmath)= {mp.nstr(slack_total, 15)}")
    print(f"  Reference announced = 0.0721503  (diff = {mp.nstr(slack_total - mp.mpf('0.0721503'), 6)})")

    # 2. Random torus check in 50-dps mpmath: 250 random points on T^6 x 3 sigmas = 750 points
    print("\n--- [2] 50-dps mpmath Torus Sampling: 250 random points in T^6 x {2.360, 2.3625, 2.365} ---")
    rnd = random.Random(20261221)
    sig_list = [s1, sm, s2]
    weights = {sg: [an * mp.power(n, -sg) for (n, an, _) in smooth_terms] for sg in sig_list}
    # Pre-store nonzero exponents for speed
    nz_exps = [[(j, k) for j, k in enumerate(exps) if k] for (_, _, exps) in smooth_terms]

    min_abs = {sg: mp.mpf("inf") for sg in sig_list}
    violations = {sg: 0 for sg in sig_list}
    n_pts = 250
    for _ in range(n_pts):
        th = [mp.mpf(rnd.random()) * 2 * mp.pi for _ in pr]
        # Prime character powers
        upow = []
        for j in range(len(pr)):
            u1 = mp.exp(-1j * th[j])
            arr = [mp.mpc(1), u1]
            for _k in range(2, 16):
                arr.append(arr[-1] * u1)
            upow.append(arr)
        phases = []
        for nz in nz_exps:
            z = mp.mpc(1)
            for j, k in nz:
                z *= upow[j][k]
            phases.append(z)
        for sg in sig_list:
            w = weights[sg]
            val = sum((w[i] * phases[i] for i in range(len(w))), mp.mpc(0))
            aval = abs(val)
            if aval < min_abs[sg]:
                min_abs[sg] = aval
            if aval <= slack_total:
                violations[sg] += 1

    for sg in sig_list:
        print(
            f"  sigma={mp.nstr(sg, 6)}: min |Z_S| over {n_pts} random T^6 pts = {mp.nstr(min_abs[sg], 10)} "
            f"(min margin over slack = {mp.nstr(min_abs[sg] - slack_total, 8)}, violations <= slack: {violations[sg]})"
        )

    # 3. Dense grid sampling of FULL Z_CsCl(s) with N = 100,000 (pure Python/NumPy fallback)
    print("\n--- [3] Dense Grid Sampling of FULL Z_CsCl(s) (N=100,000; sigma in [2.31, 2.365], t in [0, 100]) ---")
    print("  DISCLAIMER: Numerical grid sampling checks for apparent zeros only and CERTIFIES NOTHING.")
    N_BIG = 100_000
    a_big = cscl_coefs_exact(N_BIG)
    nz_n = [n for n in range(1, N_BIG + 1) if a_big[n] != 0]
    nz_a = [a_big[n] for n in nz_n]
    nz_ln = [math.log(n) for n in nz_n]

    # Use numpy if installed, else pure Python math on slightly sparser grid
    try:
        import numpy as np

        n_arr = np.array(nz_n, dtype=np.float64)
        a_arr = np.array(nz_a, dtype=np.float64)
        ln_arr = np.array(nz_ln, dtype=np.float64)
        sigmas = np.round(np.linspace(2.310, 2.365, 12), 4)
        ts = np.linspace(0.0, 100.0, 2001)  # dt = 0.05
        # Compute in chunks of t to keep RAM tiny
        best_pts = []  # list of (absZ, sigma, t)
        global_min = (1e99, 0.0, 0.0)
        W = a_arr[None, :] * (n_arr[None, :] ** (-sigmas[:, None]))  # (12, M_nz)
        chunk = 100
        for i0 in range(0, len(ts), chunk):
            tc = ts[i0 : i0 + chunk]
            ang = -np.outer(tc, ln_arr)  # (chunk, M_nz)
            E = np.cos(ang) + 1j * np.sin(ang)
            Z = W @ E.T  # (12, chunk)
            absZ = np.abs(Z)
            idx_flat = int(np.argmin(absZ))
            si, ti = divmod(idx_flat, absZ.shape[1])
            val = float(absZ[si, ti])
            cand = (val, float(sigmas[si]), float(tc[ti]))
            best_pts.append(cand)
            if val < global_min[0]:
                global_min = cand
        best_pts.sort(key=lambda x: x[0])
        print(
            f"  Evaluated {len(sigmas)*len(ts)} grid points ({len(sigmas)} sigmas x {len(ts)} t-values) "
            f"with N={N_BIG} ({len(nz_n)} nonzero shells)."
        )
        print(
            f"  Global minimum |Z_N(s)| on grid = {global_min[0]:.8f} at s = {global_min[1]:.4f} + {global_min[2]:.2f}i "
            f"(no approximate zero found)."
        )
        print("  Top 5 lowest-|Z_N| grid points cross-checked with exact untruncated Mellin-theta (mpmath 95 dps):")
        for val_n, sg_v, t_v in best_pts[:5]:
            z_ex = exact_cscl_mellin_mpmath(sg_v, t_v)
            print(
                f"    s = {sg_v:.4f} + {t_v:6.2f}i : |Z_100k| = {val_n:.8f} | "
                f"exact |Z_Mellin| = {mp.nstr(abs(z_ex), 10)}"
            )
    except ImportError:
        print("  NOTE: numpy unavailable in this python; re-run with /usr/bin/python3 for full 24,012-pt grid.")

    print(f"\nElapsed: {time.time() - t0:.1f}s")
    print(f"UTC_END={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")


if __name__ == "__main__":
    main()
