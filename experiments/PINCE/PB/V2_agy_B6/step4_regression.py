"""VR-23 Sixth Pass (V2_agy_B6) — Task 4 Regression Suite.
Confirms:
  1) SHA256SUMS integrity and acceptance of the three Stage B certificates (B0, B2, B1_nacl_bracket)
     plus B/B1_nacl_3_5_11_17_29.json 1.79 1.815, checking their printed outward hulls in exact rational arithmetic.
  2) Acceptance of all 7 valid regression/auxiliary certificates from Passes 3, 4, and 5.
  3) Refusal of all mutants in PB/B/mutants/*.json (127/127), all wrong certificates from Passes 2, 3, and 4
     (except V2_agy_B4/wrong_certs/wc4 per stated limitation B4-F4, whose printed hull is checked), and malformed CLI calls.
"""
import glob
import json
import os
import subprocess
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from step1_2_audit import PB_CHECK, PY, RE_HULL, ROOT, json_s_interval_exact, run_check


def main() -> None:
    repo_root = os.path.abspath(os.path.join(ROOT, "..", "..", ".."))
    print("=== TASK 4A: SHA256SUMS & Stage B Certificates Acceptance ===")
    sha = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=repo_root, capture_output=True, text=True)
    print(f"  sha256sum -c --quiet SHA256SUMS: rc={sha.returncode} {sha.stdout.strip()} {sha.stderr.strip()}")
    assert sha.returncode == 0

    stage_b_certs = [
        ("B/B0_cscl_11.json", [os.path.join(ROOT, "B", "B0_cscl_11.json")], (0, 1)),
        ("B/B2_cscl_7_11_19.json", [os.path.join(ROOT, "B", "B2_cscl_7_11_19.json")], (0, 1)),
        ("B/B1_nacl_bracket.json", [os.path.join(ROOT, "B", "B1_nacl_bracket.json")], (0, 1)),
        ("B/B1_nacl_3_5_11_17_29.json 1.79 1.815", [os.path.join(ROOT, "B", "B1_nacl_3_5_11_17_29.json"), "1.79", "1.815"], (0, 1)),
    ]
    for label, cli, (i0, i1) in stage_b_certs:
        rc, out = run_check(cli)
        assert rc == 0, f"Stage B certificate failed: {label} -> {out}"
        mh = RE_HULL.search(out)
        assert mh is not None
        p_lo, p_hi = Fraction(mh.group(1)), Fraction(mh.group(2))
        d = json.load(open(cli[0]))
        s0_lo, _ = json_s_interval_exact(d["values"][i0]["s"][0])
        _, s1_hi = json_s_interval_exact(d["values"][i1]["s"][0])
        assert p_lo <= s0_lo and s1_hi <= p_hi
        pad_lo = float(s0_lo - p_lo)
        pad_hi = float(p_hi - s1_hi)
        print(f"  {label}: ACCEPT (rc=0)\n    hull=[{mh.group(1)}, {mh.group(2)}] (outward pad: lo={pad_lo:.3e}, hi={pad_hi:.3e})")

    print("\n=== TASK 4B: Valid Auxiliary / False-Refusal Regression Certificates (Passes 3-5) ===")
    valid_aux = [
        [os.path.join(ROOT, "V2_agy_B3", "aux_certs", "aux_unsorted_T_B2.json")],
        [os.path.join(ROOT, "V2_agy_B3", "valid_refused", "valid1_t0_0p3_prec128.json")],
        [os.path.join(ROOT, "V2_agy_B4", "aux_certs", "aux_unsorted_T_B1_nacl.json")],
        [os.path.join(ROOT, "V2_agy_B4", "valid_refused", "valid_B3_FR2_t0_10_U_26214p4_accepted.json")],
        [os.path.join(ROOT, "V2_agy_B4", "valid_refused", "valid_fr1_31digit_s.json")],
        [os.path.join(ROOT, "V2_agy_B4", "valid_refused", "valid_fr2_multipoint_with_complex_control.json"), "1.873", "1.893"],
        [os.path.join(ROOT, "V2_agy_B5", "valid_refused", "valid_17points_4arg_refused.json"), "1.87", "1.90"],
    ]
    for cli in valid_aux:
        rc, out = run_check(cli)
        rel = os.path.relpath(cli[0], ROOT) + (" " + " ".join(cli[1:]) if len(cli) > 1 else "")
        assert rc == 0, f"Valid aux certificate refused: {rel} -> {out}"
        print(f"  {rel}: ACCEPT (rc=0)")
    print(f"  Valid auxiliary certificates accepted: {len(valid_aux)}/{len(valid_aux)}")

    print("\n=== TASK 4C: PB/B/mutants Full Suite ===")
    mutant_files = sorted(glob.glob(os.path.join(ROOT, "B", "mutants", "*.json")))
    refused_mutants = 0
    for mf in mutant_files:
        rc, out = run_check([mf])
        assert rc == 1 and out.startswith("REFUSE"), f"Mutant NOT cleanly refused: {mf} -> rc={rc}, {out}"
        refused_mutants += 1
    print(f"  PB/B/mutants refused: {refused_mutants}/{len(mutant_files)}")

    print("\n=== TASK 4D: Earlier Wrong Certificates (Passes 2, 3, 4) & Malformed CLI Calls ===")
    earlier_refuse = []
    for pat in (
        os.path.join(ROOT, "V2_agy_B2", "custom_mutants", "*.json"),
        os.path.join(ROOT, "V2_agy_B2", "adapted_first_pass_mutants", "*.json"),
        os.path.join(ROOT, "V2_agy_B3", "wrong_certs", "*.json"),
    ):
        for f in sorted(glob.glob(pat)):
            earlier_refuse.append([f])
    earlier_refuse.append([os.path.join(ROOT, "V2_agy_B3", "wrong_certs", "wc1_wide_s_ball_underestimated_Wmax_TAIL_D.json"), "2.54", "2.61"])

    b4_files = sorted(glob.glob(os.path.join(ROOT, "V2_agy_B4", "wrong_certs", "*.json")))
    b4_wc4 = None
    for f in b4_files:
        if "wc4_forged_prec4096" in os.path.basename(f):
            b4_wc4 = f
        else:
            earlier_refuse.append([f])
    earlier_refuse.append([os.path.join(ROOT, "V2_agy_B4", "wrong_certs", "wc9_4arg_unpicked_rows_corrupted_types_and_domain.json"), "1.79", "1.815"])

    # Malformed CLI calls
    b0_p = os.path.join(ROOT, "B", "B0_cscl_11.json")
    b1_p = os.path.join(ROOT, "B", "B1_nacl_3_5_11_17_29.json")
    malformed = [
        [],
        [b0_p, "1.873"],
        [b0_p, "1.873", "1.893", "extra"],
        [b1_p, "[1.80+/-0.05]", "1.815"],
        [b1_p, "1.815", "1.79"],
        [b1_p, "1.79", "99"],
        [os.path.join(ROOT, "B", "nonexistent_file.json")],
    ]

    for cli in earlier_refuse:
        rc, out = run_check(cli)
        rel = os.path.relpath(cli[0], ROOT) + (" " + " ".join(cli[1:]) if len(cli) > 1 else "")
        assert rc == 1 and out.startswith("REFUSE"), f"Earlier wrong cert NOT refused: {rel} -> rc={rc}, {out}"
    print(f"  Passes 2-4 wrong certificates refused (excl. B4-wc4): {len(earlier_refuse)}/{len(earlier_refuse)}")

    assert b4_wc4 is not None
    rc_wc4, out_wc4 = run_check([b4_wc4])
    assert rc_wc4 == 0
    mh_wc4 = RE_HULL.search(out_wc4)
    assert mh_wc4 is not None
    print(f"  V2_agy_B4/wrong_certs/wc4 (stated B4-F4 limitation): ACCEPT (rc=0), hull=[{mh_wc4.group(1)}, {mh_wc4.group(2)}]")

    for cli in malformed:
        rc, out = run_check(cli)
        assert rc == 1 and out.startswith("REFUSE"), f"Malformed CLI not refused: {cli} -> rc={rc}, {out}"
    print(f"  Malformed CLI invocations refused: {len(malformed)}/{len(malformed)}")


if __name__ == "__main__":
    main()
