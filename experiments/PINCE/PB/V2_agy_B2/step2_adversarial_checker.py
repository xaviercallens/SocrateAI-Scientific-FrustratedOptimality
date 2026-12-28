"""VR-23 Second Pass — Step 2: Adversarial audit of rewritten pb_check.py (F2).
1. Re-runs all 33 producer mutants in experiments/PINCE/PB/B/mutants/.
2. Adapts all 7 first-pass custom mutants from V2_agy_B/custom_mutants/ to the new U_exact format
   (and updated 16x QERR baseline so they test the intended check rather than failing trivially on U_exact/F1)
   and verifies all 7 are refused.
3. Generates 8 NEW adversarial wrong certificates in V2_agy_B2/custom_mutants/ specifically designed
   to probe remaining attack surfaces in pb_check.py, runs pb_check.py on each, and reports any accepted certificate.
"""
import copy
import glob
import json
import os
import subprocess
import sys
from flint import arb

PY = sys.executable
CHECKER = "experiments/PINCE/PB/pb_check.py"
BASE_B0 = "experiments/PINCE/PB/B/B0_cscl_11.json"
BASE_B1 = "experiments/PINCE/PB/B/B1_nacl_bracket.json"
BASE_B2 = "experiments/PINCE/PB/B/B2_cscl_7_11_19.json"

OUT_DIR = "experiments/PINCE/PB/V2_agy_B2"
ADAPTED_DIR = os.path.join(OUT_DIR, "adapted_first_pass_mutants")
CUSTOM_DIR = os.path.join(OUT_DIR, "custom_mutants")
os.makedirs(ADAPTED_DIR, exist_ok=True)
os.makedirs(CUSTOM_DIR, exist_ok=True)


def run_checker(cert_path: str, extra_args: list[str] | None = None) -> tuple[int, str]:
    cmd = [PY, "-I", CHECKER, cert_path] + (extra_args or [])
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    out = (p.stdout + p.stderr).strip().replace("\n", " | ")
    return p.returncode, out


def check_33_producer_mutants() -> None:
    print("=== 1. Re-running all producer mutants in experiments/PINCE/PB/B/mutants/ ===")
    files = sorted(glob.glob("experiments/PINCE/PB/B/mutants/*.json"))
    print(f"  Found {len(files)} JSON files in experiments/PINCE/PB/B/mutants/")
    accepted = []
    for i, f in enumerate(files):
        rc, out = run_checker(f)
        if rc == 0:
            accepted.append((f, out))
        if i < 6 or i >= 30:  # print sample + verify all 33
            print(f"  [{i+1:02d}/33] {os.path.basename(f)}: rc={rc} -> {out[:110]}")
    print(f"  Summary: {len(files) - len(accepted)}/{len(files)} refused, {len(accepted)} accepted.")
    assert not accepted, f"Producer mutants accepted: {accepted}"


def adapt_and_run_first_pass_mutants() -> None:
    print("\n=== 2. First-pass custom mutants (V2_agy_B/custom_mutants/) adapted to U_exact + 16x QERR ===")
    b0 = json.load(open(BASE_B0))
    b1 = json.load(open(BASE_B1))
    b2 = json.load(open(BASE_B2))

    adapted = {}

    # 1. loophole1_unchecked_q: B2 with q forged to 1, U_exact="300.0", tiny TAIL_U/QERR
    m = copy.deepcopy(b2)
    m["q"] = 1
    for r in m["values"]:
        r["U"] = "300.0"
        r["U_exact"] = "300.0"
        r["TAIL_U"] = "1e-80"
        r["QERR"] = "1e-40"
    adapted["loophole1_unchecked_q_adapted.json"] = m

    # 2. loophole2a_reversed_bracket: B0 with reversed points
    m = copy.deepcopy(b0)
    m["values"] = m["values"][::-1]
    adapted["loophole2a_reversed_bracket_adapted.json"] = m

    # 3. loophole2b_identical_s_opposite_values: B0 with identical s_a == s_b and opposite signs
    m = copy.deepcopy(b0)
    m["values"][1]["s"] = copy.deepcopy(m["values"][0]["s"])
    m["values"][1]["TAIL_D"] = m["values"][0]["TAIL_D"]
    m["values"][1]["TAIL_U"] = m["values"][0]["TAIL_U"]
    m["values"][1]["QERR"] = m["values"][0]["QERR"]
    adapted["loophole2b_identical_s_opposite_values_adapted.json"] = m

    # 4. loophole3_negative_tail_d_zero_radius: B1 with t0="0.0001", N=1, TAIL_D="0", zero radius
    m = copy.deepcopy(b1)
    m["values"][0]["value_re"] = "0.095770295471"
    m["values"][1]["value_re"] = "-0.085552474735"
    for r in m["values"]:
        r["t0"] = "0.0001"
        r["N"] = 1
        r["TAIL_D"] = "0"
    adapted["loophole3_negative_tail_d_zero_radius_adapted.json"] = m

    # 5. wrong_B0_T11_13_same_q_stored_bounds: B0 with T=[11, 13], q=11
    m = copy.deepcopy(b0)
    m["T"] = [11, 13]
    adapted["wrong_B0_T11_13_same_q_stored_bounds_adapted.json"] = m

    # 6. wrong_B0_different_T_stored_bounds: B0 with T=[11, 13], q=143, keeping B0's stored bounds
    m = copy.deepcopy(b0)
    m["T"] = [11, 13]
    m["q"] = 143
    adapted["wrong_B0_different_T_stored_bounds_adapted.json"] = m

    # 7. wrong_B1_radius_shrunk_10x: B1 (new format) with value_re radius shrunk 10x (~5.16e-14 < 2.83e-13)
    m = copy.deepcopy(b1)
    m["values"][0]["value_re"] = "[0.095770295471 +/- 5.16e-14]"
    m["values"][1]["value_re"] = "[-0.085552474735 +/- 6.59e-14]"
    adapted["wrong_B1_radius_shrunk_10x_adapted.json"] = m

    for name, obj in adapted.items():
        path = os.path.join(ADAPTED_DIR, name)
        json.dump(obj, open(path, "w"), indent=1)
        rc, out = run_checker(path)
        print(f"  {name}: rc={rc} -> {out}")
        assert rc == 1, f"Adapted first-pass mutant unexpectedly ACCEPTED: {name}"


def test_new_adversarial_certificates() -> None:
    print("\n=== 3. Testing 8 NEW adversarial wrong certificates designed against rewritten pb_check.py ===")
    b0 = json.load(open(BASE_B0))
    b1 = json.load(open(BASE_B1))

    new_certs = {}

    # NEW-1 (Targeted exploit): Wide ball t0="[0.500005 +/- 0.499995]" (interval [1e-5, 1.0], containing t0=1.0!)
    # with GLn=1 (1-point quadrature!), QERR="0", and value_re radius 1e-60 on B0.
    # At t0=1.0 in [1e-5, 1.0], 1-point GL on [1, 24650] has massive error (> 1.0), completely invalidating the sign!
    # Yet u1 = 1/t0 = [1.0, 100000.0] makes `while u1 < U:` (100000 < 24649.9) immediately False -> qerr = 0!
    m = copy.deepcopy(b0)
    for idx, sign_mid in ((0, "0.007659131428756325957018466"), (1, "-0.007586158173433573748234063")):
        r = m["values"][idx]
        r["t0"] = "[0.500005 +/- 0.499995]"
        r["N"] = 10000000
        r["GLn"] = 1
        r["QERR"] = "0"
        r["TAIL_D"] = "1e-100"
        r["value_re"] = f"[{sign_mid} +/- 1e-60]"
    new_certs["new1_wide_t0_ball_GLn1_zero_QERR.json"] = m

    # NEW-2 (Targeted exploit): Wide ball U_exact="[12425 +/- 12225]" ([200, 24650]) with exact t0="0.0049" (u1=204.08)
    # and GLn=1, QERR="0"! For U=24650 in U_exact, [204.08, 24650] spans 7 dyadic segments with GLn=1 (huge error!),
    # while TAIL_U is only claimed as exp(-c*200)-level (or even better: U_exact="[24650 +/- 1000]" = [23650, 25650]
    # with t0=1/24000 = "0.000041666666666666666667", N=10000000, GLn=1, QERR="0": u1=24000 overlaps [23650, 25650],
    # so `while u1 < U:` is False -> qerr=0 even though U reaches 25650 > 24000, and TAIL_U is ~1e-63 so radius=1e-60!).
    m = copy.deepcopy(b0)
    for idx, sign_mid in ((0, "0.007659131428756325957018466"), (1, "-0.007586158173433573748234063")):
        r = m["values"][idx]
        r["t0"] = "0.000041666666666666666667"  # u1 = 24000
        r["N"] = 10000000
        r["U_exact"] = "[24650 +/- 1000]"  # [23650, 25650]: contains U=25650 > u1=24000!
        r["GLn"] = 1
        r["QERR"] = "0"
        r["TAIL_D"] = "1e-100"
        r["TAIL_U"] = "1e-60"
        r["value_re"] = f"[{sign_mid} +/- 1e-58]"
    new_certs["new2_wide_U_exact_ball_GLn1_zero_QERR.json"] = m

    # NEW-3 (Targeted exploit): 256-bit certificate ("prec": 256) with EXPLICIT ZERO RADIUS `+/- 0` in value_re!
    # Keep B0's exact midpoints with `+/- 0` and GLn=42 (required scaled error bound = 2.65e-43).
    # At the certificate's 256-bit precision, `[0.007659131428756325957018466 +/- 0]` has radius ~1e-80 << 2.65e-43.
    # Because pb_check.py hardcodes ctx.prec = 128 (ignoring d["prec"] = 256), parsing the 0-radius decimal string at
    # 128 bits creates a spurious 128-bit rounding radius (~2.51e-42 > 2.65e-43) that masks the zero error radius!
    m = copy.deepcopy(b0)
    for r in m["values"]:
        r["GLn"] = 42
    m["values"][0]["value_re"] = "[0.007659131428756325957018466 +/- 0]"
    m["values"][1]["value_re"] = "[-0.007586158173433573748234063 +/- 0]"
    new_certs["new3_zero_radius_value_re_masked_by_prec128.json"] = m

    # NEW-4 (Targeted exploit): Self-contradictory / negative-bound certificate:
    # C-fourier ok=False, sign_re=-1 on BOTH rows (claiming NO sign change!), Wmax="0", sum_abs_What="0", segments=0,
    # U="0", and negative-midpoint error bounds "[-1000 +/- 1001]".
    m = copy.deepcopy(b0)
    m["controls"]["C-fourier"]["ok"] = False
    for r in m["values"]:
        r["sign_re"] = -1
        r["Wmax"] = "0"
        r["sum_abs_What"] = "0"
        r["segments"] = 0
        r["U"] = "0"
        r["TAIL_D"] = "[-1000 +/- 1001]"
        r["TAIL_U"] = "[-1000 +/- 1001]"
        r["QERR"] = "[-1000 +/- 1001]"
    new_certs["new4_contradictory_metadata_and_negative_bounds.json"] = m

    # NEW-5 (Sanity attack — must be REFUSED): Even prime 2 in T ([2, 11], q=22)
    m = copy.deepcopy(b0)
    m["T"] = [2, 11]
    m["q"] = 22
    new_certs["new5_even_prime_2_in_T.json"] = m

    # NEW-6 (Sanity attack — must be REFUSED): Carmichael odd composite 561 in T
    m = copy.deepcopy(b0)
    m["T"] = [561]
    m["q"] = 561
    new_certs["new6_carmichael_561_in_T.json"] = m

    # NEW-7 (Sanity attack — must be REFUSED): Complex point s_a = 1.873 + 1e-30 i
    m = copy.deepcopy(b0)
    m["values"][0]["s"][1] = "1e-30"
    new_certs["new7_tiny_nonzero_imag_s.json"] = m

    # NEW-8 (Sanity attack — must be REFUSED): B1 with radius 2.5e-13 (above old 1x bound 1.8e-14, below new 16x bound 2.83e-13)
    m = copy.deepcopy(b1)
    m["values"][0]["value_re"] = "[0.095770295471 +/- 2.50e-13]"
    m["values"][1]["value_re"] = "[-0.085552474735 +/- 2.50e-13]"
    new_certs["new8_B1_radius_between_1x_and_16x_QERR.json"] = m

    accepted_new = []
    for name, obj in new_certs.items():
        path = os.path.join(CUSTOM_DIR, name)
        json.dump(obj, open(path, "w"), indent=1)
        rc, out = run_checker(path)
        status = "ACCEPTED (BYPASS!)" if rc == 0 else "REFUSED (OK)"
        print(f"  {name}: rc={rc} [{status}] -> {out}")
        if rc == 0:
            accepted_new.append(name)

    # Also test CLI argument edge cases on B1 3-point certificate
    print("\n=== 4. Testing CLI argument selection edge cases on 3-point B1_nacl_3_5_11_17_29.json ===")
    b1_3pt = "experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json"
    for target, args in (
        (b1_3pt, ["1.79", "1.815"]),          # valid
        (b1_3pt, ["1.815", "1.79"]),          # reversed CLI args s_a > s_b!
        (b1_3pt, ["1.79"]),                   # wrong arg count on 3pt file
        (BASE_B0, ["999"]),                   # wrong arg count (3 argv) on 2pt file: silently ignores '999'!
        (BASE_B0, ["998", "999", "extra"]),   # wrong arg count (5 argv) on 2pt file: silently ignores '998 999 extra'!
        (b1_3pt, ["[1.80 +/- 0.05]", "99"]),  # single wide CLI ball matching TWO rows while 2nd CLI arg '99' is absent!
    ):
        rc, out = run_checker(target, args)
        print(f"  pb_check.py {os.path.basename(target)} {args}: rc={rc} -> {out}")

    print(f"\nSummary of NEW wrong certificates: {len(accepted_new)}/{len(new_certs)} ACCEPTED by pb_check.py: {accepted_new}")


if __name__ == "__main__":
    check_33_producer_mutants()
    adapt_and_run_first_pass_mutants()
    test_new_adversarial_certificates()
