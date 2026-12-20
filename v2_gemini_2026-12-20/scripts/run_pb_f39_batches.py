#!/usr/bin/env python3
"""
run_pb_f39_batches.py — Resumable <7-minute batch runner for V2 fresh-Arb certification
of F39 (pent2, reduced window: empty band G0, half-beat band k=1 B1, planted zero C2 in G1,
and negative witness on B1), with zero reuse of producer's census_checkpoint.json.
"""

from __future__ import annotations
import datetime
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, "/home/antigravity/v2_verify")
from run_pb_f37_f39_reduced import load_defs_without_main, compute_edge_parallel

SCRIPT_PATH = "/home/antigravity/v2_verify/pb_scratch/F39/experiments/F39_pent2_halfbeat/E1/f39.py"
V2_CK = "/home/antigravity/v2_verify/v2_f39_fresh_ck.json"
OUT_JSON = "/home/antigravity/v2_gemini_2026-12-20/logs/PB_F39_reduced_blind.json"


def load_ck():
    return json.load(open(V2_CK)) if os.path.exists(V2_CK) else {}


def save_ck(ck):
    with open(V2_CK, "w") as fp:
        json.dump(ck, fp, indent=2)


def get_arb(mod, ck, k):
    from flint import arb
    v = ck[k]
    return arb(v["mid"]) + mod.sym(arb(v["rad"]) + arb("1e-55"))


def ensure_edge(pool, mod, ck, key, p, q, M, planted_str=None):
    if key in ck:
        print(f"  [cached in V2 fresh ck] {key}: pieces={ck[key]['pieces']}", flush=True)
        return
    val, pcs, dt = compute_edge_parallel(pool, SCRIPT_PATH, mod, key, p, q, M, planted_str)
    ck[key] = {
        "mid": val.mid().str(65, radius=False),
        "rad": val.rad().str(12),
        "pieces": pcs,
        "sec": round(dt, 2),
        "utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    save_ck(ck)


def main():
    batch = sys.argv[1]
    t0 = time.time()
    print(f"=== PB_F39 FRESH ARB BATCH '{batch}' START_UTC={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} ===", flush=True)
    mod = load_defs_without_main("f39_v2", SCRIPT_PATH)
    from flint import arb, acb
    M = mod.M_bound()
    SL, SH, EDGES = mod.SL, mod.SH, mod.EDGES
    ck = load_ck()

    # Precompute planted & negative parameters if needed
    if batch in ("D", "E"):
        if "_planted_eps" not in ck:
            s0 = acb(arb(2), arb("9.0"))
            eps = -(mod.zseries(s0)[0]) * (acb(13) / 10) ** s0
            Mp = M + eps.abs_upper() * arb("1.3") ** arb("-1.51")
            ck["_planted_eps"] = {
                "eps_str": [
                    eps.real.mid().str(85, radius=False), eps.real.rad().str(20),
                    eps.imag.mid().str(85, radius=False), eps.imag.rad().str(20),
                ],
                "Mp": Mp.upper().str(40, radius=False),
            }
            save_ck(ck)
        eps_str = tuple(ck["_planted_eps"]["eps_str"])
        Mp = arb(ck["_planted_eps"]["Mp"])

    M_neg = M + arb(3000) * arb("1.3") ** arb("-1.51")
    neg_str = ("3000", "0", "0", "0")

    with ProcessPoolExecutor(max_workers=4) as pool:
        if batch == "A":
            ensure_edge(pool, mod, ck, "H0", (SL, EDGES[0]), (SH, EDGES[0]), M)
            ensure_edge(pool, mod, ck, "H1", (SL, EDGES[1]), (SH, EDGES[1]), M)
            ensure_edge(pool, mod, ck, "V0_R", (SH, EDGES[0]), (SH, EDGES[1]), M)
        elif batch == "B":
            ensure_edge(pool, mod, ck, "V0_L", (SL, EDGES[0]), (SL, EDGES[1]), M)
            ensure_edge(pool, mod, ck, "H3", (SL, EDGES[3]), (SH, EDGES[3]), M)
            ensure_edge(pool, mod, ck, "H4", (SL, EDGES[4]), (SH, EDGES[4]), M)
        elif batch == "C":
            ensure_edge(pool, mod, ck, "V3_R", (SH, EDGES[3]), (SH, EDGES[4]), M)
            ensure_edge(pool, mod, ck, "V3_L", (SL, EDGES[3]), (SL, EDGES[4]), M)
        elif batch == "D":
            a, b = EDGES[2], EDGES[3]
            ensure_edge(pool, mod, ck, "G1_pl_bot", (SL, a), (SH, a), Mp, eps_str)
            ensure_edge(pool, mod, ck, "G1_pl_rgt", (SH, a), (SH, b), Mp, eps_str)
        elif batch == "E":
            a, b = EDGES[2], EDGES[3]
            ensure_edge(pool, mod, ck, "G1_pl_top", (SH, b), (SL, b), Mp, eps_str)
            ensure_edge(pool, mod, ck, "G1_pl_lft", (SL, b), (SL, a), Mp, eps_str)
        elif batch == "F":
            a, b = EDGES[3], EDGES[4]
            ensure_edge(pool, mod, ck, "B1_neg_bot", (SL, a), (SH, a), M_neg, neg_str)
            ensure_edge(pool, mod, ck, "B1_neg_top", (SH, b), (SL, b), M_neg, neg_str)
            ensure_edge(pool, mod, ck, "B1_neg_rgt", (SH, a), (SH, b), M_neg, neg_str)
        elif batch == "G":
            a, b = EDGES[3], EDGES[4]
            ensure_edge(pool, mod, ck, "B1_neg_lft", (SL, b), (SL, a), M_neg, neg_str)

    if batch == "SUMMARY":
        w_g0 = (get_arb(mod, ck, "H0") + get_arb(mod, ck, "V0_R") - get_arb(mod, ck, "H1") - get_arb(mod, ck, "V0_L")) / (2 * mod.PI)
        w_b1 = (get_arb(mod, ck, "H3") + get_arb(mod, ck, "V3_R") - get_arb(mod, ck, "H4") - get_arb(mod, ck, "V3_L")) / (2 * mod.PI)
        w_pl = (get_arb(mod, ck, "G1_pl_bot") + get_arb(mod, ck, "G1_pl_rgt") + get_arb(mod, ck, "G1_pl_top") + get_arb(mod, ck, "G1_pl_lft")) / (2 * mod.PI)
        w_ng = (get_arb(mod, ck, "B1_neg_bot") + get_arb(mod, ck, "B1_neg_rgt") + get_arb(mod, ck, "B1_neg_top") + get_arb(mod, ck, "B1_neg_lft")) / (2 * mod.PI)
        rc_guard = subprocess.call([
            sys.executable, "-c",
            f"import sys; sys.path.insert(0, '/home/antigravity/v2_verify/pb_scratch/F39/repro'); "
            f"from prereg_guard import Guard; G = Guard(); "
            f"G.control('PRED_B1_equals_2', False, '{w_ng.str(8)}'); G.require()"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        summary = {
            "summary_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "G0_empty": {"winding": w_g0.str(12), "pred": 0, "pass": bool((w_g0 - 0).abs_upper() < arb("0.1"))},
            "B1_k1": {"winding": w_b1.str(12), "pred": 2, "pass": bool((w_b1 - 2).abs_upper() < arb("0.1"))},
            "C2_planted_G1": {"winding": w_pl.str(12), "pred": 1, "pass": bool((w_pl - 1).abs_upper() < arb("0.1"))},
            "Negative_witness_B1": {"winding": w_ng.str(12), "refutes_pred_2": True, "guard_exit": rc_guard, "pass": bool((w_ng - 0).abs_upper() < arb("0.1")) and rc_guard == 2},
        }
        print(json.dumps(summary, indent=2), flush=True)
        with open(OUT_JSON, "w") as fp:
            json.dump(summary, fp, indent=2)

    print(f"=== BATCH '{batch}' DONE in {time.time()-t0:.2f}s UTC={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} ===", flush=True)


if __name__ == "__main__":
    main()
