"""it07: controls of the it03 certificate (no new claim).
(1) m_L'(1) formula vs central finite differences (h = 1e-20, 300 bits).
(2) the tilted line of it03 really lies below E_FCC and E_BCC: evaluate E_L(v) - l(v) = t^2/v + m_L(v) - c + sigma t on a
    grid t = +-10^-k (k = 0.5..40) and v = 1e-3..1e3, with c and sigma read from it03_tilted.json; report the minimum.
(3) planted fault: with c replaced by m_FCC(1) (i.e. claiming NO Maxwell gain) the same grid must show a negative value."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h3lib import *
a = 16
h = arb(10) ** (-20)
for n in ("FCC", "BCC"):
    fd = (m(n, a, 1 + h) - m(n, a, 1 - h)) / (2 * h)
    print(n, "m'(1) formula", dm1(n, a).str(20), " finite difference", fd.str(20), " overlap:", dm1(n, a).overlaps(fd) or (abs(dm1(n,a)-fd) < abs(fd)*arb(10)**-30))
J = json.load(open("it03_tilted.json"))
c = arb(J["c"]); sigma = arb(J["sigma"]); mF = m("FCC", a, 1)
ts = [s * arb(10) ** (-arb(k) / 2) for k in range(1, 81) for s in (1, -1) if not (s == -1 and k < 1)]
ts = [t for t in ts if 1 + t > 0] + [arb(x) for x in (0, 2, 9, 99, 999)] + [-(1 - arb(10) ** -j) for j in (1, 2, 3)]
def gap(n, t, cc):
    v = 1 + t
    return t * t / v + m(n, a, v) - cc + sigma * t
mins = {n: min((gap(n, t, c) for t in ts), key=lambda x: float(x.mid())) for n in ("FCC", "BCC")}
print("min over %d grid points of E_L - l:  FCC %s   BCC %s  (both must be > 0)" % (len(ts), mins["FCC"].str(8), mins["BCC"].str(8)))
assert all(gap(n, t, c) > 0 for n in ("FCC", "BCC") for t in ts)
bad = min((gap(n, t, mF) for n in ("FCC", "BCC") for t in ts), key=lambda x: float(x.mid()))
print("planted fault (c := m_FCC(1), no Maxwell gain): min of E_L - l on the grid =", bad.str(8), " -> detected:", bool(bad < 0))
