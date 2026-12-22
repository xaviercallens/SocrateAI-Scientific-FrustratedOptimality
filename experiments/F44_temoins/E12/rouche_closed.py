"""F44 W1/W2, third item of the PREREG: Rouche certification of the EXACT zeros of the two witness series, in Arb.
  cb2d(s)      = (2^(1-s) - 1) * 4 zeta(s) beta(s)   -> zeros at s = 1 + i k T2
  cb2dshift(s) = (1 - 2^(2-s)) * 4 zeta(s) beta(s)   -> zeros at s = 2 + i k T2,    T2 = 2 pi / ln 2
beta is the Dirichlet L-function of the non-principal character mod 4.
The point of a witness is that the answer is known: the Rouche lemma of the article must certify exactly one simple
zero in the disc |s - c| <= r = 1e-8 around each true zero, and must FAIL on a control centre that is not a zero.
M (an upper bound of |Z| on the closed disc |s - c| <= R1) is obtained here by evaluating Z once in ball arithmetic on
the square c + R1([-1,1] + i[-1,1]) that contains the disc; this is rigorous and needs no Dirichlet-coefficient bound.
Rouche:  |Z(c)| + M r^2 / (R1 (R1 - r)) + errD * r  <  (|Z'(c)| - errD) r,  errD = M e^2/(R1-e)^3, central difference.
Independent remark (not used for the verdict): 2^(1-s)-1 vanishes simply exactly at 1 + i k T2, so the zero is simple
as soon as zeta(s) beta(s) != 0 there, which the printed enclosures also show.
Run: <python-flint>/python3 -I rouche_closed.py    exit 1 if any certification or control fails."""
import sys
from flint import arb, acb, ctx, dirichlet_char
ctx.prec = 300
CHI = dirichlet_char(4, 3)
T2 = 2 * arb.pi() / arb(2).log()
def Z(kind, s):
    s = acb(s); g = 4 * s.zeta() * s.dirichlet_l(CHI)
    f = (acb(2) ** (1 - s) - 1) if kind == "cb2d" else (1 - acb(2) ** (2 - s))
    return f * g
R1 = arb("0.2"); r = arb(10) ** -8; e = arb(10) ** -10
def certify(kind, c):
    box = acb(arb(c.real.mid(), R1.mid()), arb(c.imag.mid(), R1.mid()))   # square containing the disc |s-c| <= R1
    M = arb(abs(Z(kind, box)).upper())
    fc = Z(kind, c); D = (Z(kind, c + e) - Z(kind, c - e)) / (2 * e)
    errD = M * e ** 2 / (R1 - e) ** 3
    lhs = abs(fc) + M * r ** 2 / (R1 * (R1 - r)) + errD * r
    rhs = (abs(D) - errD) * r
    return bool(lhs < rhs), M, abs(fc), abs(D), lhs, rhs
ok = True
for kind, s0 in (("cb2d", 1), ("cb2dshift", 2)):
    for k in (1, 2, 3):
        c = acb(arb(s0), k * T2)
        good, M, fc, D, lhs, rhs = certify(kind, c)
        ok &= good
        print("%-10s c = %d + %d T2 i   M=%s |Z(c)|=%s |Z'(c)|=%s  lhs=%s < rhs=%s  %s"
              % (kind, s0, k, M.str(6), fc.str(4), D.str(8), lhs.str(6), rhs.str(6), "CERTIFIED" if good else "FAILED"))
    # negative control: a nearby point that is not a zero must NOT be certified
    c = acb(arb(s0), T2 + arb("0.5"))
    good, M, fc, D, lhs, rhs = certify(kind, c)
    ok &= not good
    print("%-10s control (not a zero) |Z(c)|=%s -> %s" % (kind, fc.str(4), "correctly not certified" if not good else "WRONGLY CERTIFIED"))
print("W1/W2 exact zeros:", "ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
