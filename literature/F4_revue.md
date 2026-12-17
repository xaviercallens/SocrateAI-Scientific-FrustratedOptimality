# F4 — revue de littérature : zéros de la zêta d'Epstein de Leech dans Re s > 12

Date : 16 décembre 2026. Statut : **recommandation de l'agent producteur, verdict humain en attente**
(porte humaine, règle 3 de `AGENTS.md` ; échelon F4 de `program/GOAL.md`). Rédigée par Claude.
Aucune recherche n'a encore été rejouée par un second agent. Cette revue complète `literature/F1_revue.md`
et `experiments/LIT_REVIEW_2026-12/REPORT.md` (§ I3, I4, I5), et **corrige** un point de ces deux textes.

Normalisation : Z(s) = Σ_{x≠0} (|x|²/2)^{-s} = 2^s ζ_Λ(s) = (65520/691)(ζ(s)ζ(s−11) − L(Δ,s)).
Z et ζ_Λ ont les mêmes zéros ; le demi-plan de convergence absolue est Re s > 12. Steuding (2007),
Proskurin (2012) et Nakamura–Pańkowski (2016) utilisent cette même fonction (à une constante près),
donc leurs énoncés « Re s > 12 » se comparent directement aux nôtres.

## Questions

1. Des zéros explicites de la zêta de Leech dans Re s > 12 sont-ils connus, calculés ou certifiés ?
2. La borne de dominance (F2, σ₀ = 13,412) ou une estimation de sup Re ρ pour Leech est-elle connue ?
3. Un théorème général (Davenport–Heilbronn, Bombieri–Ghosh, Saias–Weingartner, Kaczorowski–Perelli,
   Righetti, Bombieri–Hejhal) couvre-t-il déjà Z(s) = (65520/691)(ζ(s)ζ(s−11) − L(Δ,s)) ?

## Recommandation de verdict (à trancher par un humain)

**Partiellement connu.** Deux sources, manquées par F1 et par la revue I3/I4, changent le cadrage :

- **Proskurin 2012** a calculé numériquement **3 200 000 zéros** de la zêta de Leech dans le quadrant
  Re s ≥ 6, 0 ≤ Im s ≤ 1 845 107, tous simples, de parties réelles comprises entre 11,13 et 12,85 ;
  son histogramme (fig. 1) couvre [11,0 ; 12,9] et contient donc des zéros dans Re s > 12. Le calcul
  n'est pas certifié et ne donne aucune table de valeurs.
- **Nakamura–Pańkowski 2016** (Corollaire 1.6 et le paragraphe qui suit) **démontrent** que
  ζ(s; L24) = (65520/691)(ζ(s)ζ(s−11) − L(s;Δ)) a une infinité de zéros dans σ > 12 (au moins ≫ T zéros
  avec 12 < Re s < 12 + δ et 0 ≤ Im s ≤ T, pour tout δ > 0). Ils nomment explicitement le Leech et
  citent Proskurin.

Par question :

| Question | Recommandation | Source la plus forte |
|---|---|---|
| (1) existence d'une infinité de zéros dans Re s > 12 | **CONNU** (théorème) | Nakamura–Pańkowski 2016, Cor. 1.6, p. 4 |
| (1) zéros calculés numériquement dans Re s > 12 | **CONNU** (2012, 3,2 millions de zéros, sans table) | Proskurin 2012, p. 219–220 |
| (1) zéros **certifiés** (Arb, principe de l'argument), positions explicites | **NON TROUVÉ** | — |
| (2) méthode de la borne de dominance | **CONNUE** (argument élémentaire classique) | Titchmarsh §9.41 (cité par Righetti 2017) ; Mantovanelli 2026 (« triangle-inequality boundary » de Mora) |
| (2) valeur σ₀ = 13,412 pour Leech | **NON TROUVÉE** | — |
| (2) valeur de sup Re ρ pour Leech (A3 : 12,92634170047337…) | **NON TROUVÉE** ; la **méthode** (équation extrémale sur le tore de Bohr) est **connue** | Bombieri–Ghosh 2011, Th. 7 ; σ* = 2,3822861089… (Bombieri–Ghosh 2011, §6, p. 41, calcul en virgule flottante à 20 chiffres ; densité des parties réelles jusqu'à σ* : Righetti, thèse p. 66, cité dans Righetti 2017, arXiv v2 p. 4) [corrigé le 17 déc. 2026, voir la note en fin de fichier] ; Arias de Reyna–van de Lune 2012 ; Mantovanelli 2026 |
| (2) estimation empirique de sup Re ρ | **CONNUE** de fait : max observé 12,85 jusqu'à Im s ≤ 1,8·10⁶ (non certifié) | Proskurin 2012 |
| (3) théorème général couvrant Leech | **OUI** : Nakamura–Pańkowski 2016 Cor. 1.6 (appliqué au Leech par les auteurs) ; Pańkowski–Righetti 2023 Th. 2 s'applique aussi (vérification de l'agent, voir ci-dessous) | NP16 ; PR23 |

Ce qui reste plausiblement nouveau, sous réserve des Limites : (a) un **certificat** par zéro (51 carrés
Arb, Im s ≤ 1000) ; (b) la borne **certifiée** σ₀ = 13,412 (valeur) ; (c) la valeur **certifiée** de
sup Re ρ (A3, crochet de largeur 4·10⁻³¹) et son point extrémal (z₂ = −1, z_p = +1 pour p ≥ 3), qui
diffère du point « toutes phases alignées » des cas binaires de Bombieri–Ghosh (Lemme P2 d'A3).
Aucun de ces trois points n'est un théorème nouveau de théorie analytique des nombres : ce sont des
calculs certifiés d'instances d'une méthode connue.

## Sources (niveau de lecture)

Niveaux : **T** = texte intégral lu (ou les pages indiquées) ; **R** = résumé ou recension seulement.

| Source | Contenu utile pour F4 | Lu |
|---|---|---|
| **N. V. Proskurin**, « О нулях дзета-функции решётки Лича » (Sur les zéros de la fonction zêta du réseau de Leech), *Zap. Nauchn. Semin. POMI* 404 (2012) 214–221 ; trad. *J. Math. Sci.* 193 (2013) 124–128, DOI 10.1007/s10958-013-1440-4, zbl 1293.11094 ; [mathnet znsl5269](https://www.mathnet.ru/eng/znsl5269) | Éq. (16) : ζ_Leech(s) = ζ(s)ζ(s−11) − L_Δ(s) (= Z/c). Symétries s ↔ 12 − s et s ↔ s̄ ; quadrant Re s ≥ 6, Im s ≥ 0. « dans les limites Im s ≤ 1845107, il y a dans le quadrant 3200000 zéros. Tous ces zéros sont simples, et leurs parties réelles sont entre 11,13 et 12,85 » (p. 219, notre traduction). Fig. 1 : histogramme des parties réelles sur [11,0 ; 12,9] par pas de 0,01. Zéros concentrés près de Re s = 23/2 (explication heuristique : proximité des zéros de ζ(s−11)). Méthode : équation fonctionnelle approchée de Lavrik et produit eulérien tronqué pour L_Δ si Re s > 8 ; aucune arithmétique d'intervalles, aucune table, aucune mention de Davenport–Heilbronn. Cite Ramachandra–Sankaranarayanan (≍ T log T zéros près de 23/2). | **T** (pp. 214–221, original russe, texte extrait du PDF mathnet) |
| **T. Nakamura, Ł. Pańkowski**, « Value distribution for the derivatives of the logarithm of L-functions from the Selberg class in the half-plane of absolute convergence », *J. Math. Anal. Appl.* 433 (2016) 566–577, DOI 10.1016/j.jmaa.2015.08.003, [arXiv:1501.02045](https://arxiv.org/abs/1501.02045) | Cor. 1.6 : si L₁, L₂ ∈ S_A et lim (1/π(x)) Σ_{p≤x} |a₁(p) − a₂(p)|² = κ > 0, alors c₁L₁ + c₂L₂ a ≫ T zéros dans 1 < σ < 1 + δ. P. 4 : « ζ(s; L24) = (65520/691)(ζ(s)ζ(s−11) − L(s;Δ)) [has] infinitely many zeros for … σ > 12 », avec lim (1/π(x)) Σ |p^{-11} + 1 − τ(p)p^{-11}|² = 1 ; « it is already known that … ζ(s;L24) vanish[es] in the half-plane … σ > 12 from the numerical computations … [24, Fig. 1] » ([24] = Proskurin). | **T** (arXiv v5, pp. 1–12 ; version de la revue non lue) |
| **Ł. Pańkowski, M. Righetti**, « Zeros of L(s)+L(2s)+⋯+L(Ns) in the region of absolute convergence », *J. Number Theory* 242 (2023) 647–659, [arXiv:1909.08301](https://arxiv.org/abs/1909.08301), zbl 1506.11116 | Th. 2 : si f est une série de Dirichlet absolument convergente pour σ ≥ 1, de logarithme uniformément borné, et L vérifie (I)–(III), alors L + f a une infinité de zéros dans σ > 1. Remarque de l'introduction : une combinaison de **deux** termes est « much easier » (quotient de deux fonctions L). Ne mentionne ni Epstein ni Leech. | **T** (arXiv v1, pp. 1–7) |
| **M. Righetti**, « On the density of zeros of linear combinations of Euler products for σ > 1 », *Algebra Number Theory* 11 (2017) 2131–2163, [arXiv:1506.05716](https://arxiv.org/abs/1506.05716) | Th. 1.1 : la conjecture de Bombieri–Ghosh (parties réelles denses dans [1, σ*]) est fausse en général ; Th. 1.3 (Jessen–Tornehave) : nombre fini de bandes sans zéro et de droites isolées ; Th. 4.1 / 1.4, Cor. 1.1 : pas de droite isolée, densité dans [σ* − η, σ*] ; Pour une fonction de type Davenport–Heilbronn, σ* = 2,3822861089… (Bombieri–Ghosh 2011, §6, p. 41, calcul en virgule flottante à 20 chiffres ; densité des parties réelles jusqu'à σ* : Righetti, thèse p. 66, cité dans Righetti 2017, arXiv v2 p. 4) [corrigé le 17 déc. 2026, voir la note en fin de fichier]. Cite Titchmarsh §9.41 pour la finitude de σ*. | **T** (pp. 1–7, 10, 14, 16, 20–23) |
| **M. Righetti**, « Zeros of combinations of Euler products for σ > 1 », *Monatsh. Math.* 180 (2016) 337–356, [arXiv:1412.6331](https://arxiv.org/abs/1412.6331) | Th. 3 (classe E, orthogonalité, m_{F,F} > 0) ; résume Davenport–Heilbronn, Conrey–Ghosh (Δ²), Kaczorowski–Kulas, Saias–Weingartner, Booker–Thorne. Ne s'applique pas tel quel à Leech : après décalage s ↦ s + 11, ζ(s+11) et L(Δ, s+11) ont m_{F,F} = 0. | **T** (pp. 1–7, 9–11, 13–16) |
| **E. Bombieri, A. Ghosh**, « Around the Davenport–Heilbronn function », *Uspekhi Mat. Nauk* 66:2 (2011) 15–66 ; *Russian Math. Surveys* 66 (2011) 221–270, zbl 1247.11116, [mathnet rm9410](https://mathnet.ru/eng/rm9410) | §2 : Davenport–Heilbronn pour Epstein binaire (h pair / impair) ; Bombieri–Mueller (σ* pour le discriminant −20) ; conjecture de densité dans (1, σ*) (p. 25). §5, Th. 7 : σ(ξ, q) = sup des parties réelles des zéros, **caractérisé par une équation** Σ_{p≡2,3 (5)} arctan(p^{-σ}) = π/2 − |θ| (ξ réel), obtenue en réduisant le zéro d'une combinaison de **deux** fonctions L au logarithme de leur quotient et en prenant les phases extrémales (Kronecker). C'est la méthode d'A3. Aucune mention de réseaux de rang > 2 ni du Leech. | **T** (pp. 17–25 et 36–38 de l'original russe, passages cherchés par mots-clés dans le texte extrait du PDF mathnet ; le reste non lu) |
| **J. Steuding**, « On the value-distribution of Epstein zeta-functions », *Publ. Mat.* 51 (2007), vol. extra, 221–244, zbl 1183.11057, [pdf](https://ddd.uab.cat/pub/pubmat/pubmat_a2007vEXTRA/pubmat_a2007vextrap221.pdf) | Éq. (5) : ζ(s;L24) = (65520/691){ζ(s)ζ(s−11) − L(s;Δ)} ; « Nothing definite is known about the distribution of zeros of the function (5) » (p. 223). Th. 2, (14) : N_c⁺((n−1)/2 + ε, T) ≪ T, donc O(T) zéros dans Re s > 11,5 + ε jusqu'à la hauteur T (cohérent avec 51 zéros pour T = 1000 et 3,2·10⁶ pour T = 1,8·10⁶). | **T** (pp. 221–228) |
| **M. Mantovanelli**, « The right edge of the zero set of the Fibonacci zeta function », [arXiv:2609.04993](https://arxiv.org/abs/2609.04993) (2026) | Calcule exactement le bord droit σ_F = 0,7431633987… (zéros de Z_F dans Re s > 0) par un problème extrémal sur un tore fini + réalisation des phases + Kronecker/Hurwitz/Rouché ; compare au bord « triangle-inequality » η = 0,7570… de Mora (analogue de notre F2). Montre {Re ρ} = [0, σ_F] et que le bord n'est pas atteint. Précédent méthodologique direct d'A3, autre fonction. | **T** (pp. 1–11, 14–18, 22–24) |
| Strömbergsson–Södergren, [arXiv:1305.1333](https://arxiv.org/abs/1305.1333) | Définit σ_L ; calcul « in general not an easy task » pour L rationnel ; Lemme 1 = notre équation de dominance (voir LL-10). | T (pp. 1–3, 7–9 ; lecture antérieure, I4) |
| Arias de Reyna–van de Lune, *J. Math. Anal. Appl.* 396 (2012), [arXiv:1107.5134](https://arxiv.org/abs/1107.5134) | sup des σ tels que ζ(σ+it) = 1 par le point extrémal z₂ = −1, z_p = +1 (Lemme 2.1) : même point extrémal qu'A3. | T (pp. 1–6, 10–11 ; lecture antérieure, I5) |
| Booker–Thorne, *ANT* 8 (2014), [arXiv:1306.6362](https://arxiv.org/abs/1306.6362) | Formes paraboliques d'un même poids ; ne couvre pas Eisenstein + cuspidale. | T (pp. 1–12 ; lecture antérieure, I3) |
| Nakamura–Pańkowski, « On zeros and c-values of Epstein zeta-functions », *Šiauliai Math. Semin.* 8(16) (2013) 181–195, zbl 1334.11026 | Valeurs c dans Re s > (n−1)/2 ; zéros de ζ(s, I_{2k}) dans k − 1/2 < Re s < k (k ≠ 1, 2, 4). Bande sous n/2, pas notre demi-plan. | R (recension zbMATH) |
| Bombieri–Mueller, *Forum Math.* 20 (2008) 359–385, zbl 1217.11040 | σ* et exposant de convergence des zéros sur Re s = σ* pour Epstein binaire de nombre de classes 2 (discriminant −20). | R (via Bombieri–Ghosh p. 24) |
| Davenport–Heilbronn, *J. London Math. Soc.* 11 (1936) 181–185, 307–312 | Epstein binaire, h > 1 : infinité de zéros dans Re s > 1. | R (via Steuding p. 224, Bombieri–Ghosh §2, Righetti) |
| Saias–Weingartner, *Acta Arith.* 140 (2009), [arXiv:0807.0783](https://arxiv.org/abs/0807.0783) | Coefficients périodiques ; argument de Brouwer repris par Pańkowski–Righetti Th. 2. | R (via PR23 §3 et Righetti 2016 p. 2–3) |
| Kaczorowski–Kulas, *Monatsh. Math.* 150 (2007) 217–232 | Combinaisons de fonctions L de Dirichlet : zéros dans 1/2 < σ < 1 (universalité). Autre région. | R (via Righetti 2016 p. 2) |
| Bombieri–Hejhal, *Duke Math. J.* 80 (1995) | Presque tous les zéros sur la droite critique (sous GRH) pour des combinaisons de même équation fonctionnelle. Autre région. | R (via Righetti 2017 p. 6, Steuding p. 223) |
| Steuding, « Quadratic forms, associated zeta-functions, and aspects of their value-distribution », Voronoï's impact… (2014), zbl 1331.11079 | Seul citant zbMATH de Steuding 2007 ; résumé : ensembles de zéros de ζ(s;Q) et ζ(s;Q⁻¹). Rien sur Leech dans le résumé. | R |

## Vérifications faites par l'agent (non publiées, à relire)

1. **Pańkowski–Righetti Th. 2 s'applique à Leech.** Posons u = s − 11 (Re s > 12 ⇔ Re u > 1),
   L(u) = ζ(u)ζ(u+11), f(u) = −L(Δ, u+11). (I) : coefficients σ_{−11}(n) ≤ ζ(11), convergence absolue
   pour σ > 1. (II) : b(p^k) = (1 + p^{−11k})/k ≤ 2, donc θ = 0 < 1/2. (III) : Σ_p (1 + p^{−11})p^{−σ} → ∞
   quand σ → 1⁺. f : |τ(n)| n^{−11} ≤ d(n) n^{−11/2}, convergence absolue pour σ ≥ 1 ; log(−L(Δ, w)) =
   πi + Σ_p Σ_k (α_p^k + β_p^k)/(k p^{kw}) avec |α_p| = p^{11/2} (Deligne) et Re w ≥ 12, donc
   |log f| ≤ π + Σ_p Σ_k 2p^{−6,5k}/k, borné. Conclusion : infinité de zéros dans Re s > 12, comme NP16.
2. **Structure des parties réelles (Righetti 2017).** Le Th. 1.4 ne s'applique pas tel quel (F₂ = L(Δ, u+11)
   a m_{2,2} = 0). Mais sa preuve passe par le Th. 4.1 appliqué à F = F₁/F₂ = ζ(u)ζ(u+11)/L(Δ, u+11) = 1/G
   (notation d'A3), qui vérifie (I), (II) et (4.1) avec κ = 1 (a_F(p) = 1 + p^{−11} − τ(p)p^{−11}). On
   obtiendrait : aucune droite verticale isolée de zéros dans Re s > 12, et, par l'argument du Cor. 1.1,
   des parties réelles de zéros denses dans [σ* − η, σ*] pour un η > 0. Cela s'accorde avec le
   Théorème R(b) d'A3. **Inférence de l'agent, Tier C au mieux, non relue.**
3. **Cohérence numérique.** Proskurin : max Re ρ observé 12,85 jusqu'à Im s ≤ 1,8·10⁶. Nos bornes :
   Re ρ > 12,6864 (zéro certifié, Im s ≈ 875) et sup Re ρ ∈ [12,926341700473371443327716103128143 ;
   …128569] (A3). 12,6864 < 12,85 < 12,9263 : aucune contradiction. Par la cuspide diophantienne
   (Mantovanelli Prop. 7.3 pour son cas), il est attendu que les zéros proches de σ* soient très hauts ;
   un maximum de 12,85 à la hauteur 1,8·10⁶ n'est donc pas surprenant. Comparaison individuelle
   impossible : Proskurin ne publie aucune valeur de zéro.

## Ce que cela implique pour nos énoncés (propositions, porte humaine)

1. **README, « Premier résultat »** : l'existence de zéros dans Re s > 12 n'est pas un résultat à
   nous. Écrire : « connue : Nakamura–Pańkowski (2016, Cor. 1.6) le démontrent ; Proskurin (2012) a
   calculé 3,2 millions de zéros jusqu'à Im s ≤ 1,8·10⁶, sans certificat ni table. Nous ajoutons des
   certificats Arb pour 51 zéros (Im s ≤ 1000). »
2. **Article, § sec:zeros** : remplacer « By Bohr almost periodicity there are then infinitely many zeros
   in Re s > 12 (Corollary 3.3 of the companion draft) » par une citation de [NP16, Cor. 1.6 et p. 4] et
   citer [Proskurin 2012] comme premier calcul. Le théorème `thm:zeros` (Tier B) reste valable comme
   énoncé de certification.
3. **Article, item A1** (ligne « We found no statement in the literature … that the Epstein zeta function
   of an even unimodular lattice of rank ≥ 24 has zeros in Re s > d/2 ») : **faux pour le rang 24**.
   NP16 l'énonce pour L24, et le Cor. 1.6 s'applique tel quel à tout réseau de Niemeier (θ_L = E₁₂ +
   (24h − 65520/691)Δ avec coefficient non nul, même calcul de κ). Pour les rangs ≥ 32 où dim S_k ≥ 2,
   la partie cuspidale n'est plus un produit eulérien et je n'ai pas trouvé de théorème lu qui couvre le
   cas : la partie « rang ≥ 32 » d'A1 reste non trouvée. La revue I3 de `LIT_REVIEW_2026-12/REPORT.md`
   doit être corrigée dans ce sens (verdict I3 : de PARTIAL vers KNOWN pour le rang 24).
4. **F2 (σ₀ = 13,412)** : présenter comme application d'un argument élémentaire classique (finitude de
   σ*, Titchmarsh §9.41 ; « triangle-inequality boundary » dans Mora / Mantovanelli), valeur certifiée
   pour Leech non trouvée. Aucune revendication de méthode.
5. **A3 (σ* = 12,92634170047…)** : la valeur et son crochet certifié ne sont pas trouvés. Créditer la
   méthode à Bombieri–Ghosh (Th. 7, réduction au quotient et équation extrémale), Bombieri–Mueller,
   Arias de Reyna–van de Lune (même point extrémal) ; citer Mantovanelli 2026 comme précédent récent
   d'un bord droit exact. Ajouter que le maximum empirique de Proskurin (12,85) est compatible.
6. **GOAL.md, ligne F6** : l'intervalle ]12,6864 ; 13,412[ est dépassé par le crochet A3 (déjà dans
   l'article v3.6). À mettre à jour par le propriétaire ; je n'ai pas modifié `GOAL.md`.
7. **F1_revue.md** dit « Aucun de ces textes ne contient le mot Leech dans le contexte de zéros de la
   zêta, à l'exception de Steuding » : c'était vrai pour les textes listés, mais la conclusion
   « valeurs explicites … rien de comparable » doit être nuancée par Proskurin (calcul massif, non
   certifié, sans valeurs publiées).

Entrée `LL.md` proposée (non écrite, à valider) : *« LL-13 — une revue arXiv-only manque les Zapiski
POMI. Proskurin 2012 (Leech, 3,2·10⁶ zéros) n'a pas de version arXiv et son titre ne contient pas
"Epstein" ; la requête zbMATH `Leech & Epstein` ne le trouve pas, `Leech & zeta` le trouve. Les
citations avant de Steuding 2007 ne mènent pas à Nakamura–Pańkowski 2016, qui ne cite pas Steuding 2007.
Règle : interroger zbMATH avec le nom de l'objet sans le mot "Epstein", et suivre les citations avant
(OpenAlex) de chaque source trouvée, pas seulement des surveys. »*

## Recherches (rejouables)

Journaux bruts : `experiments/LIT_REVIEW_2026-12/raw/F4_zb.log`, `F4_ax.log`, `F4_zb_reviews.log`,
réponses brutes dans `raw/json/F4_*`. Outil : `experiments/LIT_REVIEW_2026-12/tools/search.py` et
`review.py` (`python3 -I search.py F4 zb "<requête>" 25`).

zbMATH Open (API `api.zbmath.org/v1/document/_search`, 16 déc. 2026) :
`Leech & zeta` (16 résultats, dont **Proskurin zbl 1293.11094**) ; `Leech & Epstein` (6, pas Proskurin) ;
`Epstein & unimodular` (44) ; `Epstein & Niemeier` (2) ; `ci:1183.11057` (citants de Steuding 2007 : 1) ;
`ci:1155.11322` (Steuding 2005 : 3) ; `ci:1217.11040` (Bombieri–Mueller : 1) ; `ci:1334.11026` (0) ;
`ci:1293.11094` (0) ; `au:Kaczorowski & au:Perelli & ti:"linear combinations"` (0) ;
`ti:"linear combinations" & ti:zeros & (ti:"L-functions" | ti:"Dirichlet series")` (17) ;
`au:Bombieri & au:Ghosh` (1) ; `ti:"Davenport-Heilbronn"` (20) ; `ti:zeros & ti:"absolute convergence"` (1 :
Pańkowski–Righetti) ; `ti:zeros & ti:"sigma > 1"` (11) ; `ti:"Ramanujan" & ti:zeros & ti:"Dirichlet series"` (3) ;
`ti:"theta series" & ti:zeros & ti:zeta` (0) ; `au:Proskurin, N*` (68) ; `ti:zeros & ti:zeta & ti:lattice` (2) ;
`ti:"Epstein" & ti:"absolute convergence"` (0) ; `ti:"right edge" | ti:"supremum of the real parts"` (5 :
Mantovanelli) ; `au:Righetti` (33) ; `au:Pańkowski & ti:zeros` (4) ; `ti:"Epstein zeta" & py:2023-2026` (12).
Recensions : `review.py F4 1293.11094 1331.11079 1207.11094 1506.11116 1477.11164 1334.11026 1247.11116`
(la recension de Proskurin est masquée par zbMATH : « contents unavailable due to conflicting licenses »).

arXiv API (`export.arxiv.org/api/query`) : `all:"Leech lattice" AND all:zeta AND all:zeros` (0) ;
`abs:Epstein AND abs:zeros AND abs:"absolute convergence"` (1, hors sujet) ; `abs:"Niemeier" AND abs:zeta` (1,
hors sujet) ; `abs:"Eisenstein series" AND abs:"cusp form" AND abs:zeros AND abs:"absolute convergence"` (0) ;
`abs:"Davenport-Heilbronn" AND abs:Epstein` (0) ;
`abs:"Selberg class" AND abs:"linear combination" AND abs:zeros AND abs:"sigma > 1"` (0) ; `au:Proskurin`
(62, aucun de N. V. Proskurin en théorie des nombres : le papier Leech n'est pas sur arXiv).

alphaXiv : `discover_papers`, mots-clés ["Leech lattice", "Epstein zeta", "zeros"], question « Zeros of the
Epstein zeta function of the Leech lattice … in the half-plane Re s > 12 … » (10 résultats, aucun
pertinent). Lectures intégrales par `answer_pdf_queries` : 1909.08301, 1506.05716, 1412.6331, 1501.02045,
2609.04993.

Citations avant (OpenAlex `filter=cites:`) : Proskurin 2012 (W1982915905) → 1 citant : Nakamura–Pańkowski
2016 ; Nakamura–Pańkowski 2016 (W2964119026) → 5 citants (Righetti 2016, Pańkowski–Righetti 2023,
Nakamura 2022 arXiv:2209.13257, « A discrete limit theorem for a collection of Epstein zeta-functions »
2026, arXiv:2610.32242), titres seulement, aucun sur les zéros de Leech ; Pańkowski–Righetti 2023 → 0 ;
Righetti 2017 → 4 (titres, hors sujet). Semantic Scholar : Proskurin 2012 et Proskurin 2015 → 0 citant
listé ; Steuding 2007 → 14 citants (titres, aucun sur Leech).

Web : WebSearch `Proskurin "zeros of the zeta function of the Leech lattice"` (non trouvé) ;
`Проскурин "О нулях дзета-функции решетки Лича"` (trouvé : mathnet znsl5269, geodesic.mathdoc.fr) ;
`Bombieri Ghosh "Around the Davenport-Heilbronn function" Uspekhi pdf mathnet` (mathnet rm9410) ;
`"Leech" Epstein zeta function zeros "absolute convergence" Re s > 12` (mode étendu : rien de nouveau ; seul
résultat spécifique = notre propre dépôt GitHub). Textes intégraux lus en ligne : mathnet `getFT.phtml`
(znsl 5269 ; rm 9410), ddd.uab.cat (Steuding 2007). Aucune copie d'article n'est versée au dépôt.

## Limites

- **Pas d'accès à MathSciNet ni à Google Scholar.** Les citations avant reposent sur OpenAlex et
  Semantic Scholar, incomplets (Semantic Scholar ne liste aucun citant de Proskurin alors qu'OpenAlex en
  trouve un). Un article citant Proskurin ou NP16 hors de ces index peut m'avoir échappé.
- **Proskurin** est lu dans l'original russe via une extraction de texte du PDF (encodage KOI8 en partie
  abîmé) ; les nombres cités (1845107, 3200000, 11,13, 12,85, fig. 1) sont lisibles, mais les hauteurs
  des barres de l'histogramme ne le sont pas : je ne peux pas dire combien de ses zéros ont Re s > 12.
  La traduction anglaise (J. Math. Sci.) n'est pas lue.
- **NP16** lu en arXiv v5 (août 2015), pas la version de la revue.
- Non lus : Davenport–Heilbronn 1936, Bombieri–Mueller 2008, Saias–Weingartner 2009 (texte intégral),
  Kaczorowski–Kulas 2007, la thèse de Righetti (2016), le livre de Steuding (LNM 1877), Steuding 2014,
  Proskurin 2015 (forme x²+y²+z²), Ramachandra–Sankaranarayanan 1996, Titchmarsh §9.41.
- Les vérifications « applicabilité de PR23 Th. 2 » et « Righetti 2017 Th. 4.1 » sont des inférences de
  l'agent, non relues.
- Le verdict est une **recommandation**. La décision (et les corrections du README, de l'article et de
  `REPORT.md` § I3) appartient au propriétaire.

## Demande de vérification

Second agent ou Xav : rejouer au moins `Leech & zeta` (zbMATH) et lire Proskurin p. 219 et NP16 p. 4 ;
relire les deux vérifications ci-dessus ; trancher le verdict F4.

## Correction du 17 déc. 2026 (attribution de 2,3822861089…)

Les lignes du tableau F4 et de la source Righetti 2017 attribuaient la valeur σ* = 2,3822861089… à la thèse de
Righetti. Elle est imprimée dans Bombieri–Ghosh 2011, §6, p. 41 (pagination d'*Uspekhi*), issue d'un calcul en
virgule flottante à 20 chiffres (n ≤ 100). Righetti 2017 (arXiv v2, p. 4) cite sa thèse (p. 66) pour la densité des
parties réelles jusqu'à ce σ*, pas pour la valeur. Source de la correction : revue F8 du 17 déc. 2026 et sa
vérification indépendante (accept_with_notes), qui a relu Bombieri–Ghosh p. 41 et Righetti 2017 et recalculé la
valeur en virgule flottante (2,38228610898…). Seule l'attribution change ; le verdict F4 est inchangé. La même erreur
figure dans `literature/F4_VERIFY.md` l. 51 et `experiments/F9_frontier/LIT_numbertheory.md` l. 25 et 128, non
corrigés ici (hors du périmètre de cette tâche).
