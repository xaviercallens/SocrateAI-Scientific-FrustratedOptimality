"""open_check.py -- negative controls: fraction of open-box centres (open_sample of a cert_c output) whose float Phi lies
below the nominal claim Phi* + delta (a true obstruction: such boxes can never be closed by a sound certifier)."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_c import phi, PHISTAR
out = json.load(open(sys.argv[1])); delta = float(sys.argv[2])
c = [(np.array(b[0]) + np.array(b[1])) / 2 for b in out['open_sample']]
v = [phi(x) for x in c]
below = sum(1 for x in v if x is not None and x < PHISTAR + delta)
print('open boxes %d, sampled centres %d, centres with Phi < Phi* + %g: %d; min Phi - Phi* over centres %.3e' % (
    out['open_boxes'], len(c), delta, below, min(x for x in v if x is not None) - PHISTAR))
