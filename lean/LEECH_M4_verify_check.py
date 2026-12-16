# Run: taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python3 -I lean/LEECH_M4_verify_check.py  (~50 s; output: verifyM4/num/m4_recheck.log)
# Verifier's independent recomputation of the M4 budget (not the producer's script).
# Z(s) = sum a(n) n^-s, a(n) = (65520/691)(sigma11(n) - tau(n)); tau from q prod (1-q^n)^24 (not sigma convolution).
from flint import acb, arb, ctx, fmpz_poly
import math, sys
ctx.prec = 160
N = 1500
# tau(n) via Delta = q prod (1-q^n)^24, truncated power series with integer arithmetic
P = [0]*(N+1); P[0] = 1
for n in range(1, N+1):
    for _ in range(24):  # multiply by (1 - q^n)
        for k in range(N, n-1, -1):
            P[k] -= P[k-n]
tau = [0] + P[:N]           # tau[n] = coeff of q^n in Delta = P[n-1]
assert tau[1:6] == [1, -24, 252, -1472, 4830], tau[1:6]
def sigma11(n): return sum(d**11 for d in range(1, n+1) if n % d == 0)
# leechCoeff check: a(2) = 196560, a(3) = 16773120 (Lean: a3 2 = 589680, a3 3 = 50319360, a = a3/3)
a = lambda n: (65520*(sigma11(n) - tau[n])) // 691
assert all((65520*(sigma11(n)-tau[n])) % 691 == 0 for n in range(1, 60))
assert a(1) == 0 and a(2) == 589680//3 and a(3) == 50319360//3
K = arb(65520)/691
def LDelta(s):
    # tail bound: |tau(n)| <= d(n) n^5.5 <= 2 sqrt(n) n^5.5 ; sum_{n>N} n^{6-Re s} <= N^{7-Re s}/(Re s-7)
    S = acb(0)
    for n in range(1, N+1):
        S += tau[n] * acb(n)**(-s)
    x = float(s.real.mid())
    err = 2*N**(7-x)/(x-7)
    return S + acb(0, 0).__class__(arb(0, err), arb(0, err))
def Z(s): return K*(s.zeta()*(s-11).zeta() - LDelta(s))
def dZ(s, h=arb(10)**-9):
    hh = acb(h)
    return (Z(s+hh) - Z(s-hh))/(2*hh)
z = acb(arb("12.3840"), arb("23.3300"))
for _ in range(8):
    z = acb(z.mid()); z = z - Z(z)/dZ(z)
print("z0 =", z.real.str(15, radius=False), "+ i", z.imag.str(15, radius=False))
print("|Z(z0)| =", abs(Z(z)).str(5), " |Z'(z0)| =", abs(dZ(z)).str(8))
print("Lean window check: 12.384 < Re z0 < 12.385:", 12.384 < float(z.real.mid()) < 12.385,
      " 23.3299 < Im z0 < 23.3300:", 23.3299 < float(z.imag.mid()) < 23.3300)
print("Z(14) =", Z(acb(14)).str(10), " (w=14 used as non-zero witness; M2d covers Re>=13.412)")
z0 = acb(z.mid())
# direct partial-sum sanity check of the formula: sum_{n<=N} a(n) n^-14 vs Z(14)
ps = sum((arb(a(n))*arb(n)**-14 for n in range(1, 1501)), arb(0))
print("partial sum a(n) n^-14 up to 1500 =", ps.str(10), "(tail ~ 2000^-2 * const)")
for rs in ["0.0005", "0.001", "0.005", "0.01"]:
    rho = arb(rs); K2 = 720
    vals = [abs(Z(z0 + rho*acb(math.cos(2*math.pi*k/K2), math.sin(2*math.pi*k/K2)))) for k in range(K2)]
    m = min(vals, key=lambda v: float(v.mid())); mx = max(vals, key=lambda v: float(v.mid()))
    sg = z0.real - rho
    S = Z(acb(sg)).real
    delta = m/6
    eta = delta/2/S
    e = float((sg-12).mid()); tgt = float((delta/4).mid())
    M_lean = (259/(e*tgt))**(1/e)
    print(f"rho={rs}: min|Z|={m.str(6)} max|Z|={mx.str(6)} m/(|Z'|rho)={float((m/(abs(dZ(z0))*rho)).mid()):.4f} "
          f"sigma={sg.str(9)} S=Z(sigma)={S.str(7)} delta=m/6={delta.str(5)} eta={eta.str(5)} M(Lean tail bound)={M_lean:.3e}")
