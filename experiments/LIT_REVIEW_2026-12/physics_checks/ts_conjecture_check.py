"""Tier X (floating, high precision mpmath/flint) check, written for the physics literature review.
Question: for f_a(r^2) = exp(-pi a r^2) + a^{-3/2} exp(-pi r^2/a) (completely monotone in r^2), is the energy per
particle of m.c.c. at density 1 below the Maxwell (convex-hull) energy of FCC/BCC phase coexistence?
If yes, the Torquato-Stillinger 2008 conjecture (CM potentials in d=3: ground states FCC / BCC / their coexistence)
fails for this potential at density 1. Energy per particle (up to the factor 1/2): E_L(v) = sum_{x in v^{1/3}L, x!=0} f_a(|x|^2).
"""
import sys
try:
    import mpmath as mp
except ImportError:
    from flint import arb  # noqa
    raise SystemExit("need mpmath")
mp.mp.dps = 90
a = mp.mpf(sys.argv[1]) if len(sys.argv) > 1 else mp.mpf(16)

def t3(x):  # sum_n exp(-pi x n^2); Jacobi transform for x < 1
    if x < 1:
        return mp.jtheta(3, 0, mp.e**(-mp.pi/x))/mp.sqrt(x)
    return mp.jtheta(3, 0, mp.e**(-mp.pi*x))
def t2(x):  # sum_n exp(-pi x (n+1/2)^2) = x^{-1/2} sum_n (-1)^n exp(-pi n^2/x)
    if x < 1:
        return mp.jtheta(4, 0, mp.e**(-mp.pi/x))/mp.sqrt(x)
    return mp.jtheta(2, 0, mp.e**(-mp.pi*x))
def theta_bct(A, C, s):
    return t3(s*A)**2*t3(s*C) + t2(s*A)**2*t2(s*C)
LAT = {"FCC": (mp.mpf(2)**(mp.mpf(1)/3), mp.mpf(2)**(mp.mpf(4)/3)),
       "BCC": (mp.mpf(2)**(mp.mpf(2)/3), mp.mpf(2)**(mp.mpf(2)/3)),
       "mcc": (mp.sqrt(2), mp.mpf(2))}
def E(name, v):
    A, C = LAT[name]
    w = v**(mp.mpf(2)/3)
    return theta_bct(A, C, a*w) - 1 + a**(-mp.mpf(3)/2)*(theta_bct(A, C, w/a) - 1)

# lower convex hull of min(E_FCC, E_BCC) on a grid in v, evaluated at v = 1
grid = sorted(set([mp.mpf(1) + mp.mpf(k)/mp.mpf(2**s) for s in (4, 8, 16, 24, 32, 40, 48) for k in range(-16, 17)]
                  + [mp.mpf(1)/2 + mp.mpf(k)/40 for k in range(0, 61)]))
grid = [v for v in grid if v > mp.mpf("0.4")]
pts = [(v, min(E("FCC", v), E("BCC", v))) for v in grid]
best = min(p[1] for p in pts if p[0] == 1)
for (v1, e1) in pts:
    if v1 >= 1: continue
    for (v2, e2) in pts:
        if v2 <= 1: continue
        chord = e1 + (e2 - e1)*(1 - v1)/(v2 - v1)
        if chord < best: best = chord
em = E("mcc", mp.mpf(1)); ef = E("FCC", mp.mpf(1)); eb = E("BCC", mp.mpf(1))
print("a =", a)
print("E_FCC(1) - E_mcc(1) =", mp.nstr(ef - em, 15))
print("E_BCC(1) - E_mcc(1) =", mp.nstr(eb - em, 15))
print("hull(FCC,BCC)(1) - E_mcc(1) =", mp.nstr(best - em, 15), "(grid hull, Tier X)")
