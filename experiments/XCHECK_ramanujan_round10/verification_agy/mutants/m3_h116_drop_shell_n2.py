#!/usr/bin/env python3
"""H116 (round 10). First-layer dominance S_X(sigma) = sum_{n > 1} |a_X(n)| n^(-sigma) / |a_X(1)| for X = NaCl, col, tri3 on Z^3.
Statement: S_nacl(2.290) < 1 < S_nacl(2.289), S_col(2.531) < 1 < S_col(2.530), S_tri3(1.955) < 1 < S_tri3(1.945).

Certified: n <= N = 142^2 with rational intervals (round6_lib; n^(-sigma) for primes by exp/log, products for the others);
n > N by round10_lib.tail3 (lattice points of each class modulo m in balls, partial summation; facts T2, T3 of round10_lib).
|a_X(n)| for n <= N comes from r_3(n) and the formulas tested for n <= 400 in H110 and H111 (they are elementary theorems:
the number of odd coordinates is n mod 4; the residues modulo 3 of the coordinates). For tri3 and 3 | n the tail uses
0 <= |a(n)| <= r_3(n/9) + (r_3(n) - r_3(n/9))/8 (a = r_3(n/9) - (r_3(n) - r_3(n/9))/8), which is why its enclosure is wider.
One JSON line; "controls_failed" counts the perturbed statements that are FALSE."""
import sys as _sys; _sys.path.insert(0, '$WORKTREE/experiments/XCHECK_ramanujan_round10')
import sys
import time
from fractions import Fraction as F

from round5_lib import emit
from round6_lib import RI
from round10_lib import r_list, npow_table, tail3

T0 = time.time()
ROOT = 142
N = ROOT * ROOT
r3 = r_list(3, N + 1)
KCOL = (F(1), F(1, 3), F(1, 3), F(1))


def nine(n: int) -> int:
    return r3[n // 9] if n % 9 == 0 else 0


ABS = {"nacl": [F(v) for v in r3],
       "col": [r3[n] * KCOL[n % 4] for n in range(N + 1)],
       "tri3": [F(r3[n], 2) if n % 3 == 1 else F(r3[n], 4) if n % 3 == 2 else abs(F(9 * nine(n) - r3[n], 8)) for n in range(N + 1)]}
TRI_HI = [ABS["tri3"][n] if n % 3 else nine(n) + F(r3[n] - nine(n), 8) for n in range(N + 1)]
TRI_LO = [ABS["tri3"][n] if n % 3 else F(0) for n in range(N + 1)]
# (m, dens_lo, dens_hi, weights below, weights above) for the tails; n = 0 (the origin) belongs to the counts W
TAIL = {"nacl": (1, F(1), F(1), ABS["nacl"], ABS["nacl"]),
        "col": (2, F(1, 2), F(1, 2), ABS["col"], ABS["col"]),
        "tri3": (3, F(6, 27), F(8, 27), TRI_LO, TRI_HI)}
TABLES = {}


def table(s: F) -> list:
    if s not in TABLES:
        TABLES[s] = npow_table(N, s)
    return TABLES[s]


def partial(x: str, s: F, lo: int, hi: int) -> RI:
    t = table(s)
    acc = RI.of(0)
    a = ABS[x]
    for n in range(lo, hi + 1):
        if a[n]:
            acc = acc + t[n] * a[n]
    return acc


def tail(x: str, s: F, root: int) -> RI:
    m, dlo, dhi, wlo, whi = TAIL[x]
    n = root * root
    return tail3(s, root, m, dlo, dhi, sum(wlo[:n + 1], F(0)), sum(whi[:n + 1], F(0)))


def S(x: str, s: F) -> RI:
    return (partial(x, s, 3, N) + tail(x, s, ROOT)) / ABS[x][1]


def consistent(x: str, s: F) -> bool:
    """The tail bounds from N' = 71^2 must overlap (exact sum over N' < n <= N) + (tail bounds from N)."""
    return tail(x, s, 71).overlaps(partial(x, s, 71 * 71 + 1, N) + tail(x, s, ROOT))


one = F(1)
V = {("nacl", "2.290"): S("nacl", F(2290, 1000)), ("nacl", "2.289"): S("nacl", F(2289, 1000)),
     ("col", "2.531"): S("col", F(2531, 1000)), ("col", "2.530"): S("col", F(2530, 1000)),
     ("tri3", "1.955"): S("tri3", F(1955, 1000)), ("tri3", "1.945"): S("tri3", F(1945, 1000))}
parts = {"S_nacl(2.290) < 1": V[("nacl", "2.290")].lt(one), "1 < S_nacl(2.289)": V[("nacl", "2.289")].gt(one),
         "S_col(2.531) < 1": V[("col", "2.531")].lt(one), "1 < S_col(2.530)": V[("col", "2.530")].gt(one),
         "S_tri3(1.955) < 1": V[("tri3", "1.955")].lt(one), "1 < S_tri3(1.945)": V[("tri3", "1.945")].gt(one)}
ok = all(parts.values())
C = {"nacl 2.28": S("nacl", F(228, 100)), "col 2.52": S("col", F(252, 100)), "tri3 1.93": S("tri3", F(193, 100)), "nacl 2.30": S("nacl", F(230, 100))}
controls = {"K1 S_nacl(2.28) < 1": not C["nacl 2.28"].gt(one), "K2 S_col(2.52) < 1": not C["col 2.52"].gt(one),
            "K3 S_tri3(1.93) < 1": not C["tri3 1.93"].gt(one), "K4 1 < S_nacl(2.30)": not C["nacl 2.30"].lt(one)}
cf = sum(1 for v in controls.values() if not v)
cons = {f"{x} at {s}": consistent(x, F(s)) for x, s in (("nacl", "229/100"), ("col", "253/100"), ("tri3", "39/20"))}
tails = {x: tail(x, s, ROOT).fl() for x, s in (("nacl", F(229, 100)), ("col", F(253, 100)), ("tri3", F(195, 100)))}
detail = {"enclosures (display)": {f"S_{x}({s})": v.fl() for (x, s), v in V.items()},
          "control enclosures (display)": {k: v.fl() for k, v in C.items()}, "the six inequalities": parts,
          "tails beyond n = 142^2, not normalised (display)": tails,
          "consistency of the tail bounds between N' = 71^2 and N = 142^2": cons,
          "float estimates written before the statement was fixed": "thresholds about 2.28952, 2.53075, 1.9503",
          "lab values (F32)": "2.29, 2.531, 1.9635",
          "controls (True = perturbed statement still holds)": controls}
emit("H116", ok, "three charge orders, sigma at 10 abscissas, n <= 20164 plus certified tails", 10, cf, len(controls), T0, detail)
if not (all(cons.values()) and cf == len(controls)):
    sys.exit(1)
if not ok:
    sys.exit(2)
