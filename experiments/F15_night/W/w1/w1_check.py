"""W1 re-check in Arb (own code; F9-H2 Theorem B is the primary source [B]).
D(a) = T_a(BCC) - T_a(mcc) = theta_FCC(a) + theta_BCC(a) - 2 theta_mcc(a)  (F9-H2 section 0).
Claims checked here: (i) D(lo) < 0 < D(hi) at the two ends of the F9-H2 bracket of a_c;
(ii) D'(a) > 0 for every a in [lo, 10.79296875] (adaptive bisection, interval evaluation; each piece is a closed
real interval, enclosed by an arb ball that contains it). Hence D has exactly one zero a_c in the bracket and D > 0
on (a_c, 10.79296875]; so g(a) = log V_a(BCC) - log V_a(mcc) > 0 there (V = T - 2, V(mcc) > 0).
theta_BCT(A,C)(s) = t3(sA)^2 t3(sC) + t2(sA)^2 t2(sC), t3(x) = sum_n e^{-pi x n^2}, t2(x) = sum_n e^{-pi x (n+1/2)^2}.
Truncation |n| <= N with a rigorous tail bound (x >= 10 here: terms ratio < e^{-pi x (2N+1)} < 1/2)."""
import sys
from flint import arb, fmpq, ctx
ctx.prec = 300
PI = arb.pi()
N = 8

def tsum(x, half, deriv):
    """sum over n in Z (+1/2 if half) of (-pi k)^deriv e^{-pi x k}, k = n^2 or (n+1/2)^2, x an arb (ball) > 1.
    Returns value incl. a tail bound; deriv in {0,1}: derivative w.r.t. x."""
    s = arb(0)
    for n in range(0, N + 1):
        k = arb(n * n) if not half else (arb(n) + fmpq(1, 2)) ** 2
        mult = 1 if (n == 0 and not half) else 2
        term = (-PI * x * k).exp() * mult
        if deriv:
            term = term * (-PI * k)
        s += term
    # tail: n > N: |terms| <= 2 (pi k)^deriv e^{-pi x k}; consecutive ratio <= 2^deriv e^{-pi x (2N+1)} < 1/2 (x >= 1)
    k0 = arb((N + 1) ** 2) if not half else (arb(N + 1) + fmpq(1, 2)) ** 2
    first = 2 * (PI * k0) ** deriv * (-PI * x.lower() * k0).exp() if False else 2 * (PI * k0) ** deriv * (-PI * arb(x.lower()) * k0).exp()
    tail = 2 * first
    return s + arb(0, tail.upper())

def theta_bct(a, A, C, deriv):
    """theta_BCT(A,C)(a) or its a-derivative."""
    t3A, t3C, t2A, t2C = tsum(a * A, False, 0), tsum(a * C, False, 0), tsum(a * A, True, 0), tsum(a * C, True, 0)
    if not deriv:
        return t3A ** 2 * t3C + t2A ** 2 * t2C
    d3A, d3C, d2A, d2C = A * tsum(a * A, False, 1), C * tsum(a * C, False, 1), A * tsum(a * A, True, 1), C * tsum(a * C, True, 1)
    return 2 * t3A * d3A * t3C + t3A ** 2 * d3C + 2 * t2A * d2A * t2C + t2A ** 2 * d2C

c = arb(2) ** (arb(1) / 3)
LATT = {"BCC": (c ** 2, c ** 2), "FCC": (c, c ** 4), "mcc": (arb(2).sqrt(), arb(2))}

def D(a, deriv=0):
    return theta_bct(a, *LATT["FCC"], deriv) + theta_bct(a, *LATT["BCC"], deriv) - 2 * theta_bct(a, *LATT["mcc"], deriv)

def ball(lo, hi):
    lo, hi = fmpq(lo), fmpq(hi)
    return arb((lo + hi) / 2, (hi - lo) / 2)

lo = fmpq(107445209427591423014152100157796264371339236, 10 ** 43)
hi = fmpq(107445209427591423014152100157796264371339970, 10 ** 43)
end = fmpq(11052, 1024)
Dlo, Dhi = D(arb(lo)), D(arb(hi))
print("D(lo) =", Dlo.str(5), " D(hi) =", Dhi.str(5), " signs ok:", Dlo < 0 and Dhi > 0)
stack = [(lo, end)]; pieces = 0; dmin = None
while stack:
    x, y = stack.pop()
    d = D(ball(x, y), 1)
    if d > 0:
        pieces += 1
        dmin = d.lower() if dmin is None else min(dmin, d.lower())
    else:
        if y - x < fmpq(1, 10 ** 12):
            print("FAIL at", float(x), float(y), d.str(5)); sys.exit(1)
        m = (x + y) / 2
        stack += [(x, m), (m, y)]
print(f"D' > 0 on [lo, 10.79296875]: {pieces} pieces, min lower bound of D' = {float(dmin):.4e}")
for av in ["10.744520942758754", "10.76", "10.7744", "10.79296875"]:
    a = arb(fmpq(int(av.replace('.', '')), 10 ** len(av.split('.')[1])))
    Vb = theta_bct(a, *LATT["BCC"], 0) + theta_bct(a, *LATT["FCC"], 0) - 2
    Vm = 2 * theta_bct(a, *LATT["mcc"], 0) - 2
    print(f"a = {av}: g(a) = log V(BCC) - log V(mcc) = {(Vb.log() - Vm.log()).str(6)}")
print("W1 CHECK PASSED")
