"""F47: theta forms of the cuprite and perovskite charge sums, against brute enumeration (tier X, mpmath).
Theta(tau) = sum_x q(x) exp(-pi tau |x|^2), origin included. With th(k, a) = theta_k(0, exp(-pi a)):
  cuprite (coords x4, O +2 on 4Z^3 and 4Z^3+(2,2,2), Cu -1 on the four 4Z^3 + (+-1,+-1,+-1) with an even number of minus signs):
      2[th3(16t)^3 + th2(16t)^3] - th2(4t)^3 / 2
      (each Cu coordinate class {x = 1 mod 4} and {x = 3 mod 4} sums to th2(4t)/2, and the four classes give 4/8 = 1/2)
  perovskite (coords x2), e = th3(4t) (even coordinate), o = th2(4t) (odd):
      origin A: 2 e^3 + 4 o^3 - 6 e^2 o ... wait, A +2 all-even, B +4 all-odd, O -2 exactly two odd
      origin A: 2 e^3 + 4 o^3 - 6 e o^2
      origin B: 4 e^3 + 2 o^3 - 6 e^2 o
      origin O: -2 e (e - o)^2
Run: <venv-arb>/python3 -I theta_check.py. Exit 1 on failure."""
import sys, math
import mpmath as mp
mp.mp.dps = 30
N = 1200; R = int(math.isqrt(N)) + 1
def cup(x, y, z):
    m = (x % 4, y % 4, z % 4)
    if m in ((0, 0, 0), (2, 2, 2)): return 2
    if m in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3)): return -1
    return 0
def per(o):
    return lambda x, y, z: {0: 2, 3: 4, 2: -2}.get(((x + o[0]) % 2) + ((y + o[1]) % 2) + ((z + o[2]) % 2), 0)
th = lambda k, a, t: mp.jtheta(k, 0, mp.exp(-mp.pi * a * t))
def forms(t):
    e, o = th(3, 4, t), th(2, 4, t)
    return {"cuprite": 2 * (th(3, 16, t) ** 3 + th(2, 16, t) ** 3) - th(2, 4, t) ** 3 / 2,
            "perovA": 2 * e ** 3 + 4 * o ** 3 - 6 * e * o ** 2,
            "perovB": 4 * e ** 3 + 2 * o ** 3 - 6 * e ** 2 * o,
            "perovO": -2 * e * (e - o) ** 2}
qs = {"cuprite": cup, "perovA": per((0, 0, 0)), "perovB": per((1, 1, 1)), "perovO": per((1, 1, 0))}
a = {k: [0] * (N + 1) for k in qs}
for x in range(-R, R + 1):
    for y in range(-R, R + 1):
        for z in range(-R, R + 1):
            n = x * x + y * y + z * z
            if n > N: continue
            for k, q in qs.items(): a[k][n] += q(x, y, z)
ok = True
for t in (mp.mpf("0.35"), mp.mpf("0.6")):
    F = forms(t)
    for k in qs:
        s = sum(a[k][n] * mp.exp(-mp.pi * t * n) for n in range(0, N + 1))
        d = abs(s - F[k]); good = d < mp.mpf("1e-20"); ok &= bool(good)
        print("%-8s tau=%s enumeration %s  theta form %s  diff %s %s" % (k, mp.nstr(t, 3), mp.nstr(s, 16), mp.nstr(F[k], 16), mp.nstr(d, 3), "PASS" if good else "FAIL"))
print("theta forms", "ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
