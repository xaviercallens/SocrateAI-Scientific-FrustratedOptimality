"""it01: float exploration of the local structure at mcc (Tier X). Checks used by the hand proofs."""
import itertools, math
import numpy as np
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

print("N0 =", N0, " det B0 =", np.linalg.det(B0))
sv = shell_vectors(B0, 4.01); svd = shell_vectors(B0d, 4.01)
from collections import Counter
cp = Counter(round(r, 9) for r, _, _ in sv); cd = Counter(round(r, 9) for r, _, _ in svd)
print("primal shells:", sorted(cp.items())[:8]); print("dual shells  :", sorted(cd.items())[:8])
print("len YP, ZD:", len(YP), len(ZD))
F = forms_matrix()
np.set_printoptions(precision=6, suppress=True, linewidth=150)
print("forms (rows k, cols T,D,u,v,w):\n", F)
print("column sums (must be 0):", F.sum(axis=0))
print("rank:", np.linalg.matrix_rank(F))
p = (2 - S2) / 4
print("p =", p)
# vertices of the polytope {x_k(S) <= 1}: maximise norms there
best_op, best_fro, nv = 0, 0, 0
for idx in itertools.combinations(range(8), 5):
    M = F[list(idx)]
    if abs(np.linalg.det(M)) < 1e-9: continue
    s = np.linalg.solve(M, np.ones(5))
    if (F @ s <= 1 + 1e-9).all():
        nv += 1
        S = S_from(*s)
        op = np.abs(np.linalg.eigvalsh(S)).max(); fro = np.linalg.norm(S)
        if op > best_op: best_op, arg = op, s
        best_fro = max(best_fro, fro)
print("vertices:", nv, " max op norm on {max_k x_k <= 1}:", best_op, " => c_op =", 1 / best_op, " argmax (T,D,u,v,w)=", arg)
print("max Frobenius:", best_fro, " => c_F =", 1 / best_fro)
# quadratic forms Q1 = sum x_k^2, Q2 = sum |S y_k|^2
Q1 = F.T @ F
print("Q1 =\n", Q1)
Q2 = np.zeros((5, 5))
E = [S_from(*np.eye(5)[k]) for k in range(5)]
for y in YP + ZD:
    V = np.array([Ek @ y for Ek in E])
    Q2 += V @ V.T
print("Q2 =\n", Q2)
ev = np.linalg.eigvals(np.linalg.solve(Q1, Q2)).real
print("eig(Q1^-1 Q2):", np.sort(ev), " first-shell Hessian threshold a > max/pi =", ev.max() / math.pi)
# shells: eps(a) and T(a) pieces
for a in (16, 20, 30, 40, 60, 100, 150):
    t = math.pi * a
    sv9 = shell_vectors(B0, 9.01, n=5)
    hi = [(r, ) for r, _, _ in sv9 if r > N0 + 1e-9]
    eps = sum(math.exp(-t * (r[0] - N0)) for r in hi) / 8
    Tn = 2 * sum(r[0] * math.exp(-t * (r[0] - N0)) for r in hi)   # T(a) e^{t N0}
    print(f"a={a}: eps(a)={eps:.3e}  T(a)e^(tN0)={Tn:.3e}")
