import numpy as np, json
from narain import *
rng = np.random.default_rng(1)
out = {}
# isoduality: M^-1 = J M J, J = [[0,I],[I,0]] in GL(2c,Z); det M = 1; theta reflection
for c in (1, 2, 3):
    worst = 0; worstdet = 0; worstrefl = 0
    J = np.block([[np.zeros((c, c)), np.eye(c)], [np.eye(c), np.zeros((c, c))]])
    for t in range(20):
        p = rng.normal(0, 0.3, c*(c+1)//2 + c*(c-1)//2)
        M = Mp(p, c)
        worst = max(worst, np.abs(np.linalg.inv(M) - J @ M @ J).max())
        worstdet = max(worstdet, abs(np.linalg.det(M) - 1))
        for beta in (0.6, 1.7):
            a = theta(M, beta); b = beta**(-c)*theta(M, 1/beta)
            worstrefl = max(worstrefl, abs(a-b)/a)
    out[f'c{c}'] = dict(max_abs_Minv_minus_JMJ=worst, max_abs_det_minus_1=worstdet, max_rel_reflection_defect=worstrefl)
for c, name in ((2, 'A2'), (3, 'A3')):
    G, B = lambda_point(cartan_A(c)); M = M_of(G, B)
    out['Lambda_'+name] = dict(G=G.tolist(), B=B.tolist(), shells=shells(M)[:5],
                               theta={str(b): theta(M, b) for b in (1, 1.25, 1.5, 2, 3, 4, 6)})
# independent formula: theta_Lambda(A2)(beta) = f0^2 + 2 f1^2 with f_k coset theta series of A2 (roots norm 2)
def cosets_A2(beta, N=12):
    a = np.arange(-N, N+1); X, Y = np.meshgrid(a, a)
    res = []
    for sh in (0, 1/3.):
        x = X + sh; y = Y + sh   # coordinates in simple roots; weight coset = (1/3,1/3)+... -> use Gram C
        q = 2*x*x - 2*x*y + 2*y*y if sh == 0 else None
        res.append(q)
    return res
def fA2(beta, k, N=14):
    a = np.arange(-N, N+1); X, Y = np.meshgrid(a, a)
    # fundamental weight w1 = (2/3) a1 + (1/3) a2
    x = X + k*2/3.; y = Y + k*1/3.
    return np.exp(-np.pi*beta*(2*x*x - 2*x*y + 2*y*y)).sum()
chk = {}
for b in (1, 2, 6):
    chk[str(b)] = fA2(b, 0)**2 + 2*fA2(b, 1)**2 - out['Lambda_A2']['theta'][str(b)]
out['coset_formula_minus_direct_A2'] = chk
print(json.dumps(out, indent=1)); json.dump(out, open('it01_build.json', 'w'), indent=1)
