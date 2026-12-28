"""VR-23 Fourth Pass (V2_agy_B4) — Step 3: Acceptance and Regression Suite.
1. Verifies SHA-256 integrity of unchanged Stage-B certificates against SHA256SUMS and zero git diff vs dc1c038.
2. Confirms pb_check.py accepts B0_cscl_11.json, B2_cscl_7_11_19.json, B1_nacl_bracket.json, and
   'B1_nacl_3_5_11_17_29.json 1.79 1.815'.
3. Re-runs ALL 103 mutants in PB/B/mutants/ (102 pb_mutants.py mutants + Cmut2_cscl_11.json),
   ALL 15 earlier second-pass wrong certificates (V2_agy_B2/custom_mutants + adapted_first_pass_mutants),
   ALL 8 third-pass wrong certificates (V2_agy_B3/wrong_certs), and 6 malformed CLI invocations.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PB_DIR = os.path.dirname(HERE)
REPO_ROOT = os.path.abspath(os.path.join(PB_DIR, "..", "..", ".."))
CHECK = os.path.join(PB_DIR, "pb_check.py")
B_DIR = os.path.join(PB_DIR, "B")
PY = sys.executable


def run_check(args: list[str]) -> tuple[int, str]:
    p = subprocess.run([PY, "-I", CHECK, *args], capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().replace("\n", " | ")
    return p.returncode, out


def check_dir_all_refused(label: str, dpath: str) -> tuple[int, int, list[str]]:
    files = sorted(fn for fn in os.listdir(dpath) if fn.endswith(".json"))
    refused = 0
    bad = []
    for fn in files:
        rc, out = run_check([os.path.join(dpath, fn)])
        if rc == 1 and out.startswith("REFUSE"):
            refused += 1
        else:
            bad.append(f"  UNEXPECTED on {fn}: rc={rc} -> {out}")
    return refused, len(files), bad


def main() -> None:
    lines: list[str] = ["=== Step 3: Valid Certificate Acceptance & Mutant Regression Suite ==="]

    # 0. Verify certificates unchanged in dc1c038..ea3a074 and SHA256SUMS clean
    cert_paths = [
        "experiments/PINCE/PB/B/B0_cscl_11.json",
        "experiments/PINCE/PB/B/B2_cscl_7_11_19.json",
        "experiments/PINCE/PB/B/B1_nacl_bracket.json",
        "experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json",
    ]
    p_diff = subprocess.run(
        ["git", "diff", "dc1c038", "ea3a074", "--", *cert_paths],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    p_sha = subprocess.run(
        ["sha256sum", "-c", "--quiet", "SHA256SUMS"],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    lines.append(f"Certificate diff dc1c038..ea3a074 lines: {len(p_diff.stdout.splitlines())} (rc={p_diff.returncode})")
    lines.append(f"sha256sum -c --quiet SHA256SUMS: rc={p_sha.returncode} {p_sha.stdout.strip()} {p_sha.stderr.strip()}".strip())
    assert p_diff.returncode == 0 and p_diff.stdout == ""
    assert p_sha.returncode == 0

    # 1. Valid certificates
    lines.append("\n--- 1. Valid Stage-B Certificates ---")
    valid_calls = [
        ([os.path.join(B_DIR, "B0_cscl_11.json")], "B/B0_cscl_11.json"),
        ([os.path.join(B_DIR, "B2_cscl_7_11_19.json")], "B/B2_cscl_7_11_19.json"),
        ([os.path.join(B_DIR, "B1_nacl_bracket.json")], "B/B1_nacl_bracket.json"),
        ([os.path.join(B_DIR, "B1_nacl_3_5_11_17_29.json"), "1.79", "1.815"], "B/B1_nacl_3_5_11_17_29.json 1.79 1.815"),
    ]
    for args, label in valid_calls:
        rc, out = run_check(args)
        lines.append(f"{label}: rc={rc} -> {out}")
        assert rc == 0 and out == "ACCEPT", f"Valid certificate failed: {label}: {out}"

    # 2. Mutant and earlier wrong-certificate suites
    lines.append("\n--- 2. Mutant & Earlier Wrong-Certificate Suites ---")
    suites = [
        ("PB/B/mutants", os.path.join(B_DIR, "mutants")),
        ("V2_agy_B2/custom_mutants", os.path.join(PB_DIR, "V2_agy_B2", "custom_mutants")),
        ("V2_agy_B2/adapted_first_pass_mutants", os.path.join(PB_DIR, "V2_agy_B2", "adapted_first_pass_mutants")),
        ("V2_agy_B3/wrong_certs", os.path.join(PB_DIR, "V2_agy_B3", "wrong_certs")),
    ]
    for label, dpath in suites:
        ref, tot, bad = check_dir_all_refused(label, dpath)
        lines.append(f"{label}: {ref}/{tot} refused (rc=1)")
        lines.extend(bad)
        assert ref == tot and not bad, f"Unexpected acceptance in {label}: {bad}"

    # 3. Malformed CLI invocations
    lines.append("\n--- 3. Malformed CLI Invocations ---")
    b0_p = os.path.join(B_DIR, "B0_cscl_11.json")
    b1_p = os.path.join(B_DIR, "B1_nacl_3_5_11_17_29.json")
    wc1_b3 = os.path.join(PB_DIR, "V2_agy_B3", "wrong_certs", "wc1_wide_s_ball_underestimated_Wmax_TAIL_D.json")
    bad_cli = [
        ([b1_p], "B1 3-point without s_a s_b"),
        ([b0_p, "999"], "B0 with 1 extra arg"),
        ([b0_p, "998", "999", "extra"], "B0 with 3 extra args"),
        ([b1_p, "[1.80+/-0.05]", "99"], "B1 with wide ball s_a"),
        ([b1_p, "1.815", "1.79"], "B1 with reversed s_a > s_b"),
        ([b1_p, "1.79", "99"], "B1 with nonexistent s_b=99"),
        ([wc1_b3, "2.54", "2.61"], "B3 wc1 4-arg sub-bracket"),
    ]
    for args, label in bad_cli:
        rc, out = run_check(args)
        lines.append(f"{label}: rc={rc} -> {out}")
        assert rc == 1 and out.startswith("REFUSE"), f"Malformed CLI call not refused: {label}"

    report = "\n".join(lines) + "\n"
    out_path = os.path.join(HERE, "step3_regression_suite_output.txt")
    with open(out_path, "w") as f:
        f.write(report)
    print(report, end="")


if __name__ == "__main__":
    main()
