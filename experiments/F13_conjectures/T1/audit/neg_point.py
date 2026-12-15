"""F13-T1 it10: Arb value of Phi_a(BCC) - Phi*(a) at the ends of the negative-control interval (upper bound of Phi_a by
R = 6 truncation + crude tail is not needed: a NEGATIVE lower-bound margin is not a proof, so we print the R = 4 and R = 6
truncated values; their stability shows the sign)."""
import sys; sys.argv = ['x', '--none']
exec(open('audit_t1.py').read().split('if sys.argv[1] == "--near"')[0])
b = 16 ** (-1 / 3)
for a in (10.6953125, 10.734375, 10.79296875, 16.0):
    p = [3 * b, 3 * b, b, b, -b]
    G, I = gram(p); A = arb(F(a))
    for R in (4, 6):
        m = phi_lower(G, I, A, R) - phistar(A)
        print(f"a = {a}: Phi_trunc(BCC, R={R}) - Phi*(a) = {m.str(8)}")
