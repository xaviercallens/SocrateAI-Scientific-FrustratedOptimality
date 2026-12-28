"""VR-23 Fourth Pass (V2_agy_B4) — Step 2: Red-team wrong certificates against ea3a074 pb_check.py.
Generates 9 distinct wrong certificates in experiments/PINCE/PB/V2_agy_B4/wrong_certs/ (8 accepted in
default 2-arg mode, plus 1 accepted in 4-arg mode on a multi-point certificate) and verifies that pb_check.py
accepts all 9 (rc = 0). Also checks an auxiliary unsorted-T certificate (mathematically equivalent set T,
documented as benign rather than a wrong-certificate finding).
"""
import copy
import json
import os
import shutil
import subprocess
import sys
from flint import arb, acb, ctx

HERE = os.path.dirname(os.path.abspath(__file__))
PB_DIR = os.path.dirname(HERE)
CHECK = os.path.join(PB_DIR, "pb_check.py")
B_DIR = os.path.join(PB_DIR, "B")
WC_DIR = os.path.join(HERE, "wrong_certs")
AUX_DIR = os.path.join(HERE, "aux_certs")
PY = sys.executable


def reset_dirs() -> None:
    for d in (WC_DIR, AUX_DIR):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)


def run_check(args: list[str]) -> tuple[int, str]:
    p = subprocess.run([PY, "-I", CHECK, *args], capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().replace("\n", " | ")
    return p.returncode, out


def load_json(name: str) -> dict:
    with open(os.path.join(B_DIR, name)) as f:
        return json.load(f)


def save_wc(fn: str, obj: dict) -> str:
    path = os.path.join(WC_DIR, fn)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1)
    return path


def build_wc1_large_t0_nan_wipes_qerr() -> tuple[str, str]:
    """wc1 [MAJOR]: At t0='1e45', prec=128, N=1, GLn=1, 3*c*rez ~ 8.5e-48 < 2^-128 so 1 - exp(-3*c*rez)
    contains 0, making a2 = [nan +/- inf]. Because 'a1 < a2' is False on NaN (pb_check.py:188), E = a2
    poisons qerr to NaN; then 'st.upper() < qerr.upper()' (line 193) is False for QERR='0', and up(a, b)
    (lines 76-78, 198) has 'a > b' == False on NaN so it discards qerr and returns stored (~1e-65).
    Result: GLn=1, N=1, QERR='0', and value_re radius 1e-60 are ACCEPTED when true QERR > 10^80.
    """
    ctx.prec = 128
    PI = arb.pi()
    c = PI / (4 * 121)
    u1 = arb(1) / arb("1e45")
    rez = u1 * arb("0.4375")
    absz = (u1 * 2) * arb("1.28125")
    a1_valid = (PI / (c * rez)).sqrt() / 2
    phi1 = arb(1.5) * absz ** arb(1.5) * a1_valid * (1 + 2 * a1_valid) ** 2
    true_seg1_qerr = (arb(64) / 15 * (rez ** (-arb("1.873") - 1)) * arb("2.64") * phi1 / 15 * (u1 / 2)).lower()

    b0 = load_json("B0_cscl_11.json")
    d = copy.deepcopy(b0)
    d["prec"] = 128
    for r in d["values"]:
        r["t0"] = "1e45"
        r["N"] = 1
        r["GLn"] = 1
        r["segments"] = 165
        r["TAIL_D"] = "1e-100"
        r["TAIL_U"] = "1e-65"
        r["QERR"] = "0"
        mid = r["value_re"].split(" +/- ")[0][1:]
        r["value_re"] = f"[{mid} +/- 1e-60]"
    path = save_wc("wc1_large_t0_Ebound_nan_wipes_QERR_to_zero.json", d)
    return (
        path,
        f"t0=1e45, prec=128, N=1, GLn=1, QERR='0', vr=1e-60 ACCEPTED while true seg-1 QERR >= {true_seg1_qerr.str(6, radius=False)} (NaN poisoning in E, line 193, and up())",
    )


def build_wc2_union_segment_underestimate() -> tuple[str, str]:
    """wc2 [MEDIUM]: Soundness bug in (u1 * 2).union(U) segment closure (pb_check.py:57,182,186,199).
    When pinpoint U_exact overlaps 2/t0 with U_true > 2/t0, line 186 still uses u2 <= 2*u1 Bernstein
    constants 0.4375 and 1.28125 instead of (25*u1 - 9*u2)/16 and (25*u2 - 9*u1)/16, strictly
    underestimating both QERR and the required value_re written radius vr.
    """
    ctx.prec = 256
    PI = arb.pi()
    b0 = load_json("B0_cscl_11.json")
    d = copy.deepcopy(b0)
    q = 11
    c = PI / (4 * q * q)
    t0_str = "0.00006103515625"
    U_ball_str = "[32768.00000000000000000000000001 +/- 2e-26]"
    U_true_str = "32768.000000000000000000000000029"
    t0 = arb(t0_str)
    U_ball = arb(U_ball_str)
    U_true = arb(U_true_str)
    assert U_ball.contains(U_true)
    assert U_ball.rad() < U_ball.mid() * arb(2) ** -100

    N = 2000000
    GLn = 1
    ev_notes = []

    for idx, row in enumerate(d["values"]):
        sig = arb(row["s"][0])
        sl, su = sig.lower(), sig.upper()
        x = arb(11) ** (-2 * sig)
        D = (1 - x) * (1 - 11 * x)
        al, be, ga = 1 + 2 * x * (12 - 11 * x) / D, -2 / D, -2 * x / D
        leg11 = [0 if r == 0 else (1 if pow((-r) % 11, 5, 11) == 1 else -1) for r in range(11)]
        vals = [al + (be if r == 0 else 0) + ga * leg11[r] for r in range(11)]
        Wm = arb(0)
        for v in vals:
            vu = abs(v).upper()
            if vu > Wm:
                Wm = vu
        tot = arb(0)
        for k in range(11):
            z = acb(0)
            for r in range(11):
                z += acb(vals[r]) * acb(0, -2 * PI * k * r / 11).exp()
            tot += abs(z / 11)
        SAW = tot.upper()

        ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
        t_pow = (t0 ** (sl - 1)).upper()
        if (t0 ** (su - 1)).upper() > t_pow:
            t_pow = (t0 ** (su - 1)).upper()
        tail_d = (Wm * 108 / PI * t_pow * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio) * arb("1.01")).upper()
        tail_u = (SAW * 75 / c * (-c * U_ball).exp() * arb("1.01")).upper()

        u1 = 1 / t0
        u2_chk = (u1 * 2).union(U_ball)
        h_chk = (u2_chk - u1) / 2
        rez_chk = u1 * arb("0.4375")
        absz_chk = u2_chk * arb("1.28125")
        a1 = (PI / (c * rez_chk)).sqrt() / 2
        a2 = (-c * rez_chk).exp() / (1 - (-3 * c * rez_chk).exp())
        E_chk = a1 if a1 < a2 else a2
        phi_chk = arb(1.5) * absz_chk ** arb(1.5) * E_chk * (1 + 2 * E_chk) ** 2
        r_pow_chk = (rez_chk ** (-sl - 1)).upper()
        qerr_chk = (arb(64) / 15 * r_pow_chk * SAW * phi_chk / 15 * h_chk.upper()).upper()

        x_t = arb(11) ** (-2 * sl)
        D_t = (1 - x_t) * (1 - 11 * x_t)
        al_t, be_t, ga_t = 1 + 2 * x_t * (12 - 11 * x_t) / D_t, -2 / D_t, -2 * x_t / D_t
        vals_t = [al_t + (be_t if r == 0 else 0) + ga_t * leg11[r] for r in range(11)]
        tot_t = arb(0)
        for k in range(11):
            z = acb(0)
            for r in range(11):
                z += acb(vals_t[r]) * acb(0, -2 * PI * k * r / 11).exp()
            tot_t += abs(z / 11)
        SAW_true_lo = tot_t.lower()

        h_t = (U_true - u1) / 2
        rez_t = (25 * u1 - 9 * U_true) / 16
        absz_t = (25 * U_true - 9 * u1) / 16
        a1t = (PI / (c * rez_t)).sqrt() / 2
        a2t = (-c * rez_t).exp() / (1 - (-3 * c * rez_t).exp())
        E_t = a1t if a1t < a2t else a2t
        phi_t = arb(1.5) * absz_t ** arb(1.5) * E_t * (1 + 2 * E_t) ** 2
        qerr_true_lo = (arb(64) / 15 * (rez_t ** (-sl - 1)) * SAW_true_lo * phi_t / 15 * h_t).lower()

        assert (tail_d + tail_u + qerr_chk).upper() < qerr_true_lo
        qerr_forged = ((qerr_chk + qerr_true_lo) / 2).mid()
        assert qerr_chk < qerr_forged < qerr_true_lo

        scale_chk = (PI ** sig * acb(sig).rgamma().real).upper()
        scale_true_lo = (PI ** sl * acb(sl).rgamma().real).lower()
        need_chk = ((tail_d + tail_u + qerr_forged).upper() * scale_chk).upper()
        need_true_lo = (qerr_true_lo * scale_true_lo).lower()
        assert need_chk < need_true_lo
        vr_forged = ((need_chk + need_true_lo) / 2).mid()
        assert need_chk < vr_forged < need_true_lo

        qerr_str = qerr_forged.str(65, radius=False)
        vr_str = vr_forged.str(65, radius=False)
        assert arb(qerr_str).upper() >= qerr_chk and arb(qerr_str).upper() < qerr_true_lo
        assert arb(vr_str) >= need_chk and arb(vr_str).upper() < need_true_lo

        mid_str = row["value_re"].split(" +/- ")[0][1:]
        row.update({
            "t0": t0_str,
            "N": N,
            "U": "32768.0",
            "U_exact": U_ball_str,
            "segments": 1,
            "GLn": GLn,
            "TAIL_D": tail_d.str(40, radius=False),
            "TAIL_U": tail_u.str(40, radius=False),
            "QERR": qerr_str,
            "value_re": f"[{mid_str} +/- {vr_str}]",
        })
        ev_notes.append(
            f"pt{idx}: qerr_chk={qerr_chk.str(33, radius=False)} < stored_QERR={qerr_str[:35]}... < true_Bernstein={qerr_true_lo.str(33, radius=False)}"
        )

    path = save_wc("wc2_union_segment_underestimated_QERR_and_radius.json", d)
    return path, "; ".join(ev_notes)


def build_wc3_prec128_sub_ulp_radius() -> tuple[str, str]:
    """wc3 [MEDIUM]: Precision game — 128-bit certificate with s[0] ball radius 1.4e-30 claiming 1e-85 value_re radius.
    At prec=128 (1 ulp around 0.00766 is 2.25e-41) and s[0] = [1.873 +/- 1.4e-30], the true image F_chi(s[0])
    has width ~2.1e-30 (2.1e55 times wider than 2e-85), and v.rad() in 128-bit Arb is 2.25e-41 (2.25e44 * vr).
    """
    b0 = load_json("B0_cscl_11.json")
    d = copy.deepcopy(b0)
    d["prec"] = 128
    for idx, (s_mid, v_mid) in enumerate([
        ("1.87300000000000000000000000000", "0.007659131428756325957018466"),
        ("1.89300000000000000000000000000", "-0.007586158173433573748234063"),
    ]):
        row = d["values"][idx]
        row["s"] = [f"[{s_mid} +/- 1.4e-30]", "0"]
        row["N"] = 105
        row["U"] = "50000.0"
        row["U_exact"] = "50000.0"
        row["segments"] = 16
        row["GLn"] = 80
        row["TAIL_D"] = "1e-88"
        row["TAIL_U"] = "1e-88"
        row["QERR"] = "1e-88"
        row["value_re"] = f"[{v_mid} +/- 1e-85]"
    path = save_wc("wc3_prec128_impossible_sub_ulp_radius_vs_s_ball.json", d)
    return path, "prec=128 (ulp~2.25e-41), s[0] rad=1.4e-30 (true F(s) width ~2.1e-30), claimed value_re rad=1e-85"


def build_wc4_forged_prec4096_cfourier_zero() -> tuple[str, str]:
    """wc4 [MINOR]: Precision/control forgery — 128-bit B1_nacl_bracket.json promoted to prec=4096 by setting
    unverified C-fourier max_abs_diff='0' (true 128-bit C-fourier diff is 1.2932e-30 >> 2^(30-4096)).
    """
    b1 = load_json("B1_nacl_bracket.json")
    d = copy.deepcopy(b1)
    d["prec"] = 4096
    d["controls"]["C-fourier"]["max_abs_diff"] = "0"
    path = save_wc("wc4_forged_prec4096_unverified_cfourier_zero.json", d)
    return path, "128-bit B1 certificate promoted to prec=4096 via unverified C-fourier max_abs_diff='0'"


def build_wc5_wide_negative_metadata_balls() -> tuple[str, str]:
    """wc5 [MINOR]: Wide negative-midpoint balls bypass .overlaps() on Wmax, sum_abs_What, U, wide balls
    [0.501*rec +/- 0.500*rec] halve the midpoints of TAIL_D, TAIL_U, QERR (lower bound 0.001*rec), and
    value_im='0' bypasses ball formatting.
    """
    b0 = load_json("B0_cscl_11.json")
    d = copy.deepcopy(b0)
    for row in d["values"]:
        row["Wmax"] = "[-999 +/- 2000]"
        row["sum_abs_What"] = "[-999 +/- 2000]"
        row["U"] = "[-999999 +/- 2000000]"
        row["value_im"] = "0"
        for k in ("TAIL_D", "TAIL_U", "QERR"):
            u = arb(row[k]).upper()
            mid = (u * arb("0.501")).str(25, radius=False)
            rad = (u * arb("0.500")).str(25, radius=False)
            row[k] = f"[{mid} +/- {rad}]"
    path = save_wc("wc5_wide_negative_Wmax_SAW_U_and_halved_error_midpoints.json", d)
    return path, "Wmax='[-999 +/- 2000]', sum_abs_What='[-999 +/- 2000]', U='[-999999 +/- 2000000]', error midpoints=0.501*rec, value_im='0'"


def build_wc6_negative_radii_and_newlines() -> tuple[str, str]:
    """wc6 [MINOR]: Regex DEC / $ holes allow negative written radii '[mid +/- -rad]' across 11 ball fields,
    signed-zero ball Im s '[-0.000e+999999 +/- -0.000e-999999]\\n', and trailing '\\n' on every numeric string.
    """
    b0 = load_json("B0_cscl_11.json")
    d = copy.deepcopy(b0)
    d["controls"]["C-fourier"]["max_abs_diff"] = "[1.9061e-74 +/- -9.41e-80]\n"
    for row in d["values"]:
        s_mid, s_rad = row["s"][0][1:-1].split(" +/- ")
        row["s"] = [f"[{s_mid} +/- -{s_rad}]\n", "[-0.000e+999999 +/- -0.000e-999999]\n"]
        row["value_re"] = row["value_re"] + "\n"
        im_rad = row["value_im"][5:-1]
        row["value_im"] = f"[+/- -{im_rad}]\n"
        row["t0"] = "[1.0 +/- -1e-40]\n"
        row["U_exact"] = row["U_exact"] + "\n"
        for k in ("U", "TAIL_D", "TAIL_U", "Wmax", "sum_abs_What", "QERR"):
            m, r = row[k][1:-1].split(" +/- ")
            row[k] = f"[{m} +/- -{r}]\n"
    path = save_wc("wc6_negative_written_radii_and_trailing_newlines.json", d)
    return path, "negative written radii '+/- -rad' on 11 ball fields + Im s signed-zero ball + trailing '\\n' on all numeric strings"


def build_wc7_schema_holes_seconds_controls_note() -> tuple[str, str]:
    """wc7 [MINOR]: Strict-schema holes in 2-arg mode — row['seconds'] and d['note'] accept booleans, null,
    Unicode Arabic-Indic digits '٧٢', 'inf'/'NaN', and nested dicts, while d['controls'] accepts arbitrary
    extra keys and explicitly failed controls ('C-direct': {'ok': false}).
    """
    b0 = load_json("B0_cscl_11.json")
    d = copy.deepcopy(b0)
    d["note"] = {"injected_bool": False, "unicode_digits": "\u0667\u0662", "non_finite": "NaN"}
    d["controls"]["C-direct"] = {"ok": False, "max_abs_diff": "999.9", "error": "FAILED C-DIRECT"}
    d["controls"]["extra_control_key"] = [True, None, "\u0667\u0662"]
    d["values"][0]["seconds"] = False
    d["values"][1]["seconds"] = {"bad_type": [None, True, "\u0667\u0662", "inf"]}
    path = save_wc("wc7_unvalidated_seconds_note_and_extra_failed_controls.json", d)
    return path, "seconds=False/dict(Unicode '٧٢', 'inf'), controls['C-direct']={'ok': False}, note=dict"


def build_wc8_duplicate_json_keys() -> tuple[str, str]:
    """wc8 [MINOR]: Duplicate JSON keys shadow an invalid certificate (zns crystal, q=false, prec=-99999,
    failed C-fourier, zero-containing values) because pb_check.py:97 calls json.load() without object_pairs_hook.
    """
    b0_text = open(os.path.join(B_DIR, "B0_cscl_11.json")).read().strip()
    assert b0_text.startswith("{") and b0_text.endswith("}")
    inner_valid = b0_text[1:].rstrip()
    forged_prefix = (
        '{\n'
        ' "crystal": "zns_invalid",\n'
        ' "T": [],\n'
        ' "q": false,\n'
        ' "prec": -99999,\n'
        ' "controls": {"C-fourier": {"max_abs_diff": "1e100", "ok": false}},\n'
        ' "values": [{"s": ["1.0", "1.0"], "value_re": "[0 +/- 1]"}],\n'
    )
    raw = forged_prefix + inner_valid + "\n"
    path = os.path.join(WC_DIR, "wc8_duplicate_json_keys_shadowing_invalid_cert.json")
    with open(path, "w") as f:
        f.write(raw)
    return path, "duplicate top-level JSON keys shadow invalid crystal/T/q/prec/controls/values"


def build_wc9_4arg_unpicked_rows_corrupted() -> tuple[str, str]:
    """wc9 [MINOR]: In 4-arg mode (pb_check.py <cert.json> 1.79 1.815), unselected rows in d['values'] skip
    lines 155-202, accepting Re s = 0.25 <= 3/2 (outside domain), booleans ('N': True), floats ('GLn': 28.5),
    Unicode digits ('segments': '٧٢'), 'TAIL_D': 'inf', duplicate points, and dict 'value_re'.
    """
    b1_3 = load_json("B1_nacl_3_5_11_17_29.json")
    d = copy.deepcopy(b1_3)
    bad_row = copy.deepcopy(d["values"][2])
    bad_row.update({
        "s": ["0.25", "0"],
        "value_re": {"corrupted": True},
        "value_im": "NaN",
        "sign_re": False,
        "seconds": "\u0667\u0662",
        "t0": "-999",
        "N": True,
        "U": None,
        "U_exact": "inf",
        "segments": "\u0667\u0662",
        "TAIL_D": "inf",
        "TAIL_U": -1.5,
        "Wmax": False,
        "sum_abs_What": [],
        "QERR": "NaN",
        "GLn": 28.5,
    })
    d["values"][2] = bad_row
    d["values"].append(copy.deepcopy(bad_row))
    path = save_wc("wc9_4arg_unpicked_rows_corrupted_types_and_domain.json", d)
    return path, "4-arg mode (1.79 1.815) ignores unselected points 2..3 with Re s=0.25<=1.5, booleans, floats, Unicode '٧٢', 'inf', dicts"


def check_aux_unsorted_T() -> str:
    b1 = load_json("B1_nacl_bracket.json")
    b1["T"] = list(reversed(b1["T"]))  # [29, 17, 11, 5, 3]
    aux_path = os.path.join(AUX_DIR, "aux_unsorted_T_B1_nacl.json")
    with open(aux_path, "w") as f:
        json.dump(b1, f, indent=1)
    rc_aux, out_aux = run_check([aux_path])
    return f"aux_unsorted_T_B1_nacl.json (T=[29,17,11,5,3], q=81345): rc={rc_aux} -> {out_aux} (benign: T is a mathematical set)"


def main() -> None:
    reset_dirs()
    builders_2arg = [
        build_wc1_large_t0_nan_wipes_qerr,
        build_wc2_union_segment_underestimate,
        build_wc3_prec128_sub_ulp_radius,
        build_wc4_forged_prec4096_cfourier_zero,
        build_wc5_wide_negative_metadata_balls,
        build_wc6_negative_radii_and_newlines,
        build_wc7_schema_holes_seconds_controls_note,
        build_wc8_duplicate_json_keys,
    ]
    lines = ["=== Step 2: Red-Team Wrong Certificates Against ea3a074 pb_check.py ==="]
    accepted = 0
    for fn_builder in builders_2arg:
        path, desc = fn_builder()
        rc, out = run_check([path])
        if rc == 0 and out == "ACCEPT":
            accepted += 1
        lines.append(f"{os.path.basename(path)}: rc={rc} -> {out}")
        lines.append(f"   evidence: {desc}")

    path9, desc9 = build_wc9_4arg_unpicked_rows_corrupted()
    rc9, out9 = run_check([path9, "1.79", "1.815"])
    if rc9 == 0 and out9 == "ACCEPT":
        accepted += 1
    lines.append(f"{os.path.basename(path9)} (args: 1.79 1.815): rc={rc9} -> {out9}")
    lines.append(f"   evidence: {desc9}")

    lines.append(f"\nSUMMARY: {accepted}/9 new wrong certificates ACCEPTED by pb_check.py (8/8 in 2-arg mode, 1/1 in 4-arg mode).")
    lines.append("\n=== Auxiliary Check (unsorted T) ===")
    lines.append(check_aux_unsorted_T())

    report = "\n".join(lines) + "\n"
    out_path = os.path.join(HERE, "step2_redteam_wrong_certs_output.txt")
    with open(out_path, "w") as f:
        f.write(report)
    print(report, end="")
    assert accepted == 9, f"Expected all 9 wrong certificates to be accepted, got {accepted}"


if __name__ == "__main__":
    main()
