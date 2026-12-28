"""Independent Step-4 audit of pb_check.py.
1. Replays pb_check.py on the 3 valid bracket certificates and all 8 producer mutants.
2. Creates two new wrong certificates required by Step 4 (written inside V2_agy_B/ only):
   - wrong_B1_radius_shrunk_10x.json: B1_nacl_bracket.json with value_re radius shrunk 10-fold -> verifies REFUSE (rc=1).
   - wrong_B0_different_T_stored_bounds.json: B0_cscl_11.json with T=[11, 13], q=143 and stored bounds -> verifies REFUSE (rc=1).
3. Demonstrates 3 checker validation loopholes in pb_check.py via executable adversarial certificates (in V2_agy_B/):
   - loophole1_unchecked_q.json: T=[7, 11, 19] with forged q=1 and tiny bounds -> FALSELY ACCEPTED (rc=0) because pb_check.py
     never checks q == prod(T) (nor odd distinct primes in T, nor crystal in {"nacl", "cscl"}).
   - loophole2_reversed_or_equal_s.json: s_a = s_b = 1.873 with opposite-sign values -> FALSELY ACCEPTED (rc=0) because
     pb_check.py:61 checks len(signs) == 2 and opposite signs, but omits checking s_a < s_b (despite docstring line 1).
   - loophole3_negative_tail_d.json: N=1, t0=0.0001 where 1 - exp(-pi*t0)*sqrt(2) < 0 makes tail_d < 0 -> FALSELY ACCEPTED (rc=0)
     even with TAIL_D="0" and shrunken value_re radius because pb_check.py omits domain assertions PI*N*t0 > 2*(sig-1), ratio < 1, c*U >= 1.
"""
import json
import subprocess
import sys
from pathlib import Path

PY = sys.executable
CHECKER = "experiments/PINCE/PB/pb_check.py"
OUT_DIR = Path("experiments/PINCE/PB/V2_agy_B/custom_mutants")
OUT_DIR.mkdir(parents=True, exist_ok=True)

def run_checker(cert_path):
    p = subprocess.run([PY, "-I", CHECKER, str(cert_path)], capture_output=True, text=True, check=False)
    out = p.stdout.strip().replace("\n", " | ")
    return p.returncode, out

print("=== 1. Replay Producer Certificates & 8 Producer Mutants ===")
valid_certs = [
    "experiments/PINCE/PB/B/B0_cscl_11.json",
    "experiments/PINCE/PB/B/B2_cscl_7_11_19.json",
    "experiments/PINCE/PB/B/B1_nacl_bracket.json",
]
for c in valid_certs:
    rc, out = run_checker(c)
    print(f"  [VALID]  {Path(c).name:26s} -> rc={rc} : {out}")
    assert rc == 0

prod_mutants = sorted(Path("experiments/PINCE/PB/B/mutants").glob("B*.json"))
assert len(prod_mutants) == 8
for m in prod_mutants:
    rc, out = run_checker(m)
    print(f"  [MUTANT] {m.name:26s} -> rc={rc} : {out[:110]}")
    assert rc == 1

print("\n=== 2. Required New Wrong Certificates (Must Be Refused) ===")
# Wrong cert A: B1 with value_re radius shrunk 10-fold (5.00e-14 -> 5.00e-15, 4.99e-14 -> 4.99e-15)
b1 = json.loads(Path("experiments/PINCE/PB/B/B1_nacl_bracket.json").read_text())
b1["values"][0]["value_re"] = "[0.0957702954708 +/- 5.00e-15]"
b1["values"][1]["value_re"] = "[-0.0855524747354 +/- 4.99e-15]"
m_rad10 = OUT_DIR / "wrong_B1_radius_shrunk_10x.json"
m_rad10.write_text(json.dumps(b1, indent=1))
rc, out = run_checker(m_rad10)
print(f"  wrong_B1_radius_shrunk_10x.json        -> rc={rc} : {out}")
assert rc == 1 and "value radius" in out

# Wrong cert B: B0 with different T = [11, 13] (q = 143) keeping B0's stored Wmax, sum_abs_What, TAIL_D, TAIL_U, QERR
b0_diffT = json.loads(Path("experiments/PINCE/PB/B/B0_cscl_11.json").read_text())
b0_diffT["T"] = [11, 13]
b0_diffT["q"] = 143
m_diffT = OUT_DIR / "wrong_B0_different_T_stored_bounds.json"
m_diffT.write_text(json.dumps(b0_diffT, indent=1))
rc, out = run_checker(m_diffT)
print(f"  wrong_B0_different_T_stored_bounds.json -> rc={rc} : {out}")
assert rc == 1 and "claimed" in out

# Wrong cert C: B0 with T = [11, 13] EVEN keeping q = 11 (proving SAW and Wm are recomputed from T, not read from JSON)
b0_diffT_sameq = json.loads(Path("experiments/PINCE/PB/B/B0_cscl_11.json").read_text())
b0_diffT_sameq["T"] = [11, 13]
m_diffT_sq = OUT_DIR / "wrong_B0_T11_13_same_q_stored_bounds.json"
m_diffT_sq.write_text(json.dumps(b0_diffT_sameq, indent=1))
rc, out = run_checker(m_diffT_sq)
print(f"  wrong_B0_T11_13_same_q_stored_bounds   -> rc={rc} : {out}")
assert rc == 1 and "claimed" in out

print("\n=== 3. Adversarial Loophole Proofs in pb_check.py ===")
# Loophole 1: q is trusted from JSON instead of checking q == prod(T)
b2_badq = json.loads(Path("experiments/PINCE/PB/B/B2_cscl_7_11_19.json").read_text())
b2_badq["q"] = 1  # forged q != 7*11*19 = 1463
for row in b2_badq["values"]:
    row["U"] = "300.0"
    row["TAIL_U"] = "1e-80"
    row["QERR"] = "1e-40"
m_l1 = OUT_DIR / "loophole1_unchecked_q.json"
m_l1.write_text(json.dumps(b2_badq, indent=1))
rc1, out1 = run_checker(m_l1)
print(f"  loophole1_unchecked_q.json (T=[7,11,19], forged q=1) -> rc={rc1} : {out1}")

# Loophole 2: s_a < s_b is never checked (identical s_a == s_b with opposite fake values, or reversed s_a > s_b)
b0_rev = json.loads(Path("experiments/PINCE/PB/B/B0_cscl_11.json").read_text())
b0_rev["values"] = [b0_rev["values"][1], b0_rev["values"][0]]  # s_a = 1.893 > s_b = 1.873
m_l2a = OUT_DIR / "loophole2a_reversed_bracket.json"
m_l2a.write_text(json.dumps(b0_rev, indent=1))
rc2a, out2a = run_checker(m_l2a)
print(f"  loophole2a_reversed_bracket.json (s_a=1.893 > s_b=1.873) -> rc={rc2a} : {out2a}")

b0_eqs = json.loads(Path("experiments/PINCE/PB/B/B0_cscl_11.json").read_text())
b0_eqs["values"][1]["s"] = b0_eqs["values"][0]["s"]  # both points at s = 1.873 with opposite signs!
b0_eqs["values"][1]["QERR"] = b0_eqs["values"][0]["QERR"]
b0_eqs["values"][1]["TAIL_D"] = b0_eqs["values"][0]["TAIL_D"]
b0_eqs["values"][1]["TAIL_U"] = b0_eqs["values"][0]["TAIL_U"]
m_l2b = OUT_DIR / "loophole2b_identical_s_opposite_values.json"
m_l2b.write_text(json.dumps(b0_eqs, indent=1))
rc2b, out2b = run_checker(m_l2b)
print(f"  loophole2b_identical_s_opposite_values.json (s_a == s_b) -> rc={rc2b} : {out2b}")

# Loophole 3: Missing domain checks (t0=0.0001, N=1 -> 1 - ratio < 0 -> negative tail_d cancels qerr!)
b1_neg = json.loads(Path("experiments/PINCE/PB/B/B1_nacl_bracket.json").read_text())
for row in b1_neg["values"]:
    row["t0"] = "0.0001"
    row["N"] = 1
    row["TAIL_D"] = "0"
    # Even shrink value_re radius to ZERO! Negative tail_d makes (tail_d + tail_u + qerr)*scale < 0 <= v.rad() == 0!
    mid_str = row["value_re"].split("+/-")[0].strip("[ ")
    row["value_re"] = mid_str
m_l3 = OUT_DIR / "loophole3_negative_tail_d_zero_radius.json"
m_l3.write_text(json.dumps(b1_neg, indent=1))
rc3, out3 = run_checker(m_l3)
print(f"  loophole3_negative_tail_d_zero_radius.json (v.rad() == 0!) -> rc={rc3} : {out3}")
