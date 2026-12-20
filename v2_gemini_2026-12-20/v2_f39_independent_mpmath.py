#!/usr/bin/env python3
"""
v2_f39_independent_mpmath.py — Blind V2 independent reimplementation (P-C) for F39 (pent2).

Author / Verifier V2: Gemini (Antigravity), 2026-12-20.
Blindness attestation: Written strictly from the mathematical definition in
`experiments/F39_pent2_halfbeat/PREREG.md` BEFORE reading `E1/f39.py`, `RESULT.md`,
or the F39 entry in `RESULTS_LOG.md`.

Mathematical method (completely distinct from producer's Arb Mellin quadrature + Taylor models):
1. Ewald / Epstein incomplete-gamma decomposition with split parameter alpha > 0:
     Z(s) = sum_{v in Z^3 \ {0}} cos(2*pi*(x + y + 2*z)/5) * (x^2 + y^2 + z^2)^(-s)
     pi^(-s) * Gamma(s) * Z(s)
       = sum_{n >= 1} c_n * (pi*n)^(-s) * Gamma(s, pi*alpha*n)
         - alpha^s / s
         + sum_{N >= 6} d_N * (pi*N/25)^(s - 3/2) * Gamma(3/2 - s, pi*N / (25*alpha))
   where c_n = sum_{x^2+y^2+z^2=n} cos(2*pi*(x+y+2*z)/5) and
   d_N = #{m in Z^3 : (5*m_1+1)^2 + (5*m_2+1)^2 + (5*m_3+2)^2 = N}.
2. Internal Ewald alpha-invariance self-check comparing alpha = 0.55 vs alpha = 1.35.
3. Adaptive argument principle (1/(2*pi) * Delta arg Z) on the 22 shared edges of the
   7 rectangles (G0, B0, G1, B1, G2, B2, G3) in [1.55, 2.92] x [-0.1*T2, 3.3*T2],
   recursively subdividing until |Delta arg Z| <= 0.20 rad and
   |Z(b) - Z(a)| <= 0.30 * min(|Z(a)|, |Z(b)|) on every sub-segment.
4. Explicit root polishing (`mpmath.findroot`) inside each non-empty band + 32-point
   Rouche circle check on |s - z_*| = 1e-3 verifying simplicity and disjointness.
5. Positive planted-zero control in G1 (s0 = 2 + 9i) and constant-shift negative control on B0.
"""

from __future__ import annotations
import datetime
import json
import math
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import mpmath as mp

DPS = 28
mp.mp.dps = DPS

T2 = mp.mpf("9.0647202836")
SIGMA_MIN = mp.mpf("1.55")
SIGMA_MAX = mp.mpf("2.92")
EDGE_MULT = [
    mp.mpf("-0.1"),
    mp.mpf("0.3"),
    mp.mpf("0.7"),
    mp.mpf("1.3"),
    mp.mpf("1.7"),
    mp.mpf("2.3"),
    mp.mpf("2.7"),
    mp.mpf("3.3"),
]
RECT_NAMES = ["G0", "B0", "G1", "B1", "G2", "B2", "G3"]
PREDICTED = {"G0": 0, "B0": 1, "G1": 0, "B1": 2, "G2": 0, "B2": 2, "G3": 0}


def build_ewald_shells(alpha_str: str = "0.55", cutoff: float = 64.0, dps: int = DPS):
    mp.mp.dps = dps
    alpha = mp.mpf(alpha_str)
    alpha_f = float(alpha)
    n_max = int(math.ceil(cutoff / (math.pi * alpha_f))) + 2
    r_max = int(math.isqrt(n_max)) + 1

    cos_tab = [mp.cos(2 * mp.pi * j / 5) for j in range(5)]
    counts = defaultdict(lambda: [0] * 5)
    for x in range(-r_max, r_max + 1):
        for y in range(-r_max, r_max + 1):
            for z in range(-r_max, r_max + 1):
                n = x * x + y * y + z * z
                if 0 < n <= n_max:
                    counts[n][(x + y + 2 * z) % 5] += 1

    direct = []
    for n in sorted(counts.keys()):
        arr = counts[n]
        cn = sum(arr[j] * cos_tab[j] for j in range(5))
        if abs(cn) > mp.mpf("1e-35"):
            direct.append((n, mp. nstr(cn, dps + 4)))

    N_max = int(math.ceil(25.0 * alpha_f * cutoff / math.pi)) + 25
    m_lim = int(math.ceil((math.sqrt(N_max) + 3.0) / 5.0)) + 1
    dual_counts = defaultdict(int)
    for m1 in range(-m_lim, m_lim + 1):
        a1 = (5 * m1 + 1) ** 2
        if a1 > N_max:
            continue
        for m2 in range(-m_lim, m_lim + 1):
            a2 = a1 + (5 * m2 + 1) ** 2
            if a2 > N_max:
                continue
            for m3 in range(-m_lim, m_lim + 1):
                N = a2 + (5 * m3 + 2) ** 2
                if N <= N_max:
                    dual_counts[N] += 1

    dual = sorted(dual_counts.items())
    return (alpha_str, direct, dual, dps)


class Pent2Evaluator:
    def __init__(self, spec):
        alpha_str, direct_raw, dual_raw, dps = spec
        self.dps = dps
        mp.mp.dps = dps
        self.alpha = mp.mpf(alpha_str)
        self.pi = mp.pi
        self.direct = [(n, mp.mpf(cn_s), self.pi * n, self.pi * n * self.alpha) for n, cn_s in direct_raw]
        self.dual = [
            (N, mult, self.pi * mp.mpf(N) / 25, self.pi * mp.mpf(N) / (25 * self.alpha))
            for N, mult in dual_raw
        ]

    def __call__(self, s: mp.mpc) -> mp.mpc:
        mp.mp.dps = self.dps
        s = mp.mpc(s)
        s1 = mp.mpc(0)
        for _, cn, pn, pna in self.direct:
            s1 += cn * mp.power(pn, -s) * mp.gammainc(s, pna)
        pole = -mp.power(self.alpha, s) / s
        w = mp.mpf("1.5") - s
        s2 = mp.mpc(0)
        for _, mult, pq, pqa in self.dual:
            s2 += mult * mp.power(pq, -w) * mp.gammainc(w, pqa)
        return (mp.power(self.pi, s) / mp.gamma(s)) * (s1 + pole + s2)


def adaptive_segment_darg(fn, z_start: mp.mpc, z_end: mp.mpc, h_init: float = 0.14, max_depth: int = 16):
    """Compute exact argument change Im log(fn(z_end)/fn(z_start)) along segment [z_start, z_end]."""
    length = float(abs(z_end - z_start))
    n_steps = max(4, int(math.ceil(length / h_init)))
    pts = [z_start + (z_end - z_start) * mp.mpf(k) / n_steps for k in range(n_steps + 1)]
    vals = [fn(p) for p in pts]
    eval_count = len(pts)
    min_mod = min(float(abs(v)) for v in vals)
    max_step_arg = 0.0
    max_rel_chord = 0.0

    def sub(za, va, zb, vb, depth):
        nonlocal eval_count, min_mod, max_step_arg, max_rel_chord
        m_min = min(float(abs(va)), float(abs(vb)))
        if m_min == 0.0:
            raise RuntimeError(f"Zero hit on contour at {za} or {zb}")
        chord = float(abs(vb - va))
        rel = chord / m_min
        darg = mp.arg(vb / va)
        adarg = float(abs(darg))
        if (adarg <= 0.20 and rel <= 0.30) or depth >= max_depth:
            if adarg > 0.8 or rel >= 0.95:
                raise RuntimeError(f"Max depth reached without safe chord: depth={depth}, adarg={adarg}, rel={rel}")
            if adarg > max_step_arg:
                max_step_arg = adarg
            if rel > max_rel_chord:
                max_rel_chord = rel
            return darg
        zm = (za + zb) / 2
        vm = fn(zm)
        eval_count += 1
        fm = float(abs(vm))
        if fm < min_mod:
            min_mod = fm
        return sub(za, va, zm, vm, depth + 1) + sub(zm, vm, zb, vb, depth + 1)

    total_darg = mp.mpf(0)
    for k in range(n_steps):
        total_darg += sub(pts[k], vals[k], pts[k + 1], vals[k + 1], 0)
    return total_darg, eval_count, min_mod, max_step_arg, max_rel_chord


def _edge_worker(task):
    edge_id, spec, z0_s, z1_s = task
    mp.mp.dps = spec[3]
    ev = Pent2Evaluator(spec)
    z0 = mp.mpc(z0_s[0], z0_s[1])
    z1 = mp.mpc(z1_s[0], z1_s[1])
    darg, nevals, min_mod, max_darg, max_rel = adaptive_segment_darg(ev, z0, z1)
    return (edge_id, mp.nstr(darg, 24), nevals, min_mod, max_darg, max_rel)


def main():
    t_wall0 = time.time()
    utc_start = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"=== V2 BLIND INDEPENDENT REIMPLEMENTATION (P-C): F39 pent2 ===")
    print(f"START_UTC: {utc_start}")
    print(f"Library: mpmath {mp.__version__}, working precision: {DPS} dps (~{int(DPS*3.322)} bits)")

    spec_main = build_ewald_shells("0.55", cutoff=64.0, dps=DPS)
    spec_alt = build_ewald_shells("1.35", cutoff=76.0, dps=34)
    print(f"Ewald shells (alpha=0.55, cutoff=64): direct={len(spec_main[1])}, dual={len(spec_main[2])}")
    print(f"Ewald shells (alpha=1.35, cutoff=76): direct={len(spec_alt[1])}, dual={len(spec_alt[2])}")

    ev_main = Pent2Evaluator(spec_main)
    ev_alt = Pent2Evaluator(spec_alt)

    # 1. Internal Ewald alpha-invariance check + C1 control
    test_pts = [
        ("2.5", "0.0"),
        ("1.55", "0.0"),
        ("2.92", "15.0"),
        ("1.9", "14.0"),
        ("2.0", "9.0"),
        ("1.6", "25.0"),
        ("2.3609096841", "3.8895047199"),
    ]
    max_ewald_diff = 0.0
    c1_val = None
    print("\n--- 1. Internal Ewald alpha-invariance check (alpha=0.55 vs alpha=1.35) ---")
    for sr, si in test_pts:
        mp.mp.dps = DPS
        v1 = ev_main(mp.mpc(sr, si))
        mp.mp.dps = 34
        v2 = ev_alt(mp.mpc(sr, si))
        mp.mp.dps = DPS
        diff = float(abs(v1 - v2))
        max_ewald_diff = max(max_ewald_diff, diff)
        if sr == "2.3609096841":
            c1_val = float(abs(v1))
        print(f"  s = {sr} + {si}i : |Z_0.55 - Z_1.35| = {diff:.3e}, |Z| = {float(abs(v1)):.6e}")
    print(f"MAX_EWALD_ALPHA_DIFF = {max_ewald_diff:.3e}")
    print(f"CONTROL_C1 |Z(2.3609096841 + 3.8895047199i)| = {c1_val:.6e} (< 1e-8: {c1_val < 1e-8})")

    # 2. Build the 22 directed grid segments
    t_edges = [m * T2 for m in EDGE_MULT]
    tasks = []
    # Horizontal segments H_j: (SIGMA_MIN, t_j) -> (SIGMA_MAX, t_j), j = 0..7
    for j in range(8):
        tasks.append((f"H_{j}", spec_main, (mp.nstr(SIGMA_MIN, 25), mp.nstr(t_edges[j], 25)), (mp.nstr(SIGMA_MAX, 25), mp.nstr(t_edges[j], 25))))
    # Right vertical segments R_m: (SIGMA_MAX, t_m) -> (SIGMA_MAX, t_{m+1}), m = 0..6
    for m in range(7):
        tasks.append((f"R_{m}", spec_main, (mp.nstr(SIGMA_MAX, 25), mp.nstr(t_edges[m], 25)), (mp.nstr(SIGMA_MAX, 25), mp.nstr(t_edges[m + 1], 25))))
    # Left vertical segments L_m: (SIGMA_MIN, t_m) -> (SIGMA_MIN, t_{m+1}), m = 0..6
    for m in range(7):
        tasks.append((f"L_{m}", spec_main, (mp.nstr(SIGMA_MIN, 25), mp.nstr(t_edges[m], 25)), (mp.nstr(SIGMA_MIN, 25), mp.nstr(t_edges[m + 1], 25))))

    print("\n--- 2. Adaptive argument principle across 22 contour edges (2 workers) ---")
    t_ap0 = time.time()
    edge_results = {}
    total_evals = 0
    global_min_mod = float("inf")
    with ProcessPoolExecutor(max_workers=2) as pool:
        for edge_id, darg_s, nevals, min_mod, max_darg, max_rel in pool.map(_edge_worker, tasks):
            edge_results[edge_id] = mp.mpf(darg_s)
            total_evals += nevals
            global_min_mod = min(global_min_mod, min_mod)
            print(f"  Edge {edge_id:4s}: darg/(2pi) = {float(mp.mpf(darg_s)/(2*mp.pi)):+.8f}, evals={nevals:3d}, min|Z|={min_mod:.4e}, max_step_arg={max_darg:.3f}, max_rel_chord={max_rel:.3f}")

    print(f"Contour integration finished in {time.time() - t_ap0:.2f}s (total Z evaluations = {total_evals}, global min |Z| on grid = {global_min_mod:.4e})")

    print("\n--- 3. Zero counts per band (counterclockwise winding = (H_m + R_m - H_{m+1} - L_m)/(2*pi)) ---")
    band_windings = {}
    sum_windings = mp.mpf(0)
    all_match = True
    for m, name in enumerate(RECT_NAMES):
        ccw_darg = edge_results[f"H_{m}"] + edge_results[f"R_{m}"] - edge_results[f"H_{m + 1}"] - edge_results[f"L_{m}"]
        w = ccw_darg / (2 * mp.pi)
        w_int = int(round(float(w)))
        err = abs(float(w) - w_int)
        sum_windings += w
        pred = PREDICTED[name]
        ok = (w_int == pred) and (err < 1e-9)
        all_match = all_match and ok
        band_windings[name] = {"winding": float(w), "count": w_int, "int_residual": err, "predicted": pred, "match": ok}
        print(f"  {name} ([{float(EDGE_MULT[m]):.1f}, {float(EDGE_MULT[m+1]):.1f}] T2 = [{float(t_edges[m]):.4f}, {float(t_edges[m+1]):.4f}]): winding = {mp.nstr(w, 16)} -> count = {w_int} (predicted {pred}, |w-int|={err:.2e})")

    outer_darg = (
        edge_results["H_0"]
        + sum(edge_results[f"R_{m}"] for m in range(7))
        - edge_results["H_7"]
        - sum(edge_results[f"L_{m}"] for m in range(7))
    )
    outer_w = outer_darg / (2 * mp.pi)
    print(f"  SUM of 7 windings   = {mp.nstr(sum_windings, 18)}")
    print(f"  OUTER rect winding  = {mp.nstr(outer_w, 18)} (|sum - outer| = {float(abs(sum_windings - outer_w)):.2e})")

    # 4. Polish all roots inside non-empty bands + 32-point Rouche disk check
    print("\n--- 4. Independent root location & Rouche simplicity check (r = 1e-3) ---")
    seeds_by_band = {
        "B0": [("2.36", "3.89")],
        "B1": [("1.95", "13.24"), ("2.20", "13.24"), ("1.95", "14.97"), ("2.30", "14.97")],
        "B2": [("1.95", "21.26"), ("2.30", "21.26"), ("1.80", "23.91"), ("2.20", "23.91")],
    }
    found_roots = []
    mp.mp.dps = DPS
    for m, name in enumerate(RECT_NAMES):
        if band_windings[name]["count"] == 0:
            continue
        t_lo, t_hi = t_edges[m], t_edges[m + 1]
        band_roots = []
        # Grid of seeds in the band if needed
        cand_seeds = [mp.mpc(sr, si) for sr, si in seeds_by_band.get(name, [])]
        for k_s in range(3):
            for k_t in range(6):
                cand_seeds.append(
                    mp.mpc(
                        SIGMA_MIN + (SIGMA_MAX - SIGMA_MIN) * (k_s + 1) / 4,
                        t_lo + (t_hi - t_lo) * (k_t + 0.5) / 6,
                    )
                )
        for seed in cand_seeds:
            if len(band_roots) >= band_windings[name]["count"]:
                break
            try:
                rt = mp.findroot(ev_main, (seed, seed + mp.mpc("0.01", "0.01")), solver="secant", tol=mp.mpf("1e-22"), maxsteps=40)
            except Exception:
                continue
            if not (SIGMA_MIN < rt.real < SIGMA_MAX and t_lo < rt.imag < t_hi):
                continue
            if float(abs(ev_main(rt))) > 1e-18:
                continue
            if any(float(abs(rt - prev)) < 1e-5 for prev in band_roots):
                continue
            band_roots.append(rt)

        band_roots.sort(key=lambda z: float(z.imag))
        for rt in band_roots:
            # Numerical derivative via 8-point Cauchy integral on |s - rt| = 1e-4
            r_d = mp.mpf("1e-4")
            n_c = 16
            zp = mp.mpc(0)
            for j in range(n_c):
                ang = 2 * mp.pi * j / n_c
                w_pt = rt + r_d * mp.expj(ang)
                zp += ev_main(w_pt) * mp.expj(-ang) / r_d
            zp /= n_c
            # Rouche check on |s - rt| = 1e-3 (32 points)
            r_rouche = mp.mpf("1e-3")
            n_r = 32
            max_rem = 0.0
            lin_mod = float(abs(zp) * r_rouche)
            for j in range(n_r):
                ang = 2 * mp.pi * j / n_r
                ds = r_rouche * mp.expj(ang)
                rem = float(abs(ev_main(rt + ds) - zp * ds))
                max_rem = max(max_rem, rem)
            rouche_ratio = max_rem / lin_mod
            info = {
                "band": name,
                "sigma": mp.nstr(rt.real, 20),
                "t": mp.nstr(rt.imag, 20),
                "t_over_T2": round(float(rt.imag / T2), 6),
                "abs_Z": float(abs(ev_main(rt))),
                "abs_Zprime": float(abs(zp)),
                "rouche_ratio_at_1e-3": rouche_ratio,
                "rouche_simple_root_holds": rouche_ratio < 1.0,
            }
            found_roots.append(info)
            print(
                f"  [{name}] z* = {info['sigma']} + {info['t']}i (t/T2={info['t_over_T2']:.6f}), "
                f"|Z(z*)|={info['abs_Z']:.2e}, |Z'(z*)|={info['abs_Zprime']:.4f}, "
                f"Rouche ratio(r=1e-3)={rouche_ratio:.4e} (<1: {info['rouche_simple_root_holds']})"
            )

    # 5. Controls: C2 planted zero in G1 at s0 = 2 + 9i, and negative constant-shift control on B0
    print("\n--- 5. Positive (planted zero in G1) & negative (dominant shift on B0) controls ---")
    s0 = mp.mpc("2.0", "9.0")
    z_s0 = ev_main(s0)
    base = mp.mpf("1.3")

    def fn_planted(s):
        return ev_main(s) - z_s0 * mp.power(base, s0 - s)

    # G1 is m = 2: t in [t_2, t_3]
    g1_pts = [
        mp.mpc(SIGMA_MIN, t_edges[2]),
        mp.mpc(SIGMA_MAX, t_edges[2]),
        mp.mpc(SIGMA_MAX, t_edges[3]),
        mp.mpc(SIGMA_MIN, t_edges[3]),
    ]
    darg_planted = mp.mpf(0)
    for k in range(4):
        da, _, _, _, _ = adaptive_segment_darg(fn_planted, g1_pts[k], g1_pts[(k + 1) % 4])
        darg_planted += da
    w_planted = float(darg_planted / (2 * mp.pi))
    print(f"  CONTROL_C2_PLANTED (s0 = 2+9i in G1): winding(G1) = {w_planted:.12f} (expected 1)")

    def fn_neg(s):
        return ev_main(s) + mp.mpf("100.0")

    b0_pts = [
        mp.mpc(SIGMA_MIN, t_edges[1]),
        mp.mpc(SIGMA_MAX, t_edges[1]),
        mp.mpc(SIGMA_MAX, t_edges[2]),
        mp.mpc(SIGMA_MIN, t_edges[2]),
    ]
    darg_neg = mp.mpf(0)
    for k in range(4):
        da, _, _, _, _ = adaptive_segment_darg(fn_neg, b0_pts[k], b0_pts[(k + 1) % 4])
        darg_neg += da
    w_neg = float(darg_neg / (2 * mp.pi))
    print(f"  NEGATIVE_CONTROL (Z + 100 on B0): winding(B0) = {w_neg:.12f} (expected 0 vs unshifted 1)")

    utc_end = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    dur = time.time() - t_wall0
    print(f"\nEND_BLIND_UTC: {utc_end} (wall-clock {dur:.2f}s)")

    out = {
        "experiment": "F39_pent2_blind_independent_PC",
        "start_utc": utc_start,
        "end_blind_utc": utc_end,
        "wall_seconds": round(dur, 2),
        "mpmath_version": mp.__version__,
        "dps": DPS,
        "max_ewald_alpha_diff": max_ewald_diff,
        "control_c1_abs_Z": c1_val,
        "global_min_mod_on_grid": global_min_mod,
        "total_contour_evals": total_evals,
        "band_windings": band_windings,
        "sum_windings": float(sum_windings),
        "outer_winding": float(outer_w),
        "roots": found_roots,
        "control_c2_planted_g1_winding": w_planted,
        "negative_control_b0_winding": w_neg,
        "all_predictions_matched": all_match and len(found_roots) == 5,
    }
    with open("/home/antigravity/v2_gemini_2026-12-20/logs/PC_F39_independent_blind.json", "w") as fp:
        json.dump(out, fp, indent=2)


if __name__ == "__main__":
    main()
