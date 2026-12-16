"""F15-H: Arb check of the far-zone root box of far.rs at a0 = 24 (the numbers that far.rs computes in floats):
eps(24) <= 8.27e-8 (eps_up passed to far.rs); gamma0 = ln(8 (1 + eps_up)) / t0; Dmax = 1/(N0 - gamma0)^3;
root hi g22 = 1.5 >= sqrt(cm Dmax), hi g33 = 2.234375 >= cm Dmax, cm = (6/pi)^2."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb
from arbcommon import *
eps, _ = shell_constants(24)
t0 = arb.pi() * 24
eu = arb("8.27e-8")
gam = (8 * (1 + eu)).log() / t0
dmax = 1 / (N0 - gam) ** 3
cm = (6 / arb.pi()) ** 2
print("eps(24) upper", eps, "<= 8.27e-8:", bool(arb(eps) <= eu))
print("gamma0", gam.str(10), "Dmax", dmax.str(10))
print("1.5 >= sqrt(cm Dmax):", bool(arb(1.5) >= (cm * dmax).sqrt()), " 2.234375 >= cm Dmax:", bool(arb(2.234375) >= cm * dmax))
