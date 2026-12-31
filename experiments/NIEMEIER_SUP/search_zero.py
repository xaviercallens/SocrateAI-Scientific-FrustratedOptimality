"""P4/P5 : chercher puis certifier un zéro de Z_N dans Re s > 12 près du bord. F(s) = zeta(s)zeta(s-11) - kappa L(Delta,s).
Recherche en flottant (étage X) ; certification par Newton d'intervalles en Arb (étage B)."""
import sys, json, numpy as np, mpmath as mp
from flint import acb, arb, acb_series, fmpz_poly, ctx
N = 300000
c = [0]*(N+1); m = 0
while m*(m+1)//2 <= N: c[m*(m+1)//2] = (-1)**m*(2*m+1); m += 1
P = fmpz_poly(c); P = P.mul_low(P, N+1); P = P.mul_low(P, N+1); P = P.mul_low(P, N+1)
TAU = [0] + ([int(x) for x in P.coeffs()] + [0]*(N+2))[:N]
ctx.prec = 200; ctx.cap = 2
LOGN = [None] + [arb(k).log() for k in range(1, N+1)]
def kappa(h): return arb(2730-691*h)/2730
def FdF(sb, kq):
    z1 = acb_series([sb, 1]).zeta(); z2 = acb_series([sb-11, 1]).zeta()
    L = acb(0); dL = acb(0)
    for k in range(1, N+1):
        if TAU[k]:
            e = (-sb*LOGN[k]).exp()*TAU[k]; L += e; dL -= e*LOGN[k]
    sl = arb(sb.real.lower()); tl = 2*arb(N)**(7-sl)/(sl-7); tdl = 2*arb(N)**(7.01-sl)/(sl-7.01)*37   # log n <= 37 n^0.01 (max de log n / n^0.01 = 100/e = 36,79)
    L += acb(arb(0, tl.upper()), arb(0, tl.upper())); dL += acb(arb(0, tdl.upper()), arb(0, tdl.upper()))
    f = z1[0]*z2[0] - kq*L; df = z1[1]*z2[0] + z1[0]*z2[1] - kq*dL
    return f, df
if __name__ == "__main__":
    h = int(sys.argv[1]); sref = float(sys.argv[2]); TMAX = float(sys.argv[3])
    kap = 1 - 691*h/2730
    kq = kappa(h)
    from sympy import primerange
    primes = list(primerange(2, int(sys.argv[4]) if len(sys.argv) > 4 else 48))
    # 1) candidates: 2^{-it} = -1 exactly, small offsets; score = Re Lambda truncated at sigma = sref
    a = np.arange(0, int(TMAX*np.log(2)/(2*np.pi)))
    best = []
    for off in np.linspace(-0.25, 0.25, 51):
        t = (2*a+1)*np.pi/np.log(2) + off
        sc = np.zeros_like(t)
        for p in primes:
            x = p**(-sref)*np.exp(-1j*t*np.log(p))
            sc += np.log((1-x)*(1-p**11*x)/(1-TAU[p]*x+p**11*x*x)).real
        i = np.argsort(sc)[-40:]; best += [(sc[j], t[j]) for j in i]
    best.sort(reverse=True)
    cands = []
    for sc, t in best:
        if all(abs(t-u) > 1 for _, u in cands): cands.append((sc, t))
        if len(cands) >= 12: break
    print("target log(1/kappa) = %.4f ; meilleurs scores tronqués :" % np.log(1/kap), [(round(s, 3), round(t, 2)) for s, t in cands[:6]], flush=True)
    # 2) float Newton on F
    n = np.arange(1, N+1, dtype=np.float64); ln = np.log(n); tau = np.array(TAU[1:N+1], dtype=np.float64)
    def F(s):
        e = np.exp(-s*ln); L = (tau*e).sum(); dL = -(tau*ln*e).sum()
        z1, z2 = complex(mp.zeta(s)), complex(mp.zeta(s-11))
        d1, d2 = complex(mp.zeta(s, derivative=1)), complex(mp.zeta(s-11, derivative=1))
        return z1*z2 - kap*L, d1*z2 + z1*d2 - kap*dL
    zeros = []
    for sc, t in cands:
        s = complex(sref, t); ok = False
        for _ in range(40):
            f, df = F(s); step = f/df
            if abs(step) > 0.2: step *= 0.2/abs(step)
            s -= step
            if abs(step) < 1e-11: ok = True; break
        if ok: print("  Newton ->", s, flush=True)
        if ok and s.real > 12 and all(abs(s-z) > 1e-6 for z in zeros): zeros.append(s); print("zéro flottant", s, flush=True)
    zeros.sort(key=lambda z: -z.real)
    # 3) Arb certification of the right-most one (interval Newton on a disk of radius r)
    res = {"h": h, "float_zeros": [[float(z.real), float(z.imag)] for z in zeros]}
    for z in zeros[:1]:
        for r in (1e-9, 1e-7):
            s0 = acb(arb(z.real), arb(z.imag)); B = acb(arb(z.real, r), arb(z.imag, r))
            f0, _ = FdF(s0, kq); _, dB = FdF(B, kq)
            Nw = s0 - f0/dB
            inside = bool((Nw.real - arb(z.real)).abs_upper() < r and (Nw.imag - arb(z.imag)).abs_upper() < r)
            res["cert"] = {"centre": [repr(float(z.real)), repr(float(z.imag))], "box_half_width": r, "newton_image_inside_box": inside,
                           "re_lower": str(arb(z.real) - r), "N(s0,B)": str(Nw)}
            print(res["cert"], flush=True)
            if inside: break
    json.dump(res, open("ZERO_h%d.json" % h, "w"), indent=1)
