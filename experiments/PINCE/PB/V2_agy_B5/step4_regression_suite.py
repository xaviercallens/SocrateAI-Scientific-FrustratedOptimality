"""VR-23 Fifth Pass — Step 4: Acceptance & Regression Verification Suite.
Confirms:
  1. SHA256SUMS integrity of the committed repository files and 0 diff on committed B/*.json certificates.
  2. Acceptance (ACCEPT, rc=0) of B/B0_cscl_11.json, B/B2_cscl_7_11_19.json, B/B1_nacl_bracket.json,
     and B/B1_nacl_3_5_11_17_29.json 1.79 1.815 (plus valid certificates from B3 and B4).
  3. Refusal (REFUSE, rc=1) of all 127 mutants in PB/B/mutants/*.json (126 pb_mutants.py + Cmut2_cscl_11.json).
  4. Refusal of all 8 earlier wrong certificates in V2_agy_B3/wrong_certs/*.json (2-arg and 4-arg).
  5. Refusal of 8/9 earlier wrong certificates in V2_agy_B4/wrong_certs/*.json (with wc4 accepted per stated B4-F4 limitation).
  6. Refusal of all 15 earlier mutants in V2_agy_B2/custom_mutants and V2_agy_B2/adapted_first_pass_mutants, plus malformed CLI calls.
"""
import os
import subprocess
import sys

PY = sys.executable
HERE = os.path.dirname(os.path.abspath(__file__))
PB = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(PB, "..", "..", ".."))
CHECK = os.path.join(PB, "pb_check.py")


def run_check(args):
    p = subprocess.run([PY, "-I", CHECK, *args], capture_output=True, text=True, timeout=60)
    return p.returncode, (p.stdout + p.stderr).strip()


lines = []


def log(msg=""):
    print(msg)
    lines.append(msg)


log("=== STEP 4: ACCEPTANCE & REGRESSION SUITE ON e861727 ===")

# 0. SHA256SUMS & certificate invariance
p_sha = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=REPO, capture_output=True, text=True)
p_diff = subprocess.run(
    ["git", "diff", "ea3a074", "e861727", "--",
     "experiments/PINCE/PB/B/B0_cscl_11.json",
     "experiments/PINCE/PB/B/B2_cscl_7_11_19.json",
     "experiments/PINCE/PB/B/B1_nacl_bracket.json",
     "experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json"],
    cwd=REPO, capture_output=True, text=True
)
log(f"\n0. Repository integrity: sha256sum -c --quiet SHA256SUMS rc={p_sha.returncode}; committed B/*.json diff lines={len(p_diff.stdout.splitlines())}")
assert p_sha.returncode == 0 and p_diff.stdout == ""

# 1. Valid Stage-B certificates + B3/B4 valid certificates
log("\n1. Valid Stage-B certificates & valid auxiliary certificates:")
valid_cases = [
    (["B/B0_cscl_11.json"], 0),
    (["B/B2_cscl_7_11_19.json"], 0),
    (["B/B1_nacl_bracket.json"], 0),
    (["B/B1_nacl_3_5_11_17_29.json", "1.79", "1.815"], 0),
    (["V2_agy_B3/valid_refused/valid1_t0_0p3_prec128.json"], 0),
    (["V2_agy_B3/aux_certs/aux_unsorted_T_B2.json"], 0),
    (["V2_agy_B4/aux_certs/aux_unsorted_T_B1_nacl.json"], 0),
    (["V2_agy_B4/valid_refused/valid_B3_FR2_t0_10_U_26214p4_accepted.json"], 0),
    (["V2_agy_B4/valid_refused/valid_fr1_31digit_s.json"], 0),
    (["V2_agy_B4/valid_refused/valid_fr2_multipoint_with_complex_control.json", "1.873", "1.893"], 0),
]
for rel_args, exp_rc in valid_cases:
    full_args = [os.path.join(PB, rel_args[0]), *rel_args[1:]]
    rc, out = run_check(full_args)
    log(f"  {' '.join(rel_args)}: rc={rc} ({out})")
    assert rc == exp_rc, f"Expected rc={exp_rc} for {rel_args}, got rc={rc}: {out}"

# 2. All PB/B/mutants/*.json
mut_dir = os.path.join(PB, "B", "mutants")
mut_files = sorted(f for f in os.listdir(mut_dir) if f.endswith(".json"))
mut_refused = 0
for fn in mut_files:
    rc, out = run_check([os.path.join(mut_dir, fn)])
    if rc == 1:
        mut_refused += 1
    else:
        log(f"  UNEXPECTED ACCEPT on mutant {fn}: {out}")
log(f"\n2. Producer mutants (PB/B/mutants/*.json): {mut_refused}/{len(mut_files)} refused (rc=1)")
assert mut_refused == len(mut_files) == 127

# 3. Earlier wrong certificates: V2_agy_B3/wrong_certs
b3_dir = os.path.join(PB, "V2_agy_B3", "wrong_certs")
b3_files = sorted(f for f in os.listdir(b3_dir) if f.endswith(".json"))
b3_refused = 0
for fn in b3_files:
    rc, out = run_check([os.path.join(b3_dir, fn)])
    assert rc == 1, f"B3 {fn} unexpectedly accepted!"
    b3_refused += 1
# Also check wc1 of B3 in 4-arg mode
rc_b3_4arg, _ = run_check([os.path.join(b3_dir, "wc1_wide_s_ball_underestimated_Wmax_TAIL_D.json"), "2.54", "2.61"])
assert rc_b3_4arg == 1
log(f"3. V2_agy_B3/wrong_certs/*.json: {b3_refused}/{len(b3_files)} refused in 2-arg mode (+ wc1 in 4-arg mode refused, rc=1)")

# 4. Earlier wrong certificates: V2_agy_B4/wrong_certs
b4_dir = os.path.join(PB, "V2_agy_B4", "wrong_certs")
b4_files = sorted(f for f in os.listdir(b4_dir) if f.endswith(".json"))
b4_refused = 0
b4_accepted = []
for fn in b4_files:
    extra = ["1.79", "1.815"] if fn.startswith("wc9_") else []
    rc, out = run_check([os.path.join(b4_dir, fn), *extra])
    if rc == 1:
        b4_refused += 1
    else:
        b4_accepted.append(fn)
log(f"4. V2_agy_B4/wrong_certs/*.json: {b4_refused}/{len(b4_files)} refused (rc=1); accepted: {b4_accepted} (stated B4-F4 limitation)")
assert b4_refused == 8 and b4_accepted == ["wc4_forged_prec4096_unverified_cfourier_zero.json"]

# 5. Earlier V2_agy_B2 mutant suites & malformed CLI calls
b2_dirs = [
    os.path.join(PB, "V2_agy_B2", "custom_mutants"),
    os.path.join(PB, "V2_agy_B2", "adapted_first_pass_mutants"),
]
b2_total, b2_refused = 0, 0
for d in b2_dirs:
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".json"):
            continue
        b2_total += 1
        rc, _ = run_check([os.path.join(d, fn)])
        assert rc == 1
        b2_refused += 1
cli_bad = [
    [],
    [os.path.join(PB, "B", "B0_cscl_11.json"), "1.873"],
    [os.path.join(PB, "B", "B0_cscl_11.json"), "1.873", "1.893", "extra"],
    [os.path.join(PB, "B", "B1_nacl_3_5_11_17_29.json"), "1.815", "1.79"],
    [os.path.join(PB, "B", "B1_nacl_3_5_11_17_29.json"), "1.79", "99"],
    [os.path.join(PB, "B", "B1_nacl_3_5_11_17_29.json"), "[1.80+/-0.05]", "1.815"],
    [os.path.join(PB, "B", "B1_nacl_3_5_11_17_29.json")],  # 3-point file without s_a s_b
]
cli_refused = 0
for args in cli_bad:
    rc, _ = run_check(args)
    assert rc == 1
    cli_refused += 1
log(f"5. V2_agy_B2 suites: {b2_refused}/{b2_total} refused; malformed CLI calls: {cli_refused}/{len(cli_bad)} refused (rc=1)")

out_txt = os.path.join(HERE, "step4_regression_suite_output.txt")
with open(out_txt, "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"\nSaved {out_txt}")
