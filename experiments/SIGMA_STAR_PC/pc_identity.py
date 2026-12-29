"""P-C stage 0, P1: exact test of identity S (PREREG_PC0.md section 3) for all n <= N, with three false arms.
g = b * c computed by convolution (pc_coef.py); S predicts g from r3 of the squarefree part only.
Exit code 0 iff S holds everywhere and every false arm fails somewhere. Usage: python -I pc_identity.py [N]"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pc_coef import nacl_b, reduced_g, spf_table, r3_table, factor


def jacobi(a, n):
    assert n > 0 and n % 2 == 1
    a %= n; t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: t = -t
        a %= n
    return t if n == 1 else 0


def predict(n, spf, r3, mode):
    """mode: 'S', 'a' (J(m,k)), 'b' (factor 1 for u=4), 'c' (mu(k) omitted)"""
    f = factor(n, spf)
    e2 = f.pop(2, 0)
    m = k = 1; mu = 1
    for p, e in f.items():
        if e == 1: m *= p
        elif e == 2: k *= p; mu = -mu
        elif e == 3: m *= p; k *= p; mu = -mu
        else: return 0
    if mode == "c": mu = 1
    if e2 == 0:
        return -int(r3[m]) * mu * jacobi(m if mode == "a" else -m, k)
    if e2 == 2:
        return (1 if mode == "b" else 2) * int(r3[m]) * mu * jacobi(m if mode == "a" else -m, k)
    if e2 == 1:
        return int(r3[2 * m]) * mu * jacobi(2 * m if mode == "a" else -2 * m, k)
    return 0


N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
spf = spf_table(N); r3 = r3_table(N); b = nacl_b(N); g = reduced_g(b, spf)
res = {}
for mode in ("S", "a", "b", "c"):
    bad = [n for n in range(1, N + 1) if predict(n, spf, r3, mode) != g[n]]
    res[mode] = bad
    print("%s: mismatches %d%s" % (mode, len(bad), ("  first " + str(bad[:5])) if bad else ""))
nz = int(np.count_nonzero(g[1:]))
print("N %d, nonzero g: %d of %d (%.3f), nonzero b: %d" % (N, nz, N, nz / N, int(np.count_nonzero(b[1:]))))
ok = not res["S"] and all(res[x] for x in "abc")
print("P1", "HOLDS" if not res["S"] else "FAILS", "| false arms", "all fail (good)" if all(res[x] for x in "abc") else "SOME BLIND")
sys.exit(0 if ok else 1)
