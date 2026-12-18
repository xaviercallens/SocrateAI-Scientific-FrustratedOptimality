import mpmath as mp, sys
mp.mp.dps = 30
TAU = (1 + mp.sqrt(5)) / 2
def fib(n):
    a, b = 0, 1
    for _ in range(n): a, b = b, a + b
    return a, b          # F_n, F_{n+1}
def terms(n):
    Fn, Fn1 = fib(n); P, Q = Fn1 - Fn, Fn   # alpha = F_{n-1}/F_n
    Lp = Q + P / TAU; out = []
    for k in range(1, Q + 1):
        fl, r = divmod(k * P, Q); fr = mp.mpf(r) / Q
        for j, w in ((0, 1 - fr), (1, fr)):
            if w > 0: out.append((w, (k + (fl + j) / TAU)))
    return Lp, out
def Zhalf(s, n):
    Lp, T = terms(n)
    return sum(w * mp.power(Lp, -s) * mp.zeta(s, d / Lp) for w, d in T)
if __name__ == "__main__":
    n = int(sys.argv[1]); s0 = mp.mpc(float(sys.argv[2]), float(sys.argv[3]))
    print("check vs direct at s=2:", Zhalf(mp.mpf(2), n))
    z = mp.findroot(lambda s: Zhalf(s, n), s0)
    print("zero:", mp.nstr(z, 20), "|Z|=", mp.nstr(abs(Zhalf(z, n)), 3))
