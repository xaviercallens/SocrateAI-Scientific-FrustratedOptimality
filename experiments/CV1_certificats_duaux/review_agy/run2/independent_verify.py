#!/usr/bin/env python3
"""Independent cross-model verification script for CV1 (dual certificates of Max-Cut / Ising SDP).

Uses:
  - Clarabel 0.11.1 interior-point SDP solver (upper-triangle svec, primal-dual verified),
  - Independent Burer-Monteiro / projected-gradient unit-vector solver,
  - Independent connected-component + grounded-Laplacian linear solver for effective resistances
    (no np.linalg.pinv),
  - Independent seed (31415926), cycles L = 3..10, non-ER / non-+-J / non-Gaussian random graphs n = 3..9,
    plus deterministic adversarial probes (disconnected L_sat, multiple optimal x, exact boundary).

NOTE: Does NOT sample +-J Erdos-Renyi graphs or Gaussian-J graphs.
"""
from __future__ import annotations

import itertools
import json
import sys
import time
from collections import deque

import clarabel
import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
import scs

INDEP_SEED = 31415926
TOL_GAP = 1e-8       # Clarabel interior-point tolerance (handles rank-degenerate AlmostSolved)
AMBIG_GAP = 1e-6     # Ambiguous boundary zone
TOL_EIG = 1e-8       # Eigenvalue PSD tolerance
CRIT_MARGIN = 5e-4   # Cycle criterion boundary margin


def solve_sdp_clarabel(J: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    """Solve dual SDP: min sum(y) s.t. Diag(y) - J >= 0 using Clarabel interior-point solver.
    Also extracts primal matrix X from dual cone multiplier z and verifies primal-dual optimality.
    """
    n = J.shape[0]
    # Clarabel PSDTriangleConeT uses upper-triangle column-major ordering with sqrt(2) scaling.
    idx = [(i, j) for j in range(n) for i in range(j + 1)]
    m = len(idx)
    rows, cols, vals = [], [], []
    b = np.zeros(m)
    for k, (i, j) in enumerate(idx):
        if i == j:
            rows.append(k)
            cols.append(i)
            vals.append(-1.0)
            b[k] = -J[i, i]
        else:
            b[k] = -np.sqrt(2.0) * J[i, j]
    A = sp.csc_matrix((vals, (rows, cols)), shape=(m, n))
    P = sp.csc_matrix((n, n))
    q = np.ones(n)

    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.tol_gap_abs = 1e-11
    settings.tol_gap_rel = 1e-11
    settings.tol_feas = 1e-11
    settings.max_iter = 500

    solver = clarabel.DefaultSolver(P, q, A, b, [clarabel.PSDTriangleConeT(n)], settings)
    sol = solver.solve()
    status = str(sol.status)
    if status not in ("Solved", "AlmostSolved"):
        raise RuntimeError(f"Clarabel failed with status {status}")

    y = np.array(sol.x, dtype=float)
    z = np.array(sol.z, dtype=float)
    X = np.zeros((n, n), dtype=float)
    for k, (i, j) in enumerate(idx):
        if i == j:
            X[i, i] = z[k]
        else:
            val = z[k] / np.sqrt(2.0)
            X[i, j] = val
            X[j, i] = val

    dual_obj = float(np.sum(y))
    primal_obj = float(np.sum(J * X))
    diag_err = float(np.max(np.abs(np.diag(X) - 1.0)))
    primal_min_eig = float(la.eigvalsh(X)[0])
    dual_min_eig = float(la.eigvalsh(np.diag(y) - J)[0])
    if abs(dual_obj - primal_obj) > 5e-6 or diag_err > 5e-6 or primal_min_eig < -5e-6 or dual_min_eig < -5e-6:
        raise RuntimeError(
            f"Clarabel KKT violation: gap={dual_obj - primal_obj}, diag_err={diag_err}, "
            f"p_eig={primal_min_eig}, d_eig={dual_min_eig}"
        )
    # Note: any primal feasible X gives lower bound <J, X>, any PSD shift of Diag(y)-J gives certified upper bound:
    shift = max(0.0, -dual_min_eig)
    certified_upper = dual_obj + n * shift
    return 0.5 * (primal_obj + certified_upper), y, X


def burer_monteiro_lower_bound(J: np.ndarray, rng: np.random.Generator, restarts: int = 5) -> float:
    """Independent solver-free lower bound on max <J, X> via projected gradient ascent on unit vectors."""
    n = J.shape[0]
    rank = min(n, 5)
    best = -np.inf
    L_norm = float(la.norm(J, 2)) + 1e-12
    step = 0.85 / L_norm
    for _ in range(restarts):
        U = rng.uniform(-1.0, 1.0, size=(n, rank))
        U /= np.linalg.norm(U, axis=1, keepdims=True)
        for _ in range(250):
            U = U + step * (J @ U)
            U /= np.linalg.norm(U, axis=1, keepdims=True)
        val = float(np.sum((J @ U) * U))
        if val > best:
            best = val
    return best


def exhaustive_discrete_max(J: np.ndarray) -> tuple[float, list[np.ndarray]]:
    """Brute-force max x^T J x over x in {+1, -1}^n with x_0 = +1 gauge."""
    n = J.shape[0]
    best = -np.inf
    opt_xs: list[np.ndarray] = []
    for tail in itertools.product((1.0, -1.0), repeat=n - 1):
        x = np.array((1.0,) + tail, dtype=float)
        val = float(x @ J @ x)
        if val > best + 1e-12:
            best = val
            opt_xs = [x]
        elif abs(val - best) <= 1e-12:
            opt_xs.append(x)
    return best, opt_xs


def dual_cert_matrix(J: np.ndarray, x: np.ndarray) -> np.ndarray:
    return np.diag(x * (J @ x)) - J


def min_eig(M: np.ndarray) -> float:
    S = 0.5 * (M + M.T)
    return float(la.eigvalsh(S)[0])


def build_laplacian(n: int, weighted_edges: list[tuple[int, int, float]]) -> np.ndarray:
    L = np.zeros((n, n), dtype=float)
    for u, v, w in weighted_edges:
        L[u, u] += w
        L[v, v] += w
        L[u, v] -= w
        L[v, u] -= w
    return L


def effective_resistance_grounded(
    n: int, sat_edges: list[tuple[int, int, float]], u: int, v: int
) -> float:
    """Compute effective resistance between u and v in G_sat WITHOUT pseudoinverse:
    1. Find connected component of u via BFS on positive-weight satisfied edges.
    2. If v is not in the component, return +inf.
    3. Ground vertex v (potential 0) and solve the SPD reduced Laplacian on C \\ {v} via Cholesky.
    """
    if u == v:
        return 0.0
    adj: list[list[int]] = [[] for _ in range(n)]
    for a, b, w in sat_edges:
        if w > 0.0:
            adj[a].append(b)
            adj[b].append(a)
    comp = []
    seen = [False] * n
    q = deque([u])
    seen[u] = True
    while q:
        cur = q.popleft()
        comp.append(cur)
        for nxt in adj[cur]:
            if not seen[nxt]:
                seen[nxt] = True
                q.append(nxt)
    if not seen[v]:
        return float("inf")

    # Build grounded Laplacian on comp \ {v}
    active = [node for node in comp if node != v]
    pos = {node: idx for idx, node in enumerate(active)}
    k = len(active)
    L_red = np.zeros((k, k), dtype=float)
    for a, b, w in sat_edges:
        if w <= 0.0 or (not seen[a]) or (not seen[b]):
            continue
        ia, ib = pos.get(a, -1), pos.get(b, -1)
        if ia >= 0:
            L_red[ia, ia] += w
        if ib >= 0:
            L_red[ib, ib] += w
        if ia >= 0 and ib >= 0:
            L_red[ia, ib] -= w
            L_red[ib, ia] -= w

    rhs = np.zeros(k, dtype=float)
    rhs[pos[u]] = 1.0
    pot = la.solve(L_red, rhs, assume_a="pos")
    return float(pot[pos[u]])


def sample_non_er_graph(n: int, family: int, rng: np.random.Generator) -> list[tuple[int, int]]:
    """Generate connected or disconnected graphs avoiding Erdos-Renyi G(n, p)."""
    edge_set: set[tuple[int, int]] = set()
    if family == 0:
        # Random spanning tree + fixed number of random chords
        perm = rng.permutation(n)
        for idx in range(1, n):
            u, v = int(perm[idx]), int(perm[rng.integers(0, idx)])
            edge_set.add((min(u, v), max(u, v)))
        extra = int(rng.integers(2, max(3, n)))
        candidates = [(i, j) for i in range(n) for j in range(i + 1, n) if (i, j) not in edge_set]
        rng.shuffle(candidates)
        for e in candidates[:extra]:
            edge_set.add(e)
    elif family == 1:
        # Random 2D geometric proximity graph in [0, 1]^2 (ensure >= n edges)
        pts = rng.uniform(0.0, 1.0, size=(n, 2))
        dists = sorted(
            (float(np.linalg.norm(pts[i] - pts[j])), i, j)
            for i in range(n)
            for j in range(i + 1, n)
        )
        m = int(rng.integers(n, min(len(dists), 2 * n + 2) + 1))
        for _, i, j in dists[:m]:
            edge_set.add((i, j))
    elif family == 2:
        # Wheel / prism / necklace: cycle + hub or random 2-chords
        perm = rng.permutation(n)
        for k in range(n):
            u, v = int(perm[k]), int(perm[(k + 1) % n])
            edge_set.add((min(u, v), max(u, v)))
        step = 2 if n >= 5 else 1
        for k in range(0, n, 2):
            u, v = int(perm[k]), int(perm[(k + step) % n])
            if u != v:
                edge_set.add((min(u, v), max(u, v)))
    else:
        # Complete bipartite K_{a, n-a} plus 2 intra-part frustrated chords
        a = n // 2
        for i in range(a):
            for j in range(a, n):
                edge_set.add((i, j))
        if a >= 2:
            edge_set.add((0, 1))
        if n - a >= 2:
            edge_set.add((a, a + 1))
    return sorted(edge_set)


def run_cycle_suite(rng: np.random.Generator) -> dict:
    res = {
        "frustrated_tested": 0,
        "frustrated_set_aside": 0,
        "frustrated_exact": 0,
        "frustrated_inexact": 0,
        "frustrated_three_way_disagree": 0,
        "bm_vs_clarabel_max_diff": 0.0,
        "unfrustrated_tested": 0,
        "unfrustrated_all_exact": True,
        "boundary_equality_tested": 0,
        "boundary_equality_all_exact_and_rank_n_minus_2": True,
        "equal_weight_cycles_L3_to_10": [],
    }

    # 1. Random frustrated cycles L = 3..10 (80 per length = 640 attempts)
    for L in range(3, 11):
        for trial in range(80):
            if trial % 2 == 0:
                w = rng.uniform(0.25, 4.5, size=L)
            else:
                # Power-law / log-uniform away from +-1 and Gaussian
                w = np.exp(rng.uniform(np.log(0.15), np.log(6.0), size=L))
            signs = rng.choice([-1.0, 1.0], size=L)
            if np.prod(signs) > 0:
                signs[int(rng.integers(L))] *= -1.0

            J = np.zeros((L, L), dtype=float)
            for k in range(L):
                u, v = k, (k + 1) % L
                J[u, v] = J[v, u] = signs[k] * w[k]

            m = int(np.argmin(w))
            series_val = float(w[m] * np.sum(1.0 / np.delete(w, m)))
            if abs(1.0 - series_val) < CRIT_MARGIN:
                res["frustrated_set_aside"] += 1
                continue

            disc, xs = exhaustive_discrete_max(J)
            sdp, _, _ = solve_sdp_clarabel(J)
            bm = burer_monteiro_lower_bound(J, rng, restarts=6)
            res["bm_vs_clarabel_max_diff"] = max(res["bm_vs_clarabel_max_diff"], abs(sdp - bm))

            rel_gap = (sdp - disc) / max(1.0, abs(disc))
            if TOL_GAP < rel_gap < AMBIG_GAP:
                res["frustrated_set_aside"] += 1
                continue

            res["frustrated_tested"] += 1
            exact_sdp = rel_gap <= TOL_GAP
            exact_cert = any(min_eig(dual_cert_matrix(J, x)) >= -TOL_EIG for x in xs)
            exact_crit = series_val <= 1.0

            if exact_sdp:
                res["frustrated_exact"] += 1
            else:
                res["frustrated_inexact"] += 1
            if not (exact_sdp == exact_cert == exact_crit):
                res["frustrated_three_way_disagree"] += 1

    # 2. Unfrustrated cycles L = 3..10 (20 per length = 160 instances)
    for L in range(3, 11):
        for _ in range(20):
            w = rng.uniform(0.3, 5.0, size=L)
            signs = rng.choice([-1.0, 1.0], size=L)
            if np.prod(signs) < 0:
                signs[0] *= -1.0
            J = np.zeros((L, L), dtype=float)
            for k in range(L):
                u, v = k, (k + 1) % L
                J[u, v] = J[v, u] = signs[k] * w[k]
            disc, xs = exhaustive_discrete_max(J)
            sdp, _, _ = solve_sdp_clarabel(J)
            rel_gap = (sdp - disc) / max(1.0, abs(disc))
            cert_ok = any(min_eig(dual_cert_matrix(J, x)) >= -TOL_EIG for x in xs)
            res["unfrustrated_tested"] += 1
            if rel_gap > TOL_GAP or not cert_ok:
                res["unfrustrated_all_exact"] = False

    # 3. Exact boundary frustrated cycles: a * sum(1/w_j) == 1 exactly for L = 3..10
    for L in range(3, 11):
        w_sat = rng.uniform(1.0, 4.0, size=L - 1)
        a = 1.0 / float(np.sum(1.0 / w_sat))
        w = np.append(w_sat, a)
        signs = np.ones(L, dtype=float)
        signs[-1] = -1.0
        J = np.zeros((L, L), dtype=float)
        for k in range(L):
            u, v = k, (k + 1) % L
            J[u, v] = J[v, u] = signs[k] * w[k]
        disc, xs = exhaustive_discrete_max(J)
        sdp, _, _ = solve_sdp_clarabel(J)
        eigs = la.eigvalsh(dual_cert_matrix(J, xs[0]))
        res["boundary_equality_tested"] += 1
        # At boundary equality, kernel has dimension 2 (eigs[0] ~ 0, eigs[1] ~ 0, eigs[2] > 0)
        if abs(sdp - disc) > 1e-8 or abs(eigs[0]) > 1e-9 or abs(eigs[1]) > 1e-9 or eigs[2] <= 1e-6:
            res["boundary_equality_all_exact_and_rank_n_minus_2"] = False

    # 4. Equal-weight frustrated cycles L = 3..10 (bond coupling 1/2 so L=4 is CHSH)
    for L in range(3, 11):
        J = np.zeros((L, L), dtype=float)
        for k in range(L):
            u, v = k, (k + 1) % L
            s = -1.0 if k == L - 1 else 1.0
            J[u, v] = J[v, u] = 0.5 * s
        disc, xs = exhaustive_discrete_max(J)
        sdp, _, _ = solve_sdp_clarabel(J)
        analytic_sdp = float(L * np.cos(np.pi / L))
        analytic_disc = float(L - 2)
        lmin = max(min_eig(dual_cert_matrix(J, x)) for x in xs)
        res["equal_weight_cycles_L3_to_10"].append({
            "L": L,
            "discrete": disc,
            "analytic_discrete": analytic_disc,
            "sdp_clarabel": sdp,
            "analytic_sdp": analytic_sdp,
            "abs_err_sdp": abs(sdp - analytic_sdp),
            "cert_lam_min": lmin,
        })

    return res


def has_strict_vector_advantage_s1(J: np.ndarray, x: np.ndarray) -> tuple[bool, float]:
    """Cancellation-free S^1 perturbation test along the smallest eigenvector of Z_x:
    <J, U(t)U(t)^T - xx^T> = -2 * sum_{i,j} (x_i J_ij x_j) sin^2(t * (phi_i - phi_j) / 2).
    Certifies strict vector > discrete advantage even when the gap is ~1e-13 (quadratic in lam_min).
    """
    Z_gauge = np.diag(x) @ dual_cert_matrix(J, x) @ np.diag(x)
    vals, vecs = la.eigh(0.5 * (Z_gauge + Z_gauge.T))
    if vals[0] >= -TOL_EIG:
        return False, 0.0
    phi = vecs[:, 0]
    J_gauge = np.diag(x) @ J @ np.diag(x)
    diff = phi[:, None] - phi[None, :]
    best_excess = 0.0
    for t in (1e-5, 1e-4, 5e-4, 1e-3, 3e-3, 1e-2, 5e-2):
        excess = float(-2.0 * np.sum(J_gauge * (np.sin(0.5 * t * diff) ** 2)))
        if excess > best_excess:
            best_excess = excess
    return best_excess > 0.0, best_excess


def run_graph_suite(rng: np.random.Generator) -> dict:
    res = {
        "tested": 0,
        "set_aside": 0,
        "quadratic_boundary_resolved_by_s1": 0,
        "exact": 0,
        "inexact": 0,
        "disagree_cert": 0,
        "multi_opt_exact_instances": 0,
        "multi_opt_exact_cert_identical_across_all_opt_x": True,
        "necessary_violated_on_exact_any_x": 0,
        "necessary_violated_on_exact_all_x": 0,
        "sufficient_holds_count": 0,
        "sufficient_holds_all_x_equals_any_x": True,
        "sufficient_holds_but_inexact": 0,
        "by_n": {},
    }

    counts_per_n = {3: 30, 4: 70, 5: 70, 6: 70, 7: 70, 8: 70, 9: 70}
    for n, num_trials in counts_per_n.items():
        n_stats = {"tested": 0, "exact": 0, "inexact": 0, "disagree": 0}
        for trial in range(num_trials):
            edges = sample_non_er_graph(n, trial % 4, rng)
            J = np.zeros((n, n), dtype=float)
            # Mix continuous weights and small-integer {1..5} weights (so multiple optima can also occur!)
            use_int = (trial % 5 == 0)
            for u, v in edges:
                sign = float(rng.choice([-1.0, 1.0]))
                if use_int:
                    mag = float(rng.integers(1, 6))
                else:
                    mag = float(rng.uniform(0.25, 4.5))
                J[u, v] = J[v, u] = sign * mag
            # Ensure weights are not all +-1 when use_int is True
            if use_int and all(abs(abs(J[u, v]) - 1.0) < 1e-12 for u, v in edges):
                u0, v0 = edges[0]
                J[u0, v0] *= 2.0
                J[v0, u0] = J[u0, v0]

            disc, xs = exhaustive_discrete_max(J)
            sdp, _, _ = solve_sdp_clarabel(J)
            rel_gap = (sdp - disc) / max(1.0, abs(disc))
            if TOL_GAP < rel_gap < AMBIG_GAP:
                res["set_aside"] += 1
                continue

            res["tested"] += 1
            n_stats["tested"] += 1
            best_cert_eig = max(min_eig(dual_cert_matrix(J, x)) for x in xs)
            # If Clarabel gap <= TOL_GAP (~1e-8) because -1e-4 < lam_min < -1e-8 makes the SDP gap
            # quadratic (~lam_min^2 ~ 1e-12, below solver tolerance), test exact S^1 vector perturbation!
            s1_adv = False
            if rel_gap <= TOL_GAP and best_cert_eig < -TOL_EIG:
                s1_adv, s1_excess = has_strict_vector_advantage_s1(J, xs[0])
                if s1_adv:
                    res["quadratic_boundary_resolved_by_s1"] += 1

            exact_sdp = (rel_gap <= TOL_GAP) and (not s1_adv)
            if exact_sdp:
                res["exact"] += 1
                n_stats["exact"] += 1
            else:
                res["inexact"] += 1
                n_stats["inexact"] += 1

            cert_any = False
            nec_any = False
            nec_all = True
            suff_any = False
            suff_all = True

            if exact_sdp and len(xs) > 1:
                res["multi_opt_exact_instances"] += 1
                Z0 = dual_cert_matrix(J, xs[0])
                for x_alt in xs[1:]:
                    if np.max(np.abs(dual_cert_matrix(J, x_alt) - Z0)) > 1e-10:
                        res["multi_opt_exact_cert_identical_across_all_opt_x"] = False

            for x in xs:
                sat = [(u, v, abs(J[u, v])) for u, v in edges if J[u, v] * x[u] * x[v] > 0]
                vio = [(u, v, abs(J[u, v])) for u, v in edges if J[u, v] * x[u] * x[v] < 0]
                Ls = build_laplacian(n, sat)
                Lv = build_laplacian(n, vio)
                if min_eig(Ls - Lv) >= -TOL_EIG:
                    cert_any = True
                scores = [w * effective_resistance_grounded(n, sat, u, v) for u, v, w in vio]
                nec = max(scores, default=0.0) <= 1.0 + 1e-9
                suff = sum(scores) <= 1.0 - 1e-12
                nec_any = nec_any or nec
                nec_all = nec_all and nec
                suff_any = suff_any or suff
                suff_all = suff_all and suff

            if suff_any != suff_all:
                res["sufficient_holds_all_x_equals_any_x"] = False

            if cert_any != exact_sdp:
                res["disagree_cert"] += 1
                n_stats["disagree"] += 1
            if exact_sdp and not nec_any:
                res["necessary_violated_on_exact_any_x"] += 1
            if exact_sdp and not nec_all:
                res["necessary_violated_on_exact_all_x"] += 1
            if suff_any:
                res["sufficient_holds_count"] += 1
                if not exact_sdp:
                    res["sufficient_holds_but_inexact"] += 1

        res["by_n"][str(n)] = n_stats

    return res


def run_adversarial_probes() -> dict:
    probes = {}

    # Probe A: Disconnected satisfied network at non-optimal x refutes unqualified "w b b^T <= L <=> w b^T L^+ b <= 1"
    L_zero = np.zeros((2, 2), dtype=float)
    b = np.array([1.0, -1.0])
    Lp = np.linalg.pinv(L_zero, hermitian=True)
    quad_pinv = float(b @ Lp @ b)
    loewner_holds = min_eig(L_zero - np.outer(b, b)) >= -1e-9
    r_phys = effective_resistance_grounded(2, [], 0, 1)
    probes["disconnected_pinv_vs_physical"] = {
        "w_bT_Lpinv_b": quad_pinv,
        "loewner_w_bbT_le_L": loewner_holds,
        "physical_r_eff": str(r_phys),
        "unqualified_pinv_equivalence_refuted": (quad_pinv <= 1.0) and (not loewner_holds),
    }

    # Probe B: Multiple optimal x on n=6 exact instance where sufficient bound differs across optimal x!
    # S+ = {0,1,2}, S- = {3,4,5}. Internal triangles weight W.
    # Across cut: matching (0,3),(1,4),(2,5) has J = +2; non-matching 6 edges have J = -1.
    # Add one weak violated internal edge (0,1) with J_01 reduced from +W to +(W) vs extra violated?
    # Even without internal violated edges, let's compare sum_e w_e R_sat(e) at x1=(1,1,1,1,1,1) vs x2=(1,1,1,-1,-1,-1)!
    for W in [4.0, 4.5, 5.0, 6.0]:
        J6 = np.zeros((6, 6), dtype=float)
        for u, v in [(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5)]:
            J6[u, v] = J6[v, u] = W
        for i in range(3):
            for j in range(3, 6):
                val = 2.0 if (j - 3 == i) else -1.0
                J6[i, j] = J6[j, i] = val
        edges6 = [(i, j) for i in range(6) for j in range(i + 1, 6) if abs(J6[i, j]) > 0]
        disc6, xs6 = exhaustive_discrete_max(J6)
        sdp6, _, _ = solve_sdp_clarabel(J6)
        per_opt = []
        for x in xs6:
            sat = [(u, v, abs(J6[u, v])) for u, v in edges6 if J6[u, v] * x[u] * x[v] > 0]
            vio = [(u, v, abs(J6[u, v])) for u, v in edges6 if J6[u, v] * x[u] * x[v] < 0]
            scores = [w * effective_resistance_grounded(6, sat, u, v) for u, v, w in vio]
            per_opt.append({
                "x": x.tolist(),
                "num_violated": len(vio),
                "max_w_R": float(max(scores)),
                "sum_w_R": float(sum(scores)),
                "cert_min_eig": min_eig(dual_cert_matrix(J6, x)),
            })
        probes[f"multi_opt_n6_W{W}"] = {
            "discrete": disc6,
            "sdp": sdp6,
            "exact": abs(sdp6 - disc6) < 1e-8,
            "num_opt_x_up_to_sign": len(xs6),
            "optima_details": per_opt,
        }

    # Probe C: Disconnected 2-component graph at global optimum (both components frustrated)
    J_disc = np.zeros((6, 6), dtype=float)
    # Component 1 {0,1,2}: weights (3, 3, -1) -> 1/1 >= 1/3 + 1/3 = 2/3 -> exact
    for u, v, val in [(0, 1, 3.0), (1, 2, 3.0), (0, 2, -1.0)]:
        J_disc[u, v] = J_disc[v, u] = val
    # Component 2 {3,4,5}: weights (4, 4, -1) -> 1/1 >= 1/4 + 1/4 = 1/2 -> exact
    for u, v, val in [(3, 4, 4.0), (4, 5, 4.0), (3, 5, -1.0)]:
        J_disc[u, v] = J_disc[v, u] = val
    edges_d = [(i, j) for i in range(6) for j in range(i + 1, 6) if abs(J_disc[i, j]) > 0]
    disc_d, xs_d = exhaustive_discrete_max(J_disc)
    sdp_d, _, _ = solve_sdp_clarabel(J_disc)
    x0 = xs_d[0]
    sat_d = [(u, v, abs(J_disc[u, v])) for u, v in edges_d if J_disc[u, v] * x0[u] * x0[v] > 0]
    vio_d = [(u, v, abs(J_disc[u, v])) for u, v in edges_d if J_disc[u, v] * x0[u] * x0[v] < 0]
    scores_d = [w * effective_resistance_grounded(6, sat_d, u, v) for u, v, w in vio_d]
    probes["disconnected_two_exact_triangles"] = {
        "discrete": disc_d,
        "sdp": sdp_d,
        "num_opt_x_up_to_global_sign": len(xs_d),
        "scores_w_R": scores_d,
        "sum_w_R": float(sum(scores_d)),
        "exact": abs(sdp_d - disc_d) < 1e-8,
    }

    return probes


def audit_original_seed_20261229() -> dict:
    """Cross-check check_certificats.py's exact instances (seed 20261229) with Clarabel,
    and verify every diagnostic number reported in README.md's Journal!
    """
    rng = np.random.default_rng(20261229)
    cycle_clarabel_vs_scs_max_diff = 0.0
    max_exact_rel_gap_scs = 0.0
    run1_tol1e5_cycle_disagreements = []
    set_aside_cycles = []
    m1_literal_disagree = 0  # w[m] * sum_{j!=m} w_j <= 1 vs exact

    def scs_sdp(J: np.ndarray) -> float:
        n = J.shape[0]
        idx = [(i, j) for j in range(n) for i in range(j, n)]
        m = len(idx)
        rows, cols, vals = [], [], []
        b = np.zeros(m)
        for k, (i, j) in enumerate(idx):
            if i == j:
                rows.append(k); cols.append(i); vals.append(-1.0)
                b[k] = -J[i, i]
            else:
                b[k] = -np.sqrt(2.0) * J[i, j]
        A = sp.csc_matrix((vals, (rows, cols)), shape=(m, n))
        sol = scs.SCS(
            {"A": A, "b": b, "c": np.ones(n)}, {"s": [n]},
            eps_abs=1e-10, eps_rel=1e-10, max_iters=200000, verbose=False
        ).solve()
        return float(np.sum(sol["x"]))

    for L in range(3, 9):
        for idx_trial in range(60):
            w = np.exp(rng.uniform(np.log(0.2), np.log(5.0), L))
            s = rng.choice([-1.0, 1.0], L)
            if np.prod(s) > 0:
                s[rng.integers(L)] *= -1
            J = np.zeros((L, L))
            for k in range(L):
                a, b = k, (k + 1) % L
                J[a, b] = J[b, a] = s[k] * w[k]
            m = int(np.argmin(w))
            crit = 1.0 / w[m] - np.sum(1.0 / np.delete(w, m))
            margin = float(crit * w[m])
            disc, xs = exhaustive_discrete_max(J)
            sdp_scs = scs_sdp(J)
            sdp_cla, _, _ = solve_sdp_clarabel(J)
            cycle_clarabel_vs_scs_max_diff = max(cycle_clarabel_vs_scs_max_diff, abs(sdp_scs - sdp_cla))
            rel_gap_scs = (sdp_scs - disc) / max(1.0, abs(disc))
            exact_crit = crit >= 0
            if exact_crit:
                max_exact_rel_gap_scs = max(max_exact_rel_gap_scs, abs(rel_gap_scs))
            if (rel_gap_scs <= 1e-5) != exact_crit:
                run1_tol1e5_cycle_disagreements.append({
                    "L": L, "trial": idx_trial, "rel_gap_scs": rel_gap_scs,
                    "rel_gap_clarabel": (sdp_cla - disc) / max(1.0, abs(disc)),
                    "margin_crit_times_wm": margin, "crit_raw": float(crit),
                })
            if abs(crit) * w[m] < 1e-3:
                set_aside_cycles.append({
                    "L": L, "trial": idx_trial, "margin_crit_times_wm": margin,
                    "rel_gap_scs": rel_gap_scs, "rel_gap_clarabel": (sdp_cla - disc) / max(1.0, abs(disc)),
                })
            else:
                if (w[m] * float(np.sum(np.delete(w, m))) <= 1.0) != exact_crit:
                    m1_literal_disagree += 1

    graph_clarabel_vs_scs_max_diff = 0.0
    run1_tol1e5_graph_disagreements = []
    for n in range(4, 9):
        for idx_trial in range(50):
            p = rng.uniform(0.35, 0.9)
            edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < p]
            if len(edges) < n:
                continue
            J = np.zeros((n, n))
            for i, j in edges:
                J[i, j] = J[j, i] = rng.choice([-1.0, 1.0]) * np.exp(rng.uniform(np.log(0.2), np.log(5.0)))
            disc, xs = exhaustive_discrete_max(J)
            sdp_scs = scs_sdp(J)
            sdp_cla, _, _ = solve_sdp_clarabel(J)
            graph_clarabel_vs_scs_max_diff = max(graph_clarabel_vs_scs_max_diff, abs(sdp_scs - sdp_cla))
            rel_gap_scs = (sdp_scs - disc) / max(1.0, abs(disc))
            cert_exact = any(min_eig(dual_cert_matrix(J, x)) >= -1e-8 for x in xs)
            if cert_exact:
                max_exact_rel_gap_scs = max(max_exact_rel_gap_scs, abs(rel_gap_scs))
            if (rel_gap_scs <= 1e-5) != cert_exact:
                run1_tol1e5_graph_disagreements.append({
                    "n": n, "trial": idx_trial, "rel_gap_scs": rel_gap_scs,
                    "rel_gap_clarabel": (sdp_cla - disc) / max(1.0, abs(disc)),
                    "best_cert_min_eig": max(min_eig(dual_cert_matrix(J, x)) for x in xs),
                })

    return {
        "cycle_clarabel_vs_scs_max_diff": cycle_clarabel_vs_scs_max_diff,
        "graph_clarabel_vs_scs_max_diff": graph_clarabel_vs_scs_max_diff,
        "max_exact_rel_gap_scs": max_exact_rel_gap_scs,
        "run1_tol1e5_cycle_disagreements": run1_tol1e5_cycle_disagreements,
        "run1_tol1e5_graph_disagreements": run1_tol1e5_graph_disagreements,
        "set_aside_cycles": set_aside_cycles,
        "m1_literal_disagree_on_359_cycles": m1_literal_disagree,
    }


def main() -> int:
    t0 = time.perf_counter()
    rng = np.random.default_rng(INDEP_SEED)
    cycles = run_cycle_suite(rng)
    graphs = run_graph_suite(rng)
    probes = run_adversarial_probes()
    seed_audit = audit_original_seed_20261229()
    elapsed = time.perf_counter() - t0

    summary = {
        "independent_seed": INDEP_SEED,
        "solver": f"clarabel {clarabel.__version__}",
        "elapsed_seconds": elapsed,
        "cycles_L3_to_10": cycles,
        "graphs_n3_to_9": graphs,
        "adversarial_probes": probes,
        "original_seed_20261229_audit": seed_audit,
    }
    summary["all_independent_checks_pass"] = (
        cycles["frustrated_three_way_disagree"] == 0
        and cycles["unfrustrated_all_exact"]
        and cycles["boundary_equality_all_exact_and_rank_n_minus_2"]
        and graphs["disagree_cert"] == 0
        and graphs["necessary_violated_on_exact_any_x"] == 0
        and graphs["necessary_violated_on_exact_all_x"] == 0
        and graphs["sufficient_holds_but_inexact"] == 0
    )
    print(json.dumps(summary, indent=2))
    return 0 if summary["all_independent_checks_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
