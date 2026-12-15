"""p03 (exact check): FCC frames. C0 = columns (1,0,1), (0,1,1), (0,-1,1) (basis of D3 = FCC); M(P) = C^-T G(P) C^-1.
Checks: M(P(tau)) is proportional to diag(1, 1, tau/2) (exactly, rational tau); M(Q0) ~ I; a frame C1 with M(Q1) ~ I."""
from fractions import Fraction as Fr
import itertools
def G(P):
    t2, t3, a, b, c = P
    return [[1, t2, t3], [t2, a + t2 * t2, c + t2 * t3], [t3, c + t2 * t3, b + t3 * t3]]
def inv3(C):
    a = C; det = (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
                  + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))
    adj = [[(a[(j + 1) % 3][(i + 1) % 3] * a[(j + 2) % 3][(i + 2) % 3] - a[(j + 1) % 3][(i + 2) % 3] * a[(j + 2) % 3][(i + 1) % 3])
            for j in range(3)] for i in range(3)]
    return [[Fr(adj[i][j]) / det for j in range(3)] for i in range(3)], det
def mul(A, B): return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def T(A): return [list(r) for r in zip(*A)]
def Mof(Cols, P):
    C = T(Cols); Ci, det = inv3(C); return mul(mul(T(Ci), G(P)), Ci), det
def arcP(tau): s = 2 + tau; return [tau / s, tau / s, 4 * (1 + tau) / s**2, 4 * (1 + tau) / s**2, -4 / s**2]
C0 = [(1, 0, 1), (0, 1, 1), (0, -1, 1)]
for k in range(1, 30):
    tau = 1 + Fr(k, 29)
    M, det = Mof(C0, arcP(tau))
    lam = M[0][0]
    assert det == 2 and M[1][1] == lam and M[2][2] == lam * tau / 2 and all(M[i][j] == 0 for i in range(3) for j in range(3) if i != j), (tau, M)
print('M(P(tau)) = lambda diag(1, 1, tau/2) exactly at 29 rational tau in (1, 2]; det C0 = 2')
Q1 = [Fr(1, 2), Fr(1, 2), Fr(3, 4), Fr(3, 4), Fr(1, 4)]
D3min = [v for v in itertools.product((-1, 0, 1), repeat=3) if sum(abs(x) for x in v) == 2]
found = None
for c1, c2, c3 in itertools.product(D3min, repeat=3):
    M, det = (None, None)
    C = [list(c1), list(c2), list(c3)]
    d = (C[0][0] * (C[1][1] * C[2][2] - C[1][2] * C[2][1]) - C[0][1] * (C[1][0] * C[2][2] - C[1][2] * C[2][0]) + C[0][2] * (C[1][0] * C[2][1] - C[1][1] * C[2][0]))
    if d != 2: continue
    M, _ = Mof([c1, c2, c3], Q1)
    if all(M[i][j] == (M[0][0] if i == j else 0) for i in range(3) for j in range(3)):
        found = (c1, c2, c3); break
print('frame C1 with M(Q1) ~ I:', found)
