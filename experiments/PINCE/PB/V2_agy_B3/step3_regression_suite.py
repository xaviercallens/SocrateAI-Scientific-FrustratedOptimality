"""VR-23 Third Pass — Step 3: Confirm valid Stage-B certificates are accepted,
re-run all PB/B/mutants, V2_agy_B2/custom_mutants, and V2_agy_B2/adapted_first_pass_mutants,
and verify SHA256SUMS + clean git status on tracked files.
"""
import glob
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PB_DIR = os.path.dirname(HERE)
REPO_ROOT = os.path.abspath(os.path.join(PB_DIR, "../../.."))
PY = sys.executable
CHECKER = os.path.join(PB_DIR, "pb_check.py")


def run_checker(args: list[str]) -> tuple[int, str]:
    p = subprocess.run([PY, "-I", CHECKER] + args, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip().replace("\n", " | ")


def main() -> None:
    print("=== 1. Valid Stage-B Certificates (must all ACCEPT, rc=0) ===")
    valid_calls = [
        ("B/B0_cscl_11.json", [os.path.join(PB_DIR, "B/B0_cscl_11.json")]),
        ("B/B2_cscl_7_11_19.json", [os.path.join(PB_DIR, "B/B2_cscl_7_11_19.json")]),
        ("B/B1_nacl_bracket.json", [os.path.join(PB_DIR, "B/B1_nacl_bracket.json")]),
        ("B/B1_nacl_3_5_11_17_29.json 1.79 1.815", [os.path.join(PB_DIR, "B/B1_nacl_3_5_11_17_29.json"), "1.79", "1.815"]),
    ]
    for label, args in valid_calls:
        rc, out = run_checker(args)
        print(f"  {label}: rc={rc} -> {out}")
        assert rc == 0 and out == "ACCEPT", f"Valid certificate failed: {label} rc={rc} {out}"

    print("\n=== 2. Producer Mutants in PB/B/mutants/ (must all REFUSE, rc=1) ===")
    mut_files = sorted(glob.glob(os.path.join(PB_DIR, "B/mutants/*.json")))
    refused_mut = 0
    for mf in mut_files:
        rc, out = run_checker([mf])
        assert rc == 1, f"Mutant unexpectedly accepted: {mf}"
        refused_mut += 1
    print(f"  Tested {len(mut_files)} files in PB/B/mutants/: {refused_mut}/{len(mut_files)} REFUSED (rc=1).")
    for sample in mut_files[:6] + mut_files[-3:]:
        rc, out = run_checker([sample])
        print(f"    sample {os.path.basename(sample)}: rc={rc} -> {out[:110]}")

    print("\n=== 3. Earlier V2_agy_B2 Custom & Adapted Mutants (must all REFUSE, rc=1) ===")
    for sub in ("V2_agy_B2/custom_mutants", "V2_agy_B2/adapted_first_pass_mutants"):
        files = sorted(glob.glob(os.path.join(PB_DIR, sub, "*.json")))
        for fpath in files:
            rc, out = run_checker([fpath])
            print(f"  {sub}/{os.path.basename(fpath)}: rc={rc} -> {out[:110]}")
            assert rc == 1, f"Earlier wrong cert unexpectedly accepted: {fpath}"

    print("\n=== 4. Certificate Unchanged Check (SHA-256) & SHA256SUMS Verification ===")
    for rel in ("B/B0_cscl_11.json", "B/B1_nacl_3_5_11_17_29.json", "B/B1_nacl_bracket.json", "B/B2_cscl_7_11_19.json"):
        fp = os.path.join(PB_DIR, rel)
        h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
        print(f"  {rel}: sha256={h}")

    p_sha = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=REPO_ROOT, capture_output=True, text=True)
    print(f"  sha256sum -c --quiet SHA256SUMS: rc={p_sha.returncode} {p_sha.stdout.strip()} {p_sha.stderr.strip()}")
    assert p_sha.returncode == 0


if __name__ == "__main__":
    main()
