"""F47: Madelung constants of cuprite and perovskite against the literature (tier X computation, tier L sources).
Sources: Robles-Navarro & Schwerdtfeger, arXiv:2612.10574 (RS26), eqs. (147), (157), (159), which themselves quote
L. Glasser, Inorg. Chem. 51 (2012) 2420-2424 for the scaled values 4.4424752098 (Cu2O) and 24.7549360566794 (BaBiO3).
Two independent routes, both with EpsteinLib 0.6.2:
  (A) RS26's own formulas, cube side a = 1, fractional coordinates, M = (R0/(aN)) [sum_i q_i^2 Z_0 + 2 sum_{i<j} q_i q_j Z(x_j-x_i)];
  (B) our charge sums Z_X(s) (integer coordinates x4 for cuprite, x2 for perovskite), continued to s = 1/2, converted to
      on-site potentials V_i and recombined into RS26's bracket.
Our perovskite (A +2 at the corners, B +4 at the body centres, O -2 on the edges) is RS26's BaBiO3 with formal charges.
Run: <epsteinlib env>/python -I madelung_check.py. Exit 1 on failure."""
import sys, numpy as np, epsteinlib as E
I3 = np.eye(3); z3 = np.zeros(3); r3 = np.sqrt(3)
Z = lambda x: E.epstein_zeta(1.0, I3, np.array(x, float), z3).real          # Z_3(1; I3, x, 0), route A
S = lambda s, A, v: E.epstein_zeta(2 * s, A, -np.array(v, float), z3).real  # sum over A Z^3 + v of |x|^-2s, route B
ok = True
def chk(name, got, ref, tol):
    global ok; d = abs(got - ref); good = d < tol; ok &= good
    print("%-34s %+.16f   reference %+.16f   diff %.1e %s" % (name, got, ref, d, "PASS" if good else "FAIL"))

# --- route A: RS26's formulas
Z0 = Z((0, 0, 0))
M_cup = (r3 / 24) * (12 * Z0 + 8 * Z((.5, .5, .5)) - 32 * Z((.25, .25, .25)) + 12 * Z((0, .5, .5)))   # eq. (157)
M_per = (1 / 10) * (32 * Z0 + 16 * Z((.5, .5, .5)) - 48 * Z((0, .5, 0)))                              # eq. (159)
chk("RS26 (157) M_Cu2O", M_cup, -2.9616501398926314, 1e-13)
chk("  x(-3/2), Glasser 2012", -1.5 * M_cup, 4.4424752098, 1e-9)
chk("  x(-5/2), Glasser 2012 (BaBiO3)", -2.5 * M_per, 24.7549360566794, 1e-9)
# RS26 eq. (159) prints +9.90197442267176; the sign must be negative for the stated -5/2 scaling to give Glasser's
# +24.7549360566794, and RS26 itself states M < 0 for a bound neutral structure (after eq. 147). Reported as a typo.
chk("RS26 (159) M_BaBiO3, sign corrected", M_per, -9.90197442267176, 1e-13)

# --- route B: from our own charge sums
A4 = 4 * np.eye(3); A2 = 2 * np.eye(3)
cup = lambda s: 2 * (S(s, A4, (0, 0, 0)) + S(s, A4, (2, 2, 2))) - sum(S(s, A4, v) for v in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3)))
def per(s, o):
    t = 0.0
    for v in [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]:
        w = {0: 2, 3: 4, 2: -2}.get(((v[0] + o[0]) % 2) + ((v[1] + o[1]) % 2) + ((v[2] + o[2]) % 2), 0)
        if w: t += w * S(s, A2, v)
    return t
# perovskite: our coordinates are x2, so V_i = 2 * Z(1/2); our weights are the signed charges
VBa, VBi, VO = 2 * per(.5, (0, 0, 0)), 2 * per(.5, (1, 1, 1)), 2 * per(.5, (1, 1, 0))
chk("ours -> M_BaBiO3 (route B)", (2 * VBa + 4 * VBi - 6 * VO) / 10, M_per, 1e-12)
# cuprite: coordinates x4 and our weights are MINUS the signed charges (O +2 stands for the real -2)
V_O = -4 * cup(.5)
Vcu = lambda v: -4 * (2 * (S(.5, A4, tuple(np.array((0, 0, 0)) - v)) + S(.5, A4, tuple(np.array((2, 2, 2)) - v)))
                      - sum(S(.5, A4, tuple(np.array(w) - v)) for w in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3))))
V_Cu = Vcu(np.array((1, 1, 1)))   # Vcu already returns the signed-charge potential at that site (negative at a cation)
chk("ours -> M_Cu2O (route B)", (r3 / 24) * (2 * (-2) * V_O + 4 * (1) * V_Cu), M_cup, 1e-12)
print("Madelung check", "ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
