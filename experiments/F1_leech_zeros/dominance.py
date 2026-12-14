"""Borne supérieure NUMERIQUE (non certifiée) sur Re(rho) pour les zéros de Z(s) = sum a(n) n^-s.

a(n) = r_Leech(n) >= 0, donc pour sigma reel > 12 :
    sum_{n>=3} a(n) n^-sigma < a(2) 2^-sigma   =>   |Z(s)| >= a(2) 2^-sigma - sum_{n>=3} a(n) n^-sigma > 0
pour tout s de partie reelle sigma. On cherche sigma* ou l'egalite a lieu ; la fonction
g(sigma) = Z(sigma) - 2 a(2) 2^-sigma est decroissante, donc Z n'a aucun zero dans Re s > sigma*.
Z(sigma) = (65520/691)(zeta(s) zeta(s-11) - L(Delta, s)), L(Delta) tronquee a N (reste < N^(7-sigma), negligeable).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from mpmath import mp, mpf, zeta, findroot
import leech_zeta as L
mp.dps = 40
N = 1500
TAU = L.tau_list(N)
def Z(s):
    return mpf(65520)/691*(zeta(s)*zeta(s-11) - sum(TAU[n]*mpf(n)**(-s) for n in range(1, N+1)))
def g(s): return Z(s) - 2*196560*mpf(2)**(-s)
for s in (13, 14, 16, 20):
    print("sigma =", s, " g =", mp.nstr(g(mpf(s)), 6), "(domine)" if g(mpf(s)) < 0 else "(ne domine pas)")
r = findroot(g, (mpf(13), mpf(14)), solver="anderson", tol=mpf(10)**-15)
print("sigma* =", mp.nstr(r, 12))
