"""VR-23 Fourth Pass (V2_agy_B4) — Step 1: Audit of dc1c038..ea3a074 diff on pb_check.py.
Checks:
1. Closure status of B3-F1..F8 (V2_agy_B3/wrong_certs/wc1..wc8) and B3-FR1..FR2 (V2_agy_B3/valid_refused/valid1..valid2 + non-zero sibling t0=10, U=26214.4).
2. Two new false refusals of valid certificates produced directly by pb_stageB.py:
   - valid_fr1_31digit_s.json: pb_stageB.py on a valid 32-digit real point s = 1.8731234567890123456789012345678 (s.real.str(30) truncation radius 2.21e-30 > 1.873 * 2^-100 = 1.48e-30).
   - valid_fr2_multipoint_with_complex_control.json: pb_stageB.py on two valid real bracket points 1.873, 1.893 plus a valid complex point 2.0+1.0i, checked with 'pb_check.py <cert> 1.873 1.893' (refused because line 136 rejects non-real points before 4-arg selection on lines 137-144).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PB_DIR = os.path.dirname(HERE)
CHECK = os.path.join(PB_DIR, "pb_check.py")
STAGEB = os.path.join(PB_DIR, "pb_stageB.py")
B3_DIR = os.path.join(PB_DIR, "V2_agy_B3")
VR_DIR = os.path.join(HERE, "valid_refused")
os.makedirs(VR_DIR, exist_ok=True)
PY = sys.executable


def run_check(args: list[str]) -> tuple[int, str]:
    p = subprocess.run([PY, "-I", CHECK, *args], capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().replace("\n", " | ")
    return p.returncode, out


def main() -> None:
    lines: list[str] = []
    lines.append("=== 1. Re-test V2_agy_B3/wrong_certs (B3-F1..F8) ===")
    wc_dir = os.path.join(B3_DIR, "wrong_certs")
    for fn in sorted(os.listdir(wc_dir)):
        if not fn.endswith(".json"):
            continue
        rc, out = run_check([os.path.join(wc_dir, fn)])
        lines.append(f"{fn}: rc={rc} -> {out}")
    rc_4arg, out_4arg = run_check([os.path.join(wc_dir, "wc1_wide_s_ball_underestimated_Wmax_TAIL_D.json"), "2.54", "2.61"])
    lines.append(f"wc1 (4-arg 2.54 2.61): rc={rc_4arg} -> {out_4arg}")

    lines.append("\n=== 2. Re-test V2_agy_B3/valid_refused (B3-FR1..FR2) + non-zero FR2 sibling ===")
    for fn in ("valid1_t0_0p3_prec128.json", "valid2_t0_10_U_1638p4.json"):
        rc, out = run_check([os.path.join(B3_DIR, "valid_refused", fn)])
        lines.append(f"{fn}: rc={rc} -> {out}")

    fr2_nonzero = os.path.join(VR_DIR, "valid_B3_FR2_t0_10_U_26214p4_accepted.json")
    p_sb = subprocess.run(
        [PY, "-I", STAGEB, "cscl", "11", fr2_nonzero, "1.873", "1.893", "--t0=10", "--U=26214.4"],
        capture_output=True, text=True,
    )
    rc_fr2, out_fr2 = run_check([fr2_nonzero])
    lines.append(f"valid_B3_FR2_t0_10_U_26214p4_accepted.json (stageB rc={p_sb.returncode}): check rc={rc_fr2} -> {out_fr2}")

    lines.append("\n=== 3. New False Refusals of Valid pb_stageB.py Certificates ===")
    # False refusal 1: >30-digit real point s in (1.5, 6.33)
    fr_new1 = os.path.join(VR_DIR, "valid_fr1_31digit_s.json")
    p1 = subprocess.run(
        [PY, "-I", STAGEB, "cscl", "11", fr_new1, "1.8731234567890123456789012345678", "1.893"],
        capture_output=True, text=True,
    )
    rc1, out1 = run_check([fr_new1])
    lines.append(f"valid_fr1_31digit_s.json (stageB rc={p1.returncode}): check rc={rc1} -> {out1}")

    # False refusal 2: multi-point pb_stageB.py certificate containing a complex point, checked on its two real points
    fr_new2 = os.path.join(VR_DIR, "valid_fr2_multipoint_with_complex_control.json")
    p2 = subprocess.run(
        [PY, "-I", STAGEB, "cscl", "11", fr_new2, "1.873", "1.893", "2.0+1.0i"],
        capture_output=True, text=True,
    )
    rc2, out2 = run_check([fr_new2, "1.873", "1.893"])
    lines.append(f"valid_fr2_multipoint_with_complex_control.json 1.873 1.893 (stageB rc={p2.returncode}): check rc={rc2} -> {out2}")

    report = "\n".join(lines) + "\n"
    out_path = os.path.join(HERE, "step1_diff_audit_output.txt")
    with open(out_path, "w") as f:
        f.write(report)
    print(report, end="")


if __name__ == "__main__":
    main()
