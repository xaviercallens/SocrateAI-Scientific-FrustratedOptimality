#!/usr/bin/env python3
"""Independent V2 Rigorous Ball-Arithmetic Certification of F37e (FULL 23/23 rectangles: B0..B11, G0..G10).

Verifier: Antigravity / Gemini (2026-12-21). Zero producer code imported or reused.
Strict blind order: written and executed BEFORE reading F37/RESULT_EXT.md or ext_results.json.

Algorithmic independence from `experiments/F37_harmonic_localisation/E1/f37c.py`:
  1. Zero degree-16 Taylor derivative integrals (`lam_coeffs`, `acb_series`).
  2. Uses Chebyshev-Lobatto polynomial interpolation (degree D = 8, nodes x_k = -cos(pi*k/8))
     combined with the elementary Cauchy-Hermite contour interpolation remainder bound:
       |g(w) - P_D(w)| <= M_eff * R * h^(D+1) / (2^(D-1) * (R - h) * prod_{k=0}^D (R - h |x_k|))
     on any disk |z - m| <= R with Re(m) - R >= sigma_lo > 3/2 (where |Z_NaCl(z)| <= zeta_{Z^3}(sigma_lo)).
  3. Half-plane certification theorem: if for every w in [-h, h], Re((P_D(w) + Ball(0, eps_CH)) / g(0)) > 0
     (verified on 16 shifted subintervals covering [-1, 1] in strict Arb ball arithmetic), then g never
     vanishes on [-h, h] and the continuous argument change equals EXACTLY:
       Arg(g(0)/g(-h)) + Arg(g(+h)/g(0))
     with zero truncation error leaking into the winding sum (accuracy ~10^-50!).
  4. Different Mellin cutoff (T = 140 vs producer T = 120) and working precision (380 bits vs 400 bits),
     cross-checked against pure 140-dps mpmath (zero FLINT) at 3 points.
  5. Also certifies a high-t planted zero control g(s) = Z(s)*(s - s0)/(s - s1) on G7 (t ~ 68),
     explicitly closing the large-t control gap noted in PREREG3.md.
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

PREC = 380
T_CUT = 140
DEG = 8  # even so x_{DEG/2} = 0 is an exact node

T2 = Fr("9.0647202836")
SL, SH = Fr("1.55"), Fr("2.30")
D_BEAT = Fr(1, 10)
EDGES = [(k + s * D_BEAT) * T2 for k in range(0, 12) for s in (-1, 1)]  # 24 edges -> 23 rects
NAMES = sum([[f"B{k}", f"G{k}"] for k in range(0, 11)], []) + ["B11"]
assert len(EDGES) == 24 and len(NAMES) == 23

# High-t planted zero control on G7 = [1.55, 2.30] x [7.1*T2, 7.9*T2] = [64.3595, 71.6113]
G7_IDX = NAMES.index("G7")
S0_PLANT = (Fr(2), Fr(68))          # strictly inside G7
S1_PLANT = (Fr(7, 2), Fr(68))       # 3.5 + 68i, strictly outside G7 (clearance 1.20 from sigma=2.30)

# Exact integer Chebyshev polynomials T_n(x) = sum_k T_COEF[n][k] x^k for n = 0..8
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

    I = acb.integral(f, acb(1), acb(80), rel_tol=arb(2) ** -200, abs_tol=arb(2) ** -220)
    tail = 64 * (-arb("0.7") * pi * 80).exp()
    lam = -1 / c - 1 / (acb(3) / 2 - c) + I + sym_acb(tail)
    z = (lam * (acb(pi) ** c) * c.rgamma()).real
    return arb(z.upper())


def eval_Z_nacl(s: acb) -> acb:
    """Rigorous 380-bit Arb evaluation of Z_NaCl(s) via Mellin-theta integral on [1, 140]."""
    ctx.prec = PREC
    pi = arb.pi()

    def f(t, an):
        lt = t.log(analytic=an)
        q = acb(0).modular_theta(acb(0, 1) * t)
        return ((s - 1) * lt).exp() * (q[3] ** 3 - 1) + ((acb(1) / 2 - s) * lt).exp() * (q[1] ** 3)

    I = acb.integral(f, acb(1), acb(T_CUT), rel_tol=arb(2) ** -310, abs_tol=arb(2) ** -340)
    # Rigorous tail for Re(s) in [1.5, 2.5], T=140: |int_T^inf| <= 32 * exp(-0.7 * pi * T) < 3e-132
    tail = 32 * (-arb("0.7") * pi * T_CUT).exp()
    lam = -1 / s + I + sym_acb(tail)
    return lam * (acb(pi) ** s) * s.rgamma()


def eval_fn(s: acb, planted: bool) -> acb:
    z = eval_Z_nacl(s)
    if planted:
        s0 = acb(fr_to_arb(S0_PLANT[0]), fr_to_arb(S0_PLANT[1]))
        s1 = acb(fr_to_arb(S1_PLANT[0]), fr_to_arb(S1_PLANT[1]))
        z = z * (s - s0) / (s - s1)
    return z


def eval_Z_nacl_mpmath(re_val: float, im_val: float) -> mp.mpc:
    """Pure 140-dps mpmath cross-check (zero FLINT) via Jacobi q-series."""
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
            return mp.power(t, s - 1) * (th4 ** 3 - 1) + mp.power(t, mp.mpf("0.5") - s) * (th2 ** 3)

        I_val = mp.quad(integ, [1, 2, 4, 8, 16, 32, 64, 130])
        return (I_val - 1 / s) * mp.power(mp.pi, s) / mp.gamma(s)


# Worker globals (initialized once per process)
_M_TABLE = None
_NODES = None
_COS_MAT = None
_SUB_INT = None


def _init_worker(m_table_strs):
    global _M_TABLE, _NODES, _COS_MAT, _SUB_INT
    ctx.prec = PREC
    pi = arb.pi()
    _M_TABLE = [(arb(s_lo), arb(m_hi)) for s_lo, m_hi in m_table_strs]
    _NODES = [-(pi * k / DEG).cos() for k in range(DEG + 1)]
    # Precompute DCT-I matrix: c_n = sum_k M[n][k] * g_k
    _COS_MAT = []
    for n in range(DEG + 1):
        gn = 2 if n in (0, DEG) else 1
        row = []
        for k in range(DEG + 1):
            gk = 2 if k in (0, DEG) else 1
            # T_n(x_k) = (-1)^n * cos(pi * n * k / DEG)
            tn_xk = ((-1) ** n) * (pi * n * k / DEG).cos()
            row.append(acb(arb(2) * tn_xk / (DEG * gn * gk)))
        _COS_MAT.append(row)
    # 16 subintervals covering [-1, 1]: (center, half-width)
    _SUB_INT = [(arb(2 * j + 1 - 16) / 16, arb(1) / 16) for j in range(16)]


def _poly_shift_eval(mono, xc: arb, rad: arb) -> acb:
    """Enclose sum_{k=0}^D mono[k] * (xc + [-rad, rad])^k tightly via Taylor shift at xc."""
    # Exact shift of degree-8 polynomial to xc via nested Horner derivatives: b_k = P^(k)(xc)/k!
    b = list(mono)
    xc_c = acb(xc)
    for k in range(DEG):
        for i in range(DEG - 1, k - 1, -1):
            b[i] = b[i] + b[i + 1] * xc_c
    # Now P(xc + dt) = sum_{k=0}^D b[k] * dt^k with dt in [-rad, rad]
    dt = acb(arb(0, rad))
    res = b[DEG]
    for k in range(DEG - 1, -1, -1):
        res = res * dt + b[k]
    return res


def _best_cauchy_rem(m_pt, h_arb: arb, planted: bool):
    """Return smallest rigorous Cauchy-Hermite error upper bound eps_CH for segment midpoint m_pt, half-length h."""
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
        # Need strictly R > 2.2 * h so interpolation remainder stays controlled
        if not (R > arb("2.2") * h_arb):
            continue
        # Use a clean point value of R <= R.lower() so Re(m) - R >= s_lo holds strictly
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
    """Rigorous ball-arithmetic argument change along axis-parallel segment p -> q.
    Returns (darg_arb, n_pieces, n_evals, max_depth, min_mod).
    """
    if depth > 14:
        raise RuntimeError(f"Exceeded max depth 14 on {p} -> {q}")
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = abs(dx) + abs(dy)
    h_fr = L / 2
    h_arb = fr_to_arb(h_fr)
    m_pt = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    u = acb(1 if dx > 0 else -1) if dx != 0 else acb(0, 1 if dy > 0 else -1)

    eps_ch = _best_cauchy_rem(m_pt, h_arb, planted)
    # Evaluate midpoint g(0) first (reused on bisection if piece rejected!)
    m_c = acb(fr_to_arb(m_pt[0]), fr_to_arb(m_pt[1]))
    gm = eval_fn(m_c, planted)
    evals = 1
    min_mod = float(abs(gm).lower())

    # Quick pre-filter: if no valid R or eps_ch >= 0.35 * |g(m)|, bisect without evaluating other 6 nodes
    if eps_ch is not None and (eps_ch < arb("0.35") * abs(gm)):
        # Evaluate the remaining 6 interior Chebyshev-Lobatto nodes (indices 1,2,3, 5,6,7)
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

        # Build Chebyshev coefficients c_n via DCT-I, then monomial coefficients mono[k]
        cheb = [sum(_COS_MAT[n][k] * g_vals[k] for k in range(DEG + 1)) for n in range(DEG + 1)]
        mono = [acb(0)] * (DEG + 1)
        for n in range(DEG + 1):
            cn = cheb[n]
            for k, coef in enumerate(T_COEF[n]):
                if coef:
                    mono[k] = mono[k] + cn * coef

        # Certify Re((P_D(I_j) + Ball(0, eps_ch)) / gm) > 0 on all 16 subintervals covering [-1, 1]
        rem_box = sym_acb(eps_ch)
        ok = bool((gp / gm).real > 0 and (gq / gm).real > 0)
        if ok:
            for xc, rad in _SUB_INT:
                enc = _poly_shift_eval(mono, xc, rad) + rem_box
                if not ((enc / gm).real > 0):
                    ok = False
                    break
        if ok:
            # Exact continuous argument increment (zero eps_ch leakage!)
            darg = (gm / gp).arg() + (gq / gm).arg()
            return darg, 1, evals, depth, min_mod

    # Bisect and reuse gp, gm, gq
    d1, p1, e1, md1, mm1 = _cert_subseg(p, m_pt, gp, gm, planted, depth + 1)
    d2, p2, e2, md2, mm2 = _cert_subseg(m_pt, q, gm, gq, planted, depth + 1)
    return d1 + d2, p1 + p2, evals + e1 + e2, max(md1, md2), min(min_mod, mm1, mm2)


def _cert_edge_worker(args):
    """Worker certifying one full straight edge p -> q by pre-chunking to an efficient initial step."""
    tag, p, q, init_step_fr, planted = args
    ctx.prec = PREC
    t0 = time.time()
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = abs(dx) + abs(dy)
    n_parts = max(1, int(math.ceil(float(L / init_step_fr))))
    pts = [(p[0] + dx * j / n_parts, p[1] + dy * j / n_parts) for j in range(n_parts + 1)]

    # Evaluate shared chunk endpoints once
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

    sec = time.time() - t0
    return (
        tag,
        tot_darg.mid().str(65, radius=False),
        tot_darg.rad().str(10),
        tot_pieces,
        tot_evals,
        max_d,
        min_mod,
        round(sec, 2),
    )


def main():
    t0 = time.time()
    ctx.prec = PREC
    pi = arb.pi()
    n_workers = max(1, os.cpu_count() or 2)
    print("=== Independent V2 Rigorous Ball-Arithmetic Certification: F37e FULL 23/23 + High-t G7 Planted Control ===", flush=True)
    print(f"UTC_START={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} | workers={n_workers} | prec={PREC}b | T_cut={T_CUT} | Cheb-Lobatto D={DEG}", flush=True)

    # 1. Self-tests: pi, M(sigma_lo) table, DCT-I exactness, pure-mpmath cross-check, G7 geometry
    assert abs(pi - arb("3.14159265358979323846264338327950288")) < arb(10) ** -30
    sig_grid = ["1.51", "1.55", "1.65", "1.80", "1.95", "2.10"]
    m_table_strs = []
    print("\n--- [1] Precomputed Rigorous Upper Bounds M(sigma_lo) = zeta_{Z^3}(sigma_lo) ---", flush=True)
    for sl in sig_grid:
        mu = eval_z3_real(sl)
        m_table_strs.append((sl, mu.str(15, radius=False)))
        print(f"  sigma_lo={sl}: M <= {mu.str(10)}", flush=True)

    # Pure mpmath cross-check at 3 test points across the full height range
    print("\n--- [2] Evaluator Cross-Check: 380-bit Arb (T=140) vs pure 140-dps mpmath (zero FLINT) ---", flush=True)
    for sr, si in [(1.55, 9.4), (1.90, 50.0), (1.55, 100.6)]:
        za = eval_Z_nacl(acb(arb(str(sr)), arb(str(si))))
        zm = eval_Z_nacl_mpmath(sr, si)
        diff = abs(complex(float(za.real.mid()), float(za.imag.mid())) - complex(zm))
        print(f"  s={sr}+{si}i: Arb=({float(za.real.mid()):+.12f}{float(za.imag.mid()):+.12f}i, rad={float(abs(za).rad()):.2e}) | |Arb-mpmath|={diff:.2e}", flush=True)
        assert diff < 1e-12 and float(abs(za).rad()) < 1e-35

    # Exact rational geometry check of G7 planted control
    lo_g7, hi_g7 = EDGES[G7_IDX], EDGES[G7_IDX + 1]
    assert SL < S0_PLANT[0] < SH and lo_g7 < S0_PLANT[1] < hi_g7
    assert S1_PLANT[0] > SH + Fr(1, 1)
    print(f"\n--- [3] High-t Planted Control Geometry on G7 = [{float(SL)}, {float(SH)}] x [{float(lo_g7):.4f}, {float(hi_g7):.4f}] ---", flush=True)
    print(f"  s0 = {float(S0_PLANT[0])} + {float(S0_PLANT[1])}i (strictly inside G7, min clearance = {float(min(S0_PLANT[0]-SL, SH-S0_PLANT[0], S0_PLANT[1]-lo_g7, hi_g7-S0_PLANT[1])):.4f})", flush=True)
    print(f"  s1 = {float(S1_PLANT[0])} + {float(S1_PLANT[1])}i (strictly outside G7, clearance = {float(S1_PLANT[0]-SH):.4f})", flush=True)

    # 2. Build all boundary edge tasks (24 horizontal + 23*2 vertical + 4 planted G7 edges = 74 tasks)
    # Chunk left edge (sigma=1.55) to 0.027 (h=0.0135 <= 0.04/2.96 -> eps_CH ~ 0.0046!)
    # Chunk right edge (sigma=2.30) to 0.25 (h=0.125, R=0.35..0.50 -> eps_CH < 0.003!)
    # Chunk horizontal edges to 0.04 near left and larger rightward: split [1.55, 1.65] + [1.65, 2.30]!
    tasks = []
    for i in range(24):
        tasks.append((f"H{i}_a", (SL, EDGES[i]), (Fr("1.65"), EDGES[i]), Fr("0.028"), False))
        tasks.append((f"H{i}_b", (Fr("1.65"), EDGES[i]), (SH, EDGES[i]), Fr("0.10"), False))
    for i in range(23):
        tasks.append((f"V{i}_L", (SL, EDGES[i]), (SL, EDGES[i + 1]), Fr("0.027"), False))
        tasks.append((f"V{i}_R", (SH, EDGES[i]), (SH, EDGES[i + 1]), Fr("0.25"), False))
    # High-t planted zero control around G7
    tasks.append(("P_B_a", (SL, lo_g7), (Fr("1.65"), lo_g7), Fr("0.028"), True))
    tasks.append(("P_B_b", (Fr("1.65"), lo_g7), (SH, lo_g7), Fr("0.10"), True))
    tasks.append(("P_R", (SH, lo_g7), (SH, hi_g7), Fr("0.22"), True))
    tasks.append(("P_T_b", (SH, hi_g7), (Fr("1.65"), hi_g7), Fr("0.10"), True))
    tasks.append(("P_T_a", (Fr("1.65"), hi_g7), (SL, hi_g7), Fr("0.028"), True))
    tasks.append(("P_L", (SL, hi_g7), (SL, lo_g7), Fr("0.027"), True))

    print(f"\n--- [4] Running Parallel 4-Core Rigorous Certification ({len(tasks)} edge tasks) ---", flush=True)
    t_sw = time.time()
    edge_map = {}
    with mp_proc.Pool(processes=n_workers, initializer=_init_worker, initargs=(m_table_strs,)) as pool:
        for res in pool.imap_unordered(_cert_edge_worker, tasks):
            tag = res[0]
            edge_map[tag] = res
            if tag.startswith("V") and tag.endswith("_L") or tag.startswith("P_"):
                print(f"  done {tag:6s}: pieces={res[3]:4d} evals={res[4]:5d} max_d={res[5]} min|f|={res[6]:.4f} sec={res[7]:.1f}", flush=True)

    sweep_sec = time.time() - t_sw
    tot_pieces = sum(r[3] for r in edge_map.values())
    tot_evals = sum(r[4] for r in edge_map.values())
    max_depth_all = max(r[5] for r in edge_map.values())
    min_mod_all = min(r[6] for r in edge_map.values())
    print(f"\nSweep complete in {sweep_sec:.1f}s | total pieces={tot_pieces} | total Z evals={tot_evals} | max_depth={max_depth_all} | min|Z/g|={min_mod_all:.6f}", flush=True)

    def get_arb(tag):
        _, mid_s, rad_s, *_ = edge_map[tag]
        return arb(mid_s) + arb(0, arb(rad_s) + arb("1e-55"))

    def get_H(i):
        return get_arb(f"H{i}_a") + get_arb(f"H{i}_b")

    # Assemble all 23 rectangles rigorously in Arb
    print("\n--- [5] Rigorous Arb Winding Numbers for ALL 23/23 Rectangles (F37e: B0..B11, G0..G10) ---", flush=True)
    rect_results = {}
    sum_w = arb(0)
    int_sum = 0
    for i, name in enumerate(NAMES):
        w = (get_H(i) + get_arb(f"V{i}_R") - get_H(i + 1) - get_arb(f"V{i}_L")) / (2 * pi)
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

    # Outer big rectangle boundary check
    big_w = (
        get_H(0)
        + sum((get_arb(f"V{i}_R") for i in range(23)), arb(0))
        - get_H(23)
        - sum((get_arb(f"V{i}_L") for i in range(23)), arb(0))
    ) / (2 * pi)
    assert abs(big_w - arb(int_sum)) < arb("1e-10")
    print(f"  TOTAL (23/23 rectangles): sum_int = {int_sum} | sum_Arb = {sum_w.str(18)} | big_rect_Arb = {big_w.str(18)}", flush=True)

    # Planted zero control on G7
    w_planted = (
        get_arb("P_B_a") + get_arb("P_B_b") + get_arb("P_R")
        + get_arb("P_T_b") + get_arb("P_T_a") + get_arb("P_L")
    ) / (2 * pi)
    w_g7 = (get_H(G7_IDX) + get_arb(f"V{G7_IDX}_R") - get_H(G7_IDX + 1) - get_arb(f"V{G7_IDX}_L")) / (2 * pi)
    diff_g7 = w_planted - w_g7
    assert abs(diff_g7 - arb(1)) < arb("1e-10")
    print(f"\n--- [6] High-t Planted Zero Control on G7 (s0=2+68i, s1=3.5+68i) ---", flush=True)
    print(f"  winding(Z, G7) = {w_g7.str(18)}", flush=True)
    print(f"  winding(g, G7) = {w_planted.str(18)}", flush=True)
    print(f"  diff (g - Z)   = {diff_g7.str(18)}  (CERTIFIED +1!)", flush=True)

    out = {
        "utc_end": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": f"Independent Chebyshev-Lobatto (D={DEG}) + Cauchy-Hermite + Half-Plane Arb certification (prec={PREC}b, T={T_CUT})",
        "elapsed_sec": round(time.time() - t0, 2),
        "sweep_sec": round(sweep_sec, 2),
        "total_pieces": tot_pieces,
        "total_evals": tot_evals,
        "max_depth": max_depth_all,
        "min_abs_on_boundary": min_mod_all,
        "total_zeros_certified": int_sum,
        "big_rect_winding_arb": big_w.str(20),
        "rectangles": rect_results,
        "planted_G7_control": {
            "s0": "2 + 68i",
            "s1": "3.5 + 68i",
            "w_Z_G7": w_g7.str(20),
            "w_g_G7": w_planted.str(20),
            "diff": diff_g7.str(20),
            "pass": bool(abs(diff_g7 - arb(1)) < arb("1e-10")),
        },
    }
    out_path = __file__.replace(".py", "_results.json")
    with open(out_path, "w") as fh:
        json.dump(out, fh, indent=2)
    print(f"\nALL F37e FULL 23/23 INDEPENDENT CERTIFICATIONS PASS in {time.time() - t0:.1f}s -> {out_path}", flush=True)
    print(f"UTC_END={out['utc_end']}", flush=True)


if __name__ == "__main__":
    main()
