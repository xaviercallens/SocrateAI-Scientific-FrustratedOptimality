#!/usr/bin/env python3
"""Certified guard for the S3 channel of conductor 23 (python-flint / Arb ball arithmetic; no zero table imported).
Written with AI assistance (Claude, Anthropic). CC BY 4.0.

Object.  f = eta(z) eta(23 z) = sum a(n) q^n, weight 1, level 23;  Lambda(s) = (sqrt(23)/(2 pi))^s Gamma(s) L(s, f).
With c = 2 pi/sqrt(23), phi(y) = sum a(n) e^(-c n y) = f(i y/sqrt(23)) and phi(1/y) = y phi(y) (from eta(-1/z) = sqrt(z/i) eta(z)):
   F(z) := Lambda(1/2 + z) = int_0^oo W(x) 2 cosh(z x) dx,   W(x) = phi(e^x) e^(x/2),
so F is entire, even, real on both axes, and  F(z) = sum_k C_k z^(2k),  C_k = (2/(2k)!) int_0^oo W(x) x^(2k) dx.

What is certified.  (1) balls for C_0..C_K (rigorous quadrature on [0, X] + two explicit tail bounds) and a bound for
sum_{k>K} |C_k| R^(2k);  (2) the number of zeros of F in |Re z| <= 1, |Im z| <= T by the argument principle;
(3) the sign changes of t -> F(it).  If (2) = 2 x (3), every zero in the box is on the line and simple.
Bounds used (y >= 1, x >= 0):  |a(n)| <= 2 sqrt(n) <= 2n (a(n) is a signed count of pairs of generalised pentagonal
numbers (u, v) with u + 23 v = n - 1; v determines u, and there are at most 1 + (1 + sqrt(1 + 24 n/23))/3 <= 2 sqrt(n) values of v) ;  |phi(y)| <= 4 e^(-c y) ;  e^x >= 1 + x + x^2/2.
Usage: s3_23_guard.py T [STEP] [MUTANT] [K]   (MUTANT: "" | drop_a2 | wrong_sign_C1 | skip_top)    exit code 0 only if every check holds (with a mutant: only if it is detected)."""
import sys, json, time
from fractions import Fraction as Q
from flint import arb, acb, acb_poly, ctx
ctx.prec = 400
def up(x):
    """A float that is >= the arb x (float() rounds to nearest, so a factor is added), for use as a radius."""
    f = float(x.upper()); return f*(1 + 1e-9) + 5e-324
def zball(x): return x*arb(0, 1)                       # the real ball [-x, x], exact in Arb (no float underflow)
T = Q(sys.argv[1]); STEP = Q(sys.argv[2]) if len(sys.argv) > 2 else Q(1, 16); MUT = sys.argv[3] if len(sys.argv) > 3 else ""
A = Q(1); M = 200; K = int(sys.argv[4]) if len(sys.argv) > 4 else 330; X = 7
R = arb(int(T*T + 2)).sqrt() + 1                      # every evaluation point has |z| <= R - 1/2
def coeffs(N):
    pent = [0]*N; k = 0
    while True:
        hit = False
        for e in (k*(3*k-1)//2, k*(3*k+1)//2):
            if e < N: pent[e] = (-1)**k; hit = True
        if not hit: break
        k += 1
    r = [0]*N
    for i, x in enumerate(pent):
        if x:
            for j, y in enumerate(pent):
                if i + 23*j >= N: break
                if y: r[i + 23*j] += x*y
    return [0] + r[:N-1]
AC = coeffs(M + 1); assert AC[1:9] == [1, -1, -1, 0, 0, 1, 0, 1] and len(AC) == M + 1
C = 2*arb.pi()/arb(23).sqrt()
res = {"T": str(T), "A": str(A), "M": M, "K": K, "X": X, "prec": ctx.prec, "mutant": MUT}; fails = []
def check(name, ok, detail):
    res[name] = {"ok": bool(ok), "detail": detail}; print(("PASS " if ok else "FAIL ") + name + " : " + detail, flush=True)
    if not ok: fails.append(name)
t0 = time.time()
# ---- (1) the coefficients C_k
acm = list(AC)
if MUT == "drop_a2": acm[2] = 0                        # mutant: one coefficient of the form removed in the moment path only
APOL = acb_poly(acm)
def Wf(x): return APOL((-C*x.exp()).exp())*(x/2).exp()
def fact(n): return arb(n).fac() if hasattr(arb(n), "fac") else arb(n + 1).gamma()
eX = arb(X).exp(); qc = (-C).exp()
Ck = []; worst_rel = 0.0
for k in range(K + 1):
    I = acb.integral(lambda x, an, k=k: Wf(x)*x**(2*k), 0, X, rel_tol=arb(2)**(-260), abs_tol=arb(2)**(-3000))
    f2k = arb(2*k + 1).gamma()
    main = 2*I.real/f2k
    tail_x = 8*(arb(X)/2).exp()*(-C*eX).exp()*arb(X)**(2*k)/(C*eX - arb(1)/2 - arb(2*k)/X)/f2k      # x > X, with |phi| <= 4 e^(-c y)
    tail_n = 4*(M + 1)/(1 - qc)**2*(-C*(M + 1)).exp()/(C*(M + 1) - arb(1)/2)**(2*k + 1)                 # n > M, with e^x >= 1 + x
    assert (C*eX - arb(1)/2 - arb(2*k)/X) > 0
    c = main + zball(tail_x + tail_n + abs(2*I.imag/f2k))
    if MUT == "wrong_sign_C1" and k == 1: c = -c
    Ck.append(c)
u = R*R/(2*C); D = 4*(-C).exp()*arb.pi().sqrt()*(2/C).sqrt()
assert (1 - u/(K + 2)) > 0
STAIL = D*u**(K + 1)/arb(K + 2).gamma()/(1 - u/(K + 2))                                                # sum_{k>K} |C_k| R^(2k)
assert R > 5                                          # the control boxes K3, K4 and the K1 points lie in |z| <= 4.1
ST = up(STAIL); TB = acb(zball(STAIL), zball(STAIL))
res["series_tail_bound"] = ST; res["seconds_coefficients"] = round(time.time() - t0)
print(f"coefficients: K = {K}, C_0 = {Ck[0].str(25)}, C_1 = {Ck[1].str(25)}, series tail <= {ST:.3e}, {res['seconds_coefficients']} s", flush=True)
pc = []
for c in Ck: pc += [c, 0]
P = acb_poly(pc)
def F(z): return P(z) + TB
# ---- K1 : three representations agree
XS = [None] + [C*n for n in range(1, M + 1)]; LX = [None] + [x.log() for x in XS[1:]]
GT = 12/C*(-C*(M + 1)).exp()/(1 - qc)       # n > M: |a(n)| <= 2 sqrt(n), x^(-sigma) Gamma(sigma, x) <= 5 e^(-x)/x for sigma <= 3, x >= 1
def Lam(s, eps=1):
    """sum a(n) [ x^(-s) Gamma(s, x) + eps x^(s-1) Gamma(1-s, x) ], x = c n ; thin s only, -2 <= Re s <= 3."""
    tot = acb(0)
    for n in range(1, M + 1):
        if AC[n]:
            x = acb(XS[n]); tot += AC[n]*((-s*LX[n]).exp()*x.gamma_upper(s) + eps*((s - 1)*LX[n]).exp()*x.gamma_upper(1 - s))
    return tot + acb(zball(GT), zball(GT))
def dirichlet(s, N=60000):
    ac = coeffs(N); tot = acb(0)
    for n in range(1, N):
        if ac[n]: tot += ac[n]*(-s*arb(n).log()).exp()
    sg = s.real; tl = 2*arb(N - 1)**(arb(3)/2 - sg)/(sg - arb(3)/2)      # sum_{n >= N} 2 sqrt(n) n^(-sigma) <= int_{N-1}^oo
    return (arb(23).sqrt()/(2*arb.pi()))**s*s.gamma()*(tot + acb(zball(tl), zball(tl)))
def rel(a, b):
    assert abs(b) > 0; return up(abs(a - b)/abs(b))
def rel_low(a, b):
    assert abs(b) > 0; return float((abs(a - b)/abs(b)).lower())*(1 - 1e-9)
TA = arb(T.numerator)/T.denominator
pts = [acb(0), acb(0, 3), acb(1, 0), acb(arb(1)/2, TA), acb(1, TA), acb(0, TA), acb(arb(-3)/4, 2)]
d_pl = max(rel(F(z), Lam(z + acb(1)/2)) for z in pts)
check("K1a power series F equals the incomplete-gamma formula at 7 points of the box", d_pl < 1e-20, f"largest relative difference bound {d_pl:.2e}")
dpts = [acb(3), acb(3, 3), acb(3, -7)]
d_ld = max(rel(Lam(s), dirichlet(s)) for s in dpts); d_m = min(rel_low(Lam(s, -1), dirichlet(s)) for s in dpts)
check("K1b incomplete-gamma formula equals the Dirichlet series at Re s = 3 (3 points; Dirichlet tail included)", d_ld < 1e-5, f"{d_ld:.2e}")
check("K1c the same test rejects the wrong sign of the functional equation", d_m > 1e-2, f"certified lower bound of the relative difference, smallest over the 3 points: {d_m:.2e}")
# ---- argument principle
EV = [0]
def cpt(p): return acb(arb(p[0].numerator)/p[0].denominator, arb(p[1].numerator)/p[1].denominator)
def seg_arg(g, a, b, depth=0):
    """Change of arg along the segment a -> b. g(m) returns the polynomial w -> G(m + w) and an additive error ball.
    If G(segment)/G(a) lies in the open right half-plane, the change is Arg(G(b)/G(a))."""
    EV[0] += 1; m = ((a[0] + b[0])/2, (a[1] + b[1])/2); q, eb = g(cpt(m))
    ha = cpt(((a[0] - b[0])/2, (a[1] - b[1])/2)); box = acb(zball(abs(ha.real)), zball(abs(ha.imag)))
    ga = q(ha) + eb; gb = q(-ha) + eb; img = (q(box) + eb)/ga
    if img.real > 0:
        return (gb/ga).arg()
    if depth > 30: raise RuntimeError(f"segment not resolved near {m}")
    return seg_arg(g, a, m, depth + 1) + seg_arg(g, m, b, depth + 1)
def path_arg(g, pts, step):
    tot = arb(0)
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))/step) + 1)
        for k in range(n):
            tot += seg_arg(g, (a[0] + (b[0] - a[0])*k/n, a[1] + (b[1] - a[1])*k/n), (a[0] + (b[0] - a[0])*(k + 1)/n, a[1] + (b[1] - a[1])*(k + 1)/n))
    return tot
def gF(m): return P(acb_poly([m, 1])), TB
quarter = path_arg(gF, [(A, Q(0)), (A, T)] + ([] if MUT == "skip_top" else [(Q(0), T)]), STEP)   # mutant: top edge left out
NZb = 2*quarter/arb.pi()          # full rectangle = 4 x quarter path (F even, F(conj z) = conj F(z)); zeros = 4 quarter / (2 pi)
uz = NZb.unique_fmpz()
check("argument principle: zeros of F in |Re z| <= 1, |Im z| <= T is a certified integer", uz is not None, f"4 x quarter-contour change / 2 pi = {NZb.str(15)} ; segments {EV[0]}")
NZ = int(uz) if uz is not None else None; res["zeros_in_box"] = NZ
def box_turns(g, x1, x2, t, step): return path_arg(g, [(x1, -t), (x2, -t), (x2, t), (x1, t), (x1, -t)], step)/(2*arb.pi())
wneg = box_turns(gF, Q(3, 4), Q(5, 4), Q(3), STEP)
check("K3 negative control: box 3/4 <= Re z <= 5/4, |Im z| <= 3 (Re s > 1) has winding 0", wneg.unique_fmpz() == 0, wneg.str(8))
pl = acb(arb(3)/10, arb(17)/5)
def gPl(m):
    q, eb = gF(m); lin = acb_poly([m - pl, 1]); return q*lin, eb*acb(arb(0, 8), arb(0, 8))   # |z - pl| <= 7.5 in the control box
w1 = box_turns(gPl, Q(1, 8), Q(5, 8), Q(4), STEP); w0 = box_turns(gF, Q(1, 8), Q(5, 8), Q(4), STEP)
check("K4 a zero planted at 0.3 + 3.4 i is counted (box 1/8 <= Re z <= 5/8, |Im z| <= 4)", w1.unique_fmpz() == 1 and w0.unique_fmpz() == 0, f"with {w1.str(6)}, without {w0.str(6)}")
# ---- zeros on the line
def sgn(t):
    v = F(acb(0, arb(t.numerator)/t.denominator)).real
    return 1 if v > 0 else (-1 if v < 0 else 0)
g = Q(1, 20); ts = [g*k for k in range(int(T/g) + 1)]; sg = [sgn(t) for t in ts]; und = [str(t) for t, s in zip(ts, sg) if s == 0]
br = []
for (t1, s1), (t2, s2) in zip(zip(ts, sg), zip(ts[1:], sg[1:])):
    if s1*s2 < 0:
        a, b = t1, t2
        for _ in range(30):
            m = (a + b)/2; sm = sgn(m)
            if sm == 0: break
            if sm == s1: a = m
            else: b = m
        br.append((str(a), str(b), float(a), float(b)))
res["sign_changes"] = len(br); res["brackets"] = br
check("every grid sign of F(it) is decided (grid 1/20, 0 <= t <= T) and F(0) > 0", not und and sg[0] == 1, f"{len(ts)} points, undecided {und[:3]}, F(0) = {F(acb(0)).real.str(20)}")
check("all zeros in the box are on the line and simple: 2 x (sign changes on 0 < t <= T) = zeros in the box", NZ is not None and 2*len(br) == NZ, f"sign changes {len(br)}, zeros in box {NZ}")
print("zero ordinates, certified brackets:", ", ".join(f"({a:.8f}, {b:.8f})" for _, _, a, b in br))
res["seconds"] = round(time.time() - t0); res["fails"] = fails; print(json.dumps(res))
EXPECT = {"drop_a2": "K1a", "wrong_sign_C1": "K1a", "skip_top": "argument principle"}
if MUT:   # detected only if the check that is meant to see this mutant fails
    hit = [f for f in fails if f.startswith(EXPECT[MUT])]; print("mutant", MUT, "detected by:", hit); sys.exit(0 if hit else 1)
sys.exit(1 if fails else 0)
