"""H4 Narain: Tier X (float64) tools. theta_M(beta) = sum_{v in Z^{2c}} exp(-pi beta v^T M v)."""
import numpy as np, itertools

def M_of(G, B):
    Gi = np.linalg.inv(G)
    return np.block([[Gi, -Gi @ B], [B @ Gi, G - B @ Gi @ B]])

def cartan_A(c):
    C = 2*np.eye(c)
    for i in range(c-1):
        C[i, i+1] = C[i+1, i] = -1
    return C

def lambda_point(C):
    """Narain lattice of a simply-laced root lattice: G = C/2, B_ij = C_ij/2 (i<j), antisymmetric."""
    c = len(C); G = C/2.0; B = np.zeros((c, c))
    for i in range(c):
        for j in range(i+1, c):
            B[i, j] = C[i, j]/2.0; B[j, i] = -C[i, j]/2.0
    return G, B

_box_cache = {}
def box(N):
    key = tuple(N)
    if key not in _box_cache:
        if len(_box_cache) > 40: _box_cache.clear()
        g = np.meshgrid(*[np.arange(-n, n+1) for n in N], indexing='ij')
        _box_cache[key] = np.stack([a.ravel() for a in g], axis=1).astype(np.float64)
    return _box_cache[key]

HERMITE = {2: 1.1547005383792517, 4: 1.4142135623730951, 6: 1.6653663553112086}
def theta(M, beta, grad=False, tol=1e-17, cap=4_000_000, minus1=False):
    """theta_M(beta) (or theta - 1 summed without the origin if minus1, to keep RELATIVE accuracy in theta - 1).
    Cut: q <= R2 = gamma_d + log(1/tol)/(pi beta), gamma_d >= minimal norm (Hermite), so dropped terms are
    below tol relative to the leading term (Tier X: no tail enclosure). Box |v_i| <= sqrt(R2 (M^-1)_ii) contains q <= R2.
    Also returns S = sum e^{-pi beta q} v v^T if grad."""
    d = len(M)
    R2 = HERMITE.get(d, 2.0) + -np.log(tol)/(np.pi*beta)
    Mi = np.linalg.inv(M)
    N = np.floor(np.sqrt(R2*np.diag(Mi)) + 1e-9).astype(int)
    if np.prod(2.0*N+1) > cap:
        return (np.inf, None) if grad else np.inf
    V = box(N)
    q = np.einsum('ij,ij->i', V @ M, V)
    w = np.exp(-np.pi*beta*q); w[q > R2] = 0.0
    if minus1: w[q < 1e-12] = 0.0
    th = w.sum()
    if not grad: return th
    return th, (V*w[:, None]).T @ V

def unpack(p, c):
    """p -> (G,B): G = L L^T, L lower triangular with exp diagonal; B strictly upper entries."""
    L = np.zeros((c, c)); k = 0
    for i in range(c):
        for j in range(i+1):
            L[i, j] = np.exp(p[k]) if i == j else p[k]; k += 1
    B = np.zeros((c, c))
    for i in range(c):
        for j in range(i+1, c):
            B[i, j] = p[k]; B[j, i] = -p[k]; k += 1
    return L @ L.T, B

def pack(G, B):
    c = len(G); L = np.linalg.cholesky(G); p = []
    for i in range(c):
        for j in range(i+1):
            p.append(np.log(L[i, j]) if i == j else L[i, j])
    for i in range(c):
        for j in range(i+1, c):
            p.append(B[i, j])
    return np.array(p)

def Mp(p, c):
    return M_of(*unpack(p, c))

def f_and_grad(p, c, beta, tol=1e-17):
    """theta - 1 and its gradient in the parameters p."""
    M = Mp(p, c)
    th, S = theta(M, beta, grad=True, tol=tol, minus1=True)
    if not np.isfinite(th): return 1e6, np.zeros_like(p)
    g = np.zeros_like(p); h = 1e-6
    for k in range(len(p)):
        e = np.zeros_like(p); e[k] = h
        dM = (Mp(p+e, c) - Mp(p-e, c))/(2*h)
        g[k] = -np.pi*beta*np.sum(S*dM)
    return th, g

def shells(M, R2=2.6):
    Mi = np.linalg.inv(M)
    N = np.floor(np.sqrt(R2*np.diag(Mi)) + 1e-9).astype(int)
    V = box(N); q = np.einsum('ij,ij->i', V @ M, V)
    q = np.round(q[(q > 1e-9) & (q <= R2)], 6)
    u, n = np.unique(q, return_counts=True)
    return list(zip(u.tolist(), n.tolist()))

# ---------- LLL-reduced evaluation (added in iteration 4: the raw box is far too large away from reduced charts) ----
def lll_gram(M, delta=0.99):
    """Float LLL on a Gram matrix. Returns unimodular integer U (columns = new basis) with U^T M U reduced."""
    n = len(M); U = np.eye(n); A = M.copy()
    def gso(A):
        mu = np.eye(n); Bs = np.zeros(n)
        for i in range(n):
            for j in range(i):
                mu[i, j] = (A[i, j] - sum(mu[i, k]*mu[j, k]*Bs[k] for k in range(j)))/Bs[j]
            Bs[i] = A[i, i] - sum(mu[i, k]**2*Bs[k] for k in range(i))
        return mu, Bs
    k = 1; it = 0
    mu, Bs = gso(A)
    while k < n and it < 2000:
        it += 1
        for j in range(k-1, -1, -1):
            r = np.rint(mu[k, j])
            if r != 0:
                U[:, k] -= r*U[:, j]; A = U.T @ M @ U; mu, Bs = gso(A)
        if Bs[k] >= (delta - mu[k, k-1]**2)*Bs[k-1]:
            k += 1
        else:
            U[:, [k-1, k]] = U[:, [k, k-1]]; A = U.T @ M @ U; mu, Bs = gso(A); k = max(k-1, 1)
    return U

_red = dict(U=None, n0=None)
def _count(Mr, R2):
    d = np.diag(np.linalg.inv(Mr)) if np.all(np.isfinite(Mr)) and abs(np.linalg.det(Mr)) > 1e-12 else None
    if d is None or not np.all(np.isfinite(d)) or d.min() <= 0 or d.max() > 1e12: return np.zeros(len(Mr), int), np.inf
    N = np.floor(np.sqrt(R2*np.diag(np.linalg.inv(Mr))) + 1e-9).astype(int)
    return N, float(np.prod(2.0*N+1))

def theta_red(M, beta, grad=False, tol=1e-17, cap=3_000_000, minus1=True):
    d = len(M); R2 = HERMITE.get(d, 2.0) + -np.log(tol)/(np.pi*beta)
    if not np.all(np.isfinite(M)) or np.linalg.cond(M) > 1e9:
        return (np.inf, None) if grad else np.inf
    U = _red['U']
    if U is None or U.shape != M.shape: U = np.eye(d); _red['n0'] = None
    Mr = U.T @ M @ U; N, cnt = _count(Mr, R2)
    if _red['n0'] is None or cnt > 1.3*_red['n0']:
        U = lll_gram(M); Mr = U.T @ M @ U; N, cnt = _count(Mr, R2); _red['U'] = U; _red['n0'] = cnt
    if not (cnt <= cap) or not np.all(np.isfinite(Mr)) or np.linalg.cond(M) > 1e9:
        # guard added after the it9 crash: numerically singular M (cond > 1e9) is treated as out of range
        return (np.inf, None) if grad else np.inf
    V = box(N)
    q = np.einsum('ij,ij->i', V @ Mr, V)
    w = np.exp(-np.pi*beta*q); w[q > R2] = 0.0
    if minus1: w[q < 1e-12] = 0.0
    th = w.sum()
    if not grad: return th
    S = (V*w[:, None]).T @ V
    return th, U @ S @ U.T

def f_and_grad_red(p, c, beta, tol=1e-17):
    M = Mp(p, c)
    if not np.all(np.isfinite(M)): return 1e6, np.zeros_like(p)
    th, S = theta_red(M, beta, grad=True, tol=tol)
    if not np.isfinite(th): return 1e6, np.zeros_like(p)
    g = np.zeros_like(p); h = 1e-6
    for k in range(len(p)):
        e = np.zeros_like(p); e[k] = h
        g[k] = -np.pi*beta*np.sum(S*(Mp(p+e, c) - Mp(p-e, c)))/(2*h)
    return th, g
