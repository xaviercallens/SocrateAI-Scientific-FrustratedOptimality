"""P-C (sigma* of NaCl through the Hecke structure): coefficients.

b(n) = (-1)^n r3(n)            NaCl Dirichlet series Z(s) = sum b(n) n^-s
c    = coefficients of (1 - 4^-s) * prod_{p odd} (1 - p^-2s)(1 - p^(1-2s))
g    = b * c (Dirichlet convolution)   reduced series G(s) = sum g(n) n^-s

For every completely multiplicative unimodular twist chi (Bohr torus), chi(k^2) c(k^2) is the coefficient of the twisted
factor, so G_chi = Z_chi * (1 - chi(4) 4^-s) * prod_p (1 - chi(p)^2 p^-2s)(1 - p chi(p)^2 p^-2s): this is a definition, not
the claim. The claim (identity S of the preregistration) is the closed form of g, tested in pc_identity.py.
r3 by floating FFT rounded to integers (validated against exact FLINT counts up to 2.5e6 in VR-26); the rounding margin is checked.
"""
import numpy as np


def r3_table(N):
    r1 = np.zeros(N + 1)
    k = np.arange(0, int(N ** .5) + 2)
    k = k[k * k <= N]
    np.add.at(r1, k * k, np.where(k == 0, 1, 2))
    L = 1 << int(np.ceil(np.log2(3 * (N + 1))))
    raw = np.fft.irfft(np.fft.rfft(r1, L) ** 3, L)[:N + 1]
    r3 = np.rint(raw)
    assert np.max(np.abs(raw - r3)) < 0.05, "FFT rounding margin too small"
    return r3.astype(np.int64)


def spf_table(N):
    """smallest prime factor, spf[0] = spf[1] = 0"""
    spf = np.zeros(N + 1, dtype=np.int64)
    for p in range(2, int(N ** .5) + 1):
        if spf[p] == 0:
            blk = spf[p * p::p]
            blk[blk == 0] = p
    idx = np.nonzero(spf == 0)[0]
    spf[idx] = idx
    spf[0] = spf[1] = 0
    return spf


def factor(n, spf):
    f = {}
    while n > 1:
        p = int(spf[n]); f[p] = f.get(p, 0) + 1; n //= p
    return f


def c_square(k, spf):
    """c(k^2); c is supported on squares."""
    f = factor(k, spf)
    e2 = f.pop(2, 0)
    if e2 > 1:
        return 0
    v = -1 if e2 == 1 else 1
    for p, e in f.items():
        if e == 1: v *= -(1 + p)
        elif e == 2: v *= p
        else: return 0
    return v


def nacl_b(N):
    r3 = r3_table(N)
    n = np.arange(N + 1)
    b = np.where(n % 2 == 0, 1, -1) * r3
    b[0] = 0
    return b.astype(np.int64)


def reduced_g(b, spf):
    N = len(b) - 1
    g = np.zeros(N + 1, dtype=np.int64)
    k = 1
    while k * k <= N:
        ck = c_square(k, spf)
        if ck:
            m = N // (k * k)
            g[k * k::k * k][:m] += ck * b[1:m + 1]
        k += 1
    return g
