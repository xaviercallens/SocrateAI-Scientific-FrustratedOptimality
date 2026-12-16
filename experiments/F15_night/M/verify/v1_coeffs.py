# V1: compare the verifier's coefficients with the producer's mlib.py; known values; Hecke checks.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vlib import tau, sigma_k, niemeier, e8
import mlib

N = 200000
t = tau(N)
assert t[1:13] == [1, -24, 252, -1472, 4830, -6048, -16744, 84480, -113643, -115920, 534612, -370944]
# Hecke: tau(p) tau(n) = tau(pn) + p^11 tau(n/p) at a few (p, n)
for p, n in [(2, 99991), (3, 66666), (5, 39999), (7, 28000), (11, 18181)]:
    assert t[p] * t[n] == t[p * n] + (p ** 11 * t[n // p] if n % p == 0 else 0), (p, n)
tp = mlib.tau_table(N)
print('tau equal to producer up to', N, ':', t == tp)
s11 = sigma_k(N, 11)
print('sigma_11 equal to producer up to', N, ':', s11 == mlib.sigma_k_table(N, 11))
# Leech known values (Conway-Sloane): 196560, 16773120, 398034000, 4629381120
a = niemeier(0, N, s11, t)
print('Leech a(1..5):', a[1:6])
assert a[1:6] == [0, 196560, 16773120, 398034000, 4629381120]
for h in (2, 3, 4, 46):
    a = niemeier(h, N, s11, t)
    assert a[1] == 24 * h
    assert a == mlib.niemeier_coeffs(h, N, mlib.sigma_k_table(N, 11), tp)
print('Niemeier h = 2, 3, 4, 46: a(1) = 24h and equal to producer up to', N)
assert e8(N) == mlib.e8_coeffs(N)
print('E8 equal; E8 a(1..3) =', e8(3)[1:])
