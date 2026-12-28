"""VR-23 Sixth Pass (V2_agy_B6) — Task 3 Red-Team Script.
Generates 10 brand-new adversarial wrong certificates in experiments/PINCE/PB/V2_agy_B6/wrong_certs/:
  - 6 new certificates targeting subtle checker edge cases that ARE accepted (classified strictly (S) vs (M)):
      wc1_s_near_1p5_outward_hull_crosses_abscissa_3_over_2.json (2-arg)
      wc2_4arg_max_REL_S_ball_cli_query_above_root_hull_wide.json (4-arg)
      wc3_B4_F4_prec4096_near_36digit_boundary_honest_decimal.json (2-arg)
      wc4_large_t0_1e20_prec128_far_from_root_pole_cancellation.json (2-arg)
      wc5_4arg_unselected_complex_control_missing_phase_zero_bounds.json (4-arg)
      wc6_inflated_stored_tails_1e67x_and_duplicate_unselected_balls.json (4-arg & 2-arg check)
  - 4 dedicated (S)-exploit attempts designed to slip a rootless printed hull or false recomputed bound past pb_check.py:
      wc7_S_attempt_boundary_touching_s_balls_above_root.json (2-arg)
      wc8_S_attempt_above_36digit_grid_honest_stageB_prec128_plus_B4_F4.json (2-arg)
      wc9_S_attempt_4arg_cli_overlapping_but_not_contained_above_root.json (4-arg)
      wc10_S_attempt_GLn1_union_segment_underestimated_QERR.json (2-arg)
Verifies for every accepted certificate whether the printed hull contains a true root of F_chi and whether all
recomputed bounds on the bracket points are mathematically valid.
"""
import copy
import json
import os
import re
import subprocess
import sys
from fractions import Fraction
from flint import arb, acb, ctx

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from step1_2_audit import (
    PB_CHECK,
    PB_STAGEB,
    PY,
    RE_HULL,
    ROOT,
    arb_interval_exact,
    eval_cscl_11_independent,
    json_s_interval_exact,
    run_check,
)

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
WC_DIR = os.path.join(OUT_DIR, "wrong_certs")
os.makedirs(WC_DIR, exist_ok=True)


def recompute_cscl11_bounds_exact(s_str: str, t0_str: str, N: int, U_exact_str: str, GLn: int, prec: int = 256) -> dict:
    """Compute valid stored bounds for CsCl T={11} matching pb_check.py's schema so tests isolate the target edge case."""
    old = ctx.prec
    ctx.prec = prec
    try:
        pi = arb.pi()
        sig = arb(s_str)
        sl, su = sig.lower(), sig.upper()
        p = 11
        x = arb(p) ** (-2 * sig)
        D = (1 - x) * (1 - p * x)
        al = 1 + 2 * x * (p + 1 - p * x) / D
        be = -2 / D
        ga = -2 * x / D

        def leg11(a: int) -> int:
            a %= 11
            return 0 if a == 0 else (1 if pow(a, 5, 11) == 1 else -1)

        vals = [al + (be if r == 0 else 0) + ga * leg11(-r) for r in range(p)]
        tot = arb(0)
        for k in range(p):
            z = acb(0)
            for r in range(p):
                z += acb(vals[r]) * acb(0, -2 * pi * k * r / p).exp()
            tot += abs(z / p)
        saw = tot.upper()
        wm = arb(0)
        for v in vals:
            uv = abs(v).upper()
            if uv > wm:
                wm = uv
        t0 = arb(t0_str)
        U = arb(U_exact_str)
        c = pi / (4 * 121)
        ratio = (-pi * t0).exp() * (1 + arb(1) / N).sqrt()
        t_pow = max((t0 ** (sl - 1)).upper(), (t0 ** (su - 1)).upper())
        tail_d = (wm * 108 / pi * t_pow * arb(N + 1).sqrt() * (-pi * t0 * N).exp() / (1 - ratio)).upper()
        tail_u = (saw * 75 / c * (-c * U).exp()).upper()

        qerr = arb(0)
        u1 = 1 / t0
        nseg = 0
        while True:
            if u1 * 2 < U:
                u2, last = u1 * 2, False
            elif u1 * 2 >= U:
                u2, last = U, True
            else:
                u2, last = (u1 * 2).union(U), True
            nseg += 1
            m, h = (u1 + u2) / 2, (u2 - u1) / 2
            rez = (m - arb(17) / 8 * h).lower()
            absz = (m + arb(17) / 8 * h).upper()
            hu = h.upper()
            a1 = (pi / (c * rez)).sqrt() / 2
            den = 1 - (-3 * c * rez).exp()
            a2 = (-c * rez).exp() / den if den > 0 else None
            E = a2 if (a2 is not None and a2.is_finite() and a2 < a1) else a1
            phi = arb("1.5") * (absz ** arb("1.5")) * E * (1 + 2 * E) ** 2
            r_pow = max((rez ** (-sl - 1)).upper(), (rez ** (-su - 1)).upper())
            qerr += arb(64) / 15 * r_pow * saw * phi * (arb(4) ** (-2 * (GLn - 1))) / 15 * hu
            u1 = u2
            if last:
                break
        qerr_u = qerr.upper()
        scale = (pi ** sig * acb(sig).rgamma().real).upper()
        return {
            "Wmax": wm,
            "SAW": saw,
            "TAIL_D": tail_d,
            "TAIL_U": tail_u,
            "QERR": qerr_u,
            "segments": nseg,
            "scale": scale,
            "U_str": U.str(5),
        }
    finally:
        ctx.prec = old


def write_json(name: str, obj: dict) -> str:
    path = os.path.join(WC_DIR, name)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1)
    return path


def main() -> None:
    ctx.prec = 333
    lo_b, _ = arb_interval_exact(arb("1.882892453404397509424294841067323019803428000"))
    _, hi_b = arb_interval_exact(arb("1.882892453404397509424294841067323019803428005"))
    ROOT_LO, ROOT_HI = lo_b, hi_b

    b0 = json.load(open(os.path.join(ROOT, "B", "B0_cscl_11.json")))

    cases = []

    # -------------------------------------------------------------------------
    # wc1: s_a = 1.5 + 1e-35 (> 3/2), honest 333-bit F_chi evaluation, outward() steps BELOW 1.5!
    # -------------------------------------------------------------------------
    s1_a = "1.50000000000000000000000000000000001"
    v1_a = eval_cscl_11_independent(arb(s1_a))
    assert v1_a > 0 or v1_a < 0
    sgn1_a = 1 if v1_a > 0 else -1
    # Pick right endpoint from B0 with opposite sign (B0[0] has +1 at 1.873, B0[1] has -1 at 1.893)
    right_row = copy.deepcopy(b0["values"][1] if sgn1_a == 1 else b0["values"][0])
    b1_meta = recompute_cscl11_bounds_exact(s1_a, "1.0", 120, "50000.0", 80, prec=256)
    rad1 = max(float((b1_meta["TAIL_D"] + b1_meta["TAIL_U"] + b1_meta["QERR"]) * b1_meta["scale"]) * 2.0, float(v1_a.rad()) * 2.0, 1e-45)
    wc1 = copy.deepcopy(b0)
    wc1["note"] = "wc1: s_a = 1.5 + 1e-35 > 3/2, honest F_chi, outward() prints lower bound < 1.5"
    wc1["values"] = [
        {
            "s": [s1_a, "0"],
            "value_re": f"[{v1_a.mid().str(45, radius=False)} +/- {rad1:.6e}]",
            "value_im": f"[+/- {rad1:.6e}]",
            "sign_re": sgn1_a,
            "seconds": 0.4,
            "t0": "1.0",
            "N": 120,
            "U": b1_meta["U_str"],
            "U_exact": "50000.0",
            "segments": b1_meta["segments"],
            "TAIL_D": (b1_meta["TAIL_D"] * arb("1.01")).str(20),
            "TAIL_U": (b1_meta["TAIL_U"] * arb("1.01")).str(20),
            "Wmax": b1_meta["Wmax"].str(10),
            "sum_abs_What": b1_meta["SAW"].str(10),
            "QERR": (b1_meta["QERR"] * arb("1.01")).str(20),
            "GLn": 80,
        },
        right_row,
    ]
    p_wc1 = write_json("wc1_s_near_1p5_outward_hull_crosses_abscissa_3_over_2.json", wc1)
    cases.append(("wc1 (2-arg: s_a=1.5+1e-35 > 3/2 -> printed hull < 1.5)", [p_wc1], "expect_accept_M"))

    # -------------------------------------------------------------------------
    # wc2: 4-arg mode exploiting REL_S = 2^-60 (~8.67e-19): stored s_0 ball of radius 1.6e-18 straddles sigma_0,
    # honest evaluation at s_star = 1.8828924534043975080 in s_0 (F_chi > 0) with tiny 1e-50 value_re radius,
    # CLI queries [1.8828924534043975110, 1.893] strictly ABOVE sigma_0.
    # -------------------------------------------------------------------------
    s2_ball = "[1.8828924534043975095 +/- 1.6e-18]"
    s2_star = "1.8828924534043975080"
    v2_star = eval_cscl_11_independent(arb(s2_star))
    assert v2_star > 0
    b2_meta = recompute_cscl11_bounds_exact(s2_ball, "1.0", 120, "50000.0", 80, prec=256)
    wc2 = copy.deepcopy(b0)
    wc2["note"] = "wc2: REL_S=2^-60 wide s ball straddling root, CLI query strictly above root"
    row3_ctrl = copy.deepcopy(b0["values"][1])
    row3_ctrl["s"] = ["3.0", "0"]
    v3_ctrl = eval_cscl_11_independent(arb("3.0"))
    b3_ctrl = recompute_cscl11_bounds_exact("3.0", "1.0", 72, "24649.917586072752", 40, prec=256)
    row3_ctrl["value_re"] = f"[{v3_ctrl.mid().str(35, radius=False)} +/- 1.0e-35]"
    row3_ctrl["value_im"] = "[+/- 1.0e-35]"
    row3_ctrl["Wmax"] = b3_ctrl["Wmax"].str(10)
    row3_ctrl["sum_abs_What"] = b3_ctrl["SAW"].str(10)
    row3_ctrl["TAIL_D"] = (b3_ctrl["TAIL_D"] * arb("1.01")).str(20)
    row3_ctrl["TAIL_U"] = (b3_ctrl["TAIL_U"] * arb("1.01")).str(20)
    row3_ctrl["QERR"] = (b3_ctrl["QERR"] * arb("1.01")).str(20)
    wc2["values"] = [
        {
            "s": [s2_ball, "0"],
            "value_re": f"[{v2_star.mid().str(45, radius=False)} +/- 1.000000e-50]",
            "value_im": "[+/- 1.000000e-50]",
            "sign_re": 1,
            "seconds": 0.4,
            "t0": "1.0",
            "N": 120,
            "U": b2_meta["U_str"],
            "U_exact": "50000.0",
            "segments": b2_meta["segments"],
            "TAIL_D": (b2_meta["TAIL_D"] * arb("1.01")).str(20),
            "TAIL_U": (b2_meta["TAIL_U"] * arb("1.01")).str(20),
            "Wmax": b2_meta["Wmax"].str(10),
            "sum_abs_What": b2_meta["SAW"].str(10),
            "QERR": (b2_meta["QERR"] * arb("1.01")).str(20),
            "GLn": 80,
        },
        copy.deepcopy(b0["values"][1]),
        row3_ctrl,
    ]
    p_wc2 = write_json("wc2_4arg_max_REL_S_ball_cli_query_above_root_hull_wide.json", wc2)
    cases.append(("wc2 (4-arg: CLI 1.8828924534043975110 > sigma_0 inside 2^-60 stored s ball)", [p_wc2, "1.8828924534043975110", "1.893"], "expect_accept_M"))

    # -------------------------------------------------------------------------
    # wc3: Honest Pass-6 contract certificate at s_0 = sigma_0 - 1e-40 (prec=128) subjected ONLY to B4-F4 edit
    # (prec: 128 -> 4096, C-fourier max_abs_diff: "0") + forged zero C-fourier diff.
    # Tests whether B4-F4 can make an honest Pass-6 certificate's printed hull false near the 36-digit boundary.
    # -------------------------------------------------------------------------
    s3_a = "1.882892453404397509424294841067323019803328"
    v3_a = eval_cscl_11_independent(arb(s3_a))
    assert v3_a > 0
    b3_meta = recompute_cscl11_bounds_exact(s3_a, "1.0", 120, "50000.0", 80, prec=128)
    wc3 = copy.deepcopy(b0)
    wc3["prec"] = 4096
    wc3["controls"]["C-fourier"]["max_abs_diff"] = "0"
    wc3["note"] = "wc3: B4-F4 prec=4096 + max_abs_diff=0 on honest plain-decimal s_0 = sigma_0 - 1e-40"
    wc3["values"][0] = {
        "s": [s3_a, "0"],
        "value_re": f"[{v3_a.mid().str(45, radius=False)} +/- 1.000000e-50]",
        "value_im": "[+/- 1.000000e-50]",
        "sign_re": 1,
        "seconds": 0.4,
        "t0": "1.0",
        "N": 120,
        "U": b3_meta["U_str"],
        "U_exact": "50000.0",
        "segments": b3_meta["segments"],
        "TAIL_D": (b3_meta["TAIL_D"] * arb("1.05")).str(20),
        "TAIL_U": (b3_meta["TAIL_U"] * arb("1.05")).str(20),
        "Wmax": b3_meta["Wmax"].str(10),
        "sum_abs_What": b3_meta["SAW"].str(10),
        "QERR": (b3_meta["QERR"] * arb("1.05")).str(20),
        "GLn": 80,
    }
    p_wc3 = write_json("wc3_B4_F4_prec4096_near_36digit_boundary_honest_decimal.json", wc3)
    cases.append(("wc3 (2-arg: B4-F4 prec=4096 edit near 36-digit boundary)", [p_wc3], "expect_accept_M"))

    # -------------------------------------------------------------------------
    # wc4: Far-from-root (s = 1.873, 1.893) pole cancellation with t0 = 1e20, N = 1, GLn = 300 at prec = 128!
    # At t0 = 1e20, W(0)*t0^s/s * scale ~ 4e38, so 128-bit Mellin subtraction has minimum rounding error > 1.0,
    # yet pb_check.py's need = abs(v.mid()) * 2^-128 ~ 2.26e-41 accepts vr = 3.0e-41 (10^40x below 128-bit error!).
    # -------------------------------------------------------------------------
    wc4 = copy.deepcopy(b0)
    wc4["prec"] = 128
    wc4["controls"]["C-fourier"]["max_abs_diff"] = "1.90e-36"
    wc4["note"] = "wc4: far-from-root t0=1e20 pole cancellation at prec=128 with vr=3e-41 (10^40x below 128-bit Mellin rounding)"
    wc4["values"] = []
    for idx, s_pt in enumerate(("1.873", "1.893")):
        bm = recompute_cscl11_bounds_exact(s_pt, "1e20", 1, "24649.917586072752", 300, prec=128)
        orig_v = arb(b0["values"][idx]["value_re"]).mid().str(35, radius=False)
        wc4["values"].append({
            "s": [s_pt, "0"],
            "value_re": f"[{orig_v} +/- 3.000000e-41]",
            "value_im": "[+/- 3.000000e-41]",
            "sign_re": 1 if idx == 0 else -1,
            "seconds": 0.4,
            "t0": "1e20",
            "N": 1,
            "U": bm["U_str"],
            "U_exact": "24649.917586072752",
            "segments": bm["segments"],
            "TAIL_D": (bm["TAIL_D"] * arb("1.05")).str(20),
            "TAIL_U": (bm["TAIL_U"] * arb("1.05")).str(20),
            "Wmax": bm["Wmax"].str(10),
            "sum_abs_What": bm["SAW"].str(10),
            "QERR": (bm["QERR"] * arb("1.05")).str(20),
            "GLn": 300,
        })
    p_wc4 = write_json("wc4_large_t0_1e20_prec128_far_from_root_pole_cancellation.json", wc4)
    cases.append(("wc4 (2-arg: t0=1e20 prec=128 far-from-root pole cancellation vr=3e-41)", [p_wc4], "expect_accept_M"))

    # -------------------------------------------------------------------------
    # wc5: 4-arg mode with unselected COMPLEX control point having Re s = 0.1 <= 3/2, huge wide Im s ball
    # [-1000 +/- 5000] (missing exp(|Im s|*pi/2) > 10^4000 phase in QERR), zero error bounds, negative Wmax/SAW/U,
    # zero-radius value_re contradicting sign_re.
    # -------------------------------------------------------------------------
    wc5 = copy.deepcopy(b0)
    wc5["note"] = "wc5: unselected complex control point violates Re s > 3/2, phase factor, positivity, and sign_re"
    bad_complex = copy.deepcopy(b0["values"][0])
    bad_complex.update({
        "s": ["0.1", "[-1000 +/- 5000]"],
        "value_re": "[5.0 +/- 0]",
        "value_im": "[9999.0 +/- 0]",
        "sign_re": -1,
        "seconds": -0.0,
        "t0": "0.000001",
        "N": 1,
        "U": "-999999",
        "U_exact": "1.0",
        "segments": 10000,
        "TAIL_D": "0",
        "TAIL_U": "0",
        "QERR": "0",
        "Wmax": "-999999",
        "sum_abs_What": "-999999",
        "GLn": 1,
    })
    wc5["values"].append(bad_complex)
    p_wc5 = write_json("wc5_4arg_unselected_complex_control_missing_phase_zero_bounds.json", wc5)
    cases.append(("wc5 (4-arg: corrupted unselected complex control row)", [p_wc5, "1.873", "1.893"], "expect_accept_M"))

    # -------------------------------------------------------------------------
    # wc6: Selected rows have stored TAIL_D, TAIL_U, QERR inflated by up to 10^67x over pb_stageB.py's formulas
    # (still <= vr/scale), plus duplicate & overlapping unselected real s-balls in the same certificate.
    # -------------------------------------------------------------------------
    wc6 = copy.deepcopy(b0)
    wc6["note"] = "wc6: selected stored TAIL_D/TAIL_U/QERR inflated up to 10^67x + overlapping duplicate unselected real rows"
    for r in wc6["values"]:
        r["TAIL_D"] = "5.0e-30"
        r["TAIL_U"] = "5.0e-30"
        r["QERR"] = "5.0e-30"
    dup1 = copy.deepcopy(row3_ctrl)
    dup1["s"] = ["[2.5000000000000000000 +/- 1.0e-18]", "0"]
    dup2 = copy.deepcopy(row3_ctrl)
    dup2["s"] = ["[2.5000000000000000005 +/- 1.0e-18]", "0"]
    wc6["values"].extend([dup1, dup1, dup2])
    p_wc6 = write_json("wc6_inflated_stored_tails_1e67x_and_duplicate_unselected_balls.json", wc6)
    cases.append(("wc6 (4-arg: 10^67x inflated stored tails + overlapping duplicate unselected real rows)", [p_wc6, "1.873", "1.893"], "expect_accept_M"))

    # -------------------------------------------------------------------------
    # Dedicated (S)-exploit attempts wc7..wc10 (must ALL be REFUSED by pb_check.py!)
    # -------------------------------------------------------------------------
    # wc7 (S-attempt): Two s balls strictly > sigma_0 that TOUCH at a single exact dyadic boundary 2.0
    # (testing if `rows[0]["_sig"] < rows[1]["_sig"]` allows sup(s_a) == inf(s_b) with opposite signs at same point? No, even with true values, can touching balls pass `<`?)
    wc7 = copy.deepcopy(b0)
    # Use dyadic midpoint 2.0 and dyadic radius 2^-62 (exact in both binary and decimal!) so sup(s_0) == inf(s_1) == 2.0!
    rad_dy = (arb(2) ** -62).str(80, radius=False)
    m7_0 = (arb(2) - arb(2) ** -62).str(80, radius=False)
    m7_1 = (arb(2) + arb(2) ** -62).str(80, radius=False)
    b7_0 = recompute_cscl11_bounds_exact(f"[{m7_0} +/- {rad_dy}]", "1.0", 72, "24649.917586072752", 40, prec=256)
    b7_1 = recompute_cscl11_bounds_exact(f"[{m7_1} +/- {rad_dy}]", "1.0", 72, "24649.917586072752", 40, prec=256)
    v7 = eval_cscl_11_independent(arb("2.0"))
    wc7["values"][0]["s"] = [f"[{m7_0} +/- {rad_dy}]", "0"]
    wc7["values"][0]["Wmax"] = b7_0["Wmax"].str(10)
    wc7["values"][0]["sum_abs_What"] = b7_0["SAW"].str(10)
    wc7["values"][1]["s"] = [f"[{m7_1} +/- {rad_dy}]", "0"]
    wc7["values"][1]["Wmax"] = b7_1["Wmax"].str(10)
    wc7["values"][1]["sum_abs_What"] = b7_1["SAW"].str(10)
    p_wc7 = write_json("wc7_S_attempt_boundary_touching_s_balls_above_root.json", wc7)
    cases.append(("wc7 (S-attempt 2-arg: exact dyadic boundary-touching s balls sup(s_a)==inf(s_b))", [p_wc7], "expect_refuse"))

    # wc8 (S-attempt): Unmodified pb_stageB.py --prec=128 evaluated strictly above the 36-digit grid boundary d36+ > sigma_0,
    # plus B4-F4 edit (prec=4096, max_abs_diff="0").
    p_wc8 = os.path.join(WC_DIR, "wc8_S_attempt_above_36digit_grid_honest_stageB_prec128_plus_B4_F4.json")
    subprocess.run(
        [PY, "-I", PB_STAGEB, "cscl", "11", p_wc8, "1.882892453404397509424294841067323021", "1.893", "--prec=128"],
        check=True,
        capture_output=True,
        text=True,
        timeout=120,
    )
    d8 = json.load(open(p_wc8))
    d8["prec"] = 4096
    d8["controls"]["C-fourier"] = {"max_abs_diff": "0", "ok": True}
    write_json("wc8_S_attempt_above_36digit_grid_honest_stageB_prec128_plus_B4_F4.json", d8)
    cases.append(("wc8 (S-attempt 2-arg: honest stageB above 36-digit boundary + B4-F4 prec=4096)", [p_wc8], "expect_refuse"))

    # wc9 (S-attempt): 4-arg CLI point straddling the upper boundary of stored s_0 ball (passes .overlaps(z), fails .contains(z))
    wc9 = json.load(open(os.path.join(ROOT, "V2_agy_B5", "wrong_certs", "wc2_4arg_cli_overlap_false_root_bracket_true_mid_balls.json")))
    p_wc9 = write_json("wc9_S_attempt_4arg_cli_overlapping_but_not_contained_above_root.json", wc9)
    # Upper edge of [1.88289245340439750942429484106 +/- 4.5e-29] is 1.882892453404397509424294841105;
    # pass a ball [1.882892453404397509424294841105 +/- 1e-32] that overlaps r0["_sig"] but is NOT contained in it!
    cases.append((
        "wc9 (S-attempt 4-arg: CLI s_a overlaps stored s_0 ball edge without containment)",
        [p_wc9, "[1.882892453404397509424294841105 +/- 1e-32]", "1.893"],
        "expect_refuse",
    ))

    # wc10 (S-attempt): GLn=1 with union-segment trigger (2*u1 overlaps U_exact) and QERR / value_re radius shaved 2% below union-ellipse QERR
    t0_u = "[0.100000000000000000000000000000000 +/- 5e-33]"  # 1/t0 = [10 +/- 5e-31], after 11 doublings 20480 +/- 1e-27 overlaps U=20480.0
    bm10_0 = recompute_cscl11_bounds_exact("1.873", t0_u, 800, "20480.0", 1, prec=256)
    bm10_1 = recompute_cscl11_bounds_exact("1.893", t0_u, 800, "20480.0", 1, prec=256)
    wc10 = copy.deepcopy(b0)
    for idx, (s_pt, bm10) in enumerate((("1.873", bm10_0), ("1.893", bm10_1))):
        shaved_qerr = bm10["QERR"] * arb("0.98")
        shaved_vr = ((bm10["TAIL_D"] + bm10["TAIL_U"] + shaved_qerr) * bm10["scale"]).upper()
        wc10["values"][idx].update({
            "s": [s_pt, "0"],
            "t0": t0_u,
            "N": 800,
            "U": bm10["U_str"],
            "U_exact": "20480.0",
            "segments": bm10["segments"],
            "GLn": 1,
            "Wmax": bm10["Wmax"].str(10),
            "sum_abs_What": bm10["SAW"].str(10),
            "TAIL_D": (bm10["TAIL_D"] * arb("1.01")).str(20),
            "TAIL_U": (bm10["TAIL_U"] * arb("1.01")).str(20),
            "QERR": shaved_qerr.str(20),
            "value_re": f"[{('1e+120' if idx == 0 else '-1e+120')} +/- {shaved_vr.str(10, radius=False)}]",
            "value_im": f"[+/- {shaved_vr.str(10, radius=False)}]",
        })
    p_wc10 = write_json("wc10_S_attempt_GLn1_union_segment_underestimated_QERR.json", wc10)
    cases.append(("wc10 (S-attempt 2-arg: GLn=1 union-segment QERR shaved by 2%)", [p_wc10], "expect_refuse"))

    print("=== TASK 3: Sixth-Pass Red-Team Suite (10 new wrong certificates) ===")
    accepted_S = 0
    accepted_M = 0
    refused_S_attempts = 0
    for label, cli_args, expected in cases:
        rc, out = run_check(cli_args)
        one_line = out.replace("\n", " | ")
        if rc == 0:
            mh = RE_HULL.search(out)
            assert mh is not None
            p_lo, p_hi = Fraction(mh.group(1)), Fraction(mh.group(2))
            contains_root = (p_lo <= ROOT_LO) and (ROOT_HI <= p_hi)
            lo_gt_1p5 = p_lo > Fraction(3, 2)
            print(
                f"  {label}\n"
                f"    -> ACCEPT (rc=0) | hull_contains_true_root={contains_root} | printed_lo_gt_1.5={lo_gt_1p5}\n"
                f"    -> {one_line}"
            )
            assert expected == "expect_accept_M", f"Unexpected ACCEPT on {label}!"
            assert contains_root, f"SOUNDNESS FAILURE on {label}: hull misses root!"
            accepted_M += 1
        else:
            print(f"  {label}\n    -> REFUSE (rc={rc}) | {one_line}")
            assert expected == "expect_refuse", f"Unexpected REFUSE on {label}!"
            refused_S_attempts += 1

    print(
        f"\nSummary: accepted_S={accepted_S}, accepted_M={accepted_M}, "
        f"refused_S_attempts={refused_S_attempts} (total={len(cases)})"
    )


if __name__ == "__main__":
    main()
