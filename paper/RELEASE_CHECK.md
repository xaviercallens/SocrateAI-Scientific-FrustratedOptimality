# RELEASE_CHECK — versions et DOI cités par l'article (21 décembre 2026, tâche T3)

État relevé sans rien publier ni créer : `git tag`, `gh release list`, API publique de Zenodo
(`GET https://zenodo.org/api/records/<id>`, sans jeton), `.zenodo.json`, `CITATION.cff`, `README.md`.

## Ce qui existe

| Source | Version | DOI | État réel |
|---|---|---|---|
| Zenodo, DOI de concept | toutes | 10.5281/zenodo.25205382 | publié ; résout vers la dernière version publiée |
| Zenodo, v3.14.0 | 3.14.0 | 10.5281/zenodo.25466128 | **publié** (HTTP 200, `version` = 3.14.0) ; dernière version publiée |
| Zenodo, v3.12.0 | 3.12.0 | 10.5281/zenodo.25409060 | publié (HTTP 200) ; ligne historique de `RESULTS_LOG.md`, exacte pour cette version |
| Zenodo, v3.15.0 | 3.15.0 | 10.5281/zenodo.25485659 | **brouillon non publié** (HTTP 404 en public) ; DOI réservé, ne résout pas |
| GitHub release v3.15.0 | 3.15.0 | — | **brouillon** (`gh release list` : Draft) |
| GitHub release v3.14.0 | 3.14.0 | — | publiée, « Latest » |
| tag git `v3.15.0` | — | — | existe, commit fe2f84a (21 déc. 12:07) |
| tag git `v3.14.0` | — | — | existe, commit f6ac540 (20 déc. 23:37) |
| `.zenodo.json` | 3.9.0 | — | périmé (décrit la version Leech du 18 déc.) |
| `CITATION.cff` | 3.9.0, 2026-12-18 | 10.5281/zenodo.25205382 | version périmée ; DOI de concept correct |
| `README.md`, ligne 3 | 3.15.0 | 10.5281/zenodo.25485659 | **lien mort** tant que le brouillon n'est pas publié |
| article, section « Data, code and disclosure » (avant T3) | 3.15.0 | concept 25205382 | version non publiée présentée comme la version de référence |

## Contenu des versions par rapport à l'article

- L'article lui-même (premier commit 1f910ee) et toutes ses corrections sont **postérieurs** au tag `v3.15.0` : aucune version taguée ne contient l'article.
- Les demi-plans CsCl et blende (F42, commit 96a9fd4) ne sont **pas** dans `v3.14.0`, seule version publiée sur Zenodo qui pourrait les contenir chronologiquement ; ils sont dans `v3.15.0` (brouillon).

## Incohérences

1. L'article citait « version 3.15.0 » alors que cette version n'est publiée ni sur Zenodo ni sur GitHub, et qu'elle ne contient pas l'article.
2. `README.md` affiche un DOI de version (25485659) qui ne résout pas.
3. `.zenodo.json` et `CITATION.cff` annoncent 3.9.0.
4. `RESULTS_LOG.md` n'est pas incohérent : sa ligne v3.12.0 / 25409060 est historique et exacte.

## Corrections proposées (décision de Xav ; rien n'a été publié ni créé)

- **Article (fait dans T3)** : citer seulement ce qui est vérifiable maintenant, c'est-à-dire le DOI de concept et la dernière version publiée (3.14.0, 25466128), en précisant qu'elle ne contient pas encore F42 ni l'article. La version de référence de l'article reste notée « [à fixer avant soumission] ».
- **Avant soumission** : publier une version (3.15.x ou 3.16.0) qui contienne l'article corrigé, puis remplacer le crochet par cette version et son DOI.
- **README** : soit publier le brouillon 25485659, soit retirer ce lien en attendant, sur décision de Xav.
- **`.zenodo.json` / `CITATION.cff`** : passer à la version publiée suivante au moment de la prochaine release, avec `date-released` correspondante et un titre qui mentionne les sommes de réseau chargées.
