# Dry run of the M4 error budget (floating point / Arb, not part of any proof).
# Run: taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python3 -I lean/leech_m4_budget.py
# Z(s) = sum a(n) n^-s = (65520/691)(zeta(s) zeta(s-11) - L(Delta,s)), a(n) = leechCoeff n.
# Bohr step (LeechM4.LSeries_almost_period): if |n^(-i tau) - 1| < eta for all n < M, then on Re s >= sig
#   |Z(s+i tau) - Z(s)| <= eta * S(sig) + 2 * tail_M(sig),  S(sig) = sum a(n) n^-sig = Z(sig).
# Zero step (ZeroExist.exists_zero_of_approx_on_sphere, g c = Z(z0) = 0): need 2*delta < min_{|z-z0|=rho} |Z(z)|.
from flint import acb, arb, ctx
import math
ctx.prec = 200
K = arb(65520) / 691
def sig(k, n): return sum(d**k for d in range(1, n + 1) if n % d == 0)
NT = 120
tauv = []
for n in range(1, NT + 1):
    v = 65520*sig(11, n) + 691*1008*sig(5, n) - 691*254016*sum(sig(5, k)*sig(5, n-k) for k in range(1, n))
    assert v % 762048 == 0; tauv.append(v // 762048)
assert tauv[:3] == [1, -24, 252]
def Z(s):
    L = sum((t * acb(n + 1)**(-s) for n, t in enumerate(tauv)), acb(0))
    return K * (s.zeta() * (s - 11).zeta() - L)
# tau tail beyond NT: |tau(n)| <= d(n) n^5.5 <= 2 sqrt(n) n^5.5, so tail <= 2 NT^(6.5-Re s+1)/(Re s-7.5): ~1e-9, ignored below
# M3 zero (Newton from the certified centre c)
z = acb(arb(1238401494645) / 10**11, arb(2332995957480) / 10**11)
h = arb(1) / 10**12
for _ in range(6):
    d = (Z(z + h) - Z(z)) / h
    z = z - Z(z) / d
print("z0 =", z.real.str(14, radius=False), "+ i", z.imag.str(14, radius=False), " |Z(z0)| =", abs(Z(z)).str(3))
print("|Z'(z0)| ~", abs(d).str(6))
z0 = z
rows = []
for rho_s in ["0.0005", "0.001", "0.005", "0.01"]:
    rho = arb(rho_s)
    m = min((abs(Z(z0 + rho * acb(math.cos(2*math.pi*k/720), math.sin(2*math.pi*k/720)))) for k in range(720)),
            key=lambda x: float(x.mid()))
    sg = z0.real - rho
    S = Z(acb(sg)).real          # sum a(n) n^-sig (a(n) >= 0, real point)
    delta = m / 6                # factor 3 margin: 2*delta = m/3 < m
    # need eta*S <= delta/2 and 2*tail <= delta/2
    eta = delta / 2 / S
    # tail_M(sig) <= 259 * M^(12-sig)/(sig-12)   (Lean bound norm_leechCoeff_le, integral test)
    e = float((sg - 12).mid())
    tgt = float((delta / 4).mid())
    M_lean = (259 / (e * tgt)) ** (1 / e)
    # heuristic: a(n) ~ (65520/691) zeta(12) n^11 on average
    M_avg = (float((K * arb(12).zeta()).mid()) / (e * tgt)) ** (1 / e)
    rows.append((rho_s, m, S, delta, eta, M_lean, M_avg))
    print(f"rho={rho_s}: min|Z| on circle m={m.str(5)}  sig=Re z0-rho={sg.str(8)}  S=Z(sig)={S.str(6)}"
          f"  delta=m/6={delta.str(4)}  eta={eta.str(4)}  M(Lean bound)={M_lean:.3e}  M(average)={M_avg:.3e}"
          f"  log10 q_max ~ 2M log10(4/eta)={2*M_lean*math.log10(4/float(eta.mid())):.3e}")
# check of the claimed margin with one (M, eta): error = eta*S + 2*tail <= delta/2 + delta/2 = delta = m/6; 2 delta = m/3 < m
print("margin: 2*delta / m = 1/3 by construction for every row; ratio m/(2 delta) = 3")
