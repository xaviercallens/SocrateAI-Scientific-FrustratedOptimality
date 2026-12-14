import json, sys, numpy as np
from narain import *
d = json.load(open(sys.argv[1])); c = d['c']
for b, r in d['results'].items():
    for e in r['below']:
        p = np.array(e['p']); G, B = unpack(p, c); M = M_of(G, B); beta = float(b)
        print('beta', b, 'start', e['start'], 'f', e['f'], 'rel_gap', e['rel_gap'], 'gnorm_rel', e['gnorm_rel'], 'nit', e['nit'])
        print(' p', p, '\n cond(M)', np.linalg.cond(M), 'shells', shells(lll_gram(M).T @ M @ lll_gram(M), 2.05)[:3])
        U = lll_gram(M); Mr = U.T @ M @ U
        for tol in (1e-17, 1e-20):
            print('  tol', tol, 'raw-reduced theta-1:', theta(Mr, beta, minus1=True, tol=tol), ' ref:', theta(M_of(*lambda_point(cartan_A(c))), beta, minus1=True, tol=tol))
