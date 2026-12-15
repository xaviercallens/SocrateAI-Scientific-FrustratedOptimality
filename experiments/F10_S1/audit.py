"""audit.py -- independent consistency audit of a cert_s1 output (Arb).  The nominal claim of a run is
Phi >= Phi* + delta on its root box (fault is a planted bug and is NOT part of the claim).  For every mcc representative
p* (reps.json) inside the root box, Phi(p*) = Phi* exactly (it is mcc), so a completed run with delta > 0 contradicts
an attained value: FAULT DETECTED.  Also: for open-box samples, report float-free Arb upper bounds of Phi at the centre
(Phi_trunc + tail) and flag any value < Phi* - 1e-9 (kill criterion K1).
usage: python -I audit.py out.json"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cert_s1 as C
from flint import arb

out = json.load(open(sys.argv[1])); cfg = out['config']
C.setup_worker(cfg)
delta = cfg.get('delta', 0.0)
claim = C.CFG['phistar'] + arb(delta)
lo, hi = cfg['root_lo'], cfg['root_hi']
reps = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reps.json')))
inbox = [r for r in reps if all(lo[j] <= r['p'][j] <= hi[j] for j in range(5))]
contra = out['coverage_exact'] and delta > 0 and len(inbox) > 0
print('run complete:', out['coverage_exact'], ' nominal delta', delta, ' fault', cfg.get('fault', 0), ' mcc reps in root box:', len(inbox))
print('contradiction with attained value Phi(p*) = Phi* < claim:', contra, '-> FAULT DETECTED' if contra else '')


def phi_upper(p):
    pa = [arb(x) for x in p]
    Gj, Ij, _ = C.forms(pa, True)
    sel = [(s, m) for z, m in C.CFG['pool'] for s in (0, 1)]
    lP, _ = C.lse_point([x.v for x in Gj], [x.v for x in Ij], sel)
    St, _ = C.tail_bounds((Gj, Ij))
    if St is None:
        return None
    S = lP.exp() + St
    return S.log()


k1 = 0; below_claim = 0; n = 0
for b in out.get('open_sample', []):
    c = [(b[0][j] + b[1][j]) / 2 for j in range(5)]
    if not (c[0] * c[1] - c[2] ** 2 > 0):
        continue
    u = phi_upper(c)
    if u is None:
        continue
    n += 1
    if u < C.CFG['phistar'] - arb(1e-9):
        k1 += 1; print('K1 candidate (Phi below Phi*):', c, u)
    if u < claim:
        below_claim += 1
print('open-box centres checked: %d; with Phi < nominal claim: %d; K1 (Phi < Phi* - 1e-9): %d' % (n, below_claim, k1))
