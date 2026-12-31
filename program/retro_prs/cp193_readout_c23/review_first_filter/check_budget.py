#!/usr/bin/env python3
"""Reviewer's float/mpmath re-derivation of the budget constants of readout_c23.py (not rigorous; a cross-check).
1. JC bound |J(b+iy)| <= JC/|y|^6 for b in [-1,0]: sampled ratio.
2. G bound: sampled |G(x+iy)| / (pre * Gb(y)) over x in [-1/2,1/2].
3. E2 sup: fine float grid of JC (4+y^2)/y^6 Gb(y) on 12.88..60 and 23.1..60 (step 1e-4), plus tail at 60.
4. Hadamard: actual Re Lambda'/Lambda(2+it) (numerical, via zeros_mp.Lam) vs the script's HAD bound 2.5426;
   and -zeta'/zeta(2), -zeta'/zeta(7/4) vs the script's prime sums.
5. E3: float re-evaluation of (1/2pi) int |J(-7/4+ix)| (c1 + 2 log(|x+t|+2)) dx * 64^(-5/4)."""
import sys, math, cmath
import mpmath as mp
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import zeros_mp as Z

t = 5.11568333
L6 = math.log(6)
def J(s):
    if abs(s) < 1e-14: return 1.0
    v = 24/(21*L6)*(2**s + 3**s - 2)/s
    for a in (1, 2, 3, -1, -1):
        v *= (2**s - 2**a)/(s - a) if abs(s - a) > 1e-12 else math.log(2)*2**a
    return v
FACT = [(81/64, 8), (289/256, 8), (14/3, 1), (7/3, 1)]
def G(z):
    v = cmath.exp(z*math.log(64))
    for r, n in FACT: v *= ((1 + cmath.exp(z*math.log(r)))/2)**n
    return v
pre = math.sqrt(64)*math.prod(r**(n/4) for r, n in FACT)
def Gb(y): return math.prod((math.cos(y*math.log(r)/2)**2 + math.sinh(math.log(r)/4)**2)**(n/2) for r, n in FACT)
JC = 24/(21*1.791)*4*3*5*9*1.5**2
print(f"JC = {JC:.3f}, pre = {pre:.4f}")

# 1
worst = 0
for i in range(0, 101):
    b = -i/100
    for k in range(1, 400):
        y = 12 + k*0.25
        for yy in (y, -y):
            worst = max(worst, abs(J(complex(b, yy)))*abs(yy)**6/JC)
print("1. max |J(b+iy)| |y|^6 / JC over b in [-1,0], 12<|y|<112 :", worst, "(must be <= 1)")
# 2
worst = 0
for i in range(0, 41):
    x = -0.5 + i/40
    for k in range(0, 4000):
        y = 12 + k*0.012
        worst = max(worst, abs(G(complex(x, y)))/(pre*Gb(y)))
print("2. max |G(x+iy)| / (pre Gb(y)) over |x|<=1/2 :", worst, "(must be <= 1)")
# 3
def f(y): return JC*(4 + y*y)/y**6*Gb(y)
sup = 0
for y0 in (18 - t, 18 + t):
    k = 0
    while True:
        y = y0 + k*1e-4
        if y > 60: break
        sup = max(sup, f(y)); k += 1
tailc = math.prod((1 + math.sinh(math.log(r)/4)**2)**(n/2) for r, n in FACT)
tail = JC*(4 + 3600)/60**6*tailc
print(f"3. fine-grid sup = {sup:.6e}, tail bound at 60 = {tail:.3e}; script sup 1.00533e-04")
ymax = max(((y0 + k*1e-3) for y0 in (18 - t,) for k in range(0, 2000)), key=f)
print("   argmax near y =", ymax, " f =", f(ymax))
# 4
mp.mp.dps = 40
s = mp.mpc(2, t)
fl = lambda x: sum(Z.Lam(x, 120))
had_actual = (mp.diff(fl, s)/fl(s)).real
print("4. actual Re Lambda'/Lambda(2+it) =", had_actual, " script bound HAD = 2.542585")
print("   -zeta'/zeta(2) =", -mp.zeta(2, derivative=1)/mp.zeta(2), "  -zeta'/zeta(7/4) =", -mp.zeta(1.75, derivative=1)/mp.zeta(1.75))
print("   log(23)/2 - log(2pi) + Re psi(2+it) =", mp.log(23)/2 - mp.log(2*mp.pi) + mp.digamma(s).real)
# 5
LM74 = float(-mp.zeta(1.75, derivative=1)/mp.zeta(1.75))
c1 = math.log(23) + 2*math.log(2*math.pi) + 2*(math.pi/2 + 2/7 + 1/24) + math.pi + 2*LM74
h = 0.005; acc = 0; x = -200
while x < 200:
    xm = x + h/2
    acc += abs(J(complex(-1.75, xm)))*(c1 + 2*math.log(abs(xm + t) + 2))*h; x += h
print(f"5. c1 = {c1:.4f}; E3 float = {acc/(2*math.pi)*64**-1.25:.6e} (script 4.5088e-03)")
# also the true sup of |psi(w)| - log|w| on Re w = 7/4 vs pi/2 + 2/7 + 1/24
m = max(float(abs(mp.digamma(mp.mpc(1.75, Y))) - mp.log(abs(mp.mpc(1.75, Y)))) for Y in [k*0.1 for k in range(-2000, 2001)])
print(f"   max_Y |psi(7/4+iY)| - log|7/4+iY| = {m:.4f}  vs claimed {math.pi/2 + 2/7 + 1/24:.4f}")
