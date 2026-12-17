"""Contrôle des nombres de leech_a_la_main_fr.tex (arithmétique exacte, sans dépendance)."""
from fractions import Fraction as F
from math import comb, log, pi
import cmath

N = 12
P = [1] + [0] * N                      # q * prod (1-q^k)^24, coefficients jusqu'à q^N
for k in range(1, N + 1):
    for _ in range(24):
        P = [P[i] - (P[i - k] if i >= k else 0) for i in range(N + 1)]
tau = [0] + P[:N]                      # tau(n) = coefficient de q^(n-1) du produit
s11 = lambda n: sum(d ** 11 for d in range(1, n + 1) if n % d == 0)
a = {}
for n in range(1, N + 1):
    assert (s11(n) - tau[n]) % 691 == 0
    a[n] = 65520 * (s11(n) - tau[n]) // 691
assert tau[1:5] == [1, -24, 252, -1472]
assert (a[1], a[2], a[3], a[4]) == (0, 196560, 16773120, 398034000)
assert comb(24, 5) // comb(8, 5) == 759 and comb(24, 5) % comb(8, 5) == 0
assert 4 * comb(24, 2) + 759 * 2 ** 7 + 24 * 2 ** 12 == 196560
assert -comb(24, 3) + 24 * 24 - 24 == -1472
assert 65520 / 691 * 2 * (1 + 2 ** -11 + 2 ** -10 / 10) <= 190
terms = [F(a[n]) * F(2, n) ** 14 for n in range(3, 11)]
fin = sum(terms); tail = F(190 * 2 ** 14, 200)
print("termes n=3..10:", [round(float(x)) for x in terms])
print("somme", float(fin), "queue", float(tail), "reste", float(196560 - fin - tail))
assert 196560 - fin - tail > 68000
sig = log(256 / 3) / log(1.5); t0 = pi / log(1.5)
f = lambda s: 196560 * 2 ** -s + 16773120 * 3 ** -s
print("jouet: Re", sig, "Im", t0, 3 * t0, 5 * t0, "|f(10.97+7.75i)|", abs(f(10.97 + 7.75j)), "terme", abs(196560 * 2 ** -(10.97 + 7.75j)))
c = 0.01 + 1j
assert abs(c * c + 1) + 2 * 0.02 ** 2 / 2 < abs(2 * c) * 0.02
T = 2 * pi * 12 / log(2); fr = 12 * log(3) / log(2)
print("T", T, "T ln3/2pi", fr, "angle deg", (fr % 1) * 360)
for n in range(5, 11): print(n, tau[n], a[n])
print("OK")
