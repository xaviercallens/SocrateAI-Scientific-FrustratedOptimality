from flint import arb, acb, ctx
import json
ctx.prec = 256
TAU = (1 + arb(5).sqrt()) / 2
def terms(n):
    a, b = 0, 1
    for _ in range(n): a, b = b, a + b
    Fn, Fn1 = a, b; P, Q = Fn1 - Fn, Fn
    Lp = Q + P / TAU; out = []
    for k in range(1, Q + 1):
        fl, r = divmod(k * P, Q)
        for j, w in ((0, arb(Q - r) / Q), (1, arb(r) / Q)):
            if r == 0 and j == 1: continue
            out.append((w, (k + (fl + j) / TAU) / Lp))
    return Lp, out
def F(s, n):
    Lp, T = terms(n); tot = acb(0)
    for w, a in T: tot += w * acb(Lp) ** (-s) * s.zeta(acb(a))
    return tot
def M(sig, n):   # sup |Z/2| on Re s >= sig: positive Dirichlet series at real sig
    Lp, T = terms(n); s = acb(sig); tot = acb(0)
    for w, a in T: tot += w * acb(Lp) ** (-s) * s.zeta(acb(a))
    return tot.real.upper()
def certify(n, c0, R, r=1e-10, delta=1e-8):
    c = acb(*c0); Mb = arb(M(c.real.mid() - R, n))
    f0 = abs(F(c, n)); d = acb(delta)
    fd = (F(c + d, n) - F(c - d, n)) / (2 * d)
    Rr, rr, dd = arb(R), arb(r), arb(delta)
    derr = (Mb / Rr) * (dd / Rr) ** 2 / (1 - (dd / Rr) ** 2)
    lhs = f0 + Mb * (rr / Rr) ** 2 / (1 - rr / Rr); rhs = (abs(fd) - derr) * rr
    return dict(n=n, center=[c.real.mid().str(20), c.imag.mid().str(20)], R=R, r=r, M=Mb.mid().str(5),
                lhs_upper=lhs.upper().str(4), rhs_lower=rhs.lower().str(4), certified=bool(lhs < rhs))
if __name__ == "__main__":
    res = [certify(6, ("1.0116433785146361466", "2892.3989983764043229"), R=0.008)]
    neg = certify(6, ("1.0116433785146361466", "2892.4009983764043229"), R=0.008)   # shifted by 2e-3: must fail
    neg["control"] = "negative (shifted 2e-3)"; res.append(neg)
    for x in res: print(x)
    json.dump(res, open("certified_approx_F6.json", "w"), indent=1)
