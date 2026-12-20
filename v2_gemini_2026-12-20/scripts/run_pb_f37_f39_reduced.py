#!/usr/bin/env python3
"""
run_pb_f37_f39_reduced.py — Fresh-from-scratch V2 Arb verification (reduced window, zero checkpoint reuse)
for F37p/F37e (charged NaCl) and F39 (pent2).

Rules enforced:
- Producer modules `f37c.py` and `f39.py` are imported UNMODIFIED from isolated scratch copies
  with NO `ext_checkpoint.json` or `census_checkpoint.json` present.
- Every elementary segment piece is freshly integrated in Arb on this VM across 4 worker processes;
  no producer checkpoint value is loaded during the blind run.
- Executes for F37e:
    (i)   band k=1 (B1, [0.9 T2, 1.1 T2], predicted 1) + high band k=11 (B11, [10.9 T2, 11.1 T2], predicted 1)
    (ii)  empty bands k=2 (B2, [1.9 T2, 2.1 T2], predicted 0) and k=3 (B3, [2.9 T2, 3.1 T2], predicted 0)
          + empty gap G0 ([0.1 T2, 0.9 T2], predicted 0)
    (iii) planted zero C2 in G0 at s0 = 2 + 4.53i (predicted 1, exact PREREG2 specification)
    (iv)  negative witness on B1: Z(s) + 2500 * 1.3^(-s) (dominant non-vanishing term => winding 0 != 1,
          verifying Guard exits with code 2 when tested against prediction B1 = 1).
- Executes for F39:
    (i)   band k=1 (B1, [1.3 T2, 1.7 T2], predicted 2) and band k=0 (B0, [0.3 T2, 0.7 T2], predicted 1)
    (ii)  empty gap G0 ([-0.1 T2, 0.3 T2], predicted 0) and empty gap G1 ([0.7 T2, 1.3 T2], predicted 0)
          (note: G0, B0, G1, B1 are 4 contiguous rectangles [-0.1 T2, 1.7 T2], sharing internal edges H1, H2, H3!)
    (iii) planted zero C2 in G1 at s0 = 2 + 9i (predicted 1, exact F39 PREREG specification)
    (iv)  negative witness on B0: Z(s) + 3000 * 1.3^(-s) (dominant non-vanishing term => winding 0 != 1,
          verifying Guard exits with code 2 when tested against prediction B0 = 1).
"""

from __future__ import annotations
import datetime
import importlib.util
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr


def load_mod(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    # Prevent main() from running on import by setting sys.argv temporarily if needed:
    # WAIT: f37c.py and f39.py call `main()` unconditionally at top-level bottom line!
    raise RuntimeError("Do not import directly; strip trailing `main()` call in memory only or load AST")


def load_defs_without_main(name: str, path: str):
    """Load functions/constants from producer script without executing its trailing top-level `main()` call."""
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()
    lines = src.splitlines()
    assert lines[-1].strip() == "main()", f"Expected trailing main() in {path}, got {lines[-1]!r}"
    clean_src = "\n".join(lines[:-1]) + "\n"
    mod = type(sys)(name)
    mod.__file__ = path
    exec(compile(clean_src, path, "exec"), mod.__dict__)
    return mod


def _subseg_worker(args):
    script_path, mod_name, f0_num, f0_den, f1_num, f1_den, g0_num, g0_den, g1_num, g1_den, M_str, planted_tuple = args
    mod = load_defs_without_main(mod_name, script_path)
    from flint import arb, acb
    p0 = (Fr(f0_num, f0_den), Fr(f1_num, f1_den))
    p1 = (Fr(g0_num, g0_den), Fr(g1_num, g1_den))
    M = arb(M_str)
    planted = None
    if planted_tuple is not None:
        pr_mid, pr_rad, pi_mid, pi_rad = planted_tuple
        er = arb(pr_mid) + mod.sym(arb(pr_rad))
        ei = arb(pi_mid) + mod.sym(arb(pi_rad))
        planted = (acb(er, ei),)
    d_arb, kk = mod.seg(p0, p1, M, planted=planted)
    return (d_arb.mid().str(65, radius=False), d_arb.rad().str(12), kk)


def compute_edge_parallel(pool, script_path: str, mod, edge_label: str, p, q, M, planted_str=None):
    from flint import arb
    t0 = time.time()
    L = abs(q[0] - p[0]) + abs(q[1] - p[1])
    parts = int(L / (2 * mod.RHO_MAX)) + 1
    tasks = []
    for j in range(parts):
        a0 = p[0] + (q[0] - p[0]) * j / parts
        a1 = p[1] + (q[1] - p[1]) * j / parts
        b0 = p[0] + (q[0] - p[0]) * (j + 1) / parts
        b1 = p[1] + (q[1] - p[1]) * (j + 1) / parts
        tasks.append((
            script_path,
            mod.__name__,
            a0.numerator, a0.denominator,
            a1.numerator, a1.denominator,
            b0.numerator, b0.denominator,
            b1.numerator, b1.denominator,
            M.str(40, radius=False) if False else str(float(M.upper())) if False else M.upper().str(40, radius=False),
            planted_str,
        ))
    tot = arb(0)
    npieces = 0
    for mid_s, rad_s, kk in pool.map(_subseg_worker, tasks, chunksize=4):
        tot += arb(mid_s) + mod.sym(arb(rad_s) + arb("1e-60"))
        npieces += kk
    dt = time.time() - t0
    print(f"  Edge {edge_label:12s}: dArg={tot.str(12)} pieces={npieces:4d} ({dt:.1f}s)", flush=True)
    return tot, npieces, dt


def run_f37e_reduced(script_path: str, out_json: str):
    utc0 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t_all = time.time()
    print("=================================================================")
    print(f"=== PB_F37e REDUCED WINDOW (FRESH ARB, ZERO CHECKPOINT) ===")
    print(f"START_UTC: {utc0}")
    mod = load_defs_without_main("f37c_v2", script_path)
    from flint import arb, acb
    M = mod.M_bound()
    print(f"M_bound (Re s >= 1.51) = {M.str(10)}", flush=True)

    SL, SH = mod.SL, mod.SH
    EDGES = mod.EDGES  # 24 edges for B0, G0, B1, G1, B2, G2, B3, ..., B11
    # Indices in NAMES:
    # 1: G0 [EDGES[1], EDGES[2]] = [0.1 T2, 0.9 T2] (pred 0)
    # 2: B1 [EDGES[2], EDGES[3]] = [0.9 T2, 1.1 T2] (pred 1)
    # 4: B2 [EDGES[4], EDGES[5]] = [1.9 T2, 2.1 T2] (pred 0)
    # 6: B3 [EDGES[6], EDGES[7]] = [2.9 T2, 3.1 T2] (pred 0)
    # 22: B11 [EDGES[22], EDGES[23]] = [10.9 T2, 11.1 T2] (pred 1)
    band_specs = [
        ("G0", 1, 0),
        ("B1", 2, 1),
        ("B2", 4, 0),
        ("B3", 6, 0),
        ("B11", 22, 1),
    ]
    edge_cache = {}
    results = {"start_utc": utc0, "M_bound": M.str(12), "bands": {}}

    with ProcessPoolExecutor(max_workers=4) as pool:
        for bname, idx, pred in band_specs:
            a, b = EDGES[idx], EDGES[idx + 1]
            for h_idx in (idx, idx + 1):
                hk = f"H{h_idx}"
                if hk not in edge_cache:
                    edge_cache[hk] = compute_edge_parallel(pool, script_path, mod, hk, (SL, EDGES[h_idx]), (SH, EDGES[h_idx]), M)
            vk_r = f"V{idx}_R"
            vk_l = f"V{idx}_L"
            edge_cache[vk_r] = compute_edge_parallel(pool, script_path, mod, vk_r, (SH, a), (SH, b), M)
            edge_cache[vk_l] = compute_edge_parallel(pool, script_path, mod, vk_l, (SL, a), (SL, b), M)

            w = (edge_cache[f"H{idx}"][0] + edge_cache[vk_r][0] - edge_cache[f"H{idx+1}"][0] - edge_cache[vk_l][0]) / (2 * mod.PI)
            pcs = edge_cache[f"H{idx}"][1] + edge_cache[vk_r][1] + edge_cache[f"H{idx+1}"][1] + edge_cache[vk_l][1]
            ok = bool((w - pred).abs_upper() < arb("0.1"))
            results["bands"][bname] = {
                "winding_arb": w.str(12),
                "predicted": pred,
                "abs_err_upper": (w - pred).abs_upper().str(6),
                "pieces": pcs,
                "pass": ok,
            }
            print(f"  => BAND {bname:3s}: winding = {w.str(12)} (predicted {pred}, |w-pred| <= {(w-pred).abs_upper().str(5)}, pass={ok})", flush=True)

        # (iii) Planted zero C2 in G0 (idx=1) at s0 = 2 + 4.53i (exact PREREG2 spec)
        print("\n--- (iii) F37 Planted Zero Control C2 in G0 (s0 = 2 + 4.53i) ---", flush=True)
        s0 = acb(arb(2), arb("4.53"))
        eps = -(mod.lam_coeffs(s0, "nacl", 0)[0] * (acb.pi() ** s0) / s0.gamma()) * (acb(13) / 10) ** s0
        Mp = M + eps.abs_upper() * arb("1.3") ** arb("-1.51")
        eps_str = (
            eps.real.mid().str(160, radius=False), eps.real.rad().str(20),
            eps.imag.mid().str(160, radius=False), eps.imag.rad().str(20),
        )
        a, b = EDGES[1], EDGES[2]
        p_bot, p1, _ = compute_edge_parallel(pool, script_path, mod, "G0_pl_bot", (SL, a), (SH, a), Mp, eps_str)
        p_rgt, p2, _ = compute_edge_parallel(pool, script_path, mod, "G0_pl_rgt", (SH, a), (SH, b), Mp, eps_str)
        p_top, p3, _ = compute_edge_parallel(pool, script_path, mod, "G0_pl_top", (SH, b), (SL, b), Mp, eps_str)
        p_lft, p4, _ = compute_edge_parallel(pool, script_path, mod, "G0_pl_lft", (SL, b), (SL, a), Mp, eps_str)
        w_pl = (p_bot + p_rgt + p_top + p_lft) / (2 * mod.PI)
        ok_pl = bool((w_pl - 1).abs_upper() < arb("0.1"))
        results["planted_G0"] = {"winding_arb": w_pl.str(12), "pieces": p1 + p2 + p3 + p4, "pass": ok_pl}
        print(f"  => PLANTED G0: winding = {w_pl.str(12)} (expected 1, pass={ok_pl})", flush=True)

        # (iv) Negative witness on B1 (idx=2): add dominant non-vanishing term 2500 * 1.3^(-s)
        print("\n--- (iv) F37 Negative Witness on B1 (Z + 2500 * 1.3^(-s) => 0 zeros vs pred 1) ---", flush=True)
        M_neg = M + arb(2500) * arb("1.3") ** arb("-1.51")
        neg_str = ("2500", "0", "0", "0")
        a, b = EDGES[2], EDGES[3]
        n_bot, n1, _ = compute_edge_parallel(pool, script_path, mod, "B1_neg_bot", (SL, a), (SH, a), M_neg, neg_str)
        n_rgt, n2, _ = compute_edge_parallel(pool, script_path, mod, "B1_neg_rgt", (SH, a), (SH, b), M_neg, neg_str)
        n_top, n3, _ = compute_edge_parallel(pool, script_path, mod, "B1_neg_top", (SH, b), (SL, b), M_neg, neg_str)
        n_lft, n4, _ = compute_edge_parallel(pool, script_path, mod, "B1_neg_lft", (SL, b), (SL, a), M_neg, neg_str)
        w_neg = (n_bot + n_rgt + n_top + n_lft) / (2 * mod.PI)
        rc_guard = subprocess.call([
            sys.executable, "-c",
            f"import sys; sys.path.insert(0, '/home/antigravity/v2_verify/pb_scratch/F37/repro'); "
            f"from prereg_guard import Guard; G = Guard(); "
            f"G.control('PRED_B1_equals_1', False, '{w_neg.str(8)}'); G.require()"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        neg_rejected = bool((w_neg - 0).abs_upper() < arb("0.1")) and (rc_guard == 2)
        results["negative_witness_B1"] = {
            "winding_arb": w_neg.str(12),
            "pieces": n1 + n2 + n3 + n4,
            "guard_exit_code": rc_guard,
            "rejected_as_expected": neg_rejected,
        }
        print(f"  => NEGATIVE WITNESS B1: winding = {w_neg.str(12)} (refutes pred 1, Guard exit={rc_guard}, rejected={neg_rejected})", flush=True)

    utc1 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    results["end_blind_utc"] = utc1
    results["wall_seconds"] = round(time.time() - t_all, 2)
    with open(out_json, "w") as fp:
        json.dump(results, fp, indent=2)
    print(f"F37e REDUCED WINDOW DONE AT {utc1} ({results['wall_seconds']}s)\n", flush=True)


def run_f39_reduced(script_path: str, out_json: str):
    utc0 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t_all = time.time()
    print("=================================================================")
    print(f"=== PB_F39 REDUCED WINDOW (FRESH ARB, ZERO CHECKPOINT) ===")
    print(f"START_UTC: {utc0}")
    mod = load_defs_without_main("f39_v2", script_path)
    from flint import arb, acb
    M = mod.M_bound()
    print(f"M_bound (Re s >= 1.51) = {M.str(10)}", flush=True)

    SL, SH = mod.SL, mod.SH
    EDGES = mod.EDGES
    band_specs = [
        ("G0", 0, 0),
        ("B0", 1, 1),
        ("G1", 2, 0),
        ("B1", 3, 2),
    ]
    edge_cache = {}
    results = {"start_utc": utc0, "M_bound": M.str(12), "bands": {}}

    with ProcessPoolExecutor(max_workers=4) as pool:
        for bname, idx, pred in band_specs:
            a, b = EDGES[idx], EDGES[idx + 1]
            for h_idx in (idx, idx + 1):
                hk = f"H{h_idx}"
                if hk not in edge_cache:
                    edge_cache[hk] = compute_edge_parallel(pool, script_path, mod, hk, (SL, EDGES[h_idx]), (SH, EDGES[h_idx]), M)
            vk_r = f"V{idx}_R"
            vk_l = f"V{idx}_L"
            edge_cache[vk_r] = compute_edge_parallel(pool, script_path, mod, vk_r, (SH, a), (SH, b), M)
            edge_cache[vk_l] = compute_edge_parallel(pool, script_path, mod, vk_l, (SL, a), (SL, b), M)

            w = (edge_cache[f"H{idx}"][0] + edge_cache[vk_r][0] - edge_cache[f"H{idx+1}"][0] - edge_cache[vk_l][0]) / (2 * mod.PI)
            pcs = edge_cache[f"H{idx}"][1] + edge_cache[vk_r][1] + edge_cache[f"H{idx+1}"][1] + edge_cache[vk_l][1]
            ok = bool((w - pred).abs_upper() < arb("0.1"))
            results["bands"][bname] = {
                "winding_arb": w.str(12),
                "predicted": pred,
                "abs_err_upper": (w - pred).abs_upper().str(6),
                "pieces": pcs,
                "pass": ok,
            }
            print(f"  => BAND {bname:3s}: winding = {w.str(12)} (predicted {pred}, |w-pred| <= {(w-pred).abs_upper().str(5)}, pass={ok})", flush=True)

        # (iii) Planted zero C2 in G1 (idx=2) at s0 = 2 + 9i (exact F39 PREREG spec)
        print("\n--- (iii) F39 Planted Zero Control C2 in G1 (s0 = 2 + 9i) ---", flush=True)
        s0 = acb(arb(2), arb("9.0"))
        eps = -(mod.zseries(s0)[0]) * (acb(13) / 10) ** s0
        Mp = M + eps.abs_upper() * arb("1.3") ** arb("-1.51")
        eps_str = (
            eps.real.mid().str(85, radius=False), eps.real.rad().str(20),
            eps.imag.mid().str(85, radius=False), eps.imag.rad().str(20),
        )
        a, b = EDGES[2], EDGES[3]
        p_bot, p1, _ = compute_edge_parallel(pool, script_path, mod, "G1_pl_bot", (SL, a), (SH, a), Mp, eps_str)
        p_rgt, p2, _ = compute_edge_parallel(pool, script_path, mod, "G1_pl_rgt", (SH, a), (SH, b), Mp, eps_str)
        p_top, p3, _ = compute_edge_parallel(pool, script_path, mod, "G1_pl_top", (SH, b), (SL, b), Mp, eps_str)
        p_lft, p4, _ = compute_edge_parallel(pool, script_path, mod, "G1_pl_lft", (SL, b), (SL, a), Mp, eps_str)
        w_pl = (p_bot + p_rgt + p_top + p_lft) / (2 * mod.PI)
        ok_pl = bool((w_pl - 1).abs_upper() < arb("0.1"))
        results["planted_G1"] = {"winding_arb": w_pl.str(12), "pieces": p1 + p2 + p3 + p4, "pass": ok_pl}
        print(f"  => PLANTED G1: winding = {w_pl.str(12)} (expected 1, pass={ok_pl})", flush=True)

        # (iv) Negative witness on B0 (idx=1): Z(s) + 3000 * 1.3^(-s)
        print("\n--- (iv) F39 Negative Witness on B0 (Z + 3000 * 1.3^(-s) => 0 zeros vs pred 1) ---", flush=True)
        M_neg = M + arb(3000) * arb("1.3") ** arb("-1.51")
        neg_str = ("3000", "0", "0", "0")
        a, b = EDGES[1], EDGES[2]
        n_bot, n1, _ = compute_edge_parallel(pool, script_path, mod, "B0_neg_bot", (SL, a), (SH, a), M_neg, neg_str)
        n_rgt, n2, _ = compute_edge_parallel(pool, script_path, mod, "B0_neg_rgt", (SH, a), (SH, b), M_neg, neg_str)
        n_top, n3, _ = compute_edge_parallel(pool, script_path, mod, "B0_neg_top", (SH, b), (SL, b), M_neg, neg_str)
        n_lft, n4, _ = compute_edge_parallel(pool, script_path, mod, "B0_neg_lft", (SL, b), (SL, a), M_neg, neg_str)
        w_neg = (n_bot + n_rgt + n_top + n_lft) / (2 * mod.PI)
        rc_guard = subprocess.call([
            sys.executable, "-c",
            f"import sys; sys.path.insert(0, '/home/antigravity/v2_verify/pb_scratch/F39/repro'); "
            f"from prereg_guard import Guard; G = Guard(); "
            f"G.control('PRED_B0_equals_1', False, '{w_neg.str(8)}'); G.require()"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        neg_rejected = bool((w_neg - 0).abs_upper() < arb("0.1")) and (rc_guard == 2)
        results["negative_witness_B0"] = {
            "winding_arb": w_neg.str(12),
            "pieces": n1 + n2 + n3 + n4,
            "guard_exit_code": rc_guard,
            "rejected_as_expected": neg_rejected,
        }
        print(f"  => NEGATIVE WITNESS B0: winding = {w_neg.str(12)} (refutes pred 1, Guard exit={rc_guard}, rejected={neg_rejected})", flush=True)

    utc1 = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    results["end_blind_utc"] = utc1
    results["wall_seconds"] = round(time.time() - t_all, 2)
    with open(out_json, "w") as fp:
        json.dump(results, fp, indent=2)
    print(f"F39 REDUCED WINDOW DONE AT {utc1} ({results['wall_seconds']}s)\n", flush=True)


if __name__ == "__main__":
    which = sys.argv[1]
    if which in ("f37", "all"):
        run_f37e_reduced(
            "/home/antigravity/v2_verify/pb_scratch/F37/experiments/F37_harmonic_localisation/E1/f37c.py",
            "/home/antigravity/v2_gemini_2026-12-20/logs/PB_F37e_reduced_blind.json",
        )
    if which in ("f39", "all"):
        run_f39_reduced(
            "/home/antigravity/v2_verify/pb_scratch/F39/experiments/F39_pent2_halfbeat/E1/f39.py",
            "/home/antigravity/v2_gemini_2026-12-20/logs/PB_F39_reduced_blind.json",
        )
