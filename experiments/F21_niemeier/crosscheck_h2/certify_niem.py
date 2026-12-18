"""Rouche certification (python-flint / Arb) of zeros of the Niemeier zeta
F_h(s) = K zeta(s) zeta(s-11) + (24h-K) L(Delta,s),  K = 65520/691.
Exact tau(n) via eta^24 = (eta^3)^8 (Jacobi), Deligne |tau(n)| <= d(n) n^{11/2} <= 2 n^6."""
import sys, json
from flint import arb, acb, fmpz_poly, ctx
ctx.prec = 200
N = 4000
# eta^3 / q^{1/8} = sum_k (-1)^k (2k+1) q^{k(k+1)/2}
c = [0] * N
k = 0
while k * (k + 1) // 2 < N:
    c[k * (k + 1) // 2] = (-1) ** k * (2 * k + 1); k += 1
P = fmpz_poly(c)
def trunc(p):
    return fmpz_poly([p[i] for i in range(min(N, p.degree() + 1))])
for _ in range(3):
    P = trunc(P * P)
tau = [0] + [int(P[i]) for i in range(N - 1)]       # tau[n] = coeff of q^(n-1)
assert tau[1:6] == [1, -24, 252, -1472, 4830] and tau[11] == 534612
NN = N - 1
K = arb(65520) / 691

def tail(sig):   # sum_{n>NN} 2 n^{6-sig} <= 2 NN^{7-sig}/(sig-7)
    return 2 * arb(NN) ** (7 - sig) / (sig - 7)

def L(s):
    S = acb(0)
    for n in range(1, NN + 1):
        if tau[n]:
            S += tau[n] * acb(n) ** (-s)
    e = tail(s.real.mid())
    return S + acb(arb(0, e), arb(0, e))

def F(s, h):
    return K * s.zeta() * (s - 11).zeta() + (24 * h - K) * L(s)

def Mbound(sig, h):  # sup |F| on Re s >= sig
    A = arb(sig).zeta() * arb(sig - 11).zeta()
    S = sum(abs(tau[n]) * arb(n) ** (-arb(sig)) for n in range(1, NN + 1)) + tail(arb(sig))
    return (K * A + abs(24 * h - K) * S).upper()

def certify(h, c0, R=0.25, r=1e-8, delta=1e-6, refine=True):
    c = acb(c0.real, c0.imag)
    if refine:
        for _ in range(6):   # Newton with difference quotient (midpoints only)
            d = acb(delta)
            fp = (F(c + d, h) - F(c - d, h)) / (2 * d)
            c = acb((c - F(c, h) / fp).real.mid(), (c - F(c, h) / fp).imag.mid())
    sig0 = float(c.real.mid()) - R
    assert sig0 > 12
    M = arb(Mbound(sig0, h))
    Rr, rr, dd = arb(R), arb(r), arb(delta)
    f0 = abs(F(c, h))
    fd = (F(c + acb(delta), h) - F(c - acb(delta), h)) / (2 * acb(delta))
    derr = (M / Rr) * (dd / Rr) ** 2 / (1 - (dd / Rr) ** 2)
    fp_lo = abs(fd) - derr
    rem = M * (rr / Rr) ** 2 / (1 - rr / Rr)
    lhs = f0 + rem
    rhs = fp_lo * rr
    ok = bool(lhs < rhs)
    return dict(h=h, center=[c.real.mid().str(20), c.imag.mid().str(20)], R=R, r=r,
                M=M.mid().str(6), abs_f_center_upper=f0.upper().str(4),
                lhs_upper=lhs.upper().str(4), rhs_lower=rhs.lower().str(4), certified=ok)

if __name__ == "__main__":
    out = []
    zs = [(2, complex(12.36622402767861, 14.00819276662487)),
          (2, complex(12.0487729928454, 49.44128319460025)),
          (2, complex(12.19235494152737, 95.01424491414078))]
    for h, z in zs:
        res = certify(h, z, R=min(0.25, (z.real - 12) * 0.8)); print(res, flush=True); out.append(res)
    # negative control: same point, no refinement, shifted by 1e-3 -> must fail
    neg = certify(2, complex(12.36622402767861 + 1e-3, 14.00819276662487), R=0.25, refine=False)
    neg["control"] = "negative (shifted 1e-3, no refinement): must be False"; print(neg); out.append(neg)
    json.dump(out, open("certified_niemeier_h2.json", "w"), indent=1)
