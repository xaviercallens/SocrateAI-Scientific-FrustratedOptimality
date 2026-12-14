"""Hessian of theta at a Narain point in boost coordinates x -> exp(eps X) x, X = [[0,T],[T^T,0]], T in R^{c x c}:
q(eps) = x^T exp(2 eps X) x, so  d2 theta = sum e^{-pi b q} [ (pi b)^2 (4 pL^T T pR)^2 - 4 pi b (|T^T pL|^2 + |T pR|^2) ].
Compared with (i) finite differences of the analytic gradient in the (G,B) chart (inertia only) and
(ii) the closed coset formula lambda(b) = (16 b / c^2) sum_k f_k'(b) (b f_k'(b) + (c/2) f_k(b))."""
import numpy as np, json, itertools
from narain import *
BETAS = (1, 1.25, 1.5, 2, 3, 4, 6)

def pLpR(G, B, V):
    c = len(G); E = np.linalg.cholesky(G).T          # G = E^T E
    m, n = V[:, :c], V[:, c:]
    u = np.linalg.solve(E.T, (m - n @ B.T).T).T; w = n @ E.T
    return (u + w)/np.sqrt(2), (u - w)/np.sqrt(2)

def hess_boost(G, B, beta, tol=1e-17):
    M = M_of(G, B); d = len(M); c = d//2
    R2 = HERMITE[d] + -np.log(tol)/(np.pi*beta)
    N = np.floor(np.sqrt(R2*np.diag(np.linalg.inv(M))) + 1e-9).astype(int)
    V = box(N); pL, pR = pLpR(G, B, V)
    q = (pL**2).sum(1) + (pR**2).sum(1)
    assert np.abs(q - np.einsum('ij,ij->i', V @ M, V)).max() < 1e-9
    assert np.abs((pL**2).sum(1) - (pR**2).sum(1) - 2*(V[:, :c]*V[:, c:]).sum(1)).max() < 1e-9
    w = np.exp(-np.pi*beta*q); w[q > R2] = 0
    A = np.einsum('ia,ib->iab', pL, pR).reshape(len(V), c*c)          # pL_a pR_b
    H = 16*(np.pi*beta)**2 * (A*w[:, None]).T @ A
    SL = (pL*w[:, None]).T @ pL; SR = (pR*w[:, None]).T @ pR
    I = np.eye(c)
    H -= 4*np.pi*beta*(np.einsum('ac,bd->abcd', SL, I) + np.einsum('ac,bd->abcd', I, SR)).reshape(c*c, c*c)
    grad = 4*(-np.pi*beta)*(A*w[:, None]).sum(0)
    return H, grad, w.sum() - 1

def coset_f(C, beta, N=9):
    """f_k and f_k' for all cosets of the root lattice (Gram C) in its dual: glue vectors = columns of C^-1."""
    c = len(C); Ci = np.linalg.inv(C)
    g = np.meshgrid(*[np.arange(-N, N+1)]*c, indexing='ij'); Z = np.stack([a.ravel() for a in g], 1).astype(float)
    reps = {}
    for z in itertools.product(range(int(round(np.linalg.det(C)))), repeat=c):
        y = Ci @ np.array(z, float); y = y - np.floor(y + 1e-9)
        reps[tuple(np.round(y, 6))] = y
    res = []
    for y in reps.values():
        X = Z + y; q = np.einsum('ij,ij->i', X @ C, X); e = np.exp(-np.pi*beta*q)
        res.append((e.sum(), -np.pi*(q*e).sum()))
    return res

def lam_closed(C, beta):
    c = len(C)
    return 16*beta/c**2*sum(fp*(beta*fp + c/2*f) for f, fp in coset_f(C, beta))

out = {}
for c in (2, 3):
    C = cartan_A(c); G, B = lambda_point(C); p0 = pack(G, B); rows = {}
    for b in BETAS:
        H, g, thm1 = hess_boost(G, B, b)
        ev = np.linalg.eigvalsh(H)
        # FD Hessian in the (G,B) chart from the analytic gradient
        n = len(p0); Hp = np.zeros((n, n)); h = 1e-4
        for k in range(n):
            e = np.zeros(n); e[k] = h
            Hp[:, k] = (f_and_grad(p0+e, c, b)[1] - f_and_grad(p0-e, c, b)[1])/(2*h)
        Hp = (Hp + Hp.T)/2; evp = np.linalg.eigvalsh(Hp)
        lc = lam_closed(C, b)
        rows[str(b)] = dict(theta_minus_1=thm1, boost_grad_inf=float(np.abs(g).max()),
                            boost_eig_min=float(ev.min()), boost_eig_max=float(ev.max()),
                            boost_eig_over_thm1=float(ev.min()/thm1),
                            closed_lambda=float(lc), rel_spread_eigs=float((ev.max()-ev.min())/abs(ev).max()),
                            rel_closed_vs_boost=float(abs(lc-ev.mean())/abs(lc)),
                            chart_eigs_over_thm1=[float(x/thm1) for x in evp])
    out[f'c{c}'] = rows
print(json.dumps(out, indent=1)); json.dump(out, open('it03_hessian.json', 'w'), indent=1)
