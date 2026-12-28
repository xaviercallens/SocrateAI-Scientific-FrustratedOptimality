# PREREG « Pince » — le bord des zéros comme nombre prouvé (28 déc. 2026)

Producteur : Claude (Opus 5.5, session mobile de Xav). Figé avant tout calcul de ce tour, sauf l'estimation
grossière du §0.3. Aucun palier posé ; vérificateur d'une autre famille dû.

## 0. Recherche de l'existant (faite avant d'écrire)

0.1 **Leech : la pince est déjà fermée.** `F8-A3` certifie σ*(Λ₂₄) = sup Re ρ = 12,926341700473371443… (largeur
4,26·10⁻³¹), atteint sur le tore de Bohr par la seule configuration χ(2) = −1, χ(p) = +1 (p impair). `F9-H1` ordonne
φ sur les 24 réseaux de Niemeier. Le zéro individuel certifié le plus à droite est en 12,7263 + 1401,98 i (`F21`).
**Correction de l'auteur de ce texte** : le 27 déc., il a présenté σ* ≈ 12,91 comme une heuristique flottante et
proposé de « pincer » Leech. C'était faux : le dépôt l'a déjà certifié. Ce PREREG ne refait pas Leech.
Ce qui reste ouvert d'après le dépôt (`FD-L1`, article §14) : **σ* est-il atteint par un zéro ?**

0.2 **Cristaux chargés : la pince est ouverte.** L'article 1 certifie des demi-plans sans zéro (NaCl 2,24 ; CsCl 2,310 ;
ZnS 2,200) et des zéros isolés (NaCl 1,7521 ; ZnS 1,7617 ; CsCl 1,8549). Aucun σ* n'est encadré pour un cristal.
L'article utilise déjà le tore de Bohr pour la borne haute (`F42`, « smooth torus »), pas pour la borne basse.

0.3 **Estimation grossière (palier X), faite avant de figer.**
- Leech : la racine de la configuration réelle χ(2) = −1 redonne 12,9263417005 (contrôle de compréhension, pas
  un résultat).
- NaCl : Z = Σ (−1)ⁿ r₃(n) n⁻ˢ, tronquée à n ≤ 6·10⁴, configurations réelles ±1 sur les 10 premiers ≤ 29 :
  le plus grand σ où une configuration change de signe est **1,803** (configuration (+,−,−,+,−,+,−,+,+,−)).
  Queue à σ = 2 de l'ordre de 0,02 : estimation fragile.

0.4 **Littérature à vérifier (†, de mémoire).** Théorème d'équivalence de Bohr (séries de Dirichlet équivalentes :
mêmes adhérences de valeurs sur chaque droite verticale de convergence absolue) ; Righetti 2017 pour un énoncé
moderne. À lire **avant** PB.

## PC — Blende : 2,196 ou 2,2065 ? (d'abord, lecture et rejeu seulement)

Le rejeu du tour 10 (PR 57) annonce S(2,196) < 1 < S(2,195) ; `F41` donne une dominance à 2,2065 et `F42` un
demi-plan certifié à 2,200 avec six bandes en échec sous 2,200.
- **PC1 (prédiction figée)** : les deux nombres mesurent des choses différentes (S n'est pas l'équation de
  dominance de F41, ou la queue est traitée autrement). Si c'est la même quantité, l'un des deux calculs est faux.
- Livrable : une page qui dit laquelle, avec la ligne de code. **Ne rien modifier dans l'article.**

## PA — Leech : σ* n'est pas atteint

**Énoncé visé.** Aucun zéro ρ de ζ_Λ₂₄ ne vérifie Re ρ = σ*.

**Plan.**
1. Lire `F8-A3` et noter ce qui est certifié exactement : (a) que F(σ*, ·) s'annule **seulement** au point
   θ* = (θ₂ = π, θ_p = 0) du tore, ou (b) seulement que θ* maximise une configuration réelle.
2. Si (b) : prouver (a). Piste : montrer |F(σ*, θ)| > 0 pour θ ≠ θ*, par un minorant de la partie réelle
   (dominance du terme a(2)·2^{−σ*} corrigée) sur un recouvrement du tore tronqué, avec la queue bornée
   (méthode de `F42`).
3. Lemme de non-réalisation, à formaliser en Lean (Mathlib) : il n'existe pas de t réel avec 2^{−it} = −1 et
   3^{−it} = 1. Preuve : t = 0 donne 2⁰ = 1 ≠ −1 ; sinon t·log 2 = (2k+1)π et t·log 3 = 2mπ donnent
   2^{2m} = 3^{2k+1}, impossible par parité.
4. Conclusion : si Re ρ = σ*, alors F(σ*, (p^{−i Im ρ})_p) = 0, donc ce point est θ*, contradiction avec 3.

**Prédictions figées.**
- **PA1** : `F8-A3` établit (b) et non (a) (je ne sais pas ; je parie sur (b)).
- **PA2** : (a) est vrai et se certifie avec la méthode de `F42` en moins de 48 h-cœur.
- **PA3** : le lemme 3 compile en Lean avec les axiomes standard, en moins de 40 lignes.
**Risque.** Un point du tore de dimension infinie : le minorant doit tenir uniformément pour les premiers
au-delà de la troncature. C'est le point dur ; l'écrire s'il bloque.

## PB — Cristaux : une mâchoire basse par le tore

**Principe (à vérifier en 0.4).** Pour θ fixé, la série tordue F_θ(s) = Σ b(n) χ_θ(n) n⁻ˢ est équivalente à Z au
sens de Bohr. Dans le demi-plan de convergence absolue (Re s > 3/2 pour les cristaux, car r₃(n) = O(n^{1/2+ε})),
un zéro simple certifié s₀ de F_θ entraîne des zéros de Z aussi près qu'on veut de la droite Re s = Re s₀.
Donc **σ*(Z) ≥ Re s₀**.

**Calcul.** Balayage des configurations (réelles puis complexes) sur les premiers ≤ 29 ; pour les meilleures,
recherche d'un zéro de F_θ (étage X), puis certificat Arb par principe de l'argument (chaîne de `F45`), queue
bornée rigoureusement. NaCl d'abord, puis CsCl et ZnS.

**Prédictions figées.**
- **PB1** : pour NaCl, un zéro certifié d'une série tordue avec Re s₀ ≥ 1,79 (au-dessus du zéro certifié 1,7521
  de l'article 1).
- **PB2** (pari, 50/50) : avec des angles complexes, Re s₀ ≥ 1,85 pour NaCl.
- **PB3** : après ce tour, l'écart entre mâchoire basse et demi-plan certifié reste > 0,30 pour NaCl.
- **PB4** : l'ordre des trois cristaux par mâchoire basse n'est pas celui de leurs demi-plans (CsCl le plus
  haut en demi-plan ; je ne prédis pas qu'il le soit en bas).

**Contrôles (tous exécutés au dry run).**
- Positif : la même chaîne appliquée à Leech, configuration θ*, retrouve une mâchoire basse dans
  [12,925 ; 12,9264].
- Négatif : A₂ (produit eulérien, φ ≤ 0) : aucune série tordue n'a de zéro certifié avec Re s ≥ 1,05.
- Non-vacuité : avec θ = 0, la chaîne retrouve le zéro 1,75209738616538 + 9,41645709877172 i de NaCl.
- Mutant : un certificat volontairement faussé (queue sous-estimée de moitié) doit être refusé par le vérificateur.

## Ce qui ne sera pas dit

- Aucun « σ* du sel » tant que les deux mâchoires ne se touchent pas.
- Aucune lecture physique du bord des zéros sans théorème qui la relie à une grandeur mesurée.
- Rien sur l'article 1 publié sans décision de Xav.
