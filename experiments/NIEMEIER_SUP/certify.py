"""Certification Arb de sigma*(A1^24), sigma*(A2^12) selon PREREG_NIEMEIER_SUP.md (gel producteur, sha256 dans le .sha256).
E(s) = zeta(s) zeta(s-11) L_lam(s) / (zeta(2s) zeta(2s-22)),  L_lam(s) = sum lam(n) tau(n) n^-s (Liouville).
sigma* = racine de E(s) = 2730/(2730-691h). Code écrit pour ce tour ; seule l'idée de tau_list vient de A3."""
import json, sys, time
from flint import arb, fmpz_poly, ctx
ctx.prec = 256
N = 300000
c = [0]*(N+1); m = 0
while m*(m+1)//2 <= N: c[m*(m+1)//2] = (-1)**m*(2*m+1); m += 1
P = fmpz_poly(c); P = P.mul_low(P, N+1); P = P.mul_low(P, N+1); P = P.mul_low(P, N+1)
co = [int(x) for x in P.coeffs()] + [0]*(N+2); TAU = [0] + co[:N]
assert TAU[2] == -24 and TAU[3] == 252 and TAU[5] == 4830 and TAU[23] == 18643272
lam = [1]*(N+1); spf = list(range(N+1))
for i in range(2, int(N**.5)+1):
    if spf[i] == i:
        for j in range(i*i, N+1, i):
            if spf[j] == j: spf[j] = i
for n in range(2, N+1): lam[n] = -lam[n//spf[n]]
assert lam[2] == -1 and lam[4] == 1 and lam[12] == -1 and lam[30] == -1
LOGN = [None, arb(0)] + [arb(n).log() for n in range(2, N+1)]
def Lsum(s, twist):
    tot = arb(0)
    for n in range(1, N+1):
        t = TAU[n]*(lam[n] if twist else 1)
        if t: tot += t*(-s*LOGN[n]).exp()
    sl = arb(s.lower()); tail = 2*arb(N)**(7-sl)/(sl-7)       # |tau(n)| <= 2 n^6
    return tot + arb(0, tail.upper())
def E(s):  return s.zeta()*(s-11).zeta()*Lsum(s, True)/((2*s).zeta()*(2*s-22).zeta())
def G(s): return Lsum(s, False)/(s.zeta()*(s-11).zeta())
# m_p(s) := -log g_p(p^-s) (définition de F8-A3, CERTIFICATE.md). -log g_p(z) = sum_k c_{p,k} z^k avec
# c_{p,k} = (1 + p^{11k} - alpha^k - beta^k)/k >= (p^{5,5k}-1)^2/k > 0 (Deligne), quel que soit le signe de tau(p).
# Donc sum_p m_p = -log G(s) exactement, et |Lambda_s(z)| <= sum_p m_p sur tout le tore (VR-32 D4, voir RESULT).
def Mtot(s): return -G(s).log()
def bisect(f, lo, hi, steps):
    """f > 0 en lo, f < 0 en hi, signes prouvés en Arb ; rend un encadrement de la racine."""
    lo, hi = arb(lo), arb(hi)
    assert (f(lo) > 0) and (f(hi) < 0), "bracket"
    for _ in range(steps):
        mid = arb(((lo+hi)/2).mid()); d = f(mid)
        if d > 0: lo = mid
        elif d < 0: hi = mid
        else: break
    return lo, hi
if __name__ == "__main__":
    out = {}
    # positive control on the code: -log G(12.8) must be 0.6357958272...
    out["control_M_12.8"] = str(Mtot(arb("12.8")))
    for name, h, lo, hi in (("A1^24", 2, "12.55", "12.59"), ("A2^12", 3, "12.10", "12.30")):
        T = arb(2730)/arb(2730-691*h); t0 = time.time()
        lo, hi = bisect(lambda s: E(s)-T, lo, hi, int(sys.argv[1]) if len(sys.argv) > 1 else 45)
        out[name] = {"h": h, "target": str(T), "s_minus(E>T)": lo.str(30), "s_plus(E<T)": hi.str(30),
                     "width": (hi-lo).str(5), "sum_m_p_at_s_minus": Mtot(lo).str(12), "two_pi": arb.pi().__mul__(2).str(8),
                     "seconds": round(time.time()-t0, 1)}
        print(name, out[name], flush=True)
    json.dump(out, open("RESULT_NIEMEIER_SUP.json", "w"), indent=1)
    print(out["control_M_12.8"])
