import numpy as np, json
from narain import *
BETAS = (1, 1.25, 1.5, 2, 3, 4, 6)
out = {}
for c in (2, 3):
    p0 = pack(*lambda_point(cartan_A(c)))
    rows = {}
    for b in BETAS:
        th, g = f_and_grad(p0, c, b)
        rows[str(b)] = dict(theta_minus_1=th, grad_inf_norm=float(np.abs(g).max()), rel=float(np.abs(g).max()/th))
    out[f'c{c}'] = rows
# negative control: a generic point must have a non-zero gradient
p = pack(*lambda_point(cartan_A(2))) + 0.05
th, g = f_and_grad(p, 2, 1.0); out['neg_control_shifted_point_rel_grad'] = float(np.abs(g).max()/th)
print(json.dumps(out, indent=1)); json.dump(out, open('it02_gradient.json', 'w'), indent=1)
