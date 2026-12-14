import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
import json
from mpmath import mp, mpc, mpf, fabs, findroot, zeta, gammainc, gamma, pi, nstr
import leech_zeta as L
mp.dps = 90
L.NMAX = 60
# rebuild coefficient table to n=60
TAU = L.tau_list(60); L.A = [0]*61
for n in range(1,61): L.A[n] = 65520*(L.sigma(n,11)-TAU[n])//691
# independent path: (65520/691)(zeta(s)zeta(s-11) - L(Delta,s)), L(Delta) via its own Hecke series
def LamDelta(s):
    return sum(TAU[n]*(gammainc(s,2*pi*n)*(2*pi*n)**(-s)+gammainc(12-s,2*pi*n)*(2*pi*n)**(s-12)) for n in range(1,61))
def Z2(s):
    return mpf(65520)/691*(zeta(s)*zeta(s-11) - LamDelta(s)*(2*pi)**s/gamma(s))
out=[]
for re_,im_ in json.load(open("zeros_re_gt_12.json")):
    r = findroot(L.Z, mpc(re_,im_), tol=mpf(10)**-70, maxsteps=80)
    scale = fabs(mpf(65520)/691*zeta(r)*zeta(r-11))
    print("s =", nstr(r,30))
    print("   |Z| path1 =", nstr(fabs(L.Z(r)),3), "  |Z| path2 (zeta*zeta - L(Delta)) =", nstr(fabs(Z2(r)),3),
          "  size of each summand ~", nstr(scale,3))
    out.append({"re":nstr(r.real,30),"im":nstr(r.imag,30)})
json.dump(out, open("zeros_re_gt_12_verified.json","w"), indent=1)
