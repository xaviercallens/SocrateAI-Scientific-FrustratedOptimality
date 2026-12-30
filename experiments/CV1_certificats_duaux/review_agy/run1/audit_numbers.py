#!/usr/bin/env python3
"""Audit every number in README.md and program/CONVERGENCE_CERTIFICATS.md against run_output.json
and against the raw per-instance gaps/margins of seed 20261229 (including the Run-1 journal diagnostics).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

# Import reference functions without modifying the repository
sys.path.insert(0, "<checkout>/experiments/CV1_certificats_duaux")
import check_certificats as ref  # noqa: E402


def main() -> int:
    run_out = json.loads(
        Path("<checkout>/experiments/CV1_certificats_duaux/run_output.json").read_text()
    )

    # 1. Direct checks against run_output.json
    assert run_out["seed"] == 20261229
    assert run_out["chsh"]["discrete"] == 2.0
    assert round(run_out["chsh"]["sdp"], 10) == 2.8284271246
    assert round(run_out["chsh"]["tsirelson"], 10) == 2.8284271247
    assert round(run_out["chsh"]["certificate_lam_min_at_best_x"], 3) == -0.618

    c = run_out["cycles"]
    assert c["instances"] == 359
    assert c["set_aside"] == 1
    assert c["exact"] == 99
    assert c["inexact"] == 260
    assert c["exact"] + c["inexact"] == c["instances"]
    assert c["disagree"] == 0
    assert c["wrong_criterion_disagree"] == 260
    assert c["mutated_cert_fails_where_true_passes"] == 99

    g = run_out["graphs"]
    assert g["instances"] == 216
    assert g["set_aside"] == 0
    assert g["exact"] == 106
    assert g["inexact"] == 110
    assert g["exact"] + g["inexact"] == g["instances"]
    assert g["disagree_loewner"] == 0
    assert g["necessary_violated_on_exact"] == 0
    assert g["sufficient_true"] == 82
    assert g["sufficient_true_but_inexact"] == 0

    # 2. Replay seed 20261229 collecting per-instance relative gaps and margins to audit the README Journal section:
    #    - "Run 1 : tolérance de 1e-5 ... 2 désaccords apparents sur les cycles et 1 sur les graphes."
    #    - "Les écarts mesurés étaient de 5,6e-6 et 7,1e-6 pour des marges de −0,008 et −0,013."
    #    - "Les instances exactes ont un écart d'au plus 1,3e-10."
    rng = np.random.default_rng(ref.SEED)
    _ = ref.check_chsh()

    cycle_run1_disagreements = []
    cycle_set_aside_details = []
    exact_max_rel_gap_cycles = 0.0
    exact_max_abs_gap_cycles = 0.0

    for L in range(3, 9):
        for idx in range(60):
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
            margin_scaled = crit * w[m]  # 1 - w_min * sum_{j != min} 1/w_j

            # Note: in check_certificats.py, if abs(crit)*w[m] < MARGIN, discrete_opt & sdp_value are NOT called
            # (neither use rng, so calling them here does NOT alter the RNG stream!).
            disc, xs = ref.discrete_opt(J)
            sdp = ref.sdp_value(J)
            rel_gap = (sdp - disc) / max(1.0, abs(disc))
            abs_gap = sdp - disc

            # Run 1 check (no set_aside, TOL_VAL = 1e-5):
            exact_sdp_1e5 = rel_gap <= 1e-5
            exact_sdp_abs_1e5 = abs_gap <= 1e-5
            exact_crit = crit >= 0
            exact_cert_1e5 = any(ref.lam_min(ref.certificate(J, x)) >= -1e-5 for x in xs)
            if not (exact_sdp_1e5 == exact_crit) or not (exact_sdp_abs_1e5 == exact_crit):
                cycle_run1_disagreements.append({
                    "L": L,
                    "idx": idx,
                    "crit": float(crit),
                    "margin_scaled": float(margin_scaled),
                    "rel_gap": float(rel_gap),
                    "abs_gap": float(abs_gap),
                    "exact_crit": bool(exact_crit),
                    "exact_cert_1e8": bool(any(ref.lam_min(ref.certificate(J, x)) >= -1e-8 for x in xs)),
                    "exact_cert_1e5": bool(exact_cert_1e5),
                })

            if abs(crit) * w[m] < ref.MARGIN or (ref.TOL_VAL < rel_gap < ref.AMBIG):
                cycle_set_aside_details.append({
                    "L": L,
                    "idx": idx,
                    "crit": float(crit),
                    "margin_scaled": float(margin_scaled),
                    "rel_gap": float(rel_gap),
                    "abs_gap": float(abs_gap),
                })
            elif exact_crit:
                exact_max_rel_gap_cycles = max(exact_max_rel_gap_cycles, abs(rel_gap))
                exact_max_abs_gap_cycles = max(exact_max_abs_gap_cycles, abs(abs_gap))

    graph_run1_disagreements = []
    exact_max_rel_gap_graphs = 0.0
    exact_max_abs_gap_graphs = 0.0

    for n in range(4, 9):
        for idx in range(50):
            p = rng.uniform(0.35, 0.9)
            edges = [(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < p]
            if len(edges) < n:
                continue
            J = np.zeros((n, n))
            for i, j in edges:
                J[i, j] = J[j, i] = rng.choice([-1.0, 1.0]) * np.exp(rng.uniform(np.log(0.2), np.log(5.0)))
            disc, xs = ref.discrete_opt(J)
            sdp = ref.sdp_value(J)
            rel_gap = (sdp - disc) / max(1.0, abs(disc))
            abs_gap = sdp - disc
            min_eigs = [ref.lam_min(ref.certificate(J, x)) for x in xs]
            exact_loewner_1e8 = max(min_eigs) >= -1e-8
            exact_loewner_1e5 = max(min_eigs) >= -1e-5
            if (rel_gap <= 1e-5) != exact_loewner_1e8 or (abs_gap <= 1e-5) != exact_loewner_1e8:
                graph_run1_disagreements.append({
                    "n": n,
                    "idx": idx,
                    "rel_gap": float(rel_gap),
                    "abs_gap": float(abs_gap),
                    "max_cert_lam_min": float(max(min_eigs)),
                    "exact_loewner_1e8": bool(exact_loewner_1e8),
                    "exact_loewner_1e5": bool(exact_loewner_1e5),
                })
            if exact_loewner_1e8:
                exact_max_rel_gap_graphs = max(exact_max_rel_gap_graphs, abs(rel_gap))
                exact_max_abs_gap_graphs = max(exact_max_abs_gap_graphs, abs(abs_gap))

    report = {
        "direct_json_match": True,
        "cycle_set_aside_details": cycle_set_aside_details,
        "cycle_run1_disagreements_at_1e5": cycle_run1_disagreements,
        "graph_run1_disagreements_at_1e5": graph_run1_disagreements,
        "exact_max_rel_gap_cycles": exact_max_rel_gap_cycles,
        "exact_max_abs_gap_cycles": exact_max_abs_gap_cycles,
        "exact_max_rel_gap_graphs": exact_max_rel_gap_graphs,
        "exact_max_abs_gap_graphs": exact_max_abs_gap_graphs,
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
