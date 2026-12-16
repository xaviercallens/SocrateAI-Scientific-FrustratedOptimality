"""Audit of Lemma W2s (Arb, independent of the proof): for random S (||S||_F <= sigma0, many on the sphere) and random a
in A, compute D = log V_a(BCC e^{S/2}) - log V_a(BCC) directly from the lattice sums (|z|_inf <= 5, tail bounded) and
check D >= 0. Also reports min D / ||S||_F^2 (the lemma claims D >= kappa/2 ||S||_F^2 with kappa > 0).
usage: audit_w2s.py npoints seed sigma0_num sigma0_den
"""
import sys, itertools, random
from flint import arb, fmpq, ctx

ctx.prec = 150
PI = arb.pi()
s3 = arb(2) ** (arb(1) / 3)
B0 = [[s3, arb(0), arb(0)], [arb(0), s3, arb(0)], [s3 / 2, s3 / 2, s3 / 2]]
R = 5
ZS = [z for z in itertools.product(range(-R, R + 1), repeat=3) if z > (0, 0, 0)]

def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

def expm(S, terms=30):
    """e^S for a small symmetric S (||S|| < 0.02) by Taylor series with a remainder bound on every entry."""
    E = [[arb(1) if i == j else arb(0) for j in range(3)] for i in range(3)]
    P = [[arb(1) if i == j else arb(0) for j in range(3)] for i in range(3)]
    fact = arb(1)
    nrm = max(sum(abs(S[i][j]) for j in range(3)) for i in range(3))  # row-sum norm
    for k in range(1, terms):
        P = matmul(P, S); fact = fact * k
        E = [[E[i][j] + P[i][j] / fact for j in range(3)] for i in range(3)]
    rem = (nrm ** terms) / fact / terms * 2  # crude bound of the tail of the series (nrm < 1)
    return [[E[i][j] + arb(0, rem.upper()) for j in range(3)] for i in range(3)]

def inv3(M):
    a, b, c = M[0]; d, e, f = M[1]; g, h, i = M[2]
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    adj = [[e * i - f * h, c * h - b * i, b * f - c * e], [f * g - d * i, a * i - c * g, c * d - a * f], [d * h - e * g, b * g - a * h, a * e - b * d]]
    return [[adj[r][k] / det for k in range(3)] for r in range(3)]

def logV(a, G, Gd):
    """log sum over pairs of 2 e^{-pi a q} on both sides; |z|_inf <= R plus a tail bound (lambda_min >= 4/tr^2)."""
    s = arb(0)
    for z in ZS:
        for M in (G, Gd):
            q = sum(arb(z[i]) * M[i][j] * arb(z[j]) for i in range(3) for j in range(3))
            s += 2 * (-PI * a * q).exp()
    lam = min(4 / (G[0][0] + G[1][1] + G[2][2]) ** 2, 4 / (Gd[0][0] + Gd[1][1] + Gd[2][2]) ** 2)
    t = arb(0)
    for n in range(R + 1, R + 20):
        t += 2 * 2 * 13 * n * n * (-PI * a * lam * n * n).exp()
    return (s + arb(0, (2 * t).upper())).log()

def main():
    npts = int(sys.argv[1]); random.seed(int(sys.argv[2]))
    sig = fmpq(int(sys.argv[3]), int(sys.argv[4]))
    alo = fmpq(11813725711446, 2 ** 40); ahi = fmpq(11052, 1024)
    r2, r6 = arb(2).sqrt(), arb(6).sqrt()
    G0 = matmul(B0, [[B0[j][i] for j in range(3)] for i in range(3)])
    worst = None; bad = 0
    for k in range(npts):
        c = [random.gauss(0, 1) for _ in range(5)]
        nr = sum(x * x for x in c) ** 0.5
        rad = float(sig) * (1.0 if k % 2 == 0 else random.random())
        c = [fmpq(int(x / nr * rad * 2 ** 40), 2 ** 40) for x in c]
        S = [[c[0] / r2 + c[1] / r6, c[2] / r2, c[3] / r2], [c[2] / r2, -c[0] / r2 + c[1] / r6, c[4] / r2], [c[3] / r2, c[4] / r2, -2 * c[1] / r6]]
        sF2 = sum(arb(x) * arb(x) for x in c)
        a = arb(alo + (ahi - alo) * fmpq(random.randint(0, 2 ** 20), 2 ** 20))
        G = matmul(matmul(B0, expm(S)), [[B0[j][i] for j in range(3)] for i in range(3)])
        D = logV(a, G, inv3(G)) - logV(a, G0, inv3(G0))
        ratio = D / sF2
        if not (D > 0):
            bad += 1
            print("NOT CONFIRMED", k, D.str(5), float(rad))
        worst = ratio.lower() if worst is None else min(worst, ratio.lower())
    print(f"audit W2s: {npts} points, sigma0 = {float(sig)}, not confirmed: {bad}, min D/||S||_F^2 lower bound = {float(worst):.4f}")

if __name__ == "__main__":
    main()
