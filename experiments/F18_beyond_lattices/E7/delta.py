# Exploration (float): Delta(sigma, phi) = D(phi) - D(pi/2) using only p <= 2000 and the 5-part (the tail's
# leading term 2 sum p^-sigma does not depend on phi; its next term is O(p^-3 sigma)).
import numpy as np
def primes(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0]
P = primes(2000); INERT = P[(P % 5 == 2) | (P % 5 == 3)]
TH = np.linspace(0, 2*np.pi, 20000, endpoint=False)
def Rp(sig, phi):
    rot = np.exp(-1j*phi); tot = 0.0
    for p in INERT:
        z = p**-sig*np.exp(1j*TH); tot += np.max((rot*(np.log(1-z)-np.log(1+z))).real) - 2*p**-sig*1.0
    w = 5**-sig*np.exp(1j*TH); tot += np.max((rot*(np.log(1-w)-np.log(1+3*w))).real)
    return tot
for sig in (1.1321, 1.1322, 1.1323):
    base = np.pi - Rp(sig, np.pi/2)
    best = max(((d, np.pi*np.sin(np.pi/2+d) - Rp(sig, np.pi/2+d) - base) for d in np.arange(0, 0.081, 0.005)), key=lambda t: t[1])
    print(sig, "best dphi = %.3f  gain = %.6f" % best)
