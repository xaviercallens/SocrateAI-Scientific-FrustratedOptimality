# LL.md — journal des leçons

## LL-1 (14 déc. 2026) — ordre des arguments de `gamma_upper` dans python-flint
Le premier certificat Arb donnait un enroulement nul, en contradiction avec deux calculs
mpmath. Cause : `acb.gamma_upper(s, x)` appelé comme fonction non liée calcule Γ(x, s),
pas Γ(s, x). Correct : `acb(x).gamma_upper(s)`. Détecté par comparaison point par
point avec `mpmath.gammainc`. Règle : tout appel de fonction spéciale dans un
certificat est d'abord comparé à une seconde implémentation.

## LL-2 (14 déc. 2026) — la forme complétée Λ(s) est inutilisable en boules
Près de Im s ≈ 23, Λ(s) ≈ 10⁻¹² est la somme de termes d'ordre 1 : l'arithmétique par
boules perd tout. Solution : dans Re s > 12, certifier Z(s) = (65520/691)(ζ(s)ζ(s−11) −
L(Δ,s)) directement, avec reste de L(Δ,s) borné par Deligne.

## LL-3 (14 déc. 2026) — marge de la borne de reste
La borne de reste supposait Re s ≥ centre − 1,01h, mais les boules du bord gauche
descendent à centre − h − h/K. Corrigé en 1,1h (valable pour K ≥ 32). Certificat
relancé, résultat inchangé.

## LL-4 (14 déc. 2026) — D6 et la convention de Mathlib en s = 1
`riemannZeta 1` a une valeur finie conventionnelle dans Mathlib ; 240 ζ(s) ζ(s−3)
définie naïvement s'annule donc en s = 1 alors que la vraie fonction y est finie non
nulle. L'énoncé D6 exclut s = 1.


## LL-5 (14 déc. 2026) — statut de A2 et antériorité de U2
Le README et le résumé présentaient A2 comme universellement optimal sans réserve, et le
brouillon revendiquait U2. Relecture avant publication : la preuve pour A2 est une
prépublication d'OpenAI, et l'unicité périodique est déjà dans Faulhuber–Petersen
(arXiv:2611.06278). Textes corrigés. Règle : chercher l'antériorité avant d'écrire
« prouvé ici ».
