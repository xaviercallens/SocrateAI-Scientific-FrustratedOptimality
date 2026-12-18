import sys; sys.path.insert(0,'.')
from flint import arb, acb, ctx
import certify_approx as C
exec(open('/mnt/data/xdev-cache/fibo/probe.py').read().split("for name, L, S in")[0].replace("c = acb(arb","c0 = acb(arb"))
tau = C.TAU
for s in [acb(2), acb("1.5","3"), acb("1.0116433785146361466","2892.3989983764043229"), acb("1.3","7")]:
    mine = Z(s, tau, arb(1)); theirs = 2 * C.F(s, 6)
    r = mine / theirs
    print(s.real.mid().str(6), s.imag.mid().str(6), "ratio mine/theirs =", r.real.str(15), r.imag.str(5))
