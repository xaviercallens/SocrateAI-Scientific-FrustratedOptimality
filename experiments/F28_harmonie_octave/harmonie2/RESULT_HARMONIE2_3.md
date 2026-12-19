---
title: "Harmonies 2 et 3 — chaque cristal joue l'intervalle de ses deux premières couches"
subtitle: "SocrateAI Lab, nuit du 18 au 19 décembre 2026 — producteur Claude ; non vérifié ; aucun palier promu"
lang: fr
geometry: margin=2.3cm
fontsize: 11pt
---

**Prédictions figées :**

- `PREREG_HARMONIE2.md`, sha256 49d13ffe…75ab, avant tout calcul sur ces matériaux ;
- `PREREG_HARMONIE3.md`, sha256 5c9bfacb…ed46, avant le résultat de la fluorite et avant les nouvelles fenêtres.

**Outil :** `zetascan` en Rust. Les nouveaux matériaux sont `perov`, `fluor`, `tri3d`, `stripe`, `check2` et `tri2`.
Leurs coefficients ont été vérifiés.

**Contrôle du code (palier B) :** les deux factorisations exactes en 2D sont reproduites à 10⁻¹¹ près en s = 2,5 :

- damier : −4(1 − 2^(1−s)) ζ(s) β(s) ;
- triangulaire √3×√3 : −6(1 − 3^(1−s)) ζ(s) L(s, χ₋₃).

# Harmonie 2 : verdicts

| Hypothèse figée | Mesure | Verdict |
|---|---|---|
| H2, décisive : le cristal « 3-adique » s'aligne sur 2π/log 3 et pas sur 2π/log 2 | T₃ : **0,056** (p = 1,4·10⁻⁸) ; T₂ : 0,292 | **confirmée** |
| H4 : damier 2D et triangulaire 2D sans zéro rebelle (σ ≥ 1,05, t ≤ 150) | 0 et 0 | **confirmée** (contrôle du code) |
| H1 : pérovskite et fluorite alignées sur 2π/log 2 | pérovskite 0,370 ; fluorite 0,199 | **réfutée** |
| H3 : stripe aligné sur rien | T₂ 0,152 ; T₃ 0,115 (p = 7·10⁻⁶) | **réfutée** |

La règle « charge fonction de la norme modulo p ⇒ octave du premier p » est donc **trop étroite**.

# Ce que montrent les données (post hoc, palier X)

Dans chaque matériau, l'alignement le plus fort se fait sur T = 2π/log(n₂/n₁). Ici n₁ < n₂ sont les **deux premières
couches de charges opposées** de la série de Dirichlet.

| Matériau | Premières couches opposées | Intervalle | Nom musical | Distance moyenne |
|---|---|---|---|---|
| Sel NaCl | −6·1^(−s), +12·2^(−s) | 2/1 | octave | 0,016 |
| CsCl | −8·3^(−s), +6·4^(−s) | 4/3 | quarte | 0,070 |
| Blende ZnS | −4·3^(−s), +12·8^(−s) | 8/3 | onzième (octave + quarte) | 0,054 |
| Pérovskite | −24·2^(−s), +32·3^(−s) | 3/2 | quinte | 0,050 |
| « 3-adique » | −12·2^(−s), +16·3^(−s), ou 1 contre 3 | 3/1 | douzième (octave + quinte) | 0,056 |
| Stripe | +2·1^(−s), −4·2^(−s), −8·3^(−s) | 2/1 et 3/1 | octave et douzième | 0,15 et 0,12 |

Cela explique aussi pourquoi la blende paraissait « mixte » sur l'octave : elle joue la onzième, pas l'octave.

# Harmonie 3 : tests de la règle des intervalles

| Test figé | Mesure | Verdict |
|---|---|---|
| T1 : fluorite sur 8/3 | **0,044** (p = 2·10⁻⁷), meilleur que T₂ et T₃ | confirmé, **mais pas indépendant** (voir ci-dessous) |
| T2 : pérovskite, t ∈ [150, 300], sur 3/2 | **0,056** (p = 1,4·10⁻⁴), 6 zéros sur 8 à moins de 0,1 | **confirmé hors échantillon** |
| T3 : blende, t ∈ [400, 500], sur 8/3 | **0,032** (p = 3·10⁻⁶), 7 zéros sur 7 | **non concluant au sens du protocole** : seulement 7 zéros pour un minimum de 8, alors que l'alignement est très fort |

**Correction sur T1.** La zêta de la fluorite est exactement le double de celle de la blende. Les deux sous-réseaux de
fluor sont images l'un de l'autre par inversion, donc ils ont les mêmes normes. Les deux matériaux ont alors les mêmes
zéros, ce qu'on retrouve numériquement : 12,304 ; 26,348 ; 32,038… T1 n'est donc pas un test indépendant, même si la
prédiction était figée avant de voir le résultat. On l'aurait vu en calculant l'estimation avant de figer (skill §0.3).

# Lecture

1. **Le mécanisme.** Un zéro rebelle demande que les deux couches dominantes de charges opposées se compensent. Leurs
   phases, t·log n₁ et t·log n₂, doivent alors être dans un rapport fixe. Les zéros reviennent donc à chaque tour de
   t·log(n₂/n₁), c'est-à-dire tous les 2π/log(n₂/n₁). C'est un argument de terme dominant (palier C), pas une preuve.
2. **Pourquoi des intervalles pythagoriciens ?** Les premières couches d'un cristal sont de petites normes : 1, 2, 3,
   4, 8. Leurs rapports sont donc des rapports simples : 2/1, 3/2, 4/3, 8/3. C'est en partie une conséquence directe de
   la géométrie des proches voisins, et non un mystère. Mais l'image est juste : chaque cristal joue l'intervalle formé
   par ses premiers voisins de signes opposés. Le sel joue l'octave, la pérovskite la quinte, CsCl la quarte.
3. **Le cas 2D.** Quand la zêta se factorise exactement, l'harmonie existe aussi, mais exactement sur la droite
   Re s = 1, sans aucun zéro rebelle. En 3D, l'absence de factorisation pousse ces zéros à droite.

# Limites et suite

- Tout est en flottant (palier X), avec une erreur de troncature heuristique. Les zéros ne sont pas certifiés.
- La règle des intervalles est post hoc. Un seul test hors échantillon indépendant l'a confirmée (la pérovskite) ; la
  blende va dans le même sens mais reste non concluante.
- Suite : un nouveau tour pré-enregistré sur des matériaux **nouveaux**, avec des couches dominantes variées. Par
  exemple l'anti-fluorine, des spinelles simplifiés, ou des ordres de charge sur ℤ³ choisis pour donner les rapports
  5/4 ou 5/3 (tierces). Puis la certification Arb d'un zéro par intervalle.
- Recherche bibliographique à approfondir avant toute revendication.
