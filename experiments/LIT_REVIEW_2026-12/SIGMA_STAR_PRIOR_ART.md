# Antériorité des bornes σ* (NaCl, CsCl, ZnS) — recherche du 29 déc. 2026

Producteur : Claude. Recherche bibliographique, aucun calcul. Aucun palier posé. Demandée avant toute rédaction.
σ*(Z) = sup Re ρ sur les zéros ρ de la somme chargée Z (notation de Righetti ; σ_L chez Strömbergsson–Södergren).

## 0. Ce qui est comparé

| cristal | borne basse (σ* ≥) | source dans le dépôt | borne haute (σ* <) | source |
|---|---|---|---|---|
| NaCl | **1,855** | `RESULT_PB2_B.md` (palier B, LL-52) | 2,24 | article 1, Th. 1 |
| CsCl | 2,10 | `RESULT_PB_B.md` | 2,310 | article 1, Th. 1 |
| ZnS | 1,93 | `RESULT_PB_ZNS.md` | 2,200 | article 1, Th. 1 |

Bornes basses : un zéro certifié d'une série tordue équivalente au sens de Bohr, puis Righetti Th. B. Bornes hautes : un
recouvrement du tore de Bohr par des boîtes, vérifié en arithmétique par boules.

## 1. Ce que j'ai lu, et ce que chaque source dit

**Lu (texte intégral ou pages utiles) :**

1. **Righetti, arXiv:1506.05716** (*On the density of zeros of linear combinations of Euler products for σ > 1*).
   - Définit σ* comme ci-dessus, et rappelle qu'il est fini (Titchmarsh §9.41).
   - Th. 1.3, d'après Jessen–Tornehave : dans toute bande α < α₁ ≤ σ ≤ σ*, il n'y a qu'un nombre fini de bandes verticales
     sans zéro **et** de droites verticales isolées portant des zéros (corrigé après la V2, F3).
   - Th. 1.1 et 1.2 : il existe des combinaisons qui ont des bandes sans zéro **sous** σ*. Les parties réelles des zéros ne sont
     donc pas toujours denses dans [1, σ*].
   - Il rappelle la valeur exacte σ* = 2,3822861089… d'une fonction de type Davenport–Heilbronn, et prouve (thèse, p. 66 ;
     Th. 1.6, via les courbes convexes de Kershner) que les parties réelles des zéros y sont **denses** dans [1, σ*]. La valeur
     elle-même est due à **Bombieri–Ghosh** (2011, Th. 7 et §6, par une somme sur les premiers d'arctan(p^{−σ})), pour une
     combinaison de **deux** produits eulériens (corrigé après la V2, F2 : la première version attribuait la valeur à Righetti).
2. **Strömbergsson–Södergren, arXiv:1305.1333** (déjà au dépôt, F3, LL-10).
   - Si les exposants sont Q-indépendants, σ_L est la racine de l'égalité de dominance (Lemme 1).
   - Cette hypothèse ne tient **jamais** pour un réseau rationnel (Rem. 3) ; pour eux, le calcul est alors « en général
     difficile ».
   - Ils citent Bombieri–Mueller, qui calculent σ_L explicitement pour certaines formes binaires rationnelles (σ_L > 1).
3. **Platt–Trudgian, arXiv:1507.01340** (LMS J. Comput. Math. 19, 2016), **nouveau pour le dépôt.** Ils prouvent que
   ζ_N(s) = Σ_{n≤N} n^{−s} n'a pas de zéro pour σ > 1 quand N ∈ {10, …, 18, 20, 21, 28}.
   - Leur méthode contient l'idée de nos bornes hautes : variables θ_p = t log p, tore réduit, boîtes subdivisées et vérifiées en
     arithmétique d'intervalles. Elle porte sur des sommes **finies** (sans queue) et évalue directement chaque boîte. Elle ne
     contient ni la borne du second ordre B₂ du lemme 8 de l'article 1, ni la queue et la troncature lisse du lemme 7, ni la
     séparation entre recherche non fiable et vérificateur (corrigé après la V2, F4 : la première version disait « la méthode est
     la nôtre »).
   - Ils citent Spira (1966, 1968) : un zéro de ζ_N en σ > 1 en donne une infinité (transfert de Bohr). Pour les mêmes ζ_N,
     Spira borne les zéros par Re s < 1,85, et Borwein–Fee–Ferguson–van der Waall (2007) par 1,73.
4. **McPhedran, arXiv:1601.01724.**
   - Il étudie les zéros hors de la droite critique de sommes **bidimensionnelles** rectangulaires (Potter–Titchmarsh).
   - Ni somme tridimensionnelle, ni somme chargée, ni σ* hors de la bande critique.
5. **Article 1 du dépôt** (alphaXiv 2612.charged-lattice-sums-zero-free, §5). Sa recherche du 21 déc. n'a trouvé aucun
   demi-plan certifié au-delà de la dominance pour ces sommes chargées. Elle ne cite ni Platt–Trudgian, ni Spira, ni Righetti
   1506.05716.

6. **Proskurin** (Zap. Nauchn. Sem. POMI 392, 2011, p. 159–162 ; Algebra i Analiz 27:2, 2015), **trouvé par la V2 (F1)**, lu
   par agy sur les images de pages, **pas relu par moi** (le site n'a pas répondu). Zéros de la fonction d'Epstein **non chargée**
   ζ₃(s) = Σ r₃(n) n^{−s} : 6 388 zéros avec Re ρ > 3/2 pour 0 ≤ t ≤ 160 000, dont le plus à droite trouvé est à Re ρ = 1,80122…
   (calcul flottant, non certifié), puis jusqu'à t = 4·10⁶ en 2015. C'est une **borne basse numérique de σ*(ζ₃)**, la première
   que je connaisse pour une fonction d'Epstein ternaire.

**Non lus par moi (cités depuis des résumés ou d'autres articles ; ceux marqués ◆ ont été lus par agy, VR-29) :**
- Spira (Math. Comp. 20, 1966 ; Duke Math. J. 35, 1968), cités d'après Platt–Trudgian ;
- Bombieri–Mueller (Forum Math. 20, 2008) ;
- Bombieri–Ghosh (Russian Math. Surveys 66, 2011), en particulier leur Th. 7 ◆ ;
- la thèse de Righetti (Gênes, 2016) ;
- Borwein–Fee–Ferguson–van der Waall (Exp. Math. 16, 2007) ;
- Sepulcre–Vidal (arXiv:1805.02041) ◆, qui caractérise l'adhérence des parties réelles des zéros d'une fonction presque
  périodique ;
- Lee (Forum Math. 26, 2014) ◆ ;
- Terras (Illinois J. Math. 23, 1979), sur les zéros réels des fonctions d'Epstein ternaires, dans la bande critique ;
- *Lattice Sums Then and Now* (2013), chapitre sur les zéros.

## 2. Verdict par point

| point | antériorité trouvée ? | verdict |
|---|---|---|
| **Valeurs** σ*(NaCl) ≥ 1,855, σ*(CsCl) ≥ 2,10, σ*(ZnS) ≥ 1,93 | aucune pour une somme **chargée** ; pour la somme **non chargée** ζ₃, Proskurin 2011 donne numériquement σ*(ζ₃) ≥ 1,801 (non certifié) | nouvelles au sens faible, **pour les sommes chargées en dimension 3**, et comme bornes **certifiées** ; jamais « première borne pour une fonction d'Epstein ternaire » |
| **Valeurs** σ* < 2,24 ; 2,310 ; 2,200 | aucune pour ces sommes | idem (déjà dit par l'article 1) |
| **Méthode basse** (zéro d'une série tordue ⇒ zéros proches de la même droite) | Bohr 1918 et Davenport–Heilbronn 1936 ; énoncé moderne : Righetti, arXiv:1601.05212, « Theorem B (Bohr) » ; Sepulcre–Vidal | **classique**, à ne pas revendiquer |
| **Méthode haute** (boîtes sur le tore, intervalles) | **Platt–Trudgian 2016**, pour des sommes finies et par évaluation directe | **l'idée est classique** ; la borne B₂, la queue et le vérificateur séparé de l'article 1 ne sont pas chez eux ; citation ajoutée (P-A) |
| **Krawczyk 2D sur un zéro complexe d'une série tordue** | pas trouvé pour une série de Dirichlet ; Krawczyk lui-même est standard | outil standard, combinaison peut-être nouvelle (sens faible) |
| **σ* exact** | Bombieri–Mueller (2008) et Bombieri–Ghosh (2011, Th. 7) le calculent pour des combinaisons de **deux** produits eulériens | hors de portée de ces outils pour nos sommes, qui n'ont pas de produit eulérien (article 1, §1) |

**Lecture prudente.** La pince [1,855 ; 2,24] encadre σ*(NaCl). **Rien ne garantit que les parties réelles des zéros soient denses
dans tout [1,855 ; σ*]** : il peut y avoir des bandes sans zéro sous σ* (Righetti, Th. 1.1–1.3). Aucun texte du dépôt ne devrait écrire
« les zéros remplissent la pince ». Près de 1,855, la densité ne vient **pas** du Th. 1.3, qui permet une droite isolée (la première
version le disait, à tort ; V2, F3). Elle vient de la transversalité du zéro certifié (det J ≠ 0 sur la boîte) : par le théorème des
fonctions implicites, chaque σ voisin de 1,855 a encore un zéro tordu, puis Bohr donne des zéros de Z de partie réelle proche de σ.
C'est un argument, pas un certificat.

## 3. Propositions (chacune avec pré-enregistrement, contre-vérification et bras faux)

**P-A. Citer Platt–Trudgian dans l'article 1.** **Fait le 29 déc. 2026**, avec l'accord écrit de Xav (« Oui va y », 18 h 34) : §5 de
`paper/article_charged_lattice_zeros.tex` et de sa traduction, référence PlT16, PDF recompilés (xelatex MiKTeX). Phrase ajoutée : « Torus boxes checked in interval arithmetic were used by Platt and Trudgian to certify
zero-free half-planes of partial sums of ζ; Theorem 1 applies the same idea to series without Euler product. »
- Contre-vérification : agy lit Platt–Trudgian §2 et confirme ou corrige l'analogie.
- Bras faux : si agy juge que leur méthode couvre déjà notre lemme 8 (bornes B₁, B₂), la revendication de méthode de
  l'article 1 tombe, et pas seulement sa citation. **Issue (VR-29) : le bras faux ne mord pas.** Platt–Trudgian couvrent l'idée
  des boîtes, pas B₂. La phrase a été corrigée : la première disait « series without Euler product », ce qui suggérait à tort que
  les sommes partielles de ζ en ont un (V2, F4). Nouvelle phrase : « Platt and Trudgian certified zero-free half-planes of finite
  partial sums of ζ by covering a reduced Bohr torus with boxes checked in interval arithmetic; Theorem 1 uses the same idea for
  infinite series, with the tail bound of Lemma 5 and the second-order box bound B₂ of Lemma 8. »

**P-B. Lire les quatre sources non lues les plus proches** : Bombieri–Mueller, Bombieri–Ghosh Th. 7, thèse de Righetti chap. 4,
Sepulcre–Vidal. C'est une lecture, sans calcul.
- Prédiction figée : aucune ne traite une somme de dimension 3 ou une somme chargée (probabilité 85 %).
- Bras faux : l'une donne une borne de σ* pour une fonction d'Epstein ternaire. Notre revendication de valeur tomberait
  alors au rang de « première pour les sommes chargées ».
- Contre-vérification : lecture indépendante par agy.
- **Issue (VR-29) : prédiction tenue pour les quatre sources lues** (aucune ne traite une somme ternaire ou chargée), **mais le
  bras faux mord par une autre source** : Proskurin (2011) donne une borne basse numérique de σ* pour la fonction d'Epstein
  ternaire non chargée. La revendication est donc ramenée à « sommes chargées, et bornes certifiées ». **Fait le 29 déc.**,
  avec l'accord écrit de Xav (« Oui va y et fusionne », 18 h 54) : Proskurin cité dans l'article 1, §5 (EN, FR ; Pr11, Pr15, marqués
  † et « lu par le vérificateur, pas par nous »).

**P-C (recherche, plus risquée). σ* exact pour NaCl par une structure locale.** Le poids de Hecke tordu de PB2 (`pb2_stageB.py`)
se factorise prime par prime sur les chaînes p^j m. Cela ressemble à un produit eulérien « par classe de m ». Question : la
méthode des courbes convexes de Kershner, utilisée par Bombieri–Ghosh et Righetti, peut-elle donner σ* exactement, ou au moins une
borne haute analytique meilleure que 2,24 ?
- Prédiction figée : non en l'état, parce que la somme sur m n'est pas multiplicative ; mais une borne haute analytique
  < 2,24 sur le tore des premiers ≤ 41 est possible (probabilité 30 %).
- Bras faux : si la borne analytique donne σ* < 1,855, elle est **fausse**, puisque 1,855 est certifié. C'est un contrôle
  intégré.
- Coût : lecture plus une semaine de calcul exploratoire ; à figer par un addendum daté avant tout calcul certifié.

## 4. Journal de recherche (29 déc. 2026)

- alphaXiv : 2 requêtes, d'abord « supremum des parties réelles des zéros, sommes de réseau, Epstein, Bohr, Righetti », puis
  « Epstein en dimension 3, r₃, Madelung, à droite de l'abscisse ».
- Web : 6 requêtes (McPhedran et NaCl ; σ* et Righetti ; Bombieri–Mueller ; Platt–Trudgian ; Bombieri–Ghosh ; Sepulcre–Vidal ;
  Borwein–Fee–Ferguson–van der Waall).
- Non consultés : zbMATH, MathSciNet, Google Scholar. La nouveauté des valeurs n'est donc affirmée qu'au sens faible.

## 5. Erratum et V2 (VR-29, agy, accept_with_notes)

Rapport : `V2_agy_VR29/REPORT.md` (Gemini, autre famille ; 21 sources lues, avec pages). Les verdicts principaux du §2 tiennent.
Corrections faites ci-dessus, en place, chacune marquée :
- **F1 (majeur)** : Proskurin 2011 et 2015 manquaient. La nouveauté est ramenée aux sommes chargées et aux bornes certifiées.
- **F2 (majeur)** : σ* = 2,3822861089… est dû à Bombieri–Ghosh, pas à Righetti ; Kershner sert chez Righetti à la densité.
- **F3 (majeur)** : le Th. 1.3 de Righetti ne donne pas la densité près de 1,855 ; c'est la transversalité qui la donne.
- **F4 (moyen)** : Platt–Trudgian couvrent l'idée des boîtes, pas B₂ ; la phrase de l'article 1 était trompeuse, elle est corrigée.
- **F5–F6 (mineurs)** : « Théorème B » est dans Righetti arXiv:1601.05212, pas dans 1506.05716 ; les bornes 1,85 et 1,73 portent sur
  les ζ_N ; Titchmarsh §9.41 est *The theory of functions*. La valeur 1,801 de Proskurin n'a pas été relue par moi.
