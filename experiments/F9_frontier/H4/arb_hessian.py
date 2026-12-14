"""H4 it7/it8, Tier B (Arb, python-flint). Hessian scalar of theta at the Narain point Lambda(R) of a simply-laced
irreducible root lattice R of rank c:
    lambda_R(beta) = (16 beta / c^2) * sum_{k in R*/R} f_k'(beta) * ( beta f_k'(beta) + (c/2) f_k(beta) ),
    f_k(beta) = sum_{x in R + k} exp(-pi beta |x|^2).
Every f_k, f_k' is a finite exact-multiplicity sum over a box plus an ENCLOSED tail (see tail()).
Run: /mnt/data/xdev-cache/venv-arb/bin/python -I arb_hessian.py"""
import itertools, json, sys
from fractions import Fraction as Fr
from flint import arb, ctx
ctx.prec = 200
PI = arb.pi()

def cartan(name):
    t, n = name[0], int(name[1:])
    C = [[2 if i == j else 0 for j in range(n)] for i in range(n)]
    def link(i, j): C[i][j] = C[j][i] = -1
    if t == 'A':
        for i in range(n-1): link(i, i+1)
    elif t == 'D':
        for i in range(n-2): link(i, i+1)
        link(n-3, n-1)
    return C

def det(Mx):
    Mx = [[Fr(x) for x in r] for r in Mx]; n = len(Mx); d = Fr(1)
    for i in range(n):
        p = next((r for r in range(i, n) if Mx[r][i] != 0), None)
        if p is None: return Fr(0)
        if p != i: Mx[i], Mx[p] = Mx[p], Mx[i]; d = -d
        d *= Mx[i][i]
        for r in range(i+1, n):
            f = Mx[r][i]/Mx[i][i]
            Mx[r] = [a - f*b for a, b in zip(Mx[r], Mx[i])]
    return d

def is_pd(Mx):   # Sylvester, exact rationals
    return all(det([r[:k] for r in Mx[:k]]) > 0 for k in range(1, len(Mx)+1))

def inv(Mx):
    n = len(Mx); A = [[Fr(x) for x in r] + [Fr(int(i == j)) for j in range(n)] for i, r in enumerate(Mx)]
    for i in range(n):
        p = next(r for r in range(i, n) if A[r][i] != 0); A[i], A[p] = A[p], A[i]
        A[i] = [x/A[i][i] for x in A[i]]
        for r in range(n):
            if r != i: A[r] = [a - A[r][i]*b for a, b in zip(A[r], A[i])]
    return [r[n:] for r in A]

def cosets(C):
    n = len(C); D = int(det(C)); Ci = inv(C); reps = set()
    for z in itertools.product(range(D), repeat=n):
        y = tuple((sum(Ci[i][j]*z[j] for j in range(n))) % 1 for i in range(n)); reps.add(y)
    assert len(reps) == D, (len(reps), D)
    return sorted(reps)

def shell_table(C, y, N):
    """exact multiplicities {q: count} over x = i + y, i in [-N, N]^n."""
    n = len(C); tab = {}
    for i in itertools.product(range(-N, N+1), repeat=n):
        x = [Fr(a) + b for a, b in zip(i, y)]
        q = sum(C[a][b]*x[a]*x[b] for a in range(n) for b in range(n))
        tab[q] = tab.get(q, 0) + 1
    return tab

def tail(beta_lo, mu, N, n):
    """Upper bound of sum over x = i + y with some |i_j| > N of exp(-pi beta q(x)), valid for all beta >= beta_lo,
    using q >= mu |x|^2 (C - mu I positive definite, checked exactly):
    <= n * [2 e^{-a N^2}/(1 - e^{-2 a N})] * [2/(1 - e^{-a})]^{n-1},  a = pi beta_lo mu."""
    a = PI*beta_lo*arb(mu.numerator)/mu.denominator
    return n*(2*(-a*N*N).exp()/(1 - (-2*a*N).exp()))*(2/(1 - (-a).exp()))**(n-1)

class Coset:
    def __init__(self, C, y, N, mu):
        self.n = len(C); self.N = N; self.mu = mu
        self.tab = shell_table(C, y, N)
        qs = sorted(q for q in self.tab if q > 0)
        self.q1 = qs[0]; self.n1 = self.tab[qs[0]]; self.zero = (0 in self.tab)
        # shells with q <= mu N^2 are complete in the box (a point outside has |x|^2 >= N^2, hence q >= mu N^2)
        assert self.q1 < mu*N*N
    def f(self, beta):
        """enclosure of f(beta) for beta an arb ball with lower end beta_lo."""
        lo = arb(beta.lower()); s = arb(0)
        for q, m in self.tab.items():
            s += m*(-PI*beta*arb(q.numerator)/q.denominator).exp()
        t = tail(lo, self.mu, self.N, self.n)
        return s + arb(0, t.upper())*1 + t/2 - t/2 if False else s + (t/2) + arb(0, (t/2).upper())
    def fp(self, beta):
        """enclosure of f'(beta) = -pi sum q e^{-pi beta q}; tail: q e^{-pi b q} <= (2/(e pi b)) e^{-pi b q/2}."""
        lo = arb(beta.lower()); s = arb(0)
        for q, m in self.tab.items():
            qa = arb(q.numerator)/q.denominator
            s += m*qa*(-PI*beta*qa).exp()
        t = (2/(arb(1).exp()*PI*lo))*tail(lo/2, self.mu, self.N, self.n)
        return -PI*(s + (t/2) + arb(0, (t/2).upper()))

def setup(name, N):
    C = cartan(name); n = len(C)
    mu = None
    for cand in (Fr(1), Fr(1, 2), Fr(1, 4), Fr(1, 8)):
        if is_pd([[Fr(C[i][j]) - (cand if i == j else 0) for j in range(n)] for i in range(n)]): mu = cand; break
    cs = [Coset(C, y, N, mu) for y in cosets(C)]
    return C, mu, cs

def lam(cs, c, beta):
    s = arb(0)
    for k in cs:
        f, fp = k.f(beta), k.fp(beta)
        s += fp*(beta*fp + arb(c)/2*f)
    return 16*beta/(c*c)*s

def allbeta_certificate(cs, c):
    """Sufficient condition for lambda(beta) > 0 for ALL beta >= 1 (proof in RESULT.md, Prop. 3):
    with k* a non-trivial coset of minimal norm q1 < 1 (n1 minimal vectors), eps = f_k*(1)/(n1 e^{-pi q1}) - 1,
    eps0 = |f_0'(1)|/(pi q0 n0 e^{-pi q0}) - 1 (q0 = 2 root norm, n0 roots):
      (i)  pi q1 - (c/2)(1+eps) > 0  and the same bracket > 0 for every other non-trivial coset,
      (ii) m* pi q1 n1^2 (pi q1 - (c/2)(1+eps)) e^{2 pi (q0/2 ... )}: see code; checked at beta = 1 and monotone."""
    one = arb(1); res = dict(ok=True, cosets=[])
    zero = [k for k in cs if k.zero][0]; non = [k for k in cs if not k.zero]
    if not non: return dict(ok=False, reason='no non-trivial coset: lambda = (16 b/c^2) f0\'(b f0\' + c f0/2)')
    q0 = zero.q1; n0 = zero.n1
    f0_1 = zero.f(one)                                    # f_0(beta) <= f_0(1) for beta >= 1
    eps0 = (-zero.fp(one))/(PI*arb(q0.numerator)/q0.denominator*n0*(-PI*arb(q0.numerator)/q0.denominator).exp()) - 1
    D = arb(c)/2*PI*arb(q0.numerator)/q0.denominator*n0*(1+eps0)*f0_1   # |T_0| <= D e^{-pi beta q0}
    lhs = arb(0); qmin = min(k.q1 for k in non)
    for k in non:
        q1 = arb(k.q1.numerator)/k.q1.denominator
        eps = k.f(one)/(k.n1*(-PI*q1).exp()) - 1
        br = PI*q1 - arb(c)/2*(1+eps)                     # bracket at beta = 1; increasing in beta
        okb = bool(br > 0)
        res['cosets'].append(dict(q1=str(k.q1), n1=k.n1, eps=eps.str(12), bracket_at_1=br.str(12), positive=okb))
        res['ok'] &= okb
        if k.q1 == qmin and okb:
            # T_k >= pi q1 n1^2 (pi beta q1 - (c/2)(1+eps)) e^{-2 pi beta q1} >= pi q1 n1^2 br e^{-2 pi beta q1}
            lhs += PI*q1*k.n1*k.n1*br
    # need lhs e^{-2 pi beta qmin} > D e^{-pi beta q0} for all beta >= 1: holds if 2 qmin <= q0 and lhs > D e^{-pi (q0 - 2 qmin)}
    cond_exp = (2*qmin <= q0)
    rhs = D*(-PI*arb((q0 - 2*qmin).numerator)/(q0 - 2*qmin).denominator).exp()
    res.update(q0=str(q0), n0=n0, qmin=str(qmin), eps0=eps0.str(12), f0_at_1=f0_1.str(20), lhs=lhs.str(15), rhs_at_beta1=rhs.str(15),
               exponent_condition_2qmin_le_q0=cond_exp, margin=(lhs - rhs).str(15))
    res['ok'] = bool(res['ok'] and cond_exp and (lhs - rhs > 0))
    return res

def theta3_derivs(b, N=40):
    """theta3(b) = sum e^{-pi b n^2} and first two derivatives, with geometric tail enclosure (b >= 1/2)."""
    s0 = arb(1); s1 = arb(0); s2 = arb(0)
    for n in range(1, N+1):
        e = 2*(-PI*b*n*n).exp(); s0 += e; s1 += -PI*n*n*e; s2 += PI*PI*n**4*e
    lo = arb(b.lower()); t = 2*(-PI*lo*N*N/2).exp()/(1 - (-PI*lo*N).exp())*100   # crude: n^4 e^{-pi b n^2} <= C e^{-pi b n^2/2}
    r = arb(0, t.upper())
    return s0 + r, s1 + r, s2 + r

if __name__ == '__main__':
    out = {}
    BETAS = ['1', '1.25', '1.5', '2', '3', '4', '6']
    for name, N in (('A2', 14), ('A3', 9)):
        C, mu, cs = setup(name, N); c = len(C)
        rows = {}
        for b in BETAS:
            L = lam(cs, c, arb(b) if '.' not in b else arb(Fr(b).numerator)/Fr(b).denominator)
            th = sum((k.f(arb(Fr(b).numerator)/Fr(b).denominator))**2 for k in cs)
            rows[b] = dict(lam=L.str(30), positive=bool(L > 0), theta=th.str(30))
        cert = allbeta_certificate(cs, c)
        # interval check on [1, 6] by subdivision (independent of the analytic certificate)
        nsub = 500; allpos = True; minlow = None
        for i in range(nsub):
            a = Fr(1) + Fr(5*i, nsub); bb = Fr(1) + Fr(5*(i+1), nsub)
            ball = (arb(a.numerator)/a.denominator).union(arb(bb.numerator)/bb.denominator)
            L = lam(cs, c, ball)*(2*PI*ball*cs[1].q1.numerator/cs[1].q1.denominator).exp() if False else lam(cs, c, ball)
            allpos &= bool(L > 0)
        out[name] = dict(c=c, mu=str(mu), n_cosets=len(cs), shells=[dict(q1=str(k.q1), n1=k.n1, zero=k.zero) for k in cs],
                         lam=rows, all_beta_ge_1_certificate=cert, subdivision_1_to_6_all_positive=allpos, nsub=nsub)
        print(name, json.dumps(out[name], indent=1), flush=True)
    # ---- positive control 1 (known answer): c = 1, SU(2) point r = 1. Independent formula:
    # d^2/de^2 [theta3(b e^{2e}) theta3(b e^{-2e})]_{e=0} = 2 th (4 b th' + 4 b^2 th'') - 8 b^2 th'^2 ; must equal lambda_A1(b) and be > 0
    C, mu, cs = setup('A1', 60); pc = {}
    for b in ('1', '2'):
        bb = arb(b); L = lam(cs, 1, bb); t0, t1, t2 = theta3_derivs(bb)
        ind = 2*t0*(4*bb*t1 + 4*bb*bb*t2) - 8*bb*bb*t1*t1
        pc[b] = dict(lam_coset=L.str(25), lam_independent=ind.str(25), overlap=bool(L.overlaps(ind)), positive=bool(L > 0 and ind > 0))
    out['positive_control_c1_SU2'] = pc
    # ---- positive control 2: Lambda(D4) is the E8 lattice (c = 4), universally optimal (CKMRV): lambda must be > 0
    C, mu, cs = setup('D4', 6)
    out['positive_control_D4_is_E8'] = dict(mu=str(mu), lam={b: lam(cs, 4, arb(b)).str(20) for b in ('1', '2')},
                                            theta_at_1=sum(k.f(arb(1))**2 for k in cs).str(20),
                                            all_beta_ge_1_certificate=allbeta_certificate(cs, 4))
    # ---- negative control (must FAIL): the point (E8 x E8, c = 8): one coset, f0 = E4(i beta);
    # lambda = (16 b/64) f0'(b f0' + 4 f0) and b^4 f0(b) = f0(1/b) is increasing, so lambda < 0: positivity must not certify.
    def E4(b, N=60):
        s = arb(1); sp = arb(0)
        for n in range(1, N+1):
            s3 = sum(d**3 for d in range(1, n+1) if n % d == 0); e = 240*s3*(-2*PI*b*n).exp(); s += e; sp += -2*PI*n*e
        t = arb(0, (240*(-2*PI*arb(b.lower())*N/2).exp()*1000).upper())   # sigma3(n) n e^{-2 pi b n} <= 1000 e^{-pi b n} for n > 60, b >= 1 (crude)
        return s + t, sp + t
    nc = {}
    for b in ('1', '2'):
        bb = arb(b); f, fp = E4(bb); L = 16*bb/64*fp*(bb*fp + 4*f)
        nc[b] = dict(lam=L.str(20), certified_positive=bool(L > 0), certified_negative=bool(L < 0))
    out['negative_control_E8xE8_c8'] = nc
    out['negative_control_allbeta_certificate_E8'] = dict(ok=False, reason='no non-trivial coset')
    print(json.dumps({k: v for k, v in out.items() if 'control' in k}, indent=1))
    json.dump(out, open('it07_arb_hessian.json', 'w'), indent=1)
