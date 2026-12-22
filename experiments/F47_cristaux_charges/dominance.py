"""F47 dominance thresholds (tier X+: exact integer coefficients up to N, float sums, rigorous-form tail).
margin(s) = |a(n1)| n1^-s - sum_{n1<n<=N} |a(n)| n^-s - qmax * tail_Z3(s, N), tail_Z3 = F32 formula (h = sqrt(3)/2).
Threshold = smallest sigma on a 1e-4 grid with margin > 0 (bisection)."""
import numpy as np, math
N = 20000; R = int(math.isqrt(N)) + 1
g = np.arange(-R, R + 1); X, Y, Z = np.meshgrid(g, g, g, indexing="ij"); n = (X * X + Y * Y + Z * Z).ravel()
def cup(X, Y, Z):
    m = np.stack([X % 4, Y % 4, Z % 4], -1).reshape(-1, 3); q = np.zeros(len(m), int)
    for t, v in (((0, 0, 0), 2), ((2, 2, 2), 2), ((1, 1, 1), -1), ((3, 3, 1), -1), ((3, 1, 3), -1), ((1, 3, 3), -1)):
        q[(m == t).all(1)] = v
    return q, 2
def per(o):
    def f(X, Y, Z):
        s = ((X + o[0]) % 2 + (Y + o[1]) % 2 + (Z + o[2]) % 2).ravel(); q = np.zeros(len(s), int)
        q[s == 0] = 2; q[s == 3] = 4; q[s == 2] = -2; return q, 4
    return f
def tail(s): r = math.sqrt(N); h = math.sqrt(3) / 2; return (r / (r - h)) ** (2 * s) * 4 * math.pi * (r - h) ** (3 - 2 * s) / (2 * s - 3)
for name, f in (("cuprite_O", cup), ("perov_A", per((0, 0, 0))), ("perov_B", per((1, 1, 1))), ("perov_O", per((1, 1, 0)))):
    q, qmax = f(X, Y, Z); m = (n > 0) & (n <= N)
    a = np.bincount(n[m], weights=q[m], minlength=N + 1).astype(np.int64)
    idx = np.nonzero(a)[0]; n1 = idx[0]; a1 = abs(a[n1]); rest = idx[1:]; ar = np.abs(a[rest]).astype(float); lr = np.log(rest)
    marg = lambda s: a1 * n1 ** -s - float(np.sum(ar * np.exp(-s * lr))) - qmax * tail(s)
    lo, hi = 1.6, 5.0
    while hi - lo > 1e-5:
        mid = (lo + hi) / 2; lo, hi = (lo, mid) if marg(mid) > 0 else (mid, hi)
    print("%-10s n1=%d |a1|=%d  dominance threshold %.4f  (margin at +0.001: %.2e)" % (name, n1, a1, hi, marg(hi + 1e-3)))
