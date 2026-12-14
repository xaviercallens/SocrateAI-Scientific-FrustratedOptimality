"""it11 (Tier X, float64/mpmath-free): sign of the Hessian scalar lambda_R(beta) of theta at the Narain point Lambda(R)
for the simply-laced simple root lattices R of rank <= 8, from closed coset theta series:
  A_n : f_k = int_0^1 [sum_z e^{-pi b (z - k/N)^2 + 2 pi i z phi}]^N e^{-2 pi i k phi} dphi  (N = n+1; trapezoid, exact up to aliasing)
  D_n : (th3^n + th4^n)/2, (th3^n - th4^n)/2, th2^n/2, th2^n/2
  E_6 : phi0^3 + 2 phi1^3, 3 phi0 phi1^2 (x2)   (phi_k = A_2 cosets);   E_7 : A7[0]+A7[4], A7[2]+A7[6];   E_8 : E4.
lambda_R(b) = (16 b / c^2) sum_k f_k' (b f_k' + (c/2) f_k). Derivatives: 4th-order central differences in b.
By the Schur argument (RESULT.md, Prop. 2) the Hessian is lambda_R(b) * Id: lambda > 0 strict local min, < 0 strict local max."""
import numpy as np, json
def th3(b): n = np.arange(-40, 41); return np.exp(-np.pi*b*n*n).sum()
def th4(b): n = np.arange(-40, 41); return ((-1.0)**n*np.exp(-np.pi*b*n*n)).sum()
def th2(b): n = np.arange(-40, 40) + .5; return np.exp(-np.pi*b*n*n).sum()
def A_cosets(n, b, P=256):
    N = n+1; z = np.arange(-40, 41); phi = np.arange(P)/P; out = []
    for k in range(N):
        t = (np.exp(-np.pi*b*(z - k/N)**2)[None, :]*np.exp(2j*np.pi*np.outer(phi, z))).sum(1)
        out.append(float(np.real((t**N*np.exp(-2j*np.pi*k*phi)).mean())))
    return out
def cosets(R, b):
    t, n = R[0], int(R[1:])
    if t == 'A': return A_cosets(n, b)
    if t == 'D': return [(th3(b)**n + th4(b)**n)/2, (th3(b)**n - th4(b)**n)/2, th2(b)**n/2, th2(b)**n/2]
    if R == 'E6': p = A_cosets(2, b); return [p[0]**3 + 2*p[1]**3, 3*p[0]*p[1]**2, 3*p[0]*p[1]**2]
    if R == 'E7': a = A_cosets(7, b); return [a[0] + a[4], a[2] + a[6]]
    if R == 'E8': return [(th2(b)**8 + th3(b)**8 + th4(b)**8)/2]
def lam(R, b):
    c = int(R[1:]); h = 1e-3*b
    f = np.array(cosets(R, b))
    fp = (-np.array(cosets(R, b+2*h)) + 8*np.array(cosets(R, b+h)) - 8*np.array(cosets(R, b-h)) + np.array(cosets(R, b-2*h)))/(12*h)
    return 16*b/c**2*float((fp*(b*fp + c/2*f)).sum()), float((f**2).sum())
out = {}
ARB = {'A1': {1: 4.472626801336600910189885, 2: 0.9911420709628557991994558}, 'A2': {1: 2.28847232763226558401793046367, 2: 0.220117189448859264197110802671},
       'A3': {1: 1.380863, 2: 0.0748094524989149018120407712577}, 'D4': {2: 0.015918635}, 'E8': {1: -2.1192455985065577848, 2: -0.010499382298925830129}}
chk = {R: {b: abs(lam(R, b)[0]/v - 1) for b, v in d.items()} for R, d in ARB.items()}
out['crosscheck_rel_diff_vs_arb'] = chk; print('crosscheck vs Arb', chk)
grid = np.exp(np.linspace(0, np.log(4), 57))   # beta <= 4 only: beyond, f_0 - 1 ~ e^{-2 pi beta} falls under the float64 noise of the trapezoid sum (a first run to beta = 8 gave spurious sign flips near 7.7 for A5)
for R in ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'D4', 'D5', 'D6', 'D7', 'D8', 'E6', 'E7', 'E8']:
    vals = [lam(R, b)[0] for b in grid]; sg = np.sign(vals); roots = []
    for i in range(len(grid)-1):
        if sg[i] != sg[i+1]:
            lo, hi = grid[i], grid[i+1]
            for _ in range(50):
                mid = (lo+hi)/2
                if np.sign(lam(R, mid)[0]) == sg[i]: lo = mid
                else: hi = mid
            roots.append(float((lo+hi)/2))
    out[R] = dict(lam_at_1=vals[0], lam_at_2=lam(R, 2.0)[0], theta_at_1=lam(R, 1.0)[1], sign_at_1=int(sg[0]), sign_at_4=int(sg[-1]), sign_changes_in_1_4=roots)
    print(R, out[R], flush=True)
json.dump(out, open('it11_ade_screen.json', 'w'), indent=1)
