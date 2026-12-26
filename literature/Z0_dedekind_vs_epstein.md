# Z0-a — Zêtas de Dedekind contre zêtas d'Epstein : lecture des énoncés (26 déc. 2026)

Producteur : Claude (Fable 5.2, session mobile de Xav). Aucun palier posé. Vérification V2 due.

## Ce qui a été lu, et ce qui ne l'a pas été

| Source | Lu ? | Remarque |
|---|---|---|
| Page de vérification d'A. Sutherland, `math.mit.edu/~drew/erh/` | oui, par un résumé automatique de la page (copie du 25 déc.) | pas lue ligne à ligne ; à relire par un humain |
| Dépôt `openai/math`, instantané `0a7d702ba75d`, familles 379, 382–384 | **non** | accès refusé depuis cette session |
| Manuscrit OpenAI « The extended Riemann hypothesis for Dedekind zeta functions » | **non** | connu seulement par la bibliographie d'un autre manuscrit |
| Note tierce `etblink/math`, issue 8 | oui (résumé) | une ligne de liste de contrôle, aucun résultat ; pas une source |

Le point « les bornes tensorielles générales sont hors du périmètre vérifié » vient de la note tierce
(qui cite `lean/docs/382.md`). **Ni confirmé ni infirmé ici** : la page de Sutherland, telle que
résumée, n'en parle pas.

## Les cinq énoncés vérifiés par noyau (d'après la page de Sutherland)

1. Hypothèse de Riemann pour ζ (énoncé de Mathlib).
2. Fonctions L de Dirichlet de caractères primitifs.
3. Zêtas de Dedekind de tout corps de nombres (zéros de la bande ouverte 0 < Re s < 1).
4. Fonctions L de Hecke de caractères d'ordre fini.
5. Fonctions L d'Artin d'extensions galoisiennes de corps de nombres.

Contrôles rapportés : compilation isolée, axiomes standard seulement, plusieurs noyaux indépendants,
comparateur ; rejeu du 24 déc. sur machines neuves, exports identiques. Réserve écrite sur la page :
les contrôles portent sur les énoncés tels qu'écrits dans les fichiers ; savoir s'ils disent ce que
disent les articles est une autre question. Epstein et réseaux : non mentionnés.

## Ce que cela implique pour nos séries, si ces énoncés sont fidèles (conditionnel)

- **Séries avec produit eulérien** (A2, réseau carré, E8, damier et triangulaire après factorisation) :
  ce sont des produits de fonctions des types 1 à 3. Leurs zéros non triviaux seraient sur les droites
  attendues. Nos corollaires D5 et D6 deviendraient inconditionnels **seulement** après relecture
  humaine de la fidélité des énoncés ; ils restent conditionnels dans le dépôt.
- **Zêta d'Epstein d'une forme isolée, h > 1** : c'est une *somme* de deux fonctions du type 4
  (exemple vérifié ici : Z_{x²+5y²} = ζ·L(χ₋₂₀) + L(χ₋₄)·L(χ₅)). Aucun des cinq énoncés ne parle
  d'une somme. Rien n'est impliqué, rien n'est contredit.
- **Réseaux de Niemeier et Leech** : Z_c = A·ζ(s)ζ(s−11) + c·L(Δ,s). Le premier terme relève de
  l'énoncé 1. Le second est la fonction L d'une forme modulaire de poids 12 : **aucun des cinq types**.
  Et là encore c'est une somme.
- **Sommes chargées (NaCl, CsCl, ZnS, …)** : ni produit eulérien, ni décomposition finie connue de
  nous en fonctions des types 1 à 5. Hors de portée de ces énoncés.

Phrase proposée pour l'article 2 : « Nos zéros au-delà de l'abscisse vivent dans des séries sans
produit eulérien ; ils ne sont ni impliqués ni contredits par les hypothèses de Riemann, démontrées
ou annoncées, qui portent sur des fonctions à produit eulérien. »

## À relire à la source (†, cités de mémoire)

Davenport–Heilbronn 1936 (zéros de partie réelle > 1 pour h > 1) ; Potter–Titchmarsh 1935 ;
Bombieri–Hejhal 1995 ; théorie des genres pour D = −20 (décomposition utilisée ci-dessus, vérifiée
numériquement coefficient par coefficient jusqu'à 10⁴, non citée d'une source).

## Complément du rejoueur (Claude Code, 26 déc. 2026) — énoncés lus à la source

Rédigé avec l'assistance d'une IA. Lecture faite par un sous-agent (même famille de modèles que le producteur),
énoncés seulement, pas les preuves ; **non relue par un humain**. Le texte ci-dessus n'est pas modifié. Aucun palier.

| Source | Lu ? | Ce qui y est écrit |
|---|---|---|
| `openai/math`, commit `0a7d702ba75db81ba09de7600adeefcd637588c1` (12 déc. 2026) | oui : `CONTENTS.md`, `lean/docs/384.md` en entier, `379/382/383.md` en partie, pages 1 à 3 du manuscrit | voir ci-dessous |
| `math.mit.edu/~drew/erh/` (mise à jour du 24 déc. 2026, 17:35 UTC) | oui, texte entier | voir ci-dessous |
| `etblink/math`, issue 8 (13 déc. 2026) | oui, corps entier, sans interaction | une ligne de liste : « Distinguish Dedekind and lattice Epstein zeta functions. » ; l'issue se dit elle-même « not locally qualified » |

**Énoncé du manuscrit (famille 384).** « Theorem 1.1 (Extended Riemann hypothesis). For every number field K, every
zero of ζK(s) in the strip 0 < ℜs < 1 lies on the line ℜs = 1/2. » « Corollary 1.2. In the strip 0 < ℜs < 1, all zeros
of finite-order Hecke L-functions and all zeros and poles of Artin L-functions over any number field lie on ℜs = 1/2. »
« Our argument does not exclude poles on the critical line. » L'objet est la zêta de Dedekind, somme sur les idéaux
entiers non nuls. Les zêtas d'Epstein n'apparaissent pas dans les pages lues.

**Les familles.** 379 : géométrie tensorielle euclidienne (complexité, combinatoire). 382 : géométrie tensorielle
arithmétique, périodes et transcendance. 383 : problèmes diophantiens. 384 : l'hypothèse de Riemann étendue pour les
zêtas de Dedekind. Seule la famille 384 concerne des fonctions zêta ou L.

**Statut, dans les mots du dépôt source.** « This collection includes results at different stages of verification.
Not all have accompanying Lean formalizations. » « Some of the unformalized results could have issues. »

**Page de vérification indépendante.** Elle porte sur la famille 384 seule : deux défis (`ExtendedRiemannHypothesis`,
`HeckeArtin`), « all pass », cinq théorèmes sur les axiomes standards, rejeu par noyau de 2008 modules. Réserves
écrites sur la page : « The statements checked are those in OpenAI's challenge files; whether they say what the papers
claim is a separate question, not settled by these checks. » ; un vérificateur externe n'a pas pu tourner.
**La page ne contient pas le mot « tensor ».**

**Point laissé ouvert ci-dessus, maintenant tranché.** La phrase « les bornes tensorielles générales sont hors du
périmètre vérifié » est **confirmée, mais elle ne concerne pas l'hypothèse de Riemann** : elle vient de
`lean/docs/382.md` (famille 382) : « The Comparator statements do not cover the papers' general tensor bounds, adelic
comparison of Hodge filtrations, monodromy theorem for period relations, or the Mumford–Tate conjecture for abelian
varieties. » Elle ne restreint pas le périmètre de la famille 384.

**Ce qui ne change pas.** Aucune de ces annonces ne devient une hypothèse d'un de nos énoncés ; D5 et D6 restent
conditionnels. Nos séries sans produit eulérien ne sont ni impliquées ni contredites.
