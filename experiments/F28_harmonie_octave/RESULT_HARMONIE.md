---
title: "Harmonie 1 — les zéros rebelles des cristaux chargés suivent l'« octave » 2π/log 2"
subtitle: "SocrateAI Lab, nuit du 18 au 19 décembre 2026 — producteur Claude ; non vérifié ; aucun palier promu"
lang: fr
geometry: margin=2.3cm
fontsize: 11pt
---

**Prédiction figée :** `PREREG_HARMONIE.md`, sha256 6c7cda0e…b2e8, figée avant le balayage de contrôle.
**Outil :** `zetascan` (Rust), même grille que le premier balayage.
**Données :** `h_nacl.txt`, `h_cscl.txt` et `h_zns.txt`, avec t entre 200 et 400 et σ entre 1,55 et 2,30.
**Analyse :** `analyse.py`.

# L'hypothèse

Les zéros rebelles se placent près des hauteurs t = k·T₂, avec T₂ = 2π/log 2 ≈ 9,0647. À ces hauteurs, la phase du
nombre premier 2, 2^(−it), revient à 1. En musique, multiplier une fréquence par 2 donne l'octave.

Cette hypothèse est née **après** avoir vu les 30 zéros de t ≤ 200. Ces données ne prouvent donc rien. Le test
ci-dessous porte uniquement sur 27 **nouveaux** zéros, trouvés entre t = 200 et t = 400.

# Résultats (hors échantillon, palier X)

| Prédiction | Mesure | Verdict |
|---|---|---|
| H1 : sel et CsCl, distance moyenne à k·T₂ < 0,15 | **0,048** (12 zéros sur 13 à moins de 0,1 ; test KS p = 1,7·10⁻⁸) | **confirmée** |
| H2 : blende, distance moyenne < 0,20 | 0,192 (6 sur 14 à moins de 0,1 ; p = 0,22) | confirmée de justesse, non significative |
| H3 : témoins T₃ = 2π/log 3 et T₅, distance > 0,20 | T₃ : 0,208 ; T₅ : 0,284 | **confirmée** (T₃ de justesse) |
| H4 : au moins 3 multiples k partagés par deux cristaux | k = 29, 36, 41 | **confirmée** |
| Minimum de 15 zéros | 27 | atteint |

Les trois cristaux réunis : distance moyenne de 0,123, et p = 3,2·10⁻⁶.

# Lecture

1. **Pour le sel et le chlorure de césium, l'effet est net.** Presque tous leurs zéros rebelles tombent à moins d'un
   dixième de période d'un multiple de 2π/log 2, aussi bien sur les 30 premiers zéros que sur les 13 nouveaux. Les
   périodes des premiers 3 et 5 ne montrent rien. La note de fond commune est l'octave, c'est-à-dire le premier 2.
   C'est cohérent avec la structure des cristaux : les charges ± séparent les normes paires des impaires, et la
   cancellation qui crée un zéro semble demander que la phase du premier 2 soit alignée.
2. **La blende est mixte.** Environ la moitié de ses zéros sont sur l'octave, les autres non. Mais plusieurs de ses
   zéros hors octave coïncident avec ceux de CsCl, à 0,02 près : 28,98 ; 31,72 et 31,75 ; 33,92 et 33,94 ;
   40,98 ; 43,06 et 43,04, en unités de T₂. Une explication possible : les deux zêtas contiennent la même pièce
   Z_BCC − Z_ℤ3. Ce n'est qu'une piste, à vérifier.
3. **Ce que ce n'est pas.** Ce n'est pas un facteur commun exact : les parties réelles diffèrent, les zéros ne sont
   donc pas identiques. C'est une préférence statistique de hauteur, en calcul flottant, avec une erreur de troncature
   heuristique.

# Suite (chacune pré-enregistrée)

1. Le mécanisme : séparer explicitement la phase du premier 2, en écrivant Z(s) = A(s) + 2^(−s)·B(s), et montrer
   que |A| ≈ |2^(−s) B| n'est possible qu'à 2^(−it) ≈ 1.
2. Le partage blende–CsCl : comparer les zéros de la pièce commune Z_BCC − Z_ℤ3 seule.
3. Certifier en Arb au moins un zéro « sur l'octave » de CsCl et un zéro « hors octave » de la blende.
4. Chercher dans la littérature, pour les séries de Dirichlet à facteurs dyadiques et les zéros alignés sur
   2πk/log 2. Ce phénomène pourrait être connu : aucune nouveauté n'est revendiquée.
