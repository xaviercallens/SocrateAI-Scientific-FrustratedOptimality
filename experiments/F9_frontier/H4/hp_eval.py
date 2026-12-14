"""High-precision (mpmath, 60 digits) re-evaluation of theta_M(beta) - 1 at the points reported 'below' by a multistart
file. The float chart value is unreliable when cond(M) is large (cancellation in U^T M U). Tier X (no tail enclosure,
terms below 1e-40 relative dropped) but free of the float64 cancellation.
Run: /mnt/data/xdev-cache/venv-arb/bin/python -I hp_eval.py file.json [...]"""
import sys, json, itertools
from mpmath import mp, mpf, matrix, exp, pi, log, sqrt, floor, nint
mp.dps = 60

def M_from_p(p, c):
    L = matrix(c, c); k = 0
    for i in range(c):
        for j in range(i+1):
            L[i, j] = exp(mpf(p[k])) if i == j else mpf(p[k]); k += 1
    B = matrix(c, c)
    for i in range(c):
        for j in range(i+1, c):
            B[i, j] = mpf(p[k]); B[j, i] = -mpf(p[k]); k += 1
    G = L*L.T; Gi = G**-1
    M = matrix(2*c, 2*c)
    blocks = [[Gi, -Gi*B], [B*Gi, G - B*Gi*B]]
    for a in range(2):
        for b in range(2):
            for i in range(c):
                for j in range(c): M[a*c+i, b*c+j] = blocks[a][b][i, j]
    return M

def lll(M, delta=mpf('0.99')):
    n = M.rows; U = matrix(n, n)
    for i in range(n): U[i, i] = 1
    def gso(A):
        mu = matrix(n, n); Bs = [mpf(0)]*n
        for i in range(n):
            mu[i, i] = 1
            for j in range(i):
                mu[i, j] = (A[i, j] - sum(mu[i, k]*mu[j, k]*Bs[k] for k in range(j)))/Bs[j]
            Bs[i] = A[i, i] - sum(mu[i, k]**2*Bs[k] for k in range(i))
        return mu, Bs
    A = M.copy(); mu, Bs = gso(A); k = 1; it = 0
    while k < n and it < 5000:
        it += 1
        for j in range(k-1, -1, -1):
            r = nint(mu[k, j])
            if r != 0:
                for i in range(n): U[i, k] -= r*U[i, j]
                A = U.T*M*U; mu, Bs = gso(A)
        if Bs[k] >= (delta - mu[k, k-1]**2)*Bs[k-1]: k += 1
        else:
            for i in range(n): U[i, k], U[i, k-1] = U[i, k-1], U[i, k]
            A = U.T*M*U; mu, Bs = gso(A); k = max(k-1, 1)
    return U.T*M*U

def theta_m1(Mr, beta, tol=mpf(10)**-40, gamma=mpf('1.7')):
    n = Mr.rows; R2 = gamma + -log(tol)/(pi*beta); Mi = Mr**-1
    N = [int(floor(sqrt(R2*Mi[i, i]))) for i in range(n)]
    s = mpf(0); qmin = None; A = [[Mr[i, j] for j in range(n)] for i in range(n)]
    for v in itertools.product(*[range(-k, k+1) for k in N]):
        if not any(v): continue
        q = sum(A[i][j]*v[i]*v[j] for i in range(n) for j in range(n))
        if q <= R2:
            s += exp(-pi*beta*q); qmin = q if qmin is None or q < qmin else qmin
    return s, qmin

def ref_point(c):
    C = [[2 if i == j else (-1 if abs(i-j) == 1 else 0) for j in range(c)] for i in range(c)]
    M = matrix(2*c, 2*c); G = matrix(c, c); B = matrix(c, c)
    for i in range(c):
        for j in range(c):
            G[i, j] = mpf(C[i][j])/2
            B[i, j] = mpf(C[i][j])/2 if i < j else (-mpf(C[i][j])/2 if i > j else 0)
    Gi = G**-1; blocks = [[Gi, -Gi*B], [B*Gi, G - B*Gi*B]]
    for a in range(2):
        for b in range(2):
            for i in range(c):
                for j in range(c): M[a*c+i, b*c+j] = blocks[a][b][i, j]
    return M

if __name__ == '__main__':
    out = []
    for fn in sys.argv[1:]:
        d = json.load(open(fn)); c = d['c']
        for b, r in d['results'].items():
            beta = mpf(b); ref, _ = theta_m1(ref_point(c), beta)
            for e in r['below']:
                Mr = lll(M_from_p(e['p'], c)); val, qmin = theta_m1(Mr, beta)
                rec = dict(file=fn, beta=b, start=e['start'], float_f=e['f'], float_rel_gap=e['rel_gap'], hp_theta_minus_1=mp.nstr(val, 25),
                           hp_ref=mp.nstr(ref, 25), hp_rel_gap=mp.nstr((ref - val)/ref, 8), hp_min_norm=mp.nstr(qmin, 12),
                           below_ref_in_hp=bool(val < ref))
                print(rec, flush=True); out.append(rec)
    json.dump(out, open('hp_eval_' + sys.argv[1].replace('.json', '') + '.json', 'w'), indent=1)
