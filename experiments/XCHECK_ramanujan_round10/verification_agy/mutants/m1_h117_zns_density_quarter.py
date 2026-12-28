#!/usr/bin/env python3
"""H117 (round 10). First-layer dominance for CsCl and ZnS (diamond has the same |a|), lab coordinates (first layer at n = 3):
S_X(sigma) = sum_{n > 3} |a_X(n)| n^(-sigma) / (|a_X(3)| 3^(-sigma)), |a_cscl(n)| = [4 | n] r_3(n/4) + [n = 3 mod 8] r_3(n),
|a_zns(n)| = [8 | n] r_3(n/4) + [n = 3 mod 8] r_3(n)/2 (H114: the two supports are disjoint and each part has one sign).
Statement: S_cscl(2.362) < 1 < S_cscl(2.361), S_zns(2.196) < 1 < S_zns(2.195).
Method of h116.py; classes modulo 2 (CsCl: all even, all odd; density 2/8) and modulo 4 (ZnS: 2 D3 with weight 1, all odd with
weight 1/2; density (4 + 4)/64). One JSON line."""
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
ABS = {"cscl": [F((r3[n // 4] if n % 4 == 0 else 0) + (r3[n] if n % 8 == 3 else 0)) for n in range(N + 1)],
       "zns": [(r3[n // 4] if n % 8 == 0 else 0) + (F(r3[n], 2) if n % 8 == 3 else 0) for n in range(N + 1)]}
TAIL = {"cscl": (2, F(1, 4)), "zns": (4, F(1, 4))}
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
    m, d = TAIL[x]
    w = sum(ABS[x][:root * root + 1], F(0))
    return tail3(s, root, m, d, d, w, w)


def S(x: str, s: F) -> RI:
    return (partial(x, s, 4, N) + tail(x, s, ROOT)) / (table(s)[3] * ABS[x][3])


def consistent(x: str, s: F) -> bool:
    return tail(x, s, 71).overlaps(partial(x, s, 71 * 71 + 1, N) + tail(x, s, ROOT))


one = F(1)
V = {"S_cscl(2.362)": S("cscl", F(2362, 1000)), "S_cscl(2.361)": S("cscl", F(2361, 1000)),
     "S_zns(2.196)": S("zns", F(2196, 1000)), "S_zns(2.195)": S("zns", F(2195, 1000))}
parts = {"S_cscl(2.362) < 1": V["S_cscl(2.362)"].lt(one), "1 < S_cscl(2.361)": V["S_cscl(2.361)"].gt(one),
         "S_zns(2.196) < 1": V["S_zns(2.196)"].lt(one), "1 < S_zns(2.195)": V["S_zns(2.195)"].gt(one)}
ok = all(parts.values())
C = {"cscl 2.35": S("cscl", F(235, 100)), "zns 2.18": S("zns", F(218, 100)), "zns 2.2065": S("zns", F(22065, 10000))}
controls = {"K1 S_cscl(2.35) < 1": not C["cscl 2.35"].gt(one), "K2 S_zns(2.18) < 1": not C["zns 2.18"].gt(one),
            "K3 1 < S_zns(2.2065)": not C["zns 2.2065"].lt(one)}
cf = sum(1 for v in controls.values() if not v)
cons = {"cscl at 2.36": consistent("cscl", F(236, 100)), "zns at 2.2": consistent("zns", F(22, 10))}
detail = {"enclosures (display)": {k: v.fl() for k, v in V.items()}, "control enclosures (display)": {k: v.fl() for k, v in C.items()},
          "the four inequalities": parts, "|a_cscl(3)|, |a_zns(3)|": [str(ABS["cscl"][3]), str(ABS["zns"][3])],
          "consistency of the tail bounds between N' = 71^2 and N = 142^2": cons,
          "float estimates written before the statement was fixed": "thresholds about 2.36147 and 2.19553",
          "lab values (F32, F41)": "certified 2.363 (CsCl) and 2.2065 (ZnS, diamond); float 2.3615 and 2.19553",
          "controls (True = perturbed statement still holds)": controls}
emit("H117", ok, "two structures, sigma at 7 abscissas, n <= 20164 plus certified tails", 7, cf, len(controls), T0, detail)
if not (all(cons.values()) and cf == len(controls)):
    sys.exit(1)
if not ok:
    sys.exit(2)
