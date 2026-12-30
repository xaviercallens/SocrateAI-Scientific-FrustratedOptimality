# Estimation flottante AVANT gel (étage X). S(sigma) = sum_p log g_p(-p^-sigma) ; cible log(2730/(2730-691h)).
from mpmath import mp, mpf, log, findroot, zeta
from sympy import primerange
mp.dps = 30
N = 4000
# tau(n) by q-expansion of Delta
c = [0]*(N+1); c[0] = 1
for k in range(1, N+1):
    for _ in range(24):
        for n in range(N, k-1, -1): c[n] -= c[n-k]     # multiply by (1-q^k), descending
tau = lambda n: c[n-1]
assert tau(2) == -24 and tau(3) == 252 and tau(5) == 4830
P = list(primerange(2, N))
def S(s, sign=-1):
    tot = mpf(0)
    for p in P:
        x = sign*mpf(p)**(-s)
        tot += log((1-x)*(1-mpf(p)**11*x)/(1-tau(p)*x+mpf(p)**11*x*x))
    # tail p > N : log g_p(-x) ~ (1+p^11 - tau(p)) x ~ p^(11-s) ; sum over primes ~ integral t^(11-s)/log t
    from mpmath import quad, inf
    tail = quad(lambda t: t**(11-s)/log(t), [N, inf])
    return tot + tail, tail
def M(s):  # sum of m_p = -l_p(+x) = -log g_p(x), x>0
    tot = mpf(0)
    for p in P:
        x = mpf(p)**(-s); tot += -log((1-x)*(1-mpf(p)**11*x)/(1-tau(p)*x+mpf(p)**11*x*x))
    from mpmath import quad, inf
    return tot + quad(lambda t: t**(11-s)/log(t), [N, inf])
for h, br in ((2, None), (3, (mpf('12.03'), mpf('12.56')))):
    T = log(mpf(2730)/(2730-691*h))
    s0 = findroot(lambda s: S(s)[0]-T, mpf('12.5')) if br is None else findroot(lambda s: S(s)[0]-T, br, solver='bisect', tol=1e-12, maxsteps=60)
    print("h=%d cible log=%.6f  sigma0=%.6f  queue=%.2e  somme m_p(sigma0)=%.4f (2pi=6.2832)" % (h, T, s0, S(s0)[1], M(s0)))
print("controle Leech: m2+M a 12.8 =", M(mpf('12.8')), "(attendu 0.6358)")
