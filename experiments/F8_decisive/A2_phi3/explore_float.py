"""Tier X (plain floating point) exploration for axis A2. Nothing here is certified.

Objective for a finite set S of scales beta >= 1:
  F_S(G) = max_{beta in S} max( log th_G(beta) - log th_FCC(beta),
                                log th_{G^-1}(beta) - log th_FCC(beta) )
(the second term equals log th_L(1/beta) - log th_BCC(1/beta) by Poisson).
"""
import itertools, math, sys
import numpy as np

R = 6
Z = np.array([z for z in itertools.product(range(-R, R + 1), repeat=3)], dtype=float)

def theta(G, beta):
    q = np.einsum('ni,ij,nj->n', Z, G, Z)
    return np.exp(-math.pi * beta * q).sum()

FCC = 4 ** (-1 / 3) * np.array([[2, 1, 1], [1, 2, 1], [1, 1, 2]], float)
s2 = math.sqrt(2)
A, B = (1 + s2) / 2, (s2 - 1) / 2
MCC = np.array([[A, -.5, .5], [-.5, A, B], [.5, B, A]])

def gram(p):
    a, b, g12, g13, g23 = p
    c = (1 + a * g23 ** 2 + b * g13 ** 2 - 2 * g12 * g13 * g23) / (a * b - g12 ** 2)
    return np.array([[a, g12, g13], [g12, b, g23], [g13, g23, c]])

def F(G, S):
    vals = []
    Gi = np.linalg.inv(G)
    for be in S:
        tf = theta(FCC, be)
        vals.append(math.log(theta(G, be)) - math.log(tf))
        vals.append(math.log(theta(Gi, be)) - math.log(tf))
    return max(vals)

if __name__ == '__main__':
    print('det mcc', np.linalg.det(MCC), 'det fcc', np.linalg.det(FCC))
    for S in ([1.327152], [1.2, 1.327152, 1.5], list(np.linspace(1, 3, 21))):
        print('S', np.round(S, 4)[:5], '... F(mcc)=%.6e F(fcc)=%.6e F(bcc)=%.6e' % (
            F(MCC, S), F(FCC, S), F(np.linalg.inv(FCC), S)))
    # local minimisation of F_S over the 5 params by Nelder-Mead from mcc-like reduced Gram
    # reduce mcc: sort, sign-normalise
    print('theta_FCC(1.327)=', theta(FCC, 1.327152))
