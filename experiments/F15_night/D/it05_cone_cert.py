r"""it05 [B, exact rational]: for each perfect form Pi of dimension d, an exact upper bound
    c(Pi) >= max { N(P) : P = sum lam_i v_i v_i^T, v_i in S(Pi), lam >= 0, sum lam_i = 1 }.
Certificate: integer vectors w_j and rational weights mu_j >= 0, sum mu_j = 1, with
    a_i := sum_j mu_j (w_j . v_i)^2 <= c(Pi) for every generator v_i.
Then N(P) <= sum_j mu_j w_j^T P w_j = sum_i lam_i a_i <= c(Pi) sum lam_i.
With the dyadic lemma (N(L) <= d / sum lam) this gives, for Gram(L*) in C(Pi) up to GL_d(Z):
    N(L) N(L*) <= d c(Pi),  hence  min(N(L), N(L*)) <= sqrt(d c(Pi)).
The LP is solved in float (scipy HiGHS) and then the weights are rationalised and checked exactly.
"""
import sys
import itertools
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import linprog
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import perfect_forms, min_vectors


def certify(G, box=2):
    d = len(G)
    _, S = min_vectors(G)
    S = [tuple(int(x) for x in v) for v in S]
    W = []
    for z in itertools.product(range(-box, box + 1), repeat=d):
        if any(z) and next(x for x in z if x) > 0:
            W.append(z)
    A = np.array([[float(np.dot(w, v)) ** 2 for v in S] for w in W])  # |W| x |S|
    # min z s.t. A^T mu <= z, sum mu = 1, mu >= 0
    nW = len(W)
    c = np.zeros(nW + 1); c[-1] = 1
    A_ub = np.hstack([A.T, -np.ones((len(S), 1))])
    res = linprog(c, A_ub=A_ub, b_ub=np.zeros(len(S)), A_eq=[list(np.ones(nW)) + [0]], b_eq=[1],
                  bounds=[(0, None)] * nW + [(None, None)], method="highs")
    mu = res.x[:nW]
    # rationalise: keep support, round to denominators 10^6, renormalise exactly
    supp = [j for j in range(nW) if mu[j] > 1e-9]
    q = [Fr(round(mu[j] * 10 ** 6), 10 ** 6) for j in supp]
    tot = sum(q)
    q = [x / tot for x in q]
    a = [sum(q[k] * Fr(int(np.dot(W[supp[k]], v))) ** 2 for k in range(len(supp))) for v in S]
    cmax = max(a)
    return res.fun, cmax, [(W[supp[k]], q[k]) for k in range(len(supp))], S


if __name__ == "__main__":
    for d in [int(x) for x in sys.argv[1].split(",")]:
        worst = Fr(0)
        for name, G in perfect_forms(d).items():
            # normalise generators: the cone does not depend on the scale of Pi, so S(Pi) is enough
            lpval, cmax, cert, S = certify(G)
            worst = max(worst, cmax)
            print(f"d={d} {name}: |S|={len(S)}  LP={lpval:.9f}  exact certified c(Pi) = {cmax} = {float(cmax):.9f}"
                  f"  -> min(N,N*) <= sqrt(d c) = {np.sqrt(d*float(cmax)):.9f}; support {len(cert)} vectors")
            for w, m in cert:
                print(f"    w={w} mu={m}")
        print(f"d={d}: max over cones d*c = {d*worst}  (bound sqrt = {np.sqrt(float(d*worst)):.9f})")
