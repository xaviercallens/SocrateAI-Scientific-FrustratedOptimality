# Addendum daté a1 à PREREG_PC0 (29 déc. 2026), après les calculs de §4 et avant P = 401, 797, 1597

Producteur : Claude. PREREG_PC0 n'est pas modifié. Tag `prereg/SIGMA-PC-0a1`.

## Ce qui est déjà vu (étage 0, N = 2·10⁵, 64 départs)

σ_max(41) = 1,8701, σ_max(97) = 1,8972, σ_max(199) = 1,9173 ; les 64 départs donnent chaque fois la même valeur. Les
prédictions de PREREG_PC0 sont notées dans RESULT_PC0.md. σ_max croît encore avec P : un nouveau tour est nécessaire pour savoir
si cette croissance se tasse.

## Modèles figés avant calcul (ajustés sur les trois points ci-dessus)

- M1, puissance : σ_max(P) = σ∞ − C P^{−α}, ajustement exact : α = 0,149, C = 0,391, σ∞ = 2,095. Prévoit 1,9349 (P = 401),
  1,9505 (797), 1,9648 (1597).
- M2, logarithme : σ_max(P) = 1,7594 + 0,02993 ln P. Prévoit 1,9388 (401), 1,9593 (797), 1,9802 (1597).
- Heuristique : les premiers de (P, 2P] apportent environ Σ r₃(p) p^{−σ} ∝ P^{3/2−σ}/ln P, donc une croissance qui ralentit
  sans s'arrêter avant σ*.

## Prédictions (probabilités subjectives)

- A1 : σ_max(401) ∈ [1,930 ; 1,942]. 70 %.
- A2 : σ_max(797) ∈ [1,945 ; 1,962]. 65 %.
- A3 : σ_max(1597) ∈ [1,955 ; 1,985]. 60 %.
- A4 : le modèle le plus proche des trois nouveaux points est M1 (le tassement est plus fort que logarithmique). 50 %.
- **Bras concurrent H_sat** (repris) : σ_max(797) − σ_max(199) < 0,01.
- **Bras faux de la croissance** : si σ_max(1597) ≥ 2,24, c'est un bug ou une troncature trompeuse, car F33 certifie qu'il n'y a
  aucun zéro pour σ ≥ 2,24.
- Lecture de σ∞ : M1 donne une **extrapolation** (palier X/C), jamais une valeur de σ*. Elle n'est rapportée qu'avec l'écart entre
  M1 et M2.

## Méthode

Identique à PREREG_PC0 §4, sauf : 16 départs pour P ≥ 401 (les 16 premiers tirages de la même graine ; à l'étage 0, les 64 départs
donnaient tous la même valeur), argument ajouté à `pc_search.py` pour cela. P = 401 et 797 avec N = 10⁵ et 2·10⁵ ; P = 1597 avec
N = 2·10⁵ seulement. Plafond inchangé (6 h-cœur au total pour la piste).
