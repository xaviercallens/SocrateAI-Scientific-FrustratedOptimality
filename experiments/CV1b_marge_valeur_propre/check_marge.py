#!/usr/bin/env python3
"""CV1b (PREREG.md): graph and cycle checks of CV1 with an eigenvalue margin on the certificate. Tier X.

Exit code 0 iff P1..P6 all hold.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "CV1_certificats_duaux"))
from check_certificats import (TOL_VAL, AMBIG, TOL_PSD, sdp_value, discrete_opt, certificate,  # noqa: E402
                               laplacian, r_eff)

SEED = 20261230
EIG_MARGIN = 1e-4


def margin(J: np.ndarray, xs: list[np.ndarray]) -> float:
    """mu = max over optimal x of m(x): lambda_min(Z_x) if negative beyond TOL_PSD, else lambda_2(Z_x)."""
    best = -np.inf
    for x in xs:
        ev = np.linalg.eigvalsh(certificate(J, x))
        best = max(best, ev[0] if ev[0] < -TOL_PSD else ev[1])
    return float(best)


def classify(J: np.ndarray, out: dict) -> tuple[bool, list[np.ndarray]] | None:
    disc, xs = discrete_opt(J)
    gap = (sdp_value(J) - disc) / max(1.0, abs(disc))
    mu = margin(J, xs)
    if abs(mu) < EIG_MARGIN:
        out["set_aside_margin"] += 1
        return None
    if TOL_VAL < gap < AMBIG:
        out["set_aside_gap"] += 1
        return None
    out["instances"] += 1
    exact = bool(gap <= TOL_VAL)
    out["exact" if exact else "inexact"] += 1
    return exact, xs


def graphs(rng: np.random.Generator) -> dict:
    out = {"instances": 0, "set_aside_margin": 0, "set_aside_gap": 0, "exact": 0, "inexact": 0,
           "disagree_loewner": 0, "necessary_violated_on_exact": 0, "sufficient_true": 0,
           "sufficient_true_but_inexact": 0}
    for n in range(4, 10):
        for _ in range(60):
            p = rng.uniform(0.35, 0.9)
            edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < p]
            if len(edges) < n:
                continue
            J = np.zeros((n, n))
            for i, j in edges:
                J[i, j] = J[j, i] = rng.choice([-1.0, 1.0]) * np.exp(rng.uniform(np.log(0.2), np.log(5.0)))
            r = classify(J, out)
            if r is None:
                continue
            exact, xs = r
            loewner, nec_all, suff_any = False, True, False
            for x in xs:
                sat = [(i, j, abs(J[i, j])) for i, j in edges if J[i, j] * x[i] * x[j] > 0]
                vio = [(i, j, abs(J[i, j])) for i, j in edges if J[i, j] * x[i] * x[j] < 0]
                Ls, Lv = laplacian(n, sat), laplacian(n, vio)
                loewner |= float(np.linalg.eigvalsh(Ls - Lv)[0]) >= -TOL_PSD
                sc = [w * r_eff(Ls, i, j) for i, j, w in vio]
                nec_all &= max(sc, default=0.0) <= 1.0 + 1e-9
                suff_any |= sum(sc) <= 1.0
            out["disagree_loewner"] += int(loewner != exact)
            out["necessary_violated_on_exact"] += int(exact and not nec_all)
            out["sufficient_true"] += int(suff_any)
            out["sufficient_true_but_inexact"] += int(suff_any and not exact)
    return out


def cycles(rng: np.random.Generator) -> dict:
    out = {"instances": 0, "set_aside_margin": 0, "set_aside_gap": 0, "exact": 0, "inexact": 0,
           "disagree": 0, "literal_wrong_disagree": 0}
    for L in range(3, 11):
        for _ in range(40):
            w = np.exp(rng.uniform(np.log(0.2), np.log(5.0), L))
            s = rng.choice([-1.0, 1.0], L)
            if np.prod(s) > 0:
                s[rng.integers(L)] *= -1
            J = np.zeros((L, L))
            for k in range(L):
                J[k, (k + 1) % L] = J[(k + 1) % L, k] = s[k] * w[k]
            r = classify(J, out)
            if r is None:
                continue
            exact, xs = r
            m = int(np.argmin(w))
            cert = any(float(np.linalg.eigvalsh(certificate(J, x))[0]) >= -TOL_PSD for x in xs)
            crit = 1.0 / w[m] >= np.sum(1.0 / np.delete(w, m))
            out["disagree"] += int(not (exact == cert == crit))
            out["literal_wrong_disagree"] += int(bool(w[m] * np.sum(np.delete(w, m)) <= 1.0) != exact)
    return out


def main() -> int:
    rng = np.random.default_rng(SEED)
    g, c = graphs(rng), cycles(rng)
    checks = {k: bool(v) for k, v in {
        "P1_graphs_loewner": g["disagree_loewner"] == 0,
        "P2_necessary_bound": g["necessary_violated_on_exact"] == 0,
        "P3_sufficient_bound": g["sufficient_true_but_inexact"] == 0 and g["sufficient_true"] > 0,
        "P4_cycles_three_way": c["disagree"] == 0,
        "P5_literal_wrong_criterion": c["literal_wrong_disagree"] >= 0.10 * c["instances"],
        "P6_both_classes": min(g["exact"], g["inexact"], c["exact"], c["inexact"]) >= 20,
    }.items()}
    print(json.dumps({"seed": SEED, "eig_margin": EIG_MARGIN, "graphs": g, "cycles": c, "checks": checks},
                     indent=1, default=float))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
