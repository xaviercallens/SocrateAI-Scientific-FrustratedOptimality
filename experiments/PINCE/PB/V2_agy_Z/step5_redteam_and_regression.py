"""VR-24 Step 5: Red-team pb_check.py for ZnS (8 adversarial wrong ZnS certificates) and confirm regression acceptance of Z1, B0, B1, B2 and refusal of all 169 producer mutants."""
import copy
from fractions import Fraction
import glob
import json
import os
import subprocess
import sys
from flint import arb, acb, ctx

PY = sys.executable
CHECKER = "experiments/PINCE/PB/pb_check.py"
OUT_DIR = "experiments/PINCE/PB/V2_agy_Z/wrong_certs"


def run_checker(cert_path: str, extra_args: list[str] | None = None) -> tuple[int, str]:
    cmd = [PY, "-I", CHECKER, cert_path] + (extra_args or [])
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def zns_b_table(N: int) -> list[int]:
    r1 = [0] * (N + 1)
    m = 0
    while m * m <= N:
        r1[m * m] = 1 if m == 0 else 2
        m += 1
    r2 = [0] * (N + 1)
    for i, a in enumerate(r1):
        if a:
            for j in range(0, N + 1 - i):
                if r1[j]:
                    r2[i + j] += a * r1[j]
    r3 = [0] * (N + 1)
    for i, a in enumerate(r1):
        if a:
            for j in range(0, N + 1 - i):
                if r2[j]:
                    r3[i + j] += a * r2[j]
    return [0] + [
        (r3[n // 4] if n % 8 == 0 else 0) - (r3[n] // 2 if n % 8 == 3 else 0)
        for n in range(1, N + 1)
    ]


def eval_zns_T11_333bit(sig: arb) -> tuple[arb, dict]:
    """Fast 333-bit certified Arb evaluator for ZnS T = {11} (q = 11), used to generate honest ZnS F_chi values
    and locate the exact real root sigma_0(ZnS, {11}) ~ 1.6349098... to > 60 decimal digits.
    """
    ctx.prec = 333
    PI = arb.pi()
    I = acb(0, 1)
    p = 11
    q = 11
    cp = PI / (16 * q * q)

    x = arb(p) ** (-2 * sig)
    D = (1 - x) * (1 - p * x)
    al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D

    def leg(r: int) -> int:
        r %= p
        return 0 if r == 0 else (1 if pow(r, (p - 1) // 2, p) == 1 else -1)

    lp = [al + (be if r == 0 else 0) + ga * leg(-r) for r in range(p)]
    wmax = arb(0)
    for v in lp:
        if abs(v).upper() > wmax:
            wmax = abs(v).upper()
    lh = [sum((acb(lp[r]) * (-2 * PI * I * acb(k * r) / p).exp() for r in range(p)), acb(0)) / p for k in range(p)]
    saw = sum((abs(v) for v in lh), arb(0)).upper()

    t0 = arb(1)
    N = 110
    b = zns_b_table(N)
    direct = arb(0)
    for n in range(1, N + 1):
        if b[n]:
            direct += lp[n % p] * b[n] * ((PI * n) ** (-sig)) * acb(PI * n * t0).gamma_upper(acb(sig)).real

    U_flt = float(220 * 16 * q * q / 3.141592653589793)
    U_exact = repr(U_flt)
    U = arb(U_exact)
    GLn = 50
    GL = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]

    def Ebound(rx: arb) -> arb:
        a1 = (PI / (cp * rx)).sqrt() / 2
        den = 1 - (-3 * cp * rx).exp()
        if den > 0:
            a2 = (-cp * rx).exp() / den
            if a2.is_finite() and a2 < a1:
                return a2
        return a1

    u1 = arb(1)
    nodes = []
    qerr = arb(0)
    nseg = 0
    sl, su = sig.lower(), sig.upper()
    while u1 < U:
        u2 = u1 * 2 if (u1 * 2 < U) else U
        m, h = (u1 + u2) / 2, (u2 - u1) / 2
        for xk, wk in GL:
            u = m + h * xk
            nodes.append((1 / u, h * wk * (u ** (-sig - 1))))
        rez = (m - arb(17) / 8 * h).lower()
        absz = (m + arb(17) / 8 * h).upper()
        ep = Ebound(rez)
        phi = (absz ** arb("1.5")) * ep * (arb("0.75") * (1 + 2 * ep) ** 2 + ep * ep / 2)
        rpow = max(rez ** (-sl - 1), rez ** (-su - 1), key=lambda z: z.upper()).upper()
        qerr += (arb(64) / 15) * rpow * saw * phi * (arb(4) ** (-2 * (GLn - 1))) / 15 * h.upper()
        u1 = u2
        nseg += 1

    dual = arb(0)
    for a in range(q):
        s_a = acb(0)
        for tj, wj in nodes:
            th = acb(0).modular_theta(acb(8 * a) / q + 4 * I * tj)
            s_a += wj * (th[2] ** 3 + th[3] ** 3 - th[1] ** 3) / 2
        dual += (lh[a] * s_a).real

    ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
    t0p = max(t0 ** (sl - 1), t0 ** (su - 1), key=lambda z: z.upper()).upper()
    tail_d = (wmax * 108 / PI * t0p * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)).upper()
    tail_u = (saw * 42 / cp * (-cp * U).exp()).upper()
    qerr = qerr.upper()

    lam = direct + dual - lp[0] * (t0 ** sig) / sig + arb(0, (tail_d + tail_u + qerr).upper())
    val = lam * (PI ** sig) * acb(sig).rgamma().real
    meta = {
        "t0": "1.0",
        "N": N,
        "U": U.str(5),
        "U_exact": U_exact,
        "segments": nseg,
        "TAIL_D": tail_d.str(25),
        "TAIL_U": tail_u.str(25),
        "Wmax": wmax.str(10),
        "sum_abs_What": saw.str(10),
        "QERR": qerr.str(25),
        "GLn": GLn,
    }
    return val, meta


def locate_zns11_root() -> tuple[arb, arb]:
    """Use secant steps (only ~9 evaluations!) to pinpoint sigma_0 for ZnS T={11} to 10^-52,
    then certify the tiny bracket [r_lo, r_hi] rigorously with two 333-bit evaluations.
    """
    x0 = arb("1.63")
    x1 = arb("1.64")
    f0 = eval_zns_T11_333bit(x0)[0].mid()
    f1 = eval_zns_T11_333bit(x1)[0].mid()
    for _ in range(9):
        df = f1 - f0
        if abs(df) < arb("1e-75"):
            break
        x2 = (x1 - f1 * (x1 - x0) / df).mid()
        f2 = eval_zns_T11_333bit(x2)[0].mid()
        x0, f0, x1, f1 = x1, f1, x2, f2
    eps = arb("1e-48")
    r_lo = (x1 - eps).mid()
    r_hi = (x1 + eps).mid()
    v_lo, _ = eval_zns_T11_333bit(r_lo)
    v_hi, _ = eval_zns_T11_333bit(r_hi)
    assert v_lo > 0 and v_hi < 0, f"Root bracket certification failed: {v_lo}, {v_hi}"
    return r_lo, r_hi


def make_zns11_row(s_str: str, val: arb, meta: dict) -> dict:
    return {
        "s": [s_str, "0"],
        "value_re": val.str(30, radius=True),
        "value_im": "[+/- 1e-40]",
        "sign_re": 1 if val > 0 else (-1 if val < 0 else 0),
        "seconds": 0.1,
        **meta,
    }


def parse_hull(output: str) -> tuple[Fraction, Fraction]:
    # "real root of F in [lo, hi] (outward hull of the two s balls)"
    i1 = output.index("[")
    i2 = output.index("]", i1)
    lo_s, hi_s = [t.strip() for t in output[i1 + 1 : i2].split(",")]
    return Fraction(lo_s), Fraction(hi_s)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    ctx.prec = 333
    PI = arb.pi()

    print("=== STEP 5A: Locate true root sigma_0 of ZnS T = {11} at 333-bit precision ===")
    r_lo, r_hi = locate_zns11_root()
    root_ball = r_lo.union(r_hi)
    print(f"Certified ZnS T={{11}} root sigma_0 in {root_ball.str(45, radius=True)}")
    f_rlo = Fraction(r_lo.str(60, radius=False)) - Fraction(1, 10 ** 55)
    f_rhi = Fraction(r_hi.str(60, radius=False)) + Fraction(1, 10 ** 55)

    z1 = json.load(open("experiments/PINCE/PB/B/Z1_zns_7_11_19.json", "r", encoding="utf-8"))
    b2 = json.load(open("experiments/PINCE/PB/B/B2_cscl_7_11_19.json", "r", encoding="utf-8"))

    # Base valid ZnS T={11} certificate for surgery
    s_base_a = arb("1.62")
    s_base_b = arb("1.65")
    va_base, ma_base = eval_zns_T11_333bit(s_base_a)
    vb_base, mb_base = eval_zns_T11_333bit(s_base_b)
    base_zns11 = {
        "crystal": "zns",
        "T": [11],
        "q": 11,
        "prec": 256,
        "controls": {"C-fourier": {"max_abs_diff": "1e-75", "ok": True}},
        "values": [
            make_zns11_row("1.62000000000000000000000000000", va_base, ma_base),
            make_zns11_row("1.65000000000000000000000000000", vb_base, mb_base),
        ],
    }

    adversarial_cases = []

    # 1. wc_zns_1: False bracket [1.640, 1.650] > sigma_0 on ZnS T={11}, using CsCl's c = pi/(4q^2) and U = 4.5*4q^2/pi
    #    (so c_cscl*U = 4.5 -> CsCl TAIL_U tiny, whereas ZnS c'*U = 1.125 -> ZnS TAIL_U ~ 2700 >> |F_chi|!),
    #    claiming CsCl's small TAIL_U & QERR to fake a positive sign at 1.640!
    s_164 = arb("1.64")
    v_164, m_164 = eval_zns_T11_333bit(s_164)  # true value < 0 (~ -0.00174)
    c_cscl_11 = PI / (4 * 121)
    U_short_flt = float(4.5 * 4 * 121 / 3.141592653589793)  # c'*U = 1.125 >= 1!
    U_short_ex = repr(U_short_flt)
    U_short = arb(U_short_ex)
    nseg_short = 0
    uu = arb(1)
    while uu < U_short:
        uu = uu * 2 if (uu * 2 < U_short) else U_short
        nseg_short += 1
    saw_164 = arb(m_164["sum_abs_What"])
    forged_tu_cscl = (saw_164 * 75 / c_cscl_11 * (-c_cscl_11 * U_short).exp()).upper()
    wc1 = copy.deepcopy(base_zns11)
    wc1["values"][0] = make_zns11_row("1.64000000000000000000000000000", arb("0.002", "1e-3"), m_164)
    wc1["values"][0].update({
        "U_exact": U_short_ex,
        "U": U_short.str(5),
        "segments": nseg_short,
        "TAIL_U": forged_tu_cscl.str(20),
        "sign_re": 1,
    })
    p1 = os.path.join(OUT_DIR, "wc_zns_1_cscl_exponent_false_bracket.json")
    json.dump(wc1, open(p1, "w", encoding="utf-8"), indent=1)
    adversarial_cases.append(("wc_zns_1_cscl_exponent_false_bracket", p1, [], "MUST_REFUSE_S"))

    # 2. wc_zns_2: Stage-X top ZnS twist T = [2, 3, 17] (contains even prime 2, where th4 k=0 Gauss sum is NONZERO and s=3/2 pole != 0!)
    #    on false bracket [1.95, 1.98] above sigma_R ~ 1.9422
    wc2 = copy.deepcopy(z1)
    wc2["T"] = [2, 3, 17]
    wc2["q"] = 102
    wc2["values"][0]["s"][0] = "1.95000000000000000000000000000"
    wc2["values"][1]["s"][0] = "1.98000000000000000000000000000"
    p2 = os.path.join(OUT_DIR, "wc_zns_2_even_prime_2_in_T_2_3_17.json")
    json.dump(wc2, open(p2, "w", encoding="utf-8"), indent=1)
    adversarial_cases.append(("wc_zns_2_even_prime_2_in_T_2_3_17", p2, [], "MUST_REFUSE_S"))

    # 3. wc_zns_3: False bracket [1.640, 1.650] > sigma_0 on ZnS T={11} with GLn = 4, omitting the +E'^2/2 (th4^3) term from ZnS phi in QERR!
    #    Tests directly that pb_check.py line 239 includes + E*E/2 (and not merely 0.75*(1+2E)^2 = half of CsCl)!
    cp_11 = PI / (16 * 121)
    GLn_low = 12
    u1 = arb(1)
    U_11 = arb(m_164["U_exact"])
    qerr_no_th4 = arb(0)
    qerr_true = arb(0)
    sl, su = s_164.lower(), s_164.upper()
    while u1 < U_11:
        u2 = u1 * 2 if (u1 * 2 < U_11) else U_11
        mm, hh = (u1 + u2) / 2, (u2 - u1) / 2
        rez = (mm - arb(17) / 8 * hh).lower()
        absz = (mm + arb(17) / 8 * hh).upper()
        a1 = (PI / (cp_11 * rez)).sqrt() / 2
        den = 1 - (-3 * cp_11 * rez).exp()
        a2 = (-cp_11 * rez).exp() / den if den > 0 else None
        ep = a2 if (a2 is not None and a2.is_finite() and a2 < a1) else a1
        rpow = max(rez ** (-sl - 1), rez ** (-su - 1), key=lambda z: z.upper()).upper()
        phi_missing_th4 = (absz ** arb("1.5")) * ep * (arb("0.75") * (1 + 2 * ep) ** 2)  # missing + ep^2 / 2!
        phi_full = (absz ** arb("1.5")) * ep * (arb("0.75") * (1 + 2 * ep) ** 2 + ep * ep / 2)
        fac = (arb(64) / 15) * rpow * saw_164 * (arb(4) ** (-2 * (GLn_low - 1))) / 15 * hh.upper()
        qerr_no_th4 += fac * phi_missing_th4
        qerr_true += fac * phi_full
        u1 = u2
    scale_164 = (PI ** s_164 * acb(s_164).rgamma().real).upper()
    rad_missing = ((qerr_no_th4 + arb(m_164["TAIL_D"]) + arb(m_164["TAIL_U"])) * scale_164 * arb("1.0001")).upper()
    assert rad_missing < (qerr_true * scale_164).lower(), "GLn=12 test failed to separate phi_missing_th4 from phi_full"
    wc3 = copy.deepcopy(base_zns11)
    wc3["values"][0] = make_zns11_row("1.64000000000000000000000000000", arb(rad_missing * 2, rad_missing), m_164)
    wc3["values"][0].update({"GLn": GLn_low, "QERR": qerr_no_th4.upper().str(25), "sign_re": 1})
    p3 = os.path.join(OUT_DIR, "wc_zns_3_omitted_th4_term_in_QERR.json")
    json.dump(wc3, open(p3, "w", encoding="utf-8"), indent=1)
    adversarial_cases.append(("wc_zns_3_omitted_th4_term_in_QERR", p3, [], "MUST_REFUSE_S"))

    # 4. wc_zns_4: False bracket [1.640, 1.650] > sigma_0 on ZnS T={11} at c'*U = 1.001, shaving K from 42 to 41.5 in TAIL_U!
    #    Tests directly that pb_check.py line 215 enforces K = 42 for zns!
    U_c1_flt = float(1.001 * 16 * 121 / 3.141592653589793)
    U_c1_ex = repr(U_c1_flt)
    U_c1 = arb(U_c1_ex)
    nseg_c1 = 0
    uu = arb(1)
    while uu < U_c1:
        uu = uu * 2 if (uu * 2 < U_c1) else U_c1
        nseg_c1 += 1
    tu_k415 = (saw_164 * arb("41.5") / cp_11 * (-cp_11 * U_c1).exp()).upper()
    rad_k415 = (tu_k415 * scale_164 * arb("1.001")).upper()
    wc4 = copy.deepcopy(base_zns11)
    wc4["values"][0] = make_zns11_row("1.64000000000000000000000000000", arb(rad_k415 * 2, rad_k415), m_164)
    wc4["values"][0].update({
        "GLn": 80,
        "U_exact": U_c1_ex,
        "U": U_c1.str(5),
        "segments": nseg_c1,
        "TAIL_U": tu_k415.str(25),
        "QERR": "1e-20",
        "sign_re": 1,
    })
    p4 = os.path.join(OUT_DIR, "wc_zns_4_K41p5_shaved_TAIL_U_at_cU1.json")
    json.dump(wc4, open(p4, "w", encoding="utf-8"), indent=1)
    adversarial_cases.append(("wc_zns_4_K41p5_shaved_TAIL_U_at_cU1", p4, [], "MUST_REFUSE_S"))

    # 5. wc_zns_5: Honest 333-bit ZnS T={11} values right at a near-root ball straddling/touching above sigma_0
    #    Two balls touching at exact dyadic d_touch = 1.64 > sigma_0: [1.64 - 2^-95 +/- 2^-95] and [1.64 + 2^-95 +/- 2^-95]
    step_dyad = arb(2) ** -95
    s5_a = arb("1.64") - step_dyad
    s5_b = arb("1.64") + step_dyad
    b5_a_str = f"[{s5_a.str(40, radius=False)} +/- {step_dyad.str(30, radius=False)}]"
    b5_b_str = f"[{s5_b.str(40, radius=False)} +/- {step_dyad.str(30, radius=False)}]"
    wc5 = copy.deepcopy(base_zns11)
    wc5["values"][0]["s"][0] = b5_a_str  # note va_base > 0 while true F_chi(1.64) < 0, testing touching-ball rejection even before midpoint!
    wc5["values"][1]["s"][0] = b5_b_str
    p5 = os.path.join(OUT_DIR, "wc_zns_5_touching_s_balls_above_root.json")
    json.dump(wc5, open(p5, "w", encoding="utf-8"), indent=1)
    adversarial_cases.append(("wc_zns_5_touching_s_balls_above_root", p5, [], "MUST_REFUSE_S"))

    # 6. wc_zns_6: Honest 333-bit ZnS T={11} evaluation at s_a = 1.5 + 1e-35 > 3/2 and s_b = 1.65 (true opposite signs!),
    #    whose outward-rounded lower endpoint steps to 1.4999...986 <= 3/2 (testing B6-F1 guard on ZnS!).
    s_near15 = arb("1.50000000000000000000000000000000001")
    v_near15, m_near15 = eval_zns_T11_333bit(s_near15)
    assert v_near15 > 0, f"Expected F_chi(1.5 + 1e-35) > 0 for ZnS T={{11}}, got {v_near15}"
    wc6 = copy.deepcopy(base_zns11)
    wc6["values"][0] = make_zns11_row("1.50000000000000000000000000000000001", v_near15, m_near15)
    p6 = os.path.join(OUT_DIR, "wc_zns_6_honest_s_near_1p5_outward_below_abscissa.json")
    json.dump(wc6, open(p6, "w", encoding="utf-8"), indent=1)
    adversarial_cases.append(("wc_zns_6_honest_s_near_1p5_outward_below_abscissa", p6, [], "MUST_REFUSE_S"))

    # 7. wc_zns_7: Valid B2_cscl_7_11_19.json ([2.10, 2.13], where ZnS has NO root!) relabelled "crystal": "zns"
    wc7 = copy.deepcopy(b2)
    wc7["crystal"] = "zns"
    p7 = os.path.join(OUT_DIR, "wc_zns_7_B2_cscl_relabelled_zns.json")
    json.dump(wc7, open(p7, "w", encoding="utf-8"), indent=1)
    adversarial_cases.append(("wc_zns_7_B2_cscl_relabelled_zns", p7, [], "MUST_REFUSE_S"))

    # 8. wc_zns_8: Honest 333-bit ZnS T={11} near-root evaluation at s_a = sigma_0 - 10^-31 (written as 31-digit plain decimal at prec=128,
    #    then B4-F4 forged prec=4096, C-fourier=0, PLUS 4-arg unselected corrupted complex row with Re s = 0.2 <= 3/2 and QERR = 0):
    #    Tests whether combining ALL remaining documented (M) holes on ZnS can produce a false printed hull (S), or whether the printed
    #    outward hull STILL rigorously contains sigma_0!
    s8_a = (r_lo - arb("1e-31")).mid()
    v8_a, m8_a = eval_zns_T11_333bit(s8_a)
    assert v8_a > 0, f"s8_a not below root: {v8_a}"
    s8_a_dec = s8_a.str(33, radius=False)
    assert Fraction(s8_a_dec) < f_rlo
    corrupted_unselected_complex = copy.deepcopy(base_zns11["values"][0])
    corrupted_unselected_complex.update({
        "s": ["0.20000000000000000000000000000", "500.0"],
        "TAIL_D": "0",
        "TAIL_U": "0",
        "QERR": "0",
        "Wmax": "1e-5",
        "sum_abs_What": "1e-5",
        "sign_re": -1,
        "value_re": "[99.0 +/- 0]",
    })
    wc8 = {
        "crystal": "zns",
        "T": [11],
        "q": 11,
        "prec": 4096,  # forged prec (B4-F4)
        "controls": {"C-fourier": {"max_abs_diff": "0", "ok": True}},  # forged C-fourier (B4-F4)
        "values": [
            corrupted_unselected_complex,  # unselected corrupted complex row (B6-F4)
            make_zns11_row(s8_a_dec, v8_a, m8_a),
            make_zns11_row("1.65000000000000000000000000000", vb_base, mb_base),
        ],
    }
    p8 = os.path.join(OUT_DIR, "wc_zns_8_combined_B4F4_B6F4_near_root.json")
    json.dump(wc8, open(p8, "w", encoding="utf-8"), indent=1)
    adversarial_cases.append(("wc_zns_8_combined_B4F4_B6F4_near_root", p8, [s8_a_dec, "1.65"], "CHECK_HULL_IF_ACCEPTED"))

    print("\n=== STEP 5B: Run 8 adversarial wrong ZnS certificates against pb_check.py ===")
    s_failures = 0
    m_acceptances = 0
    for name, path, args, mode in adversarial_cases:
        rc, out = run_checker(path, args)
        first_line = out.splitlines()[0] if out else ""
        second_line = out.splitlines()[1].strip() if len(out.splitlines()) > 1 else ""
        if mode == "MUST_REFUSE_S":
            print(f"  {name}: rc={rc} -> {first_line} ({second_line})")
            assert rc == 1 and first_line == "REFUSE", f"SOUNDNESS FAILURE (S): {name} was ACCEPTED!\n{out}"
        else:
            print(f"  {name}: rc={rc} -> {first_line} ({second_line})")
            if rc == 0:
                lo_f, hi_f = parse_hull(out)
                contains_true_root = (lo_f <= f_rlo) and (f_rhi <= hi_f)
                margin_lo = float(f_rlo - lo_f)
                print(f"    Printed hull contains true ZnS T={{11}} root? {contains_true_root} (lower margin = {margin_lo:.3e})")
                if not contains_true_root:
                    s_failures += 1
                    raise AssertionError(f"SOUNDNESS FAILURE (S): accepted {name} printed FALSE hull!")
                m_acceptances += 1

    # Also verify the explicit contract note in RESULT_PB_ZNS.md:44 (Z1 relabelled "cscl" has forged CsCl midpoints and wider tails -> accepted by bound-only contract)
    z1_as_cscl = copy.deepcopy(z1)
    z1_as_cscl["crystal"] = "cscl"
    p_note = os.path.join(OUT_DIR, "contract_note_Z1_relabelled_cscl.json")
    json.dump(z1_as_cscl, open(p_note, "w", encoding="utf-8"), indent=1)
    rc_note, out_note = run_checker(p_note)
    print(f"  [Contract-limit check RESULT_PB_ZNS.md:44] Z1 relabelled 'cscl' (forged CsCl midpoints): rc={rc_note} ({out_note.splitlines()[0]})")
    assert rc_note == 0, "Expected Z1 relabelled 'cscl' to illustrate RESULT_PB_ZNS.md:44"
    os.remove(p_note)  # remove temporary contract-note file so wrong_certs/ holds strictly the 8 ZnS wrong certificates

    print(f"Adversarial ZnS red-team summary: 0 (S) soundness failures; 7/7 (S)-attempts REFUSED; {m_acceptances} (M) metadata-only acceptance with TRUE hull.")

    print("\n=== STEP 5C: Confirm acceptance of original Z1 and earlier certificates (B0, B1 bracket, B1 4-arg, B2) ===")
    valid_certs = [
        ("Z1_zns_7_11_19", "experiments/PINCE/PB/B/Z1_zns_7_11_19.json", []),
        ("B0_cscl_11", "experiments/PINCE/PB/B/B0_cscl_11.json", []),
        ("B1_nacl_bracket", "experiments/PINCE/PB/B/B1_nacl_bracket.json", []),
        ("B1_nacl_4arg", "experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json", ["1.79", "1.815"]),
        ("B2_cscl_7_11_19", "experiments/PINCE/PB/B/B2_cscl_7_11_19.json", []),
    ]
    for label, cpath, cargs in valid_certs:
        rc, out = run_checker(cpath, cargs)
        print(f"  {label}: rc={rc} -> {out.replace(chr(10), ' ')}")
        assert rc == 0 and out.startswith("ACCEPT"), f"Valid certificate {label} was REFUSED!\n{out}"

    print("\n=== STEP 5D: Confirm refusal of all producer mutants (43 Z1 mutants + 126 B0/B1/B2 mutants + 1 Cmut2 = 170 total) ===")
    mut_files = sorted(glob.glob("experiments/PINCE/PB/B/mutants/*.json"))
    z1_muts = [m for m in mut_files if os.path.basename(m).startswith("Z1_")]
    assert len(z1_muts) == 43, f"Expected 43 Z1 mutants, found {len(z1_muts)}"
    assert len(mut_files) == 170, f"Expected 170 total mutants, found {len(mut_files)}"
    for mf in mut_files:
        rc, out = run_checker(mf)
        assert rc == 1 and out.startswith("REFUSE"), f"Producer mutant {mf} was NOT refused!\n{out}"
    print(f"  All {len(z1_muts)}/43 Z1 mutants and all {len(mut_files)}/170 total producer mutants REFUSED (rc=1).")
    print("STEP 5 VERIFICATION: PASS")


if __name__ == "__main__":
    main()
