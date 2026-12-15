# SocrateAI-Scientific-FrustratedOptimality

DOI (v3.5.0): [10.5281/zenodo.25251979](https://doi.org/10.5281/zenodo.25251979) — toutes versions : [10.5281/zenodo.25205382](https://doi.org/10.5281/zenodo.25205382)

Volet physique : [SocrateAI-Scientific-FrustratedMatter](https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedMatter)

Carnet de recherche de SocrateAI Lab, ouvert et en cours. Ce n'est pas une théorie :
c'est un ensemble de questions, un premier calcul certifié, et des énoncés à vérifier.

**Question de départ.** Les réseaux E8 et Leech sont optimaux pour tous les potentiels
complètement monotones à la fois (on dit « universellement optimaux » ; Cohn, Kumar, Miller,
Radchenko, Viazovska, *Annals* 2022). Pour A2, c'était la conjecture de Cohn et Kumar ; OpenAI
en a annoncé une preuve en 2026, non relue par des pairs à notre connaissance. Par le théorème de
Bernstein, c'est être optimal à toutes les échelles en même temps. Nous appelons
*frustration* le cas contraire, où l'optimum dépend du critère. Ce dépôt étudie si cette
absence de frustration géométrique se retrouve dans l'arithmétique de ces réseaux.

## Premier résultat (calcul certifié, non relu par des pairs)

La fonction zêta d'Epstein du réseau de Leech, ζ_Λ(s) = Σ |x|^{-2s}, a des zéros dans son
demi-plan de convergence absolue Re s > 12. Trois d'entre eux sont certifiés par
arithmétique d'intervalles (bibliothèque Arb, principe de l'argument) :

| centre du carré (demi-côté 0,01) | nombre de zéros certifié |
|---|---|
| 12.38401494645 + 23.32995957481 i | 1 |
| 12.35043286231 + 38.41490865739 i | 1 |
| 12.22245643537 + 52.45043044130 i | 1 |

Par contraste, les zêtas de A2 et E8 sont des produits eulériens et n'ont pas de zéro dans
ce demi-plan (fait élémentaire). Ce contraste nous paraît intéressant ; il reste modeste :

- une revue de littérature partielle n'a trouvé aucun article sur ces zéros (un survey de 2007 dit n'en rien savoir), mais elle n'a pas utilisé zbMATH ni MathSciNet : voir `literature/F1_revue.md`. La nouveauté reste à confirmer ;
- le phénomène est attendu pour une série de Dirichlet qui n'est pas un produit eulérien ;
- la recherche (grille, sans garantie d'exhaustivité) a couvert 12,1 ≤ Re s ≤ 13,5 et 0 < Im s ≤ 1000 : 51 zéros certifiés, centres des carrés de Re s = 12,0027 à 12,6964 (borne certifiée pour le plus à droite : Re ρ > 12,6864) (`certificate_1000.json`). Un argument élémentaire de dominance du premier terme donne Re ρ < 13,412 pour tout zéro (certifié par Arb, relecture en attente : `certify_dominance.py`).

Reproduire : voir `experiments/F1_leech_zeros/README.md` (environ 10 minutes sur deux cœurs).
Brouillon de l'article : `paper/frustrated_optimality.pdf`.

## Ce qui n'est pas établi

- **Lean** : aucun fichier n'est encore compilé. Les énoncés de `lean/` sont des cibles.
- **D5, D6** (zéros des énergies de A2 et E8) dépendent de RH/GRH, importées de l'archive
  Lean d'Alpöge–Claude (20 novembre 2026). Elle n'est pas relue par des pairs et elle est
  discutée : une critique de Nielsen la conteste, un audit indépendant
  ([arXiv:2611.37492](https://arxiv.org/abs/2611.37492)) répond à cette objection précise sans
  certifier la preuve. Nous n'avons pas compilé l'archive.
- **U2** (unicité de A2 parmi les configurations périodiques) n'est **pas un résultat à nous** :
  Faulhuber et Petersen l'ont publié en prépublication
  ([arXiv:2611.06278](https://arxiv.org/abs/2611.06278)), à partir de la preuve d'OpenAI.
- **U4** et la conjecture sur l'indice de frustration sont des conjectures.

Les erreurs trouvées en route sont consignées dans `LL.md`. Corrections et objections
bienvenues (issues).

## Structure

| Chemin | Contenu |
|---|---|
| `AGENTS.md` | règles communes aux agents (tiers, énoncés figés, producteur ≠ vérificateur) |
| `CLAUDE.md`, `GEMINI.md`, `.agent/rules/` | points d'entrée Claude Code, Gemini CLI, Antigravity |
| `program.md` | boucle autoresearch, échelons, budget |
| `RESEARCH_DIRECTIONS.md` | pistes et statut |
| `LL.md` | journal des erreurs et corrections |
| `experiments/F1_leech_zeros/` | recherche, double vérification, certificat |
| `lean/` | énoncés Lean (non compilés) |
| `paper/` | brouillon d'article (XeLaTeX) |

Travail mené avec l'aide de Claude (Anthropic). Les vérifications indépendantes par
d'autres personnes ou d'autres modèles restent à faire.
