import numpy as np, sys
from scipy.special import exp1
K = 65520/691
tau = np.load('/home/claude/niemcert/tau.npy')  # float tau(n), n<3001 (exact enough for p<=1000 in float use)
def primes(n):
    s = np.ones(n+1, bool); s[:2] = False
    for i in range(2, int(n**.5)+1):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0]
PS = primes(3_000_000); PSMALL = PS[PS <= 1000]; PBIG = PS[PS > 1000]
NPHI, NTH = 2048, 1440
phi = np.linspace(0, 2*np.pi, NPHI, endpoint=False); th = np.linspace(0, 2*np.pi, NTH, endpoint=False)
U = np.exp(1j*th)
def curve(p, s):
    z = np.exp(1j*phi); tp = tau[p]
    num = 1 - tp*z*p**(-s) + z*z*p**(11-2*s)
    den = (1 - z*p**(-s))*(1 - z*p**(11-s))
    return np.log(num) - np.log(den)   # principal logs fine: each factor near 1 for p>=2, s>12? check below
def H(s):
    h = np.zeros(NTH)
    for p in PSMALL:
        c = curve(p, s)
        h += np.max(np.real(np.conj(U)[:, None]*c[None, :]), axis=1)
    x = PBIG.astype(float)**(-(s-11.0))
    S1, S2 = x.sum(), (x*x).sum()
    Pm = float(PS[-1]); eps = s-12.0
    tail = exp1(eps*np.log(Pm))          # sum_{p>Pm} p^{-1-eps} ~ int x^{-1-eps}/log x
    return h + S1 + tail + 0.5*S2*np.cos(th)
def gap(s, a, b):   # >0  => target outside convex hull at sigma s
    return np.max(a*np.cos(th) + b*np.sin(th) - H(s))
def sigma_conv(w, lo=12.0005, hi=14.0):
    a = np.log(abs(w)); b = 0.0 if w > 0 else np.pi
    if gap(hi, a, b) <= 0: return None
    for _ in range(40):
        mid = 0.5*(lo+hi)
        if gap(mid, a, b) > 0: hi = mid
        else: lo = mid
    return 0.5*(lo+hi)
if __name__ == "__main__":
    # sanity: p=2 curve near 1? convexity check p<=97
    for s in (12.05, 12.5):
        bad = []
        for p in PSMALL[PSMALL < 100]:
            c = curve(p, s); d1 = np.gradient(c); d2 = np.gradient(d1)
            k = np.imag(np.conj(d1)*d2)
            if (k.min() < 0) and (k.max() > 0): bad.append(int(p))
        print(f"sigma={s}: non-convex curves among p<100: {bad}")
    res = {}
    for h in [0, 2, 3, 4, 5, 6, 8, 12, 25, 46]:
        w = 1 - 24*h/K
        sc = sigma_conv(w); res[h] = sc
        print(f"h={h:2d} w={w:+.4f} sigma_conv={sc}", flush=True)
    # component criteria for comparison
    for h in [2, 3]:
        w = 1-24*h/K; a = np.log(w); lo, hi = 12.0005, 14.0
        for _ in range(40):
            mid = .5*(lo+hi); hpi = H(mid)[NTH//2]
            if a < -hpi: hi = mid
            else: lo = mid
        print(f"h={h}: min-modulus root sigma_m = {0.5*(lo+hi):.5f}")
    lo, hi = 12.0005, 13.0
    for _ in range(40):
        mid = .5*(lo+hi)
        if H(mid)[NTH//4] < np.pi: hi = mid
        else: lo = mid
    print(f"argument range A(sigma)=pi at sigma = {0.5*(lo+hi):.5f}")
