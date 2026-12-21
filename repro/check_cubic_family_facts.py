"""Replay of the starting facts of the 'cubic family' instructions (21 Dec 2026, section 1). Tier X (float / exact integers).
Exact integer identities on coefficients up to N, plus mpmath values. Run: <venv-arb>/python3 -I repro/check_cubic_family_facts.py
Exits 1 on any failure."""
import sys, math
import mpmath as mp
mp.mp.dps = 25
N = 1200; R = int(math.isqrt(N)) + 1
ok = True
def chk(name, cond, extra=""):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name + (" " + extra if extra else ""))

# coefficient tables by brute enumeration in Z^3 (doubled coordinates where needed)
r3 = [0]*(N+1); rD3 = [0]*(N+1); nacl = [0]*(N+1); bcc = [0]*(N+1); cscl = [0]*(N+1); dia = [0]*(N+1); zns = [0]*(N+1)
ev = lambda v: v % 2 == 0
for x in range(-R, R+1):
    for y in range(-R, R+1):
        for z in range(-R, R+1):
            n = x*x+y*y+z*z
            if n == 0 or n > N: continue
            r3[n] += 1
            if (x+y+z) % 2 == 0: rD3[n] += 1
            nacl[n] += 1 if (x+y+z) % 2 == 0 else -1
            alle, allo = ev(x) and ev(y) and ev(z), not ev(x) and not ev(y) and not ev(z)
            if alle or allo: bcc[n] += 1
            cscl[n] += 1 if alle else (-1 if allo else 0)
            pF = alle and ((x//2+y//2+z//2) % 2 == 0)
            mF = allo and (((x-1)//2+(y-1)//2+(z-1)//2) % 2 == 0)
            if pF or mF: dia[n] += 1
            zns[n] += 1 if pF else (-1 if mF else 0)
q4 = lambda t, n: t[n//4] if n % 4 == 0 else 0
chk("NaCl: a(n) = 2 r_D3(n) - r3(n), n<=%d" % N, all(nacl[n] == 2*rD3[n]-r3[n] for n in range(1, N+1)))
chk("NaCl: a(n) = (-1)^n r3(n)", all(nacl[n] == (-1)**n*r3[n] for n in range(1, N+1)))
chk("CsCl: a(n) = 2 r3(n/4) - r_bcc(n)  [Z = 2*4^-s zeta_Z3 - zeta_bcc]", all(cscl[n] == 2*q4(r3, n)-bcc[n] for n in range(1, N+1)))
chk("ZnS: a(n) = 2 r_D3(n/4) - r_diamond(n)  [Z = 2*4^-s zeta_D3 - zeta_diamond]", all(zns[n] == 2*q4(rD3, n)-dia[n] for n in range(1, N+1)))
# theta form of ZnS: Theta = (th3^3+th4^3)/2 (4tau) - th2(4tau)^3/2
tau = mp.mpf("0.37"); qq = lambda a: mp.exp(-mp.pi*a*tau)
th = lambda k, a: mp.jtheta(k, 0, qq(a))
lhs = 1 + sum(zns[n]*mp.exp(-mp.pi*tau*n) for n in range(1, N+1))
rhs = (th(3, 4)**3 + th(4, 4)**3)/2 - th(2, 4)**3/2
chk("ZnS theta: Theta = (th3^3+th4^3)(4tau)/2 - th2(4tau)^3/2", abs(lhs-rhs) < 1e-15, mp.nstr(lhs-rhs, 3))
lhs = 1 + sum(cscl[n]*mp.exp(-mp.pi*tau*n) for n in range(1, N+1))
chk("CsCl theta: Theta = th3(4tau)^3 - th2(4tau)^3", abs(lhs-(th(3, 4)**3-th(2, 4)**3)) < 1e-15)
# value at s=3, cube |x_i|<=40 (finite symmetric sets: the identity is termwise)
s = 3; Z = lambda t: sum(mp.mpf(t[n])/mp.mpf(n)**s for n in range(1, N+1))
print("  Z_NaCl(3) truncated n<=%d: %s ; 2 zeta_D3 - zeta_Z3: %s" % (N, mp.nstr(Z(nacl), 18), mp.nstr(2*Z(rD3)-Z(r3), 18)))

# 2D checkerboard: (-1)^n r2(n) = 2 r2(n/2) - r2(n), i.e. r2(2n) = r2(n); and closed form
M2 = 4000; r2 = [0]*(M2+1); R2 = int(math.isqrt(M2))+1
for x in range(-R2, R2+1):
    for y in range(-R2, R2+1):
        n = x*x+y*y
        if 0 < n <= M2: r2[n] += 1
chk("2D: r2(2n) = r2(n), n<=%d" % (M2//2), all(r2[2*n] == r2[n] for n in range(1, M2//2+1)))
beta = lambda s: mp.dirichlet(s, [0, 1, 0, -1])
closed = lambda s: (2**(1-s)-1)*4*mp.zeta(s)*beta(s)
d3 = sum((-1)**n*r2[n]*mp.mpf(n)**-3 for n in range(1, M2+1)) + 0
chk("2D at s=3: truncated n<=%d vs closed form" % M2, abs(d3-closed(3)) < 1e-9, "%s vs %s" % (mp.nstr(d3, 14), mp.nstr(closed(3), 14)))
T2 = 2*mp.pi/mp.log(2)
for k in (1, 2, 5):
    v = closed(1+1j*k*T2); dv = mp.diff(closed, 1+1j*k*T2)
    chk("2D zero at s=1+i*%d*T2 (|Z|, |Z'|)" % k, abs(v) < 1e-20 and abs(dv) > 1e-3, "%s %s" % (mp.nstr(abs(v), 3), mp.nstr(abs(dv), 5)))

# E8: a(2m) = 240 sigma_3(m) via theta (th2^8+th3^8+th4^8)/2, integer q-series
L = 400
def series(kind):
    c = [0]*(L+1)
    for k in range(-30, 31):
        if kind == 3: e, w = k*k, 1
        elif kind == 4: e, w = k*k, (-1)**k
        else: e, w = None, 1
        if kind == 2:  # sum over half-integers: q^{(k+1/2)^2} = q^{(4k^2+4k+1)/4}; use exponent unit 1/4
            continue
        if e <= L: c[e] += w
    return c
def mul(a, b, Lm):
    c = [0]*(Lm+1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b[:Lm+1-i]):
                if y: c[i+j] += x*y
    return c
# work in exponent unit 1/4 so th2 is integral: th_k(q) with q -> exponents in quarters
Lq = 4*L
def th_q(kind):
    c = [0]*(Lq+1)
    for k in range(-60, 61):
        if kind == 2: e, w = (2*k+1)**2, 1
        else: e, w = 4*k*k, (1 if kind == 3 else (-1)**k)
        if e <= Lq: c[e] += w
    return c
def pw(a, n):
    r = [1]+[0]*Lq
    for _ in range(n): r = mul(r, a, Lq)
    return r
t2, t3, t4 = pw(th_q(2), 8), pw(th_q(3), 8), pw(th_q(4), 8)
E8 = [(t2[i]+t3[i]+t4[i])//2 for i in range(Lq+1)]  # exponent i/4 of e^{-pi tau}; |x|^2 = i/4
sig3 = lambda m: sum(d**3 for d in range(1, m+1) if m % d == 0)
good = all(E8[4*n] == (240*sig3(n//2) if n % 2 == 0 else 0) for n in range(1, L+1)) and all(E8[i] == 0 for i in range(1, Lq+1) if i % 4)
chk("E8: Theta coefficients a(n) = 240 sigma3(n/2) (n even), 0 otherwise, n<=%d => Z_E8 = 240 2^-s zeta(s) zeta(s-3)" % L, good)

# beat periods of the two first shells
for name, n1, n2, a1, a2 in (("NaCl", 1, 2, -6, 12), ("CsCl", 3, 4, -8, 6), ("ZnS", 3, 8, -4, 12)):
    print("  %s: shells %d,%d coefs %d,%d -> T = 2pi/ln(%d/%d) = %s ; opposite signs => zeros of 2-term sum at t = 0 mod T" % (name, n1, n2, a1, a2, n2, n1, mp.nstr(2*mp.pi/mp.log(mp.mpf(n2)/n1), 12)))
chk("first coefficients", (nacl[1], nacl[2], cscl[3], cscl[4], zns[3], zns[8]) == (-6, 12, -8, 6, -4, 12) and all(cscl[n] == 0 for n in (1, 2)) and all(zns[n] == 0 for n in (1, 2, 4, 5, 6, 7)))
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
