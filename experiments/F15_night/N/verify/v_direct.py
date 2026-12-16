"""Verifier: direct real-space energy (no Poisson) vs Poisson form, for one config. Checks the [C] energy formula."""
import sys, json, mpmath as mp
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from v_energy import load, setup, m_poisson, E_direct, R2_for
a = float(sys.argv[1]); mp.mp.dps = int(sys.argv[3])
B, s = setup(*load(sys.argv[2]))
R2n = R2_for(a, mp.mp.dps)
R2w = mp.mpf(mp.mp.dps + 8) * mp.log(10) * a / mp.pi
mP = m_poisson(a, B, s, R2n); mD = E_direct(a, B, s, R2n, R2w)
print(json.dumps(dict(a=a, file=sys.argv[2], R2w=float(R2w), m_poisson=mp.nstr(mP, 20), m_direct=mp.nstr(mD, 20),
                      rel_diff=mp.nstr(abs(mP - mD) / mP, 5))))
