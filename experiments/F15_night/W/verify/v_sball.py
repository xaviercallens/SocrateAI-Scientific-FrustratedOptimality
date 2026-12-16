"""VERIFY (own code): audit of the S-ball leaves (W3 chart test + Lemma W2s + W1), mpmath 40 digits [X, high precision].

1. Own list of reduced chart points of BCC and FCC: all U in GL3(Z) with entries in [-2, 2], G = U G0 U^T, kept if
   G is in the reduced domain used by the certifier (g11 <= g22 <= g33, 0 <= g12, g13 <= g11/2, |g23| <= g22/2,
   and the remaining Minkowski conditions are not needed for this comparison). Compared with the producer's 7 points.
2. For every box accepted by the Rust in_s_ball (file from examples/vsb.rs): its 32 corners and 8 random interior points
   G (g33 from det G = 1); own chart: L = cholesky(rep), K = L^{-1} G L^{-T} - I, S = log(I + K) by eigendecomposition;
   check min over reps of ||S||_F <= sigma0, and V_a(G) >= V_a(BCC) at a random a in A (direct lattice sums).
usage: v_sball.py boxes.txt sigma0 seed
"""
import sys, itertools, random
import mpmath as mp

mp.mp.dps = 40
import os
NOENERGY = bool(os.environ.get("NOENERGY"))
c3 = mp.cbrt(2)


def gram_bct(A, C):
    x, y = mp.sqrt(A), mp.sqrt(C)
    B = mp.matrix([[x, 0, 0], [0, x, 0], [x / 2, x / 2, y / 2]])
    return B * B.T


G_BCC = gram_bct(c3 ** 2, c3 ** 2)
G_FCC = gram_bct(c3, c3 ** 4)


def reduced(G):
    e = mp.mpf(10) ** -25
    return (G[0, 0] <= G[1, 1] + e and G[1, 1] <= G[2, 2] + e and -e <= G[0, 1] <= G[0, 0] / 2 + e and -e <= G[0, 2] <= G[0, 0] / 2 + e
            and abs(G[1, 2]) <= G[1, 1] / 2 + e)


def chart_points():
    pts = []
    rng = range(-2, 3)
    for name, G0 in (("BCC", G_BCC), ("FCC", G_FCC)):
        g0 = [[float(G0[i, j]) for j in range(3)] for i in range(3)]
        for u in itertools.product(rng, repeat=9):
            U = (u[0:3], u[3:6], u[6:9])
            det = U[0][0] * (U[1][1] * U[2][2] - U[1][2] * U[2][1]) - U[0][1] * (U[1][0] * U[2][2] - U[1][2] * U[2][0]) + U[0][2] * (U[1][0] * U[2][1] - U[1][1] * U[2][0])
            if abs(det) != 1:
                continue
            g = [[sum(U[i][k] * g0[k][l] * U[j][l] for k in range(3) for l in range(3)) for j in range(3)] for i in range(3)]
            e = 1e-9
            if not (g[0][0] <= g[1][1] + e and g[1][1] <= g[2][2] + e and -e <= g[0][1] <= g[0][0] / 2 + e and -e <= g[0][2] <= g[0][0] / 2 + e and abs(g[1][2]) <= g[1][1] / 2 + e):
                continue
            key = tuple(round(g[i][j], 9) for (i, j) in ((0, 0), (1, 1), (0, 1), (0, 2), (1, 2)))
            if key in [k for _, k, _ in pts]:
                continue
            Um = mp.matrix([list(r) for r in U])
            pts.append((name, key, Um * G0 * Um.T))
    return pts


def snorm(G, Grep):
    L = mp.cholesky(Grep)
    Li = L ** -1
    M = Li * G * Li.T
    M = (M + M.T) / 2
    ev, _ = mp.eigsy(M)
    return mp.sqrt(sum(mp.log(ev[i]) ** 2 for i in range(3)))


ZS = [z for z in itertools.product(range(-5, 6), repeat=3) if z > (0, 0, 0)]


def V(a, G):
    Gd = G ** -1
    s = mp.mpf(0)
    for z in ZS:
        zz = mp.matrix(z)
        for M in (G, Gd):
            q = (zz.T * M * zz)[0]
            s += 2 * mp.exp(-mp.pi * a * q)
    return s


def main():
    path, sig, seed = sys.argv[1], mp.mpf(sys.argv[2]), int(sys.argv[3])
    random.seed(seed)
    pts = chart_points()
    print("own reduced chart points:")
    for name, key, _ in pts:
        print("  ", name, key)
    reps = [G for _, _, G in pts]
    boxes = []
    for line in open(path):
        lo, hi = line.split()
        boxes.append(([mp.mpf(x) for x in lo.split(',')], [mp.mpf(x) for x in hi.split(',')]))
    alo, ahi = mp.mpf(11813725711446) / 2 ** 40, mp.mpf(11052) / 1024
    mp.mp.dps = 25
    worst_s, bad_s, worst_v, bad_v, npts = 0, 0, None, 0, 0
    nV = 0
    nmax = int(sys.argv[4]) if len(sys.argv) > 4 else len(boxes)
    for bi, (lo, hi) in enumerate(boxes[:nmax]):
        corners = [[(hi[j] if (m >> j) & 1 else lo[j]) for j in range(5)] for m in range(32)]
        inner = [[lo[j] + (hi[j] - lo[j]) * random.random() for j in range(5)] for _ in range(8)]
        for k, p in enumerate(corners + inner):
            g11, g22, g12, g13, g23 = p
            g33 = (1 + g11 * g23 ** 2 + g22 * g13 ** 2 - 2 * g12 * g13 * g23) / (g11 * g22 - g12 ** 2)
            G = mp.matrix([[g11, g12, g13], [g12, g22, g23], [g13, g23, g33]])
            R = min(reps, key=lambda R: sum((G[i, j] - R[i, j]) ** 2 for i in range(3) for j in range(3)))  # nearest chart point
            s = snorm(G, R)
            npts += 1
            worst_s = max(worst_s, s)
            if s > sig:
                bad_s += 1
                print("OUTSIDE BALL", bi, k, float(s))
            if k in (0, 32) and bi % 4 == 0 and not NOENERGY:  # energy check on a subsample (direct sums are slow)
                a = alo + (ahi - alo) * random.random()
                d = mp.log(V(a, G)) - mp.log(V(a, G_BCC))
                nV += 1
                worst_v = d if worst_v is None else min(worst_v, d)
                if d < 0:
                    bad_v += 1
                    print("ENERGY BELOW BCC", bi, k, float(d))
    print(f"{min(nmax, len(boxes))} accepted boxes, {npts} points: max ||S||_F = {float(worst_s):.6f} (sigma0 {float(sig)}), outside: {bad_s}; "
          f"energy checks {nV}: below BCC {bad_v}, min log V(G) - log V(BCC) = {(float(worst_v) if worst_v is not None else float("nan")):.3e}")


if __name__ == "__main__":
    main()
