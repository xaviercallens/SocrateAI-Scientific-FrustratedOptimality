"""VR-23 Sixth Pass (V2_agy_B6) — Tasks 1 & 2 independent audit script.
Tests:
  1) Contract soundness, pb_stageB.py input-ball containment in stored decimal s-ball and checker _sig ball,
     and exact rational verification (fractions.Fraction) of outward() rounding across adversarial edge cases.
  2) Re-running all fifth-pass wrong certificates (V2_agy_B5/wrong_certs/wc1..wc8) in both intended CLI modes
     and 2-arg mode, plus V2_agy_B5/valid_refused/valid_17points_4arg_refused.json, checking in exact rational
     arithmetic whether every accepted printed hull contains a true root of F_chi.
"""
import json
import os
import re
import subprocess
import sys
from fractions import Fraction
from flint import arb, acb, ctx

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PY = sys.executable
PB_CHECK = os.path.join(ROOT, "pb_check.py")
PB_STAGEB = os.path.join(ROOT, "pb_stageB.py")
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

RE_HULL = re.compile(r"real root of F in \[([^\],]+), ([^\]]+)\]")
DEC = r"[-+]?[0-9]+(?:\.[0-9]+)?(?:e[-+]?[0-9]+)?"
UDEC = r"[0-9]+(?:\.[0-9]+)?(?:e[-+]?[0-9]+)?"
RE_BALL = re.compile(rf"\[({DEC}) \+/- ({UDEC})\]")


def json_s_interval_exact(s_str: str) -> tuple[Fraction, Fraction]:
    """Exact rational interval [lo, hi] represented by a decimal or '[mid +/- rad]' string."""
    m = RE_BALL.fullmatch(s_str)
    if m:
        mid = Fraction(m.group(1))
        rad = Fraction(m.group(2))
        return mid - rad, mid + rad
    val = Fraction(s_str)
    return val, val


def arb_interval_exact(x: arb) -> tuple[Fraction, Fraction]:
    """Exact rational interval [mid - rad, mid + rad] of a finite FLINT arb ball via man_exp()."""
    assert x.is_finite()
    mm, me = x.mid().man_exp()
    rm, re_ = x.rad().man_exp()
    mid_q = Fraction(int(mm)) * (Fraction(2) ** int(me))
    rad_q = Fraction(int(rm)) * (Fraction(2) ** int(re_))
    return mid_q - rad_q, mid_q + rad_q


def outward_copy(x: arb, down: bool) -> str:
    """Exact replica of pb_check.py:260-267 outward()."""
    y, step = x, abs(x) * arb(10) ** -34
    for _ in range(4):
        t = y.str(36, radius=False)
        if (arb(t) <= x) if down else (arb(t) >= x):
            return t
        y = y - step if down else y + step
    raise RuntimeError("cannot round the bracket outward")


# Independent 333-bit evaluator for CsCl T={11} to certify sigma_0 independently of pb_stageB.py
def eval_cscl_11_independent(sigma_arb: arb) -> arb:
    old_prec = ctx.prec
    ctx.prec = 333
    try:
        pi = arb.pi()
        I = acb(0, 1)
        s = acb(sigma_arb)
        p = 11
        x = acb(p) ** (-2 * s)
        D = (1 - x) * (1 - p * x)
        al = 1 + 2 * x * (p + 1 - p * x) / D
        be = -2 / D
        ga = -2 * x / D

        def leg11(a: int) -> int:
            a %= 11
            return 0 if a == 0 else (1 if pow(a, 5, 11) == 1 else -1)

        lp = [al + (be if r == 0 else 0) + ga * leg11(-r) for r in range(11)]
        lh = [sum((lp[r] * (-2 * pi * I * acb(k * r) / 11).exp() for r in range(11)), acb(0)) / 11 for k in range(11)]

        N = 120
        t0 = arb(1)
        U = arb(50000)
        GLn = 80
        # r3 table up to N
        r3 = [0] * (N + 1)
        for ix in range(-11, 12):
            for iy in range(-11, 12):
                for iz in range(-11, 12):
                    n = ix * ix + iy * iy + iz * iz
                    if n <= N:
                        r3[n] += 1
        b = [(r3[n // 4] if n % 4 == 0 else 0) - (r3[n] if n % 8 == 3 else 0) for n in range(N + 1)]

        direct = acb(0)
        for n in range(1, N + 1):
            if b[n] == 0:
                continue
            direct += lp[n % 11] * b[n] * (pi * n) ** (-s) * acb(pi * n * t0).gamma_upper(s)

        wmax = arb(0)
        for v in lp:
            uv = abs(v).upper()
            if uv > wmax:
                wmax = uv
        saw = sum((abs(v) for v in lh), arb(0)).upper()

        sig_l, sig_u = sigma_arb.lower(), sigma_arb.upper()
        ratio = (-pi * t0).exp() * (1 + arb(1) / N).sqrt()
        tail_d = (wmax * 108 / pi * arb(N + 1).sqrt() * (-pi * t0 * N).exp() / (1 - ratio)).upper()
        c = pi / (4 * 121)
        tail_u = (saw * 75 / c * (-c * U).exp()).upper()

        gl = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]
        u1 = arb(1)
        small = acb(0)
        qerr = arb(0)
        while u1 < U:
            u2 = U if u1 * 2 >= U else u1 * 2
            m = (u1 + u2) / 2
            h = (u2 - u1) / 2
            for xk, wk in gl:
                u = m + h * xk
                tau = [acb(8 * a) / 11 + 4 * I / acb(u) for a in range(11)]
                theta_val = acb(0)
                for a in range(11):
                    th = acb(0).modular_theta(tau[a])
                    theta_val += lh[a] * (th[2] ** 3 - th[1] ** 3)
                small += h * wk * (-(s + 1) * acb(u).log()).exp() * theta_val
            rez = (m - arb(17) / 8 * h).lower()
            absz = (m + arb(17) / 8 * h).upper()
            den = 1 - (-3 * c * rez).exp()
            a1 = (pi / (c * rez)).sqrt() / 2
            a2 = (-c * rez).exp() / den
            E = a2 if a2 < a1 else a1
            phi = arb("1.5") * (absz ** arb("1.5")) * E * (1 + 2 * E) ** 2
            r_pow = max((rez ** (-sig_l - 1)).upper(), (rez ** (-sig_u - 1)).upper())
            qerr += arb(64) / 15 * r_pow * saw * phi * (arb(4) ** (-2 * (GLn - 1))) / 15 * h.upper()
            u1 = u2

        err = (tail_d + tail_u + qerr.upper()).upper()
        lam = direct + small - lp[0] * (t0 ** s) / s + acb(arb(0, err), arb(0, err))
        val = lam * (pi ** s) * s.rgamma()
        return val.real
    finally:
        ctx.prec = old_prec


def run_check(args: list[str]) -> tuple[int, str]:
    p = subprocess.run([PY, "-I", PB_CHECK, *args], capture_output=True, text=True, timeout=120)
    out = (p.stdout + p.stderr).strip()
    return p.returncode, out


def main() -> None:
    print("=== TASK 1A: Certify CsCl T={11} root sigma_0 at 333-bit Arb precision ===")
    ctx.prec = 333
    lo = Fraction("1.882892453404397509424294841067323019803428000")
    hi = Fraction("1.882892453404397509424294841067323019803428005")
    v_lo = eval_cscl_11_independent(arb(str(float(lo))) if False else arb("1.882892453404397509424294841067323019803428000"))
    v_hi = eval_cscl_11_independent(arb("1.882892453404397509424294841067323019803428005"))
    print("  F_chi(lo) =", v_lo.str(30, radius=True), "positive?", bool(v_lo > 0))
    print("  F_chi(hi) =", v_hi.str(30, radius=True), "negative?", bool(v_hi < 0))
    assert v_lo > 0 and v_hi < 0
    # Exact rational enclosure of the two 333-bit evaluation balls
    lo_ball_l, lo_ball_u = arb_interval_exact(arb("1.882892453404397509424294841067323019803428000"))
    hi_ball_l, hi_ball_u = arb_interval_exact(arb("1.882892453404397509424294841067323019803428005"))
    assert lo_ball_u < hi_ball_l
    ROOT_CSCL11_LO = lo_ball_l
    ROOT_CSCL11_HI = hi_ball_u
    print("  Certified exact rational root bracket [ROOT_LO, ROOT_HI] width ~", float(ROOT_CSCL11_HI - ROOT_CSCL11_LO))

    # NaCl T={3,5,11,17,29} root enclosure certified by B/B1_nacl_bracket.json (verified in Pass 2):
    # stored s_0 = [1.79 +/- 3e-34], stored s_1 = [1.815 +/- 3e-34]
    ROOT_NACL_LO, _ = json_s_interval_exact("[1.79000000000000000000000000000 +/- 3e-34]")
    _, ROOT_NACL_HI = json_s_interval_exact("[1.81500000000000000000000000000 +/- 3e-34]")

    print("\n=== TASK 1B: pb_stageB.py input-ball -> stored decimal s-ball -> checker _sig containment ===")
    test_z_strings = [
        "1.873",
        "1.875",
        "2.10",
        "3",
        "1.882892453404397509424294841066",
        "1.88289245340439750942429484106732301980486354",
        "1.8730000000000000000000000000000000000001",
        "1.875000000000000000000000000000000000003",
        "9.99999999999999999999999999999999999",
        "10.00000000000000000000000000000000049",
        "1.50000000000000000000000000000000001",
    ]
    containment_trials = 0
    for stage_prec in (128, 256, 512, 4096):
        ctx.prec = stage_prec
        extra_balls = [arb(z) for z in test_z_strings] + [
            arb(1) + arb(2) ** -110 + arb(1),
            arb("[1.88 +/- 1e-25]"),
            arb("[2.10 +/- 1e-19]"),
        ]
        for s_in in extra_balls:
            in_lo, in_hi = arb_interval_exact(s_in)
            stored_str = s_in.str(30)
            dec_lo, dec_hi = json_s_interval_exact(stored_str)
            assert dec_lo <= in_lo and in_hi <= dec_hi, (
                f"Containment failed stage_prec={stage_prec}: s_in=[{in_lo},{in_hi}] not in stored {stored_str}"
            )
            for check_prec in (128, 256, 512, 4096):
                ctx.prec = check_prec
                sig_chk = arb(stored_str)
                chk_lo, chk_hi = arb_interval_exact(sig_chk)
                assert chk_lo <= dec_lo and dec_hi <= chk_hi, (
                    f"Checker arb() containment failed check_prec={check_prec}: {stored_str}"
                )
                out_lo = Fraction(outward_copy(sig_chk.lower(), True))
                out_hi = Fraction(outward_copy(sig_chk.upper(), False))
                assert out_lo <= chk_lo <= dec_lo <= in_lo <= in_hi <= dec_hi <= chk_hi <= out_hi
                containment_trials += 1
            ctx.prec = stage_prec
    print(f"  Verified {containment_trials} exact rational 4-stage inclusions:")
    print("  s_in (pb_stageB) <= I_JSON(s.str(30)) <= checker _sig <= [outward_lo, outward_hi] : 100% PASS")

    print("\n=== TASK 1C: Stress-test outward() across 2,000 adversarial endpoints & precisions ===")
    outward_trials = 0
    for prec in (128, 129, 200, 256, 512, 1024, 4096):
        ctx.prec = prec
        candidates = []
        for k in range(0, 30):
            base = arb(10) ** k if k > 0 else arb("1.5")
            for delta_exp in (-40, -38, -36, -35, -34, -33, -20):
                for sgn in (-1, 0, 1):
                    val = base + sgn * (base * arb(10) ** delta_exp)
                    if val > arb("1.5"):
                        candidates.append(val)
        for j in range(1, 40):
            candidates.append(arb("1.882892453404397509424294841067323019803428") + arb(j) * arb(10) ** -37)
        for c_ball in candidates:
            c_lo, c_hi = arb_interval_exact(c_ball)
            lo_arg = c_ball.lower()
            hi_arg = c_ball.upper()
            t_lo = outward_copy(lo_arg, True)
            t_hi = outward_copy(hi_arg, False)
            q_lo = Fraction(t_lo)
            q_hi = Fraction(t_hi)
            assert q_lo <= c_lo, f"outward down failed at prec={prec}: {q_lo} > {c_lo}"
            assert q_hi >= c_hi, f"outward up failed at prec={prec}: {q_hi} < {c_hi}"
            outward_trials += 1
    print(f"  Verified {outward_trials} adversarial outward() roundings in exact Fraction arithmetic: 100% PASS")

    print("\n=== TASK 1D: End-to-end unmodified pb_stageB.py near-root & boundary test ===")
    e2e_path = os.path.join(OUT_DIR, "task1_stageB_e2e_check.json")
    subprocess.run(
        [PY, "-I", PB_STAGEB, "cscl", "11", e2e_path, "1.882892453404397509424294841066", "1.893", "--prec=128"],
        check=True,
        capture_output=True,
        text=True,
        timeout=120,
    )
    rc, out = run_check([e2e_path])
    print("  pb_stageB --prec=128 on 31-digit s near root -> pb_check:", f"rc={rc}", out.replace("\n", " | "))
    assert rc == 0
    m_e2e = RE_HULL.search(out)
    assert m_e2e is not None
    h_lo, h_hi = Fraction(m_e2e.group(1)), Fraction(m_e2e.group(2))
    assert h_lo <= ROOT_CSCL11_LO and ROOT_CSCL11_HI <= h_hi
    print("  Exact root containment in printed hull:", True)

    print("\n=== TASK 2: Re-run Fifth-Pass Wrong Certificates (V2_agy_B5/wrong_certs) ===")
    b5_dir = os.path.join(ROOT, "V2_agy_B5", "wrong_certs")
    b5_cases = [
        ("wc1 (2-arg, was B5-F1 MAJOR S)", [os.path.join(b5_dir, "wc1_unmodified_stageB_31digit_s_false_bracket_and_ball.json")], "cscl11"),
        ("wc2 (2-arg default)", [os.path.join(b5_dir, "wc2_4arg_cli_overlap_false_root_bracket_true_mid_balls.json")], "cscl11"),
        ("wc2 (4-arg intended, was B5-F2 MEDIUM S)", [os.path.join(b5_dir, "wc2_4arg_cli_overlap_false_root_bracket_true_mid_balls.json"), "1.88289245340439750942429484110", "1.893"], "cscl11"),
        ("wc3 (2-arg, was B5-F3 MEDIUM S)", [os.path.join(b5_dir, "wc3_plain_decimal_s_prec128_rounding_false_written_bracket.json")], "cscl11"),
        ("wc4 (2-arg, was B5-F4 MEDIUM S)", [os.path.join(b5_dir, "wc4_B4_F4_prec_inflation_alone_flips_mid_bracket_to_false.json")], "cscl11"),
        ("wc5 (2-arg, was B5-F5 MINOR M)", [os.path.join(b5_dir, "wc5_overlapping_s_balls_undecided_interval_order.json")], "cscl11"),
        ("wc6 (2-arg, was B5-F6 MINOR M)", [os.path.join(b5_dir, "wc6_prec128_catastrophic_cancellation_impossible_1e75_radius.json")], "cscl11"),
        ("wc7 (2-arg, was B5-F7 MINOR M)", [os.path.join(b5_dir, "wc7_value_im_zero_radius_huge_ball_and_schema_anomalies.json")], "cscl11"),
        ("wc8 (2-arg default)", [os.path.join(b5_dir, "wc8_4arg_unselected_row_divergent_domain_negative_Wmax_zero_bounds.json")], "nacl"),
        ("wc8 (4-arg intended, was B5-F8 MINOR M)", [os.path.join(b5_dir, "wc8_4arg_unselected_row_divergent_domain_negative_Wmax_zero_bounds.json"), "1.79", "1.815"], "nacl"),
        ("B5-FR1 valid_17points (4-arg 1.87 1.90)", [os.path.join(ROOT, "V2_agy_B5", "valid_refused", "valid_17points_4arg_refused.json"), "1.87", "1.90"], "cscl11"),
    ]
    for label, cli_args, kind in b5_cases:
        rc, out = run_check(cli_args)
        one_line = out.replace("\n", " | ")
        if rc == 0:
            mh = RE_HULL.search(out)
            assert mh is not None, f"ACCEPT without hull in {label}: {out}"
            p_lo, p_hi = Fraction(mh.group(1)), Fraction(mh.group(2))
            r_lo, r_hi = (ROOT_CSCL11_LO, ROOT_CSCL11_HI) if kind == "cscl11" else (ROOT_NACL_LO, ROOT_NACL_HI)
            contains_root = (p_lo <= r_lo) and (r_hi <= p_hi)
            margin_lo = float(r_lo - p_lo)
            margin_hi = float(p_hi - r_hi)
            print(f"  {label}: ACCEPT (rc=0) | hull_contains_true_root={contains_root} (margin_lo={margin_lo:.3e}, margin_hi={margin_hi:.3e}) | {one_line}")
            assert contains_root, f"CRITICAL: accepted hull for {label} misses root!"
        else:
            print(f"  {label}: REFUSE (rc={rc}) | {one_line}")


if __name__ == "__main__":
    main()
