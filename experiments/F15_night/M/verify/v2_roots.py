# V2: independent B2 computation for lattices with roots (n0 = 1). Float64 Dirichlet inverse (pure Python floats)
# (the producer used exact scaled integers), verifier's own coefficients (vlib), own checkpoint grid and own fit.
# Also: exact Fraction inverse for n <= NEX to bound the float error, and comparison with the producer's checkpoints.
# Usage: python v2_roots.py NAME X [plant]
import sys, os, math, json
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import tau, sigma_k, niemeier, e8

H = {'A1^24': 2, 'A2^12': 3, 'A3^8': 4, 'D24': 46}
name, X = sys.argv[1], int(float(sys.argv[2]))
plant = len(sys.argv) > 3
a = e8(X) if name == 'E8' else niemeier(H[name], X)
a1 = a[1]
b = [float(Fraction(x, a1)) for x in a]  # correctly rounded b(n) = a(n)/a(1)
if plant:            # planted fault: change one coefficient by one part in 1e6
    b[7] *= 1 + 1e-6
m = [0.0] * (X + 1); m[1] = 1.0
for k in range(1, X // 2 + 1):
    mk = m[k]
    if mk == 0.0:
        continue
    j = 2
    for kd in range(2 * k, X + 1, k):
        m[kd] -= b[j] * mk
        j += 1
# exact check on small n
NEX = 3000
me = [Fraction(0)] * (NEX + 1); me[1] = Fraction(1)
bf = [Fraction(x, a1) for x in a[:NEX + 1]]
for n in range(2, NEX + 1):
    s = Fraction(0)
    d = 2
    while d * d <= n:
        if n % d == 0:
            s += bf[d] * me[n // d]
            if d * d != n:
                s += bf[n // d] * me[d]
        d += 1
    s += bf[n] * me[1]
    me[n] = -s
relerr = max(abs(float(me[n]) - m[n]) / max(abs(float(me[n])), 1e-300) for n in range(2, NEX + 1) if me[n] != 0)
zeros_exact = sum(1 for n in range(1, NEX + 1) if me[n] == 0)
S = [0.0] * (X + 1)
acc = 0.0
for n in range(1, X + 1):
    acc += abs(m[n]); S[n] = acc
out = {'name': name, 'X': X, 'plant': plant, 'relerr_float_vs_exact_n<=3000': relerr, 'zeros_exact_n<=3000': zeros_exact}
# producer comparison at the producer's checkpoints
pf = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'b2_%s_%d.json' % (name, X))
if os.path.exists(pf):
    pr = json.load(open(pf))
    out['max_rel_diff_vs_producer_S'] = max(abs(S[int(n)] - s) / s for n, s, *_ in pr['checkpoints'])
# own fit: 200 log-spaced points per decade
def fit(x0, x1, ppd=200):
    j0, j1 = math.log10(x0), math.log10(x1)
    xs = sorted(set(int(round(10 ** (j0 + (j1 - j0) * i / ppd))) for i in range(ppd + 1)))
    u = [math.log(x) for x in xs]; v = [math.log(S[x]) for x in xs]
    mu = sum(u) / len(u); mv = sum(v) / len(v)
    return sum((p - mu) * (q - mv) for p, q in zip(u, v)) / sum((p - mu) ** 2 for p in u)
out['fit_last_decade'] = fit(X / 10, X)
out['fit_prev_decade'] = fit(X / 100, X / 10)
out['fit_half1'] = fit(X / 10, X / 10 ** 0.5)
out['fit_half2'] = fit(X / 10 ** 0.5, X)
out['secant_last_decade'] = math.log(S[X] / S[X // 10]) / math.log(10)
print(json.dumps(out))
