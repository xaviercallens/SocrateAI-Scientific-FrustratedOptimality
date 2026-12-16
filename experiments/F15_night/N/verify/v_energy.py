"""Verifier (independent code, mpmath only): energy m of a k-point periodic configuration at density one.
m = (1/k) sum_{i,j} sum'_l e^{-pi a |p_j-p_i+l|^2} + (1/k^2) sum_{xi != 0} e^{-pi a |xi|^2} |S(xi)|^2.
Enumeration: Fincke-Pohst-free rigorous box |n_c| <= R * ||col c of B^{-1}|| (rows-of-B convention), R2 chosen so
that dropped terms are below 10^-(dps-5) relative (floating, [X]).  Also a direct real-space mode (no Poisson)."""
import sys, json, itertools
import mpmath as mp

def load(path):
    c = json.load(open(path))
    return c["B"], c["P"], c["q"], c.get("d")

def setup(Bf, P, q, d):
    k = len(P)
    B = mp.matrix([[mp.mpf(x) for x in row] for row in Bf])
    lam = mp.cbrt(k / abs(mp.det(B)))
    B = B * lam
    s = [[mp.mpf(P[i][c]) / q + (mp.mpf(d[i][c]) if d else 0) for c in range(3)] for i in range(k)]
    return B, s

def box(M, R):
    Mi = M ** -1
    return [int(mp.ceil(R * mp.sqrt(sum(Mi[r, c] ** 2 for r in range(3))))) + 1 for c in range(3)]

def m_poisson(a, B, s, R2):
    a = mp.mpf(a); k = len(s); R = mp.sqrt(R2)
    nb = box(B, R)
    real = mp.mpf(0)
    rows = [B[r, :] for r in range(3)]
    for i in range(k):
        for j in range(k):
            u0 = [s[j][c] - s[i][c] for c in range(3)]
            for n in itertools.product(*[range(-nb[c], nb[c] + 1) for c in range(3)]):
                if i == j and not any(n):
                    continue
                u = [u0[c] + n[c] for c in range(3)]
                x = [sum(u[r] * B[r, c] for r in range(3)) for c in range(3)]
                r2 = x[0] ** 2 + x[1] ** 2 + x[2] ** 2
                if r2 < R2:
                    real += mp.exp(-mp.pi * a * r2)
    G = (B ** -1).T          # rows = dual basis
    nd = box(G, R)
    rec = mp.mpf(0)
    for h in itertools.product(*[range(-nd[c], nd[c] + 1) for c in range(3)]):
        if not any(h):
            continue
        xi = [sum(h[r] * G[r, c] for r in range(3)) for c in range(3)]
        x2 = xi[0] ** 2 + xi[1] ** 2 + xi[2] ** 2
        if x2 >= R2:
            continue
        S = mp.mpc(0)
        for p in s:
            S += mp.expjpi(2 * (h[0] * p[0] + h[1] * p[1] + h[2] * p[2]))
        rec += mp.exp(-mp.pi * a * x2) * abs(S) ** 2
    return real / k + rec / k ** 2

def E_direct(a, B, s, R2n, R2w):
    """Direct real-space E = (1/k) sum_{i,j} sum'_l f_a(|.|^2), no Poisson. Returns E - 1 + a^{-3/2} = m."""
    a = mp.mpf(a); k = len(s)
    nb = box(B, mp.sqrt(R2w))
    tot = mp.mpf(0)
    for i in range(k):
        for j in range(k):
            u0 = [s[j][c] - s[i][c] for c in range(3)]
            for n in itertools.product(*[range(-nb[c], nb[c] + 1) for c in range(3)]):
                if i == j and not any(n):
                    continue
                u = [u0[c] + n[c] for c in range(3)]
                x = [sum(u[r] * B[r, c] for r in range(3)) for c in range(3)]
                r2 = x[0] ** 2 + x[1] ** 2 + x[2] ** 2
                if r2 < R2n:
                    tot += mp.exp(-mp.pi * a * r2)
                if r2 < R2w:
                    tot += a ** mp.mpf(-1.5) * mp.exp(-mp.pi * r2 / a)
    return tot / k - 1 + a ** mp.mpf(-1.5)

def mcc():
    A = mp.mpf(2) ** mp.mpf(0.25); c = mp.sqrt(2)
    return [[A, 0, 0], [0, A, 0], [A / 2, A / 2, c / 2]]

def R2_for(a, dps):
    return mp.mpf(dps + 8) * mp.log(10) / (mp.pi * a) + 1

if __name__ == "__main__":
    a = float(sys.argv[1]); mp.mp.dps = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    Bf, P, q, d = load(sys.argv[2])
    B, s = setup(Bf, P, q, d)
    R2 = R2_for(a, mp.mp.dps)
    mX = m_poisson(a, B, s, R2)
    Bm, sm = setup(mcc(), [[0, 0, 0]], 1, None)
    mM = m_poisson(a, Bm, sm, R2)
    print(json.dumps(dict(a=a, file=sys.argv[2], m=mp.nstr(mX, 25), m_mcc=mp.nstr(mM, 25),
                          gap=mp.nstr(mX - mM, 20), gap_rel=mp.nstr(mX / mM - 1, 20))))
