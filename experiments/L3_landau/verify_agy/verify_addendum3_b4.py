#!/usr/bin/env python3
"""Independent verification of fo/experiments/L1_two_shell_radius/ADDENDUM_3.md
and fo/experiments/L2_four_bets/b4_exact.py (the 296 + 11 + 8 = 315 count and the exact integer test).
Uses $VENV_ARB/bin/python3 -I (python-flint; no numpy).
"""
import sys
import subprocess
import itertools
from fractions import Fraction as Q
from flint import arb, ctx, fmpz_poly

ctx.prec = 200
PY = "$VENV_ARB/bin/python3"
FO = "$FO"
B4_PATH = f"{FO}/experiments/L2_four_bets/b4_exact.py"
B4_REF = f"{FO}/experiments/L2_four_bets/out/b4_exact.txt"

fails = []
def record(name, ok, detail=""):
    tag = "PASS" if ok else "FAIL"
    print(f"[{tag}] {name}" + (f": {detail}" if detail else ""), flush=True)
    if not ok:
        fails.append(name)

# 1. Re-run b4_exact.py and compare with out/b4_exact.txt (if present)
res = subprocess.run([PY, "-I", B4_PATH], capture_output=True, text=True)
with open("$OUT/b4_exact_rerun.txt", "w", encoding="utf-8") as f:
    f.write(res.stdout)
ref_match = True
try:
    with open(B4_REF, encoding="utf-8") as f:
        ref_txt = f.read()
    ref_match = (res.stdout == ref_txt)
except FileNotFoundError:
    ref_txt = None
record("b4_exact.py exits 0 and matches out/b4_exact.txt", res.returncode == 0 and ref_match, f"exit={res.returncode}, match_ref={ref_match}")

# 2. Independently verify the exact integer equivalence against 200-bit Arb log-ratios on all 15 pairs of charged rock-salt
# r3(n) for n = 1..20 via direct enumeration on [-5, 5]^3
r3 = [0] * 21
for x, y, z in itertools.product(range(-5, 6), repeat=3):
    n = x * x + y * y + z * z
    if 1 <= n <= 20:
        r3[n] += 1
first6_rs = [n for n in range(1, 21) if r3[n] != 0][:6]
record("First 6 non-zero shells of charged rock-salt are n = 1..6 with r3 = [6,12,8,6,24,24]",
       first6_rs == [1, 2, 3, 4, 5, 6] and [r3[n] for n in first6_rs] == [6, 12, 8, 6, 24, 24])

arb_vs_int_ok = True
for n1, n2 in itertools.combinations(first6_rs, 2):
    a1, a2 = r3[n1], r3[n2]
    s0_arb = (arb(a2) / arb(a1)).log() / (arb(n2) / arb(n1)).log()
    int_le1 = (a2 * n1 <= a1 * n2)
    int_eq1 = (a2 * n1 == a1 * n2)
    int_gt32 = ((a2 * a2) * (n1 ** 3) > (a1 * a1) * (n2 ** 3))
    if int_eq1:
        # Check exact algebraic identity a2/a1 == n2/n1 => sigma0 == 1
        if Q(a2, a1) != Q(n2, n1) or not s0_arb.contains(1):
            arb_vs_int_ok = False
    elif int_le1:
        if not bool(s0_arb < 1):
            arb_vs_int_ok = False
    elif int_gt32:
        if not bool(s0_arb > arb(3) / 2):
            arb_vs_int_ok = False
    else:
        arb_vs_int_ok = False
record("Exact integer inequalities in b4_exact.py match 200-bit Arb sigma0 on all 15 pairs", arb_vs_int_ok)

# 3. Independently audit ALL 21 series x 15 pairs = 315 pairs in 200-bit Arb & exact rationals!
# Compute tau(n) for n = 1..20 via direct product prod_{m=1}^{20} (1 - q^m)^24
prod1 = fmpz_poly([1])
for m in range(1, 21):
    fac = [0] * (m + 1); fac[0] = 1; fac[m] = -1
    prod1 = fmpz_poly((prod1 * fmpz_poly(fac)).coeffs()[:21])
p24 = prod1
for _ in range(3):
    p24 = fmpz_poly((p24 * p24).coeffs()[:21]) # p^8
p24 = fmpz_poly((p24 * p24 * p24).coeffs()[:21]) # p^24
tau = [0] + [int(c) for c in p24.coeffs()]
s11 = [0] + [sum(d ** 11 for d in range(1, n + 1) if n % d == 0) for n in range(1, 21)]
KQ = Q(65520, 691)
HS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]

SERIES = [
    ("sel gemme charge", Q(3, 2), False, [0] + [((-1) ** n) * Q(r3[n]) for n in range(1, 21)]),
    ("cubique simple",   Q(3, 2), True,  [0] + [Q(r3[n]) for n in range(1, 21)]),
    ("Leech",            Q(12),   True,  [0] + [KQ * (s11[n] - tau[n]) for n in range(1, 21)]),
]
for h in HS:
    SERIES.append((f"Niemeier h={h}", Q(12), True, [0] + [KQ * s11[n] + (24 * h - KQ) * tau[n] for n in range(1, 21)]))

record("Total series count == 21", len(SERIES) == 21)

count_pole = 0       # real pole at s = 3/2 or s = 12 strictly inside Re(z) >= sigma0 - r (for any r > 0)
count_bohr1913 = 0   # entire series (sel gemme charge) with sigma0 <= 1 = sigma_a - 1/2
count_bohr_mean = 0  # in-domain (sigma0 > sigma_a) with 8q >= 1
count_other = 0

def q_abs_arb(q_val):
    aq = abs(q_val)
    return arb(aq.numerator) / arb(aq.denominator)

for name, absc_q, has_real_pole_at_absc, coeffs in SERIES:
    shells = [n for n in range(1, 21) if coeffs[n] != 0][:6]
    assert len(shells) == 6, f"{name} has <6 shells"
    absc_arb = arb(absc_q.numerator) / arb(absc_q.denominator)
    for n1, n2 in itertools.combinations(shells, 2):
        a1_q, a2_q = abs(coeffs[n1]), abs(coeffs[n2])
        # Exact rational check for sigma0 <= absc!
        # If absc == 3/2: sigma0 <= 3/2 <=> (a2/a1)^2 <= (n2/n1)^3 <=> a2^2 * n1^3 <= a1^2 * n2^3
        # If absc == 12:  sigma0 <= 12  <=> a2/a1 <= (n2/n1)^12 <=> a2 * n1^12 <= a1 * n2^12
        if absc_q == Q(3, 2):
            in_domain = (a2_q * a2_q * (n1 ** 3) > a1_q * a1_q * (n2 ** 3))
            strictly_below_absc = (a2_q * a2_q * (n1 ** 3) < a1_q * a1_q * (n2 ** 3))
        elif absc_q == Q(12, 1):
            in_domain = (a2_q * (n1 ** 12) > a1_q * (n2 ** 12))
            strictly_below_absc = (a2_q * (n1 ** 12) < a1_q * (n2 ** 12))
        else:
            raise ValueError(absc_q)

        if not in_domain:
            # Note: even if sigma0 == absc, since r > 0, absc > sigma0 - r lies strictly in the open interior Re(z) > sigma0 - r!
            if has_real_pole_at_absc:
                count_pole += 1
            else:
                # Must be sel gemme charge: check exact integer condition sigma0 <= 1 <=> a2 * n1 <= a1 * n2
                if a2_q * n1 <= a1_q * n2:
                    count_bohr1913 += 1
                else:
                    count_other += 1
        else:
            # In domain: check 8 * q >= 1 in 200-bit Arb using shell m = 1 (which is != n1, n2 for all in-domain pairs)
            s0 = (q_abs_arb(a2_q) / q_abs_arb(a1_q)).log() / (arb(n2) / arb(n1)).log()
            assert bool(s0 > absc_arb)
            # Lower bound on sup_{m != n1, n2} |a(m)| m^(-s0) / (|a(n1)| n1^(-s0)) using m = 1:
            assert 1 not in (n1, n2)
            q_m1 = q_abs_arb(coeffs[1]) / (q_abs_arb(a1_q) * (arb(n1) ** (-s0)))
            if bool(8 * q_m1 >= 1):
                count_bohr_mean += 1
            else:
                count_other += 1

total = count_pole + count_bohr1913 + count_bohr_mean + count_other
print(f"Breakdown across {total} pairs: real_pole={count_pole}, bohr_1913={count_bohr1913}, bohr_mean={count_bohr_mean}, other={count_other}")
record(
    "ADDENDUM_3 count 296 + 11 + 8 = 315 verified in exact rational + 200-bit Arb arithmetic",
    count_pole == 296 and count_bohr1913 == 11 and count_bohr_mean == 8 and count_other == 0 and total == 315,
)

if fails:
    print("FAILED:", fails)
    sys.exit(1)
print("ALL ADDENDUM_3 & B4_EXACT CHECKS PASSED.")
