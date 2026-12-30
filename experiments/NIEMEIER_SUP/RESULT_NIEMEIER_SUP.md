# RESULT — Bord des zéros de A₁²⁴ et A₂¹² (30 déc. 2026)

- Pré-enregistrement : `PREREG_NIEMEIER_SUP.md`, gel **producteur** sha256 4ba080ef… (le tag de Xav reste à poser). Tour non aveugle (voir le PREREG).
- Producteur : Claude (Fable 5.2). Aucun palier ; vérificateur d'une autre famille dû.
- Scripts : `estimate.py` (flottant, avant gel), `certify.py` (Arb, 256 bits), `search_zero.py` (recherche flottante puis Newton d'intervalles en Arb).

## Verdicts

| Prédiction | Verdict | Détail |
|---|---|---|
| **P1** σ\*(A₁²⁴) ∈ [12,567 ; 12,571] | tenue | racine de E(σ) = 1365/674 encadrée par Arb : **12,56907475897405163909206314…**, largeur 3·10⁻²⁹ |
| **P2** σ\*(A₂¹²) ∈ [12,17 ; 12,22] | tenue | racine de E(σ) = 910/219 : **12,19412678602763187294651883…**, largeur 2·10⁻²⁸ |
| **P3** zéros certifiés à gauche du bord | tenue | 12,3662 et 12,1004 < 12,5691 |
| **P4** un zéro certifié de A₁²⁴ au-delà de 12,45 | tenue | zéro unique dans le carré de demi-côté 10⁻⁹ centré en **12,494303941 + 231 499,050817799 i** (Newton d'intervalles) ; trois autres candidats flottants entre 12,470 et 12,474 |
| **P5** un zéro certifié de A₂¹² dans Re s > 12 | **non concluant** | fenêtre t ≤ 10⁶ : les quatre zéros trouvés ont des parties réelles entre 11,925 et 11,967, juste à gauche de 12. Ce n'est pas une preuve d'absence |
| **P6** littérature | non faite | à faire avant toute revendication |

Contrôle du code : −log G(12,8) = 0,63579582724746916…, identique à F8-A3. Branche : Σ m_p vaut 0,8686 et 1,7529 aux deux bords, sous 2π.

**Ce que ces nombres sont.** Ce sont des encadrements certifiés de la racine d'une équation. Ils ne valent σ\* que si l'énoncé N1 est vrai ; N1 repose sur les trois lemmes ci-dessous.

## Recoupement avec F21 et N3 (fait après coup, voir LOG.md et LL-55)

- **F21, partie B**, donne des demi-plans sans zéro : U(2) = 12,582 et U(3) = 12,199. Les racines trouvées ici, 12,5691 et 12,1941, sont en dessous : compatible. Le producteur n'avait pas lu ces deux nombres avant le calcul ; c'est le seul contrôle aveugle du lot.
- F21 notait que l'estimation « Drive » de σ\* pour h = 3 (12,270, palier X) dépassait U(3). La valeur d'ici (12,1941) lève cette incohérence, si N1 est vrai. Pour h = 2, l'estimation Drive était 12,539 ; ici 12,5691.
- **F21, partie A, et N3** : zéro certifié le plus à droite de A₁²⁴ à 12,4360 (t ≈ 1083). Le zéro de P4 (12,4943, t ≈ 231 499) est plus à droite, et reste sous le bord.
- **N3** : pour h = 3, le zéro le plus à droite jusqu'à t = 1000 est à 11,883. Ici, jusqu'à t = 10⁶ : 11,967. Les zéros montent avec la hauteur, sans passer 12 dans la fenêtre.
- Ce lot ne traite que h = 2 et h = 3 (cible positive). Pour h ≥ 4, rien de nouveau par rapport à F21 et N2.

## Preuves à la main ajoutées pendant ce tour (non relues)

**Lemme 1 (maximum global).** Pour σ > 12, tout premier p et tout θ : Re ℓ_p(p^{−σ}e^{iθ}) ≤ ℓ_p(−p^{−σ}), avec égalité seulement en θ = π.
*Esquisse.* Avec x = p^{−σ}, y = p^{11}x, u = p^{5,5}x : le facteur |1 − p^{11}z| perd au moins y(1+cos θ)/(1+y)² (en logarithme) quand on quitte θ = π. Le dénominateur gagne au plus (1+cos θ)·2u/(1−u)², grâce à |cos kθ − (−1)^k| ≤ k²(1+cos θ) et à Deligne. Or y/u = p^{5,5} ≥ 45 et (1+y)² ≤ 2,25, donc la perte l'emporte.

**Lemme 2 (monotonie).** S est strictement décroissante sur σ > 12 : la dérivée en x de log g_p(−x) est minorée par 2p¹¹/3 − (2p^{5,5}+1)/0,978 > 0.

**Lemme 3 (forme close).** Π_p (1 + τ(p)x + p¹¹x²)⁻¹ = Σ λ(n)τ(n)n^{−s}, avec λ la fonction de Liouville ; la queue est bornée comme dans A3.

Avec ces lemmes : pas de zéro à droite de la racine (majoration et branche), et des zéros qui s'en approchent (Kronecker, Hurwitz). La non-atteinte N3 suit de l'unicité dans le lemme 1.

## Lecture

- L'ordre N4 est confirmé par les encadrements : 12,194 < 12,569 < 12,926.
- Le témoin P4 est parlant : en alignant les phases de 2, 3, 5, 7… sur −1, on trouve bien un zéro plus près du bord (12,494) que les deux zéros connus (12,366).
- Pour A₂¹², le bord est à 12,194, mais s'en approcher demande d'aligner beaucoup de premiers. Jusqu'à t = 10⁶, on reste à 0,03 à gauche de 12. Il faut chercher plus haut (10⁸ et au-delà), en Rust, ou par réduction de réseau (LLL) avec évaluation en Arb.

## Essai non abouti, consigné

Un préfiltre en C (`prefiltre/pre.c`) a classé les hauteurs t = (2a+1)π/log 2 jusqu'à 10⁹ selon l'alignement des premiers 3 à 23. Il a tourné (28 s) mais ses candidats n'ont pas été exploités : la certification en Arb à ces hauteurs demande une autre évaluation de ζ(s − 11) que celle de `search_zero.py`. P5 reste « non concluant ».

## Suite

1. agy relit les trois lemmes et recalcule les deux racines avec un autre outil (PARI/GP).
2. Recherche de littérature (P6) : formule du bord pour une combinaison de deux produits eulériens quand la cible est réelle positive.
3. P5 : recherche à t ≤ 10⁸ en Rust ; un seul zéro certifié à droite de 12 suffit.
4. Si tout tient : une note de 2 pages, sœur de la note Leech, et l'extension du certificat Lean existant (`ComplexZero.lean`) au zéro 12,494.
