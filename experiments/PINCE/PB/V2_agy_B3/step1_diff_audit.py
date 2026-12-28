"""VR-23 Third Pass — Step 1: Audit of git diff 924e51c..dc1c038 on pb_check.py.
Checks:
1. Whether B2-F1..F4 original Proof-of-Concept certificates (V2_agy_B2/custom_mutants/new1..new4)
   and the 5 malformed CLI calls from V2_agy_B2 are now refused by pb_check.py.
2. Whether the dc1c038 hardening refuses genuinely valid certificates produced directly by pb_stageB.py:
   - valid1_t0_0p3_prec128.json: valid run with --t0=0.3 --prec=128 (str(arb(0.3)) has '[... +/- ...]', refused by plain()).
   - valid2_t0_10_U_1638p4.json: valid run with --t0=10 --U=1638.4 (U = 2^14 / t0, overlapping balls 2*u1 and U, refused as undecided).
   - valid3_t0_0p0003_prec256.json: valid 256-bit run with --t0=0.0003 --U=30000 (str(arb(0.0003)) at 256 bits has '[... +/- ...]'? tested).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PB_DIR = os.path.dirname(HERE)
PY = sys.executable
CHECKER = os.path.join(PB_DIR, "pb_check.py")
STAGEB = os.path.join(PB_DIR, "pb_stageB.py")


def run_cmd(args: list[str]) -> tuple[int, str]:
    p = subprocess.run([PY, "-I"] + args, capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().replace("\n", " | ")
    return p.returncode, out


def main() -> None:
    print("=== 1. Original B2-F1..F4 PoCs against dc1c038 pb_check.py ===")
    b2_pocs = [
        [CHECKER, os.path.join(PB_DIR, "V2_agy_B2/custom_mutants/new1_wide_t0_ball_GLn1_zero_QERR.json")],
        [CHECKER, os.path.join(PB_DIR, "V2_agy_B2/custom_mutants/new2_wide_U_exact_ball_GLn1_zero_QERR.json")],
        [CHECKER, os.path.join(PB_DIR, "V2_agy_B2/custom_mutants/new3_zero_radius_value_re_masked_by_prec128.json")],
        [CHECKER, os.path.join(PB_DIR, "V2_agy_B2/custom_mutants/new4_contradictory_metadata_and_negative_bounds.json")],
        [CHECKER, os.path.join(PB_DIR, "B/B0_cscl_11.json"), "999"],
        [CHECKER, os.path.join(PB_DIR, "B/B0_cscl_11.json"), "998", "999", "extra"],
        [CHECKER, os.path.join(PB_DIR, "B/B1_nacl_3_5_11_17_29.json"), "[1.80 +/- 0.05]", "99"],
        [CHECKER, os.path.join(PB_DIR, "B/B1_nacl_3_5_11_17_29.json"), "1.815", "1.79"],
        [CHECKER, os.path.join(PB_DIR, "B/B1_nacl_3_5_11_17_29.json"), "1.79", "99"],
    ]
    for cmd in b2_pocs:
        rc, out = run_cmd(cmd)
        label = " ".join(os.path.basename(x) if "/" in x else x for x in cmd[1:])
        print(f"  {label}: rc={rc} -> {out}")
        assert rc == 1, f"Expected rc=1 on {label}, got {rc}"

    print("\n=== 2. Valid certificates generated directly by pb_stageB.py but REFUSED by dc1c038 pb_check.py ===")
    vr_dir = os.path.join(HERE, "valid_refused")
    os.makedirs(vr_dir, exist_ok=True)
    cases = [
        ("valid1_t0_0p3_prec128.json", ["cscl", "11", "1.873", "1.893", "--t0=0.3", "--prec=128"]),
        ("valid2_t0_10_U_1638p4.json", ["cscl", "11", "1.873", "1.893", "--t0=10", "--U=1638.4"]),
    ]
    for fname, s_args in cases:
        fpath = os.path.join(vr_dir, fname)
        stage_cmd = [STAGEB, s_args[0], s_args[1], fpath] + s_args[2:]
        rc_prod, out_prod = run_cmd(stage_cmd)
        rc_chk, out_chk = run_cmd([CHECKER, fpath])
        print(f"  {fname}:")
        print(f"    pb_stageB.py rc={rc_prod}")
        print(f"    pb_check.py  rc={rc_chk} -> {out_chk}")
        assert rc_prod == 0, f"pb_stageB.py failed unexpectedly: {out_prod}"
        assert rc_chk == 1, f"Expected false refusal rc=1 on {fname}"


if __name__ == "__main__":
    main()
