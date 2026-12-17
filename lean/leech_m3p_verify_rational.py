"""Verifier's rational checks of the boxes list: pairwise disjoint (full Euclidean distance and the Im-only test
of boxes_sepQ), Re > 12 + r, F6 bounds of disk #45, and a normalization check of Z at s = 30 (direct sum vs eta route)."""
import json
from fractions import Fraction as F
from flint import arb, acb, ctx
ctx.prec = 200
B = [tuple(int(x) for x in l.split()) for l in open('boxes.txt')]
assert len(B) == 51
cs = [(F(a, d), F(b, d), F(1, rd)) for a, b, d, rd in B]
minsep = None
for i in range(51):
    for j in range(i+1, 51):
        xi, yi, ri = cs[i]; xj, yj, rj = cs[j]
        assert ri + rj <= abs(yi - yj), (i, j)               # Im-only test (as boxes_sepQ)
        assert (ri + rj)**2 < (xi-xj)**2 + (yi-yj)**2
        g = abs(yi - yj) - ri - rj
        minsep = g if minsep is None or g < minsep else minsep
print('pairwise disjoint: OK; min gap on Im (|dIm| - r_i - r_j) =', float(minsep))
assert all(x - r > 12 for x, y, r in cs)
print('min (Re c - r - 12) =', float(min(x - r - 12 for x, y, r in cs)), 'at #', min(range(51), key=lambda k: cs[k][0]-cs[k][2]))
assert all(cs[k][1] < cs[k+1][1] for k in range(50)); print('sorted by height, Im range', float(cs[0][1]), float(cs[-1][1]))
x, y, r = cs[45]
print('#45: Re in', float(x - r), float(x + r), ' Im in', float(y - r), float(y + r))
assert F('12.6961') < x - r and x + r < F('12.6966') and F('875.0110') < y - r and y + r < F('875.0115')
assert x - r > F('12.6864')
print('F6 bounds: OK; Re lower', float(x - r), '> 12.6864; note 12.687 < 12.6961 also holds, 12.6966 is above the disk')
print('radii: min', float(min(r for _, _, r in cs)), 'max', float(max(r for _, _, r in cs)))
# normalization at s = 30
def sig(k, n): return sum(d**k for d in range(1, n+1) if n % d == 0)
s5 = [0] + [sig(5, n) for n in range(1, 301)]
direct = arb(0)
for n in range(1, 301):
    a3 = 260*(sig(11, n)-s5[n]) + 65520*sum(s5[j]*s5[n-j] for j in range(1, n))
    direct += arb(a3)/3 * arb(n)**(-30)
import importlib.util, sys
print('direct partial sum a(n) n^-30, n<=300 :', direct.str(25))
s = acb(30)
z = (arb(65520)/691)*(s.zeta()*(s-11).zeta())
from flint import fmpz_poly
NT=300; J=[0]*(NT+1); k=0
while k*(k+1)//2<=NT: J[k*(k+1)//2]=(-1)**k*(2*k+1); k+=1
P=fmpz_poly(J)
for _ in range(3): P=fmpz_poly(P*P).coeffs()[:NT+1]; P=fmpz_poly(P)
c=P.coeffs()+[0]*(NT+2)
LD=sum(arb(int(c[n-1]))*arb(n)**(-30) for n in range(1,NT+1))
print('eta route (65520/691)(zeta zeta(s-11) - L_Delta), s=30:', (z.real-(arb(65520)/691)*LD).str(25))
