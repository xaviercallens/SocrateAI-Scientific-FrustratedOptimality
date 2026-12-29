#!/usr/bin/env python3
"""Independent Verification VR-27 (PB2 Stage X) — Step 3b: Fast A2 [1.05, 2.40] Control & Minimal-q Sparse Subsets.

Uses 16 starts per grid point (phi_real = 0 + first 15 random starts of protocol seed 20261228; reduced from 65
per verification budget rule to stay well under the 240s wall-clock cap across all 136 grid points of [1.05, 2.40])
on A2 for N = 50,000, 100,000, 200,000 (Riesz k=2) and N = 100,000 (unsmoothed k=0), plus minimal-conductor subsets
for NaCl (with and without p=2) reaching sigma_C >= 1.85.
"""
import json
import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from step2_independent_zeros import (
    PRIMES_14,
    SmoothTorusSeries,
    crystal_coeffs,
    exact_r3,
    maximize_sigma_from_zero,
    solve_lm,
)

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PRIMES_12 = PRIMES_14[:12]


def main() -> None:
    t0 = time.time()
    print("=== VR-27 STEP 3b: FULL [1.05, 2.40] A2 CONTROL (16 STARTS) & MINIMAL-CONDUCTOR SUBSETS ===", flush=True)

    # 1. A2 negative control across ALL 136 grid points in [1.05, 2.40] (step 0.01)
    b_a2_200k = crystal_coeffs("a2", 200_000)
    rng_proto = np.random.default_rng(20261228)
    # Protocol seed 20261228: phi_real = 0 plus first 15 uniform random starts (16 total starts)
    starts_16 = [np.zeros(12)] + [rng_proto.uniform(-np.pi, np.pi, 12) for _ in range(15)]
    grid_a2 = np.round(np.arange(1.05, 2.4001, 0.01), 4)

    a2_results = {}
    for k_pow, label in ((2, "riesz2"), (0, "unsmoothed_k0")):
        a2_results[label] = {}
        Ns_test = [50_000, 100_000, 200_000] if k_pow == 2 else [100_000]
        for N_a2 in Ns_test:
            ta = time.time()
            s_a2 = SmoothTorusSeries(b_a2_200k[: N_a2 + 1], PRIMES_12, riesz_power=k_pow)
            zeros_found = []
            min_rel = (1.0, None)
            for sig in grid_a2:
                Aa, _, refa, _ = s_a2.weights_at_sigma(float(sig))
                for st in starts_16:
                    z, err = solve_lm(s_a2, Aa, refa, st, tol_rel=1e-12, max_iter=35)
                    rel = err / refa
                    if rel < min_rel[0]:
                        min_rel = (rel, float(sig))
                    if z is not None:
                        zeros_found.append(float(sig))
                        break
            a2_results[label][str(N_a2)] = {
                "grid": [1.05, 2.40, 0.01],
                "num_grid_points": len(grid_a2),
                "num_starts": len(starts_16),
                "zeros_found": zeros_found,
                "min_rel_F_over_ref": min_rel[0],
                "min_rel_at_sigma": min_rel[1],
                "seconds": round(time.time() - ta, 1),
            }
            print(
                f"  A2 ({label:13s}, N={N_a2:6d}, 136 pts in [1.05, 2.40], 16 starts): "
                f"zeros = {len(zeros_found)} {zeros_found[:8]}, "
                f"min |F|/|F|_ref = {min_rel[0]:.4e} (at sigma={min_rel[1]}) [{time.time()-ta:.1f}s]",
                flush=True,
            )

    # 2. Minimal-conductor NaCl subsets (both 2 in T and 2 not in T) for Stage-B feasibility (Task 4)
    print("\n--- Minimal-Conductor Subsets T for NaCl Stage-B Certificate Design (N = 200,000) ---", flush=True)
    r3_200k = exact_r3(200_000)
    b_nacl = crystal_coeffs("nacl", 200_000, r3_200k)
    rng = np.random.default_rng(20261229)

    subsets = [
        [2, 3, 5, 11, 17, 29],            # B1's odd primes + 2 (q_odd = 81,345, mod = 325,380)
        [2, 3, 5, 7, 11, 17, 23, 29],     # 8 primes incl. 2 (q_odd = 13,096,545)
        [2, 3, 5, 11, 17, 19, 23, 29],    # 8 primes incl. 2 (q_odd = 35,547,765)
        [2, 3, 5, 7, 11, 17, 19, 23, 29], # 9 primes incl. 2 (q_odd = 248,834,355)
        [2, 3, 5, 11, 17, 29, 41],        # q_odd = 3,335,145 + 2
        [3, 5, 11, 17, 29, 41],           # PURE ODD (no p=2!), q = 3,335,145
        [3, 5, 11, 29, 41],               # PURE ODD (no p=2!), q = 196,185
        [3, 5, 7, 11, 29, 41],            # PURE ODD (no p=2!), q = 1,373,295
        [3, 5, 11, 17, 41, 43],           # PURE ODD (no p=2!), q = 4,945,215
    ]
    sub_rows = []
    for sub in subsets:
        q_odd = 1
        for p in sub:
            if p != 2:
                q_odd *= p
        has2 = 2 in sub
        s_sub = SmoothTorusSeries(b_nacl, sub, riesz_power=2)
        As, _, refs, _ = s_sub.weights_at_sigma(1.81)
        b1_set = {3, 5, 11, 17, 29}
        phi_b1 = np.array([np.pi if p in b1_set else 0.0 for p in sub])
        cands = [phi_b1 + rng.normal(0, 0.25, len(sub)) for _ in range(8)] + [
            rng.uniform(-np.pi, np.pi, len(sub)) for _ in range(32)
        ]
        z_best = None
        best_s2 = -1.0
        for c0 in cands:
            z, _ = solve_lm(s_sub, As, refs, c0, tol_rel=1e-13, max_iter=40)
            if z is not None:
                sv = np.linalg.svd(s_sub.eval_FJ(As, z)[1], compute_uv=False)
                if sv[1] > best_s2:
                    best_s2 = float(sv[1]); z_best = z
        best_sc, best_ph = None, None
        if z_best is not None:
            best_sc, ph, _ = maximize_sigma_from_zero(s_sub, 1.81, z_best)
            best_ph = (ph / np.pi).tolist()
        eff_mod = 4 * q_odd if has2 else q_odd
        sub_rows.append({
            "T": sub,
            "has_2": has2,
            "q_odd": q_odd,
            "effective_modulus": eff_mod,
            "sigma_C_200k": best_sc,
            "phases_over_pi": best_ph,
        })
        sc_str = f"{best_sc:.6f} ({'>= 1.85!' if best_sc >= 1.85 else '< 1.85'})" if best_sc else "none"
        print(
            f"  T = {str(sub):30s} | q_odd = {q_odd:9d} (mod={eff_mod:9d}) | sigma_C(200k) = {sc_str}",
            flush=True,
        )

    out = {
        "a2_full_window_16starts": a2_results,
        "minimal_conductor_subsets_nacl": sub_rows,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    with open(os.path.join(OUT_DIR, "step3b_a2_and_sparse.json"), "w") as jf:
        json.dump(out, jf, indent=2)
    print(f"\n[DONE] Step 3b completed in {time.time()-t0:.2f}s -> saved step3b_a2_and_sparse.json", flush=True)


if __name__ == "__main__":
    main()
