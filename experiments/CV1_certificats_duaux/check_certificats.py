#!/usr/bin/env python3
"""Numerical check (tier X) of the dual-certificate picture of Max-Cut / Ising SDP exactness.

Problem: maximise x^T J x over x in {-1,+1}^n (J symmetric, zero diagonal; J_ij > 0 wants x_i = x_j).
Relaxation (Goemans-Williamson / Delorme-Poljak): maximise <J, X> over X >= 0 with diag(X) = 1.
Dual: minimise sum(y) subject to Diag(y) - J >= 0, solved here with SCS (PSD cone).

Checks
  A. Signed weighted cycles, length 3..8, frustrated sign patterns:
     SDP exact  <=>  Z_x = Diag(x o Jx) - J >= 0 at an optimal x  <=>  1/w_min >= sum_{j != min} 1/w_j.
  B. Small graphs (n <= 8, exhaustive discrete optimum):
     SDP exact  <=>  L_viol <= L_sat (Loewner) at some optimal x;
     necessary bound max_e w_e R_sat(e) <= 1 holds on every exact instance;
     sufficient bound sum_e w_e R_sat(e) <= 1 implies exactness.
  C. CHSH as a signed 4-cycle with equal weights: discrete 2, vector value 2*sqrt(2).
  D. Negative controls: a deliberately wrong criterion (sum instead of reciprocal sum) must disagree,
     and a mutated certificate (y = 0.9 * x o Jx) must fail where the true one passes.

The weight law (log-uniform magnitudes in [0.2, 5], random signs, graphs with n <= 8) is chosen outside
the WP5 pre-registered families (+-J Erdos-Renyi, Gaussian J); fractions printed here predict nothing
about WP5 H2/H3.

Exit code 0 iff every check passes.
"""
from __future__ import annotations

import itertools
import json
import sys

import numpy as np
import scipy.sparse as sp
import scs

SEED = 20261229
TOL_VAL = 1e-8   # relative tolerance on SDP value vs discrete optimum (SCS run at eps 1e-10)
AMBIG = 1e-6     # relative gaps in (TOL_VAL, AMBIG) are set aside: near a boundary the gap is quadratic in the margin
TOL_PSD = 1e-8   # eigenvalue tolerance for Z >= 0
MARGIN = 1e-3    # instances closer than this to a criterion boundary are set aside and counted


def sdp_value(J: np.ndarray) -> float:
    """max <J,X> s.t. X >= 0, diag X = 1, computed via the dual min sum(y), Diag(y) - J >= 0."""
    n = J.shape[0]
    # SCS svec: lower triangle, column-major, off-diagonal entries scaled by sqrt(2).
    idx = [(i, j) for j in range(n) for i in range(j, n)]
    m = len(idx)
    rows, cols, vals = [], [], []
    b = np.zeros(m)
    for k, (i, j) in enumerate(idx):
        if i == j:
            rows.append(k); cols.append(i); vals.append(-1.0)   # s = b - A y, s_kk = y_i - J_ii
            b[k] = -J[i, i]
        else:
            b[k] = -np.sqrt(2.0) * J[i, j]
    A = sp.csc_matrix((vals, (rows, cols)), shape=(m, n))
    data = {"A": A, "b": b, "c": np.ones(n)}
    cone = {"s": [n]}
    solver = scs.SCS(data, cone, eps_abs=1e-10, eps_rel=1e-10, max_iters=200000, verbose=False)
    sol = solver.solve()
    if sol["info"]["status"] not in ("solved", "solved_inaccurate"):
        raise RuntimeError(f"SCS status {sol['info']['status']}")
    return float(np.sum(sol["x"]))


def discrete_opt(J: np.ndarray) -> tuple[float, list[np.ndarray]]:
    n = J.shape[0]
    best, arg = -np.inf, []
    for bits in itertools.product((1.0, -1.0), repeat=n - 1):
        x = np.array((1.0,) + bits)
        v = float(x @ J @ x)
        if v > best + 1e-12:
            best, arg = v, [x]
        elif abs(v - best) <= 1e-12:
            arg.append(x)
    return best, arg


def certificate(J: np.ndarray, x: np.ndarray, scale: float = 1.0) -> np.ndarray:
    return np.diag(scale * x * (J @ x)) - J


def lam_min(M: np.ndarray) -> float:
    return float(np.linalg.eigvalsh((M + M.T) / 2)[0])


def laplacian(n: int, edges: list[tuple[int, int, float]]) -> np.ndarray:
    L = np.zeros((n, n))
    for i, j, w in edges:
        L[i, i] += w; L[j, j] += w; L[i, j] -= w; L[j, i] -= w
    return L


def r_eff(L: np.ndarray, i: int, j: int) -> float:
    """Effective resistance between i and j in the network with Laplacian L (inf if disconnected)."""
    n = L.shape[0]
    b = np.zeros(n); b[i] = 1.0; b[j] = -1.0
    Lp = np.linalg.pinv(L, hermitian=True)
    r = float(b @ Lp @ b)
    if np.linalg.norm(L @ (Lp @ b) - b) > 1e-8:
        return float("inf")
    return r


def check_cycles(rng: np.random.Generator) -> dict:
    out = {"instances": 0, "set_aside": 0, "disagree": 0, "exact": 0, "inexact": 0,
           "wrong_criterion_disagree": 0, "mutated_cert_fails_where_true_passes": 0}
    for L in range(3, 9):
        for _ in range(60):
            w = np.exp(rng.uniform(np.log(0.2), np.log(5.0), L))
            s = rng.choice([-1.0, 1.0], L)
            if np.prod(s) > 0:          # force frustration: odd number of antiferro bonds on the cycle
                s[rng.integers(L)] *= -1
            J = np.zeros((L, L))
            for k in range(L):
                a, b = k, (k + 1) % L
                J[a, b] = J[b, a] = s[k] * w[k]
            m = int(np.argmin(w))
            crit = 1.0 / w[m] - np.sum(1.0 / np.delete(w, m))
            if abs(crit) * w[m] < MARGIN:
                out["set_aside"] += 1
                continue
            disc, xs = discrete_opt(J)
            sdp = sdp_value(J)
            if TOL_VAL < (sdp - disc) / max(1.0, abs(disc)) < AMBIG:
                out["set_aside"] += 1
                continue
            out["instances"] += 1
            exact_sdp = sdp <= disc + TOL_VAL * max(1.0, abs(disc))
            exact_cert = any(lam_min(certificate(J, x)) >= -TOL_PSD for x in xs)
            exact_crit = crit >= 0
            out["exact" if exact_sdp else "inexact"] += 1
            if not (exact_sdp == exact_cert == exact_crit):
                out["disagree"] += 1
            wrong = w[m] <= np.sum(np.delete(w, m))   # negative control: not the series criterion
            if wrong != exact_sdp:
                out["wrong_criterion_disagree"] += 1
            if exact_cert and all(lam_min(certificate(J, x, 0.9)) < -TOL_PSD for x in xs):
                out["mutated_cert_fails_where_true_passes"] += 1
    return out


def check_graphs(rng: np.random.Generator) -> dict:
    out = {"instances": 0, "set_aside": 0, "disagree_loewner": 0, "exact": 0, "inexact": 0,
           "necessary_violated_on_exact": 0, "sufficient_true": 0, "sufficient_true_but_inexact": 0}
    for n in range(4, 9):
        for _ in range(50):
            p = rng.uniform(0.35, 0.9)
            edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < p]
            if len(edges) < n:
                continue
            J = np.zeros((n, n))
            for i, j in edges:
                J[i, j] = J[j, i] = rng.choice([-1.0, 1.0]) * np.exp(rng.uniform(np.log(0.2), np.log(5.0)))
            disc, xs = discrete_opt(J)
            sdp = sdp_value(J)
            gap = (sdp - disc) / max(1.0, abs(disc))
            if TOL_VAL < gap < AMBIG:
                out["set_aside"] += 1      # solver cannot separate the two cases reliably
                continue
            out["instances"] += 1
            exact_sdp = gap <= TOL_VAL
            out["exact" if exact_sdp else "inexact"] += 1
            exact_loewner = False
            nec_ok_any, suff_any = False, False
            for x in xs:
                sat = [(i, j, abs(J[i, j])) for i, j in edges if J[i, j] * x[i] * x[j] > 0]
                vio = [(i, j, abs(J[i, j])) for i, j in edges if J[i, j] * x[i] * x[j] < 0]
                Ls, Lv = laplacian(n, sat), laplacian(n, vio)
                if lam_min(Ls - Lv) >= -TOL_PSD:
                    exact_loewner = True
                scores = [w * r_eff(Ls, i, j) for i, j, w in vio]
                nec = max(scores, default=0.0) <= 1.0 + 1e-9
                suff = sum(scores) <= 1.0
                nec_ok_any |= nec
                suff_any |= suff
            if exact_loewner != exact_sdp:
                out["disagree_loewner"] += 1
            if exact_sdp and not nec_ok_any:
                out["necessary_violated_on_exact"] += 1
            if suff_any:
                out["sufficient_true"] += 1
                if not exact_sdp:
                    out["sufficient_true_but_inexact"] += 1
    return out


def check_chsh() -> dict:
    # vertices A0, A1, B0, B1; CHSH = A0B0 + A0B1 + A1B0 - A1B1
    J = np.zeros((4, 4))
    for (a, b, s) in [(0, 2, 1), (0, 3, 1), (1, 2, 1), (1, 3, -1)]:
        J[a, b] = J[b, a] = s / 2.0   # x^T J x counts each edge twice
    disc, xs = discrete_opt(J)
    sdp = sdp_value(J)
    return {"discrete": disc, "sdp": sdp, "tsirelson": 2 * np.sqrt(2),
            "ok": abs(disc - 2) < 1e-12 and abs(sdp - 2 * np.sqrt(2)) < 1e-6,
            "certificate_lam_min_at_best_x": max(lam_min(certificate(J, x)) for x in xs)}


def main() -> int:
    rng = np.random.default_rng(SEED)
    res = {"seed": SEED, "chsh": check_chsh(), "cycles": check_cycles(rng), "graphs": check_graphs(rng)}
    c, g, h = res["cycles"], res["graphs"], res["chsh"]
    checks = {
        "chsh_2_and_2sqrt2": bool(h["ok"]) and h["certificate_lam_min_at_best_x"] < -TOL_PSD,
        "cycles_three_way_agreement": c["disagree"] == 0,
        "cycles_both_classes_present": c["exact"] > 0 and c["inexact"] > 0,
        "cycles_wrong_criterion_caught": c["wrong_criterion_disagree"] > 0,
        "cycles_mutated_certificate_caught": c["mutated_cert_fails_where_true_passes"] > 0,
        "graphs_loewner_agreement": g["disagree_loewner"] == 0,
        "graphs_both_classes_present": g["exact"] > 0 and g["inexact"] > 0,
        "graphs_necessary_bound_holds": g["necessary_violated_on_exact"] == 0,
        "graphs_sufficient_bound_sound": g["sufficient_true_but_inexact"] == 0 and g["sufficient_true"] > 0,
    }
    res["checks"] = checks
    print(json.dumps(res, indent=1, default=float))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
