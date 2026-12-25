#!/usr/bin/env python3
"""Controls of the WENG6 evaluator (weng6_arb.py). Written with AI assistance (Claude Code).
K1 the product formula for theta_r against a direct sum over lattice points;
K2 the inversion theta_r(1/tau) = tau^(3/2) theta_{sqrt2/r}(tau) (the duality the evaluator relies on);
K3 Lambda_r(s) by the rotated quadrature against a direct sum of incomplete gamma functions, for single lattices;
K4 a mutant of K3 (dual lattice taken as BCT(r) instead of BCT(sqrt2/r)) must fail.
Exit code 1 if a control does not behave as stated. Usage: controls.py"""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, acb, ctx
import weng6_arb as W

fails = []
def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}  {detail}", flush=True)
    if not ok: fails.append(name)

S = W.Setup({"prec": 300, "NQ": 700, "delta_num": 35, "delta_den": 100, "xmax": 200})
pi = arb.pi()
def norms(r, cut):
    """Squared norms (with multiplicity) of the non-zero points of BCT(r), covolume 1, up to cut."""
    al = (arb(2) / r) ** (arb(2) / 3); out = {}
    K = 20
    for i, j, k in itertools.product(range(-K, K + 1), repeat=3):
        if (i, j, k) == (0, 0, 0): continue
        key = ((2 * i + k) ** 2 + (2 * j + k) ** 2, k * k)
        out[key] = out.get(key, 0) + 1
    res = []
    for (m, kk), c in out.items():
        n = al * (arb(m) + r * r * kk) / 4
        if float(n.mid()) <= cut: res.append((n, c))
    return res
def theta_direct(r, tau):
    return 1 + sum(c * (-pi * tau * n).exp() for n, c in norms(r, 60))
for r in (arb(9) / 10, arb(1), arb(17) / 10):
    tau = acb(arb(11) / 10, arb(3) / 10)
    a = W.theta_point(r, pi * tau, 1.1); b = theta_direct(r, tau)
    check("K1 product formula", abs(a - b) < arb(10) ** -60, f"r = {float(r.mid())}: |difference| = {float(abs(a - b).mid()):.2e}")
sq2 = arb(2).sqrt()
for r in (arb(9) / 10, arb(1), 1 / sq2):
    tau = acb(arb(8) / 10, arb(5) / 10); it = 1 / tau
    a = W.theta_point(r, pi * it, float(it.real.mid())); b = tau ** (arb(3) / 2) * W.theta_point(sq2 / r, pi * tau, 0.8)
    check("K2 inversion", abs(a - b) < arb(10) ** -60, f"r = {float(r.mid()):.4f}: |difference| = {float(abs(a - b).mid()):.2e}")
def lam_quad(r, s, rdual):
    g = W.theta_vec(S, r); hd = W.theta_vec(S, rdual)
    A1 = sum(S.WU[k] * (s * S.U[k]).exp() * (g[k] - 1) for k in range(S.NQ))
    A2 = sum(S.WU[k] * ((arb(3) / 2 - s) * S.U[k]).exp() * (hd[k] - 1).conjugate() for k in range(S.NQ))
    rot = acb(0, -3 * S.phi / 2).exp()
    return (acb(0, 1) * S.phi * s).exp() * (A1 + rot * A2 + rot / (s - arb(3) / 2) - 1 / s)
def lam_direct(r, s):
    tot = acb(0)
    for n, c in norms(r, 70): x = acb(pi * n); tot += c * x.gamma_upper(s) * x ** (-s)
    s2 = arb(3) / 2 - s
    for n, c in norms(sq2 / r, 70): x = acb(pi * n); tot += c * x.gamma_upper(s2) * x ** (-s2)
    return tot + 1 / (s - arb(3) / 2) - 1 / s
for r in (arb(1), arb(9) / 10):
    for s in (acb(arb(3) / 4, 12), acb(arb(19) / 10, arb(224) / 10), acb(arb(-4) / 10, arb(333) / 10)):
        a = lam_quad(r, s, sq2 / r); b = lam_direct(r, s); rel = float((abs(a - b) / abs(b)).mid())
        check("K3 quadrature against incomplete gamma", rel < 1e-25, f"r = {float(r.mid())}, s = {float(s.real.mid())} + {float(s.imag.mid())} i: |Lambda| = {float(abs(b).mid()):.3e}, relative gap {rel:.2e}")
s = acb(arb(19) / 10, arb(224) / 10); r = arb(9) / 10
a = lam_quad(r, s, r); b = lam_direct(r, s); rel = float((abs(a - b) / abs(b)).mid())
check("K4 mutant (wrong dual) is detected", rel > 1e-6, f"relative gap {rel:.2e}")
print("CONTROLS:", "ALL AS STATED" if not fails else f"FAILED {fails}"); sys.exit(1 if fails else 0)
