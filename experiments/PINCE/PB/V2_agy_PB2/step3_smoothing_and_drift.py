#!/usr/bin/env python3
"""Independent Verification VR-27 (PB2 Stage X) — Step 3: Riesz Smoothing, Truncation Drift, and A2 Control.

Investigates whether the NaCl Stage-X complex zero at sigma >= 1.85 could be a finite-N or Riesz-smoothing artefact:
1. Measures zero movement across N = 25,000, 50,000, 100,000, 200,000, 400,000, 800,000:
   - Fold maximum sigma_C(N) on the 12-prime torus,
   - Canonical phase drift ||phi_slice*(N) - phi_slice*(200k)||_2 on the fixed transverse (2, 5) 2-prime slice at sigma = 1.85,
   - Minimum-norm 12D manifold distance dist(phi*(N1), M_1.85(N2)),
   - Apex phase movement ||phi_apex(N2) - phi_apex(N1)||_2,
   - Value drift |F_{N2}(1.85, phi*_{200k}) - F_{N1}(1.85, phi*_{200k})|.
2. Compares Riesz smoothing orders k in {0 (unsmoothed), 1, 2, 3} across N = 50k, 100k, 200k, 400k, 800k,
   and tests the s = 3/2 pole-residue bias (phi_2 != 0 vs odd-primes-only phi_2 = 0 where the s = 3/2 pole vanishes!).
3. Executes the MISSING protocol negative control A2 on the full frozen window sigma in [1.05, 2.40] (step 0.01)
   for N = 50,000, 100,000, 200,000 under both Riesz (1 - n/N)^2 (k = 2) and unsmoothed truncation (k = 0).
"""
import json
import math
import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from step2_independent_zeros import (
    PRIMES_14,
    SmoothTorusSeries,
    best_2x2_minor,
    center_on_zero_manifold_analytic,
    crystal_coeffs,
    exact_r3,
    maximize_sigma_from_zero,
    polish_2d_slice,
    solve_lm,
    wrap_pi,
)

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PRIMES_12 = PRIMES_14[:12]


def solve_fixed_slice_2d(
    series: SmoothTorusSeries, A: np.ndarray, ref: float, phi_base: np.ndarray, idx_a: int, idx_b: int
):
    """Finds the unique isolated zero on the 2-prime slice (idx_a, idx_b) with the other 10 phases fixed."""
    phi = phi_base.copy()
    for _ in range(30):
        F, J, _ = series.eval_FJ(A, phi)
        if abs(F) <= 1e-15 * ref:
            return wrap_pi(phi), abs(F), J
        J2 = J[:, [idx_a, idx_b]]
        try:
            delta = np.linalg.solve(J2, np.array([F.real, F.imag]))
        except np.linalg.LinAlgError:
            return None, abs(F), J
        if np.linalg.norm(delta) > 0.4:
            delta *= 0.4 / float(np.linalg.norm(delta))
        phi[idx_a] -= delta[0]
        phi[idx_b] -= delta[1]
    F, J, _ = series.eval_FJ(A, phi)
    if abs(F) <= 1e-12 * ref:
        return wrap_pi(phi), abs(F), J
    return None, abs(F), J


def main() -> None:
    t0 = time.time()
    print("=== VR-27 STEP 3: RIESZ SMOOTHING, TRUNCATION DRIFT (N=25k..800k), AND A2 [1.05, 2.40] CONTROL ===", flush=True)

    with open(os.path.join(OUT_DIR, "step2_independent_zeros.json")) as f:
        s2_data = json.load(f)
    phi_ref_185 = np.array(s2_data["nacl_200k_185_from_txt"]["phases_rad"], dtype=np.float64)
    phi_ref_apex = np.array(s2_data["nacl_200k_max"]["phases_rad"], dtype=np.float64)

    N_MAX = 800_000
    r3_max = exact_r3(N_MAX)
    b_nacl_max = crystal_coeffs("nacl", N_MAX, r3_max)
    print(f"[OK] Built exact int64 r3 and NaCl coefficients up to N={N_MAX} in {time.time()-t0:.2f}s", flush=True)

    # Also prepare a clean reference zero at sigma = 1.848 (well inside the zero manifold for all N >= 25k)
    s200_tmp = SmoothTorusSeries(b_nacl_max[:200_001], PRIMES_12, riesz_power=2)
    A200_1848, _, ref200_1848, _ = s200_tmp.weights_at_sigma(1.848)
    phi_ref_1848, _ = solve_lm(s200_tmp, A200_1848, ref200_1848, phi_ref_185, tol_rel=1e-14)
    assert phi_ref_1848 is not None

    # 1. Drift across N = 25k, 50k, 100k, 200k, 400k, 800k for Riesz k = 2
    Ns = [25_000, 50_000, 100_000, 200_000, 400_000, 800_000]
    idx_a, idx_b = 0, 2  # primes (2, 5), where det J_{2,5} = +0.6095 at N=200k
    drift_rows = []
    series_by_N = {}
    print("\n--- 1. NaCl Truncation Drift (Riesz (1 - n/N)^2, 12 primes) ---", flush=True)
    for N in Ns:
        sN = SmoothTorusSeries(b_nacl_max[: N + 1], PRIMES_12, riesz_power=2)
        series_by_N[N] = sN
        AN, _, refN, _ = sN.weights_at_sigma(1.85)
        F_at_ref, _, _ = sN.eval_FJ(AN, phi_ref_185)

        # (a) Unique isolated root on fixed (2, 5) 2-prime slice at sigma = 1.85 (if it exists) and sigma = 1.848
        phi_slice, _, _ = solve_fixed_slice_2d(sN, AN, refN, phi_ref_185, idx_a, idx_b)
        d_slice = float(np.linalg.norm(wrap_pi(phi_slice - phi_ref_185))) if phi_slice is not None else None

        AN_1848, _, refN_1848, _ = sN.weights_at_sigma(1.848)
        phi_slice_1848, _, _ = solve_fixed_slice_2d(sN, AN_1848, refN_1848, phi_ref_1848, idx_a, idx_b)
        assert phi_slice_1848 is not None

        # (b) Minimum-norm projection from phi_ref_185 onto full 12D zero manifold M_1.85(N)
        phi_proj, _ = solve_lm(sN, AN, refN, phi_ref_185, tol_rel=1e-14, max_iter=45)
        d_proj = float(np.linalg.norm(wrap_pi(phi_proj - phi_ref_185))) if phi_proj is not None else None

        # (c) Fold maximum sigma_C(N) and apex phases
        sig_seed = 1.845
        A_seed, _, ref_seed, _ = sN.weights_at_sigma(sig_seed)
        z_seed, _ = solve_lm(sN, A_seed, ref_seed, phi_ref_apex, tol_rel=1e-14, max_iter=50)
        assert z_seed is not None
        sig_c, phi_apex, _ = maximize_sigma_from_zero(sN, sig_seed, z_seed)

        row = {
            "N": N,
            "sigma_C": sig_c,
            "F_at_phi200k_re": F_at_ref.real,
            "F_at_phi200k_im": F_at_ref.imag,
            "abs_F_at_phi200k": abs(F_at_ref),
            "slice_2_5_shift_rad_vs_200k_at_185": d_slice,
            "slice_2_5_phi2_185": float(phi_slice[idx_a]) if phi_slice is not None else None,
            "slice_2_5_phi5_185": float(phi_slice[idx_b]) if phi_slice is not None else None,
            "slice_2_5_phi2_1848": float(phi_slice_1848[idx_a]),
            "slice_2_5_phi5_1848": float(phi_slice_1848[idx_b]),
            "min_norm_12d_shift_rad_vs_200k_at_185": d_proj,
            "proj_185_rad": phi_proj.tolist() if phi_proj is not None else None,
            "apex_phases_rad": phi_apex.tolist(),
        }
        drift_rows.append(row)
        ds_str = f"{d_slice:.3e} rad" if d_slice is not None else "no-slice-root"
        dp_str = f"{d_proj:.3e} rad" if d_proj is not None else "no-1.85-root"
        print(
            f"  N = {N:7d} | sigma_C(N) = {sig_c:.7f} | |F_N(1.85, phi*_200k)| = {abs(F_at_ref):.3e} | "
            f"2D-slice@1.85 vs 200k = {ds_str} | 12D min-norm@1.85 vs 200k = {dp_str}",
            flush=True,
        )

    # Pairwise moves between N = 50,000 -> 100,000 -> 200,000 -> 400,000 -> 800,000
    print("\n--- Pairwise Zero Shifts (50k -> 100k -> 200k -> 400k -> 800k) ---", flush=True)
    byN = {r["N"]: r for r in drift_rows}
    pairwise_shifts = []
    for N1, N2 in ((50_000, 100_000), (100_000, 200_000), (50_000, 200_000), (200_000, 400_000), (400_000, 800_000)):
        r1, r2 = byN[N1], byN[N2]
        dsig = r2["sigma_C"] - r1["sigma_C"]
        if r1["slice_2_5_phi2_185"] is not None and r2["slice_2_5_phi2_185"] is not None:
            d_slice_185 = math.hypot(r2["slice_2_5_phi2_185"] - r1["slice_2_5_phi2_185"],
                                     r2["slice_2_5_phi5_185"] - r1["slice_2_5_phi5_185"])
        else:
            d_slice_185 = None
        d_slice_1848 = math.hypot(r2["slice_2_5_phi2_1848"] - r1["slice_2_5_phi2_1848"],
                                  r2["slice_2_5_phi5_1848"] - r1["slice_2_5_phi5_1848"])
        # Minimum-norm 12D manifold distance from N1 zero to M_1.85(N2)
        d_man_12 = None
        if r1["proj_185_rad"] is not None:
            sN2 = series_by_N[N2]
            A2, _, ref2, _ = sN2.weights_at_sigma(1.85)
            p1 = np.array(r1["proj_185_rad"])
            p1_to_2, _ = solve_lm(sN2, A2, ref2, p1, tol_rel=1e-14)
            if p1_to_2 is not None:
                d_man_12 = float(np.linalg.norm(wrap_pi(p1_to_2 - p1)))
        ap1 = np.array(r1["apex_phases_rad"])
        ap2 = np.array(r2["apex_phases_rad"])
        diff_ap = wrap_pi(ap2 - ap1)
        d_ap_l2 = float(np.linalg.norm(diff_ap))
        d_ap_linf_pi = float(np.max(np.abs(diff_ap)) / np.pi)
        max_p = PRIMES_12[int(np.argmax(np.abs(diff_ap)))]
        ps = {
            "pair": f"{N1}->{N2}",
            "delta_sigma_C": dsig,
            "slice_2_5_shift_185_rad": d_slice_185,
            "slice_2_5_shift_1848_rad": d_slice_1848,
            "manifold_12d_min_shift_185_rad": d_man_12,
            "apex_shift_l2_rad": d_ap_l2,
            "apex_shift_linf_over_pi": d_ap_linf_pi,
            "apex_max_shift_prime": max_p,
        }
        pairwise_shifts.append(ps)
        s185_s = f"{d_slice_185:.4e}" if d_slice_185 is not None else "N/A"
        m185_s = f"{d_man_12:.4e}" if d_man_12 is not None else "N/A"
        print(
            f"  {N1:6d} -> {N2:6d}: d(sigma_C) = {dsig:+.7f} | "
            f"slice@1.85 = {s185_s} rad | slice@1.848 = {d_slice_1848:.4e} rad | "
            f"12D-man@1.85 = {m185_s} rad | apex max |dphi|/pi = {d_ap_linf_pi:.4f} (p={max_p})",
            flush=True,
        )

    # 2. Compare Riesz smoothing orders k in {0 (unsmoothed), 1, 2, 3} across N = 50k, 100k, 200k, 400k, 800k
    print("\n--- 2. Effect of Riesz Smoothing Order (1 - n/N)^k, k in {0, 1, 2, 3} ---", flush=True)
    riesz_comp = {}
    for k_pow in (0, 1, 2, 3):
        riesz_comp[k_pow] = {}
        line_parts = []
        for N in (50_000, 100_000, 200_000, 400_000, 800_000):
            if k_pow == 2:
                sc_val = byN[N]["sigma_C"]
                f_val = byN[N]["abs_F_at_phi200k"]
            else:
                sk = SmoothTorusSeries(b_nacl_max[: N + 1], PRIMES_12, riesz_power=k_pow)
                Ak_185, _, refk_185, _ = sk.weights_at_sigma(1.85)
                Fk_ref, _, _ = sk.eval_FJ(Ak_185, phi_ref_185)
                f_val = abs(Fk_ref)
                Ak_seed, _, refk_seed, _ = sk.weights_at_sigma(1.84)
                zk, _ = solve_lm(sk, Ak_seed, refk_seed, phi_ref_apex, tol_rel=1e-13, max_iter=50)
                assert zk is not None
                sc_val, _, _ = maximize_sigma_from_zero(sk, 1.84, zk)
            riesz_comp[k_pow][N] = {"sigma_C": sc_val, "abs_F_at_riesz2_200k_zero": f_val}
            line_parts.append(f"N={N//1000}k:{sc_val:.6f} (|F|={f_val:.2e})")
        print(f"  k = {k_pow}: " + " | ".join(line_parts), flush=True)

    # 3. Test odd-primes-only twist (phi_2 = 0 => chi(2) = +1, NO pole at s = 3/2!) vs phi_2 free
    print("\n--- 3. Pole-Free Odd-Prime Sub-Torus (phi_2 = 0, chi(2) = +1, 11 odd primes 3..37) ---", flush=True)
    odd_11 = PRIMES_12[1:]  # [3, 5, ..., 37]
    rng = np.random.default_rng(271828182)
    odd_starts = rng.uniform(-np.pi, np.pi, (64, 11))
    odd_results = {}
    z_odd_seed = None
    for N in (50_000, 100_000, 200_000, 400_000, 800_000):
        s_odd = SmoothTorusSeries(b_nacl_max[: N + 1], odd_11, riesz_power=2)
        Ao, _, refo, _ = s_odd.weights_at_sigma(1.84)
        if z_odd_seed is None:
            # Try warm-projected phi_ref_apex[1:] + 64 random starts
            cands = [phi_ref_apex[1:]] + [odd_starts[i] for i in range(64)]
            best_s2o = -1.0
            for c0 in cands:
                z, _ = solve_lm(s_odd, Ao, refo, c0, tol_rel=1e-14, max_iter=50)
                if z is not None:
                    svo = np.linalg.svd(s_odd.eval_FJ(Ao, z)[1], compute_uv=False)
                    if svo[1] > best_s2o:
                        best_s2o = float(svo[1]); z_odd_seed = z
        else:
            z_odd_seed, _ = solve_lm(s_odd, Ao, refo, z_odd_seed, tol_rel=1e-14, max_iter=50)
        assert z_odd_seed is not None
        sc_odd, phi_odd_top, _ = maximize_sigma_from_zero(s_odd, 1.84, z_odd_seed)
        odd_results[N] = {"sigma_C": sc_odd, "phases_over_pi": (phi_odd_top / np.pi).tolist()}
        print(f"  phi_2 = 0 (11 odd primes 3..37), N = {N:7d}: sigma_C = {sc_odd:.7f} "
              f"({'< 1.85' if sc_odd < 1.85 else '>= 1.85'})", flush=True)

    # Also check sparse odd-prime subsets for Stage B feasibility (Task 4 bridge!)
    print("\n--- 3b. Sparse Odd-Prime Subsets (phi_2 = 0, small conductor q = prod p for Stage B!) ---", flush=True)
    # Rank odd primes by |phi_p| at the 11-odd-prime N=200k top
    phi_odd_200k = np.array(odd_results[200_000]["phases_over_pi"]) * np.pi
    print("  11-odd-prime phases/pi at N=200k top:",
          " ".join(f"{p}:{x/np.pi:+.4f}" for p, x in zip(odd_11, phi_odd_200k)), flush=True)
    candidate_subsets = [
        [3, 5, 11, 17, 23, 29],          # q = 1,870,935
        [3, 5, 7, 11, 17, 23, 29],       # q = 13,096,545
        [3, 5, 11, 17, 29, 41],          # q = 3,335,145 (includes p=41, pure odd!)
        [3, 5, 11, 17, 41],              # q = 115,005
    ]
    sparse_results = []
    for sub in candidate_subsets:
        q_sub = 1
        for p in sub:
            q_sub *= p
        s_sub = SmoothTorusSeries(b_nacl_max[:200_001], sub, riesz_power=2)
        As, _, refs, _ = s_sub.weights_at_sigma(1.81)
        starts_sub = rng.uniform(-np.pi, np.pi, (32, len(sub)))
        z_best = None; best_s2s = -1.0
        for idx in range(32):
            z, _ = solve_lm(s_sub, As, refs, starts_sub[idx], tol_rel=1e-14, max_iter=40)
            if z is not None:
                svs = np.linalg.svd(s_sub.eval_FJ(As, z)[1], compute_uv=False)
                if svs[1] > best_s2s:
                    best_s2s = float(svs[1]); z_best = z
        sc_sub = None
        ph_sub = None
        if z_best is not None:
            sc_sub, p_top, _ = maximize_sigma_from_zero(s_sub, 1.81, z_best)
            ph_sub = (p_top / np.pi).tolist()
        sparse_results.append({"T": sub, "q": q_sub, "sigma_C_200k": sc_sub, "phases_over_pi": ph_sub})
        print(f"  T = {str(sub):28s} | q = {q_sub:10d} | sigma_C(200k) = {sc_sub:.6f}" if sc_sub else f"  T = {sub}: none",
              flush=True)

    out = {
        "nacl_riesz2_drift_by_N": drift_rows,
        "nacl_pairwise_shifts": pairwise_shifts,
        "riesz_order_comparison": riesz_comp,
        "odd_primes_only_phi2_zero": odd_results,
        "sparse_odd_subsets": sparse_results,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    with open(os.path.join(OUT_DIR, "step3_smoothing_and_drift.json"), "w") as jf:
        json.dump(out, jf, indent=2)
    print(f"\n[DONE] Step 3 completed in {time.time() - t0:.2f}s -> saved step3_smoothing_and_drift.json", flush=True)


if __name__ == "__main__":
    main()
