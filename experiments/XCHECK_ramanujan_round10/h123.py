#!/usr/bin/env python3
"""H123 (round 10). The lab's two-layer rule on eleven exactly solvable sums.
For each sum: coefficients a(n), n <= 4096, by enumeration or exact theta series; a prime p; the coefficients e(n) of a plain Euler product
(divisor sums); a polynomial N(X) with integer coefficients. Checked exactly: a(n) = sum_j N_j e(n / p^j) for all n <= 4096
(so that sum a(n) n^(-s) = N(p^(-s)) * sum e(n) n^(-s)), and the listed rational numbers are all the non-zero roots of N.
Heights of the zeros coming from N: p^(-s) = rho, i.e. Im s = -(arg rho + 2 pi j)/ln p; in units of pi/ln p these are the even integers
for rho > 0 and the odd integers for rho < 0. Two-layer set: with n1 < n2 the first two non-zero coefficients, the multiples of
2 pi/ln(n2/n1), shifted by half a step when a(n1) a(n2) > 0. If n2/n1 = p^e the set is, in units of pi/ln p, {2j/e} or {(2j+1)/e};
if n2/n1 is not a power of p the two sets differ (ln p / ln(n2/n1) is irrational, and the sets are infinite).
Sets are compared as finite sets of classes modulo 2. One JSON line; "controls_failed" counts the perturbed statements that are FALSE."""
import sys
import time
from fractions import Fraction as F

from round5_lib import emit, spow
from round10_lib import ball2, ballA, theta3, theta4, mul, divisor_twist, chi3, chi4, sigma_k

T0 = time.time()
N = 4096
M1 = N + 1
# plain Euler products
e4 = divisor_twist(chi4, M1)          # zeta(s) L(s, chi_-4): r_2/4
e3 = divisor_twist(chi3, M1)          # zeta(s) L(s, chi_-3): r_A/6
s1 = sigma_k(1, M1)                   # zeta(s) zeta(s-1)
s3 = sigma_k(3, M1)                   # zeta(s) zeta(s-3)

cb = [0] * M1
stripe = [0] * M1
five = [[0, 0, 0] for _ in range(M1)]
lieb = [0] * M1
for x, y, n in ball2(N):
    cb[n] += -1 if (x + y) % 2 else 1
    stripe[n] += -1 if x % 2 else 1
    j = (x + 2 * y) % 5
    five[n][min(j, 5 - j)] += 1
    if n and not (x % 2 and y % 2):
        lieb[n] += 4 if (x % 2 == 0 and y % 2 == 0) else -2
assert all(v[1] == v[2] for v in five)
sq5 = [F(2 * v[0] - v[1], 2) for v in five]             # c_0 - (c_1 + c_2)/4 with c_1 = c_2
tri = [[0, 0, 0] for _ in range(M1)]
kag = [F(0)] * M1
for a, b, n in ballA(N):
    tri[n][(a - b) % 3] += 1
    if n and ((1 + a) % 2, b % 2) != (0, 0):
        kag[n] += 1 if ((1 + a) % 2, b % 2) == (1, 0) else F(-1, 2)
t120 = [F(2 * v[0] - v[1] - v[2], 2) for v in tri]
Q = 2 * N + 1
t3, t4 = theta3(Q), theta4(Q)
t44 = spow(theta4(M1), 4, M1)
t48 = spow(theta4(M1), 8, M1)
r4 = spow(t3, 4, Q)
r8 = spow(t3, 8, Q)
rootser = [x + y for x, y in zip(mul(spow(t4, 2, Q), spow(t3, 6, Q), Q), mul(spow(t3, 2, Q), spow(t4, 6, Q), Q))]
e8root = [0] + [rootser[2 * m] // 2 for m in range(1, M1)]
d8 = [0] + [r8[2 * m] for m in range(1, M1)]
d4 = [0] + [r4[2 * m] for m in range(1, M1)]

CASES = [  # name, a, p, e, N, non-zero roots, expected agreement
    ("checkerboard of Z^2", cb, 2, e4, [-4, 8], [F(1, 2)], True),
    ("stripes (-1)^x of Z^2", stripe, 2, e4, [0, -4, 8], [F(1, 2)], True),
    ("120-degree order of A2", t120, 3, e3, [-3, 9], [F(1, 3)], True),
    ("alternating Z^4", t44, 2, s1, [-8, 48, -64], [F(1, 4), F(1, 2)], True),
    ("alternating Z^8", t48, 2, s3, [-16, 256], [F(1, 16)], True),
    ("root character of E8 (variable m, norm 2m)", e8root, 2, s3, [16, -288, 512], [F(1, 2), F(1, 16)], True),
    ("CuO2 from Cu", lieb, 2, e4, [-8, 8, 16], [F(1, 2), F(-1)], True),
    ("uncharged D8 (variable m, norm 2m)", d8, 2, s3, [112, 128], [F(-7, 8)], True),
    ("kagome q = 0", kag, 2, e3, [-2, 0, 8], [F(1, 2), F(-1, 2)], False),
    ("order cos(2 pi (x+2y)/5) of Z^2", sq5, 5, e4, [-1, 5], [F(1, 5)], False),
    ("uncharged D4 (variable m, norm 2m)", d4, 2, s1, [24, -48], [F(1, 2)], False),
]


def power_of(r: F, p: int):
    if r.denominator != 1:
        return None
    v, e = r.numerator, 0
    while v % p == 0:
        v //= p
        e += 1
    return e if v == 1 and e >= 1 else None


def n_set(roots: list) -> frozenset:
    return frozenset(F(0) if r > 0 else F(1) for r in roots)


def rule_set(n1: int, n2: int, same: bool, p: int, shift: bool = True):
    e = power_of(F(n2, n1), p)
    if e is None:
        return None
    off = 1 if (same and shift) else 0
    return frozenset(F(2 * i + off, e) % 2 for i in range(e))


rows, agree, small_pos, noshift_d8 = {}, {}, {}, None
struct_ok = True
for name, a, p, e, poly, roots, expected in CASES:
    ident = all(a[n] == sum(c * (e[n // p ** j] if n % p ** j == 0 else 0) for j, c in enumerate(poly)) for n in range(1, M1))
    low = next(j for j, c in enumerate(poly) if c)
    deg = len(poly) - 1 - low
    roots_ok = len(set(roots)) == deg and all(sum(c * r ** j for j, c in enumerate(poly)) == 0 for r in roots)
    nz = [n for n in range(1, M1) if a[n] != 0][:2]
    same = a[nz[0]] * a[nz[1]] > 0
    ns, rs = n_set(roots), rule_set(nz[0], nz[1], same, p)
    agree[name] = rs is not None and rs == ns
    small_pos[name] = min(roots, key=abs) > 0
    if name.startswith("uncharged D8"):
        noshift_d8 = rule_set(nz[0], nz[1], same, p, shift=False) == ns
    struct_ok = struct_ok and ident and roots_ok
    rows[name] = {"p": p, "N (coefficients in X)": poly, "roots": [str(r) for r in roots], "identity for n <= 4096": ident, "roots are all the non-zero roots": roots_ok,
                  "first two layers (n1, n2)": nz, "a(n1), a(n2)": [str(a[nz[0]]), str(a[nz[1]])],
                  "zeros from N, classes mod 2 in units of pi/ln p": sorted(str(x) for x in ns),
                  "two-layer set, same units": None if rs is None else sorted(str(x) for x in rs), "agree": agree[name]}
ok = struct_ok and all(agree[c[0]] == c[6] for c in CASES)
controls = {"K1 the rule agrees for all eleven": all(agree.values()),
            "K2 the root of smallest modulus of N is positive in all eleven": all(small_pos.values()),
            "K3 the rule without the half-shift agrees for the uncharged D8": bool(noshift_d8)}
cf = sum(1 for v in controls.values() if not v)
detail = {"cases": rows, "agreeing": sum(agree.values()), "differing": len(agree) - sum(agree.values()),
          "controls (True = perturbed statement still holds)": controls}
emit("H123", ok, "eleven sums, n <= 4096", 11 * N, cf, len(controls), T0, detail)
if cf != len(controls):
    sys.exit(1)
if not ok:
    sys.exit(2)
