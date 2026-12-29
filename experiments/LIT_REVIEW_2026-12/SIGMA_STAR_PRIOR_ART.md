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
   - Th. 1.3, d'après Jessen–Tornehave : dans α < σ ≤ σ*, il n'y a qu'un nombre fini de bandes verticales sans zéro.
   - Th. 1.1 et 1.2 : il existe des combinaisons qui ont des bandes sans zéro **sous** σ*. Les parties réelles des zéros ne sont
     donc pas toujours denses dans [1, σ*].
   - Il donne une valeur exacte : σ* = 2,3822861089… pour une fonction de type Davenport–Heilbronn (thèse, p. 66). La
     méthode passe par les courbes convexes de Kershner et suppose des **produits eulériens**.
2. **Strömbergsson–Södergren, arXiv:1305.1333** (déjà au dépôt, F3, LL-10).
   - Si les exposants sont Q-indépendants, σ_L est la racine de l'égalité de dominance (Lemme 1).
   - Cette hypothèse ne tient **jamais** pour un réseau rationnel (Rem. 3) ; pour eux, le calcul est alors « en général
     difficile ».
   - Ils citent Bombieri–Mueller, qui calculent σ_L explicitement pour certaines formes binaires rationnelles (σ_L > 1).
3. **Platt–Trudgian, arXiv:1507.01340** (LMS J. Comput. Math. 19, 2016), **nouveau pour le dépôt.** Ils prouvent que
   ζ_N(s) = Σ_{n≤N} n^{−s} n'a pas de zéro pour σ > 1 quand N ∈ {10, …, 18, 20, 21, 28}.
   - La méthode est la nôtre pour les bornes hautes : variables θ_p = t log p, boîtes sur le tore subdivisées et vérifiées en
     arithmétique d'intervalles, et termes isolés retirés puis majorés.
   - Ils citent Spira (1966, 1968) : un zéro en σ > 1 en donne une infinité (transfert de Bohr). Spira borne aussi les zéros
     par Re s < 1,85, et Borwein–Fee–Ferguson–van der Waall (2007) par 1,73.
4. **McPhedran, arXiv:1601.01724.**
   - Il étudie les zéros hors de la droite critique de sommes **bidimensionnelles** rectangulaires (Potter–Titchmarsh).
   - Ni somme tridimensionnelle, ni somme chargée, ni σ* hors de la bande critique.
5. **Article 1 du dépôt** (alphaXiv 2612.charged-lattice-sums-zero-free, §5). Sa recherche du 21 déc. n'a trouvé aucun
   demi-plan certifié au-delà de la dominance pour ces sommes chargées. Elle ne cite ni Platt–Trudgian, ni Spira, ni Righetti
   1506.05716.

**Non lus (cités depuis des résumés ou d'autres articles) :**
- Spira (Math. Comp. 20, 1966 ; Duke Math. J. 35, 1968), cités d'après Platt–Trudgian ;
- Bombieri–Mueller (Forum Math. 20, 2008) ;
- Bombieri–Ghosh (Russian Math. Surveys 66, 2011), en particulier leur Th. 7 ;
- la thèse de Righetti (Gênes, 2016) ;
- Borwein–Fee–Ferguson–van der Waall (Exp. Math. 16, 2007) ;
- Sepulcre–Vidal (arXiv:1805.02041), qui caractérise l'adhérence des parties réelles des zéros d'une fonction presque
  périodique ;
- Lee (Forum Math. 26, 2014) ;
- Terras (Illinois J. Math. 23, 1979), sur les zéros réels des fonctions d'Epstein ternaires, dans la bande critique ;
- *Lattice Sums Then and Now* (2013), chapitre sur les zéros.

## 2. Verdict par point

| point | antériorité trouvée ? | verdict |
|---|---|---|
| **Valeurs** σ*(NaCl) ≥ 1,855, σ*(CsCl) ≥ 2,10, σ*(ZnS) ≥ 1,93 | aucune | nouvelles au sens faible : je ne connais aucune borne de σ* pour une somme de réseau chargée en dimension 3 |
| **Valeurs** σ* < 2,24 ; 2,310 ; 2,200 | aucune pour ces sommes | idem (déjà dit par l'article 1) |
| **Méthode basse** (zéro d'une série tordue ⇒ zéros proches de la même droite) | Bohr 1918 ; Spira 1968, Th. 3 ; Righetti Th. B ; Sepulcre–Vidal | **classique**, à ne pas revendiquer |
| **Méthode haute** (boîtes sur le tore, intervalles) | **Platt–Trudgian 2016**, avec la même idée de retirer les termes isolés | **classique** ; l'article 1 aurait dû citer Platt–Trudgian |
| **Krawczyk 2D sur un zéro complexe d'une série tordue** | pas trouvé pour une série de Dirichlet ; Krawczyk lui-même est standard | outil standard, combinaison peut-être nouvelle (sens faible) |
| **σ* exact** | Bombieri–Mueller et Righetti le calculent pour des combinaisons de produits eulériens | hors de portée de ces outils pour nos sommes, qui n'ont pas de produit eulérien (article 1, §1) |

**Lecture prudente à corriger.** La pince [1,855 ; 2,24] encadre σ*(NaCl). D'après le Th. 1.3 de Righetti (Jessen–Tornehave), les
parties réelles des zéros sont denses près de 1,855, mais **rien ne garantit qu'elles le soient dans tout [1,855 ; σ*]** : il peut y
avoir des bandes sans zéro sous σ*. Aucun texte du dépôt ne devrait écrire « les zéros remplissent la pince ».

## 3. Propositions (chacune avec pré-enregistrement, contre-vérification et bras faux)

**P-A. Citer Platt–Trudgian dans l'article 1.** **Fait le 29 déc. 2026**, avec l'accord écrit de Xav (« Oui va y », 18 h 34) : §5 de
`paper/article_charged_lattice_zeros.tex` et de sa traduction, référence PlT16, PDF recompilés (xelatex MiKTeX). Phrase ajoutée : « Torus boxes checked in interval arithmetic were used by Platt and Trudgian to certify
zero-free half-planes of partial sums of ζ; Theorem 1 applies the same idea to series without Euler product. »
- Contre-vérification : agy lit Platt–Trudgian §2 et confirme ou corrige l'analogie.
- Bras faux : si agy juge que leur méthode couvre déjà notre lemme 8 (bornes B₁, B₂), la revendication de méthode de
  l'article 1 tombe, et pas seulement sa citation.

**P-B. Lire les quatre sources non lues les plus proches** : Bombieri–Mueller, Bombieri–Ghosh Th. 7, thèse de Righetti chap. 4,
Sepulcre–Vidal. C'est une lecture, sans calcul.
- Prédiction figée : aucune ne traite une somme de dimension 3 ou une somme chargée (probabilité 85 %).
- Bras faux : l'une donne une borne de σ* pour une fonction d'Epstein ternaire. Notre revendication de valeur tomberait
  alors au rang de « première pour les sommes chargées ».
- Contre-vérification : lecture indépendante par agy.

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
