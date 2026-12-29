# ADDENDUM 2 — 29 déc. 2026 : le pas 0,04 perd des tours pour h = 10 et h = 12

Rédigé avec l'assistance d'une IA (Claude). Le PREREG, les addenda précédents et les résultats ne sont pas modifiés ;
leurs verdicts restent tels qu'écrits.

Fait mesuré dans L6c (`../L6c_convergence/RESULT.md`, contrôle K-a, en échec) : sur la tranche ]10⁷ ; 1,05·10⁷], le
balayeur au pas 0,04 compte 69 tours perdus pour h = 12 contre 72 au pas 0,02, et 17 432 contre 18 390 pour h = 10 ; le pas
0,02 garde lui-même 3 931 « grands pas » pour h = 10. Pour h ≥ 13, aucun grand pas et des comptes identiques.

Conséquence pour ce dossier : les comptes de tours perdus de h = 10 et h = 12 obtenus au pas 0,04 (balayage de nuit de
10⁶ à 10⁷, et toute fenêtre balayée à ce pas) sont **probablement trop bas de quelques pour cent** ; l'écart n'a pas été
mesuré sur ces fenêtres. Les rapports « attendu / observé » calculés avec ces comptes sont donc un peu trop grands pour
h = 10 et h = 12. Les conclusions sur h ≥ 13 (dont « aucun tour perdu pour h = 14 ») ne sont pas
touchées, ces droites n'ayant aucun grand pas. Tout usage futur des comptes de h = 10 et 12 doit d'abord refaire le
balayage à un pas plus fin, avec un contrôle de convergence (pas divisé par deux, mêmes tours arrondis).
