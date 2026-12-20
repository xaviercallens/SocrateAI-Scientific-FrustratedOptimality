"""Stage 1 of Q7 independent numeric soundness check: system python3 + numpy ONLY (no python-flint in environment).
Evaluates |Z_S(sigma, theta)| at 200 random points of 20 random leaves (and 20 deepest o2 leaves) of
/mnt/data/xdev-cache/v2-f42/cert_cscl_2.400.json at sigma = 2.3975, 2.4000, and 2.4025, saves worst-case
coordinates to verify_v2/q7_worst_points.json for 50-digit mpmath cross-verification, and checks all 4000 points
per cohort exceed the checker's printed slack [0.0614880 +/- 2.57e-8].
"""
import json
import math
import os
import random
import numpy as np

REPO = "/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-f42-checker"
CERT_PATH = "/mnt/data/xdev-cache/v2-f42/cert_cscl_2.400.json"
OUT_JSON = os.path.join(REPO, "verify_v2/q7_worst_points.json")
CHECKER_PRINTED_SLACK_UPPER = 0.0614880 + 2.57e-8


def cscl_coefs_primitive(n_max: int) -> np.ndarray:
    """Own enumeration of CsCl from (2Z)^3 (+1) and (2Z+1)^3 (-1)."""
    a = np.zeros(n_max + 1, dtype=np.int64)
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


def primes_le(m: int) -> list[int]:
    return [c for c in range(2, m + 1) if all(c % d != 0 for d in range(2, int(math.isqrt(c)) + 1))]


def reconstruct_box_dyadic(path: list[int], dim: int) -> tuple[list[int], list[int], int]:
    depth = len(path)
    one = 1 << depth
    cn = [one] * dim
    hn = [one] * dim
    for e in path:
        axis, side = e // 2, e % 2
        hn[axis] //= 2
        cn[axis] = cn[axis] + hn[axis] if side == 1 else cn[axis] - hn[axis]
    return cn, hn, depth


def main() -> None:
    cert = json.load(open(CERT_PATH))
    M = int(cert["M"])
    N = int(cert["N"])
    leaves = cert["leaves"]
    pr = primes_le(M)
    dim = len(pr)
    assert M == 13 and N == 20000 and dim == 6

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
            smooth_a.append(int(a[n]))
            smooth_K.append(exps)
        else:
            nonsmooth_ns.append(n)
            nonsmooth_a.append(int(a[n]))

    s1, s2 = 2.3975, 2.4025
    hw = (s2 - s1) / 2.0
    R = math.sqrt(N)
    H = math.sqrt(3.0) / 2.0
    tail_f64 = ((R / (R - H)) ** (2.0 * s1)) * 4.0 * math.pi * ((R - H) ** (3.0 - 2.0 * s1)) / (2.0 * s1 - 3.0)
    ns_rem_f64 = sum(abs(c) * (n ** (-s1)) for n, c in zip(nonsmooth_ns, nonsmooth_a))
    E_f64 = sum(abs(c) * (n ** (-s1)) * math.log(n) * hw for n, c in zip(smooth_ns, smooth_a))
    slack_f64 = ns_rem_f64 + tail_f64 + E_f64

    print("=== Q7 STAGE 1: INDEPENDENT NUMPY CHECK (system python3, NO python-flint) ===")
    print(f"Smooth terms |S|={len(smooth_ns)}, non-smooth terms={len(nonsmooth_ns)}")
    print(f"f64 non-smooth(2.3975) = {ns_rem_f64:.12f}")
    print(f"f64 tail(2.3975,20000) = {tail_f64:.12f}")
    print(f"f64 strip E            = {E_f64:.12f}")
    print(f"f64 total slack        = {slack_f64:.12f} (checker printed [0.0614880 +/- 2.57e-8])")

    ns_arr = np.array(smooth_ns, dtype=np.float64)
    a_arr = np.array(smooth_a, dtype=np.float64)
    K_arr = np.array(smooth_K, dtype=np.float64)

    sigmas = [("2.3975", 2.3975), ("2.4000", 2.4000), ("2.4025", 2.4025)]
    weights = {s_str: a_arr * (ns_arr ** (-s_val)) for s_str, s_val in sigmas}

    py_rng = random.Random(20261220)
    np_rng = np.random.default_rng(20261220)
    random_20 = py_rng.sample(range(len(leaves)), 20)
    deepest_20 = sorted(range(len(leaves)), key=lambda i: len(leaves[i]), reverse=True)[:20]

    saved_records = []
    for cohort_name, indices in (
        ("20_uniform_random_leaves", random_20),
        ("20_deepest_leaves_near_minima", deepest_20),
    ):
        print(f"\n--- Cohort: {cohort_name} (20 leaves x 200 random points = 4000 evaluations/sigma) ---")
        cohort_min = {s_str: (float("inf"), -1, None, None, 0, None) for s_str, _ in sigmas}
        per_leaf_mins_s1 = []
        per_leaf_mins_s2 = []
        for leaf_idx in indices:
            path = leaves[leaf_idx]
            cn, hn, D = reconstruct_box_dyadic(path, dim)
            scale = math.pi / (1 << D)
            c_np = np.array(cn, dtype=np.float64) * scale
            h_np = np.array(hn, dtype=np.float64) * scale

            u = np_rng.uniform(-1.0, 1.0, size=(200, dim))
            pts = c_np[None, :] + u * h_np[None, :]
            phases = pts @ K_arr.T
            cos_p = np.cos(phases)
            sin_p = np.sin(phases)

            for s_str, _ in sigmas:
                w = weights[s_str]
                abs_vals = np.hypot(cos_p @ w, -(sin_p @ w))
                pos = int(np.argmin(abs_vals))
                val = float(abs_vals[pos])
                if s_str == "2.3975":
                    per_leaf_mins_s1.append((leaf_idx, len(path), val))
                elif s_str == "2.4025":
                    per_leaf_mins_s2.append((leaf_idx, len(path), val))
                if val < cohort_min[s_str][0]:
                    cohort_min[s_str] = (val, leaf_idx, cn, hn, D, [float(x) for x in u[pos]])
                assert val > CHECKER_PRINTED_SLACK_UPPER, (
                    f"Point below printed slack! cohort={cohort_name} leaf={leaf_idx} sigma={s_str} val={val}"
                )

        for s_str, _ in sigmas:
            min_v, l_idx, cn, hn, D, u_vec = cohort_min[s_str]
            print(
                f"  sigma={s_str}: min |Z_S| across 4000 pts = {min_v:.10f} "
                f"(leaf #{l_idx}, depth={D}), margin over printed slack = {min_v - CHECKER_PRINTED_SLACK_UPPER:+.8f}"
            )
            saved_records.append({
                "cohort": cohort_name,
                "sigma": s_str,
                "numpy_min": min_v,
                "leaf_idx": l_idx,
                "depth": D,
                "cn": cn,
                "hn": hn,
                "u": u_vec,
            })
        if cohort_name == "20_uniform_random_leaves":
            print("  Per-leaf min |Z_S| on the 20 random leaves (sigma=2.3975 vs sigma=2.4025):")
            for (li1, dp1, v1), (_, _, v2) in zip(per_leaf_mins_s1, per_leaf_mins_s2):
                print(f"    leaf #{li1:5d} (depth {dp1:2d}): min@2.3975={v1:.8f} (margin {v1-CHECKER_PRINTED_SLACK_UPPER:+.6f}), min@2.4025={v2:.8f} (margin {v2-CHECKER_PRINTED_SLACK_UPPER:+.6f})")

    with open(OUT_JSON, "w") as f:
        json.dump(saved_records, f, indent=2)
    print("\nALL 8000*3 POINT EVALUATIONS STRICTLY EXCEED CHECKER SLACK 0.0614880257.")


if __name__ == "__main__":
    main()
