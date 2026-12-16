"""C4: score the frozen rule against the new 16-point Rust ground-state solve.
Frozen rule and all constants are copied, not re-derived (see FROZEN_RULE.md). No fitting here.
Run with the Arb venv (python-flint not needed, pure numpy/math) under the compute discipline:
    taskset -c 2,3 nice -n 10 python3 -I score.py
"""
import json, math, sys, os
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'F12_tropical', 'H1'))
from common import arcN, arcNs  # frozen, unchanged source

# Frozen Gamma (copied from F12-H1 it08_partc.py, not re-derived)
r2 = 2 ** 0.5
p_ = 2 * r2 - 8 / 3
f2 = 12 * r2 - 16
m0 = (1 + r2) / 2
GAMMA = (1 + f2 / p_ ** 2) / m0
assert abs(GAMMA - 31.556349186103986) < 1e-12, GAMMA

T = np.linspace(1, 2 ** 0.5, 2_000_001)
N, Ns = arcN(T), arcNs(T)


def solve(f):
    s = np.sign(f)
    k = np.where(s[:-1] * s[1:] <= 0)[0]
    if len(k) == 0:
        return None  # no sign change: rule inapplicable on the grid
    if len(k) > 1:
        return ('multiple', [float(T[i]) for i in k])
    return float(T[k[0]])


def bct_ca(g):
    """Exact copy of it08_partc.py's bct(): c/a of a BCT gram matrix (3x3 flat list)."""
    d = [g[0], g[4], g[8]]
    o = sorted([abs(g[1]), abs(g[2]), abs(g[5])])
    dm = sum(d) / 3
    b = o[1]
    C = 4 * b
    A = 2 * (dm - b)
    return math.sqrt(C / A)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'scratch/c4_out.jsonl'
    recs = [json.loads(l) for l in open(path)]
    rows = []
    skipped = []
    for r in recs:
        a, u = r['a'], r['u']
        ph0 = r['phases'][0]  # ground state (sorted ascending V)
        if ph0['name'] != 'other':
            skipped.append((a, u, ph0['name']))
            continue
        ca_found = bct_ca(ph0['gram'])
        rhs = math.log(u) / (math.pi * a - GAMMA)
        pred = solve((Ns - N) - rhs)
        if pred is None or not isinstance(pred, float):
            skipped.append((a, u, f'rule inapplicable: {pred}'))
            continue
        err = pred - ca_found
        relerr = abs(err) / ca_found
        rows.append((a, u, ca_found, pred, err, relerr))

    print('| a | u | c/a (Rust, ground state) | c/a (frozen rule) | error | relative error |')
    print('|---|---|---|---|---|---|')
    for a, u, ca, pred, err, rel in rows:
        print(f'| {a:g} | {u:g} | {ca:.6f} | {pred:.6f} | {err:+.6f} | {rel:.5f} |')
    if skipped:
        print('\nSkipped (not a valid test of the rule):')
        for a, u, why in skipped:
            print(f'  a={a}, u={u}: {why}')

    if rows:
        rel = np.array([x[5] for x in rows])
        absr = np.array([abs(x[4]) for x in rows])
        imax = int(np.argmax(rel))
        print(f'\nn valid test points: {len(rows)} / {len(recs)}')
        print(f'max relative error in c/a: {rel.max():.6f} at a={rows[imax][0]}, u={rows[imax][1]}')
        print(f'max absolute error in c/a: {absr.max():.6f}')
        print(f'baseline (original fit residual): 0.0011 (absolute, at a=40, 0.5<=u<=2: 3e-5)')
        print(f'KILL (prereg C4): max relative error > 0.01 -> {"TRIGGERED" if rel.max() > 0.01 else "not triggered"}')


if __name__ == '__main__':
    main()
