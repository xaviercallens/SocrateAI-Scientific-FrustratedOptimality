"""Independent Arb check (verifier, not the producer's code) that each of the 51 disks of
LeechZeros51.boxes contains exactly one zero of Z(s) = sum a(n) n^-s, a(n) = a3(n)/3 by the sigma formula.
Z = (65520/691)(zeta(s)zeta(s-11) - L(Delta,s)); tau(n) from Jacobi's (prod(1-q^n))^3 to the 8th power,
cross-checked against 691*a3(n) = 3*65520*(sigma11(n)-tau(n)) for n <= NCHK. Tail of L(Delta) by Deligne
|tau(n)| <= d(n) n^(11/2) <= 2 n^6. Krawczyk on the square X = c +- r(1+i):
K = c - Y Z(c) + (1 - Y Z'(X))(X - c); K inside the open disk and |1 - Y Z'(X)| < 1 => exactly one zero in X
(hence at most one in the closed disk) and it lies in K (inside the open disk)."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'repro'))
import controls  # noqa: E402  (exact geometry: disjoint, Re s - r > 12)
from fractions import Fraction as F
from flint import fmpz_poly, arb, acb, acb_series, ctx
ctx.prec = 256
NT = 4000; NCHK = 400
# tau via (sum (-1)^k (2k+1) q^{k(k+1)/2})^8, times q
J = [0]*(NT+1); k = 0
while k*(k+1)//2 <= NT:
    J[k*(k+1)//2] = (-1)**k*(2*k+1); k += 1
P = fmpz_poly(J)
def trunc(p, n): c = p.coeffs()[:n+1]; return fmpz_poly(c)
for _ in range(3): P = trunc(P*P, NT)
c = P.coeffs() + [0]*(NT+2)
tau = [0] + [int(c[n-1]) for n in range(1, NT+1)]
assert tau[1] == 1 and tau[2] == -24 and tau[3] == 252 and tau[12] == -370944
def sig(k, n): return sum(d**k for d in range(1, n+1) if n % d == 0)
s5 = [0] + [sig(5, n) for n in range(1, NCHK+1)]
for n in range(1, NCHK+1):
    a3 = 260*(sig(11, n)-s5[n]) + 65520*sum(s5[j]*s5[n-j] for j in range(1, n))
    assert 691*a3 == 3*65520*(sig(11, n) - tau[n]), n
print(f"tau(n) n<={NT} from eta product; sigma-formula identity checked n<={NCHK}", flush=True)
CONST = arb(65520)/691
logs = [None] + [arb(n).log() for n in range(1, NT+1)]
def Zser(s):
    """(Z(s), Z'(s)) as acb balls, valid for every s in the ball s (Re s > 12)."""
    ser = acb_series([s, 1], prec=2)
    z1 = ser.zeta(); z2 = (ser - 11).zeta()
    z1 = z1.coeffs(); z2 = z2.coeffs()
    D0 = acb(0); D1 = acb(0)
    for n in range(1, NT+1):
        if tau[n] == 0: continue
        t = (-s*logs[n]).exp()*tau[n]
        D0 += t; D1 -= t*logs[n]
    sig_lo = s.real.lower()            # min real part over the ball
    e = sig_lo - 7
    assert e > 0
    NTa = arb(NT)
    tail0 = 2*NTa**(-e)/e                                   # sum_{n>NT} 2 n^(6-sigma) <= int_NT^inf
    tail1 = 2*NTa**(-e)*(NTa.log()/e + 1/(e*e))             # with log n (decreasing since NT > e^(1/(sigma-6)))
    t0 = tail0.upper(); t1 = tail1.upper()
    D0 = D0 + acb(arb(0, t0), arb(0, t0))
    D1 = D1 + acb(arb(0, t1), arb(0, t1))
    Z = CONST*(z1[0]*z2[0] - D0)
    Zp = CONST*(z1[1]*z2[0] + z1[0]*z2[1] - D1)
    return Z, Zp
def newton(c, it=8):
    for _ in range(it):
        Z, Zp = Zser(c); c = (c - Z/Zp).mid()
    return c
boxes = [tuple(int(x) for x in l.split()) for l in open(sys.argv[1])]
ONLY = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
listed = json.load(open(sys.argv[2]))
geo = controls.disk_errors(boxes, re_min=12, expected=None if ONLY is not None else 51)
for e in geo:
    print('FAIL geometry:', e, flush=True)
out = []
for i, (A, B, D, Rd) in enumerate(boxes):
    if ONLY is not None and i not in ONLY: continue
    c = acb(arb(A)/D, arb(B)/D).mid()          # exact-ish midpoint (256 bits)
    r = arb(1)/Rd
    rlo = arb(r.lower()) if hasattr(r, 'lower') else r
    # square slightly smaller than nothing: use radius r exactly (upper bound) for the box
    X = acb(arb(c.real, r), arb(c.imag, r))
    Zc, Zpc = Zser(acb(c))
    Y = 1/Zpc.mid()
    ZX, ZpX = Zser(X)
    M = 1 - Y*ZpX
    K = acb(c) - Y*Zc + M*(X - acb(c))
    distK = (K - acb(c)).abs_upper()
    contr = M.abs_upper()
    ok = bool(distK < r.lower() if hasattr(r,'lower') else distK < r) and bool(contr < 1)
    # the listed zero (F1-bis/F5) must be the one found in this disk (LL-16 D2c)
    # own Newton zero, distance to listed F1-bis/F5 value and to the centre
    z = newton(acb(c))
    L = acb(arb(listed[i]['re']), arb(listed[i]['im']))
    d_list = float((z - L).abs_upper()); d_c = float((z - acb(c)).abs_upper())
    ok = ok and d_list < float(r)
    out.append(dict(i=i, ok=ok, distK=float(distK), r=float(r), ratio=float(distK)/float(r), contr=float(contr),
                    zre=z.real.str(20, radius=False), zim=z.imag.str(20, radius=False), d_listed=d_list, d_centre_over_r=d_c/float(r)))
    print(i, 'OK' if ok else 'FAIL', f"|K-c|/r={float(distK)/float(r):.3e} |1-YZ'|<={float(contr):.3e} |z-listed|={d_list:.2e} |z-c|/r={d_c/float(r):.2e} Re z={z.real.str(12, radius=False)}", flush=True)
json.dump(out, open('krawczyk_out.json' if ONLY is None else 'krawczyk_partial.json', 'w'), indent=1)
print('ALL OK' if all(o['ok'] for o in out) and not geo else 'SOME FAIL', sum(o['ok'] for o in out), '/', len(out))
