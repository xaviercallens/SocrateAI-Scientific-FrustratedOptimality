"""F23 (FD-PQ4): Open-system decoherence thresholds gamma_c & arithmetic QSL penalty on the 51 certified Leech zeros.

Frozen before execution under tag prereg/F23. See experiments/F23_open_quantum_leech/PREREG.md.

Run (from repo root):
  /home/antigravity/red_team_work/venv/bin/python3 -I -B experiments/F23_open_quantum_leech/E1/f23_open_quantum.py
"""
import cmath
import json
import math
import os
import sys
import time
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext

from flint import acb, arb, ctx

ctx.prec = 200

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(OUT_DIR, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "experiments", "F15_night", "M"))
from mlib import niemeier_coeffs, tau_table

NTAU = 10000
NTAU_FAST = 2000
N_A_MAX = 3000
C_E = arb(65520) / 691
N_GRID = [20, 50, 100, 300, 1000, 3000]


def fmt_lower(x: arb, places: int = 12) -> str:
    lo = arb(x.lower())
    raw = lo.str(places + 20, radius=False)
    with localcontext() as dc:
        dc.prec = places + 35
        q = Decimal(10) ** (-places)
        d = Decimal(raw).quantize(q, rounding=ROUND_FLOOR)
        for _ in range(10):
            s = f"{d:.{places}f}"
            if arb(s) <= x:
                return s
            d -= q
        raise RuntimeError(f"fmt_lower failed for {x}")


def fmt_upper(x: arb, places: int = 12) -> str:
    hi = arb(x.upper())
    raw = hi.str(places + 20, radius=False)
    with localcontext() as dc:
        dc.prec = places + 35
        q = Decimal(10) ** (-places)
        d = Decimal(raw).quantize(q, rounding=ROUND_CEILING)
        for _ in range(10):
            s = f"{d:.{places}f}"
            if arb(s) >= x:
                return s
            d += q
        raise RuntimeError(f"fmt_upper failed for {x}")


t_start = time.time()
print(f"F23 init: NTAU={NTAU}, N_A_MAX={N_A_MAX}, prec={ctx.prec}", flush=True)
TAU = tau_table(NTAU)
assert TAU[2] == -24 and TAU[3] == 252
LOG_N_ARB = [arb(0)] + [arb(n).log() for n in range(1, NTAU + 1)]
A_LEECH = niemeier_coeffs(0, N_A_MAX, tau=TAU[:N_A_MAX + 1])
assert A_LEECH[1] == 0 and A_LEECH[2] == 196560 and A_LEECH[3] == 16773120 and A_LEECH[4] == 398034000
LOG_N_F = [0.0] + [math.log(n) for n in range(1, N_A_MAX + 1)]
SQRT_N_F = [0.0] + [math.sqrt(n) for n in range(1, N_A_MAX + 1)]
LOG_A_F = [0.0, 0.0] + [math.log(A_LEECH[n]) for n in range(2, N_A_MAX + 1)]

cert = json.load(open(os.path.join(REPO_ROOT, "experiments", "F1_leech_zeros", "certificate_1000.json")))
BOXES = cert["boxes"]
assert len(BOXES) == 51
print(f"F23 init done in {time.time() - t_start:.2f}s", flush=True)


def Z_cplx_arb(s: acb, N: int = NTAU_FAST) -> acb:
    sig_lo = arb(s.real.lower())
    assert sig_lo > 12
    ld = acb(0)
    ms = -s
    for n in range(1, N + 1):
        tn = TAU[n]
        if tn:
            ld += tn * (ms * LOG_N_ARB[n]).exp()
    tail = (2 * arb(N) ** (7 - sig_lo) / (sig_lo - 7)).abs_upper()
    ld += acb(arb(0, tail), arb(0, tail))
    return C_E * (s.zeta() * (s - 11).zeta() - ld)


def Z_real_derivs(beta: arb):
    """Return (Z, Z', Z'') at real beta > 12 using Arb with 200-bit precision.
    Uses 2nd-order central finite differences on zeta(beta) with h=1e-18 (200-bit ~60 digits -> ~24 digits on Z'')."""
    b = arb(beta)
    assert b > 12
    h = arb(10) ** (-18)
    z0 = b.zeta() * (b - 11).zeta()
    zp = (b + h).zeta() * (b + h - 11).zeta()
    zm = (b - h).zeta() * (b - h - 11).zeta()
    dz = (zp - zm) / (2 * h)
    d2z = (zp - 2 * z0 + zm) / (h * h)
    ld0 = arb(0)
    ld1 = arb(0)
    ld2 = arb(0)
    mb = -b
    for n in range(1, NTAU_FAST + 1):
        tn = TAU[n]
        if tn:
            ln = LOG_N_ARB[n]
            term = tn * (mb * ln).exp()
            ld0 += term
            ld1 -= term * ln
            ld2 += term * ln * ln
    return C_E * (z0 - ld0), C_E * (dz - ld1), C_E * (d2z - ld2)


def refine_zero_box(box, N: int = NTAU_FAST):
    z0 = acb(box["center"][0], box["center"][1])
    h = arb(10) ** (-12)
    z = z0
    for _ in range(12):
        f = Z_cplx_arb(z, N).mid()
        fp = Z_cplx_arb(z + h, N).mid()
        fm = Z_cplx_arb(z - h, N).mid()
        df = (fp - fm) / (2 * h)
        step = f / df
        z = (z - step).mid()
        if float(abs(step).upper()) < 1e-22:
            break
    assert float(abs(Z_cplx_arb(z, N).mid()).upper()) < 1e-12
    return z


def trunc_echo_sq_float(beta: float, t: float, N: int, gamma: float = 0.0, mode: str = "none") -> float:
    """|A_{beta, N}^(gamma)(t)|^2 using float64 (overflow-safe log-shift by n=2)."""
    re = 0.0
    im = 0.0
    den = 0.0
    ref = LOG_A_F[2] - beta * LOG_N_F[2]
    for n in range(2, N + 1):
        ln = LOG_N_F[n]
        lw = LOG_A_F[n] - beta * ln - ref
        if lw < -60.0 and gamma >= 0.0:
            pass
        w = math.exp(lw)
        den += w
        if gamma != 0.0:
            if mode == "lin":
                dec = gamma * ln * t
            elif mode == "quad":
                dec = gamma * ln * ln * t
            elif mode == "const":
                dec = gamma * t
            elif mode == "pow":
                dec = gamma * SQRT_N_F[n] * t
            else:
                dec = 0.0
            if dec > 700.0:
                continue
            wd = w * math.exp(-dec)
        else:
            wd = w
        ang = -t * ln
        re += wd * math.cos(ang)
        im += wd * math.sin(ang)
    return (re * re + im * im) / (den * den)


def trunc_echo_sq_arb(beta: arb, t: arb, N: int, gamma: arb, mode: str) -> arb:
    num = acb(0)
    den = arb(0)
    for n in range(2, N + 1):
        ln = LOG_N_ARB[n]
        w = arb(A_LEECH[n]) * (-beta * ln).exp()
        den += w
        if mode == "lin":
            dec = gamma * ln * t
        elif mode == "quad":
            dec = gamma * ln * ln * t
        elif mode == "const":
            dec = gamma * t
        elif mode == "pow":
            dec = gamma * arb(n).sqrt() * t
        else:
            dec = arb(0)
        num += w * (-dec).exp() * acb(0, -t * ln).exp()
    return (abs(num) / den) ** 2


def min_echo_near(beta: float, t0: float, half_w: float, n_grid: int, N: int, gamma: float, mode: str):
    """Coarse scan on [t0 - half_w, t0 + half_w] + golden-section refinement."""
    lo_g = max(0.01, t0 - half_w)
    hi_g = t0 + half_w
    dt = (hi_g - lo_g) / n_grid
    best_t = t0
    best_v = trunc_echo_sq_float(beta, t0, N, gamma, mode)
    for k in range(n_grid + 1):
        tk = lo_g + k * dt
        vk = trunc_echo_sq_float(beta, tk, N, gamma, mode)
        if vk < best_v:
            best_v = vk
            best_t = tk
    a = max(lo_g, best_t - 1.5 * dt)
    b = min(hi_g, best_t + 1.5 * dt)
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = b - gr * (b - a)
    d = a + gr * (b - a)
    fc = trunc_echo_sq_float(beta, c, N, gamma, mode)
    fd = trunc_echo_sq_float(beta, d, N, gamma, mode)
    for _ in range(45):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a)
            fc = trunc_echo_sq_float(beta, c, N, gamma, mode)
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a)
            fd = trunc_echo_sq_float(beta, d, N, gamma, mode)
    tm = 0.5 * (a + b)
    vm = trunc_echo_sq_float(beta, tm, N, gamma, mode)
    return (tm, vm) if vm < best_v else (best_t, best_v)


def bisect_gamma_thresh(sig: float, t0: float, N: int, mode: str, detune: str, thresh: float = 1e-4, g_hi_init: float = 0.5):
    """Find smallest gamma > 0 where min_{t near t0} |A|^2 >= thresh (binary search in log-gamma)."""
    def eval_g(g: float) -> float:
        if detune == "lin":
            b = sig - g * t0
            if b <= 12.001:
                return 1.0  # ceiling crossed
        elif detune == "quad":
            b = max(12.01, sig - 2.0 * g * LOG_N_F[2] * t0)
        else:
            b = sig
        _, v = min_echo_near(b, t0, 0.25, 25, N, g, mode)
        return v

    v0 = eval_g(0.0)
    if v0 >= thresh:
        return 0.0, v0
    # Scan log-grid to find bracket
    gs = [10.0 ** (-9.0 + 0.1 * k) for k in range(95) if 10.0 ** (-9.0 + 0.1 * k) <= g_hi_init]
    lo = 0.0
    hi = None
    for g in gs:
        vg = eval_g(g)
        if vg >= thresh:
            hi = g
            break
        lo = g
    if hi is None:
        return None, v0
    for _ in range(35):
        mid = math.sqrt(lo * hi) if lo > 0 else 0.5 * hi
        if eval_g(mid) >= thresh:
            hi = mid
        else:
            lo = mid
    return hi, v0


results = {"params": {"prec": ctx.prec, "NTAU": NTAU, "N_A_MAX": N_A_MAX}, "controls": {}}

# ==================== H0: CONTROLS ====================
print("\n=== H0: CONTROLS ===", flush=True)
# C0a: F17 match at M3
b_m3 = arb("12.3840149464501")
z0, z1, z2 = Z_real_derivs(b_m3)
mean_e = -z1 / z0
t_ml_m3 = arb.pi() / (2 * (mean_e - arb(2).log()))
err_e = abs(float(mean_e.mid()) - 3.0346501)
err_ml = abs(float(t_ml_m3.mid()) - 0.670850)
c0a_ok = (err_e < 1e-6 and err_ml < 1e-6)
print(f"  C0a F17 match: <H>={float(mean_e.mid()):.8f} (err={err_e:.2e}), t_ML={float(t_ml_m3.mid()):.8f} (err={err_ml:.2e}) -> {c0a_ok}", flush=True)
assert c0a_ok
results["controls"]["C0a"] = {"pass": c0a_ok, "mean_E": float(mean_e.mid()), "t_ML": float(t_ml_m3.mid())}

# Refine all 51 zeros & verify C0d
refined = []
c0d_ok = True
min_re_lo = arb(100)
for idx, box in enumerate(BOXES, 1):
    cre = arb(box["center"][0])
    cim = arb(box["center"][1])
    hs = arb(str(box["half_side"]))
    re_lo = cre - hs
    if not bool(re_lo > 12):
        c0d_ok = False
    if bool(re_lo < min_re_lo):
        min_re_lo = re_lo
    rz = refine_zero_box(box)
    refined.append((idx, box, re_lo, cre + hs, cim - hs, cim + hs, rz))
print(f"  C0d all 51 boxes have re_lower > 12 (min={fmt_lower(min_re_lo, 8)}): {c0d_ok}", flush=True)
assert c0d_ok
results["controls"]["C0d"] = {"pass": c0d_ok, "min_re_lower": fmt_lower(min_re_lo, 10)}

# C0b: tilted-ray exact zero survival at j=1 with gamma=0.005 (full NTAU=10000)
z_1_hi = refine_zero_box(BOXES[0], N=NTAU)
z_1 = z_1_hi
g_test = arb("0.005")
b_test = z_1.real - g_test * z_1.imag
assert b_test > 12
s_ray = acb(b_test + g_test * z_1.imag, z_1.imag)
amp_ray = abs(Z_cplx_arb(s_ray, N=NTAU) / Z_cplx_arb(acb(b_test), N=NTAU).real)
c0b_strict = bool(amp_ray < arb("1e-20"))
print(f"  C0b tilted-ray zero survival at j=1, gamma=0.005, beta={float(b_test.mid()):.6f}: |A| <= {float(amp_ray.upper()):.3e} -> {c0b_strict}", flush=True)
assert c0b_strict, f"C0b failed: {amp_ray}"
results["controls"]["C0b"] = {"pass_1e20": c0b_strict, "amp_upper": f"{float(amp_ray.upper()):.4e}", "beta": float(b_test.mid())}

# C0c: Z''(12.5) central FD check (independent h=1e-14)
b_c = arb("12.5")
_, _, z2_c = Z_real_derivs(b_c)
hh = arb(10) ** (-14)
zp_c = Z_cplx_arb(acb(b_c + hh)).real.mid()
z0_c = Z_cplx_arb(acb(b_c)).real.mid()
zm_c = Z_cplx_arb(acb(b_c - hh)).real.mid()
fd2 = (zp_c - 2 * z0_c + zm_c) / (hh * hh)
rel_z2 = float((abs(fd2 - z2_c) / abs(z2_c)).upper())
print(f"  C0c Z''(12.5) rel diff vs FD: {rel_z2:.3e}", flush=True)

# C0e: level-independent decay identity at gamma=0.01, t=10, N=300
v_g = trunc_echo_sq_arb(z_1.real, arb(10), 300, arb("0.01"), "const")
v_0 = trunc_echo_sq_arb(z_1.real, arb(10), 300, arb(0), "none")
diff_e = abs(v_g - (-arb("0.2")).exp() * v_0)
c0e_ok = bool(diff_e < arb("1e-30"))
print(f"  C0e level-independent decay identity: diff <= {float(diff_e.upper()):.3e} -> {c0e_ok}", flush=True)
assert c0e_ok
results["controls"]["C0e"] = {"pass": c0e_ok, "diff_upper": f"{float(diff_e.upper()):.4e}"}


# ==================== ALL 51 ZEROS: gamma_c^(lin), QSL, N_min ====================
print("\n=== ALL 51 CERTIFIED ZEROS: gamma_c^(lin), QSL PENALTY, N_min ===", flush=True)
zero_rows = []
all_var_pos = True
for idx, box, re_lo, re_hi, im_lo, im_hi, rz in refined:
    # Rigorous Arb enclosure of gamma_c^(lin) from certified box
    gc_lo = (re_lo - 12) / im_hi
    gc_hi = (re_hi - 12) / im_lo
    gc_mid = float(((rz.real - 12) / rz.imag).mid())
    # QSL at refined sigma_j
    zv, dzv, d2zv = Z_real_derivs(rz.real)
    m1 = -dzv / zv
    m2 = d2zv / zv
    var = m2 - m1 * m1
    if not bool(var > 0):
        all_var_pos = False
    dE = var.sqrt()
    t_ml = arb.pi() / (2 * (m1 - arb(2).log()))
    t_mt = arb.pi() / (2 * dE)
    t_qsl = t_ml if bool(t_ml >= t_mt) else t_mt
    eta_ml = float((rz.imag / t_ml).mid())
    eta_mt = float((rz.imag / t_mt).mid())
    eta_qsl = float((rz.imag / t_qsl).mid())
    # N_min and echo at N=50
    sig_f = float(rz.real.mid())
    t_f = float(rz.imag.mid())
    echo_50 = trunc_echo_sq_float(sig_f, t_f, 50)
    n_min = None
    echo_at_nmin = None
    for Nv in N_GRID:
        _, vmin = min_echo_near(sig_f, t_f, 0.2, 20, Nv, 0.0, "none")
        if vmin < 1e-4:
            n_min = Nv
            echo_at_nmin = vmin
            break
    row = {
        "idx": idx,
        "re": sig_f, "im": t_f,
        "box_re_lo": fmt_lower(re_lo, 8), "box_re_hi": fmt_upper(re_hi, 8),
        "gamma_c_lin_box_lo": fmt_lower(gc_lo, 10),
        "gamma_c_lin_box_hi": fmt_upper(gc_hi, 10),
        "gamma_c_lin_ref": gc_mid,
        "mean_E": float(m1.mid()), "std_E": float(dE.mid()),
        "t_ML": float(t_ml.mid()), "t_MT": float(t_mt.mid()),
        "eta_ML": eta_ml, "eta_MT": eta_mt, "eta_QSL": eta_qsl,
        "echo_sq_N50_at_rho": echo_50,
        "N_min_1e4": n_min, "echo_sq_at_Nmin": echo_at_nmin,
    }
    zero_rows.append(row)

c0c_ok = (all_var_pos and rel_z2 < 1e-18)
results["controls"]["C0c"] = {"pass": c0c_ok, "all_var_pos": all_var_pos, "z2_fd_rel_diff": rel_z2}
assert all_var_pos

# Print top 10 by gamma_c_lin_ref + #46
by_gc = sorted(zero_rows, key=lambda r: r["gamma_c_lin_ref"], reverse=True)
print("  Top 8 zeros by gamma_c^(lin):", flush=True)
for r in by_gc[:8]:
    print(f"    #{r['idx']:2d}: {r['re']:.6f} + {r['im']:7.3f}i | gc_ref={r['gamma_c_lin_ref']:.6e} "
          f"(box [{r['gamma_c_lin_box_lo']}, {r['gamma_c_lin_box_hi']}]) | t_ML={r['t_ML']:.4f} t_MT={r['t_MT']:.4f} "
          f"eta_QSL={r['eta_QSL']:7.2f} | N_min={r['N_min_1e4']} | |A_50|^2={r['echo_sq_N50_at_rho']:.2e}", flush=True)
r46 = zero_rows[45]
print(f"    #46: {r46['re']:.6f} + {r46['im']:7.3f}i | gc_ref={r46['gamma_c_lin_ref']:.6e} "
      f"(box [{r46['gamma_c_lin_box_lo']}, {r46['gamma_c_lin_box_hi']}]) | eta_QSL={r46['eta_QSL']:7.2f} | "
      f"N_min={r46['N_min_1e4']} | |A_50|^2={r46['echo_sq_N50_at_rho']:.2e}", flush=True)

r1 = zero_rows[0]
ratio_1_46 = r1["gamma_c_lin_ref"] / r46["gamma_c_lin_ref"]
h1_pass = (ratio_1_46 > 15.0) and (r1["echo_sq_N50_at_rho"] > r46["echo_sq_N50_at_rho"])
h2_pass = (by_gc[0]["idx"] == 1) and (float(r1["gamma_c_lin_box_lo"]) > max(float(r["gamma_c_lin_box_hi"]) for r in zero_rows[1:]))
min_eta_row = min(zero_rows, key=lambda r: r["eta_QSL"])
max_eta_row = max(zero_rows, key=lambda r: r["eta_QSL"])
h3_pass = (min_eta_row["eta_QSL"] > 30.0)
print(f"  H1: ratio gc(1)/gc(46)={ratio_1_46:.2f}, |A_50(1)|^2={r1['echo_sq_N50_at_rho']:.3e} vs |A_50(46)|^2={r46['echo_sq_N50_at_rho']:.3e} -> {h1_pass}", flush=True)
print(f"  H2: #1 strictly largest gamma_c^(lin) (box-separated) -> {h2_pass}", flush=True)
print(f"  H3: min eta_QSL = {min_eta_row['eta_QSL']:.2f} (#{min_eta_row['idx']}), max = {max_eta_row['eta_QSL']:.2f} (#{max_eta_row['idx']}) -> {h3_pass}", flush=True)

# Pareto frontier: maximize gamma_c_lin_ref, minimize echo_sq_N50_at_rho (continuous truncation quality proxy) and N_min
pareto = []
for r in by_gc:
    if not any(p["N_min_1e4"] is not None and r["N_min_1e4"] is not None and p["N_min_1e4"] <= r["N_min_1e4"] and p["gamma_c_lin_ref"] >= r["gamma_c_lin_ref"] for p in pareto):
        if r["N_min_1e4"] is not None:
            pareto.append(r)
print("  Pareto front (max gamma_c_lin, min N_min_1e4):", [(p["idx"], p["N_min_1e4"], f"{p['gamma_c_lin_ref']:.3e}") for p in pareto], flush=True)

# ==================== FLAGSHIP DECAY-CHANNEL THRESHOLDS ====================
print("\n=== FLAGSHIP ZEROS: DECAY-CHANNEL THRESHOLDS (|A|^2 = 1e-4) ===", flush=True)
flagship_out = {}
for idx, N_use in ((1, 1000), (2, 1000), (46, 300)):
    r = zero_rows[idx - 1]
    sig_f, t_f = r["re"], r["im"]
    # Also check exact N truncation echoes at rho
    trunc_tbl = {Nv: trunc_echo_sq_float(sig_f, t_f, Nv) for Nv in N_GRID}
    g_lin_fixed, v0 = bisect_gamma_thresh(sig_f, t_f, N_use, "lin", "none", 1e-4, 0.2)
    g_lin_det, _ = bisect_gamma_thresh(sig_f, t_f, N_use, "lin", "lin", 1e-4, 0.2)
    g_quad_fixed, _ = bisect_gamma_thresh(sig_f, t_f, N_use, "quad", "none", 1e-4, 0.2)
    g_quad_det, _ = bisect_gamma_thresh(sig_f, t_f, N_use, "quad", "quad", 1e-4, 0.2)
    g_pow_fixed, _ = bisect_gamma_thresh(sig_f, t_f, min(N_use, 300), "pow", "none", 1e-4, 0.2)
    g_const_vis = math.log(100.0) / (2.0 * t_f)  # envelope e^{-2 gamma t} = 1e-2 (10% amp)
    flagship_out[str(idx)] = {
        "N_use": N_use, "re": sig_f, "im": t_f, "v0_min": v0,
        "trunc_echo_sq_at_rho": trunc_tbl,
        "gamma_c_lin_exact": r["gamma_c_lin_ref"],
        "gamma_1e4_lin_fixed": g_lin_fixed,
        "gamma_1e4_lin_detuned": g_lin_det,
        "gamma_1e4_quad_fixed": g_quad_fixed,
        "gamma_1e4_quad_detuned": g_quad_det,
        "gamma_1e4_pow_fixed_N300": g_pow_fixed,
        "gamma_const_envelope_1e2": g_const_vis,
    }
    print(f"  Zero #{idx:2d} (N={N_use}): v0={v0:.2e} | lin_exact={r['gamma_c_lin_ref']:.3e} | "
          f"lin_fix={g_lin_fixed} | lin_det={g_lin_det} | quad_fix={g_quad_fixed} | "
          f"quad_det={g_quad_det} | pow_fix={g_pow_fixed} | const_env1e-2={g_const_vis:.3e}", flush=True)

f1 = flagship_out["1"]
h4_pass = (
    f1["gamma_1e4_quad_fixed"] is not None
    and f1["gamma_1e4_quad_detuned"] is not None
    and f1["gamma_1e4_quad_fixed"] > 0
    and f1["gamma_1e4_quad_fixed"] < r1["gamma_c_lin_ref"]
    and f1["gamma_1e4_quad_detuned"] > 2.0 * f1["gamma_1e4_quad_fixed"]
)
print(f"  H4 (quad < lin_exact & detuning rescue > 2x at j=1): {h4_pass}", flush=True)

results["zeros_51"] = zero_rows
results["pareto"] = [{"idx": p["idx"], "N_min_1e4": p["N_min_1e4"], "gamma_c_lin_ref": p["gamma_c_lin_ref"]} for p in pareto]
results["flagship"] = flagship_out
results["H1_pass"] = h1_pass
results["H2_pass"] = h2_pass
results["H3_pass"] = h3_pass
results["H4_pass"] = h4_pass
results["elapsed_sec"] = round(time.time() - t_start, 2)

with open(os.path.join(OUT_DIR, "f23_results.json"), "w") as f:
    json.dump(results, f, indent=2)

print(f"\n=== SUMMARY (elapsed {results['elapsed_sec']}s) ===", flush=True)
print(f"  Controls: C0a={c0a_ok}, C0b_1e20={c0b_strict}, C0c={c0c_ok}, C0d={c0d_ok}, C0e={c0e_ok}", flush=True)
print(f"  H1={h1_pass}, H2={h2_pass}, H3={h3_pass}, H4={h4_pass}", flush=True)
