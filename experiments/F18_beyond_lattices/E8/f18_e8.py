"""F18e (PREREG "Round F18e"): f18_e7b.py with the direction grid moved to phi = pi/2 + j/1000, j = 0, 5, ..., 80
   (the side where the extreme point of the value set lies), grid sigma = 1.1320..1.1326, C7 on both sides.
   --- F18d, second script (PREREG "Round F18d", addendum d.5): identical to f18_e7.py except control C7, which now
   includes a lower bound of the tail and is executed in the dry run.
   --- F18d (PREREG "Round F18d"): support-function criterion for the q = 5 function
   F(s) = (1 + 3*5^-s) zeta(s)/2 + L(s, chi)/2,  chi = (./5).

For Re s = sigma > 1:  F(s) = 0  <=>  Lambda(s) := sum_{p inert} g(p^-s) + g5(5^-s) = i*pi*(2k+1),
  g(z) = Log(1 - z) - Log(1 + z),   g5(w) = Log(1 - w) - Log(1 + 3w)      (principal logs; see PREREG d.1).
For a direction phi in (0, pi):  Re(e^{-i phi} Lambda(s)) <= R(sigma, phi) := sum_p h_p + h_5, with
  h_p(sigma, phi) = max_theta Re(e^{-i phi} g(p^-sigma e^{i theta})),  h_5 likewise with g5 and 5^-sigma,
while Re(e^{-i phi} * i*pi*(2k+1)) = (2k+1) pi sin(phi) >= pi sin(phi) for k >= 0 (k < 0: conjugate s).
Hence:  if  D(sigma0, phi) := pi sin(phi) - Rup(sigma0, phi) > 0  for one phi, F has no zero with Re s >= sigma0
(the sets of values shrink when sigma grows).  phi = pi/2 is the argument criterion of rounds b, c.

Rigorous upper bound Rup:
  p <= N inert and the 5-part: branch and bound on theta with  f(theta) <= f(m) + |f'(m)| d + B d^2 / 2  on
  [m - d, m + d],  B >= sup |f''|  (PREREG d.2);  the best f(m) found is a rigorous lower bound of the maximum.
  p > N:  h_p <= |g| <= 2 artanh(rho) <= 2 rho + (2/3) rho^3/(1 - rho^2), rho = p^-sigma, so
  sum_{p > N} h_p <= 2 (Pin(sigma) - sum_{inert p <= N} p^-sigma) + (2/3) N^(1 - 3 sigma) / ((3 sigma - 1)(1 - N^(-2 sigma))).
Pin (prime zeta function of the inert primes) as in E5/f18_e5.py.
Usage: python3 -I f18_e7.py <out.json> [--dry]     (--dry: controls only, no value in the metric range)
Exit code 2 and no verdict if a control fails (repro/prereg_guard.py).
"""
import sys, json, time, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
import flint
from flint import arb, acb, ctx, fmpq
ctx.prec = 200
t0 = time.time(); OUT = sys.argv[1]; DRY = "--dry" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
NS = 100000; N = 2000; K = 200; TOL = arb(10) ** -11
CHI = flint.dirichlet_char(5, 4)
sieve = bytearray([1]) * (NS + 1); sieve[0] = sieve[1] = 0
for i in range(2, int(NS ** 0.5) + 1):
    if sieve[i]: sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
INERT_ALL = [i for i in range(2, NS + 1) if sieve[i] and i % 5 in (2, 3)]
INERT = [p for p in INERT_ALL if p <= N]
def mobius(n):
    m = 1; d = 2
    while d * d <= n:
        if n % d == 0:
            n //= d
            if n % d == 0: return 0
            m = -m
        d += 1
    return -m if n > 1 else m
MU = [0] + [mobius(k) for k in range(1, K + 1)]
PI = arb.pi(); I = acb(0, 1)
ERR = arb(0, 6 * arb(2) ** (-(K + 1)))

def Lchi(x):
    v = acb(x).dirichlet_l(CHI)
    assert v.imag.contains(0)
    return v.real

def Pinert(a):
    assert a > 1
    P = arb(0); Pc = arb(0)
    for k in range(1, K + 1):
        if not MU[k]: continue
        z = (a * k).zeta()
        P += MU[k] * z.log() / k
        if k % 2: Pc += MU[k] * Lchi(a * k).log() / k
        else: Pc += MU[k] * (z * (1 - arb(5) ** (-(a * k)))).log() / k
    return ((P + ERR) - arb(5) ** (-a) - (Pc + ERR)) / 2

def up(x): return arb(x.upper())
def lo(x): return arb(x.lower())

def maxdir(kind, rho, phi):
    """Enclosure (lower, upper) of max_theta Re(e^{-i phi} G(rho e^{i theta})), G = g (kind 'in') or g5 (kind '5')."""
    rot = (-I * phi).exp()
    if kind == "in":
        B = 2 * rho / (1 - rho ** 2) + 4 * rho ** 3 / (1 - rho ** 2) ** 2
        def fd(th):
            z = rho * (I * th).exp()
            return (rot * ((1 - z).log() - (1 + z).log())).real, (rot * I * z * (-2 / (1 - z * z))).real
    else:
        assert 3 * rho < 1
        B = rho * (1 / (1 - rho) + 3 / (1 - 3 * rho)) + rho ** 2 * (1 / (1 - rho) ** 2 + 9 / (1 - 3 * rho) ** 2)
        def fd(th):
            w = rho * (I * th).exp()
            return (rot * ((1 - w).log() - (1 + 3 * w).log())).real, (rot * I * w * (-1 / (1 - w) - 3 / (1 + 3 * w))).real
    B = up(B)
    best = None; done = arb(-10); stack = [(k, 4) for k in range(16)]       # interval k at level j: theta in 2 pi [k, k+1] / 2^j
    while stack:
        k, j = stack.pop()
        m = 2 * PI * fmpq(2 * k + 1, 2 ** (j + 1)); d = up(PI / 2 ** j)
        f, f1 = fd(m)
        if best is None or lo(f) > best: best = lo(f)
        bound = up(f) + up(abs(f1)) * d + B * d * d / 2
        if bound > best + TOL and j < 60:
            stack.append((2 * k, j + 1)); stack.append((2 * k + 1, j + 1))
        else:
            done = up(done.max(bound))
    return best, up(done.max(best))

def Rpart(sig, phi):
    """(lower, upper) for sum_{inert p <= N} h_p + h_5."""
    L = arb(0); U = arb(0)
    for p in INERT:
        a, b = maxdir("in", arb(p) ** (-sig), phi); L += a; U += b
    a, b = maxdir("5", arb(5) ** (-sig), phi)
    return L + a, U + b

def tail(sig):
    main = 2 * (Pinert(sig) - sum(arb(p) ** (-sig) for p in INERT))
    return up(main) + up(fmpq(2, 3) * arb(N) ** (1 - 3 * sig) / ((3 * sig - 1) * (1 - arb(N) ** (-2 * sig))))

def tail_lower(sig):
    """sum_{p > N} h_p >= sum (2 rho - (2/3) rho^3/(1 - rho^2)): take theta with -2 z e^{-i phi} = 2 rho, g(z) = -2(z + z^3/3 + ...)."""
    main = 2 * (Pinert(sig) - sum(arb(p) ** (-sig) for p in INERT))
    return lo(main) - up(fmpq(2, 3) * arb(N) ** (1 - 3 * sig) / ((3 * sig - 1) * (1 - arb(N) ** (-2 * sig))))

G = Guard(); res = {}
G.pi_check(PI)
l1 = Lchi(arb(1)); ref = 2 * ((1 + arb(5).sqrt()) / 2).log() / arb(5).sqrt()
G.control("C1_character", abs(l1 - ref) < arb(10) ** -30, l1.str(25))
d3 = sum(arb(p) ** -3 for p in INERT_ALL); p3 = Pinert(arb(3))
G.control("C2_Pinert(3)", abs(p3 - d3) < arb(10) ** -9 and p3.rad() < arb(10) ** -25, p3.str(20))
s = acb(3, 2); w = acb(5) ** (-s); F1 = (1 + 3 * w) * s.zeta() / 2 + s.dirichlet_l(CHI) / 2
Lam = (1 - w).log() - (1 + 3 * w).log()
for p in INERT_ALL:
    z = acb(p) ** (-s); Lam += (1 - z).log() - (1 + z).log()
F2 = s.zeta() / 2 * (1 + 3 * w) * (1 + Lam.exp())
G.control("C4_factorisation_and_log", abs(F1 - F2) < arb(10) ** -8, abs(F1 - F2).str(5))
# C5: the assembled quantity against values computed beforehand by a different author from the definition only
ref = json.load(open(os.path.join(HERE, "..", "E7", "second_hand_values.json")))
G.control("C5_n_primes", ref["n_primes"] == len(INERT), {"script": len(INERT), "second_hand": ref["n_primes"]})
PHI = {"pi/2": PI / 2, "1.2": arb("1.2"), "0.9": arb("0.9")}
for pt in ref["points"]:
    a, b = Rpart(arb(pt["sigma"]), PHI[pt["phi"]])
    G.second_hand("C5_R(%s,%s)" % (pt["sigma"], pt["phi"]), a, b, pt["R"], arb(10) ** -8)
# C6: at phi = pi/2 the bound must reproduce the argument criterion of round c at sigma = 3 (A'(3) of E6)
a, b = Rpart(arb(3), PI / 2); t3 = tail(arb(3))
G.control("C6_matches_round_c_at_3", abs(b + t3 - arb("0.3621878911449593537366")) < arb(10) ** -8, (b + t3).str(20))
# C7 (non-vacuity): at sigma = 1.10 the criterion must fail for every phi of the search grid, using LOWER bounds of R
PHIJ = list(range(0, 81, 5))
PHIGRID = [PI / 2 + fmpq(j, 1000) for j in PHIJ]
C7GRID = [PI / 2 + fmpq(j, 100) for j in range(-40, 41, 8)]
worst = None; tl10 = tail_lower(arb("1.10"))
for ph in C7GRID:
    a, b = Rpart(arb("1.10"), ph); dd = PI * ph.sin() - a - tl10       # upper bound of D
    worst = dd if worst is None or dd > worst else worst
G.control("C7_fails_at_1.10", worst < 0, {"max_upper_bound_of_D": worst.str(10), "tail_lower": tl10.str(10), "tail_upper": tail(arb("1.10")).str(10)})
print(f"controls done [{time.time()-t0:.0f}s]", flush=True)
G.require()
res["controls"] = G.results
if DRY:
    print("dry run: controls only"); sys.exit(0)

grid = {}
for m in range(11320, 11327):
    label, (mm, sc) = Guard.grid_label(m, 10000); sig = arb(fmpq(mm, sc)); tl = tail(sig)
    bestD = None; bestphi = None
    for j, ph in enumerate(PHIGRID):
        a, b = Rpart(sig, ph); D = PI * ph.sin() - (b + tl)
        if bestD is None or D.mid() > bestD.mid(): bestD, bestphi = D, j
    grid[label] = {"best_phi": "pi/2 + %d/1000" % PHIJ[bestphi], "D": bestD.str(12), "certified": bool(bestD > 0),
                   "D_at_pi/2": None}
    a, b = Rpart(sig, PI / 2); grid[label]["D_at_pi/2"] = (PI - (b + tl)).str(12)
    print(f"sigma = {label}  best phi = pi/2 + {PHIJ[bestphi]}/1000  D = {bestD.str(12)}  certified: {bool(bestD > 0)}  (phi = pi/2: {grid[label]['D_at_pi/2']})", flush=True)
res["grid"] = grid
cert = sorted(k for k, v in grid.items() if v["certified"])
U = None
for k in sorted(grid):
    if all(grid[k2]["certified"] for k2 in grid if k2 >= k): U = k; break
res["U_support"] = U
res["verdicts"] = {"HH1_1.1323_certified": grid["1.1323"]["certified"],
                   "HH2_1.1322_not_certified": not grid["1.1322"]["certified"]}
print("U_support =", U); print("VERDICTS:", json.dumps(res["verdicts"])); print(f"total elapsed {time.time()-t0:.1f}s")
json.dump(res, open(OUT, "w"), indent=1)
