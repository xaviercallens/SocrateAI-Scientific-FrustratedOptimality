#!/usr/bin/env python3
"""L7, temoin K-c : M_9(x) exact (entiers, methode de n3b.py de N3) jusqu'a X, puis F_eps(y) = moyenne gaussienne
(ecart eps en y) de M_9(e^y) e^(-sigma_r y). Redige avec l'assistance d'une IA. Usage : m9_exact.py X EPS > out/m9_smoothed.txt"""
import sys, math
from flint import fmpz_poly
X = int(sys.argv[1]); EPS = float(sys.argv[2]); H = 9; SR = 11.445335562
c = [0]*X; k = 0
while k*(k+1)//2 < X: c[k*(k+1)//2] = (-1)**k*(2*k+1); k += 1
p = fmpz_poly(c)
for _ in range(3): p = fmpz_poly((p*p).coeffs()[:X])
pc = p.coeffs(); pc += [0]*(X-len(pc)); tau = [0] + [int(x) for x in pc[:X]]
assert tau[1:8] == [1, -24, 252, -1472, 4830, -6048, -16744]
s11 = [0]*(X+1)
for d in range(1, X+1):
    d11 = d**11
    for m in range(d, X+1, d): s11[m] += d11
spf = list(range(X+1))
for i in range(2, int(X**0.5)+1):
    if spf[i] == i:
        for j in range(i*i, X+1, i):
            if spf[j] == j: spf[j] = i
Om = [0]*(X+1)
for n in range(2, X+1): Om[n] = Om[n//spf[n]] + 1
mo = max(Om)
a = [0]*(X+1)
for n in range(1, X+1):
    num = 65520*s11[n] + (24*H*691 - 65520)*tau[n]; assert num % 691 == 0; a[n] = num//691
a1 = a[1]; assert a1 == 24*H
pows = [a1**k for k in range(mo+1)]
A = [0]*(X+1)
for d in range(2, X+1): A[d] = a[d]*pows[Om[d]-1]
M = [0]*(X+1); M[1] = 1          # M[n] = a1^(Om[n]+1) m(n), exact
for k in range(1, X//2+1):
    Mk = M[k]
    if Mk == 0: continue
    kd = k
    for d in range(2, X//k+1):
        kd += k; M[kd] -= A[d]*Mk
for n in (2, 6, 12, 360, 720, 9973):
    tot = sum((a[d]*pows[Om[d]-1] if d > 1 else 1)*M[n//d] for d in range(1, n+1) if n % d == 0); assert tot == 0, n
den = float(a1**(mo+1)); F = [0.0]*(X+1); run = 0; pos = []
for n in range(1, X+1):
    run += M[n]*pows[mo-Om[n]]; F[n] = float(run)/den
    if run > 0: pos.append(n)
print(f"# M_9 exact jusqu'a {X} ; indices n ou M_9(n) > 0 : {pos[:5]} (nombre : {len(pos)}) ; M_9({X}) * {X}^(-sigma_r) = {F[X]*X**(-SR):.9e}")
print(f"# eps = {EPS} ; colonnes : y, F_eps(y), F(y) non lisse")
y0 = math.log(1e4); y1 = math.log(9e5)
for j in range(40):
    y = y0 + (y1-y0)*j/39; lo = max(1, int(math.exp(y-6*EPS))); hi = min(X-1, int(math.exp(y+6*EPS))+1); tot = 0.0; wsum = 0.0
    for n in range(lo, hi+1):
        l0 = math.log(n); l1 = math.log(n+1); ym = 0.5*(l0+l1); g = math.exp(-0.5*((ym-y)/EPS)**2)/(EPS*math.sqrt(2*math.pi))*(l1-l0)
        tot += F[n]*math.exp(-SR*ym)*g; wsum += g
    assert abs(wsum-1) < 1e-6, wsum
    print(f"{y:.12f} {tot:.12e} {F[int(math.exp(y))]*math.exp(-SR*y):.12e}")
