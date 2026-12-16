"""VERIFY (own code): g(a) = log V_a(BCC) - log V_a(mcc) by direct 3D lattice sums from Gram matrices (Arb), not the
theta product formula of w1/w1_check.py. Bases: BCC rows u(-1,1,1),(1,-1,1),(1,1,-1), 4u^3 = 1; mcc = BCT(sqrt2, 2)
rows (x,0,0),(0,x,0),(x/2,x/2,y/2), x = 2^{1/4}, y = sqrt2. V(L) = sum over nonzero vectors of L and L* of e^{-pi a q}.
Tail: |z|_inf > R, lambda_min(G) >= 4/tr(G)^2 (det 1), (24 n^2 + 2) points per shell, geometric bound.
usage: v_w1.py
"""
import itertools
from flint import arb, fmpq, ctx

ctx.prec = 200
PI = arb.pi()
R = 6


def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def inv3(M):
    a, b, c = M[0]; d, e, f = M[1]; g, h, i = M[2]
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    adj = [[e * i - f * h, c * h - b * i, b * f - c * e], [f * g - d * i, a * i - c * g, c * d - a * f], [d * h - e * g, b * g - a * h, a * e - b * d]]
    return [[adj[r][k] / det for k in range(3)] for r in range(3)], det


def gram(B):
    return mm(B, [[B[j][i] for j in range(3)] for i in range(3)])


u = (arb(1) / 4) ** (arb(1) / 3)
BCC = gram([[-u, u, u], [u, -u, u], [u, u, -u]])
x, y = arb(2) ** (arb(1) / 4), arb(2).sqrt()
MCC = gram([[x, 0 * x, 0 * x], [0 * x, x, 0 * x], [x / 2, x / 2, y / 2]])
ZS = [z for z in itertools.product(range(-R, R + 1), repeat=3) if z != (0, 0, 0)]


def V(a, G):
    Gi, det = inv3(G)
    assert abs(det - 1) < arb(10) ** -50
    s = arb(0)
    lam = None
    for M in (G, Gi):
        for z in ZS:
            s += (-PI * a * sum(z[i] * M[i][j] * z[j] for i in range(3) for j in range(3))).exp()
        l = 4 / (M[0][0] + M[1][1] + M[2][2]) ** 2
        lam = l if lam is None else (l if l < lam else lam)
    n = R + 1
    first = 2 * (24 * n * n + 2) * (-PI * a * lam * n * n).exp()
    ratio = 2 * (-PI * a * lam * (2 * n + 1)).exp()
    assert ratio < arb(1) / 2
    return s + arb(0, (first / (1 - ratio)).upper())


for av in [fmpq(11813725711446, 2 ** 40), fmpq(107445209427591423, 10 ** 16) - fmpq(1, 10 ** 9), fmpq(107445209427591423, 10 ** 16) + fmpq(1, 10 ** 9),
           fmpq(1076, 100), fmpq(107744, 10000), fmpq(11052, 1024), fmpq(10744140625, 10 ** 9)]:
    a = arb(av)
    g = V(a, BCC).log() - V(a, MCC).log()
    print(f"a = {float(av):.16f}: g = {g.str(8)}  sign {'+' if g > 0 else ('-' if g < 0 else '?')}")
