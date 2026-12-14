# F3 — Leech contre la loi limite d'un réseau aléatoire (Strömbergsson–Södergren)

Source lue : A. Strömbergsson, A. Södergren, arXiv:1305.1333 (introduction, Lemme 1, Prop. 1, Thm 1, Remarque 3).

| Script | Rôle |
|---|---|
| `primitive_dominance.py` | équation de dominance du Lemme 1 pour la série des vecteurs primitifs de Leech |
| `poisson_sigma.py` | simulation de la loi limite de σ_L / n (Thm 1), graine 20261214 |

## Résultats (14 déc. 2026)

1. **Lemme 1 appliqué à Leech.** Racine de P(σ) = 2·p(2)·2^{-σ} : σ_P = 13,41106969 ; pour la série complète
   13,41106971 (écart 1,8·10⁻⁸). C'est notre borne F2 (certifiée par Arb à 13,412). Pour Leech cette valeur n'est
   qu'une **borne supérieure** de sup Re ρ : l'égalité du Lemme 1 exige que les différences d'exposants log n soient
   indépendantes sur ℚ, ce qui échoue (log 4 = 2 log 2). Les auteurs le notent pour tout réseau rationnel
   (Remarque 3) et écrivent que σ_L y est « en général pas facile » à calculer.
2. **Formule générique appliquée à l'aveugle** (un seul plus court vecteur) : P(σ) = 4·2^{-σ} n'a aucune racine
   (P(σ) ≥ p(2)2^{-σ} > 4·2^{-σ}) : Leech a 98 280 paires de plus courts vecteurs à égale longueur, il n'est pas générique.
3. **Rang de Leech dans la loi limite** (en unités σ/n, n = 24) : borne haute certifiée 13,412/24 = 0,5588, plus grand
   Re ρ certifié 12,696/24 = 0,5290. Loi limite : médiane 0,830 ; quantiles 5 % 0,526, 10 % 0,551, 25 % 0,633, 75 % 1,257.
   P(σ{T_j} ≤ 0,5588) = 0,115 ; P(σ{T_j} ≤ 0,5290) = 0,056 (erreur d'échantillonnage ≈ ±0,004).
   Leech est donc dans les ~6 à 12 % les plus bas : **moins frustré que la plupart des réseaux aléatoires**, sans
   être au bord (E₈ : aucun zéro au-delà de n/2, soit σ/n ≤ 0,5).

## Limites

- Tier C : n = 24 est fini, la loi est la limite n → ∞ ; le modèle de Poisson décrit des réseaux aléatoires, pas Leech.
- Les quantiles au-dessus de 90 % sont tronqués par le plafond de la bissection (σ ≤ 6) : ne pas les utiliser ;
  la moyenne et l'écart-type affichés sont donc sous-estimés.
- Aucun résultat sur la valeur exacte de sup Re ρ pour Leech : ]12,6864 ; 13,412[ (correction du 14 déc. : 12,696 était le centre du carré, la borne certifiée est son bord gauche 12,6864 ; le rang 0,056 ci-dessus devient P(σ ≤ 12,6864/24), très proche).
