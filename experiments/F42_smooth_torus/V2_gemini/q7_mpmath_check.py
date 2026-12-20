"""Stage 2 of Q7 independent numeric soundness check: 50-digit mpmath cross-verification (NO flint imported).
Recomputes slack and re-evaluates |Z_S(sigma, theta)| at 50 decimal digits at every cohort minimum saved by Stage 1.
"""
import json
import math
import os
import sys
import mpmath as mp

assert "flint" not in sys.modules
mp.mp.dps = 50

REPO = "/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-f42-checker"
IN_JSON = os.path.join(REPO, "verify_v2/q7_worst_points.json")
CHECKER_PRINTED_SLACK_UPPER = mp.mpf("0.0614880") + mp.mpf("2.57e-8")


def cscl_coefs_primitive(n_max: int) -> list[int]:
    a = [0] * (n_max + 1)
    lim = int(math.isqrt(n_max)) // 2 + 2
    for i in range(-lim, lim + 1):
        for j in range(-lim, lim + 1):
            for k in range(-lim, lim + 1):
                if not (i == 0 and j == 0 and k == 0):
                    np_sq = 4 * (i * i + j * j + k * k)
                    if np_sq <= n_max:
                        a[np_sq] += 1
                nn_sq = (2 * i + 1) ** 2 + (2 * j + 1) ** 2 + (2 * k + 1) ** 2
                if nn_sq <= n_max:
                    a[nn_sq] -= 1
    return a


def main() -> None:
    M, N = 13, 20000
    pr = [2, 3, 5, 7, 11, 13]
    dim = 6
    a = cscl_coefs_primitive(N)
    smooth_ns, smooth_a, smooth_K = [], [], []
    nonsmooth_ns, nonsmooth_a = [], []
    for n in range(1, N + 1):
        if a[n] == 0:
            continue
        rem = n
        exps = [0] * dim
        for j, p in enumerate(pr):
            while rem % p == 0:
                exps[j] += 1
                rem //= p
        if rem == 1:
            smooth_ns.append(n)
            smooth_a.append(a[n])
            smooth_K.append(exps)
        else:
            nonsmooth_ns.append(n)
            nonsmooth_a.append(a[n])

    s1 = mp.mpf("2.3975")
    s2 = mp.mpf("2.4025")
    hw = (s2 - s1) / 2
    R = mp.sqrt(mp.mpf(N))
    H = mp.sqrt(mp.mpf(3)) / 2
    tail_mp = mp.power(R / (R - H), 2 * s1) * 4 * mp.pi * mp.power(R - H, 3 - 2 * s1) / (2 * s1 - 3)
    ns_mp = mp.fsum(abs(c) * mp.power(mp.mpf(n), -s1) for n, c in zip(nonsmooth_ns, nonsmooth_a))
    E_mp = mp.fsum(abs(c) * mp.power(mp.mpf(n), -s1) * mp.log(mp.mpf(n)) * hw for n, c in zip(smooth_ns, smooth_a))
    slack_mp = ns_mp + tail_mp + E_mp

    print("\n=== Q7 STAGE 2: 50-DIGIT MPMATH CROSS-VERIFICATION (flint NOT imported) ===")
    print(f"50-digit non-smooth(2.3975) = {mp.nstr(ns_mp, 25)}")
    print(f"50-digit tail(2.3975,20000) = {mp.nstr(tail_mp, 25)}")
    print(f"50-digit strip term E       = {mp.nstr(E_mp, 25)}")
    print(f"50-digit total slack        = {mp.nstr(slack_mp, 25)}")
    # Check inclusion in checker's printed ball [0.0614880 +/- 2.57e-8] -> Wait: arb.str(6) prints rounded decimal ball!
    print(f"|slack_mp - 0.0614880|      = {mp.nstr(abs(slack_mp - mp.mpf('0.0614880')), 8)} (<= 2.57e-8: {abs(slack_mp - mp.mpf('0.0614880')) <= mp.mpf('2.57e-8')})")
    assert abs(slack_mp - mp.mpf("0.0614880")) <= mp.mpf("2.57e-8")

    records = json.load(open(IN_JSON))
    for rec in records:
        sig = mp.mpf(rec["sigma"])
        D = rec["depth"]
        scale = mp.pi / mp.mpf(1 << D)
        theta = [(mp.mpf(rec["cn"][j]) + mp.mpf(rec["u"][j]) * mp.mpf(rec["hn"][j])) * scale for j in range(dim)]
        re = mp.mpf(0)
        im = mp.mpf(0)
        for i, n in enumerate(smooth_ns):
            w = mp.mpf(smooth_a[i]) * mp.power(mp.mpf(n), -sig)
            ph = mp.fsum(smooth_K[i][j] * theta[j] for j in range(dim) if smooth_K[i][j])
            re += w * mp.cos(ph)
            im -= w * mp.sin(ph)
        val_mp = mp.hypot(re, im)
        diff_np = abs(val_mp - mp.mpf(rec["numpy_min"]))
        print(
            f"  {rec['cohort']} sigma={rec['sigma']} leaf=#{rec['leaf_idx']}: "
            f"mpmath={mp.nstr(val_mp, 16)}, |mpmath - numpy|={mp.nstr(diff_np, 4)}, "
            f"margin={mp.nstr(val_mp - slack_mp, 10)}"
        )
        assert val_mp > CHECKER_PRINTED_SLACK_UPPER
        assert diff_np < mp.mpf("1e-13")
    assert "flint" not in sys.modules
    print("MPMATH 50-DIGIT CROSS-CHECK PASSED.")


if __name__ == "__main__":
    main()
