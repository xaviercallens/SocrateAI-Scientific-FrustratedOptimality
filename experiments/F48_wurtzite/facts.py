"""F48 (P1 step 3): ideal wurtzite ZnS (c/a = sqrt(8/3), u = 3/8), seen from a Zn site. Tier X.
Hexagonal lattice a1 = (1,0,0), a2 = (-1/2, sqrt3/2, 0), a3 = (0,0,c/a); basis (fractional) Zn (0,0,0) and (1/3,2/3,1/2),
S (0,0,u) and (1/3,2/3,1/2+u). For a fractional difference (d1,d2,d3), |x|^2 = (d1^2 - d1 d2 + d2^2) + (8/3) d3^2.
Writing D1 = 3d1, D2 = 3d2, D3 = 8d3 (integers), the integer norm n = 72 |x|^2 = 8(D1^2 - D1 D2 + D2^2) + 3 D3^2.
So every squared distance is a rational with denominator 72: the Dirichlet series is sum a(n) n^-s over integers n,
and the Bohr torus has one coordinate per prime <= M, exactly as in the cubic cases.
Nearest Zn-S distance: n = 27 (that is 27/72 = 3/8 = u^2 c^2/a^2, i.e. u c with a = 1).
Charges: Zn +1, S -1 (as zinc blende). Prints neutrality, first shells, beat period and the dominance threshold.
Run: <env with numpy>/python -I facts.py"""
import sys, math
import numpy as np
N = 20000
R1 = int(N ** 0.5 / 2) + 3; R3 = int((N / 3) ** 0.5 / 8) + 3
BASIS = [((0, 0, 0), +1), ((1, 2, 4), +1), ((0, 0, 3), -1), ((1, 2, 7), -1)]   # (D1,D2,D3 offsets), charge
a = np.zeros(N + 1, dtype=np.int64)
for m1 in range(-R1, R1 + 1):
    for m2 in range(-R1, R1 + 1):
        for m3 in range(-R3, R3 + 1):
            for (o1, o2, o3), q in BASIS:
                D1 = 3 * m1 + o1; D2 = 3 * m2 + o2; D3 = 8 * m3 + o3
                n = 8 * (D1 * D1 - D1 * D2 + D2 * D2) + 3 * D3 * D3
                if 0 < n <= N: a[n] += q
print("cell charge (2 Zn, 2 S):", sum(q for _, q in BASIS))
nz = np.nonzero(a)[0]
print("first shells (n, a(n)):", [(int(n), int(a[n])) for n in nz[:8]])
n1, n2 = int(nz[0]), int(nz[1]); a1, a2 = int(a[nz[0]]), int(a[nz[1]])
T = 2 * math.pi / math.log(n2 / n1)
print("beat period of the first two shells: T = 2pi/ln(%d/%d) = %.10f ; signs %s -> zeros near %s" %
      (n2, n1, T, "opposite" if a1 * a2 < 0 else "equal", "k T" if a1 * a2 < 0 else "(k+1/2) T"))
# dominance threshold, exact integer coefficients to N, tail of the ambient lattice (|a(n)| <= number of sites at n)
def tail(s):
    """Upper bound for sum_{|x| > r} |x|^(-2s) in |x| units: 4 sites per hexagonal cell of volume (sqrt3/2)(c/a),
    so a density of 4/((sqrt3/2) sqrt(8/3)) ~ 2.83 per unit volume; h = 1 is a safety shift (tier X, not an Arb bound)."""
    r = math.sqrt(N / 72.0); h = 1.0; dens = 4 / (math.sqrt(3) / 2 * math.sqrt(8 / 3))
    return dens * 4 * math.pi * (r - h) ** (3 - 2 * s) / (2 * s - 3)
rest = np.abs(a[nz[1:]]).astype(float); ln = np.log(nz[1:].astype(float))
def margin(s):                     # in integer-norm units n: |a(n1)| n1^-s - sum_{n>n1} |a(n)| n^-s - tail
    return abs(a1) * n1 ** -s - float(np.sum(rest * np.exp(-s * ln))) - tail(s) * 72.0 ** -s
lo, hi = 1.6, 5.0
while hi - lo > 1e-5:
    mid = (lo + hi) / 2; lo, hi = (lo, mid) if margin(mid) > 0 else (mid, hi)
print("dominance threshold %.4f  (margin just above: %.2e)" % (hi, margin(hi + 1e-3)))
