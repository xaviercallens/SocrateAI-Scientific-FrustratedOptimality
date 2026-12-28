"""VR-23 Third Pass — Step 2: Red-team wrong certificates against dc1c038 pb_check.py.
Generates 8 distinct wrong certificates in experiments/PINCE/PB/V2_agy_B3/wrong_certs/ and verifies
that every one of them is ACCEPTED (exit code 0, prints ACCEPT) by experiments/PINCE/PB/pb_check.py.
Also records two auxiliary diagnostics (unhandled UnicodeEncodeError crash in plain(); unsorted T).
"""
import copy
import json
import os
import subprocess
import sys
from flint import arb, ctx

HERE = os.path.dirname(os.path.abspath(__file__))
PB_DIR = os.path.dirname(HERE)
PY = sys.executable
CHECKER = os.path.join(PB_DIR, "pb_check.py")
OUT_DIR = os.path.join(HERE, "wrong_certs")


def run_checker(cert_path: str, extra_args: list[str] | None = None) -> tuple[int, str]:
    cmd = [PY, "-I", CHECKER, cert_path] + (extra_args or [])
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def load_json(rel_path: str) -> dict:
    with open(os.path.join(PB_DIR, rel_path), "r", encoding="utf-8") as f:
        return json.load(f)


def save_cert(name: str, data: dict) -> str:
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    return path


def main() -> None:
    b0 = load_json("B/B0_cscl_11.json")
    b1 = load_json("B/B1_nacl_bracket.json")
    b2 = load_json("B/B2_cscl_7_11_19.json")

    accepted_wrong: list[tuple[str, str, str]] = []

    # -------------------------------------------------------------------------
    # WC1: Mathematical soundness bug — wide-ball s[0] + Python max() on
    # overlapping arb balls (pb_check.py:76, 97, 101) underestimates Wmax & TAIL_D
    # -------------------------------------------------------------------------
    ctx.prec = 128
    PI = arb.pi()
    T_b1 = [3, 5, 11, 17, 29]

    def wm_at(sig: arb) -> tuple[arb, arb]:
        wm_bug = arb(1)
        wm_true = arb(1)
        for p in T_b1:
            x = arb(p) ** (-2 * sig)
            D = (1 - x) * (1 - p * x)
            al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
            vals = [
                al + (be if r == 0 else 0) + ga * (0 if (-r) % p == 0 else (1 if pow((-r) % p, (p - 1) // 2, p) == 1 else -1))
                for r in range(p)
            ]
            wm_bug *= max(abs(v) for v in vals)
            wm_true *= max(abs(v).upper() for v in vals)
        return wm_bug, wm_true

    s0_ball = arb("[2.05 +/- 0.50]")   # [1.55, 2.55], sl = 1.55 > 1.5
    s0_low = arb("1.55")               # pinpoint 1.55 inside s0_ball
    wm_bug_0, _ = wm_at(s0_ball)
    _, wm_true_155 = wm_at(s0_low)
    t0 = arb("1.0")
    N_wc1 = 1                          # valid: pi * 1 * 1.0 = 3.14159 > 2*(2.55 - 1) = 3.10
    ratio = (-PI * t0).exp() * (1 + arb(1) / N_wc1).sqrt()
    base_td = 108 / PI * arb(N_wc1 + 1).sqrt() * (-PI * t0 * N_wc1).exp() / (1 - ratio)
    td_checker_upper = (wm_bug_0 * base_td).upper()
    td_true_155_lower = (wm_true_155 * base_td).lower()
    assert td_checker_upper < td_true_155_lower, "Expected checker TAIL_D < true TAIL_D(1.55)"

    # Pick claimed TAIL_D strictly above checker's buggy bound, strictly below true TAIL_D(1.55)!
    claimed_td_0 = ((td_checker_upper + td_true_155_lower) / 2).upper()
    assert td_checker_upper < claimed_td_0 < td_true_155_lower

    wc1 = copy.deepcopy(b1)
    wc1["values"][0]["s"] = ["[2.05 +/- 0.50]", "0"]
    wc1["values"][0]["N"] = N_wc1
    wc1["values"][0]["TAIL_D"] = claimed_td_0.str(25, radius=False)
    wc1["values"][0]["TAIL_U"] = "1e-50"
    wc1["values"][0]["QERR"] = "1e-10"
    wc1["values"][0]["value_re"] = "[200.0 +/- 100.0]"
    wc1["values"][0]["sign_re"] = 1

    wc1["values"][1]["s"] = ["[3.10 +/- 0.50]", "0"]  # su = 3.60; need N=2 so pi*2*1 = 6.28 > 2*(3.6-1)=5.2
    wc1["values"][1]["N"] = 2
    wc1["values"][1]["TAIL_D"] = "1.0"
    wc1["values"][1]["TAIL_U"] = "1e-50"
    wc1["values"][1]["QERR"] = "1e-10"
    wc1["values"][1]["value_re"] = "[-200.0 +/- 100.0]"
    wc1["values"][1]["sign_re"] = -1

    p_wc1 = save_cert("wc1_wide_s_ball_underestimated_Wmax_TAIL_D.json", wc1)
    rc1, out1 = run_checker(p_wc1)
    rc1_cli, out1_cli = run_checker(p_wc1, ["2.54", "2.61"])
    print(f"WC1: checker TAIL_D={td_checker_upper.str(8)} < claimed={claimed_td_0.str(8)} < true(1.55)={td_true_155_lower.str(8)}")
    print(f"  default run: rc={rc1} ({out1}) | narrowed CLI [2.54, 2.61]: rc={rc1_cli} ({out1_cli})")
    assert rc1 == 0 and rc1_cli == 0
    accepted_wrong.append(("wc1_wide_s_ball_underestimated_Wmax_TAIL_D.json", f"rc={rc1} (and CLI 2.54 2.61 rc={rc1_cli})", out1))

    # -------------------------------------------------------------------------
    # WC2: Incomplete B2-F2 fix — explicit zero radius "[mid +/- 0]" accepted
    # EVEN AT full 256-bit precision ("prec": 256)
    # -------------------------------------------------------------------------
    wc2 = copy.deepcopy(b0)
    assert wc2["prec"] == 256
    for idx, mid_str in enumerate(["0.007659131428756325957018466", "-0.007586158173433573748234063"]):
        r = wc2["values"][idx]
        r["N"] = 105
        r["U_exact"] = "50000.0"
        r["segments"] = 16
        r["GLn"] = 75
        r["TAIL_D"] = "1e-120"
        r["TAIL_U"] = "1e-120"
        r["QERR"] = "1e-82"
        r["value_re"] = f"[{mid_str} +/- 0]"
    p_wc2 = save_cert("wc2_explicit_zero_radius_at_prec256.json", wc2)
    rc2, out2 = run_checker(p_wc2)
    print(f"WC2 (prec=256, explicit '+/- 0'): rc={rc2} ({out2})")
    assert rc2 == 0
    accepted_wrong.append(("wc2_explicit_zero_radius_at_prec256.json", f"rc={rc2}", out2))

    # -------------------------------------------------------------------------
    # WC3: Precision game / B2-F2 direct bypass — negative "prec": -99999
    # silently clamped to 128 bits, re-accepting B2-F2's GLn=42 '+/- 0' certificate
    # -------------------------------------------------------------------------
    wc3 = load_json("V2_agy_B2/custom_mutants/new3_zero_radius_value_re_masked_by_prec128.json")
    wc3["prec"] = -99999
    p_wc3 = save_cert("wc3_negative_prec_clamped128_zero_radius.json", wc3)
    rc3, out3 = run_checker(p_wc3)
    print(f"WC3 (prec=-99999 clamped to 128, GLn=42, explicit '+/- 0'): rc={rc3} ({out3})")
    assert rc3 == 0
    accepted_wrong.append(("wc3_negative_prec_clamped128_zero_radius.json", f"rc={rc3}", out3))

    # -------------------------------------------------------------------------
    # WC4: Infinite value_re ("[inf +/- 1]" / "[-inf +/- 1]") and infinite
    # stored error bounds ("TAIL_D": "inf", "TAIL_U": "inf", "QERR": "inf")
    # -------------------------------------------------------------------------
    wc4 = copy.deepcopy(b0)
    wc4["values"][0]["value_re"] = "[inf +/- 1]"
    wc4["values"][1]["value_re"] = "[-inf +/- 1]"
    for r in wc4["values"]:
        r["TAIL_D"] = "inf"
        r["TAIL_U"] = "inf"
        r["QERR"] = "inf"
    p_wc4 = save_cert("wc4_infinite_value_re_and_error_bounds.json", wc4)
    rc4, out4 = run_checker(p_wc4)
    print(f"WC4 (value_re='[+/-inf +/- 1]', TAIL_D/U/QERR='inf'): rc={rc4} ({out4})")
    assert rc4 == 0
    accepted_wrong.append(("wc4_infinite_value_re_and_error_bounds.json", f"rc={rc4}", out4))

    # -------------------------------------------------------------------------
    # WC5: Complex / non-real s written as string ("20+9.416457i", "30+9.416457i");
    # r["s"][0] and r["s"][1] index characters '2'/'3' and '0' and ignore '+9.416457i'
    # -------------------------------------------------------------------------
    wc5 = copy.deepcopy(b0)
    wc5["values"][0]["s"] = "20+9.416457i"
    wc5["values"][1]["s"] = "30+9.416457i"
    for r in wc5["values"]:
        r["TAIL_D"] = "1e-90"
        r["TAIL_U"] = "1e-60"
        r["QERR"] = "1e-40"
    p_wc5 = save_cert("wc5_complex_s_string_indexing_20_plus_9p416i.json", wc5)
    rc5, out5 = run_checker(p_wc5)
    print(f"WC5 (s='20+9.416457i' and '30+9.416457i'): rc={rc5} ({out5})")
    assert rc5 == 0
    accepted_wrong.append(("wc5_complex_s_string_indexing_20_plus_9p416i.json", f"rc={rc5}", out5))

    # -------------------------------------------------------------------------
    # WC6: Empty prime list T = [] (untwisted crystal series with no real root > 3/2)
    # and JSON boolean "q": true (True == 1)
    # -------------------------------------------------------------------------
    wc6 = copy.deepcopy(b0)
    wc6["T"] = []
    wc6["q"] = True
    for r in wc6["values"]:
        r["U_exact"] = "256.0"   # u1 = 1, 8 dyadic segments [1..256], c*U = pi*64 >= 1
        r["segments"] = 8
        r["TAIL_D"] = "1e-90"
        r["TAIL_U"] = "1e-80"
        r["QERR"] = "1e-40"
    p_wc6 = save_cert("wc6_empty_T_untwisted_boolean_q.json", wc6)
    rc6, out6 = run_checker(p_wc6)
    print(f"WC6 (T=[], q=true): rc={rc6} ({out6})")
    assert rc6 == 0
    accepted_wrong.append(("wc6_empty_T_untwisted_boolean_q.json", f"rc={rc6}", out6))

    # -------------------------------------------------------------------------
    # WC7: Non-real value_im ("[1000.0 +/- 0.1]"), violated C-fourier max_abs_diff
    # ("1e100" with ok=true), contradictory stored TAIL_D ("1000.0" >> v.rad()),
    # negative Wmax/sum_abs_What/U, and unbracketed value_re
    # -------------------------------------------------------------------------
    wc7 = copy.deepcopy(b0)
    wc7["controls"]["C-fourier"]["max_abs_diff"] = "1e100"
    for r in wc7["values"]:
        r["value_im"] = "[1000.0 +/- 0.1]"
        r["TAIL_D"] = "1000.0"
        r["Wmax"] = "-999"
        r["sum_abs_What"] = "-999"
        r["U"] = "-999"
        r["value_re"] = r["value_re"].strip("[]")
    p_wc7 = save_cert("wc7_nonreal_value_im_failed_cfourier_diff_unbracketed.json", wc7)
    rc7, out7 = run_checker(p_wc7)
    print(f"WC7 (value_im=1000i, max_abs_diff=1e100, TAIL_D=1000>>rad): rc={rc7} ({out7})")
    assert rc7 == 0
    accepted_wrong.append(("wc7_nonreal_value_im_failed_cfourier_diff_unbracketed.json", f"rc={rc7}", out7))

    # -------------------------------------------------------------------------
    # WC8: JSON type tricks (booleans, float truncation, non-string s) +
    # Unicode Arabic-Indic / Fullwidth digits ("٢٥٦", "٧٢", "４０")
    # -------------------------------------------------------------------------
    wc8 = copy.deepcopy(b0)
    wc8["q"] = 11.0
    wc8["prec"] = "٢٥٦"
    wc8["values"][0]["s"] = [1.873, False]
    wc8["values"][0]["N"] = "٧٢"
    wc8["values"][0]["GLn"] = "４０"
    wc8["values"][0]["segments"] = 15.0
    wc8["values"][0]["sign_re"] = True
    wc8["values"][0]["TAIL_D"] = True
    wc8["values"][0]["TAIL_U"] = True
    wc8["values"][0]["QERR"] = True

    wc8["values"][1]["s"] = [1.893, 0.0]
    wc8["values"][1]["N"] = 72.99
    wc8["values"][1]["GLn"] = 40.99
    wc8["values"][1]["segments"] = 15.0
    wc8["values"][1]["sign_re"] = -1.0
    wc8["values"][1]["TAIL_D"] = 1.0
    wc8["values"][1]["TAIL_U"] = 1.0
    wc8["values"][1]["QERR"] = 1.0

    p_wc8 = save_cert("wc8_json_types_floats_booleans_unicode_digits.json", wc8)
    rc8, out8 = run_checker(p_wc8)
    print(f"WC8 (Unicode digits + booleans + truncated floats): rc={rc8} ({out8})")
    assert rc8 == 0
    accepted_wrong.append(("wc8_json_types_floats_booleans_unicode_digits.json", f"rc={rc8}", out8))

    # -------------------------------------------------------------------------
    # Auxiliary diagnostics (saved in aux_certs/, not counted as wrong-certificate false accepts)
    # -------------------------------------------------------------------------
    print("\n=== Auxiliary Diagnostics ===")
    aux_dir = os.path.join(HERE, "aux_certs")
    os.makedirs(aux_dir, exist_ok=True)
    # Aux A: Unsorted T ([19, 11, 7]) matching q = 1463 on B2 (mathematically equivalent set)
    aux_t = copy.deepcopy(b2)
    aux_t["T"] = [19, 11, 7]
    p_aux_t = os.path.join(aux_dir, "aux_unsorted_T_B2.json")
    with open(p_aux_t, "w", encoding="utf-8") as f:
        json.dump(aux_t, f, indent=1)
    rc_t, out_t = run_checker(p_aux_t)
    print(f"Aux A (Unsorted T=[19,11,7], q=1463): rc={rc_t} ({out_t})")
    assert rc_t == 0

    print(f"\nSUMMARY: {len(accepted_wrong)} distinct wrong certificates ACCEPTED (rc=0) by dc1c038 pb_check.py:")
    for fname, rc_info, msg in accepted_wrong:
        print(f"  - {fname}: {rc_info} -> {msg}")


if __name__ == "__main__":
    main()
