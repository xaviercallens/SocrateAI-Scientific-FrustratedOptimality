"""F1 — zeros of the Leech-lattice Epstein zeta function.

Z(s) = sum_{x in Leech, x != 0} (|x|^2/2)^{-s} = sum_{n>=2} a(n) n^{-s},
a(n) = (65520/691) (sigma_11(n) - tau(n))  (theta_Leech = E12 - 65520/691 Delta).

Completed function (Hecke, weight 12, epsilon = +1):
Lambda(s) = (2 pi)^{-s} Gamma(s) Z(s)
          = sum_n a(n) [ Gamma(s, 2 pi n) (2 pi n)^{-s} + Gamma(12-s, 2 pi n) (2 pi n)^{s-12} ]
            - 1/s - 1/(12-s).
Valid for all s; converges like exp(-2 pi n).
"""
import sys
from mpmath import mp, mpf, mpc, gammainc, gamma, pi, findroot, fabs

mp.dps = 60
NMAX = 40

def tau_list(N):
    # Delta = q prod (1-q^n)^24
    c = [0]*(N+1); c[0] = 1
    for n in range(1, N+1):
        for _ in range(24):
            for k in range(N, n-1, -1):
                c[k] -= c[k-n]
    return [0] + c[:N]          # tau(n) = coeff of q^n in q*prod

def sigma(n, k): return sum(d**k for d in range(1, n+1) if n % d == 0)

TAU = tau_list(NMAX)
A = [0]*(NMAX+1)
for n in range(1, NMAX+1):
    num = 65520*(sigma(n, 11) - TAU[n])
    assert num % 691 == 0
    A[n] = num // 691
assert A[1] == 0 and A[2] == 196560 and A[3] == 16773120

def Lam(s):
    tot = -1/s - 1/(12-s)
    for n in range(2, NMAX+1):
        x = 2*pi*n
        tot += A[n]*(gammainc(s, x)*x**(-s) + gammainc(12-s, x)*x**(s-12))
    return tot

def Z(s):  # Epstein zeta itself
    return Lam(s)*(2*pi)**s/gamma(s)

def Zdirect(s, N=NMAX):
    return sum(A[n]*mpf(n)**(-s) for n in range(2, N+1))

if __name__ == "__main__":
    # sanity: functional equation and agreement with Dirichlet series at Re s = 20
    s0 = mpc(20, 3)
    print("check Z(20+3i): completed vs direct rel.err =",
          fabs(Z(s0)-Zdirect(s0))/fabs(Zdirect(s0)))
    s1 = mpc(7.3, 11.1)
    print("check Lambda(s) = Lambda(12-s): rel.err =", fabs(Lam(s1)-Lam(12-s1))/fabs(Lam(s1)))
    sys.stdout.flush()
