"""VERIFY (own code, independent of w2/w2s_basin.py): re-certify the bracket of Lemma W2s in Arb.

Differences from the producer's code: the base lattice can be FCC (checks the duality step directly) or BCC, with
other bases (FCC rows t(0,1,1), t(1,0,1), t(1,1,0); BCC rows u(-1,1,1), u(1,-1,1), u(1,1,-1)); sums over |z|_inf <= R
with a geometric tail bound that uses the exact eigenvalues of the cubic Gram matrices (closed form, checked in Arb
by det(G - lambda I) ~ 0); operator norm of Mbar bounded by its Frobenius norm;
PD test: Cholesky directly on the Arb ball matrix (no midpoint/Weyl split); many more a-pieces.

usage: v_w2s.py FCC|BCC sigma_num sigma_den npieces [R]
"""
import sys, itertools
from flint import arb, fmpq, ctx, arb_mat

ctx.prec = 160
PI = arb.pi()
import os
VERB = bool(os.environ.get("VERB"))


def mat(rows):
    return [[arb(x) for x in r] for r in rows]


def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def tr(A):
    return [[A[j][i] for j in range(3)] for i in range(3)]


def inv3(M):
    a, b, c = M[0]; d, e, f = M[1]; g, h, i = M[2]
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    adj = [[e * i - f * h, c * h - b * i, b * f - c * e], [f * g - d * i, a * i - c * g, c * d - a * f], [d * h - e * g, b * g - a * h, a * e - b * d]]
    return [[adj[r][k] / det for k in range(3)] for r in range(3)], det


def setup(kind):
    if kind == "FCC":
        t = (arb(1) / 2) ** (arb(1) / 3)  # covolume 2 t^3 = 1
        B = [[0 * t, t, t], [t, 0 * t, t], [t, t, 0 * t]]
        # Gram t^2 [[2,1,1],[1,2,1],[1,1,2]]: eigenvalues t^2 (x2), 4 t^2
        lam_p = t * t
        lmax_p = 4 * t * t
    else:
        u = (arb(1) / 4) ** (arb(1) / 3)  # covolume 4 u^3 = 1
        B = [[-u, u, u], [u, -u, u], [u, u, -u]]
        # Gram u^2 [[3,-1,-1],[-1,3,-1],[-1,-1,3]]: eigenvalues u^2, 4u^2 (x2)
        lam_p = u * u
        lmax_p = 4 * u * u
    Binv, det = inv3(B)
    assert abs(det - 1) < arb(10) ** -40, det
    BD = tr(Binv)  # dual basis rows
    GD = mm(BD, tr(BD))
    # dual Gram = G^{-1}: eigenvalues are the inverses
    lam_d = 1 / lmax_p
    lmax_d = 1 / lam_p
    # check the eigenvalue claims: G - lam I singular, G - lmax I singular (det enclosures contain 0)
    G = mm(B, tr(B))
    for M, l in ((G, lam_p), (G, lmax_p), (GD, lam_d), (GD, lmax_d)):
        X = [[M[i][j] - (l if i == j else 0) for j in range(3)] for i in range(3)]
        dd = X[0][0] * (X[1][1] * X[2][2] - X[1][2] * X[2][1]) - X[0][1] * (X[1][0] * X[2][2] - X[1][2] * X[2][0]) + X[0][2] * (X[1][0] * X[2][1] - X[1][1] * X[2][0])
        assert abs(dd) < arb(10) ** -30
    lam = arb(min(lam_p.lower(), lam_d.lower()))
    return B, BD, lam, arb(max(lmax_p.upper(), lmax_d.upper()))


def sym0():
    r2, r6 = arb(2).sqrt(), arb(6).sqrt()
    E = []
    E.append([[1 / r2, 0, 0], [0, -1 / r2, 0], [0, 0, 0]])
    E.append([[1 / r6, 0, 0], [0, 1 / r6, 0], [0, 0, -2 / r6]])
    for (i, j) in ((0, 1), (0, 2), (1, 2)):
        m = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        m[i][j] = 1 / r2; m[j][i] = 1 / r2
        E.append(m)
    return [[[arb(x) for x in r] for r in m] for m in E]


def main():
    kind = sys.argv[1]
    sig = arb(fmpq(int(sys.argv[2]), int(sys.argv[3])))
    npieces = int(sys.argv[4])
    R = int(sys.argv[5]) if len(sys.argv) > 5 else 5
    B, BD, lam, lmax = setup(kind)
    E = sym0()
    vecs = []  # (sign, y, |y|^2)
    for z in itertools.product(range(-R, R + 1), repeat=3):
        if z <= (0, 0, 0):
            continue
        for sgn, M in ((1, B), (-1, BD)):
            y = [sum(z[r] * M[r][k] for r in range(3)) for k in range(3)]
            vecs.append((sgn, y, y[0] * y[0] + y[1] * y[1] + y[2] * y[2]))
    qs = sorted(float(v[2].mid()) for v in vecs)
    qmin = qs[0]
    S0 = [i for i, v in enumerate(vecs) if float(v[2].mid()) < qmin + 0.2]
    S0set = set(S0)
    ymax2 = max(vecs[i][2].upper() for i in S0)
    lin = [[v[0] * sum(v[1][i] * Ek[i][j] * v[1][j] for i in range(3) for j in range(3)) for Ek in E] for v in vecs]
    print(f"{kind}: |S0| = {len(S0)} pairs, qmin {qmin:.6f}, max|y|^2 in S0 {float(ymax2):.6f}, lam_min {float(lam):.5f}, R {R}")
    alo = fmpq(11813725711446, 2 ** 40)
    ahi = fmpq(11052, 1024)
    worst = None
    for k in range(npieces):
        a1 = alo + (ahi - alo) * k / npieces
        a2 = alo + (ahi - alo) * (k + 1) / npieces
        a = arb((a1 + a2) / 2, (a2 - a1) / 2)
        al, au = arb(a1), arb(a2)
        # weights, scaled by e^{pi a qmin} (cancels in every ratio)
        q0 = arb(qmin)
        e = [2 * (-PI * a * (v[2] - q0)).exp() for v in vecs]
        # tail over |z|_inf = n > R, both sides: (24 n^2 + 2) points per side -> (12 n^2 + 1) pairs; weight 2 each;
        # |y|^2 >= lam n^2 e^{-sigma} (also covers S = 0); also used with factor (1 + |y|^2), |y|^2 <= 3 n^2 lmax.
        def tail(factor_sig, with_y2, aa):
            n = R + 1
            first = 2 * 2 * (12 * n * n + 1) * (1 + (3 * n * n * lmax if with_y2 else 0)) * (-PI * aa * (lam * n * n * factor_sig - q0)).exp()
            # ratio of consecutive terms <= ((n+1)/n)^4 * e^{-pi a lam (2n+1) f} <= 2 * e^{-pi a lam (2n+1) f} < 1/2
            ratio = 2 * (-PI * aa * lam * (2 * n + 1) * factor_sig).exp()
            assert ratio < arb(1) / 2
            return arb((first / (1 - ratio)).upper())
        t0 = tail(arb(1), True, al)
        Z = sum(e) + arb(0, t0.upper())  # true Z in Z (tail >= 0 and <= t0)
        assert Z > 0
        w = [x / Z for x in e]
        Mb = [[sum(w[i] * vecs[i][1][r] * vecs[i][1][c] for i in range(len(vecs))) + arb(0, (t0 / Z).upper()) for c in range(3)] for r in range(3)]
        # operator norm of the PSD matrix Mbar = lambda_max <= tr/3 + sqrt(2/3 ||Mbar - tr/3 I||_F^2)
        # (eigenvalue deviations d_i from the mean sum to 0, so max d_i <= sqrt((n-1)/n sum d_i^2)); different from the
        # producer's row-sum bound
        trM = Mb[0][0] + Mb[1][1] + Mb[2][2]
        dev = [[Mb[r][c] - (trM / 3 if r == c else 0) for c in range(3)] for r in range(3)]
        dev2 = sum(dev[r][c] * dev[r][c] for r in range(3) for c in range(3))  # x*x, not x**2 (nan near 0 in python-flint)
        Mop = arb((trM / 3 + (arb(2) / 3 * arb(dev2.upper())).sqrt()).upper())  # dev2 >= 0: use its upper end (sqrt of a ball meeting 0 is nan)
        trM = arb(trM.upper())
        W = sum(w[i] for i in S0)
        # Cw = sum_S0 w (l - lbar)(l - lbar)^T with lbar = sum w l / W
        lbar = [sum(w[i] * lin[i][p] for i in S0) / W for p in range(5)]
        Cw = [[sum(w[i] * (lin[i][p] - lbar[p]) * (lin[i][q] - lbar[q]) for i in S0) for q in range(5)] for p in range(5)]
        span = 2 * PI * au * arb(ymax2) * (sig.exp() - 1)
        tauS = sum(2 * (-PI * al * (vecs[i][2] * (-sig).exp() - q0)).exp() for i in range(len(vecs)) if i not in S0set)
        tauS = tauS + tail((-sig).exp(), False, al)
        taup = (span / 2).exp() * tauS / arb(Z.lower())
        x = arb((span + (1 + taup).log()).upper())
        rho = arb((2 * (x - 1 + (-x).exp()) / (x * x)).lower())
        best = None
        for j in range(1, 12):
            eta = arb(fmpq(1, 2 ** j))
            sub = PI * au * Mop + PI * au * trM * sig * sig.exp() / 3 + \
                PI * PI * au * au * rho * (1 / eta - 1) * arb(W.upper()) * arb(ymax2) ** 2 * sig * sig * (arb(1) / 2 + sig * sig.exp() / 6) ** 2
            T = arb_mat([[PI * PI * a * a * rho * (1 - eta) * Cw[p][q] - (sub if p == q else 0) for q in range(5)] for p in range(5)])
            # Cholesky on the ball matrix: all pivots certified > 0  <=>  every matrix in the ball is PD
            A = [[T[p, q] for q in range(5)] for p in range(5)]
            piv = []
            okc = True
            for kk in range(5):
                d = A[kk][kk]
                if not (d > 0):
                    okc = False
                    break
                piv.append(d)
                for i2 in range(kk + 1, 5):
                    f = A[i2][kk] / d
                    for j2 in range(kk + 1, 5):
                        A[i2][j2] = A[i2][j2] - f * A[kk][j2]
            if VERB and k == 0:
                print(f"  eta {float(eta)}: sub {float(sub):.4f} (pi a Mop {float(PI * au * Mop):.4f}, trM {float(trM):.4f}) diag T {[float(T[p, p].mid()) for p in range(5)]} rad {max(float(T[p, q].rad()) for p in range(5) for q in range(5)):.3e} ok {okc}")
            if okc:
                mp = float(min(p.lower() for p in piv))
                if best is None or mp > best[0]:
                    best = (mp, float(eta), float(sub))
        if k in (0, npieces - 1) or best is None:
            print(f" piece {k}: a in [{float(a1):.10f}, {float(a2):.10f}] span {float(span):.4f} rho {float(rho):.4f} tau' {float(taup):.2e} W {float(W):.4f} -> {best}")
        if best is None:
            print("NOT CERTIFIED")
            sys.exit(1)
        worst = best[0] if worst is None else min(worst, best[0])
    print(f"VERIFY W2s bracket CERTIFIED for {kind}, sigma0 = {float(sig)}, {npieces} pieces, smallest pivot {worst:.4e}")


if __name__ == "__main__":
    main()
