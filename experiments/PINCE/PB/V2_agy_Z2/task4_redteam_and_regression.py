"""Task 4 (VR-25): Red-team audit of pb_check.py two-adic mode + non-regression verification.
1. Pinpoints the true root sigma_0 of F_chi(s) for ZnS T = {2, 3, 17} in (1.93, 1.96) to >39 digits using fast secant warm-up
   followed by rigorous 320-bit Arb certification via IndependentZnS2Evaluator (recompute_z2_independent.py), so every bracket
   [lo, hi] can be tested in exact Fraction arithmetic against sigma_0.
2. Constructs 9 adversarial two-adic wrong certificates in experiments/PINCE/PB/V2_agy_Z2/wrong_certs/ (5 designed to target
   a false bracket, plus 4 targeting two-adic metadata/schema checks) and tests pb_check.py on each.
3. Confirms pb_check.py still accepts Z2, Z1, B0, B1 bracket (and 4-arg B1), B2, and refuses all 45 Z2 mutants and 43 Z1 mutants,
   and verifies SHA256SUMS integrity.
"""
import copy
import fractions
import glob
import json
import math
import os
import re
import subprocess
import sys
import time
from flint import arb, acb, ctx

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recompute_z2_independent import IndependentZnS2Evaluator, sum_three_squares_counts

PY = sys.executable
CHECKER = "experiments/PINCE/PB/pb_check.py"
OUT_DIR = "experiments/PINCE/PB/V2_agy_Z2/wrong_certs"
os.makedirs(OUT_DIR, exist_ok=True)


def run_checker(cert_path: str, extra_args: list[str] | None = None) -> tuple[int, str]:
    cmd = [PY, "-I", CHECKER, cert_path] + (extra_args or [])
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return p.returncode, (p.stdout + p.stderr).strip()


def parse_hull(output: str) -> tuple[fractions.Fraction, fractions.Fraction] | None:
    m = re.search(r"real root of F in \[([0-9.eE+-]+),\s*([0-9.eE+-]+)\]", output)
    if not m:
        return None
    return fractions.Fraction(m.group(1)), fractions.Fraction(m.group(2))


def fast_approx_f(s_val: arb, r3: list[int], gl_n: int, u_mult: int) -> arb:
    """Fast uncertified high-precision approximation used ONLY for secant warm-up before rigorous Arb certification."""
    ctx.prec = 320
    PI = arb.pi()
    ev = IndependentZnS2Evaluator([3, 17], acb(s_val))
    s = acb(s_val)
    N = 85
    direct = acb(0)
    for n in range(1, N + 1):
        if n % 4 == 0:
            coeff = r3[n // 4] * ev.vt_at(n // 4)
        elif n % 8 == 3:
            coeff = -acb(r3[n]) * ev.W[n % ev.q] / 2
        else:
            continue
        direct += coeff * ((PI * n) ** (-s)) * acb(PI * n).gamma_upper(s)
    c_true = PI / (16 * ev.q * ev.q)
    U = (arb(u_mult) / c_true).mid()
    gl = [arb.legendre_p_root(gl_n, k, weight=True) for k in range(gl_n)]
    small = acb(0)
    u1 = arb(1)
    while u1 < U:
        u2 = u1 * 2
        if not (u2 < U):
            u2 = U
        m, h = (u1 + u2) / 2, (u2 - u1) / 2
        for xk, wk in gl:
            u = acb(m + h * xk)
            small += h * wk * (-(s + 1) * u.log()).exp() * (ev.theta(1 / u) - ev.C * (u ** arb("1.5")))
        u1 = u2
    lam = direct + small + ev.C / (s - arb("1.5"))
    return (lam * (PI ** s) * s.rgamma()).real.mid()


def find_true_root_z2(r3: list[int]) -> tuple[arb, arb]:
    """Locate true root sigma_0 of F_chi(s) for ZnS T={2,3,17} via fast secant steps + rigorous 320-bit Arb sign bracket."""
    ctx.prec = 320
    x0, f0 = arb("1.93"), arb("-0.021792044827471921982702556")
    x1, f1 = arb("1.96"), arb("0.011194666920453610078301503")
    s_prev = (x0 - f0 * (x1 - x0) / (f1 - f0)).mid()
    v_prev = fast_approx_f(s_prev, r3, gl_n=20, u_mult=50)
    s_curr = (s_prev + arb("1e-5")).mid()
    v_curr = fast_approx_f(s_curr, r3, gl_n=20, u_mult=50)
    for gl_n, u_mult in ((20, 60), (28, 100), (36, 150), (44, 180), (48, 180), (48, 180)):
        slope = (v_curr - v_prev) / (s_curr - s_prev)
        s_next = (s_curr - v_curr / slope).mid()
        v_next = fast_approx_f(s_next, r3, gl_n=gl_n, u_mult=u_mult)
        s_prev, v_prev = s_curr, v_curr
        s_curr, v_curr = s_next, v_next
        if abs(v_curr) < arb("1e-45"):
            break

    delta = arb("1e-39")
    s_lo = (s_curr - delta).mid()
    s_hi = (s_curr + delta).mid()
    # Full rigorous certified 320-bit evaluations at s_lo and s_hi!
    f_lo = IndependentZnS2Evaluator([3, 17], acb(s_lo)).evaluate("1.0", r3, gl_nodes=48)["val"].real
    f_hi = IndependentZnS2Evaluator([3, 17], acb(s_hi)).evaluate("1.0", r3, gl_nodes=48)["val"].real
    assert f_lo < 0 and f_hi > 0, f"Root bracket failed: f_lo={f_lo}, f_hi={f_hi}"
    return s_lo, s_hi


def stageB2_formula_eval(odd_primes: list[int], s_str: str, t0_str: str, U_str: str, N: int, gl_n: int,
                         prec: int, r3: list[int], delta_c_re: arb | None = None, c_rad: arb | None = None) -> dict:
    """Clean-room evaluator of the Stage-B2 Mellin+GL formula at specified parameters for red-team certificate generation."""
    ctx.prec = prec
    PI = arb.pi()
    I = acb(0, 1)
    s = acb(arb(s_str))
    sig_l, sig_u = s.real.lower(), s.real.upper()
    q = math.prod(odd_primes) if odd_primes else 1
    L = 1
    while pow(4, L, q) != 1 % q:
        L += 1
    M = 4 * q

    def leg(a: int, p: int) -> int:
        a %= p
        return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)

    Wq = []
    for r in range(q):
        w = acb(1)
        for p in odd_primes:
            if r % p == 0:
                w *= acb(-1)
            else:
                xp = acb(p) ** (-2 * s)
                w *= acb(-1) + 2 * (1 - leg(-r, p) * xp) / ((1 - xp) * (1 - p * xp))
        Wq.append(w)

    D4 = 1 - acb(4) ** (-L * s)
    Vt = [acb(0)] * M
    for r in range(M):
        if r % 2 == 1:
            Vt[r] = sum((acb(4) ** (-(i + 1) * s) * Wq[(pow(4, i + 2, q) * r) % q] for i in range(L)), acb(0)) / D4
        elif r % 4 == 2:
            Vt[r] = -sum((acb(4) ** (-i * s) * Wq[(pow(4, i + 1, q) * r) % q] for i in range(L)), acb(0)) / D4

    ex = [(2 * PI * I * acb(k) / M).exp() for k in range(M)]
    Vh = [sum((Vt[r] * ex[(-c * r) % M] for r in range(M)), acb(0)) / M for c in range(M)]
    Wh = [sum((Wq[r] * ex[(-4 * a * r) % M] for r in range(q)), acb(0)) / q for a in range(q)]
    SA = (sum((abs(v) for v in Vh), arb(0)) + sum((abs(w) for w in Wh), arb(0)) / 2).upper()
    Wmax = arb(0)
    for v in Vt:
        if abs(v).upper() > Wmax:
            Wmax = abs(v).upper()
    for w in Wq:
        if (abs(w) / 2).upper() > Wmax:
            Wmax = (abs(w) / 2).upper()

    c3 = [0] * M
    for x in range(M):
        for y in range(M):
            for z in range(M):
                c3[(x * x + y * y + z * z) % M] += 1
    cq = [0] * q
    for x in range(q):
        for y in range(q):
            for z in range(q):
                cq[(x * x + y * y + z * z) % q] += 1
    C_true = (sum((Vt[r] * c3[r] for r in range(M)), acb(0)) / (M ** 3)
              - sum((Wq[r] * cq[r] for r in range(q)), acb(0)) / (2 * (q ** 3))) / 8

    if delta_c_re is not None and c_rad is not None:
        c_mid_shifted = (C_true.real + delta_c_re).mid()
        C_stored = acb(arb(c_mid_shifted, c_rad), C_true.imag)
        assert C_stored.real.contains(C_true.real), "C_stored must genuinely contain C_true!"
        assert C_stored.real.rad() <= abs(C_stored.real.mid()) * (arb(2) ** -30), "C_stored must pass tight(REL_ERR)!"
        C_eval = acb(c_mid_shifted, C_true.imag.mid())
    else:
        C_stored = C_true
        C_eval = C_true

    t0 = arb(t0_str)
    direct = acb(0)
    for n in range(1, N + 1):
        if n % 4 == 0:
            c_ = r3[n // 4] * Vt[(n // 4) % M]
        elif n % 8 == 3:
            c_ = -r3[n] * Wq[n % q] / 2
        else:
            continue
        direct += c_ * ((PI * n) ** (-s)) * acb(PI * n * t0).gamma_upper(s)

    ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
    t0_pow = max((t0 ** (sig_l - 1)).upper(), (t0 ** (sig_u - 1)).upper())
    TAIL_D = Wmax * 108 / PI * t0_pow * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)

    c2 = PI / (64 * q * q)
    U = arb(U_str)
    GL = [arb.legendre_p_root(gl_n, k, weight=True) for k in range(gl_n)]
    small = acb(0)
    QERR = arb(0)
    u1 = 1 / t0
    nseg = 0
    while u1 < U:
        u2 = u1 * 2
        if not (u2 < U):
            u2 = U
        h = (u2 - u1) / 2
        m = (u2 + u1) / 2
        for xk, wk in GL:
            u = m + h * xk
            th_val = acb(0)
            t_arg = 1 / acb(u)
            for c_idx in range(M):
                th_val += Vh[c_idx] * (acb(0).modular_theta(acb(c_idx) / (2 * q) + 4 * I * t_arg)[2] ** 3)
            for a_idx in range(q):
                th_val -= Wh[a_idx] * (acb(0).modular_theta(acb(8 * a_idx) / q + 4 * I * t_arg)[1] ** 3) / 2
            small += h * wk * (-(s + 1) * acb(u).log()).exp() * (th_val - C_eval * (acb(u) ** arb("1.5")))
        rez = (m - arb(17) / 8 * h).lower()
        absz = (m + arb(17) / 8 * h).upper()
        a1 = (PI / (c2 * rez)).sqrt() / 2
        den = 1 - (-3 * c2 * rez).exp()
        a2 = (-c2 * rez).exp() / den if den > 0 else a1
        E = a2 if (a2.is_finite() and a2 < a1) else a1
        rez_pow = max((rez ** (-sig_l - 1)).upper(), (rez ** (-sig_u - 1)).upper())
        Mb = rez_pow * SA * (absz ** arb("1.5")) * E * arb("0.75") * (1 + 2 * E) ** 2
        QERR += arb(64) / 15 * Mb * (arb(4) ** (-2 * (gl_n - 1))) / 15 * h.upper()
        u1 = u2
        nseg += 1

    QERR_up = QERR.upper()
    TAIL_U = SA * 38 / c2 * (-c2 * U).exp()
    lam_point = direct + small + C_eval * (t0 ** (s - arb("1.5"))) / (s - arb("1.5"))
    err_tot = (QERR_up + TAIL_D + TAIL_U).upper()
    lam_honest = lam_point + acb(arb(0, err_tot), arb(0, err_tot))
    scale_val = (PI ** s) * s.rgamma()
    val_honest = lam_honest * scale_val
    val_point = lam_point * scale_val

    return {
        "row_honest": {
            "s": [s.real.str(30), "0"],
            "value_re": val_honest.real.str(25, radius=True),
            "value_im": val_honest.imag.str(25, radius=True),
            "sign_re": 1 if val_honest.real > 0 else (-1 if val_honest.real < 0 else 0),
            "seconds": 1.0,
            "t0": t0.str(60, radius=False),
            "N": N,
            "U": U.str(5),
            "U_exact": U_str,
            "segments": nseg,
            "TAIL_D": TAIL_D.str(20),
            "TAIL_U": TAIL_U.str(20),
            "Wmax": Wmax.str(8),
            "sum_abs_What": SA.str(8),
            "QERR": QERR_up.str(20),
            "GLn": gl_n,
            "L": L,
            "C_polar_re": C_stored.real.str(40, radius=True),
            "C_polar_im": C_stored.imag.str(40, radius=True),
        },
        "val_point": val_point,
        "val_honest": val_honest,
        "C_true_str": C_true.real.str(40, radius=True),
        "err_scaled": (err_tot * scale_val.real.upper()).upper(),
    }


def main():
    t0_wall = time.time()
    r3 = sum_three_squares_counts(500)
    z2 = json.load(open("experiments/PINCE/PB/B/Z2_zns_2_3_17.json"))

    print("1. Locating certified true root sigma_0 of F_chi(s) for ZnS T={2,3,17}...", flush=True)
    s_lo, s_hi = find_true_root_z2(r3)
    sig0_lo_f = fractions.Fraction(s_lo.str(45, radius=False))
    sig0_hi_f = fractions.Fraction(s_hi.str(45, radius=False))
    print(f"   Certified sigma_0 in [{s_lo.str(42, radius=False)}, {s_hi.str(42, radius=False)}] [{time.time()-t0_wall:.1f}s]", flush=True)

    results = []

    def record(name: str, cert_obj: dict, cli_extra: list[str] | None, target_desc: str):
        path = os.path.join(OUT_DIR, name)
        with open(path, "w") as f:
            json.dump(cert_obj, f, indent=1)
        rc, out = run_checker(path, cli_extra)
        hull = parse_hull(out)
        contains_root = None
        if hull is not None:
            if hull[0] <= sig0_lo_f and sig0_hi_f <= hull[1]:
                contains_root = True
            elif hull[1] < sig0_lo_f or hull[0] > sig0_hi_f:
                contains_root = False
            else:
                contains_root = "straddles_bound"
        row_res = {
            "file": name,
            "cli_extra": cli_extra or [],
            "rc": rc,
            "verdict": "ACCEPT" if rc == 0 else "REFUSE",
            "contains_true_root": contains_root,
            "output": out,
            "target": target_desc,
        }
        results.append(row_res)
        print(f"  [{row_res['verdict']} rc={rc}] {name} (contains_sigma0={contains_root})\n    -> {out.splitlines()[0]} | {out.splitlines()[-1]}", flush=True)

    print("\n2. Generating & testing adversarial two-adic wrong certificates...", flush=True)

    # --- WC1: Rootless T=[2], q=1, L=1 at extreme boundary GLn=1, N=1, c2*U = 1.03 ---
    e1_a = stageB2_formula_eval([], "1.80", "2.0", "21.0", 1, 1, 256, r3)
    e1_b = stageB2_formula_eval([], "2.20", "2.0", "21.0", 1, 1, 256, r3)
    wc1 = {
        "crystal": "zns", "T": [2], "q": 1, "prec": 256,
        "controls": {
            "C-fourier": {"max_abs_diff": "0", "ok": True},
            "C-polar": [{"s": "1.80", "gauss": e1_a["row_honest"]["C_polar_re"], "mean": e1_a["row_honest"]["C_polar_re"], "ok": True}],
        },
        "values": [e1_a["row_honest"], e1_b["row_honest"]],
    }
    record("wc1_false_bracket_T2_rootless_q1_GLn1_c2U_boundary.json", wc1, None,
           "Rootless T=[2] (q=1, L=1, F_chi<0 everywhere) at boundary N=1, GLn=1, c2*U=1.03 with honest Stage-B2 Arb balls")

    # --- WC2: Above true root (s_a = sigma_0 + 1e-34 > sigma_0), honest 128-bit Stage-B2 + B4-F4 prec=4096 inflation ---
    s_above_34 = (s_hi + arb("1e-34")).str(36, radius=False)
    e2_a = stageB2_formula_eval([3, 17], s_above_34, "1.0", "8477941.902991766", 72, 40, 128, r3)
    wc2 = copy.deepcopy(z2)
    wc2["prec"] = 4096
    wc2["controls"]["C-fourier"]["max_abs_diff"] = "0"
    wc2["values"][0] = e2_a["row_honest"]
    record("wc2_false_bracket_above_root_honest_prec128_inflated_4096.json", wc2, None,
           "False bracket [sigma_0 + 1e-34, 1.96] evaluated honestly at prec=128 then inflated to prec=4096 (B4-F4)")

    # --- WC3: Boundary-touching two-adic s balls strictly above sigma_0 ([1.955 - 2^-93 +/- 2^-93] and [1.955 + 2^-93 +/- 2^-93]) ---
    ctx.prec = 256
    rad93 = arb(2) ** -93
    s_touch_a = arb(arb("1.955") - rad93, rad93).str(40, radius=True)
    s_touch_b = arb(arb("1.955") + rad93, rad93).str(40, radius=True)
    wc3 = copy.deepcopy(z2)
    wc3["values"][0]["s"][0] = s_touch_a
    wc3["values"][1]["s"][0] = s_touch_b
    record("wc3_false_bracket_touching_s_balls_above_root.json", wc3, None,
           "False bracket above sigma_0 with boundary-touching s balls at s=1.955 within REL_S = 2^-90")

    # --- WC4: Two-adic pole-crossing attempt at s_a = 1.5 + 1e-35 (outward lower endpoint crosses the s=3/2 simple pole!) ---
    wc4 = copy.deepcopy(z2)
    wc4["values"][0]["s"][0] = "1.50000000000000000000000000000000001"
    record("wc4_false_bracket_near_pole_1p5_outward_crosses_pole.json", wc4, None,
           "Two-adic pole-straddling attempt: Re s_a = 1.5 + 1e-35 > 3/2 whose 36-digit outward hull steps below the s=3/2 pole")

    # --- WC5: False bracket [sigma_0 + 1e-13, 1.96] exploiting C_polar_re REL_ERR = 2^-30 radius omitted from need (pb_check.py:161,268,316) ---
    ctx.prec = 256
    s_above_13 = (s_hi + arb("1e-13")).str(30, radius=False)
    shifted_13 = stageB2_formula_eval([3, 17], s_above_13, "1.0", "8477941.902991766", 72, 40, 256, r3,
                                      delta_c_re=arb("-3.0e-11"), c_rad=arb("3.5e-11"))
    row_wc5 = copy.deepcopy(shifted_13["row_honest"])
    vr_wc5 = (shifted_13["err_scaled"] * 2).upper()
    v_pt_re = shifted_13["val_point"].real.mid()
    assert v_pt_re < 0, f"Expected negative shifted formula value at sigma_0+1e-13, got {v_pt_re}"
    row_wc5["value_re"] = arb(v_pt_re, vr_wc5).str(30, radius=True)
    row_wc5["sign_re"] = -1
    wc5 = copy.deepcopy(z2)
    wc5["controls"]["C-polar"][0] = {
        "s": s_above_13[:12],
        "gauss": row_wc5["C_polar_re"],
        "mean": shifted_13["C_true_str"],
        "ok": True,
    }
    wc5["values"][0] = row_wc5
    record("wc5_false_bracket_Cpolar_REL_ERR_shift_unpropagated_radius.json", wc5, None,
           "FALSE BRACKET [sigma_0 + 1e-13, 1.96]: true C_polar_re ball (rad 3.5e-11 < 2^-30|C|) + exact Stage-B2 formula at mid(C_polar_re), exploiting pb_check.py:316 omitting rad(C_polar_re) from need")

    # --- WC6: Two-adic T=[2.0, 3, 17] float 2.0 bypasses is_int (pb_check.py:129-131) ---
    wc6 = copy.deepcopy(z2)
    wc6["T"] = [2.0, 3, 17]
    record("wc6_M_T_float_2p0_accepted.json", wc6, None,
           "Two-adic schema bypass: T = [2.0, 3, 17] (float 2.0 matches '2 in T' and is stripped by 'p != 2' before is_int check)")

    # --- WC7: Two-adic controls['C-polar'] accepts non-numeric / infinite / contradictory ASCII strings (pb_check.py:140-144) ---
    wc7 = copy.deepcopy(z2)
    wc7["controls"]["C-polar"] = [{"s": "NOT_A_NUMBER", "gauss": "inf", "mean": "-999999.0", "ok": True}]
    record("wc7_M_Cpolar_control_nonnumeric_inf_accepted.json", wc7, None,
           "Two-adic C-polar control accepts non-numeric s='NOT_A_NUMBER', gauss='inf', contradictory mean='-999999.0'")

    # --- WC8: Two-adic C_polar_im accepts [-1e200 +/- 2e200] ball on selected bracket points (pb_check.py:161, 268, 316) ---
    wc8 = copy.deepcopy(z2)
    for r in wc8["values"]:
        r["C_polar_im"] = "[-1e200 +/- 2e200]"
    record("wc8_M_Cpolar_im_1e200_radius_accepted.json", wc8, None,
           "Two-adic selected rows accept C_polar_im = '[-1e200 +/- 2e200]' (not checked with tight(), radius not propagated)")

    # --- WC9: Two-adic 4-arg unselected row bypasses L = ord_q(4), C_polar overlap, and Re s > 3/2 pole check (pb_check.py:157-178, 265-269) ---
    wc9 = copy.deepcopy(z2)
    bad_row = copy.deepcopy(z2["values"][0])
    bad_row["s"] = ["0.500000000000000000000000000000", "0"]
    bad_row["L"] = -999999
    bad_row["C_polar_re"] = "999999.0"
    bad_row["C_polar_im"] = "999999.0"
    bad_row["Wmax"] = "-50.0"
    wc9["values"].append(bad_row)
    record("wc9_M_4arg_unselected_invalid_L_Cpolar_domain_accepted.json", wc9, ["1.93", "1.96"],
           "Two-adic 4-arg mode accepts unselected row with Re s = 0.5 < 3/2, L = -999999, C_polar_re = 999999, C_polar_im = 999999")

    # 3. Non-regression checks on committed valid certificates and mutants
    print("\n3. Non-regression checks on Z2, Z1, B0, B1, B2 and mutants...", flush=True)
    valid_targets = [
        ("experiments/PINCE/PB/B/Z2_zns_2_3_17.json", []),
        ("experiments/PINCE/PB/B/Z1_zns_7_11_19.json", []),
        ("experiments/PINCE/PB/B/B0_cscl_11.json", []),
        ("experiments/PINCE/PB/B/B1_nacl_bracket.json", []),
        ("experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json", ["1.79", "1.815"]),
        ("experiments/PINCE/PB/B/B2_cscl_7_11_19.json", []),
    ]
    regression_valid = []
    for cert_p, args in valid_targets:
        rc, out = run_checker(cert_p, args)
        print(f"  VALID {os.path.basename(cert_p)} {' '.join(args)} -> rc={rc}: {out.splitlines()[-1]}", flush=True)
        assert rc == 0, f"Valid certificate refused: {cert_p}"
        regression_valid.append({"cert": cert_p, "args": args, "rc": rc, "output": out})

    z2_muts = sorted(glob.glob("experiments/PINCE/PB/B/mutants/Z2_*.json"))
    z1_muts = sorted(glob.glob("experiments/PINCE/PB/B/mutants/Z1_*.json"))
    all_muts = sorted(glob.glob("experiments/PINCE/PB/B/mutants/*.json"))
    mut_failures = []
    for mp in all_muts:
        rc, _ = run_checker(mp)
        if rc == 0:
            mut_failures.append(mp)
    print(f"  Mutants refused: Z2={len(z2_muts)}/{len(z2_muts)}, Z1={len(z1_muts)}/{len(z1_muts)}, ALL={len(all_muts)-len(mut_failures)}/{len(all_muts)}", flush=True)
    assert not mut_failures, f"Mutants unexpectedly accepted: {mut_failures}"

    sha_proc = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], capture_output=True, text=True)
    print(f"  SHA256SUMS check: rc={sha_proc.returncode} {sha_proc.stdout.strip()} {sha_proc.stderr.strip()}", flush=True)
    assert sha_proc.returncode == 0

    summary = {
        "sigma_0_bracket": [s_lo.str(45, radius=False), s_hi.str(45, radius=False)],
        "wrong_certs": results,
        "regression_valid": regression_valid,
        "mutants_checked": {
            "Z2_count": len(z2_muts),
            "Z1_count": len(z1_muts),
            "all_count": len(all_muts),
            "unexpected_accepts": mut_failures,
        },
        "sha256sums_rc": sha_proc.returncode,
        "elapsed_seconds": round(time.time() - t0_wall, 2),
    }
    with open("experiments/PINCE/PB/V2_agy_Z2/task4_redteam_and_regression.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nALL TASK 4 CHECKS COMPLETED in {summary['elapsed_seconds']}s.", flush=True)


if __name__ == "__main__":
    main()
