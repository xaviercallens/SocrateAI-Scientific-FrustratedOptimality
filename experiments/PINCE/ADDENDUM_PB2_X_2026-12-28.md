# Addendum daté au PREREG `prereg/PINCE` — PB2, étage X (angles complexes), 28 déc. 2026, avant tout calcul

Producteur : Claude. Le PREREG n'est pas modifié ; PB2 y est figée : « avec des angles complexes, Re s₀ ≥ 1,85 pour NaCl »
(pari 50/50). Ce texte fige le protocole de l'**étage X** (flottant, aucun certificat) avant tout calcul ; tag `prereg/PINCE-PB2-X`.

## 1. Quantité estimée

σ_C(N) = le plus grand σ ∈ [1,75 ; 2,40] pour lequel la série tronquée et lissée
F_N(σ, φ) = Σ_{n ≤ N} b(n) (1 − n/N)² n^{−σ} exp(i Σ_p φ_p v_p(n))
s'annule en un point φ du tore des 12 premiers premiers (2 à 37 ; les autres à χ(p) = 1). χ est complètement multiplicatif,
|χ(p)| = 1. C'est la même troncature et le même lissage que `PB/x_scan.py` ; seule change la liberté des phases.

## 2. Méthode (figée)

Pour chaque σ : Gauss–Newton à norme minimale sur (Re F, Im F) ∈ R², à 12 inconnues, depuis 64 départs aléatoires (graine fixée)
et depuis la meilleure configuration réelle de l'étage X. Un zéro est déclaré si |F| < 10⁻¹² |F|_ref, où |F|_ref = Σ |b(n)| n^{−σ}
tronquée. Balayage par pas de 0,01, puis bissection au pas 10⁻⁴ sur le dernier σ qui a un zéro. Ce n'est qu'une **minoration
heuristique** de σ_C(N) : ne pas trouver de zéro ne prouve pas qu'il n'y en a pas. On fait N = 200 000 et N = 100 000 ; la
dérive est l'écart entre les deux.

Cristaux : NaCl (cible de PB2), puis CsCl et ZnS (à l'aveugle, rien n'est prédit pour eux).

## 3. Lecture de PB2 à l'étage X (figée)

- Si σ_C(N) ≥ 1,85 pour N = 200 000 et pour N = 100 000 : l'étage X va dans le sens de PB2. PB2 reste non tranchée, car il faut un
  certificat (principe de l'argument, autre lot).
- Si les deux sont < 1,85 : l'étage X va contre PB2.
- Sinon : l'étage X est indécis.

## 4. Contrôles et bras faux

- **Négatif (A₂)** : produit eulérien, aucun zéro sur le tore pour σ > 1. Prédiction : aucun zéro trouvé pour σ ≥ 1,05. Un seul zéro
  trouvé signale que le détecteur voit des artefacts de troncature, et invalide la lecture de §3.
- **Positif** : pour NaCl, σ_C(N) ≥ σ_R(N) = 1,8028, car une configuration réelle s'annule déjà là. Si la recherche ne retrouve pas
  au moins σ_R, elle est trop faible, et la lecture de §3 n'est pas faite.
- **Bras concurrent** : σ_C = σ_R (les phases n'apportent rien, comme pour Leech). Il gagne si σ_C(N) − σ_R(N) < 0,005 pour les deux N.
