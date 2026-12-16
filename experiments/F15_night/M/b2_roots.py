# F14-B2, Tier X test, lattices with a(1) != 0 (n0 = 1): E8, A1^24, A2^12, A3^8, D24.
# Moebius of frustration m_L = Dirichlet inverse of b(n) = a(n)/a(1) (1/Z_L = a(1)^-1 sum m(n) n^-s).
# Exact: M(n) = a(1)^Omega(n) m(n) is an integer (each ordered factorisation has at most Omega(n) factors), with
#   M(1) = 1,  M(n) = - sum_{d | n, d > 1} a(d) a(1)^(Omega(d)-1) M(n/d).
# Then S(x) = sum_{n <= x} |m(n)| (float of exact ratios; [X]) at log-spaced checkpoints, written to scratch/.
# Usage: python b2_roots.py NAME X
import sys, os, math, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import niemeier_coeffs, e8_coeffs, sigma_k_table, tau_table, H, sieve_spf

name, X = sys.argv[1], int(float(sys.argv[2]))
t0 = time.time()
if name == 'E8':
    a = e8_coeffs(X)
else:
    a = niemeier_coeffs(H[name], X)
a1 = a[1]
spf = sieve_spf(X)
Om = [0] * (X + 1)
for n in range(2, X + 1):
    Om[n] = Om[n // spf[n]] + 1
A = [0] * (X + 1)
for d in range(2, X + 1):
    A[d] = a[d] * a1 ** (Om[d] - 1)
del a
t1 = time.time()
M = [0] * (X + 1)
M[1] = 1
for k in range(1, X // 2 + 1):
    Mk = M[k]
    if Mk == 0:
        continue
    lim = X // k
    kd = k
    for d in range(2, lim + 1):
        kd += k
        M[kd] -= A[d] * Mk
t2 = time.time()
# checks: exact recurrence at a few n by direct divisor sum
for n in [2, 6, 12, 360, X - (X % 720) if X >= 720 else 6]:
    s = sum(A[d] * M[n // d] for d in range(2, n + 1) if n % d == 0)
    assert s + M[n] == 0, n
p1 = a1
cps = sorted(set(int(round(10 ** (j / 40))) for j in range(0, int(40 * math.log10(X)) + 1)) | {X})
S = 0.0; out = []; j = 0; maxlog = -1e9; zeros = 0
for n in range(1, X + 1):
    Mn = M[n]
    if Mn == 0:
        zeros += 1
    else:
        v = abs(Mn) / (p1 ** Om[n])  # correctly rounded float of exact ratio
        S += v
        lv = math.log(v)
        if lv > maxlog:
            maxlog = lv
    if j < len(cps) and n == cps[j]:
        out.append((n, S, maxlog)); j += 1
t3 = time.time()
res = {'name': name, 'X': X, 'a1': a1, 'zeros_m': zeros, 'checkpoints': out,
       'time': {'coeffs': t1 - t0, 'inverse': t2 - t1, 'sums': t3 - t2},
       'm_first': [str(M[n]) + '/' + str(a1) + '^' + str(Om[n]) for n in range(1, 13)]}
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scratch'), exist_ok=True)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scratch', 'b2_%s_%d.json' % (name, X)), 'w') as f:
    json.dump(res, f)
print(name, X, 'times', res['time'], 'zeros of m:', zeros, 'S(X) = %.6e' % S)
