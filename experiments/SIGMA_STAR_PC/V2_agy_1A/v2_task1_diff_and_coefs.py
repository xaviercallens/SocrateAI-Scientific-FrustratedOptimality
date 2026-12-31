"""VR-31 Task 1 & Mutant-Gate Diagnosis:
1. Exact line-by-line diff of check_cert_1a.py vs check_cert42.py.
2. Independent exact-integer enumeration of NaCl coefficients a(n) for n <= 20000
   via (A) octant symmetry integer sum and (B) exact integer power series theta_4(q)^3,
   plus verification of a(n) = (-1)^n r_3(n) and comparison with check_cert_1a.py.
3. Independent check of pad_for.py against exact Arb arithmetic for all planned strips.
"""
import difflib
import math
import os
import subprocess
import sys
from fractions import Fraction

from flint import arb, ctx

ROOT = r"D:\xdev\optfrust-pb2b"
CERT42 = os.path.join(ROOT, "experiments", "F42_smooth_torus", "E1", "check_cert42.py")
CERT1A = os.path.join(ROOT, "experiments", "SIGMA_STAR_PC", "E1A", "check_cert_1a.py")
PAD_PY = os.path.join(ROOT, "experiments", "SIGMA_STAR_PC", "E1A", "pad_for.py")
PY = sys.executable

print("=== 1. DIFF check_cert42.py vs check_cert_1a.py ===")
with open(CERT42, "r", encoding="utf-8") as f:
    s42 = f.readlines()
with open(CERT1A, "r", encoding="utf-8") as f:
    s1a = f.readlines()

diff = list(difflib.unified_diff(s42, s1a, fromfile="check_cert42.py", tofile="check_cert_1a.py", n=2))
print("".join(diff))
added = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
removed = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
print(f"Summary: +{added} lines, -{removed} lines (total changed diff lines: {added + removed})")

print("\n=== 2. INDEPENDENT EXACT ENUMERATION OF NaCl COEFFICIENTS (n <= 20000) ===")
N = 20000
R = math.isqrt(N)

# Method A: octant enumeration (0 <= x <= y <= z) with exact permutation & sign multiplicities
a_oct = [0] * (N + 1)
r3_oct = [0] * (N + 1)
for x in range(0, R + 1):
    x2 = x * x
    for y in range(x, R + 1):
        xy = x2 + y * y
        if xy > N:
            break
        for z in range(y, R + 1):
            n = xy + z * z
            if n > N:
                break
            if n == 0:
                continue
            # Number of distinct permutations of (x, y, z)
            if x == y == z:
                perms = 1
            elif x == y or y == z:
                perms = 3
            else:
                perms = 6
            # Number of sign assignments
            nz = (1 if x > 0 else 0) + (1 if y > 0 else 0) + (1 if z > 0 else 0)
            mult = perms * (1 << nz)
            sign = 1 if (x + y + z) % 2 == 0 else -1
            a_oct[n] += mult * sign
            r3_oct[n] += mult

# Method B: exact integer power series theta_4(q)^3 = (1 + 2 sum_{k>=1} (-1)^k q^{k^2})^3
# Note (-1)^k = (-1)^{k^2}
t1 = [0] * (N + 1)
t1[0] = 1
for k in range(1, R + 1):
    t1[k * k] = 2 if (k % 2 == 0) else -2
# Square t1 -> t2 (sparse multiplication over squares)
sq_terms = [(k * k, t1[k * k]) for k in range(0, R + 1)]
t2 = [0] * (N + 1)
for i, vi in sq_terms:
    for j, vj in sq_terms:
        if i + j <= N:
            t2[i + j] += vi * vj
a_theta = [0] * (N + 1)
for m in range(0, N + 1):
    vm = t2[m]
    if vm == 0:
        continue
    for k2, vk in sq_terms:
        if m + k2 <= N:
            a_theta[m + k2] += vm * vk
a_theta[0] = 0

# Method C: producer's exact_coefs("nacl", N) extracted by exec of its function definition only
ns_prod = {}
code_prod = "".join(s1a)
# Extract exact_coefs block cleanly without running main()
start = code_prod.index("def exact_coefs(")
end = code_prod.index("\ndef primes(")
exec(code_prod[start:end], ns_prod)
a_prod = ns_prod["exact_coefs"]("nacl", N)

mismatches_ab = [n for n in range(1, N + 1) if a_oct[n] != a_theta[n]]
mismatches_ap = [n for n in range(1, N + 1) if a_oct[n] != a_prod[n]]
mismatches_parity = [n for n in range(1, N + 1) if a_oct[n] != ((-1) ** n) * r3_oct[n]]
mismatches_abs = [n for n in range(1, N + 1) if abs(a_oct[n]) != r3_oct[n]]
nonzero_n = [n for n in range(1, N + 1) if a_oct[n] != 0]

print(f"N = {N}: nonzero shells = {len(nonzero_n)}")
print(f"Mismatches Octant vs Theta4^3: {len(mismatches_ab)}")
print(f"Mismatches Octant vs check_cert_1a.py: {len(mismatches_ap)}")
print(f"Mismatches a(n) == (-1)^n * r3(n): {len(mismatches_parity)}")
print(f"Mismatches |a(n)| == r3(n): {len(mismatches_abs)}")
print("First 15 values (n, a(n)):", [(n, a_oct[n]) for n in range(1, 16)])
print("Sample values at n=100, 1000, 10000, 20000:", [(n, a_oct[n]) for n in (100, 1000, 10000, 20000)])
# Check Legendre's 3-square theorem: a(n) == 0 iff n = 4^a (8b + 7)
def is_4a_8b7(n):
    while n % 4 == 0:
        n //= 4
    return n % 8 == 7
legendre_bad = [n for n in range(1, N + 1) if (a_oct[n] == 0) != is_4a_8b7(n)]
print(f"Legendre three-square theorem check (n <= {N}): {len(legendre_bad)} mismatches")

# Count M=13 smooth terms
primes13 = [2, 3, 5, 7, 11, 13]
smooth_nz = []
nonsmooth_nz = []
for n in range(1, N + 1):
    if a_oct[n] == 0:
        continue
    m = n
    for p in primes13:
        while m % p == 0:
            m //= p
    if m == 1:
        smooth_nz.append(n)
    else:
        nonsmooth_nz.append(n)
print(f"M=13, N=20000: smooth nonzero terms = {len(smooth_nz)}, non-smooth nonzero terms = {len(nonsmooth_nz)}")

print("\n=== 3. INDEPENDENT CHECK OF pad_for.py RULE ===")
ctx.prec = 128

def arb_q(fr):
    return arb(fr.numerator) / arb(fr.denominator)

def arb_tail(s, Nval):
    R_ = arb(Nval).sqrt()
    H_ = arb(3).sqrt() / 2
    return (R_ / (R_ - H_)) ** (2 * s) * 4 * arb.pi() * (R_ - H_) ** (3 - 2 * s) / (2 * s - 3)

def arb_NS(s):
    return sum((abs(a_oct[n]) * arb(n) ** (-s) for n in nonsmooth_nz), arb(0))

def arb_E(s1, s2):
    hw = (s2 - s1) / 2
    return sum((abs(a_oct[n]) * arb(n) ** (-s1) * arb(n).log() * hw for n in smooth_nz), arb(0))

strips = []
for k in range(13, -1, -1):
    s1 = Fraction(210 + k, 100)
    s2 = Fraction(211 + k, 100)
    strips.append((f"{float(s1):.3f}", f"{float(s2):.3f}", s1, s2))
for k in range(9, -1, -1):
    s1 = Fraction(2050 + 5 * k, 1000)
    s2 = Fraction(2055 + 5 * k, 1000)
    strips.append((f"{float(s1):.3f}", f"{float(s2):.3f}", s1, s2))
strips.append(("1.850", "1.860", Fraction(185, 100), Fraction(186, 100)))

max_diff = 0.0
for s1s, s2s, s1f, s2f in strips:
    out = subprocess.check_output([PY, "-I", PAD_PY, s1s, s2s], text=True).strip()
    S1 = arb_q(s1f)
    S2 = arb_q(s2f)
    SM = arb_q((s1f + s2f) / 2)
    slack_chk = arb_NS(S1) + arb_tail(S1, N) + arb_E(S1, S2)
    search_base = arb_NS(SM) + arb_tail(SM, N)
    exact_pad = float((slack_chk - search_base + arb("0.01")).mid())
    diff_pad = abs(float(out) - exact_pad)
    if diff_pad > max_diff:
        max_diff = diff_pad
    # Also check whether search_base + float(out) + 1e-7 > slack_chk
    margin = float((search_base + arb(out) + arb("1e-7") - slack_chk).mid())
    print(f"[{s1s},{s2s}] pad_for={out} exact={exact_pad:.6f} diff={diff_pad:.2e} search_slack-checker_slack={margin:+.6f}")
print(f"Max |pad_for - exact_pad| across all 25 strips: {max_diff:.2e}")
