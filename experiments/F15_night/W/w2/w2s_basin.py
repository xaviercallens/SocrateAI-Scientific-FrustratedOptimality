"""W2 (S-chart version): certified basin of BCC (and, by duality, of FCC), uniform in a  (Arb, python-flint).

Setting. L0 = BCC with basis rows B0 = (s,0,0), (0,s,0), (s/2,s/2,s/2), s = 2^{1/3} (covolume one). For S symmetric
traceless, L(S) = L0 e^{S/2} (row vectors), L(S)* = L0* e^{-S/2}. Primal vectors y = z B0, dual y* = z B0^{-T}.
F_a(S) = log V_a(L(S)) = log sum_{pairs v} 2 exp(-pi a q_v(S)),  q_v(S) = y^T e^{S} y (primal) or y*^T e^{-S} y* (dual).

LEMMA W2s ([C], proof in RESULT.md). Let s = ||S||_F <= sigma0. With weights w_v = 2 e^{-pi a q_v(0)} / Z at S = 0,
S0 a finite set of pairs (first shells), Mbar = sum_{all v} w_v y y^T (3x3), l_v(S) = +-y^T S y (linear),
Cw = the 5x5 Gram matrix of  S -> sum_{v in S0} w_v (l_v(S) - mean)^2  (mean over S0 with weights w),
rho = 2 (x - 1 + e^{-x}) / x^2, x = span + log(1 + tau'), span = 2 pi a max_{S0} |y|^2 (e^{sigma0} - 1),
tau' = e^{0} * sum_{v not in S0} 2 e^{-pi a |y|^2 e^{-sigma0}} / Z   (q_v(S) >= |y|^2 e^{-sigma}),
then for every a, every S with ||S||_F <= sigma0:
  F_a(S) - F_a(0) >= 1/2 s^2 [ lambda_min(pi^2 a^2 rho (1 - eta) Cw) - pi a ||Mbar||_op
                                - pi a tr(Mbar) sigma0 e^{sigma0} / 3
                                - pi^2 a^2 rho (1/eta - 1) W_S0 max_{S0} |y|^4 sigma0^2 (1/2 + sigma0 e^{sigma0}/6)^2 ].
(The first-order term vanishes because S = 0 is a critical point for every a: cubic symmetry of BCC, as in F9-H2
Theorem A.) If the bracket is > 0 for every a of A, then V_a(L) >= V_a(BCC) for every L = BCC e^{S/2} with
||S||_F <= sigma0, every a in A; by V_a(L) = V_a(L*) and FCC* = BCC (up to rotation), also V_a(L) >= V_a(FCC) =
V_a(BCC) for every L = FCC e^{S/2} with ||S||_F <= sigma0.

usage: w2s_basin.py sigma0_num sigma0_den alo_num alo_den ahi_num ahi_den npieces
"""
import sys, itertools
from flint import arb, fmpq, ctx

ctx.prec = 200
PI = arb.pi()
s3 = arb(2) ** (arb(1) / 3)
B0 = [[s3, arb(0), arb(0)], [arb(0), s3, arb(0)], [s3 / 2, s3 / 2, s3 / 2]]

def inv3(M):
    a, b, c = M[0]; d, e, f = M[1]; g, h, i = M[2]
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    adj = [[e * i - f * h, c * h - b * i, b * f - c * e], [f * g - d * i, a * i - c * g, c * d - a * f], [d * h - e * g, b * g - a * h, a * e - b * d]]
    return [[adj[r][k] / det for k in range(3)] for r in range(3)], det

B0inv, detB = inv3(B0)
B0invT = [[B0inv[k][r] for k in range(3)] for r in range(3)]
R_SUM = 4
VEC = []  # (side, y) one per +- pair
for z in itertools.product(range(-R_SUM, R_SUM + 1), repeat=3):
    if z <= (0, 0, 0):
        continue
    for side, M in ((0, B0), (1, B0invT)):
        y = [sum(arb(z[r]) * M[r][k] for r in range(3)) for k in range(3)]
        VEC.append((side, y, max(abs(t) for t in z)))

def sym0_basis():
    r2, r6 = arb(2).sqrt(), arb(6).sqrt()
    Z = lambda: [[arb(0)] * 3 for _ in range(3)]
    E = []
    m = Z(); m[0][0] = 1 / r2; m[1][1] = -1 / r2; E.append(m)
    m = Z(); m[0][0] = 1 / r6; m[1][1] = 1 / r6; m[2][2] = -2 / r6; E.append(m)
    for (i, j) in ((0, 1), (0, 2), (1, 2)):
        m = Z(); m[i][j] = 1 / r2; m[j][i] = 1 / r2; E.append(m)
    return E

def quad(y, M):
    return sum(y[i] * M[i][j] * y[j] for i in range(3) for j in range(3))

def ldl_pd_shift(M, shift):
    """M - shift I positive definite? (Weyl with the row-sum of radii, then LDL of the exact midpoint matrix)"""
    n = len(M)
    r = max(sum(arb(M[i][j].rad()) for j in range(n)) for i in range(n))
    A = [[arb(M[i][j].mid()) - ((r + shift) if i == j else 0) for j in range(n)] for i in range(n)]
    piv = []
    for k in range(n):
        d = A[k][k]
        if not (d > 0):
            return False, piv
        piv.append(d)
        for i in range(k + 1, n):
            f = A[i][k] / d
            for j in range(k + 1, n):
                A[i][j] = A[i][j] - f * A[k][j]
    return True, piv

def main():
    sig = arb(fmpq(int(sys.argv[1]), int(sys.argv[2])))
    alo = fmpq(int(sys.argv[3]), int(sys.argv[4])); ahi = fmpq(int(sys.argv[5]), int(sys.argv[6]))
    npieces = int(sys.argv[7])
    assert abs(detB - 1) < arb(10) ** -50
    E = sym0_basis()
    N = [y[0] * y[0] + y[1] * y[1] + y[2] * y[2] for (_, y, _) in VEC]
    qmin = min(float(x.mid()) for x in N)
    S0 = [i for i in range(len(VEC)) if float(N[i].mid()) <= qmin + 0.2]
    nS = sum(1 for i in S0)
    ymax2 = max(N[i].upper() for i in S0)
    # linear forms l_v(E_k) = +- y^T E_k y (sign + primal, - dual)
    L = [[(1 if VEC[i][0] == 0 else -1) * quad(VEC[i][1], E[k]) for k in range(5)] for i in range(len(VEC))]
    # smallest eigenvalue of the Gram of the primal basis, for tails: lattice vectors y = zB with |y|^2 >= lam |z|^2
    G0 = [[sum(B0[r][k] * B0[c][k] for k in range(3)) for c in range(3)] for r in range(3)]
    G0d = [[sum(B0invT[r][k] * B0invT[c][k] for k in range(3)) for c in range(3)] for r in range(3)]
    lam = min((4 / (G0[0][0] + G0[1][1] + G0[2][2]) ** 2).lower(), (4 / (G0d[0][0] + G0d[1][1] + G0d[2][2]) ** 2).lower())
    lam = arb(lam)
    trmax = arb(max((G0[0][0] + G0[1][1] + G0[2][2]).upper(), (G0d[0][0] + G0d[1][1] + G0d[2][2]).upper()))  # >= lambda_max
    print(f"sigma0 = {float(sig)}  |S0| = {nS} pairs (qmin {qmin:.6f}, max |y|^2 in S0 {float(ymax2):.6f}), tail lam {float(lam):.4f}")
    worst = None
    width = (ahi - alo) / npieces
    for k in range(npieces):
        a1 = alo + k * width; a2 = alo + (k + 1) * width
        a = arb((a1 + a2) / 2, (a2 - a1) / 2)
        al, au = arb(a.lower()), arb(a.upper())
        qref = arb(qmin)
        e = [2 * (-PI * a * (N[i] - qref)).exp() for i in range(len(VEC))]
        # tail |z|_inf > R_SUM: per side <= 13 n^2 pairs, |y|^2 >= lam n^2; sum of 2 e^{-pi a q}(1 + |y|^2) bounded crudely
        tail = arb(0)
        for n in range(R_SUM + 1, R_SUM + 30):
            tail += 2 * 2 * 13 * n * n * (1 + 3 * n * n * trmax) * (-PI * al * lam * n * n * (-sig).exp()).exp()
        tail = 2 * tail * (PI * au * qref).exp()
        Z = sum(e) + arb(0, tail.upper())
        w = [x / Z for x in e]
        # Mbar = sum_all w y y^T (+ tail as radius on every entry)
        Mb = [[sum(w[i] * VEC[i][1][r] * VEC[i][1][c] for i in range(len(VEC))) + arb(0, (tail / Z).upper()) for c in range(3)] for r in range(3)]
        trM = Mb[0][0] + Mb[1][1] + Mb[2][2]
        Mop = max(sum(abs(Mb[r][c]) for c in range(3)) for r in range(3))  # row-sum norm >= op norm
        Mop = arb(Mop.upper())
        # Cw (5x5): sum_S0 w (l - lbar)(l - lbar)^T,  lbar = sum_S0 w l / W
        WS = sum(w[i] for i in S0)
        sl = [sum(w[i] * L[i][kk] for i in S0) for kk in range(5)]
        Cw = [[sum(w[i] * L[i][p] * L[i][q] for i in S0) - sl[p] * sl[q] / WS for q in range(5)] for p in range(5)]
        # rho
        span = 2 * PI * au * arb(ymax2) * (sig.exp() - 1)
        notS = [i for i in range(len(VEC)) if i not in set(S0)]
        tau = sum(2 * (-PI * al * (N[i] * (-sig).exp() - qref)).exp() for i in notS) + tail
        taup = (span / 2).exp() * tau / Z   # e^{min_S0 s_v} <= e^{span/2}
        x = arb((span + (1 + taup).log()).upper())
        rho = arb((2 * (x - 1 + (-x).exp()) / (x * x)).lower())
        ok = False
        for eta in [arb(fmpq(1, 2 ** j)) for j in range(1, 10)]:
            sub = PI * au * Mop + PI * au * trM * sig * sig.exp() / 3 + \
                PI * PI * au * au * rho * (1 / eta - 1) * WS * arb(ymax2) ** 2 * sig * sig * (arb(1) / 2 + sig * sig.exp() / 6) ** 2
            sub = arb(sub.upper())
            T = [[PI * PI * a * a * rho * (1 - eta) * Cw[p][q] for q in range(5)] for p in range(5)]
            ok, piv = ldl_pd_shift(T, sub)
            if ok:
                break
        if k == 0 or k == npieces - 1 or not ok:
            print(f" piece {k}: a in [{float(a1):.12f}, {float(a2):.12f}]  span {float(span):.4f} rho {float(rho):.4f} tau' {float(taup.upper()):.2e} "
                  f"pi a ||Mbar|| {float(PI * au * Mop):.3f}  subtracted {float(sub):.3f}  eta {float(eta)}  PD: {ok}  min pivot {float(min(p.lower() for p in piv)) if piv else None}")
        if not ok:
            print("FAILED"); sys.exit(1)
        mp = float(min(p.lower() for p in piv))
        worst = mp if worst is None else min(worst, mp)
    print(f"W2s BASIN CERTIFIED: ||S||_F <= {sys.argv[1]}/{sys.argv[2]} = {float(sig)}, a in [{float(alo)!r}, {float(ahi)!r}] "
          f"({npieces} pieces), smallest pivot lower bound {worst:.4e}")

if __name__ == "__main__":
    main()
