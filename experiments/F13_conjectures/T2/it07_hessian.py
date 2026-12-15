"""it07 (Tier X): gradient and Hessian of F_a = -(1/(pi a)) log V_a at the candidate lattices, by central finite
differences in the chart physics.gram_from_params. At a critical point the signature is chart-independent.
Strict local minimum of the energy <=> gradient ~ 0 and Hessian of F_a negative definite."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
from physics import F_a, gram_from_params, params_from_gram

def grad_hess(Q, a, h=2e-4):
    d = Q.shape[0]; p0 = params_from_gram(Q); n = len(p0)
    f = lambda p: F_a(gram_from_params(p, d), a)
    f0 = f(p0); g = np.zeros(n); H = np.zeros((n, n)); E = np.eye(n) * h
    for i in range(n):
        g[i] = (f(p0 + E[i]) - f(p0 - E[i])) / (2 * h)
        H[i, i] = (f(p0 + E[i]) - 2 * f0 + f(p0 - E[i])) / h ** 2
        for j in range(i):
            H[i, j] = H[j, i] = (f(p0 + E[i] + E[j]) - f(p0 + E[i] - E[j]) - f(p0 - E[i] + E[j]) + f(p0 - E[i] - E[j])) / (4 * h * h)
    return f0, g, np.linalg.eigvalsh(H)

C = {4: [("D4", gram_D(4)), ("A4", gram_A(4))],
     5: [("Lambda5", gram_bavard_L5()), ("D5", gram_D(5)), ("D5*", np.linalg.inv(gram_D(5))), ("A5", gram_A(5)),
         ("Lambda5_0", gram_bavard_L50())]}
for d, cs in C.items():
    for a in (40.0, 80.0):
        for name, G in cs:
            f0, g, ev = grad_hess(normalize(G), a)
            print(f"d={d} a={a:4.0f} {name:10s} F_a={f0:.12f} |grad|={np.linalg.norm(g):.2e} "
                  f"Hess eig max={ev.max():+.3e} min={ev.min():+.3e} #pos={int(np.sum(ev > 1e-6*abs(ev).max()))}/{len(ev)}", flush=True)
