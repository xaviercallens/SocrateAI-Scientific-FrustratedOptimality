"""Independent Step-5 programmatic cross-check of every number, rounding, control metric,
timing, and conditional statement in experiments/PINCE/RESULT_PB_B.md against archived files.
"""
import json
import sys
import math
import subprocess
from pathlib import Path
from flint import arb, acb, ctx

ctx.prec = 256
ROOT = Path("experiments/PINCE")
PB = ROOT / "PB"
B = PB / "B"

print("=== 1. Cross-check Section 1 Table (Certified Brackets) ===")
b0 = json.loads((B / "B0_cscl_11.json").read_text())
b2 = json.loads((B / "B2_cscl_7_11_19.json").read_text())
b1 = json.loads((B / "B1_nacl_3_5_11_17_29.json").read_text())
b1_br = json.loads((B / "B1_nacl_bracket.json").read_text())

table_checks = [
    ("B0 s=1.873", b0["values"][0]["value_re"], "+0.0076591314287563", "3e-28", 16),
    ("B0 s=1.893", b0["values"][1]["value_re"], "-0.0075861581734336", "4e-28", 16),
    ("B2 s=2.10",  b2["values"][0]["value_re"], "+0.0108017380616337", "4e-28", 16),
    ("B2 s=2.13",  b2["values"][1]["value_re"], "-0.0106961684236386", "4e-28", 16),
    ("B1 s=1.79",  b1_br["values"][0]["value_re"], "+0.0957702954708", "5e-14", 13),
    ("B1 s=1.815", b1_br["values"][1]["value_re"], "-0.0855524747354", "5e-14", 13),
]
for label, raw_str, doc_mid, doc_rad, decs in table_checks:
    v = arb(raw_str)
    mid_f = float(v.mid())
    rad_f = float(v.rad())
    doc_rad_f = float(doc_rad)
    formatted_mid = f"{mid_f:+.{decs}f}"
    print(f"  {label:12s}: JSON={raw_str:48s} | formatted_mid={formatted_mid} (doc={doc_mid}) | "
          f"JSON_rad={rad_f:.3e} vs doc_rad={doc_rad_f:.1e} (rad<=doc_rad: {rad_f <= doc_rad_f * 1.001})")
    assert formatted_mid == doc_mid

print("\n=== 2. Cross-check Section 2 Controls ===")
cd11 = json.loads((B / "Cdirect_cscl_11.json").read_text())
cd71119 = json.loads((B / "Cdirect_cscl_7_11_19.json").read_text())
cvac = json.loads((B / "Cvac_nacl.json").read_text())
cmut2 = json.loads((B / "mutants/Cmut2_cscl_11.json").read_text())
cd_float = (PB / "cdirect_float_output.txt").read_text().strip().splitlines()

print("  C-direct CsCl {11} s=3      :", f"{float(arb(cd11['values'][0]['value_re']).mid()):.15f}", "vs doc -0.155744710333978 | float:", cd_float[2])
print("  C-direct CsCl {7,11,19} s=3 :", f"{float(arb(cd71119['values'][0]['value_re']).mid()):.15f}", "vs doc -0.147210978413810 | float:", cd_float[3])
v_b1_3 = arb(b1["values"][2]["value_re"])
print("  C-direct NaCl {3..29} s=3   :", f"{float(v_b1_3.mid()):.12f} +/- {float(v_b1_3.rad()):.2e}",
      "vs doc -4.031534892839 +/- 4e-13 (note: 4.08e-13 rounded down to 4e-13!) | float:", cd_float[1])
print("  C-vac NaCl T=() s=3         :", f"{float(arb(cvac['values'][3]['value_re']).mid()):.15f}", "vs doc -4.788443713891422 | float:", cd_float[0])

# C-vac Newton step check at s = 1.75209738616538 + 9.41645709877172i with h = 1e-20
z0 = acb(arb(cvac["values"][0]["value_re"]), arb(cvac["values"][0]["value_im"]))
zp = acb(arb(cvac["values"][1]["value_re"]), arb(cvac["values"][1]["value_im"]))
zm = acb(arb(cvac["values"][2]["value_re"]), arb(cvac["values"][2]["value_im"]))
h = arb("1e-20")
deriv = (zp - zm) / (2 * h)
newton_step = abs(z0 / deriv)
print(f"  C-vac |Z(s0)|               : {abs(z0).str(6)} (doc: 3,1e-14)")
print(f"  C-vac Z'(s0) centered h=1e-20: ({deriv.real.str(6)}) + ({deriv.imag.str(6)})i (doc: -6,37 - 1,84 i)")
print(f"  C-vac Newton step |Z/Z'|    : {newton_step.str(6)} (doc: 4,7e-15 < 1e-12)")
assert abs(float(abs(z0).mid()) - 3.1e-14) < 0.05e-14
assert abs(float(deriv.real.mid()) - (-6.37)) < 0.01
assert abs(float(deriv.imag.mid()) - (-1.84)) < 0.01
assert abs(float(newton_step.mid()) - 4.7e-15) < 0.05e-15

# C-mut2 & C-fourier
v_cmut2 = float(arb(cmut2["values"][0]["value_re"]).mid())
print(f"  C-mut2 CsCl {{11}} nofactor2  : {v_cmut2:.6f} vs {float(arb(cd11['values'][0]['value_re']).mid()):.6f} (doc: -0,173512 contre -0,155745)")
print(f"  C-fourier B1 NaCl           : {b1['controls']['C-fourier']} (doc: 1,3e-30, false)")

print("\n=== 3. Cross-check Section 4 Timings & Reproduction Commands ===")
b0_out = (B / "B0_cscl_11_output.txt").read_text()
b2_out = (B / "B2_cscl_7_11_19_output.txt").read_text()
b1_time = (B / "B1_nacl_time.txt").read_text()
print("  B0 total line:", [l for l in b0_out.splitlines() if "total" in l][0], "(doc: 2 s)")
print("  B2 total line:", [l for l in b2_out.splitlines() if "total" in l][0], "(doc: 147 s)")
user_s = 11823.52
sys_s = 0.96
nacl_core_h = (user_s + sys_s) / 3600.0
print(f"  B1 NaCl CPU core-hours: {nacl_core_h:.4f} h ({nacl_core_h/3:.4f} h/pt; doc: 3,3 h, ~1,1 h/pt; elapsed 1:20:37 ~ 1 h 21)")
# Check what happens when passing 3-point B1_nacl_3_5_11_17_29.json directly to pb_check.py (as in Reproduire line 56)
p = subprocess.run([sys.executable, "-I", str(PB / "pb_check.py"), str(B / "B1_nacl_3_5_11_17_29.json")],
                   capture_output=True, text=True, check=False)
print(f"  pb_check.py on 3-point B1_nacl_3_5_11_17_29.json -> rc={p.returncode}: {p.stdout.strip().replace(chr(10), ' | ')}")
