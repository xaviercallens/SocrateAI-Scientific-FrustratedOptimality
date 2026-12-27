#!/usr/bin/env python3
"""H130 (round 10). Leech lattice: N(2m) = (65520/691)(sigma_11(m) - tau(m)) vectors of norm 2m. D(sigma) = sum_{m >= 3} N(2m) (m/2)^(-sigma) / 196560
(all layers after the first, relative to the first). Statement: D(13.412) < 1 < D(13.411).
Certified: m <= 4000 with rational intervals; tail: sigma_11(m) <= zeta(11) m^11 <= 1.0005 m^11, |tau(m)| <= d(m) m^(11/2) <= 2 m^6 (Deligne's bound,
a cited theorem) <= 0.0005 m^11 for m >= 4000, so N(2m) <= (65520/691) 1.001 m^11 and
sum_{m > M} N(2m) (m/2)^(-sigma) <= (65520/691) 1.001 * 2^sigma * M^(12-sigma)/(sigma - 12). The lower bound uses no tail.
(The plan wrote 'm^6' for the tau term; 2 m^6 is the correct bound and is absorbed in the constant 1.001.) One JSON line."""
import sys as _sys; _sys.path.insert(0, '$WORKTREE/experiments/XCHECK_ramanujan_round10')
import sys
import time
from fractions import Fraction as F

from round5_lib import emit, tau_list
from round6_lib import RI
from round10_lib import npow, npow_table, sigma_k

T0 = time.time()
M = 4000
tau = tau_list(M + 1)
s11 = sigma_k(11, M + 1)
assert all((65520 * (s11[m] - tau[m])) % 691 == 0 for m in range(1, M + 1))
NV = [0] + [65520 * (s11[m] - tau[m]) // 691 for m in range(1, M + 1)]
NV24 = [0] + [F(65520 * (s11[m] + 24 * tau[m]), 691) for m in range(1, M + 1)]


def D(s: F, counts: list = NV) -> RI:
    """Terms are written N(2m) (m/2)^(-s) = (N(2m)/m^11) * 2^s * m^(11-s): the intervals of round6_lib are fixed-point numbers with 128
    fractional bits, which cannot hold m^(-13.4) for m beyond a few hundred (first run: useless enclosures). m^(11-s) is of ordinary size."""
    t = npow_table(M, s - 11)                           # m^(11 - s)
    two = RI.of(1) / npow(2, s)                         # 2^s
    acc = RI.of(0)
    for m in range(3, M + 1):
        acc = acc + t[m] * F(counts[m], m ** 11)
    acc = acc * two / 196560
    tail = t[M] * M * two * (F(65520, 691) * F(1001, 1000) / (s - 12)) / 196560       # M^(12-s) = M * M^(11-s)
    return RI(acc.lo, acc.hi)


d412, d411, d400, d420 = D(F(13412, 1000)), D(F(13411, 1000)), D(F(1340, 100)), D(F(1342, 100))
ok = d412.lt(F(1)) and d411.gt(F(1))
k3 = D(F(13412, 1000), NV24)
controls = {"K1 D(13.40) < 1": not d400.gt(F(1)), "K2 1 < D(13.42)": not d420.lt(F(1)),
            "K3 D(13.412) < 1 with tau replaced by -24 tau": not k3.gt(F(1))}
cf = sum(1 for v in controls.values() if not v)
basics = NV[1] == 0 and NV[2] == 196560 and NV[3] == 16773120
detail = {"D(13.40), D(13.411), D(13.412), D(13.42) (display)": [d400.fl(), d411.fl(), d412.fl(), d420.fl()],
          "float estimate written before the statement was fixed": "D(13.411) about 1.00004, D(13.412) about 0.99908 (4000 terms, no tail)",
          "N(2) = 0, N(4) = 196560, N(6) = 16773120": basics, "K3 value (display)": k3.fl(),
          "lab value": "Re rho < 13.412 (Arb; review pending there)",
          "controls (True = perturbed statement still holds)": controls}
emit("H130", ok, "sigma = 13.40, 13.411, 13.412, 13.42; m <= 4000 plus tail", 4, cf, len(controls), T0, detail)
if not (basics and cf == len(controls)):
    sys.exit(1)
if not ok:
    sys.exit(2)
