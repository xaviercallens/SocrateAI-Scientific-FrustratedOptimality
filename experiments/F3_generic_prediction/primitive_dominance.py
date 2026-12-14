"""F3 (partie 2) : équation de dominance de Strömbergsson–Södergren (Lemme 1) pour la série des vecteurs PRIMITIFS de Leech.

Z(s) = zeta(2s) P(s), P(s) = sum_n p(n) n^-s, p(n) = nombre de vecteurs primitifs de norme 2n (comptés avec signe).
zeta(2s) ne s'annule pas pour Re s > 12, donc Z et P ont les mêmes zéros. Lemme 1 : racine unique sigma_P de
P(sigma) = 2 p(2) 2^-sigma ; pour Re s > sigma_P, pas de zéro. (Égalité avec sup Re rho seulement si les exposants
log n sont indépendants sur Q : faux ici, donc BORNE SUPÉRIEURE seulement.)
Comparaison avec la formule 'générique' appliquée à l'aveugle (plus court vecteur unique) : voir sortie.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "F1_leech_zeros")); os.chdir(HERE)
from mpmath import mp, mpf, zeta, findroot
import leech_zeta as L
mp.dps = 40
N = 1500
TAU = L.tau_list(N)
def Z(s):
    return mpf(65520)/691*(zeta(s)*zeta(s-11) - sum(TAU[n]*mpf(n)**(-s) for n in range(1, N+1)))
def P(s): return Z(s)/zeta(2*s)
g_Z = lambda s: Z(s) - 2*196560*mpf(2)**(-s)
g_P = lambda s: P(s) - 2*196560*mpf(2)**(-s)
sZ = findroot(g_Z, (mpf(13), mpf(14)), solver="anderson", tol=mpf(10)**-15)
sP = findroot(g_P, (mpf(13), mpf(14)), solver="anderson", tol=mpf(10)**-15)
print("sigma_Z (dominance de Z)          =", mp.nstr(sZ, 14))
print("sigma_P (dominance du primitif)   =", mp.nstr(sP, 14), " ; écart =", mp.nstr(sZ - sP, 4))
# formule générique 'à l'aveugle' : 2 m^-2s = (1/2) zeta(2s)^-1 E(s), m^2 = 4, E(s) = Z(s) 2^-s  <=>  P(s) = 4 * 2^-s
blind = lambda s: P(s) - 4*mpf(2)**(-s)
print("formule générique aveugle (1 seul plus court vecteur) : P(13) - 4*2^-13 =", mp.nstr(blind(mpf(13)), 6),
      "; P(20) - 4*2^-20 =", mp.nstr(blind(mpf(20)), 6), "(toujours > 0 : aucune racine, formule inapplicable)")
print("sigma / 24 :", mp.nstr(sP/24, 8))
