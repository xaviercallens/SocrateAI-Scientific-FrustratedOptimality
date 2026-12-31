"""VR-30 Task 5 helper: audit all producer JSONs, M1/M2 fits, a posteriori extrapolation,
and analyze prime-tail / finite-N truncation effects for P up to 1597."""
import glob
import json
import math
import os
import numpy as np


def main():
    runs_dir = r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\runs"
    total_sec = 0.0
    print("=== Producer JSON audit ===")
    for p in sorted(glob.glob(os.path.join(runs_dir, "*.json"))):
        d = json.load(open(p))
        runs = d.get("runs", [])
        statuses = {}
        max_res = 0.0
        sigs = []
        slsqps = []
        for r in runs:
            st = r.get("slsqp_status")
            statuses[st] = statuses.get(st, 0) + 1
            if r.get("rel_residual") is not None:
                max_res = max(max_res, r["rel_residual"])
            if r.get("sigma") is not None:
                sigs.append(r["sigma"])
            if r.get("slsqp_sigma") is not None:
                slsqps.append(r["slsqp_sigma"])
        sec = d.get("seconds", 0.0)
        total_sec += sec
        smin = min(slsqps) if slsqps else 0.0
        smax_sl = max(slsqps) if slsqps else 0.0
        print(
            f"{os.path.basename(p):24s} nruns={len(runs):2d} n_z0={d.get('n_zero0')} "
            f"smax={d.get('sigma_max')} slsqp=[{smin:.6f},{smax_sl:.6f}] "
            f"max_res={max_res:.3e} statuses={statuses} sec={sec:.1f}"
        )
    print(f"Total JSON seconds: {total_sec:.1f}s ({total_sec/3600:.3f} h-core)")

    # Check M1 and M2 fits from ADDENDUM_PC0_a1.md
    print("\n=== Addendum a1 M1 / M2 fit audit ===")
    Ps = np.array([41.0, 97.0, 199.0])
    ys = np.array([1.8701, 1.8972, 1.9173])
    sinf, C, alpha = 2.095, 0.391, 0.149
    print("M1 (reported params 2.095, 0.391, 0.149):", [round(sinf - C * P ** (-alpha), 4) for P in [41, 97, 199, 401, 797, 1597]])
    # Exact 3-point fit for M1
    from scipy.optimize import root
    def f3(par):
        s0, c0, a0 = par
        return np.array([s0 - c0 * P ** (-a0) - y for P, y in zip(Ps, ys)])
    sol = root(f3, [2.095, 0.391, 0.149])
    s0, c0, a0 = sol.x
    print(f"M1 exact 3-pt fit: sigma_inf={s0:.6f}, C={c0:.6f}, alpha={a0:.6f}")
    print("M1 exact preds:", [round(s0 - c0 * P ** (-a0), 4) for P in [41, 97, 199, 401, 797, 1597]])

    b_m2, a_m2 = np.polyfit(np.log(Ps), ys, 1)
    print(f"M2 OLS polyfit: a={a_m2:.6f}, b={b_m2:.6f}")
    print("M2 (reported 1.7594 + 0.02993 ln P):", [round(1.7594 + 0.02993 * math.log(P), 4) for P in [41, 97, 199, 401, 797, 1597]])
    print("M2 OLS preds:", [round(a_m2 + b_m2 * math.log(P), 4) for P in [41, 97, 199, 401, 797, 1597]])

    # A posteriori extrapolation on last 3 points (401, 797, 1597)
    print("\n=== A posteriori extrapolation on P = 401, 797, 1597 ===")
    P3 = np.array([401.0, 797.0, 1597.0])
    for name, y3 in [("polished", np.array([1.9252, 1.9307, 1.9344])), ("slsqp", np.array([1.92527, 1.93077, 1.93448]))]:
        d1, d2 = y3[1] - y3[0], y3[2] - y3[1]
        r = d2 / d1
        lim_geom = y3[2] + d2 * r / (1.0 - r)
        a_est = -math.log(r) / math.log(2.0)
        sol3 = root(lambda par: np.array([par[0] - par[1] * P ** (-par[2]) - y for P, y in zip(P3, y3)]), [1.942, 0.5, 0.5])
        print(f"Last 3 ({name}): d1={d1:.5f}, d2={d2:.5f}, r={r:.4f}, alpha~{a_est:.4f}, geom_lim={lim_geom:.5f}, exact_power_lim={sol3.x[0]:.5f} (alpha={sol3.x[2]:.4f})")

    # Check WHY 199 -> 401 had a sharp drop vs 97 -> 199!
    # Compute sum_{n <= N, largest_prime(n) in (P1, P2]} |g(n)| * w(n) * n^-sigma
    print("\n=== Prime-shell weight analysis in g (N = 200000, sigma = 1.93) ===")
    tab = np.load(r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\exact_tables_N200000.npz")
    g = tab["g"]
    N = 200000
    # largest prime factor lpf(n)
    lpf = np.zeros(N + 1, dtype=np.int64)
    for p in range(2, N + 1):
        if lpf[p] == 0:
            lpf[p::p] = p
    n = np.arange(1, N + 1, dtype=np.float64)
    sigma = 1.93
    w_smooth = (1.0 - n / float(N)) ** 2
    wt_unw = np.abs(g[1 : N + 1]) * (n ** (-sigma))
    wt_sm = wt_unw * w_smooth
    # Also pure primes n = p only!
    is_p = (lpf[1 : N + 1] == np.arange(1, N + 1))
    edges = [0, 41, 97, 199, 401, 797, 1597, 3200, 10000, 50000, 200000]
    for a, b_ed in zip(edges[:-1], edges[1:]):
        mask = (lpf[1 : N + 1] > a) & (lpf[1 : N + 1] <= b_ed)
        mask_p = mask & is_p
        print(
            f"  lpf in ({a:6d}, {b_ed:6d}]: sum|g|*n^-s = {wt_unw[mask].sum():.5f}, "
            f"smoothed = {wt_sm[mask].sum():.5f}, primes-only smoothed = {wt_sm[mask_p].sum():.5f}"
        )

    # Also check how much weight lies beyond P=1597 in N <= 200000 AND beyond N=200000!
    mask_gt1597 = lpf[1 : N + 1] > 1597
    print(f"  TOTAL lpf > 1597 (within n <= 200000): unweighted = {wt_unw[mask_gt1597].sum():.5f}, smoothed = {wt_sm[mask_gt1597].sum():.5f}")
    # Also compute mean |dG/dsigma| near the P=199 zero
    d199 = json.load(open(os.path.join(runs_dir, "g_P199_N200000.json")))
    phi199 = d199["best"]["phi"]
    primes199 = d199["primes"]
    theta = np.zeros(N, dtype=np.float64)
    for pr, ph in zip(primes199, phi199):
        pk = pr
        while pk <= N:
            theta[pk - 1 :: pk] += ph
            pk *= pr
    dG_ds = np.sum(-g[1 : N + 1] * w_smooth * (n ** (-1.9173)) * np.log(n) * np.exp(1j * theta))
    print(f"  At P=199 best zero (sigma=1.9173): dG/dsigma = {dG_ds.real:+.4f} {dG_ds.imag:+.4f}i, |dG/dsigma| = {abs(dG_ds):.4f}")


if __name__ == "__main__":
    main()
