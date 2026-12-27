#!/usr/bin/env python3
"""Part B Question 4: Independent mutant testing on landau.py (plus deterministic rerun check).
Writes patched scripts ONLY inside $OUT/mutants_b/ (never touching fo/).

Mutants tested:
- B-M1 (wrong sign in Zreal): `K*s.zeta()*(s-11).zeta() - (24*h-K)*Lreal(s)` (minus instead of plus).
- B-M2 (dropped Deligne tail in Lreal): `return tot` (omitting `arb(0, float(tail.upper())*1.0000001)`).
- B-M3a (incomplete box cover on right endpoint): `right=Q(11)+Q(9, 10)` instead of `Q(12)-Q(1, 1000)` in `certify_negative`.
- B-M3b (certificate failure exit-code test): `maxdepth=0` with `w=Q(1, 2)` in `certify_negative` (after C3), testing whether
        `landau.py` exits non-zero when `L3-a` is `MANQUEE`!
"""
import os
import sys
import subprocess

PY = "$VENV_ARB/bin/python3"
FO = "$FO"
SRC_PATH = f"{FO}/experiments/L3_landau/landau.py"
ARGS = [
    f"{FO}/experiments/N3_rightmost_zero/out/scan_full.txt.cert.json",
    f"{FO}/experiments/L2_four_bets/out/b8_scan_1000_2000.txt.cert.json",
    f"{FO}/experiments/N3_rightmost_zero/n3_arb.py",
]
MUT_DIR = "$OUT/mutants_b"
os.makedirs(MUT_DIR, exist_ok=True)

with open(SRC_PATH, encoding="utf-8") as f:
    BASE = f.read()

# 0. Exact deterministic rerun of unmodified landau.py
res_orig = subprocess.run([PY, "-I", SRC_PATH] + ARGS, capture_output=True, text=True)
rerun_path = "$OUT/landau_rerun.txt"
with open(rerun_path, "w", encoding="utf-8") as f:
    f.write(res_orig.stdout)
with open(f"{FO}/experiments/L3_landau/out/landau.txt", encoding="utf-8") as f:
    orig_txt = f.read()
print(f"[ORIGINAL landau.py rerun] exit={res_orig.returncode}, byte_identical={res_orig.stdout == orig_txt}")

def run_mutant(name, old, new):
    assert old in BASE, f"Target missing for {name}: {old!r}"
    code = BASE.replace(old, new, 1)
    assert code != BASE
    p = os.path.join(MUT_DIR, f"{name}.py")
    with open(p, "w", encoding="utf-8") as f:
        f.write(code)
    res = subprocess.run([PY, "-I", p] + ARGS, capture_output=True, text=True)
    out_p = os.path.join(MUT_DIR, f"{name}_out.txt")
    with open(out_p, "w", encoding="utf-8") as f:
        f.write(f"EXIT_CODE={res.returncode}\n" + res.stdout)
        if res.stderr:
            f.write("\n--- STDERR ---\n" + res.stderr)
    print(f"\n[{name}] exit={res.returncode}")
    for line in res.stdout.splitlines():
        if "PASS" in line or "FAIL" in line or line.startswith("L3-") or line.startswith("controles") or line.strip().startswith("9 |"):
            print("  ", line)
    return res

# Mutant B-M1: wrong sign on L(Delta, s) term in Zreal
run_mutant(
    "B_M1_wrong_sign_Zreal",
    "def Zreal(h, s): return K*s.zeta()*(s-11).zeta() + (24*h-K)*Lreal(s)",
    "def Zreal(h, s): return K*s.zeta()*(s-11).zeta() - (24*h-K)*Lreal(s)",
)

# Mutant B-M2: dropped Deligne tail in Lreal
run_mutant(
    "B_M2_dropped_deligne_tail",
    "return tot + arb(0, float(tail.upper())*1.0000001)",
    "return tot",
)

# Mutant B-M3a: incomplete box cover on right endpoint (stopping at 11.55 instead of 11.999, leaving [11.55, 11.999] uncovered!)
run_mutant(
    "B_M3a_incomplete_box_cover_right_11_55",
    "def certify_negative(h, left, right=Q(12)-Q(1, 1000), w=Q(1, 500), maxdepth=6):",
    "def certify_negative(h, left, right=Q(1155, 100), w=Q(1, 500), maxdepth=6):",
)

# Mutant B-M3b: coarse unbisected box in main loop causing L3-a to fail (testing exit code when certificate fails!)
run_mutant(
    "B_M3b_coarse_box_L3a_fails_exit0",
    "nb, und, worst = certify_negative(h, left)",
    "nb, und, worst = certify_negative(h, left, w=Q(1, 1), maxdepth=0)",
)
