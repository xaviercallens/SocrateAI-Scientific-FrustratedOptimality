#!/usr/bin/env python3
"""H115 (round 10). Cubic perovskite in doubled coordinates (A charge 2 at even^3, B charge 4 at odd^3, O charge -2 at the points with
exactly two odd coordinates): b_x(n) = sum of q_x q_y over the sites y at squared distance n from x. Statement for n <= 400:
b_A = 6 a_col - 2 a_nacl, b_B = 12 a_col + 4 a_nacl, b_O = 2 a_col + 2 a_nacl. Both sides by enumeration. One JSON line."""
import sys
import time

from round5_lib import emit
from round10_lib import ball3, theta3, theta4, dil, mul

T0 = time.time()
N = 400
PTS = list(ball3(N))


def charge(x: int, y: int, z: int, qa: int, qb: int, qo: int) -> int:
    k = (x % 2) + (y % 2) + (z % 2)
    return (qa, 0, qo, qb)[k]


def site_sum(x0: tuple, q: tuple) -> list:
    b = [0] * (N + 1)
    q0 = charge(*x0, *q)
    assert q0 != 0
    for dx, dy, dz, n in PTS:
        if n:
            b[n] += q0 * charge(x0[0] + dx, x0[1] + dy, x0[2] + dz, *q)
    return b


col = [0] * (N + 1)
nacl = [0] * (N + 1)
for x, y, z, n in PTS:
    col[n] += -1 if (x + y) % 2 else 1
    nacl[n] += -1 if (x + y + z) % 2 else 1
Q0 = (2, 4, -2)
bA, bB, bO, bO2 = site_sum((0, 0, 0), Q0), site_sum((1, 1, 1), Q0), site_sum((1, 1, 0), Q0), site_sum((1, 0, 1), Q0)
R = range(1, N + 1)


def comb(b: list, c1: int, c2: int) -> bool:
    return all(b[n] == c1 * col[n] + c2 * nacl[n] for n in R)


ok = comb(bA, 6, -2) and comb(bB, 12, 4) and comb(bO, 2, 2)
Q1 = (1, 5, -2)
k2 = comb(site_sum((0, 0, 0), Q1), 6, -2) and comb(site_sum((1, 1, 1), Q1), 12, 4) and comb(site_sum((1, 1, 0), Q1), 2, 2)
controls = {"K1 the coefficients of b_A and b_B exchanged": comb(bA, 12, 4) and comb(bB, 6, -2),
            "K2 charges (1, 5, -2) with the same right sides": k2,
            "K3 b_O = 2 a_col - 2 a_nacl": comb(bO, 2, -2)}
cf = sum(1 for v in controls.values() if not v)
M = N + 1
gen = [4 * v for v in mul(mul(theta4(M), theta4(M), M), dil(theta3(M), 4, M), M)]
gen[0] = 0
detail = {"b_A(1..8)": bA[1:9], "b_B(1..8)": bB[1:9], "b_O(1..8)": bO[1:9], "b_O the same from the site (1,0,1)": bO == bO2,
          "side prediction: sum b_O(n) q^n = 4 theta_4(q)^2 theta_3(q^4) - 4": gen[1:] == bO[1:],
          "neutrality of the cell (2 + 4 - 6)": 2 + 4 + 3 * (-2) == 0,
          "controls (True = perturbed statement still holds)": controls}
emit("H115", ok, "1 <= n <= 400, three sites", 3 * N, cf, len(controls), T0, detail)
if not (bO == bO2 and cf == len(controls)):
    sys.exit(1)
if not ok:
    sys.exit(2)
