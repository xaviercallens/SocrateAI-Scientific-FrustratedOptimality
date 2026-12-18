# Probe: distance zeta of a period-8 Fibonacci approximant at the claimed zero, for several tile-length choices.
# Z(s) = (2/8) P^-s sum_{i,j} zeta(s, a_ij), a_ij = frac((x_j - x_i)/P) (0 -> 1): positive distances from each point.
from flint import arb, acb, ctx
ctx.prec = 256
W = "LSLLSLSL"
c = acb(arb("1.0116433785146361466"), arb("2892.3989983764043229"))
tau = (1 + arb(5).sqrt()) / 2
def Z(s, L, S, word=W):
    xs = [arb(0)]
    for ch in word[:-1]: xs.append(xs[-1] + (L if ch == "L" else S))
    P = xs[-1] + (L if word[-1] == "L" else S)
    tot = acb(0)
    n = len(xs)
    for i in range(n):
        for j in range(n):
            if i == j: a = arb(1)
            elif j > i: a = (xs[j] - xs[i]) / P
            else: a = 1 + (xs[j] - xs[i]) / P
            tot += s.zeta(acb(a))
    return 2 * tot * acb(P) ** (-s) / len(xs)
for name, L, S in [("tau,1", tau, arb(1)), ("8/5,1", arb(8)/5, arb(1)), ("5/3,1", arb(5)/3, arb(1)), ("13/8,1", arb(13)/8, arb(1)), ("2,1", arb(2), arb(1)), ("3/2,1", arb(3)/2, arb(1))]:
    z = Z(c, L, S); print(name, abs(z).str(5))
    # same with a cyclic shift of the word (approximant may start elsewhere; Z is shift invariant -> check)
