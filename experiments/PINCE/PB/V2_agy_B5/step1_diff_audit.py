"""VR-23 Fifth Pass — Step 1: Audit of git diff ea3a074..e861727 (pb_check.py & pb_stageB.py Ebound).
Verifies closure status of B4-F1..F9 and B4-FR1..FR2, confirms pb_stageB.py Ebound invariance on B0,
and generates the new false-refusal witness valid_refused/valid_U3e31_prec128.json (B5-FR1).
"""
import json
import os
import subprocess
import sys

PY = sys.executable
HERE = os.path.dirname(os.path.abspath(__file__))
PB = os.path.abspath(os.path.join(HERE, ".."))
CHECK = os.path.join(PB, "pb_check.py")
STAGEB = os.path.join(PB, "pb_stageB.py")
VR_DIR = os.path.join(HERE, "valid_refused")
os.makedirs(VR_DIR, exist_ok=True)


def run_py(args):
    p = subprocess.run([PY, "-I", *args], capture_output=True, text=True, timeout=120)
    return p.returncode, (p.stdout + p.stderr).strip()


lines = []


def log(msg=""):
    print(msg)
    lines.append(msg)


log("=== STEP 1: DIFF AUDIT (ea3a074 -> e861727) ===")

# 1. Check all 9 B4 wrong certificates against e861727 pb_check.py
log("\n--- 1. B4 wrong_certs status under e861727 pb_check.py ---")
b4_wc_dir = os.path.join(PB, "V2_agy_B4", "wrong_certs")
for fn in sorted(os.listdir(b4_wc_dir)):
    if not fn.endswith(".json"):
        continue
    path = os.path.join(b4_wc_dir, fn)
    extra = ["1.79", "1.815"] if fn.startswith("wc9_") else []
    rc, out = run_py([CHECK, path, *extra])
    first = out.splitlines()[0] if out else ""
    detail = " | ".join(s.strip() for s in out.splitlines()[1:3])
    log(f"  {fn} {' '.join(extra)}: rc={rc} ({first}) {detail}")

# 2. Check B4 valid_refused certificates (B4-FR1 and B4-FR2)
log("\n--- 2. B4 valid_refused certificates under e861727 pb_check.py ---")
b4_vr_dir = os.path.join(PB, "V2_agy_B4", "valid_refused")
for fn, extra in [
    ("valid_B3_FR2_t0_10_U_26214p4_accepted.json", []),
    ("valid_fr1_31digit_s.json", []),
    ("valid_fr2_multipoint_with_complex_control.json", ["1.873", "1.893"]),
    ("valid_fr2_multipoint_with_complex_control.json", []),
]:
    path = os.path.join(b4_vr_dir, fn)
    rc, out = run_py([CHECK, path, *extra])
    log(f"  {fn} {' '.join(extra)}: rc={rc} -> {out.replace(chr(10), ' ')}")

# 3. Confirm pb_stageB.py Ebound change does not alter B0 values/bounds
log("\n--- 3. Confirm pb_stageB.py Ebound invariance on B0 (cscl 11, 1.873 1.893) ---")
b0_replay = os.path.join(HERE, "probe_tmp", "B0_replay_e861727.json")
os.makedirs(os.path.dirname(b0_replay), exist_ok=True)
rc_b0, _ = run_py([STAGEB, "cscl", "11", b0_replay, "1.873", "1.893"])
d_orig = json.load(open(os.path.join(PB, "B", "B0_cscl_11.json")))
d_rep = json.load(open(b0_replay))
same_fields = True
for i in range(2):
    for k in d_orig["values"][i]:
        if k == "seconds":
            continue
        if d_orig["values"][i][k] != d_rep["values"][i][k]:
            same_fields = False
            log(f"  DIFF at row {i} key {k}: orig={d_orig['values'][i][k]} vs replay={d_rep['values'][i][k]}")
rc_b0_chk, out_b0_chk = run_py([CHECK, b0_replay])
log(f"  pb_stageB.py replay rc={rc_b0}, bit-identical non-timing fields to B/B0_cscl_11.json: {same_fields}, pb_check rc={rc_b0_chk} ({out_b0_chk})")

# 4. Test False Refusal on valid multi-point pb_stageB.py scan certificate (>16 points in 4-arg mode, undocumented cap)
log("\n--- 4. False Refusal check: valid 17-point pb_stageB.py grid certificate in 4-arg mode ---")
fr17_path = os.path.join(VR_DIR, "valid_17points_4arg_refused.json")
pts17 = [f"{1.80 + 0.01 * k:.2f}" for k in range(17)]  # 1.80 .. 1.96 (includes 1.87 > 0 and 1.90 < 0)
rc_17_gen, _ = run_py([STAGEB, "cscl", "11", fr17_path, *pts17])
d_17 = json.load(open(fr17_path))
rc_17_chk, out_17_chk = run_py([CHECK, fr17_path, "1.87", "1.90"])
log(f"  pb_stageB.py (17 pts) rc={rc_17_gen}, pt7(1.87) value_re={d_17['values'][7]['value_re']} (sign={d_17['values'][7]['sign_re']}), pt10(1.90) value_re={d_17['values'][10]['value_re']} (sign={d_17['values'][10]['sign_re']})")
log(f"  pb_check.py ... 1.87 1.90 rc={rc_17_chk} -> {out_17_chk.replace(chr(10), ' ')}")
assert rc_17_gen == 0 and d_17["values"][7]["sign_re"] == 1 and d_17["values"][10]["sign_re"] == -1 and rc_17_chk == 1

out_txt = os.path.join(HERE, "step1_diff_audit_output.txt")
with open(out_txt, "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"\nSaved {out_txt}")
