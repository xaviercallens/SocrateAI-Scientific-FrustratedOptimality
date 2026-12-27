#!/usr/bin/env python3
"""L7 : recensement bas des zeros de Z_9 (10.5 <= Re <= 12.3, 0.5 <= Im <= TMAX), Newton en boules (point milieu), et
comptage par variation d'argument sur le bord. Redige avec l'assistance d'une IA. Palier X.
Usage : l7_low.py TMAX > out/low_zeros.txt"""
import sys, math, cmath
from flint import acb, arb, ctx, fmpz_poly
ctx.prec = 80
TMAX = float(sys.argv[1]); H = 9; KK = arb(65520)/691; W = float((1 - 24*arb(H)/KK).mid()); NT = 300
c = [0]*NT; k = 0
while k*(k+1)//2 < NT: c[k*(k+1)//2] = (-1)**k*(2*k+1); k += 1
p = fmpz_poly(c)
for _ in range(3): p = fmpz_poly((p*p).coeffs()[:NT])
pc = p.coeffs(); TAU = [0] + [int(x) for x in pc] + [0]*(NT-len(pc)); assert TAU[1:6] == [1, -24, 252, -1472, 4830]
LOGN = [None] + [arb(n).log() for n in range(1, NT+1)]
def LG(s):
    """(L(Delta, s), G(s)) au point s (complexe Python), milieu des boules ; queue de L negligee (< 1e-8 pour Re s >= 10.5)."""
    z = acb(s.real, s.imag); L = acb(0)
    for n in range(1, NT+1):
        if TAU[n]: L += TAU[n]*(-z*LOGN[n]).exp()
    G = z.zeta()*(z-11).zeta()/L; return complex(L), complex(G)
def f(s): return LG(s)[1] - W
def newton(s):
    for _ in range(30):
        if not (10.3 < s.real < 12.5 and 0.2 < s.imag < TMAX + 2): return None
        e = 1e-6; d = (f(s+e) - f(s-e))/(2*e); st = f(s)/d
        if abs(st) < 1e-13: 
            L, G = LG(s); return s, d, L
        if abs(st) > 0.05: st *= 0.05/abs(st)
        s -= st
    return None
DS, DT = 0.05, 0.1
ns = int(round((12.3-10.5)/DS)); nt = int(round((TMAX-0.5)/DT))
grid = [[f(complex(10.5+i*DS, 0.5+j*DT)) for i in range(ns+1)] for j in range(nt+1)]
def dang(a, b): return cmath.phase(b/a)
found = []
for j in range(nt):
    for i in range(ns):
        q = [grid[j][i], grid[j][i+1], grid[j+1][i+1], grid[j+1][i]]
        wnd = sum(dang(q[k], q[(k+1) % 4]) for k in range(4))/(2*math.pi)
        if abs(wnd) > 0.5:
            r = newton(complex(10.5+(i+0.5)*DS, 0.5+(j+0.5)*DT))
            if r: found.append(r)
found.sort(key=lambda r: (r[0].imag, r[0].real)); zs = []
for r in found:
    if 10.5 <= r[0].real <= 12.3 and 0.5 <= r[0].imag <= TMAX and not any(abs(r[0]-q[0]) < 1e-7 for q in zs[-6:]): zs.append(r)
# variation d'argument sur le bord (pas fin), sens direct
def edge(a, b, n):
    tot = 0.0; prev = f(a)
    for k in range(1, n+1):
        cur = f(a + (b-a)*k/n); tot += dang(prev, cur); prev = cur
    return tot
c1, c2, c3, c4 = complex(10.5, 0.5), complex(12.3, 0.5), complex(12.3, TMAX), complex(10.5, TMAX)
step = 0.004; tot = edge(c1, c2, int(1.8/step)) + edge(c2, c3, int((TMAX-0.5)/step)) + edge(c3, c4, int(1.8/step)) + edge(c4, c1, int((TMAX-0.5)/step))
# zeros reels de Z_9 sur [10.5, 11.99] : G - W change de signe
reals = []; xs = [10.5 + 0.001*k for k in range(1491)]; vals = [f(complex(x, 0)).real for x in xs]
for k in range(len(xs)-1):
    if vals[k]*vals[k+1] < 0:
        a, b = xs[k], xs[k+1]
        for _ in range(60):
            m = 0.5*(a+b)
            if f(complex(a, 0)).real*f(complex(m, 0)).real <= 0: b = m
            else: a = m
        s = complex(0.5*(a+b), 0); e = 1e-6; d = (f(s+e) - f(s-e))/(2*e); L, G = LG(s); reals.append((s, d, L))
print(f"# recensement bas : rectangle [10.5, 12.3] x [0.5, {TMAX}] ; zeros trouves : {len(zs)} ; variation d'argument sur le bord / 2 pi : {tot/(2*math.pi):.4f}")
print(f"# w = {W:.12f} ; colonnes : type, Re rho, Im rho, Re G', Im G', Re L, Im L")
for s, d, L in reals: print(f"REAL {s.real:.12f} 0 {d.real:.10e} {d.imag:.3e} {L.real:.12f} {L.imag:.3e}")
for s, d, L in zs: print(f"ZERO {s.real:.12f} {s.imag:.9f} {d.real:.10e} {d.imag:.10e} {L.real:.12f} {L.imag:.12f}")
