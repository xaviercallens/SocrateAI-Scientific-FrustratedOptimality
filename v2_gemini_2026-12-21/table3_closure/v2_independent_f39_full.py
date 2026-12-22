#!/usr/bin/env python3
"""Independent V2 Rigorous Ball-Arithmetic Certification of F39 pent2 (FULL 7/7 rectangles: G0, B0, G1, B1, G2, B2, G3).

Verifier: Antigravity / Gemini (2026-12-21). Zero producer code imported or reused.
Strict blind order: written and executed BEFORE reading F39/RESULT.md or census_results.json.

Algorithmic independence from `experiments/F39_pent2_halfbeat/E1/f39.py`:
  1. Zero degree-16 Taylor derivative integrals (`lam_coeffs`, `acb_series`).
  2. Uses Chebyshev-Lobatto polynomial interpolation (degree D = 8) + Cauchy-Hermite contour
     remainder bound + exact half-plane Arb winding increment (zero truncation error leaking into winding).
  3. Evaluates Theta_pent2(t) via `acb.modular_theta(tau)[2]` (exact Jacobi theta_3 at z = 1/5, 2/5 —
     DIFFERENT code path from `f39.py`'s finite real cosine sum!), with explicit proved tail bound on [180, oo):
       |int_T^oo| <= 1.4 * exp(-6*pi*T/25) + 7 * T^2 * exp(-pi*T) < 2e-59 (at T = 180, prec = 240 bits),
     cross-checked against pure 80-dps mpmath (zero FLINT) at 3 points.
  4. Certifies ALL 7/7 rectangles (G0, B0, G1, B1, G2, B2, G3) AND a planted zero control
     g(s) = Z(s) * (s - s0) / (s - s1) on G1 (s0 = 2 + 9i inside G1, s1 = 4.5 + 9i strictly outside G1).
"""
import datetime
from fractions import Fraction as Fr
import json
import math
import multiprocessing as mp_proc
import os
import time
from flint import arb, acb, ctx
import mpmath as mp

PREC = 240
T_CUT = 180
DEG = 8

T2 = Fr("9.0647202836")
SL, SH = Fr("1.55"), Fr("2.92")
EDGES = [Fr(x) * T2 for x in ("-0.1", "0.3", "0.7", "1.3", "1.7", "2.3", "2.7", "3.3")]
NAMES = ["G0", "B0", "G1", "B1", "G2", "B2", "G3"]
assert len(EDGES) == 8 and len(NAMES) == 7

# Planted zero control on G1 = [1.55, 2.92] x [0.7*T2, 1.3*T2] = [6.3453, 11.7841]
G1_IDX = NAMES.index("G1")
S0_PLANT = (Fr(2), Fr(9))          # strictly inside G1 (same s0 as PREREG)
S1_PLANT = (Fr(9, 2), Fr(9))       # 4.5 + 9i, strictly outside G1 (clearance 1.58 from sigma=2.92)

T_COEF = [
    [1],
    [0, 1],
    [-1, 0, 2],
    [0, -3, 0, 4],
    [1, 0, -8, 0, 8],
    [0, 5, 0, -20, 0, 16],
    [-1, 0, 18, 0, -48, 0, 32],
    [0, -7, 0, 56, 0, -112, 0, 64],
    [1, 0, -32, 0, 160, 0, -256, 0, 128],
]


def fr_to_arb(f: Fr) -> arb:
    return arb(f.numerator) / arb(f.denominator)


def sym_acb(r: arb) -> acb:
    u = r.upper()
    return acb(arb(0, u), arb(0, u))


def eval_z3_real(sig_str: str) -> arb:
    """Rigorous Arb upper bound on zeta_{Z^3}(sigma) for real sigma > 3/2."""
    ctx.prec = PREC
    pi = arb.pi()
    c = acb(arb(sig_str))

    def f(t, an):
        lt = t.log(analytic=an)
        q = acb(0).modular_theta(acb(0, 1) * t)
        a = q[2] ** 3 - 1
        return (((c - 1) * lt).exp() + ((acb(1) / 2 - c) * lt).exp()) * a

    I = acb.integral(f, acb(1), acb(70), rel_tol=arb(2) ** -160, abs_tol=arb(2) ** -180)
    tail = 64 * (-arb("0.7") * pi * 70).exp()
    lam = -1 / c - 1 / (acb(3) / 2 - c) + I + sym_acb(tail)
    z = (lam * (acb(pi) ** c) * c.rgamma()).real
    return arb(z.upper())


# Precomputed constants for pent2 Phi_p2 series (initialized per worker)
_PI = None
_C1 = None
_C2 = None
_C1_SQ = None
_C2_SQ = None
_PHI_EB = None
_TAIL_P2 = None
_M_TABLE = None
_NODES = None
_COS_MAT = None
_SUB_INT = None


def _init_pent2_consts():
    global _PI, _C1, _C2, _C1_SQ, _C2_SQ, _PHI_EB, _TAIL_P2
    ctx.prec = PREC
    _PI = arb.pi()
    _C1 = acb(1) / 5
    _C2 = acb(2) / 5
    _C1_SQ = [_PI * (arb(5 * m + 1) / 5) ** 2 for m in range(-6, 7)]
    _C2_SQ = [_PI * (arb(5 * m + 2) / 5) ** 2 for m in range(-6, 7)]
    # Tail of sum_{|m|>=7} exp(-pi*u*(m+a/5)^2) for u >= 1 is <= 2.1 * exp(-43.56 * pi) < 1e-59
    _PHI_EB = sym_acb(arb("1e-58"))
    # Outer tail on [T_CUT, oo) for Re(s) in [1.55, 2.95]:
    # |Theta - 1| <= 7 e^{-pi t} (t^{Re(s)-1} <= t^2), Phi <= 1.01 e^{-6 pi u / 25} (u^{1/2-Re(s)} <= 1)
    _TAIL_P2 = sym_acb(arb("1.4") * (-arb(6) * _PI * T_CUT / 25).exp() + 7 * (arb(T_CUT) ** 2) * (-_PI * T_CUT).exp())


def eval_Z_pent2(s: acb) -> acb:
    """Rigorous 240-bit Arb evaluation of Z_pent2(s) using modular_theta for Theta and exact-tail sum for Phi."""
    ctx.prec = PREC
    if _PI is None:
        _init_pent2_consts()

    def f(t, an):
        lt = t.log(analytic=an)
        tau = acb(0, 1) * t
        Th = (_C1.modular_theta(tau)[2] ** 2) * _C2.modular_theta(tau)[2]
        s1 = acb(0)
        for c in _C1_SQ:
            s1 += (-t * c).exp()
        s2 = acb(0)
        for c in _C2_SQ:
            s2 += (-t * c).exp()
        Ph = ((s1 + _PHI_EB) ** 2) * (s2 + _PHI_EB)
        return ((s - 1) * lt).exp() * (Th - 1) + ((acb(1) / 2 - s) * lt).exp() * Ph

    I = acb.integral(f, acb(1), acb(T_CUT), rel_tol=arb(2) ** -160, abs_tol=arb(2) ** -185)
    lam = -1 / s + I + _TAIL_P2
    return lam * (acb(_PI) ** s) * s.rgamma()


def eval_fn(s: acb, planted: bool) -> acb:
    z = eval_Z_pent2(s)
    if planted:
        s0 = acb(fr_to_arb(S0_PLANT[0]), fr_to_arb(S0_PLANT[1]))
        s1 = acb(fr_to_arb(S1_PLANT[0]), fr_to_arb(S1_PLANT[1]))
        z = z * (s - s0) / (s - s1)
    return z


def eval_Z_pent2_mpmath(re_val: float, im_val: float) -> mp.mpc:
    """Pure 80-dps mpmath cross-check (zero FLINT) of Z_pent2(s)."""
    with mp.workdps(80):
        s = mp.mpc(re_val, im_val)

        def integ(t):
            pt = mp.pi * t
            th1 = mp.mpf(1) + 2 * mp.fsum(mp.cos(2 * mp.pi * n / 5) * mp.exp(-pt * n * n) for n in range(1, 9))
            th2 = mp.mpf(1) + 2 * mp.fsum(mp.cos(4 * mp.pi * n / 5) * mp.exp(-pt * n * n) for n in range(1, 9))
            Th = th1 * th1 * th2
            s1 = mp.fsum(mp.exp(-pt * (m + mp.mpf(1) / 5) ** 2) for m in range(-8, 9))
            s2 = mp.fsum(mp.exp(-pt * (m + mp.mpf(2) / 5) ** 2) for m in range(-8, 9))
            Ph = s1 * s1 * s2
            return mp.power(t, s - 1) * (Th - 1) + mp.power(t, mp.mpf("0.5") - s) * Ph

        I_val = mp.quad(integ, [1, 2, 5, 12, 30, 70, 150])
        return (I_val - 1 / s) * mp.power(mp.pi, s) / mp.gamma(s)


def _init_worker(m_table_strs):
    global _M_TABLE, _NODES, _COS_MAT, _SUB_INT
    _init_pent2_consts()
    _M_TABLE = [(arb(s_lo), arb(m_hi)) for s_lo, m_hi in m_table_strs]
    _NODES = [-(_PI * k / DEG).cos() for k in range(DEG + 1)]
    _COS_MAT = []
    for n in range(DEG + 1):
        gn = 2 if n in (0, DEG) else 1
        row = []
        for k in range(DEG + 1):
            gk = 2 if k in (0, DEG) else 1
            tn_xk = ((-1) ** n) * (_PI * n * k / DEG).cos()
            row.append(acb(arb(2) * tn_xk / (DEG * gn * gk)))
        _COS_MAT.append(row)
    _SUB_INT = [(arb(2 * j + 1 - 16) / 16, arb(1) / 16) for j in range(16)]


def _poly_shift_eval(mono, xc: arb, rad: arb) -> acb:
    b = list(mono)
    xc_c = acb(xc)
    for k in range(DEG):
        for i in range(DEG - 1, k - 1, -1):
            b[i] = b[i] + b[i + 1] * xc_c
    dt = acb(arb(0, rad))
    res = b[DEG]
    for k in range(DEG - 1, -1, -1):
        res = res * dt + b[k]
    return res


def _best_cauchy_rem(m_pt, h_arb: arb, planted: bool):
    sm = fr_to_arb(m_pt[0])
    tm = fr_to_arb(m_pt[1])
    best = None
    dist_s1 = None
    dist_s0 = None
    if planted:
        s0 = acb(fr_to_arb(S0_PLANT[0]), fr_to_arb(S0_PLANT[1]))
        s1 = acb(fr_to_arb(S1_PLANT[0]), fr_to_arb(S1_PLANT[1]))
        m_c = acb(sm, tm)
        dist_s0 = abs(m_c - s0)
        dist_s1 = abs(m_c - s1)

    for s_lo, m_hi in _M_TABLE:
        R = sm - s_lo
        if planted:
            r_lim = arb(dist_s1.lower()) / 2
            if R.lower() > r_lim:
                R = r_lim
        if not (R > arb("2.2") * h_arb):
            continue
        R_pt = arb(R.lower())
        if not (R_pt > arb("2.1") * h_arb):
            continue
        m_eff = m_hi
        if planted:
            if not (dist_s1 > R_pt):
                continue
            m_eff = m_hi * (dist_s0 + R_pt) / (dist_s1 - R_pt)
        denom = R_pt - h_arb
        for xk in _NODES:
            denom *= R_pt - h_arb * abs(xk)
        if not (denom > 0):
            continue
        eps = m_eff * R_pt * (h_arb ** (DEG + 1)) / (arb(2 ** (DEG - 1)) * denom)
        eps_u = arb(eps.upper())
        if best is None or eps_u < best:
            best = eps_u
    return best


def _cert_subseg(p, q, gp, gq, planted: bool, depth: int):
    if depth > 14:
        raise RuntimeError(f"Exceeded max depth 14 on {p} -> {q}")
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = abs(dx) + abs(dy)
    h_fr = L / 2
    h_arb = fr_to_arb(h_fr)
    m_pt = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    u = acb(1 if dx > 0 else -1) if dx != 0 else acb(0, 1 if dy > 0 else -1)

    eps_ch = _best_cauchy_rem(m_pt, h_arb, planted)
    m_c = acb(fr_to_arb(m_pt[0]), fr_to_arb(m_pt[1]))
    gm = eval_fn(m_c, planted)
    evals = 1
    min_mod = float(abs(gm).lower())

    if eps_ch is not None and (eps_ch < arb("0.35") * abs(gm)):
        g_vals = [None] * (DEG + 1)
        g_vals[0] = gp
        g_vals[DEG // 2] = gm
        g_vals[DEG] = gq
        for k in range(1, DEG):
            if k == DEG // 2:
                continue
            sk = m_c + acb(h_arb * _NODES[k]) * u
            g_vals[k] = eval_fn(sk, planted)
            evals += 1
            mk = float(abs(g_vals[k]).lower())
            if mk < min_mod:
                min_mod = mk

        cheb = [sum(_COS_MAT[n][k] * g_vals[k] for k in range(DEG + 1)) for n in range(DEG + 1)]
        mono = [acb(0)] * (DEG + 1)
        for n in range(DEG + 1):
            cn = cheb[n]
            for k, coef in enumerate(T_COEF[n]):
                if coef:
                    mono[k] = mono[k] + cn * coef

        rem_box = sym_acb(eps_ch)
        ok = bool((gp / gm).real > 0 and (gq / gm).real > 0)
        if ok:
            for xc, rad in _SUB_INT:
                enc = _poly_shift_eval(mono, xc, rad) + rem_box
                if not ((enc / gm).real > 0):
                    ok = False
                    break
        if ok:
            darg = (gm / gp).arg() + (gq / gm).arg()
            return darg, 1, evals, depth, min_mod

    d1, p1, e1, md1, mm1 = _cert_subseg(p, m_pt, gp, gm, planted, depth + 1)
    d2, p2, e2, md2, mm2 = _cert_subseg(m_pt, q, gm, gq, planted, depth + 1)
    return d1 + d2, p1 + p2, evals + e1 + e2, max(md1, md2), min(min_mod, mm1, mm2)


def _cert_edge_worker(args):
    tag, p, q, init_step_fr, planted = args
    ctx.prec = PREC
    t0 = time.time()
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = abs(dx) + abs(dy)
    n_parts = max(1, int(math.ceil(float(L / init_step_fr))))
    pts = [(p[0] + dx * j / n_parts, p[1] + dy * j / n_parts) for j in range(n_parts + 1)]

    g_prev = eval_fn(acb(fr_to_arb(pts[0][0]), fr_to_arb(pts[0][1])), planted)
    tot_darg = arb(0)
    tot_pieces = 0
    tot_evals = 1
    max_d = 0
    min_mod = float(abs(g_prev).lower())

    for j in range(n_parts):
        g_next = eval_fn(acb(fr_to_arb(pts[j + 1][0]), fr_to_arb(pts[j + 1][1])), planted)
        tot_evals += 1
        mn = float(abs(g_next).lower())
        if mn < min_mod:
            min_mod = mn
        d, npcs, nev, md, mm = _cert_subseg(pts[j], pts[j + 1], g_prev, g_next, planted, 0)
        tot_darg += d
        tot_pieces += npcs
        tot_evals += nev
        if md > max_d:
            max_d = md
        if mm < min_mod:
            min_mod = mm
        g_prev = g_next

    return (
        tag,
        tot_darg.mid().str(55, radius=False),
        tot_darg.rad().str(10),
        tot_pieces,
        tot_evals,
        max_d,
        min_mod,
        round(time.time() - t0, 2),
    )


def main():
    t0 = time.time()
    _init_pent2_consts()
    n_workers = max(1, os.cpu_count() or 2)
    print("=== Independent V2 Rigorous Ball-Arithmetic Certification: F39 pent2 FULL 7/7 + G1 Planted Control ===", flush=True)
    print(f"UTC_START={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} | workers={n_workers} | prec={PREC}b | T_cut={T_CUT} | Cheb-Lobatto D={DEG}", flush=True)

    assert abs(_PI - arb("3.14159265358979323846264338327950288")) < arb(10) ** -30
    sig_grid = ["1.51", "1.55", "1.65", "1.80", "2.00", "2.30"]
    m_table_strs = []
    print("\n--- [1] Precomputed Rigorous Upper Bounds M(sigma_lo) = zeta_{Z^3}(sigma_lo) ---", flush=True)
    for sl in sig_grid:
        mu = eval_z3_real(sl)
        m_table_strs.append((sl, mu.str(15, radius=False)))
        print(f"  sigma_lo={sl}: M <= {mu.str(10)}", flush=True)

    print("\n--- [2] Evaluator Cross-Check: 240-bit Arb (modular_theta, T=180) vs pure 80-dps mpmath ---", flush=True)
    for sr, si in [(2.3609096841, 3.8895047199), (1.90, 14.0), (1.55, 29.9)]:
        za = eval_Z_pent2(acb(arb(str(sr)), arb(str(si))))
        zm = eval_Z_pent2_mpmath(sr, si)
        diff = abs(complex(float(za.real.mid()), float(za.imag.mid())) - complex(zm))
        print(f"  s={sr}+{si}i: Arb=({float(za.real.mid()):+.12f}{float(za.imag.mid()):+.12f}i, rad={float(abs(za).rad()):.2e}) | |Arb-mpmath|={diff:.2e}", flush=True)
        assert diff < 1e-12 and float(abs(za).rad()) < 1e-25

    lo_g1, hi_g1 = EDGES[G1_IDX], EDGES[G1_IDX + 1]
    assert SL < S0_PLANT[0] < SH and lo_g1 < S0_PLANT[1] < hi_g1
    assert S1_PLANT[0] > SH + Fr(1, 1)
    print(f"\n--- [3] Planted Control Geometry on G1 = [{float(SL)}, {float(SH)}] x [{float(lo_g1):.4f}, {float(hi_g1):.4f}] ---", flush=True)
    print(f"  s0 = {float(S0_PLANT[0])} + {float(S0_PLANT[1])}i (strictly inside G1) | s1 = {float(S1_PLANT[0])} + {float(S1_PLANT[1])}i (strictly outside G1)", flush=True)

    # Build all boundary edge tasks: 8 horizontal (split at 1.65 & 2.00) + 7*2 vertical + G1 planted edges
    tasks = []
    for i in range(8):
        tasks.append((f"H{i}_a", (SL, EDGES[i]), (Fr("1.65"), EDGES[i]), Fr("0.028"), False))
        tasks.append((f"H{i}_b", (Fr("1.65"), EDGES[i]), (Fr("2.05"), EDGES[i]), Fr("0.10"), False))
        tasks.append((f"H{i}_c", (Fr("2.05"), EDGES[i]), (SH, EDGES[i]), Fr("0.30"), False))
    for i in range(7):
        tasks.append((f"V{i}_L", (SL, EDGES[i]), (SL, EDGES[i + 1]), Fr("0.027"), False))
        tasks.append((f"V{i}_R", (SH, EDGES[i]), (SH, EDGES[i + 1]), Fr("0.42"), False))
    # Planted control on G1
    tasks.append(("P_B_a", (SL, lo_g1), (Fr("1.65"), lo_g1), Fr("0.028"), True))
    tasks.append(("P_B_b", (Fr("1.65"), lo_g1), (Fr("2.05"), lo_g1), Fr("0.10"), True))
    tasks.append(("P_B_c", (Fr("2.05"), lo_g1), (SH, lo_g1), Fr("0.30"), True))
    tasks.append(("P_R", (SH, lo_g1), (SH, hi_g1), Fr("0.35"), True))
    tasks.append(("P_T_c", (SH, hi_g1), (Fr("2.05"), hi_g1), Fr("0.30"), True))
    tasks.append(("P_T_b", (Fr("2.05"), hi_g1), (Fr("1.65"), hi_g1), Fr("0.10"), True))
    tasks.append(("P_T_a", (Fr("1.65"), hi_g1), (SL, hi_g1), Fr("0.028"), True))
    tasks.append(("P_L", (SL, hi_g1), (SL, lo_g1), Fr("0.027"), True))

    print(f"\n--- [4] Running Parallel 4-Core Rigorous Certification ({len(tasks)} edge tasks) ---", flush=True)
    t_sw = time.time()
    edge_map = {}
    with mp_proc.Pool(processes=n_workers, initializer=_init_worker, initargs=(m_table_strs,)) as pool:
        for res in pool.imap_unordered(_cert_edge_worker, tasks):
            tag = res[0]
            edge_map[tag] = res
            if tag.startswith("V") or tag.startswith("P_L") or tag.startswith("P_R"):
                print(f"  done {tag:6s}: pieces={res[3]:4d} evals={res[4]:5d} max_d={res[5]} min|f|={res[6]:.4f} sec={res[7]:.1f}", flush=True)

    sweep_sec = time.time() - t_sw
    tot_pieces = sum(r[3] for r in edge_map.values())
    tot_evals = sum(r[4] for r in edge_map.values())
    max_depth_all = max(r[5] for r in edge_map.values())
    min_mod_all = min(r[6] for r in edge_map.values())
    print(f"\nSweep complete in {sweep_sec:.1f}s | total pieces={tot_pieces} | total Z evals={tot_evals} | max_depth={max_depth_all} | min|Z/g|={min_mod_all:.6f}", flush=True)

    def get_arb(tag):
        _, mid_s, rad_s, *_ = edge_map[tag]
        return arb(mid_s) + arb(0, arb(rad_s) + arb("1e-45"))

    def get_H(i):
        return get_arb(f"H{i}_a") + get_arb(f"H{i}_b") + get_arb(f"H{i}_c")

    print("\n--- [5] Rigorous Arb Winding Numbers for ALL 7/7 Rectangles (F39 pent2: G0..G3) ---", flush=True)
    rect_results = {}
    sum_w = arb(0)
    int_sum = 0
    for i, name in enumerate(NAMES):
        w = (get_H(i) + get_arb(f"V{i}_R") - get_H(i + 1) - get_arb(f"V{i}_L")) / (2 * _PI)
        n_int = int(round(float(w.mid())))
        err = abs(w - arb(n_int))
        assert err < arb("1e-10"), f"Winding {name} not strictly near integer: {w}"
        sum_w += w
        int_sum += n_int
        rect_results[name] = {
            "t_lo": float(EDGES[i]),
            "t_hi": float(EDGES[i + 1]),
            "winding_arb": w.str(20),
            "certified_int": n_int,
            "max_err_from_int": err.upper().str(6),
        }
        print(f"  {name:4s}  t in [{float(EDGES[i]):8.4f}, {float(EDGES[i+1]):8.4f}] : N = {n_int}  (Arb = {w.str(18)})", flush=True)

    big_w = (
        get_H(0)
        + sum((get_arb(f"V{i}_R") for i in range(7)), arb(0))
        - get_H(7)
        - sum((get_arb(f"V{i}_L") for i in range(7)), arb(0))
    ) / (2 * _PI)
    assert abs(big_w - arb(int_sum)) < arb("1e-10")
    print(f"  TOTAL (7/7 rectangles): sum_int = {int_sum} | sum_Arb = {sum_w.str(18)} | big_rect_Arb = {big_w.str(18)}", flush=True)

    w_planted = (
        get_arb("P_B_a") + get_arb("P_B_b") + get_arb("P_B_c") + get_arb("P_R")
        + get_arb("P_T_c") + get_arb("P_T_b") + get_arb("P_T_a") + get_arb("P_L")
    ) / (2 * _PI)
    w_g1 = (get_H(G1_IDX) + get_arb(f"V{G1_IDX}_R") - get_H(G1_IDX + 1) - get_arb(f"V{G1_IDX}_L")) / (2 * _PI)
    diff_g1 = w_planted - w_g1
    assert abs(diff_g1 - arb(1)) < arb("1e-10")
    print(f"\n--- [6] Planted Zero Control on G1 (s0=2+9i, s1=4.5+9i) ---", flush=True)
    print(f"  winding(Z, G1) = {w_g1.str(18)}", flush=True)
    print(f"  winding(g, G1) = {w_planted.str(18)}", flush=True)
    print(f"  diff (g - Z)   = {diff_g1.str(18)}  (CERTIFIED +1!)", flush=True)

    out = {
        "utc_end": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": f"Independent Chebyshev-Lobatto (D={DEG}) + Cauchy-Hermite + Half-Plane Arb certification (modular_theta, prec={PREC}b, T={T_CUT})",
        "elapsed_sec": round(time.time() - t0, 2),
        "sweep_sec": round(sweep_sec, 2),
        "total_pieces": tot_pieces,
        "total_evals": tot_evals,
        "max_depth": max_depth_all,
        "min_abs_on_boundary": min_mod_all,
        "total_zeros_certified": int_sum,
        "big_rect_winding_arb": big_w.str(20),
        "rectangles": rect_results,
        "planted_G1_control": {
            "s0": "2 + 9i",
            "s1": "4.5 + 9i",
            "w_Z_G1": w_g1.str(20),
            "w_g_G1": w_planted.str(20),
            "diff": diff_g1.str(20),
            "pass": bool(abs(diff_g1 - arb(1)) < arb("1e-10")),
        },
    }
    out_path = __file__.replace(".py", "_results.json")
    with open(out_path, "w") as fh:
        json.dump(out, fh, indent=2)
    print(f"\nALL F39 FULL 7/7 INDEPENDENT CERTIFICATIONS PASS in {time.time() - t0:.1f}s -> {out_path}", flush=True)
    print(f"UTC_END={out['utc_end']}", flush=True)


if __name__ == "__main__":
    main()
