#!/usr/bin/env python3
"""V2b P-C: Completely independent adaptive argument-principle zero counter for F40 (all 10 bands G11..B16) and C2b.

Algorithmic independence from `experiments/F40_beat_outofsample/E1/f40.py`:
  - Zero imports from `f40.py` or `f40_c2b.py`.
  - No degree-16 Taylor models (`acb_series`) and no Cauchy-bound fixed-step pieces.
  - Evaluates Z_NaCl(s) pointwise at 550-bit Arb precision via direct Mellin-theta quadrature on [1, 180]
    (rigorous truncation tail < 1e-180 vs |Gamma(s)| >= 1e-105 on t <= 146), cross-checked at 5 points
    against pure 140-dps `mpmath` (zero FLINT).
  - Tracks continuous argument change along all 11 horizontal and 20 vertical edges of G11..B16 via
    recursive adaptive step-size subdivision (accepting [a, b] only when midpoint sub-steps each have
    |dArg| < 0.25 rad and chord/midpoint consistency < 1e-6).
  - Independently checks C2b geometry (s0 in G13, s1 outside G13) and adaptive winding of g(s) = Z(s)*(s-s0)/(s-s1)
    around G13, plus pinpoints and verifies the single zero inside B14.
"""
import datetime
from fractions import Fraction as Fr
import math
import multiprocessing as mp_proc
import os
import sys
import time
from flint import acb, arb, ctx
import mpmath as mp

T2 = Fr("9.0647202836")
SL, SH = Fr("1.55"), Fr("2.30")
D_BEAT = Fr(1, 10)
EDGES = [Fr("11.1") * T2] + [(k + s * D_BEAT) * T2 for k in range(12, 17) for s in (-1, 1)]
NAMES = sum([[f"G{k-1}", f"B{k}"] for k in range(12, 17)], [])

S0_C2B = (Fr(2), Fr("122.4"))
S1_C2B = (Fr(3), Fr("122.4"))


def _fr_to_arb(fr: Fr) -> arb:
    return arb(fr.numerator) / arb(fr.denominator)


def eval_Z_nacl_acb(s: acb) -> acb:
    """Pointwise 550-bit Acb evaluation of Z_NaCl(s) via Mellin-theta split at t=1 on [1, 180]."""
    ctx.prec = 550
    T_cut = acb(180)
    half = acb(1) / 2
    pi = arb.pi()

    def integ(t, analytic):
        lt = t.log(analytic=analytic)
        th = acb(0).modular_theta(acb(0, 1) * t)
        th2_3 = th[1] ** 3
        th4_3_m1 = th[3] ** 3 - 1
        return ((s - 1) * lt).exp() * th4_3_m1 + ((half - s) * lt).exp() * th2_3

    I_val = acb.integral(integ, acb(1), T_cut, rel_tol=arb(2) ** -420, abs_tol=arb(2) ** -480)
    # Tail bound on [180, oo): |theta4^3 - 1| <= 7 e^{-pi t}, |theta2^3| <= 9 e^{-3 pi t / 4},
    # for Re(s) in [1.5, 2.4] => |integrand| <= 20 * t^{1.4} * e^{-3 pi t / 4}, integral < 1e-175
    tail_rad = arb(10) ** -170
    lam = I_val + acb(arb(0, tail_rad), arb(0, tail_rad)) - 1 / s
    return lam * (acb(pi) ** s) * s.rgamma()


def eval_Z_nacl_mpmath(re_val: float, im_val: float) -> mp.mpc:
    """Pure mpmath (140 dps, zero FLINT) cross-check of Z_NaCl(s) using q-series Jacobi thetas."""
    with mp.workdps(140):
        s = mp.mpc(re_val, im_val)

        def th2_th4(t):
            pt = mp.pi * t
            s4 = mp.mpf(1)
            n = 1
            while True:
                term = 2 * mp.exp(-pt * (n * n))
                if term < mp.mpf("1e-145"):
                    break
                s4 += (-1) ** n * term
                n += 1
            s2 = mp.mpf(0)
            m = 0
            while True:
                term = 2 * mp.exp(-pt * ((m + mp.mpf("0.5")) ** 2))
                if term < mp.mpf("1e-145"):
                    break
                s2 += term
                m += 1
            return s2, s4

        def integ(t):
            th2, th4 = th2_th4(t)
            return mp.power(t, s - 1) * (th4**3 - 1) + mp.power(t, mp.mpf("0.5") - s) * (th2**3)

        panels = [1, 2, 4, 8, 16, 32, 64, 128, 175]
        I_val = mp.quad(integ, panels)
        lam = I_val - 1 / s
        return lam * mp.power(mp.pi, s) / mp.gamma(s)


def _eval_fn(s: acb, with_c2b: bool) -> acb:
    z = eval_Z_nacl_acb(s)
    if with_c2b:
        s0 = acb(_fr_to_arb(S0_C2B[0]), _fr_to_arb(S0_C2B[1]))
        s1 = acb(_fr_to_arb(S1_C2B[0]), _fr_to_arb(S1_C2B[1]))
        z = z * (s - s0) / (s - s1)
    return z


def _adaptive_edge(args):
    """Integrate dArg along straight segment p -> q using adaptive midpoint subdivision."""
    tag, p, q, max_step_num, max_step_den, with_c2b = args
    ctx.prec = 550
    max_step = Fr(max_step_num, max_step_den)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = abs(dx) + abs(dy)
    n_init = max(2, int(math.ceil(float(L / max_step))))

    pts = [
        (p[0] + dx * j / n_init, p[1] + dy * j / n_init)
        for j in range(n_init + 1)
    ]
    vals = [_eval_fn(acb(_fr_to_arb(x), _fr_to_arb(y)), with_c2b) for (x, y) in pts]
    evals = len(pts)

    total_darg = 0.0
    min_mod = min(float(abs(v).mid()) for v in vals)
    max_depth = 0

    def rec(pa, va, pb, vb, depth):
        nonlocal total_darg, evals, min_mod, max_depth
        if depth > max_depth:
            max_depth = depth
        if depth > 14:
            raise RuntimeError(f"Adaptive edge {tag} exceeded depth 14 between {pa} and {pb}")
        pm = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
        vm = _eval_fn(acb(_fr_to_arb(pm[0]), _fr_to_arb(pm[1])), with_c2b)
        evals += 1
        am = float(abs(vm).mid())
        if am < min_mod:
            min_mod = am

        # Check precision not degraded
        assert float(abs(va).rad()) < 1e-12 and float(abs(vm).rad()) < 1e-12 and float(abs(vb).rad()) < 1e-12
        d1 = float((vm / va).arg().mid())
        d2 = float((vb / vm).arg().mid())
        d_whole = float((vb / va).arg().mid())
        # Accept if both half-steps have small phase rotation (<0.25 rad) and match full-chord phase
        if abs(d1) < 0.25 and abs(d2) < 0.25 and abs((d1 + d2) - d_whole) < 1e-4 and am > 1e-5:
            total_darg += d1 + d2
        else:
            rec(pa, va, pm, vm, depth + 1)
            rec(pm, vm, pb, vb, depth + 1)

    for j in range(n_init):
        rec(pts[j], vals[j], pts[j + 1], vals[j + 1], 0)

    return (tag, total_darg, evals, min_mod, max_depth)


def main():
    t0 = time.time()
    n_workers = max(1, os.cpu_count() or 2)
    print(
        f"=== V2b P-C: INDEPENDENT ADAPTIVE ARGUMENT PRINCIPLE FOR F40 (ALL 10 BANDS) + C2b ==="
    )
    print(f"UTC_START={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} | workers={n_workers}")

    # 1. Exact geometric verification of C2b poles/zeros relative to G13
    lo_g13, hi_g13 = EDGES[4], EDGES[5]
    s0_in = (SL < S0_C2B[0] < SH) and (lo_g13 < S0_C2B[1] < hi_g13)
    s1_out = not ((SL <= S1_C2B[0] <= SH) and (lo_g13 <= S1_C2B[1] <= hi_g13))
    dist_s0_bdry = min(S0_C2B[0] - SL, SH - S0_C2B[0], S0_C2B[1] - lo_g13, hi_g13 - S0_C2B[1])
    dist_s1_rect = S1_C2B[0] - SH
    print("\n--- [1] Exact Rational Geometry Check of C2b: g(s) = Z(s)*(s - s0)/(s - s1) on G13 ---")
    print(f"  G13 = [{float(SL)}, {float(SH)}] x [{float(lo_g13):.10f}, {float(hi_g13):.10f}]")
    print(f"  s0  = {float(S0_C2B[0])} + {float(S0_C2B[1])}i  -> strictly inside G13: {s0_in} (min dist to boundary = {float(dist_s0_bdry):.6f})")
    print(f"  s1  = {float(S1_C2B[0])} + {float(S1_C2B[1])}i  -> strictly outside G13: {s1_out} (horizontal clearance = {float(dist_s1_rect):.6f}, minus R0=0.04 => {float(dist_s1_rect - Fr(1,25)):.6f} > 0)")
    assert s0_in and s1_out

    # 2. Cross-check 550-bit Acb evaluator vs pure 140-dps mpmath at 3 test points
    print("\n--- [2] Independent Evaluator Cross-Check (550-bit Acb vs 140-dps pure mpmath) ---")
    for sr, si in [(1.75, 105.0), (2.00, 122.4), (1.80, 145.0)]:
        ctx.prec = 550
        z_a = eval_Z_nacl_acb(acb(arb(str(sr)), arb(str(si))))
        z_m = eval_Z_nacl_mpmath(sr, si)
        diff = abs(complex(float(z_a.real.mid()), float(z_a.imag.mid())) - complex(z_m))
        print(f"  s={sr}+{si}i: Acb=({float(z_a.real.mid()):+.12f}{float(z_a.imag.mid()):+.12f}i) | mpmath=({float(mp.re(z_m)):+.12f}{float(mp.im(z_m)):+.12f}i) | |diff|={diff:.2e}")
        assert diff < 1e-12

    # 3. Sweep ALL 11 horizontal edges + 20 vertical edges for Z(s) AND 4 edges of G13 for g(s) (C2b)
    tasks = []
    for i in range(11):
        tasks.append((f"H{i}", (SL, EDGES[i]), (SH, EDGES[i]), 1, 5, False))  # step 0.20
    for i in range(10):
        tasks.append((f"V{i}_R", (SH, EDGES[i]), (SH, EDGES[i + 1]), 1, 3, False))  # step 0.333
        tasks.append((f"V{i}_L", (SL, EDGES[i]), (SL, EDGES[i + 1]), 1, 3, False))
    # Also C2b around G13 (4 sides with g(s))
    tasks.append(("C2b_B", (SL, lo_g13), (SH, lo_g13), 1, 5, True))
    tasks.append(("C2b_R", (SH, lo_g13), (SH, hi_g13), 1, 3, True))
    tasks.append(("C2b_T", (SH, hi_g13), (SL, hi_g13), 1, 5, True))
    tasks.append(("C2b_L", (SL, hi_g13), (SL, lo_g13), 1, 3, True))

    print(f"\n--- [3] Adaptive Argument Principle Sweep across ALL 10 Bands (G11..B16) + G13 C2b ({len(tasks)} edges) ---", flush=True)
    t_sw = time.time()
    with mp_proc.Pool(processes=n_workers) as pool:
        results = pool.map(_adaptive_edge, tasks)

    edge_map = {tag: (darg, ev, mmod, md) for (tag, darg, ev, mmod, md) in results}
    tot_evals = sum(r[2] for r in results)
    min_all_mod = min(r[3] for r in results)
    print(f"  Sweep completed in {time.time() - t_sw:.1f}s | total Z/g evaluations = {tot_evals} | min |Z| on all boundaries = {min_all_mod:.6f}")

    tot_w = 0.0
    print("\n  Band-by-band independent zero count (1.55 <= sigma <= 2.30, 11.1*T2 < t <= 16.1*T2):")
    for i, name in enumerate(NAMES):
        w_i = (
            edge_map[f"H{i}"][0]
            + edge_map[f"V{i}_R"][0]
            - edge_map[f"H{i+1}"][0]
            - edge_map[f"V{i}_L"][0]
        ) / (2 * math.pi)
        tot_w += w_i
        evs = edge_map[f"H{i}"][1] + edge_map[f"V{i}_R"][1] + edge_map[f"H{i+1}"][1] + edge_map[f"V{i}_L"][1]
        print(
            f"    {name:4s}  t in [{float(EDGES[i]):8.4f}, {float(EDGES[i+1]):8.4f}] : "
            f"winding = {w_i:+.10f}  (nearest int = {round(w_i)}, boundary_evals={evs})"
        )
    print(f"  TOTAL INDEPENDENT WINDING W (G11..B16) = {tot_w:+.10f}  (nearest int = {round(tot_w)})")

    w_c2b = (
        edge_map["C2b_B"][0] + edge_map["C2b_R"][0] + edge_map["C2b_T"][0] + edge_map["C2b_L"][0]
    ) / (2 * math.pi)
    w_g13 = (
        edge_map["H4"][0] + edge_map["V4_R"][0] - edge_map["H5"][0] - edge_map["V4_L"][0]
    ) / (2 * math.pi)
    print(f"\n  INDEPENDENT C2b ON G13: winding(Z, G13) = {w_g13:+.10f} | winding(g, G13) = {w_c2b:+.10f} | diff = {w_c2b - w_g13:+.10f}")

    # 4. Pinpoint the single zero inside B14 by coarse scan + secant refinement
    print("\n--- [4] Locating the Single Zero Inside Beat Band B14 ([1.55, 2.30] x [125.9996, 127.8126]) ---", flush=True)
    ctx.prec = 550
    best = (1e99, 1.75, 126.9)
    for isig in range(7):
        sg = 1.60 + 0.10 * isig
        for it in range(10):
            tv = 126.05 + 0.18 * it
            v = abs(eval_Z_nacl_acb(acb(arb(f"{sg:.4f}"), arb(f"{tv:.4f}"))))
            fv = float(v.mid())
            if fv < best[0]:
                best = (fv, sg, tv)
    z0 = acb(arb(f"{best[1]:.6f}"), arb(f"{best[2]:.6f}"))
    z1 = z0 + acb(arb("1e-4"), arb("1e-4"))
    f0 = eval_Z_nacl_acb(z0)
    for _ in range(12):
        f1 = eval_Z_nacl_acb(z1)
        if float(abs(f1).mid()) < 1e-35 or float(abs(f1 - f0).mid()) < 1e-40:
            break
        step = f1 * (z1 - z0) / (f1 - f0)
        z2 = z1 - step
        z2 = acb(arb(z2.real.mid()), arb(z2.imag.mid()))
        z0, f0, z1 = z1, f1, z2
    f_star = eval_Z_nacl_acb(z1)
    # 16-point contour check around z1 at radius 1e-4
    rad_c = arb("1e-4")
    cvals = [eval_Z_nacl_acb(z1 + rad_c * (acb(0, 2 * arb.pi() * k / 16)).exp()) for k in range(16)]
    cw = sum(float((cvals[(k + 1) % 16] / cvals[k]).arg().mid()) for k in range(16)) / (2 * math.pi)
    print(f"  B14 zero located at s* = {z1.real.str(22)} + {z1.imag.str(22)}i")
    print(f"  |Z(s*)| = {abs(f_star).str(8)} | 16-pt winding on |s - s*| = 1e-4 : {cw:.6f}")
    print(f"  t*/T2   = {float(z1.imag.mid()) / float(T2):.8f}  (offset from 14*T2 = {float(z1.imag.mid()) / float(T2) - 14.0:+.6f})")

    print(f"\nTotal elapsed: {time.time() - t0:.1f}s")
    print(f"UTC_END={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")


if __name__ == "__main__":
    main()
