# Exploration after run 2 (float, not a certificate): D(sigma, phi) = pi sin phi - R(sigma, phi) on both sides of pi/2.
import numpy as np, sys
def primes(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0]
P = primes(3_000_000); INERT = P[(P % 5 == 2) | (P % 5 == 3)]
TH = np.linspace(0, 2*np.pi, 4096, endpoint=False)
def R(sig, phi, N=2000):
    rot = np.exp(-1j*phi); tot = 0.0
    for p in INERT[INERT <= N]:
        z = p**-sig*np.exp(1j*TH); tot += np.max((rot*(np.log(1-z)-np.log(1+z))).real)
    w = 5**-sig*np.exp(1j*TH); tot += np.max((rot*(np.log(1-w)-np.log(1+3*w))).real)
    big = INERT[INERT > N].astype(float); tot += 2*np.sum(big**-sig)   # tail over p in (N, 3e6], leading term
    tot += 2 * (3e6)**(1-sig)/((sig-1)*np.log(3e6)) * 0.5            # rough tail beyond 3e6 (half the primes inert)
    return tot
for sig in (1.1322, 1.1323, 1.1324, 1.1325):
    row = []
    for dphi in (-0.2, -0.1, -0.05, 0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3):
        phi = np.pi/2 + dphi; row.append((dphi, np.pi*np.sin(phi) - R(sig, phi)))
    best = max(row, key=lambda t: t[1])
    print(sig, " ".join("%+.2f:%+.5f" % t for t in row), " best", best)
