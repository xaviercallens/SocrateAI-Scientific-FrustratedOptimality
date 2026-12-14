# Duursma zeta polynomial (definition: Chinen arXiv:1709.03389 Def. 1.1), exact rationals (python-flint),
# roots enclosed by Arb balls (fmpz_poly.complex_roots). q = 2.
from flint import fmpq, fmpq_poly, fmpz_poly, fmpz, arb, acb, ctx
from math import comb
import sys
ctx.prec = 200
q = 2
def zeta_poly(A, n):
    d = min(i for i in range(1, n+1) if A[i] != 0)
    N = n - d
    f = [fmpq(q**(j+1)-1, q-1) for j in range(N+1)]
    p = []
    for i in range(d, n+1):
        k = i - d
        g = [sum((f[j]*((-1)**(m-j))*comb(i, m-j) for j in range(m+1)), fmpq(0)) for m in range(k+1)]
        rhs = fmpq(A[i], (q-1)*comb(n, i))
        s = sum((p[j]*g[k-j] for j in range(k)), fmpq(0))
        p.append((rhs - s)/g[0])
    while p and p[-1] == 0: p.pop()
    return d, p
W8 = fmpq_poly([1,0,0,0,14,0,0,0,1])            # x=1, variable y
phi = fmpq_poly([0,0,0,0,1]) * fmpq_poly([1,0,0,0,-1])**4
def extremal(n):
    m = n//24
    basis = [W8**(n//8-3*r) * phi**r for r in range(m+1)]
    W = basis[0]
    for r in range(1, m+1):
        c = W[4*r]; W = W - c*basis[r]
    return W
def coeffs(W, n): return [int(fmpq(W[i]).p) if fmpq(W[i]).q == 1 else None for i in range(n+1)]
def report(name, W, n):
    A = coeffs(W, n); assert None not in A and A[0] == 1 and sum(A) == 2**(n//2), (name, 'not a self-dual-size enumerator')
    d, p = zeta_poly(A, n)
    deg = len(p)-1; g = n//2 + 1 - d
    P1 = sum(p, fmpq(0))
    den = 1
    for c in p:
        den = den*int(c.q)//__import__('math').gcd(den, int(c.q))
    ip = fmpz_poly([int((c*den).p) for c in p])
    roots = ip.complex_roots()
    worst_lo = None; on = True; off = False
    devs = []
    for r, mult in roots:
        t = abs(r)*arb(q).sqrt() - 1          # arb ball for |rho| sqrt(q) - 1
        devs.append(t)
        if not t.contains(0): on = False
        if not t.contains(0): off = True
    mx = max(float(abs(t.mid())) + float(t.rad()) for t in devs) if devs else 0.0
    # certified statement: all roots within mx of the circle; 'off' = some root certified off the circle
    print(f"{name:14s} n={n:3d} d={d:2d} g={g:2d} degP={deg:2d} P(1)={P1} A_d={A[d]} max||rho|sqrt2-1|<= {mx:.3e} certified_off_circle={off}")
    if deg <= 6: print("     P =", [str(c) for c in p])
    sys.stdout.flush()
report('e8', W8, 8); report('e8^2', W8**2, 16); report('e8^3', W8**3, 24)
report('e8*g24', W8*extremal(24), 32)
for n in (24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104, 112, 120, 136, 144, 168, 192):
    report('extremal II', extremal(n), n)
