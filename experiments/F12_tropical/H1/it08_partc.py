"""it08: part (c). Compare the 28 BCT ground states of F11 RESULT_E section 4 (a, u, c/a) with the predictions (Tier X).
t = c/a, arc functions N(t), N*(t) (common.py), both with 8 minimal vectors for 1 < t < sqrt2 (kissing ratio 1).
 P_written : N - N* = log(u)/(pi a)                  (H1(c) exactly as written in HYPOTHESES.md)
 P_trop    : N* - N = log(u)/(pi a)                  (sign that follows from V = (theta_L - 1) + u (theta_L* - 1))
             kissing-number correction: log(8/8)/(pi a) = 0 on the open arc, so P_trop is also the 'kissing-corrected' one
 P_lin     : N* - N = log(u)/(pi a - Gamma), Gamma = (1 + f''/p^2)/m0 = 31.56  (POST HOC, it09: stationarity of the
             two-term energy on the arc, N*' e^{-pi a N*} u = -N' e^{-pi a N}, linearised at mcc; see RESULT.md)
 P_2shell  : minimiser on the arc of the two-term energy 8 e^{-pi a N(t)} + 8 u e^{-pi a N*(t)} (POST HOC, not linearised)
(v1 of this script had a column 'P_slope' whose root finder picked a spurious root near t = 1 where N' -> 0: discarded,
 output kept as it08_output_v1_buggy_slope_column.txt)"""
import numpy as np, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import arcN, arcNs
sys.path.insert(0, '/nonexistent')
def bct(g):
    d = [g[0], g[4], g[8]]; o = sorted([abs(g[1]), abs(g[2]), abs(g[5])]); dm = sum(d) / 3
    b = o[1]; C = 4 * b; A = 2 * (dm - b); return math.sqrt(C / A)
recs = [json.loads(l) for l in open(sys.argv[1])]
T = np.linspace(1, 2 ** .5, 2000001); N, Ns = arcN(T), arcNs(T)
dN = np.gradient(N, T); dNs = np.gradient(Ns, T)
def solve(f):          # f decreasing-sign-change function on the arc; returns root t or the end point
    s = np.sign(f); k = np.where(s[:-1] * s[1:] <= 0)[0]
    if len(k) == 0: return float(T[0] if abs(f[0]) < abs(f[-1]) else T[-1])
    return float(T[k[0]])
r2 = 2 ** .5; p = 2 * r2 - 8 / 3; f2 = 12 * r2 - 16; GAMMA = (1 + f2 / p ** 2) / ((1 + r2) / 2)
print('Gamma =', GAMMA, ' Gamma/pi =', GAMMA / math.pi)
rows = []
for r in recs:
    ph = [p for p in r['phases'] if p['hess_over_V'][0] > 1e-9 * abs(p['hess_over_V'][-1])]
    if not ph or ph[0]['name'] != 'other': continue
    a, u = r['a'], r['u']; t = bct(ph[0]['gram']); s = math.log(u) / (math.pi * a)
    tw = solve((N - Ns) - s); tt = solve((Ns - N) - s)
    ts = solve((Ns - N) - math.log(u) / (math.pi * a - GAMMA)) if math.pi * a > GAMMA else float('nan')
    E = 8 * np.exp(-math.pi * a * (N - N.min())) + 8 * u * np.exp(-math.pi * a * (Ns - N.min())); t2 = float(T[E.argmin()])
    rows.append((a, u, t, tw, tt, ts, t2, float(arcNs(t) - arcN(t)), s))
print('| a | u | c/a found (F11-E) | N* - N at the found lattice | log(u)/(pi a) | c/a P_written | c/a P_trop (= kissing-corrected) | c/a P_lin (post hoc) | c/a two-term arc minimiser | err written | err trop | err lin |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|')
for a, u, t, tw, tt, ts, t2, d, s in rows:
    print(f'| {a:g} | {u:g} | {t:.6f} | {d:+.6f} | {s:+.6f} | {tw:.6f} | {tt:.6f} | {ts:.6f} | {t2:.6f} | {tw-t:+.4f} | {tt-t:+.4f} | {ts-t:+.5f} |')
R = np.array(rows)
print('\nnumber of phases', len(rows))
for a in sorted(set(R[:, 0])):
    m = R[:, 0] == a
    print(f'a = {a:g}: n = {m.sum()}, max |err| written {abs(R[m,3]-R[m,2]).max():.4f}, trop {abs(R[m,4]-R[m,2]).max():.4f}, '
          f'lin {abs(R[m,5]-R[m,2]).max():.5f}, two-term {abs(R[m,6]-R[m,2]).max():.5f}')
m = (R[:, 0] == 40) & (R[:, 1] >= 0.5) & (R[:, 1] <= 2)
print(f'a = 40 restricted to 0.5 <= u <= 2: max |err| trop {abs(R[m,4]-R[m,2]).max():.4f}, lin {abs(R[m,5]-R[m,2]).max():.5f}')
print('sign test: sign(N* - N at found lattice) == sign(log u) for', int((np.sign(R[:, 7]) == np.sign(R[:, 8])).sum()), 'of', len(rows))
