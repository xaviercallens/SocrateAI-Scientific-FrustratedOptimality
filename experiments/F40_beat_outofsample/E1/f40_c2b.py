"""F40 addendum 1 (tag prereg/F40-a1): replacement planted-zero control C2b with a count guaranteed by construction.
g(s) = Z(s) * (s - s0) / (s - s1), s0 = 2 + 122.4i inside G13, s1 = 3 + 122.4i outside every Taylor disc of the G13 boundary.
g has exactly the zeros of Z in G13 plus s0 and no pole there, so winding(g, G13) - winding(Z, G13) = 1 exactly (argument principle).
Same pieces as f40.py (imported, not modified); the Cauchy bound M is multiplied by a rigorous upper bound of |(s-s0)/(s-s1)| on the discs.
Usage: python3 -I f40_c2b.py test | run"""
import sys, os, time
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import types, hashlib
_src = open(os.path.join(HERE, "f40.py")).read(); assert _src.rstrip().endswith("\nmain()")   # frozen file: load it without its final main() call
F = types.ModuleType("f40"); F.__file__ = os.path.join(HERE, "f40.py"); exec(compile(_src.rstrip()[:-len("main()")], F.__file__, "exec"), F.__dict__)
F40_SHA = hashlib.sha256(_src.encode()).hexdigest()
A, acb, arb, acb_series, sym, horner, Guard = F.A, F.acb, F.arb, F.acb_series, F.sym, F.horner, F.Guard
S0 = (Fr(2), Fr("122.4")); S1 = (Fr(3), Fr("122.4"))
def fac_series(c):
    x = acb_series([c, 1], prec=F.J + 1)
    return ((x - acb(A(S0[0]), A(S0[1]))) / (x - acb(A(S1[0]), A(S1[1]))))
def gseries(c):
    gs = acb_series(F.zseries(c), prec=F.J + 1) * fac_series(c)
    return [gs[j] for j in range(F.J + 1)]
def fac_bound(lo, hi):
    """sup |(s-s0)/(s-s1)| over the R0-neighbourhood of the rectangle [SL,SH] x [lo,hi] (upper bound, exact rationals)."""
    r = F.R0
    dmax2 = max((x - S0[0]) ** 2 for x in (F.SL - r, F.SH + r)) + max((y - S0[1]) ** 2 for y in (lo - r, hi + r))
    dmin = S1[0] - (F.SH + r)                      # s1 lies to the right of the rectangle, level with it
    assert dmin > 0 and lo < S1[1] < hi and F.SL < S0[0] < F.SH and lo < S0[1] < hi
    return arb(A(dmax2)).sqrt() / A(dmin)
def piece(c, u, rho, M, planted=None):
    co = gseries(c); q = rho / F.R0; epsM = M * A(q) ** (F.J + 1) / (1 - A(q))
    tau = acb(arb(0).union(A(rho)) - arb(0).union(A(rho)))
    pb = horner(co, tau * u); mid = pb.mid(); rad = (pb.real.rad() ** 2 + pb.imag.rad() ** 2).sqrt(); lowb = abs(mid) - rad
    if not (lowb > 4 * epsM and rad < abs(mid) / 2): return None
    a = horner(co, acb(-A(rho)) * u); b = horner(co, acb(A(rho)) * u)
    return (b / a).arg() + sym(4 * (epsM / lowb)), 1
def main():
    mode = sys.argv[1]; G = Guard(); G.pi_check(F.PI); t0 = time.time(); F.piece = piece   # seg() of f40 now evaluates g
    lo, hi = F.EDGES[4], F.EDGES[5]; M = F.M_bound(); K = fac_bound(lo, hi); Mg = M * K
    print("f40.py sha256", F40_SHA); print("M =", M.str(8), "factor bound =", K.str(8), "Mg =", Mg.str(8), "G13 =", float(lo), float(hi), flush=True)
    if mode == "test":
        c = acb(A(Fr("1.75")), A(Fr("120.3"))); co = gseries(c); z = F.zseries(c)[0]
        direct = z * (c - acb(A(S0[0]), A(S0[1]))) / (c - acb(A(S1[0]), A(S1[1])))
        G.control("T0_series_coeff0_equals_product", (co[0] - direct).abs_upper() < arb("1e-40"), (co[0] - direct).abs_upper().str(5))
        d, n = F.seg((Fr("1.55"), Fr("120.3")), (Fr("1.56"), Fr("120.3")), Mg); print("short segment", d.str(8), "pieces", n)
    elif mode == "run":
        ck = F.load(); w0 = (F.get(ck, F.key("H", 4)) + F.get(ck, F.key("V", 4, "R")) - F.get(ck, F.key("H", 5)) - F.get(ck, F.key("V", 4, "L"))) / (2 * F.PI)
        print("census winding of Z on G13 (checkpoint)", w0.str(8), flush=True); w = arb(0); npc = 0
        for p_, q_ in (((F.SL, lo), (F.SH, lo)), ((F.SH, lo), (F.SH, hi)), ((F.SH, hi), (F.SL, hi)), ((F.SL, hi), (F.SL, lo))):
            L = abs(q_[0] - p_[0]) + abs(q_[1] - p_[1]); parts = int(L / (2 * F.RHO_MAX)) + 1
            for j in range(parts):
                f0 = (p_[0] + (q_[0] - p_[0]) * j / parts, p_[1] + (q_[1] - p_[1]) * j / parts); f1 = (p_[0] + (q_[0] - p_[0]) * (j + 1) / parts, p_[1] + (q_[1] - p_[1]) * (j + 1) / parts)
                y, kk = F.seg(f0, f1, Mg); w += y; npc += kk
            print("side done", p_, q_, "pieces", npc, "sec", round(time.time() - t0), flush=True)
        w = w / (2 * F.PI); print("C2b winding of g on G13", w.str(8), "pieces", npc)
        G.control("C2b_winding_g_minus_census_equals_1", (w - w0 - 1).abs_upper() < arb("0.1"), (w - w0).str(8))
    G.require(); print("OK", mode, "sec", round(time.time() - t0))
if __name__ == "__main__": main()
