# F14-B2 fit (Tier X): growth exponent of S(x) = sum_{lambda <= x} |m(lambda)| by least squares of log S on log x
# over the last decade [X/10, X] of log-spaced checkpoints; stability = the same fit on the previous decade
# [X/100, X/10] and on the two half-decades of the last decade. Error = |exponent - (d/2 + phi)|, phi from F9-H1 [B].
import sys, os, json, math, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import H, SIGMA_BRACKET
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scratch')

def target(name):
    if name == 'E8':
        return 4.0
    lo, hi = SIGMA_BRACKET[H[name]]
    return (float(lo) + float(hi)) / 2

def slope(pts, x0, x1):
    q = [(math.log(n), math.log(S)) for n, S, *_ in pts if x0 <= n <= x1 and S > 0]
    k = len(q); mx = sum(u for u, _ in q) / k; my = sum(v for _, v in q) / k
    return sum((u - mx) * (v - my) for u, v in q) / sum((u - mx) ** 2 for u, _ in q), k

files = sys.argv[1:] or sorted(glob.glob(os.path.join(D, 'b2_*.json')))
print('%-8s %9s %9s | %8s %8s %8s %8s | %9s %8s' % ('lattice', 'X', 'target', 'last dec', 'prev dec', '1st half', '2nd half', 'error', 'stable?'))
for fn in files:
    r = json.load(open(fn)); X = r['X']; pts = r['checkpoints']; t = target(r['name'])
    sl, k = slope(pts, X / 10, X); sp, _ = slope(pts, X / 100, X / 10)
    h1, _ = slope(pts, X / 10, X / math.sqrt(10)); h2, _ = slope(pts, X / math.sqrt(10), X)
    stable = max(sl, h1, h2) - min(sl, h1, h2) < 0.05
    print('%-8s %9d %9.5f | %8.4f %8.4f %8.4f %8.4f | %9.4f %8s' % (r['name'], X, t, sl, sp, h1, h2, abs(sl - t), stable))
