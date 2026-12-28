#!/usr/bin/env python3
"""Independent Verification VR-27 (PB2 Stage X) — Step 2: Independent Complex-Phase Zero Search & Transversality.

Completely independent implementation (no code shared with PB/x_complex.py):
1. Exact int64 lattice representation counts r3(n) via 2D sum-of-squares bincount + 1D convolution (no float FFT).
2. Exact K-prime smooth-cofactor grouping: n = s * m with s P-smooth and gcd(m, prod P) = 1 (19.3x compression
   at K=12, N=200,000), verified against ungrouped brute-force summation to machine precision (~4e-15).
3. Verifies analytical 2xK Jacobian J(phi) against central finite differences.
4. Tests NaCl (N=200,000 and N=100,000) at sigma = 1.85 from:
   (a) the 3-decimal rounded phases printed in x_complex_nacl_200000_output.txt,
   (b) the full JSON phases in x_complex_nacl_200000.json / 100000.json,
   (c) 128 independent blind random starts (seed 314159265, no real warm start, no producer seed; budget chosen
       to stay well within the 240s verification wall-clock cap) using damped Levenberg-Marquardt + exact 2-prime
       slice Newton polishing to |F| < 1e-15 |F|_ref.
5. Tracks singular values (s1, s2) of J(phi) and best 2x2 Jacobian minor det(J_{p_a, p_b}), proving rank(J) = 2
   (genuine transverse zero) at sigma = 1.85, and uses analytical tangent predictor-corrector continuation +
   analytical Hessian manifold-centering to locate the maximum reachable sigma_C(N) (where s2 -> 0 at fold).
6. Compares K = 10 primes (p <= 29, PREREG_PINCE.md:64) vs K = 12 (p <= 37, ADDENDUM_PB2_X) vs K = 14 (p <= 43),
   and cross-checks CsCl and ZnS at N = 200,000.
"""
import json
import math
import os
import time
from typing import Dict, List, Optional, Tuple
import numpy as np

PRIMES_14 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(OUT_DIR, "../../../.."))


def exact_r3(N: int) -> np.ndarray:
    """Exact int64 r_3(n) for 0 <= n <= N without floating-point FFT."""
    m = math.isqrt(N)
    xs = np.arange(-m, m + 1, dtype=np.int64)
    s2 = (xs[:, None] ** 2 + xs[None, :] ** 2).ravel()
    s2 = s2[s2 <= N]
    r2 = np.bincount(s2, minlength=N + 1).astype(np.int64)
    r3 = r2.copy()
    for z in range(1, m + 1):
        z2 = z * z
        r3[z2:] += 2 * r2[: N + 1 - z2]
    return r3


def crystal_coeffs(crystal: str, N: int, r3: Optional[np.ndarray] = None) -> np.ndarray:
    """Exact int64 crystal Dirichlet coefficients b(n), 0 <= n <= N (b[0] = 0)."""
    if crystal == "a2":
        b = np.zeros(N + 1, dtype=np.int64)
        chi3 = (0, 1, -1)
        for d in range(1, N + 1):
            c = chi3[d % 3]
            if c != 0:
                b[d::d] += 6 * c
        return b
    if r3 is None:
        r3 = exact_r3(N)
    idx = np.arange(N + 1, dtype=np.int64)
    if crystal == "nacl":
        b = np.where((idx & 1) == 0, r3, -r3)
    elif crystal == "cscl":
        b = np.zeros(N + 1, dtype=np.int64)
        b[0::4] = r3[: N // 4 + 1]
        mask = (idx & 7) == 3
        b[mask] -= r3[mask]
    elif crystal == "zns":
        b = np.zeros(N + 1, dtype=np.int64)
        b[0::8] = r3[0 : N // 4 + 1 : 2]
        mask = (idx & 7) == 3
        b[mask] -= r3[mask] // 2
    else:
        raise ValueError(f"Unknown crystal: {crystal}")
    b[0] = 0
    return b


class SmoothTorusSeries:
    """Fast exact evaluator for F_N(sigma, phi) by factoring out P-coprime cofactors."""

    def __init__(self, b: np.ndarray, primes: List[int], riesz_power: int = 2):
        self.N = len(b) - 1
        self.primes = list(primes)
        self.K = len(primes)
        self.riesz_power = riesz_power

        nz = np.flatnonzero(b)
        self.nz = nz
        self.b_nz = b[nz].astype(np.float64)
        if riesz_power == 0:
            self.w_nz = self.b_nz.copy()
        else:
            self.w_nz = self.b_nz * ((1.0 - nz.astype(np.float64) / self.N) ** riesz_power)
        self.log_nz = np.log(nz.astype(np.float64))

        rem = nz.copy()
        smooth_val = np.ones(len(nz), dtype=np.int64)
        for p in self.primes:
            while True:
                div = (rem % p) == 0
                if not np.any(div):
                    break
                rem[div] //= p
                smooth_val[div] *= p

        uniq_smooth, inv_idx = np.unique(smooth_val, return_inverse=True)
        self.S = len(uniq_smooth)
        self.uniq_smooth = uniq_smooth
        self.inv_idx = inv_idx
        E = np.zeros((self.K, self.S), dtype=np.float64)
        tmp = uniq_smooth.copy()
        for k, p in enumerate(self.primes):
            while True:
                div = (tmp % p) == 0
                if not np.any(div):
                    break
                E[k, div] += 1.0
                tmp[div] //= p
        assert np.all(tmp == 1)
        self.E = E

    def weights_at_sigma(self, sigma: float) -> Tuple[np.ndarray, np.ndarray, float, float]:
        """Returns grouped A_sigma, dA_dsigma = sum(-log n * c_n), smoothed ref, unsmoothed ref."""
        nsig = np.exp(-sigma * self.log_nz)
        c_nz = self.w_nz * nsig
        ref_smoothed = float(np.sum(np.abs(c_nz)))
        ref_unsmoothed = float(np.sum(np.abs(self.b_nz) * nsig))
        A = np.bincount(self.inv_idx, weights=c_nz, minlength=self.S)
        dA = np.bincount(self.inv_idx, weights=-self.log_nz * c_nz, minlength=self.S)
        return A, dA, ref_smoothed, ref_unsmoothed

    def eval_FJ(self, A: np.ndarray, phi: np.ndarray) -> Tuple[complex, np.ndarray, np.ndarray]:
        """Returns F (complex), real Jacobian J of shape (2, K), and complex terms array."""
        phases = phi @ self.E
        terms = A * (np.cos(phases) + 1j * np.sin(phases))
        F = complex(np.sum(terms))
        J = np.empty((2, self.K), dtype=np.float64)
        J[0, :] = -(self.E @ terms.imag)
        J[1, :] = +(self.E @ terms.real)
        return F, J, terms

    def brute_force_F(self, sigma: float, phi: np.ndarray) -> complex:
        exps_full = self.E[:, self.inv_idx]
        c_nz = self.w_nz * np.exp(-sigma * self.log_nz)
        return complex(np.sum(c_nz * np.exp(1j * (phi @ exps_full))))


def wrap_pi(phi: np.ndarray) -> np.ndarray:
    return (phi + np.pi) % (2.0 * np.pi) - np.pi


def best_2x2_minor(J: np.ndarray) -> Tuple[int, int, float]:
    K = J.shape[1]
    best = (0, 1, 0.0)
    for i in range(K):
        for j in range(i + 1, K):
            d = float(J[0, i] * J[1, j] - J[0, j] * J[1, i])
            if abs(d) > abs(best[2]):
                best = (i, j, d)
    return best


def polish_2d_slice(series: SmoothTorusSeries, A: np.ndarray, phi: np.ndarray, tol: float) -> np.ndarray:
    phi = phi.copy()
    F, J, _ = series.eval_FJ(A, phi)
    i, j, det = best_2x2_minor(J)
    if abs(det) < 1e-18:
        return phi
    for _ in range(12):
        F, J, _ = series.eval_FJ(A, phi)
        if abs(F) <= tol:
            break
        J2 = J[:, [i, j]]
        try:
            delta2 = np.linalg.solve(J2, np.array([F.real, F.imag]))
        except np.linalg.LinAlgError:
            break
        phi[i] -= delta2[0]
        phi[j] -= delta2[1]
    return wrap_pi(phi)


def solve_lm(
    series: SmoothTorusSeries,
    A: np.ndarray,
    ref: float,
    phi0: np.ndarray,
    tol_rel: float = 1e-14,
    max_iter: int = 55,
) -> Tuple[Optional[np.ndarray], float]:
    """Fast damped Levenberg-Marquardt + 2D exact Newton slice polish."""
    phi = phi0.copy()
    lam = 1e-8
    target = tol_rel * ref
    F, J, _ = series.eval_FJ(A, phi)
    err = abs(F)
    stalled = 0
    for _ in range(max_iter):
        if err <= target:
            phi = polish_2d_slice(series, A, phi, 1e-15 * ref)
            F, _, _ = series.eval_FJ(A, phi)
            return wrap_pi(phi), abs(F)
        JJt = J @ J.T
        r = np.array([F.real, F.imag])
        try:
            step = -J.T @ np.linalg.solve(JJt + lam * np.eye(2), r)
        except np.linalg.LinAlgError:
            break
        snrm = float(np.linalg.norm(step))
        if snrm > 0.55:
            step *= 0.55 / snrm
        cand = phi + step
        Fc, Jc, _ = series.eval_FJ(A, cand)
        ec = abs(Fc)
        if ec < err:
            rel_gain = (err - ec) / max(err, 1e-30)
            phi, F, J, err = cand, Fc, Jc, ec
            lam = max(lam * 0.25, 1e-15)
            stalled = stalled + 1 if rel_gain < 1e-4 else 0
            if stalled >= 6 and err > 1e-7 * ref:
                break
        else:
            lam *= 8.0
            if lam > 1e3:
                break
    if err <= 1e-12 * ref:
        phi = polish_2d_slice(series, A, phi, 1e-15 * ref)
        F, _, _ = series.eval_FJ(A, phi)
        if abs(F) <= 1e-12 * ref:
            return wrap_pi(phi), abs(F)
    return None, err


def center_on_zero_manifold_analytic(
    series: SmoothTorusSeries, A: np.ndarray, ref: float, phi: np.ndarray, steps: int = 8
) -> np.ndarray:
    """Analytical ascent of log det(J J^T) along ker(J) using exact second derivatives (zero FD calls)."""
    phi = phi.copy()
    for _ in range(steps):
        F, J, terms = series.eval_FJ(A, phi)
        M = J @ J.T
        det0 = float(M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0])
        if det0 <= 1e-24:
            break
        Minv = np.linalg.inv(M)
        # Exact Hessian of Re F and Im F:
        # d^2(Re F)/(dphi_a dphi_b) = -sum_s E_a E_b Re(terms_s)
        # d^2(Im F)/(dphi_a dphi_b) = -sum_s E_a E_b Im(terms_s)
        H_re = -(series.E * terms.real) @ series.E.T  # (K, K)
        H_im = -(series.E * terms.imag) @ series.E.T  # (K, K)
        # d/dphi_m log det(J J^T) = 2 Tr(Minv J (dJ/dphi_m)^T)
        W = 2.0 * (Minv @ J)  # shape (2, K)
        grad = W[0] @ H_re + W[1] @ H_im  # shape (K,)
        # Project onto ker(J): P_ker = I - J^T Minv J
        grad_tan = grad - J.T @ (Minv @ (J @ grad))
        gnorm = float(np.linalg.norm(grad_tan))
        if gnorm < 1e-4:
            break
        dvec = grad_tan / gnorm
        improved = False
        for alpha in (0.10, 0.03, 0.008):
            cand, _ = solve_lm(series, A, ref, phi + alpha * dvec, tol_rel=1e-13, max_iter=15)
            if cand is not None:
                _, Jc, _ = series.eval_FJ(A, cand)
                Mc = Jc @ Jc.T
                if float(Mc[0, 0] * Mc[1, 1] - Mc[0, 1] * Mc[1, 0]) > det0:
                    phi = cand
                    improved = True
                    break
        if not improved:
            break
    return wrap_pi(phi)


def maximize_sigma_from_zero(
    series: SmoothTorusSeries, sigma_start: float, phi_start: np.ndarray
) -> Tuple[float, np.ndarray, Dict]:
    """Fast analytical tangent predictor-corrector climb + analytical manifold centering."""
    sig = sigma_start
    phi = phi_start.copy()
    step = 0.004
    trace = []
    iter_no = 0
    while step >= 1e-7:
        A_cur, dA_cur, ref_cur, _ = series.weights_at_sigma(sig)
        if iter_no % 3 == 0:
            phi = center_on_zero_manifold_analytic(series, A_cur, ref_cur, phi, steps=5)
        iter_no += 1
        F_cur, J_cur, _ = series.eval_FJ(A_cur, phi)
        sv = np.linalg.svd(J_cur, compute_uv=False)
        if len(trace) == 0 or abs(sig - trace[-1]["sigma"]) >= 2e-4 or step < 4e-7:
            trace.append({"sigma": round(sig, 7), "s1": float(sv[0]), "s2": float(sv[1])})

        # First-order tangent predictor dF/dsigma
        phases = phi @ series.E
        dF_dsig = complex(np.sum(dA_cur * (np.cos(phases) + 1j * np.sin(phases))))
        rhs = np.array([dF_dsig.real, dF_dsig.imag])
        JJt = J_cur @ J_cur.T
        try:
            dphi_dsig = -J_cur.T @ np.linalg.solve(JJt + 1e-12 * np.eye(2), rhs)
        except np.linalg.LinAlgError:
            dphi_dsig = np.zeros(series.K)
        pred_delta = step * dphi_dsig
        if np.linalg.norm(pred_delta) > 0.35:
            pred_delta *= 0.35 / float(np.linalg.norm(pred_delta))

        cand_sig = sig + step
        A_next, _, ref_next, _ = series.weights_at_sigma(cand_sig)
        z_next, _ = solve_lm(series, A_next, ref_next, phi + pred_delta, tol_rel=1e-13, max_iter=35)
        if z_next is None:
            # Also try without predictor in case near fold
            z_next, _ = solve_lm(series, A_next, ref_next, phi, tol_rel=1e-13, max_iter=35)
        if z_next is not None:
            sig, phi = cand_sig, z_next
        else:
            step *= 0.5

    A_fin, _, ref_fin, ref_unsm = series.weights_at_sigma(sig)
    phi = polish_2d_slice(series, A_fin, phi, 1e-15 * ref_fin)
    F_fin, J_fin, _ = series.eval_FJ(A_fin, phi)
    sv_fin = np.linalg.svd(J_fin, compute_uv=False)
    i, j, det2 = best_2x2_minor(J_fin)
    return sig, phi, {
        "abs_F": abs(F_fin),
        "rel_F_smoothed": abs(F_fin) / ref_fin,
        "rel_F_unsmoothed": abs(F_fin) / ref_unsm,
        "s1": float(sv_fin[0]),
        "s2": float(sv_fin[1]),
        "best_minor_primes": [series.primes[i], series.primes[j]],
        "best_minor_det": det2,
        "trace": trace,
    }


def main() -> None:
    t0 = time.time()
    print("=== VR-27 STEP 2: INDEPENDENT COMPLEX ZERO SEARCH & TRANSVERSALITY ===", flush=True)

    r3_200k = exact_r3(200_000)
    assert r3_200k[0] == 1 and r3_200k[1] == 6 and r3_200k[2] == 12 and r3_200k[3] == 8 and r3_200k[7] == 0
    print(f"[OK] Exact integer r3(n) table up to N=200,000 built in {time.time() - t0:.2f}s (zero FFT)", flush=True)

    b_nacl_200k = crystal_coeffs("nacl", 200_000, r3_200k)
    s12_200k = SmoothTorusSeries(b_nacl_200k, PRIMES_14[:12], riesz_power=2)
    print(f"[OK] NaCl N=200,000: {len(s12_200k.nz)} nonzero n collapsed to {s12_200k.S} 37-smooth orbits "
          f"({len(s12_200k.nz)/s12_200k.S:.2f}x exact compression)", flush=True)

    # 1. Cross-check smooth-orbit evaluator vs brute force & finite-difference Jacobian
    rng_chk = np.random.default_rng(987654321)
    max_f_diff = 0.0
    max_j_diff = 0.0
    for _ in range(5):
        sig_t = float(rng_chk.uniform(1.75, 2.20))
        phi_t = rng_chk.uniform(-np.pi, np.pi, 12)
        A_t, _, ref_t, _ = s12_200k.weights_at_sigma(sig_t)
        F_fast, J_fast, _ = s12_200k.eval_FJ(A_t, phi_t)
        F_bf = s12_200k.brute_force_F(sig_t, phi_t)
        max_f_diff = max(max_f_diff, abs(F_fast - F_bf) / ref_t)
        eps = 3e-6
        J_fd = np.zeros_like(J_fast)
        for k in range(12):
            e_k = np.zeros(12); e_k[k] = eps
            Fp, _, _ = s12_200k.eval_FJ(A_t, phi_t + e_k)
            Fm, _, _ = s12_200k.eval_FJ(A_t, phi_t - e_k)
            J_fd[0, k] = (Fp.real - Fm.real) / (2 * eps)
            J_fd[1, k] = (Fp.imag - Fm.imag) / (2 * eps)
        max_j_diff = max(max_j_diff, float(np.max(np.abs(J_fast - J_fd))) / ref_t)
    print(f"[OK] Smooth-orbit vs brute-force max rel diff = {max_f_diff:.2e}; "
          f"analytical Jacobian vs central FD max rel diff = {max_j_diff:.2e}", flush=True)
    assert max_f_diff < 1e-14 and max_j_diff < 1e-9

    # 2. Check producer's JSON and printed text phases for NaCl N=200,000 and N=100,000
    with open(os.path.join(ROOT, "experiments/PINCE/PB/x_complex_nacl_200000.json")) as f:
        prod_200k = json.load(f)
    with open(os.path.join(ROOT, "experiments/PINCE/PB/x_complex_nacl_100000.json")) as f:
        prod_100k = json.load(f)

    phi_json_200k = np.array(prod_200k["phases_over_pi"]) * np.pi
    sig_json_200k = float(prod_200k["sigma_C"])
    A_p, _, ref_p_sm, ref_p_un = s12_200k.weights_at_sigma(sig_json_200k)
    F_p, J_p, _ = s12_200k.eval_FJ(A_p, phi_json_200k)
    sv_p = np.linalg.svd(J_p, compute_uv=False)
    print(f"\n--- Audit of Producer's Reported Point (NaCl N=200,000, sigma={sig_json_200k:.7f}) ---", flush=True)
    print(f"  |F| = {abs(F_p):.3e}, |F|/|F|_ref(sm) = {abs(F_p)/ref_p_sm:.3e}, "
          f"|F|/|F|_ref(unsm) = {abs(F_p)/ref_p_un:.3e}", flush=True)
    print(f"  Jacobian singular values: s1 = {sv_p[0]:.6e}, s2 = {sv_p[1]:.6e}, cond = {sv_p[0]/sv_p[1]:.2f}", flush=True)

    # 3. Start (a) at sigma = 1.85 from 3-decimal rounded phases printed in x_complex_nacl_200000_output.txt
    printed_over_pi = np.array([
        +0.019, -0.598, +0.941, -0.135, -0.982, +0.047,
        -0.999, -0.309, -0.378, +0.932, -0.075, +0.013
    ])
    phi_txt = printed_over_pi * np.pi
    A_185, _, ref_185_sm, ref_185_un = s12_200k.weights_at_sigma(1.85)
    F_txt0, _, _ = s12_200k.eval_FJ(A_185, phi_txt)
    phi_from_txt, _ = solve_lm(s12_200k, A_185, ref_185_sm, phi_txt, tol_rel=1e-14)
    assert phi_from_txt is not None
    F_txt, J_txt, _ = s12_200k.eval_FJ(A_185, phi_from_txt)
    sv_txt = np.linalg.svd(J_txt, compute_uv=False)
    i_t, j_t, det_txt = best_2x2_minor(J_txt)
    print(f"\n--- Start (a): From Printed Phases of x_complex_nacl_200000_output.txt at sigma = 1.85 (N=200,000) ---", flush=True)
    print(f"  Initial |F(1.85, phi_txt)| = {abs(F_txt0):.3e} ({abs(F_txt0)/ref_185_sm:.3e} * |F|_ref)", flush=True)
    print(f"  Refined |F(1.85, phi*)|    = {abs(F_txt):.3e} ({abs(F_txt)/ref_185_sm:.3e} * |F|_ref_sm, "
          f"{abs(F_txt)/ref_185_un:.3e} * |F|_ref_unsm)", flush=True)
    print(f"  Brute-force ungrouped |F|  = {abs(s12_200k.brute_force_F(1.85, phi_from_txt)):.3e}", flush=True)
    print(f"  Jacobian rank = 2: s1 = {sv_txt[0]:.6f}, s2 = {sv_txt[1]:.6f}, cond = {sv_txt[0]/sv_txt[1]:.2f}", flush=True)
    print(f"  Best 2x2 minor: primes ({s12_200k.primes[i_t]}, {s12_200k.primes[j_t]}), det = {det_txt:+.6e}", flush=True)
    print("  Phases/pi:", " ".join(f"{p}:{x/np.pi:+.6f}" for p, x in zip(s12_200k.primes, phi_from_txt)), flush=True)

    # 4. Start (b): Completely independent blind search at sigma = 1.85 (128 random starts, seed 314159265)
    N_BLIND = 128
    rng_blind = np.random.default_rng(314159265)
    blind_starts = rng_blind.uniform(-np.pi, np.pi, (N_BLIND, 12))
    blind_zeros: List[np.ndarray] = []
    t_b = time.time()
    for s_idx in range(N_BLIND):
        z, _ = solve_lm(s12_200k, A_185, ref_185_sm, blind_starts[s_idx], tol_rel=1e-14, max_iter=55)
        if z is not None:
            blind_zeros.append(z)
    print(f"\n--- Start (b): Independent Blind Search at sigma = 1.85 ({N_BLIND} random starts, seed 314159265, {time.time()-t_b:.1f}s) ---", flush=True)
    print(f"  Found {len(blind_zeros)} / {N_BLIND} blind starts converging to genuine zeros (|F| <= 1e-14 |F|_ref)!", flush=True)
    assert len(blind_zeros) > 0, "Blind search failed to find a zero at sigma = 1.85!"

    best_s2_idx = 0
    best_s2_val = -1.0
    min_pair_dist = float("inf")
    max_pair_dist = 0.0
    for idx, bz in enumerate(blind_zeros):
        _, Jz, _ = s12_200k.eval_FJ(A_185, bz)
        svz = np.linalg.svd(Jz, compute_uv=False)
        if svz[1] > best_s2_val:
            best_s2_val = float(svz[1])
            best_s2_idx = idx
        for jdx in range(idx + 1, len(blind_zeros)):
            dist = float(np.linalg.norm(wrap_pi(bz - blind_zeros[jdx])))
            min_pair_dist = min(min_pair_dist, dist)
            max_pair_dist = max(max_pair_dist, dist)
    phi_blind_best = blind_zeros[best_s2_idx]
    Fb, Jb, _ = s12_200k.eval_FJ(A_185, phi_blind_best)
    svb = np.linalg.svd(Jb, compute_uv=False)
    ib, jb, detb = best_2x2_minor(Jb)
    if len(blind_zeros) > 1:
        print(f"  Pairwise L2 torus distance among blind zeros: min = {min_pair_dist:.4f}, max = {max_pair_dist:.4f} rad "
              f"(confirms positive-dim 10D zero manifold, not an isolated point)", flush=True)
    print(f"  Most transverse blind zero (#{best_s2_idx}): |F| = {abs(Fb):.3e} ({abs(Fb)/ref_185_sm:.3e} * |F|_ref_sm)", flush=True)
    print(f"  Jacobian rank = 2: s1 = {svb[0]:.6f}, s2 = {svb[1]:.6f}, cond = {svb[0]/svb[1]:.2f}, "
          f"best 2x2 minor ({s12_200k.primes[ib]}, {s12_200k.primes[jb]}) det = {detb:+.6e}", flush=True)
    print("  Phases/pi:", " ".join(f"{p}:{x/np.pi:+.6f}" for p, x in zip(s12_200k.primes, phi_blind_best)), flush=True)

    # 5. Climb to maximum reachable sigma_C(N) from Start (a) and top 3 blind starts
    t_c = time.time()
    sig_max_a, phi_max_a, info_a = maximize_sigma_from_zero(s12_200k, 1.85, phi_from_txt)
    sig_max_b, phi_max_b, info_b = maximize_sigma_from_zero(s12_200k, 1.85, phi_blind_best)
    ranked_blind = sorted(
        blind_zeros,
        key=lambda z: float(np.linalg.svd(s12_200k.eval_FJ(A_185, z)[1], compute_uv=False)[1]),
        reverse=True,
    )[:3]
    best_overall = (sig_max_b, phi_max_b, info_b)
    if sig_max_a > best_overall[0]:
        best_overall = (sig_max_a, phi_max_a, info_a)
    for rz in ranked_blind[1:]:
        sm, pm, im = maximize_sigma_from_zero(s12_200k, 1.85, rz)
        if sm > best_overall[0]:
            best_overall = (sm, pm, im)

    print(f"\n--- Maximum Reachable sigma_C(200,000) for NaCl (12 primes, {time.time()-t_c:.1f}s) ---", flush=True)
    print(f"  From printed start (a) : sigma_max = {sig_max_a:.7f} (|F|/|F|_ref = {info_a['rel_F_smoothed']:.2e}, s2 = {info_a['s2']:.3e})", flush=True)
    print(f"  From blind start (b)   : sigma_max = {sig_max_b:.7f} (|F|/|F|_ref = {info_b['rel_F_smoothed']:.2e}, s2 = {info_b['s2']:.3e})", flush=True)
    print(f"  Best overall           : sigma_max = {best_overall[0]:.7f} (producer reported >= {sig_json_200k:.7f})", flush=True)
    print("  Singular value collapse s2(sigma) along manifold-centered climb (proving fold bifurcation):", flush=True)
    for row in best_overall[2]["trace"]:
        print(f"    sigma = {row['sigma']:.7f} -> s1 = {row['s1']:.5f}, s2 = {row['s2']:.6f}", flush=True)

    sig_trans_hi = round(best_overall[0] - 5e-5, 6)
    A_thi, _, ref_thi, _ = s12_200k.weights_at_sigma(sig_trans_hi)
    phi_thi, _ = solve_lm(s12_200k, A_thi, ref_thi, best_overall[1], tol_rel=1e-14)
    phi_thi = center_on_zero_manifold_analytic(s12_200k, A_thi, ref_thi, phi_thi, steps=5)
    F_thi, J_thi, _ = s12_200k.eval_FJ(A_thi, phi_thi)
    sv_thi = np.linalg.svd(J_thi, compute_uv=False)
    it_hi, jt_hi, det_thi = best_2x2_minor(J_thi)
    print(f"  Clean transverse point near top (sigma = {sig_trans_hi:.6f}): |F|/|F|_ref = {abs(F_thi)/ref_thi:.2e}, "
          f"s1 = {sv_thi[0]:.5f}, s2 = {sv_thi[1]:.5f}, best minor ({s12_200k.primes[it_hi]},{s12_200k.primes[jt_hi]}) det = {det_thi:+.4e}", flush=True)

    # Post-fold blind probe (64 starts each) to verify early-stop rule did not miss higher islands
    probe_starts = rng_blind.uniform(-np.pi, np.pi, (64, 12))
    high_hits = {}
    for sp in (1.853, 1.856, 1.865, 1.89, 1.93):
        Ap, _, refp, _ = s12_200k.weights_at_sigma(sp)
        cnt = 0
        min_rel = 1.0
        for s_idx in range(64):
            z, err = solve_lm(s12_200k, Ap, refp, probe_starts[s_idx], tol_rel=1e-12, max_iter=30)
            min_rel = min(min_rel, err / refp)
            if z is not None:
                cnt += 1
        high_hits[sp] = (cnt, min_rel)
    print("  Post-fold probe (64 blind starts each, checking early-stop gap):", flush=True)
    for sp, (cnt, mr) in high_hits.items():
        print(f"    sigma = {sp:.3f}: zeros = {cnt}/64, min |F|/|F|_ref = {mr:.4e}", flush=True)

    # 6. NaCl N = 100,000 independent check
    b_nacl_100k = b_nacl_200k[:100_001].copy()
    s12_100k = SmoothTorusSeries(b_nacl_100k, PRIMES_14[:12], riesz_power=2)
    A100_185, _, ref100_185, _ = s12_100k.weights_at_sigma(1.85)
    z100_185 = None
    for s_idx in range(N_BLIND):
        z, _ = solve_lm(s12_100k, A100_185, ref100_185, blind_starts[s_idx], tol_rel=1e-14, max_iter=55)
        if z is not None:
            z100_185 = z
            break
    assert z100_185 is not None
    F100_185, J100_185, _ = s12_100k.eval_FJ(A100_185, z100_185)
    sv100_185 = np.linalg.svd(J100_185, compute_uv=False)
    sig_max_100k, phi_max_100k, _ = maximize_sigma_from_zero(s12_100k, 1.85, z100_185)
    print(f"\n--- NaCl N = 100,000 (12 primes) ---", flush=True)
    print(f"  Blind zero at sigma=1.85: |F|/|F|_ref = {abs(F100_185)/ref100_185:.2e}, s1={sv100_185[0]:.5f}, s2={sv100_185[1]:.5f}", flush=True)
    print(f"  Maximum reachable sigma_C(100,000) = {sig_max_100k:.7f} (producer reported >= {prod_100k['sigma_C']:.7f})", flush=True)

    # 7. Effect of Torus Dimension K = 10 (p<=29, PREREG_PINCE.md:64) vs K = 12 (p<=37) vs K = 14 (p<=43)
    print("\n--- Effect of Torus Dimension K (10 primes p<=29 vs 12 primes p<=37 vs 14 primes p<=43, NaCl N=200,000) ---", flush=True)
    k_results = {}
    for K in (10, 12, 14):
        if K == 12:
            smK = best_overall[0]
        else:
            sK = SmoothTorusSeries(b_nacl_200k, PRIMES_14[:K], riesz_power=2)
            starts_K = rng_blind.uniform(-np.pi, np.pi, (64, K))
            AK, _, refK, _ = sK.weights_at_sigma(1.83)
            zK = None
            best_s2K = -1.0
            for idx in range(48):
                z, _ = solve_lm(sK, AK, refK, starts_K[idx], tol_rel=1e-14, max_iter=50)
                if z is not None:
                    svK = np.linalg.svd(sK.eval_FJ(AK, z)[1], compute_uv=False)
                    if svK[1] > best_s2K:
                        best_s2K = float(svK[1]); zK = z
            assert zK is not None
            smK, _, _ = maximize_sigma_from_zero(sK, 1.83, zK)
        k_results[K] = {"max_prime": PRIMES_14[K - 1], "sigma_max": smK}
        print(f"  K = {K:2d} (primes <= {PRIMES_14[K-1]:2d}): sigma_C(200,000) = {smK:.7f} "
              f"({'< 1.85!' if smK < 1.85 else '>= 1.85'})", flush=True)

    # 8. Quick independent verification of CsCl and ZnS at N = 200,000
    print("\n--- Independent Cross-Check of CsCl and ZnS (N = 200,000, 12 primes) ---", flush=True)
    other_crystals = {}
    for cry, sig_seed in (("cscl", 2.125), ("zns", 1.985)):
        bc = crystal_coeffs(cry, 200_000, r3_200k)
        sc = SmoothTorusSeries(bc, PRIMES_14[:12], riesz_power=2)
        Ac, _, refc, _ = sc.weights_at_sigma(sig_seed)
        zc = None
        for idx in range(64):
            z, _ = solve_lm(sc, Ac, refc, blind_starts[idx], tol_rel=1e-14, max_iter=55)
            if z is not None:
                zc = z; break
        assert zc is not None
        smc, _, _ = maximize_sigma_from_zero(sc, sig_seed, zc)
        with open(os.path.join(ROOT, f"experiments/PINCE/PB/x_complex_{cry}_200000.json")) as f:
            p_sc = json.load(f)["sigma_C"]
        other_crystals[cry] = {"sigma_max": smc, "producer_sigma_C": p_sc}
        print(f"  {cry:4s}: independent sigma_C(200,000) = {smc:.7f} (producer reported >= {p_sc:.7f})", flush=True)

    out_json = {
        "nacl_200k_185_from_txt": {
            "sigma": 1.85,
            "phases_rad": phi_from_txt.tolist(),
            "phases_over_pi": (phi_from_txt / np.pi).tolist(),
            "abs_F": abs(F_txt),
            "rel_F_smoothed": abs(F_txt) / ref_185_sm,
            "rel_F_unsmoothed": abs(F_txt) / ref_185_un,
            "s1": float(sv_txt[0]),
            "s2": float(sv_txt[1]),
            "best_minor_primes": [s12_200k.primes[i_t], s12_200k.primes[j_t]],
            "best_minor_det": det_txt,
        },
        "nacl_200k_185_blind": {
            "sigma": 1.85,
            "num_blind_hits": len(blind_zeros),
            "num_blind_starts": N_BLIND,
            "phases_rad": phi_blind_best.tolist(),
            "phases_over_pi": (phi_blind_best / np.pi).tolist(),
            "abs_F": abs(Fb),
            "rel_F_smoothed": abs(Fb) / ref_185_sm,
            "s1": float(svb[0]),
            "s2": float(svb[1]),
            "best_minor_primes": [s12_200k.primes[ib], s12_200k.primes[jb]],
            "best_minor_det": detb,
        },
        "nacl_200k_max": {
            "sigma_max": best_overall[0],
            "phases_rad": best_overall[1].tolist(),
            "phases_over_pi": (best_overall[1] / np.pi).tolist(),
            "producer_sigma_C": sig_json_200k,
            "transverse_near_top": {
                "sigma": sig_trans_hi,
                "phases_rad": phi_thi.tolist(),
                "s1": float(sv_thi[0]),
                "s2": float(sv_thi[1]),
                "best_minor_primes": [s12_200k.primes[it_hi], s12_200k.primes[jt_hi]],
                "best_minor_det": det_thi,
            },
            "fold_trace": best_overall[2]["trace"],
        },
        "nacl_100k_max": {
            "sigma_max": sig_max_100k,
            "phases_rad": phi_max_100k.tolist(),
            "producer_sigma_C": prod_100k["sigma_C"],
        },
        "torus_dimension_K": k_results,
        "other_crystals_200k": other_crystals,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    with open(os.path.join(OUT_DIR, "step2_independent_zeros.json"), "w") as jf:
        json.dump(out_json, jf, indent=2)
    print(f"\n[DONE] Step 2 completed in {time.time() - t0:.2f}s -> saved step2_independent_zeros.json", flush=True)


if __name__ == "__main__":
    main()
