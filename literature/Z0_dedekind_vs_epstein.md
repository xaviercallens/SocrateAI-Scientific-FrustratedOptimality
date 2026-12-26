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
