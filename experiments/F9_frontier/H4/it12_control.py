"""it12 (Tier X): preregistered control of HYPOTHESES.md H4. Restricted to B = 0 and G = r^2 I (c = 2), the minimiser of
theta_M(beta) over r must be r = 1 at every tested beta (there theta = [theta3(beta/r^2) theta3(beta r^2)]^2, symmetric
under r -> 1/r). Also checks that the restricted minimum lies ABOVE Lambda(A_2) (so the control is not the global optimum)
and an independent closed form via theta3.
Run: taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-jax-uv/bin/python it12_control.py"""
import json, time, numpy as np
from scipy.optimize import minimize_scalar
from narain import theta, M_of, lambda_point, cartan_A
BETAS = (1, 1.25, 1.5, 2, 3, 4, 6)
def th3m1(b): n = np.arange(1, 61); return 2*np.exp(-np.pi*b*n*n).sum()   # theta3 - 1, no cancellation
def f(logr, b):
    r2 = np.exp(2*logr)
    return theta(M_of(r2*np.eye(2), np.zeros((2, 2))), b, minus1=True)
out = {}; t0 = time.time()
for b in BETAS:
    ref = theta(M_of(*lambda_point(cartan_A(2))), b, minus1=True)
    grid = np.linspace(np.log(0.3), np.log(1/0.3), 241); vals = [f(x, b) for x in grid]
    i = int(np.argmin(vals))
    r = minimize_scalar(lambda x: f(x, b), bracket=(grid[max(i-1, 0)], grid[i], grid[min(i+1, 240)]), tol=1e-12)
    s_ = th3m1(b); closed = 4*s_ + 6*s_**2 + 4*s_**3 + s_**4   # (1+s)^4 - 1 expanded (fix after the first run: direct th3^4 - 1 cancels at beta >= 4)
    out[str(b)] = dict(argmin_r=float(np.exp(r.x)), abs_log_argmin=float(abs(r.x)), min_theta_minus_1=float(r.fun),
                       closed_form_at_r1=float(closed), rel_diff_closed=float(abs(f(0.0, b)/closed - 1)),
                       grid_argmin_r=float(np.exp(grid[i])), restricted_min_over_A2_minus_1=float(r.fun/ref - 1))
    print(b, out[str(b)], flush=True)
ok = all(v['abs_log_argmin'] < 1e-4 and v['rel_diff_closed'] < 1e-12 and v['restricted_min_over_A2_minus_1'] > 0 for v in out.values())
out['control_passed'] = bool(ok); out['seconds'] = time.time() - t0
print('control_passed', ok)
json.dump(out, open('it12_control.json', 'w'), indent=1)
