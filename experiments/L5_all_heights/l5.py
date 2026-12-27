#!/usr/bin/env python3
"""L5 (PREREG.md) : constantes de la preuve, en boules (python-flint Arb). Redige avec l'assistance d'une IA.
Usage : l5.py ; sortie non nulle si une prediction ou un controle echoue."""
import sys
from fractions import Fraction as Q
from flint import arb, acb, ctx, fmpz_poly
ctx.prec = 140
NL = 4000; NT = 600
c = [0]*NL; k = 0
while k*(k+1)//2 < NL: c[k*(k+1)//2] = (-1)**k*(2*k+1); k += 1
p = fmpz_poly(c)
for _ in range(3): p = fmpz_poly((p*p).coeffs()[:NL])
pc = p.coeffs(); TAU = [0] + [int(x) for x in pc] + [0]*(NL-len(pc))
assert TAU[1:6] == [1, -24, 252, -1472, 4830]
K = arb(65520)/691
HS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]
def Lc(s, n=NT):
    tot = acb(0)
    for m in range(1, n+1):
        if TAU[m]: tot += TAU[m]*acb(m)**(-s)
    lo_ = arb(s.real.lower()); assert lo_ > 7
    tail = 2*arb(n)**(7-lo_)/(lo_-7); tu = arb(0, float(tail.upper())*1.0000001)
    return tot + acb(tu, tu)
def Zreal(h, s): s = acb(s); return (K*s.zeta()*(s-11).zeta() + (24*h-K)*Lc(s)).real
def ball(a, b): return (arb(a.numerator)/a.denominator).union(arb(b.numerator)/b.denominator)
def certify_negative(h, left, right=Q(11999, 1000), w=Q(1, 500), maxdepth=6):
    nb = 0; und = []; worst = None
    def box(x1, x2, d):
        nonlocal nb, worst
        v = Zreal(h, ball(x1, x2))
        if v < 0:
            nb += 1; u = float(v.upper()); worst = u if worst is None or u > worst else worst; return
        if d == maxdepth: und.append((float(x1), float(x2))); return
        m = (x1+x2)/2; box(x1, m, d+1); box(m, x2, d+1)
    x = left
    while x < right:
        y = min(x+w, right); box(x, y, 0); x = y
    return nb, und, worst
fails = []
def check(name, ok, detail=""):
    print(f"{name} : {'PASS' if ok else 'FAIL'} {detail}", flush=True)
    if not ok: fails.append(name)
# C1 : pour Re s >= 11.5, |zeta(s) - 1| <= zeta(11.5) - 1 = A et |L(Delta, s) - 1| <= sum_{n>=2} |tau(n)| n^-11.5 = B
s0 = arb("11.5"); A = s0.zeta() - 1
B = sum((abs(TAU[n])*arb(n)**(-s0) for n in range(2, NL+1)), arb(0)) + 2*arb(NL)**(7-s0)/(s0-7)
eps = (A + B)/(1 - B)
check("C1 eps0 < 0.0099", bool(eps < arb("0.0099")), f"A = {A.str(8, radius=False)}, B = {B.str(8, radius=False)}, eps0 <= {float(eps.upper()):.8f}")
m2 = arb("0.06") - arb("1.06")*eps
check("C2 0.06 - 1.06 eps0 > 0.049", bool(m2 > arb("0.049")), f"{m2.str(8, radius=False)} ; delta admissible < |w| * {float((m2/(1+eps)).lower()):.6f}")
print("\n h | w_h | boites Z_h < 0 sur [11.915, 11.999] | non decidees | plus grande borne superieure de Z_h")
ok3 = True
for h in HS:
    nb, und, worst = certify_negative(h, Q(11915, 1000)); ok3 &= not und
    print(f"{h:>3} | {float((1 - 24*arb(h)/K).mid()):+.6f} | {nb} | {len(und)} | {worst:.4f}", flush=True)
check("C3 Z_h < 0 sur [11.915, 11.999] pour les 18 hauteurs", ok3)
nb, und, _ = certify_negative(46, Q(1190, 100))
check("controle (i) : h = 46 sur [11.90, 11.999] echoue (zero reel en 11.9103)", len(und) > 0, f"{len(und)} boites non decidees")
z = acb(arb("11.524475279"), arb("3210.086175")); w10 = 1 - 24*arb(10)/K; r = (z-11).zeta()*z.zeta()/Lc(z) - w10
check("controle (ii) : zero certifie de L4 (h = 10) : zeta(s-11) H(s) - w proche de 0", abs(complex(r)) < 1e-4, f"|ecart| = {abs(complex(r)):.2e} (coordonnees a 1e-9 et 1e-6)")
worst = 0.0
for j in range(200):
    s = acb(arb("11.5"), arb(Q(137*j + 3, 10).numerator)/10); worst = max(worst, abs(complex(s.zeta()/Lc(s) - 1)))
check("controle (iii) : |H - 1| en 200 points de la droite 11.5 sous eps0", worst < float(eps.lower()), f"max mesure {worst:.6f}")
print("echecs :", fails); sys.exit(1 if fails else 0)
