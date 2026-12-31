#!/usr/bin/env python3
"""Independent cross-model verification script for CV1 (dual certificates & effective resistance).

Uses:
  1. Clarabel (interior-point conic SDP solver, tol=1e-13) on the PRIMAL Goemans-Williamson SDP:
       max <J, X>  s.t.  diag(X) = 1,  X in S^n_+
  2. Independent multi-start Burer-Monteiro / block-coordinate ascent primal check:
       max sum_{i,j} J_{ij} <v_i, v_j>  over unit vectors ||v_i||_2 = 1
  3. Fresh seed (987654321), non-WP5 distributions (NEVER +-J Erdos-Renyi, NEVER Gaussian J):
       - Weighted cycles of length L = 3..10 (800 frustrated + 160 unfrustrated = 960 instances),
         magnitudes Uniform(0.25, 4.0).
       - Fixed-edge-count uniform random graphs G(n, m) for n = 4..9 (480 instances),
         m ~ Uniform({n, ..., n(n-1)/2}), magnitudes Uniform(0.25, 4.0), signs Uniform({-1, +1}).
       - Deterministic adversarial edge-case suite probing disconnected satisfied networks,
         multiple discrete optima (both exact and inexact), boundary rank-degeneracy (lambda_2 = 0),
         and raw pseudoinverse b^T L^+ b vs range-checked effective resistance.
"""
from __future__ import annotations

import itertools
import json
import sys
from typing import Any

import clarabel
import numpy as np
import scipy.sparse as sp

SEED = 987654321
TOL_VAL = 1e-9
AMBIG = 1e-7
TOL_PSD = 1e-9
MARGIN = 1e-3


def solve_primal_sdp_clarabel(J: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    """Solve primal GW SDP max <J, X> s.t. diag(X) = 1, X >= 0 directly in Clarabel."""
    n = J.shape[0]
    idx = [(i, j) for j in range(n) for i in range(j + 1)]
    m = len(idx)
    q = np.zeros(m)
    diag_positions = []
    for k, (i, j) in enumerate(idx):
        if i == j:
            q[k] = -J[i, i]
            diag_positions.append(k)
        else:
            q[k] = -np.sqrt(2.0) * J[i, j]

    A_eq = sp.csc_matrix(
        (np.ones(n), (np.arange(n), np.array(diag_positions))),
        shape=(n, m),
    )
    A_psd = -sp.eye(m, format="csc")
    A = sp.vstack([A_eq, A_psd], format="csc")
    b = np.concatenate([np.ones(n), np.zeros(m)])
    P = sp.csc_matrix((m, m))

    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.tol_gap_abs = 1e-13
    settings.tol_gap_rel = 1e-13
    settings.tol_feas = 1e-13
    settings.max_iter = 500

    cones = [clarabel.ZeroConeT(n), clarabel.PSDTriangleConeT(n)]
    solver = clarabel.DefaultSolver(P, q, A, b, cones, settings)
    sol = solver.solve()
    status_str = str(sol.status)
    if "Solved" not in status_str:
        raise RuntimeError(f"Clarabel failed with status {status_str}")

    x_vec = np.array(sol.x, dtype=float)
    X_mat = np.zeros((n, n))
    for k, (i, j) in enumerate(idx):
        if i == j:
            X_mat[i, i] = x_vec[k]
        else:
            val = x_vec[k] / np.sqrt(2.0)
            X_mat[i, j] = val
            X_mat[j, i] = val

    dual_y = np.array(sol.z[:n], dtype=float)
    primal_val = float(-sol.obj_val)
    return primal_val, X_mat, dual_y


def burer_monteiro_primal(J: np.ndarray, rng: np.random.Generator, restarts: int = 6, iters: int = 400) -> float:
    """Independent solver-free lower bound on GW SDP via rank-n block-coordinate maximization."""
    n = J.shape[0]
    J0 = J.copy()
    np.fill_diagonal(J0, 0.0)
    diag_sum = float(np.trace(J))
    best = -np.inf
    for _ in range(restarts):
        V = rng.normal(size=(n, n))
        V /= np.linalg.norm(V, axis=1, keepdims=True)
        for _it in range(iters):
            max_move = 0.0
            for i in range(n):
                g = J0[i] @ V
                nrm = float(np.linalg.norm(g))
                if nrm > 1e-14:
                    new_v = g / nrm
                    diff = float(np.linalg.norm(new_v - V[i]))
                    if diff > max_move:
                        max_move = diff
                    V[i] = new_v
            if max_move < 1e-12:
                break
        val = diag_sum + float(np.sum(J0 * (V @ V.T)))
        if val > best:
            best = val
    return best


def exhaustive_ising_max(J: np.ndarray) -> tuple[float, list[np.ndarray]]:
    """Return max_{x in {-1,+1}^n} x^T J x and all optima modulo global sign (fixing x_0 = +1)."""
    n = J.shape[0]
    best = -np.inf
    optima: list[np.ndarray] = []
    for tail in itertools.product((1.0, -1.0), repeat=n - 1):
        x = np.array((1.0,) + tail, dtype=float)
        val = float(x @ J @ x)
        if val > best + 1e-11:
            best = val
            optima = [x]
        elif abs(val - best) <= 1e-11:
            optima.append(x)
    return best, optima


def dual_cert(J: np.ndarray, x: np.ndarray) -> np.ndarray:
    return np.diag(x * (J @ x)) - J


def min_eig(M: np.ndarray) -> float:
    return float(np.linalg.eigvalsh(0.5 * (M + M.T))[0])


def build_laplacian(n: int, weighted_edges: list[tuple[int, int, float]]) -> np.ndarray:
    L = np.zeros((n, n), dtype=float)
    for u, v, w in weighted_edges:
        L[u, u] += w
        L[v, v] += w
        L[u, v] -= w
        L[v, u] -= w
    return L


def effective_resistance(L_sat: np.ndarray, u: int, v: int) -> tuple[float, float, bool]:
    """Return (R_eff_with_inf, raw_b_Lp_b, in_range)."""
    n = L_sat.shape[0]
    b = np.zeros(n, dtype=float)
    b[u] = 1.0
    b[v] = -1.0
    Lp = np.linalg.pinv(L_sat, hermitian=True, rtol=1e-13)
    raw = float(b @ Lp @ b)
    resid = float(np.linalg.norm(L_sat @ (Lp @ b) - b))
    in_range = resid <= 1e-8
    return (raw if in_range else float("inf")), raw, in_range


def schur_resistance_spectral_norm(
    L_sat: np.ndarray, vio_edges: list[tuple[int, int, float]]
) -> tuple[float, bool]:
    """Exact Chen-Wei signed-Laplacian criterion:
    L_sat - L_viol >= 0  <=>  all b_e in im(L_sat) and || W_v^{1/2} B_v^T L_sat^+ B_v W_v^{1/2} ||_2 <= 1.
    """
    if not vio_edges:
        return 0.0, True
    n = L_sat.shape[0]
    m_v = len(vio_edges)
    B_v = np.zeros((n, m_v), dtype=float)
    w_sqrt = np.zeros(m_v, dtype=float)
    Lp = np.linalg.pinv(L_sat, hermitian=True, rtol=1e-13)
    for k, (u, v, w) in enumerate(vio_edges):
        B_v[u, k] = 1.0
        B_v[v, k] = -1.0
        w_sqrt[k] = np.sqrt(w)
        if np.linalg.norm(L_sat @ (Lp @ B_v[:, k]) - B_v[:, k]) > 1e-8:
            return float("inf"), False
    K = (B_v * w_sqrt).T @ Lp @ (B_v * w_sqrt)
    lam_max = float(np.linalg.eigvalsh(0.5 * (K + K.T))[-1])
    return lam_max, True


def verify_cycles(rng: np.random.Generator) -> dict[str, Any]:
    stats: dict[str, Any] = {
        "frustrated_tested": 0,
        "frustrated_set_aside": 0,
        "frustrated_exact": 0,
        "frustrated_inexact": 0,
        "frustrated_disagreements": 0,
        "unfrustrated_tested": 0,
        "unfrustrated_exact": 0,
        "unfrustrated_disagreements": 0,
        "clarabel_vs_bm_max_gap": 0.0,
        "any_vs_all_optima_disagreements": 0,
        "per_length": {},
    }
    bm_rng = np.random.default_rng(SEED + 101)

    for L in range(3, 11):
        len_rec = {"frustrated_exact": 0, "frustrated_inexact": 0, "set_aside": 0, "disagree": 0}
        for _ in range(100):
            w = rng.uniform(0.25, 4.0, size=L)
            signs = rng.choice([-1.0, 1.0], size=L)
            if np.prod(signs) > 0:
                signs[int(rng.integers(L))] *= -1.0
            J = np.zeros((L, L), dtype=float)
            for k in range(L):
                u, v = k, (k + 1) % L
                J[u, v] = J[v, u] = signs[k] * w[k]

            m_idx = int(np.argmin(w))
            crit = 1.0 / w[m_idx] - float(np.sum(1.0 / np.delete(w, m_idx)))
            if abs(crit) * w[m_idx] < MARGIN:
                stats["frustrated_set_aside"] += 1
                len_rec["set_aside"] += 1
                continue

            disc, xs = exhaustive_ising_max(J)
            sdp_val, _X, _y = solve_primal_sdp_clarabel(J)
            bm_val = burer_monteiro_primal(J, bm_rng, restarts=4, iters=300)
            stats["clarabel_vs_bm_max_gap"] = max(stats["clarabel_vs_bm_max_gap"], abs(sdp_val - bm_val))

            rel_gap = (sdp_val - disc) / max(1.0, abs(disc))
            if TOL_VAL < rel_gap < AMBIG:
                stats["frustrated_set_aside"] += 1
                len_rec["set_aside"] += 1
                continue

            stats["frustrated_tested"] += 1
            exact_sdp = rel_gap <= TOL_VAL
            cert_any = any(min_eig(dual_cert(J, x)) >= -TOL_PSD for x in xs)
            cert_all = all(min_eig(dual_cert(J, x)) >= -TOL_PSD for x in xs)
            exact_crit = crit >= 0.0

            if cert_any != cert_all:
                stats["any_vs_all_optima_disagreements"] += 1

            if exact_sdp:
                stats["frustrated_exact"] += 1
                len_rec["frustrated_exact"] += 1
            else:
                stats["frustrated_inexact"] += 1
                len_rec["frustrated_inexact"] += 1

            if not (exact_sdp == cert_any == cert_all == exact_crit):
                stats["frustrated_disagreements"] += 1
                len_rec["disagree"] += 1

        for _ in range(20):
            w = rng.uniform(0.25, 4.0, size=L)
            signs = rng.choice([-1.0, 1.0], size=L)
            if np.prod(signs) < 0:
                signs[int(rng.integers(L))] *= -1.0
            J = np.zeros((L, L), dtype=float)
            for k in range(L):
                u, v = k, (k + 1) % L
                J[u, v] = J[v, u] = signs[k] * w[k]
            disc, xs = exhaustive_ising_max(J)
            sdp_val, _X, _y = solve_primal_sdp_clarabel(J)
            rel_gap = (sdp_val - disc) / max(1.0, abs(disc))
            exact_sdp = rel_gap <= TOL_VAL
            cert_all = all(min_eig(dual_cert(J, x)) >= -TOL_PSD for x in xs)
            stats["unfrustrated_tested"] += 1
            if exact_sdp:
                stats["unfrustrated_exact"] += 1
            if not (exact_sdp and cert_all):
                stats["unfrustrated_disagreements"] += 1

        stats["per_length"][str(L)] = len_rec
    return stats


def verify_graphs(rng: np.random.Generator) -> dict[str, Any]:
    stats: dict[str, Any] = {
        "tested": 0,
        "set_aside": 0,
        "exact": 0,
        "inexact": 0,
        "disagree_cert_any": 0,
        "disagree_cert_all": 0,
        "disagree_loewner": 0,
        "disagree_schur_matrix_criterion": 0,
        "necessary_violated_on_exact_any": 0,
        "necessary_violated_on_exact_all": 0,
        "sufficient_true_count": 0,
        "sufficient_true_but_inexact": 0,
        "disconnected_sat_at_opt_on_connected_G": 0,
        "disconnected_G_count": 0,
        "clarabel_vs_bm_max_gap": 0.0,
        "per_n": {},
    }
    bm_rng = np.random.default_rng(SEED + 202)

    for n in range(4, 10):
        n_rec = {"tested": 0, "exact": 0, "inexact": 0, "sufficient_true": 0, "disagree": 0}
        all_pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        max_m = len(all_pairs)
        for _ in range(80):
            m = int(rng.integers(n, max_m + 1))
            chosen_idx = rng.choice(max_m, size=m, replace=False)
            edges = [all_pairs[idx] for idx in chosen_idx]
            J = np.zeros((n, n), dtype=float)
            for u, v in edges:
                mag = float(rng.uniform(0.25, 4.0))
                sgn = float(rng.choice([-1.0, 1.0]))
                J[u, v] = J[v, u] = sgn * mag

            disc, xs = exhaustive_ising_max(J)
            sdp_val, _X, _y = solve_primal_sdp_clarabel(J)
            bm_val = burer_monteiro_primal(J, bm_rng, restarts=6, iters=400)
            stats["clarabel_vs_bm_max_gap"] = max(stats["clarabel_vs_bm_max_gap"], abs(sdp_val - bm_val))

            rel_gap = (sdp_val - disc) / max(1.0, abs(disc))
            if TOL_VAL < rel_gap < AMBIG:
                stats["set_aside"] += 1
                continue

            L_abs = build_laplacian(n, [(u, v, abs(J[u, v])) for u, v in edges])
            g_connected = float(np.linalg.eigvalsh(L_abs)[1]) > 1e-10
            if not g_connected:
                stats["disconnected_G_count"] += 1

            stats["tested"] += 1
            n_rec["tested"] += 1
            exact_sdp = rel_gap <= TOL_VAL
            if exact_sdp:
                stats["exact"] += 1
                n_rec["exact"] += 1
            else:
                stats["inexact"] += 1
                n_rec["inexact"] += 1

            cert_any = any(min_eig(dual_cert(J, x)) >= -TOL_PSD for x in xs)
            cert_all = all(min_eig(dual_cert(J, x)) >= -TOL_PSD for x in xs)
            loewner_any = False
            schur_any = False
            nec_any = False
            nec_all = True
            suff_any = False

            for x in xs:
                sat = [(u, v, abs(J[u, v])) for u, v in edges if J[u, v] * x[u] * x[v] > 0]
                vio = [(u, v, abs(J[u, v])) for u, v in edges if J[u, v] * x[u] * x[v] < 0]
                L_sat = build_laplacian(n, sat)
                L_vio = build_laplacian(n, vio)
                if g_connected and float(np.linalg.eigvalsh(L_sat)[1]) <= 1e-10:
                    stats["disconnected_sat_at_opt_on_connected_G"] += 1
                if min_eig(L_sat - L_vio) >= -TOL_PSD:
                    loewner_any = True
                lam_K, in_im = schur_resistance_spectral_norm(L_sat, vio)
                if in_im and lam_K <= 1.0 + TOL_PSD:
                    schur_any = True
                scores = [w * effective_resistance(L_sat, u, v)[0] for u, v, w in vio]
                nec_x = max(scores, default=0.0) <= 1.0 + 1e-9
                suff_x = sum(scores) <= 1.0 - 1e-12
                nec_any |= nec_x
                nec_all &= nec_x
                suff_any |= suff_x

            if cert_any != exact_sdp:
                stats["disagree_cert_any"] += 1
                n_rec["disagree"] += 1
            if cert_all != exact_sdp:
                stats["disagree_cert_all"] += 1
            if loewner_any != exact_sdp:
                stats["disagree_loewner"] += 1
            if abs(lam_K - 1.0) > 1e-6 and (schur_any != exact_sdp):
                stats["disagree_schur_matrix_criterion"] += 1
            if exact_sdp and not nec_any:
                stats["necessary_violated_on_exact_any"] += 1
            if exact_sdp and not nec_all:
                stats["necessary_violated_on_exact_all"] += 1
            if suff_any:
                stats["sufficient_true_count"] += 1
                n_rec["sufficient_true"] += 1
                if not exact_sdp:
                    stats["sufficient_true_but_inexact"] += 1

        stats["per_n"][str(n)] = n_rec
    return stats


def verify_adversarial_edge_cases() -> dict[str, Any]:
    """Targeted adversarial stress tests for Task 1(d) & 1(e)."""
    cases: dict[str, Any] = {}

    J1 = np.array([[0.0, -1.0], [-1.0, 0.0]])
    L_sat1 = np.zeros((2, 2))
    L_vio1 = build_laplacian(2, [(0, 1, 1.0)])
    r_inf, r_raw, in_range = effective_resistance(L_sat1, 0, 1)
    cases["nonoptimal_x_disconnected_sat"] = {
        "loewner_psd": min_eig(L_sat1 - L_vio1) >= -TOL_PSD,
        "true_r_eff": str(r_inf),
        "raw_pinv_quadratic_form": r_raw,
        "b_in_im_L_sat": in_range,
        "raw_pinv_falsely_satisfies_le_1": (1.0 * r_raw <= 1.0) and (min_eig(L_sat1 - L_vio1) < -TOL_PSD),
    }

    J2 = np.zeros((7, 7))
    J2[0, 1] = J2[1, 0] = 2.0
    J2[1, 2] = J2[2, 1] = 2.0
    J2[0, 2] = J2[2, 0] = -0.5
    J2[3, 4] = J2[4, 3] = 3.0
    J2[4, 5] = J2[5, 4] = 3.0
    J2[3, 5] = J2[5, 3] = -1.0
    disc2, xs2 = exhaustive_ising_max(J2)
    sdp2, _, _ = solve_primal_sdp_clarabel(J2)
    cases["disconnected_exact_graph_multiple_optima"] = {
        "num_optima_mod_sign": len(xs2),
        "exact_sdp": abs(sdp2 - disc2) <= 1e-10,
        "all_optima_cert_psd": all(min_eig(dual_cert(J2, x)) >= -TOL_PSD for x in xs2),
        "all_optima_Z_identical": all(np.allclose(dual_cert(J2, xs2[0]), dual_cert(J2, x)) for x in xs2),
    }

    u_vec = np.array([2.0, -1.0, -1.0, 2.0, -1.0, -1.0])
    L_int = build_laplacian(
        6,
        [(0, 1, 3.0), (0, 2, 3.0), (1, 2, 100.0), (3, 4, 3.0), (3, 5, 3.0), (4, 5, 100.0)],
    )
    gamma = 0.45
    S_star = L_int + gamma * np.outer(u_vec, u_vec)
    J3 = -S_star.copy()
    np.fill_diagonal(J3, 0.0)
    disc3, xs3 = exhaustive_ising_max(J3)
    sdp3, _, _ = solve_primal_sdp_clarabel(J3)
    suff_sums3 = []
    nec_maxes3 = []
    edges3 = [(i, j) for i in range(6) for j in range(i + 1, 6) if abs(J3[i, j]) > 1e-12]
    for x in xs3:
        sat = [(i, j, abs(J3[i, j])) for i, j in edges3 if J3[i, j] * x[i] * x[j] > 0]
        vio = [(i, j, abs(J3[i, j])) for i, j in edges3 if J3[i, j] * x[i] * x[j] < 0]
        Ls = build_laplacian(6, sat)
        sc = [w * effective_resistance(Ls, i, j)[0] for i, j, w in vio]
        suff_sums3.append(float(sum(sc)))
        nec_maxes3.append(float(max(sc, default=0.0)))
    cases["connected_exact_multiple_optima_asymmetric_sufficient_bound"] = {
        "num_optima_mod_sign": len(xs3),
        "exact_sdp": abs(sdp3 - disc3) <= 1e-10,
        "all_optima_cert_psd": all(min_eig(dual_cert(J3, x)) >= -TOL_PSD for x in xs3),
        "all_optima_Z_identical": all(np.allclose(dual_cert(J3, xs3[0]), dual_cert(J3, x)) for x in xs3),
        "sufficient_sums_across_optima": suff_sums3,
        "necessary_maxes_across_optima": nec_maxes3,
    }

    J4 = np.array([[0.0, 2.0, 0.4], [2.0, 0.0, -0.4], [0.4, -0.4, 0.0]])
    disc4, xs4 = exhaustive_ising_max(J4)
    sdp4, _, _ = solve_primal_sdp_clarabel(J4)
    cases["connected_inexact_multiple_optima_tied_cycle"] = {
        "num_optima_mod_sign": len(xs4),
        "disc": disc4,
        "sdp": sdp4,
        "exact_sdp": abs(sdp4 - disc4) <= 1e-8,
        "cert_min_eigs": [min_eig(dual_cert(J4, x)) for x in xs4],
        "Z_matrices_differ": not np.allclose(dual_cert(J4, xs4[0]), dual_cert(J4, xs4[1])),
    }

    J5a = np.array([[0.0, 1.0, -0.5], [1.0, 0.0, 1.0], [-0.5, 1.0, 0.0]])
    disc5a, xs5a = exhaustive_ising_max(J5a)
    sdp5a, _, _ = solve_primal_sdp_clarabel(J5a)
    eigs5a = np.linalg.eigvalsh(dual_cert(J5a, xs5a[0])).tolist()
    m_vec = np.array([5.0, 3.0, 4.0, 4.0])
    J5b = -0.5 * np.outer(m_vec, m_vec)
    np.fill_diagonal(J5b, 0.0)
    disc5b, xs5b = exhaustive_ising_max(J5b)
    sdp5b, X5b, _ = solve_primal_sdp_clarabel(J5b)
    eigs5b = np.linalg.eigvalsh(dual_cert(J5b, xs5b[0])).tolist()
    primal_rank5b = int(np.sum(np.linalg.eigvalsh(X5b) > 1e-6))
    cases["boundary_exact_zero_lambda2"] = {
        "cycle_boundary_exact": abs(sdp5a - disc5a) <= 1e-10,
        "cycle_Z_eigs": eigs5a,
        "bhardwaj_ex2_unique_cut_mod_sign": len(xs5b) == 1,
        "bhardwaj_ex2_exact": abs(sdp5b - disc5b) <= 1e-9,
        "bhardwaj_ex2_Z_eigs": eigs5b,
        "bhardwaj_ex2_interior_point_primal_rank": primal_rank5b,
    }

    return cases


def main() -> int:
    rng = np.random.default_rng(SEED)
    J_chsh = np.zeros((4, 4))
    for u, v, s in [(0, 2, 1.0), (0, 3, 1.0), (1, 2, 1.0), (1, 3, -1.0)]:
        J_chsh[u, v] = J_chsh[v, u] = 0.5 * s
    disc_chsh, xs_chsh = exhaustive_ising_max(J_chsh)
    sdp_chsh, _, _ = solve_primal_sdp_clarabel(J_chsh)
    chsh_res = {
        "discrete": disc_chsh,
        "sdp_clarabel": sdp_chsh,
        "tsirelson": float(2.0 * np.sqrt(2.0)),
        "abs_err_clarabel": abs(sdp_chsh - 2.0 * np.sqrt(2.0)),
        "cert_min_eig": min_eig(dual_cert(J_chsh, xs_chsh[0])),
        "exact_golden_conjugate": float((1.0 - np.sqrt(5.0)) / 2.0),
    }

    cycles_res = verify_cycles(rng)
    graphs_res = verify_graphs(rng)
    adv_res = verify_adversarial_edge_cases()

    summary = {
        "seed": SEED,
        "solver": f"Clarabel {clarabel.__version__} (primal SDP) + multi-start Burer-Monteiro",
        "chsh": chsh_res,
        "cycles_L3_to_10": cycles_res,
        "graphs_n4_to_9": graphs_res,
        "adversarial_edge_cases": adv_res,
    }
    summary["all_assertions_passed"] = (
        chsh_res["abs_err_clarabel"] < 1e-12
        and cycles_res["frustrated_disagreements"] == 0
        and cycles_res["unfrustrated_disagreements"] == 0
        and cycles_res["any_vs_all_optima_disagreements"] == 0
        and graphs_res["disagree_cert_any"] == 0
        and graphs_res["disagree_cert_all"] == 0
        and graphs_res["disagree_loewner"] == 0
        and graphs_res["disagree_schur_matrix_criterion"] == 0
        and graphs_res["necessary_violated_on_exact_any"] == 0
        and graphs_res["necessary_violated_on_exact_all"] == 0
        and graphs_res["sufficient_true_but_inexact"] == 0
        and graphs_res["disconnected_sat_at_opt_on_connected_G"] == 0
    )
    print(json.dumps(summary, indent=2))
    return 0 if summary["all_assertions_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
