# F4-VERIFY : vérification indépendante de `literature/F4_revue.md`

Date : 16 décembre 2026. Rôle : **second agent** (vérificateur), indépendant du producteur de
`F4_revue.md`. Rédigé par Claude. Ce texte est une **recommandation** : le verdict de nouveauté F4
appartient à Xav (porte humaine, règle 3 de `AGENTS.md`). Lecture et recherche web seulement ; aucun
calcul, aucune copie d'article versée au dépôt (PDF lus en ligne, texte extrait dans un dossier temporaire
hors dépôt).

## Verdict sur la revue

**accept_with_notes.**

Les deux sources décisives (Proskurin 2012 et Nakamura–Pańkowski 2016) existent et disent bien ce
que la revue leur fait dire. J'ai relu moi-même les passages cités. Les requêtes zbMATH rejouées
donnent les mêmes résultats. Mes requêtes propres (autres moteurs, autres formulations, pistes
d'auteurs) n'ont trouvé **aucune source antérieure** qui contienne des zéros certifiés, la valeur
σ₀ = 13,412 ou la valeur de sup Re ρ pour Leech. Elles ont trouvé trois sources de plus, dont aucune ne
change le verdict (voir « Sources manquées »).

**La recommandation de nouveauté tient** : « Partiellement connu ». L'existence d'une infinité de zéros
dans Re s > 12 est un théorème publié (NP16) ; un calcul massif non certifié existe (Proskurin) ; ce qui
reste au projet, ce sont des certificats pour des instances de méthodes connues.

## 1. Requêtes rejouées (échantillon de la revue)

zbMATH Open API (`api.zbmath.org/v1/document/_search`, 16 déc. 2026) :

| Requête | Revue | Rejeu | Accord |
|---|---|---|---|
| `Leech & zeta` | 16, dont Proskurin zbl 1293.11094 | 16, dont 1293.11094 « On the zeros of the zeta function of the Leech lattice » | oui |
| `Leech & Epstein` | 6, pas Proskurin | 6, pas Proskurin | oui |
| `Epstein & Niemeier` | 2 | 2 (Chenevier 2020 ; actes ICALP 2010), hors sujet | oui |
| `ci:1183.11057` (citants de Steuding 2007) | 1 | 1 (Steuding 2008, zbl 1331.11079) | oui |
| `ci:1293.11094` (citants de Proskurin) | 0 | 0 (l'API ne renvoie aucun résultat) | oui |
| `au:Bombieri & au:Ghosh` | 1 | 1 (zbl 1247.11116) | oui |

OpenAlex, citations avant : Proskurin (W1982915905) a **1** citant, NP16 ; NP16 (W2964119026) a **5**
citants, les mêmes que ceux de la revue. Crossref : `is-referenced-by-count` = 1 pour chacun des deux
DOI. Les trois index concordent.

Non rejouable ici : l'API arXiv (`export.arxiv.org`) n'a pas répondu (délai dépassé, réponse vide) ;
l'API Semantic Scholar a refusé (HTTP 429). J'ai utilisé alphaXiv et la recherche web à la place.

## 2. Niveaux de lecture T contrôlés

| Source | Passage revendiqué | Contrôle | Résultat |
|---|---|---|---|
| Proskurin 2012, Zap. POMI 404, p. 219–220 | 3 200 000 zéros pour Im s ≤ 1 845 107 dans le quadrant Re s ≥ 6, Im s ≥ 0 ; tous simples ; parties réelles entre 11,13 et 12,85 ; fig. 1 sur [11,0 ; 12,9] par pas de 0,01 ; éq. (16) ζ_Leech = ζ(s)ζ(s−11) − L_Δ(s) | PDF mathnet `getFT` lu en ligne ; texte KOI8 décodé | **Confirmé mot pour mot** : « Наши вычисления показывают, что в пределах Im s ⩽ 1845107 в квадранте (17) имеется 3200000 нулей. Все эти нули – простые, а их вещественные части находятся между 11.13 и 12.85. » Bibliographie à 6 titres (Serre, Lavrik ×2, Hardy–Littlewood, Titchmarsh, Ramachandra–Sankaranarayanan) : pas de Davenport–Heilbronn, pas d'arithmétique d'intervalles, pas de table de zéros. |
| NP16, arXiv:1501.02045 v5, Cor. 1.6 p. 3 et paragraphe p. 4 | ζ(s;L24) = (65520/691)(ζ(s)ζ(s−11) − L(s;Δ)) a une infinité de zéros pour σ > 12 ; κ = 1 ; renvoi à [24, Fig. 1] = Proskurin | texte intégral relu (alphaXiv) | **Confirmé.** Énoncé ≫ T zéros dans 1 < σ < 1 + δ après translation, donc dans 12 < Re s < 12 + δ. |
| Steuding 2007, Publ. Mat., p. 223 | « Nothing definite is known about the distribution of zeros of the function (5) » ; Th. 2, (14) | PDF ddd.uab.cat, texte extrait | **Confirmé** (phrase exacte ; Th. 2 / (14) présents). |
| Righetti 2017, arXiv:1506.05716 | Titchmarsh §9.41 pour la finitude de σ* ; σ* = 2,3822861089… pour une fonction de type Davenport–Heilbronn (valeur imprimée dans Bombieri–Ghosh 2011, §6, p. 41, et non dans la thèse de Righetti ; corrigé le 17 déc. 2026, voir `literature/F8_revue_2026-12.md`) ; Th. 1.3, 1.4, Cor. 1.1 | texte intégral relu (alphaXiv) | **Confirmé** (p. 1 et p. 4 ; la fonction est f(s,τ) = ½[(1−iτ)L(s,χ₁) + (1+iτ)L(s,χ̄₁)], mod 5). |

Les autres lectures T (Bombieri–Ghosh Th. 7, Pańkowski–Righetti 2023, Righetti 2016, Mantovanelli 2026)
n'ont pas été recontrôlées passage par passage ; rien de ce que j'ai lu ne les contredit.

## 3. Mes requêtes propres

| Moteur | Requête | Résultat utile |
|---|---|---|
| zbMATH | `Epstein & zeros & "half-plane of absolute convergence"` | 0 |
| zbMATH | `ti:Epstein & ti:zeros & py:2013-2026` ; `ti:zeros & ti:"Epstein zeta" & py:2008-2026` | 12 ; 14 : Lee 2014, Lee 2020, Lamzouri 2021, Rezvyakova, Baier et al., Mukhopadhyay et al., Ribeiro–Yakubovich, Travěnec–Šamaj, Bombieri–Mueller. Tous binaires ou bande critique ; aucun sur Leech. |
| zbMATH | `ti:zeros & (ti:combination \| ti:combinations) & py:2015-2026` | 39 ; pertinents : Righetti 2016, 2017 ; Kirila 2021 (zéros non coïncidents pour σ > 1, classe E de Righetti ; ne traite ni Epstein ni Leech, lu en entier) ; Lamzouri–Lee 2024 (près de la droite critique). |
| zbMATH | `ci:1247.11116` (citants de Bombieri–Ghosh) | 2 : Righetti 2017 ; Perelli–Righetti 2020 (rigidité des translatés). Rien sur Leech. |
| zbMATH | `au:Coulangeon & ti:zeta` ; `au:Gonek & au:Lee & ti:zeros` ; `au:Steuding & ti:Epstein` ; `ti:"Epstein" & ti:"half-plane"` | 2 ; 2 ; 2 ; 1 (Strömbergsson–Södergren). Rien de nouveau. |
| zbMATH | `"Eisenstein series" & "cusp form" & zeros & "absolute convergence"` ; `Ramanujan & tau & zeros & "linear combination"` ; `ti:zeta & ti:"unimodular lattice"` ; `au:Proskurin & zeta` | 0 partout |
| OpenAlex | `title_and_abstract.search: Leech lattice zeta zeros` | 17 : Proskurin + 16 dépôts Zenodo sans relecture (« preuves » de RH, etc.), sans intérêt |
| OpenAlex | `title_and_abstract.search: Epstein zeta zeros "absolute convergence"` | 1 : Bombieri–Mueller 2008 |
| OpenAlex | résumés des 5 citants de NP16 | Nakamura 2022 (voir § 4) ; Šiupienis–Macaitienė 2026 (théorème limite discret, pas de zéros) ; Endo 2026 (droite critique) |
| Web | `"Leech lattice" zeta function zeros "absolute convergence"` | rien de spécifique |
| Web | `zeros of Epstein zeta functions in the half-plane of absolute convergence unimodular lattice cusp form` | Steuding 2007, Ribeiro–Yakubovich, Lee 2014 ; rien de nouveau |
| Web | `нули дзета-функции решётки Лича Проскурин` | Proskurin seul |
| Web (étendu) | `"Leech lattice" Epstein zeta "zeros" Davenport-Heilbronn "Re(s) > 12" OR "σ > 12"` | **Schmeller 2021** (voir § 4) ; McPhedran, « Zeros of lattice sums » (réseaux rectangulaires 2D seulement, texte lu) |
| Web | `"Uniform distribution of zero ordinates of Epstein zeta-functions"` | thèse de Schmeller (Würzburg) |
| alphaXiv | « Zeros of the Epstein zeta function of the Leech lattice or of an even unimodular lattice in the half-plane of absolute convergence … » | 12 résultats ; aucun sur les zéros de Leech |
| alphaXiv | « Exact computation of the supremum of the real parts of zeros … extremal problem on the Bohr torus » | Mantovanelli 2026 (déjà cité) ; **Banks 2026** (voir § 4) ; Lamzouri 2026 (arXiv:2610.26841, droite critique) |

Pistes d'auteurs suivies : Steuding (et son élève Schmeller), Bombieri (citants de B–G), Kaczorowski–Perelli
(via Perelli–Righetti, Kirila), Saias–Weingartner (via Kirila, Righetti), Strömbergsson–Södergren,
Coulangeon, Gonek–Lee, Nakamura, Pańkowski, Proskurin. Aucune ne mène à un résultat qui recouvre les
nôtres.

## 4. Sources manquées par le producteur

Aucune ne contient de zéro certifié, de σ₀ ni de sup Re ρ pour Leech. Elles complètent le dossier.

1. **C. Schmeller**, *Uniform distribution of zero ordinates of Epstein zeta-functions*, thèse,
   Würzburg 2021 (dir. J. Steuding), [opus.bibliothek.uni-wuerzburg.de, fichier 25199](https://opus.bibliothek.uni-wuerzburg.de/opus4-wuerzburg/files/25199/Schmeller_Christof_Dissertation.pdf).
   Lu (T, pp. 39–44, passages trouvés par recherche de mots-clés). Éq. (3.13) : ζ(s;L24) = (65520/691)(ζ(s)ζ(s−11) − L(s,Δ)),
   reprise de Steuding. P. 43–44 : cite Nakamura–Pańkowski 2013 (Šiauliai), **pas** NP16 ni Proskurin.
   Rien sur les zéros de Leech dans Re s > 12. Intérêt : une source de 2021, issue de l'école de Steuding,
   qui ne connaît pas non plus le résultat de NP16 pour Leech. Le résultat reste donc peu diffusé.
2. **W. D. Banks**, « Zeros of the Dirichlet series of even zeta values », [arXiv:2607.20758](https://arxiv.org/abs/2607.20758) (2026).
   Lu (T, pp. 1–23). Prop. 4.1 : demi-plan sans zéro σ ≥ σ₀, où σ₀ est la racine de
   Σ_{n≥2} ζ(2n) n^{−σ} = ζ(2), par l'inégalité triangulaire, et le cas d'égalité est traité par
   « phases égales ⇒ t = 0 ». C'est la même borne de dominance que F2 (je n'ai pas comparé ligne à ligne
   avec la preuve de F2). Pas d'Epstein, pas de Leech. **Précédent de plus pour la méthode de
   F2**, à côté de Mora / Mantovanelli. Le producteur dit déjà que cette méthode est élémentaire et
   classique.
3. **T. Nakamura**, « Zeta distributions generated by Dirichlet series and their (quasi) infinite
   divisibility », [arXiv:2209.13257](https://arxiv.org/abs/2209.13257) (2022). Citant de NP16, que la
   revue liste par son titre seulement. Lu (T, pp. 1–12). Main Theorem (1) : pour a(n) ≥ 0, il existe
   σ₀ > 1 tel que Z ait un zéro sur Re s = σ₀ et aucun pour σ > σ₀. C'est notre sup Re ρ, dont la
   définition est ainsi publiée en termes de lois de probabilité. Lemme 2.9 : demi-plan sans zéro par
   dominance de a(1). Ex. 3.8 : borne explicite σ > 2 pour (ζ²(s) + ζ(2s))/2. Pas de Leech, aucune valeur
   calculée. À citer si l'article parle de la caractérisation « σ₀ = dernier zéro ».

Point secondaire : Proskurin énonce lui-même (pp. 218–219) N_f(σ,T) ≪ T pour σ > 23/2 et toute forme
modulaire f. La revue attribue cette borne à Steuding Th. 2 (14) seulement. Les deux sources sont à
citer pour « O(T) zéros dans Re s > 11,5 + ε ».

## 5. Vérification des inférences de l'agent

- **PR23 Th. 2 s'applique à Leech** (vérification 1) : j'ai refait le calcul. Pour Re w ≥ 12,
  |α_p^k + β_p^k| / (k p^{kw}) ≤ 2 p^{−6,5k}/k, donc log(−L(Δ,w)) est uniformément borné ; (I)–(III)
  tiennent pour ζ(u)ζ(u+11). **D'accord.** Cette vérification fait double emploi avec NP16, qui suffit.
- **Righetti 2017 Th. 4.1 appliqué à F₁/F₂** (vérification 2) : je ne l'ai pas refaite en détail. Je
  confirme seulement que le Th. 1.4 exige deux fonctions orthogonales satisfaisant (II), ce que
  L(Δ, u+11) ne fait pas avec m₂,₂ > 0. L'étiquette « Tier C au mieux, non relue » est la bonne.
- **Niemeier (proposition 3)** : correct dans son principe. Pour un réseau de Niemeier de nombre de
  racines N₂, θ = E₁₂ + (N₂ − 65520/691)Δ, coefficient non nul (65520/691 n'est pas entier). La
  différence des coefficients aux premiers est la même qu'en Leech, donc κ = 1, et le Cor. 1.6 s'applique.
  C'est une inférence qu'aucune source ne publie pour les Niemeier autres que Leech. La phrase de l'article
  doit dire « s'applique », pas « démontré par NP16 ».
- **Cohérence numérique** (vérification 3) : 12,6864 < 12,85 < 12,9263. **D'accord**, aucune
  contradiction.

## 6. La recommandation de nouveauté tient-elle ?

**Oui.** Je souscris aux propositions 1 à 7 de la revue (README, § sec:zeros, item A1, F2, A3), avec
deux ajouts :

- dans la phrase F2, citer aussi Banks 2026, Prop. 4.1, comme instance publiée de la même borne de
  dominance ;
- dans la phrase A3, citer Nakamura 2022, Main Theorem (1), pour la notion de σ₀ (dernier zéro) dans le
  cas a(n) ≥ 0.

Ce qui reste plausiblement propre au projet, après toutes ces recherches : (a) des certificats Arb par
zéro (51 zéros, Im s ≤ 1000), première liste publique de zéros de Leech avec leurs valeurs ; (b) la
valeur certifiée σ₀ = 13,412 ; (c) le crochet certifié de sup Re ρ (12,92634170047…) et son point
extrémal z₂ = −1, z_p = +1. Ce sont des calculs certifiés pour des instances de méthodes connues, pas
des théorèmes nouveaux.

## Limites

- Pas d'accès à MathSciNet ni à Google Scholar. API arXiv indisponible et Semantic Scholar limité pendant
  cette vérification. Un citant de Proskurin ou de NP16 absent de zbMATH, OpenAlex et Crossref peut
  m'avoir échappé.
- La traduction anglaise de Proskurin (J. Math. Sci. 193) n'est pas lue, seulement l'original russe.
- Thèse de Righetti, Davenport–Heilbronn 1936, Bombieri–Mueller 2008, livre de Steuding (LNM 1877) :
  non lus.
- Le verdict final et les corrections du README, de l'article et de `REPORT.md` § I3 appartiennent à Xav.
