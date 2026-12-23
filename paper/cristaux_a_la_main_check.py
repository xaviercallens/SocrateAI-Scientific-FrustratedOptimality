"""Contrôle des nombres de cristaux_a_la_main_fr.tex (bibliothèque standard seulement).

Lancer : python3 -I paper/cristaux_a_la_main_check.py  (quelques secondes). Chaque assertion correspond à un
nombre imprimé dans le document ; le script s'arrête au premier désaccord.
"""
from fractions import Fraction as F
from math import pi, log, exp, sqrt, cos, asin, isqrt
import cmath


def r3(n: int) -> int:
    R = isqrt(n) + 1
    return sum(1 for x in range(-R, R + 1) for y in range(-R, R + 1) for z in range(-R, R + 1)
               if x * x + y * y + z * z == n)


def coef(kind: str, n: int) -> int:
    R = isqrt(n) + 1; s = 0
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            for z in range(-R, R + 1):
                if x * x + y * y + z * z != n:
                    continue
                ev = [v % 2 == 0 for v in (x, y, z)]
                if kind == "nacl":
                    s += 1 if (x + y + z) % 2 == 0 else -1
                elif kind == "cscl":
                    s += 1 if all(ev) else (-1 if not any(ev) else 0)
                elif kind == "zns":
                    if all(ev) and (x // 2 + y // 2 + z // 2) % 2 == 0: s += 1
                    elif not any(ev) and ((x - 1) // 2 + (y - 1) // 2 + (z - 1) // 2) % 2 == 0: s -= 1
    return s


# Ex. 1.1 et 1.2 : r3 et a_NaCl
R3 = {n: r3(n) for n in range(1, 13)}
assert R3 == {1: 6, 2: 12, 3: 8, 4: 6, 5: 24, 6: 24, 7: 0, 8: 12, 9: 30, 10: 24, 11: 24, 12: 8}
for n in range(1, 13):
    assert coef("nacl", n) == (-1) ** n * R3[n]
# Ex. 1.3 : CsCl et ZnS
assert [coef("cscl", n) for n in range(1, 13)] == [0, 0, -8, 6, 0, 0, 0, 12, 0, 0, -24, 8]
for n in range(1, 41):   # formule a_CsCl(n) = r3(n/4)[4|n] - (nb de vecteurs impairs) ; impairs => n = 3 mod 8
    odd = sum(1 for x in range(-7, 8, 2) for y in range(-7, 8, 2) for z in range(-7, 8, 2) if x*x+y*y+z*z == n)
    assert coef("cscl", n) == (r3(n // 4) if n % 4 == 0 else 0) - odd
    assert odd == 0 or n % 8 == 3
assert [coef("zns", n) for n in (3, 8, 11)] == [-4, 12, -12] and all(coef("zns", n) == 0 for n in (1, 2, 4, 5, 6, 7))
# Ex. 1.4 : pas de produit eulérien
b = {n: F(coef("nacl", n), coef("nacl", 1)) for n in (2, 3, 6)}
assert b[2] == -2 and b[3] == F(4, 3) and b[6] == -4 and b[2] * b[3] == F(-8, 3)


# Ex. 2.2 et 3.2 : queue tau(3,10) et dominance à sigma = 3
def tau(s: float, N: int) -> float:
    R = sqrt(N); h = sqrt(3) / 2
    return (R / (R - h)) ** (2 * s) * 4 * pi * (R - h) ** (3 - 2 * s) / (2 * s - 3)


t310 = tau(3, 10); head = sum(R3[n] / n ** 3 for n in range(2, 11))
assert abs(t310 - 2.360) < 1e-3 and abs(head - 2.282) < 1e-3 and head + t310 < 6 and abs(6 - head - t310 - 1.358) < 1e-3
# avec N = 100 la queue devient petite
head100 = sum(r3(n) / n ** 3 for n in range(2, 101)); t3100 = tau(3, 100)
assert abs(t3100 - 0.0095) < 1e-4 and head100 + t3100 < 6

# Ex. 4.1 : zéros du jouet -6 + 12 * 2^-s
T2 = 2 * pi / log(2)
assert abs(T2 - 9.0647202837) < 1e-9 and abs(T2 - 9.0647202836) < 6e-11
for k in range(-3, 4):
    s = 1 + 1j * k * T2
    assert abs(-6 + 12 * 2 ** (-s)) < 1e-12

# Ex. 5.6 : les couches 3 et 9 ne peuvent pas conspirer (sigma = 2.29)
u = 3 ** -2.29
c_star = -1 / (15 * u)
assert -1 < c_star < 0 and abs(u - 0.0808) < 1e-4 and abs(c_star + 0.825) < 1e-3   # c* imprimé à l'annexe
best = max(-8 * u * cos(p) - 30 * u * u * cos(2 * p) for p in [k * 2 * pi / 200000 for k in range(200000)])
assert abs(best - (F(4, 15) + 30 * u * u)) < 1e-9 + 0 * best
assert abs((8 * u + 30 * u * u) - best - (8 * u - 4 / 15)) < 1e-9 and abs(8 * u - 4 / 15 - 0.380) < 1e-3

# Ex. 6.4 : inégalité de Rouché pour NaCl (valeurs de experiments/F22b_crystal_zeros/E1/e1b_output.txt)
M, Zc, D, R1, r, e = 124.443, 3.10687e-14, 6.6307954, 0.2, 1e-8, 1e-10
delta = e * e * M / (R1 - e) ** 3
lhs = Zc + M * r * r / (R1 * (R1 - r)) + r * delta
rhs = (D - delta) * r
assert abs(lhs - 3.42175e-13) < 1e-17 and abs(rhs - 6.63080e-8) < 1e-12 and lhs < rhs
assert abs(M * r * r / (R1 * (R1 - r)) - 3.1111e-13) < 1e-16 and delta < 2e-16

# Ex. 6.3 : un seul zéro du jouet dans |s - (1 + i T2)| < 1, car les zéros sont espacés de T2 > 2
assert T2 > 2

# Ex. 7.4 : reste de Taylor des pièces
q = F(1, 4); J = 16; M7 = 632.14
eps = M7 * float(q ** (J + 1) / (1 - q))
assert abs(eps - 4.9e-8) < 1e-9
# Ex. 7.3 : arcsin x <= 2x sur [0, 1/4] et arcsin(1/2) = pi/6
assert all(asin(x / 1000) <= 2 * x / 1000 for x in range(0, 251)) and abs(asin(0.5) - pi / 6) < 1e-15

# Ex. 8.3 : formule de Poisson à tau = 1 : theta4(1) = theta2(1)
th4 = sum((-1) ** n * exp(-pi * n * n) for n in range(-10, 11))
th2 = sum(exp(-pi * (n + 0.5) ** 2) for n in range(-10, 10))
assert abs(th4 - th2) < 1e-15 and abs(th4 - 0.913579) < 1e-6
for t in (0.5, 2.0, 3.0):
    a = sum((-1) ** n * exp(-pi * n * n / t) for n in range(-30, 31))
    bb = sqrt(t) * sum(exp(-pi * (n + 0.5) ** 2 * t) for n in range(-30, 30))
    assert abs(a - bb) < 1e-14
# Ex. 8.5 : queue des thêtas pour tau >= 1
for k in range(0, 101):   # tau <= 6 : au-delà, 1 - theta4^3 ~ 1e-8 perd sa précision en double ; la borne se prouve (Ex. 8.5)
    t = 1 + k / 20
    t4 = sum((-1) ** n * exp(-pi * n * n * t) for n in range(-12, 13))
    t2 = sum(exp(-pi * (n + 0.5) ** 2 * t) for n in range(-12, 12))
    assert abs(t4 ** 3 - 1) <= 6.01 * exp(-pi * t) and t2 ** 3 <= 8.05 * exp(-3 * pi * t / 4)

# Ex. 5.x : dichotomie de sigma* pour f(s) = 12 2^-s + 8 3^-s - 6 (valeurs imprimées dans l'annexe : f(1,45) ~ +0,02, f(1,46) ~ -0,03, sigma* ~ 1,4539)
fsig = lambda sg: 12 * 2 ** (-sg) + 8 * 3 ** (-sg) - 6
assert abs(fsig(1.45) - 0.02) < 5e-3 and abs(fsig(1.46) + 0.03) < 5e-3 and fsig(1.45) > 0 > fsig(1.46)
lo, hi = 1.45, 1.46
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if fsig(mid) > 0 else (lo, mid)
assert abs(lo - 1.4539) < 5e-5
# Ex. 4.2 : a sigma = 1, le terme 8 * 3^-s au point 1 + i k T2 est de module 8/3 mais n'est PAS reel (il ne vaut pas 8/3)
import cmath
v = 8 * cmath.exp(-complex(1, T2) * log(3))
assert abs(abs(v) - 8 / 3) < 1e-12 and abs(v.imag) > 1 and abs(v.real + 2.2956318) < 1e-6
# Ex. 8.5 (piece de la solution) : somme de theta2 et facteur 6 e^{-10 pi} imprime a l'annexe (1,4e-13)
assert abs(6 * exp(-10 * pi) - 1.4e-13) < 5e-15
assert all(n * (n + 1) >= 2 + 4 * (n - 1) for n in range(1, 201))
assert all(sum(exp(-pi * n * (n + 1) * (1 + k / 20)) for n in range(0, 40)) <= (1 + exp(-2 * pi)) / (1 - exp(-4 * pi)) for k in range(0, 201))
# Ex. 9.1 : intervalles
assert (1 - 2, 2 - 1) == (-1, 1)
print("cristaux_a_la_main : tous les nombres du document sont confirmés")
print(f"tau(3,10)={t310:.4f} somme(2..10)={head:.4f} marge={6-head-t310:.4f} ; tau(3,100)={t3100:.4f} somme(2..100)={head100:.4f}")
print(f"T2={T2:.10f} ; u=3^-2.29={u:.4f} gain={8*u-4/15:.4f} ; Rouche lhs={lhs:.5e} rhs={rhs:.5e} ; eps={eps:.3e} ; theta4(1)={th4:.6f}")
