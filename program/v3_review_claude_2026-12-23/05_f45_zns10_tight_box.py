import sys, time
sys.path.insert(0, sys.argv[1])
import v3_independent_f45_cert as m
from fractions import Fraction as Fr
from flint import arb, ctx
zs = m.parse_stage_x_zeros()
mt, _ = m.certify_mmp_bounds("zns", 199.0, 361.0)
s0, t0 = zs["zns"][10]
info = m.cert_box("zns", s0, t0, Fr(1, 2000), mt)
ctx.prec = 300
T = 2 * arb.pi() / (arb(8) / 3).log()
lo = m.fr_to_arb(t0 - Fr(1, 2000)) / T; hi = m.fr_to_arb(t0 + Fr(1, 2000)) / T
k = round(float(lo.mid()))
print("zero", float(s0), float(t0), "w", info["w_str"], "rad", info["w_rad"], "k", k, "offset", (lo - k).str(10), (hi - k).str(10), "sec", info["sec"])
