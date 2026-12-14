# SocrateAI-Scientific-FrustratedOptimality

Carnet de recherche de SocrateAI Lab, ouvert et en cours. Ce n'est pas une théorie :
c'est un ensemble de questions, un premier calcul certifié, et des énoncés à vérifier.

**Question de départ.** Les réseaux A2, E8 et Leech sont optimaux pour tous les potentiels
complètement monotones à la fois (on dit « universellement optimaux »). Par le théorème de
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

- nous n'avons **pas encore vérifié** que ce résultat est nouveau (revue de littérature à faire) ;
- le phénomène est attendu pour une série de Dirichlet qui n'est pas un produit eulérien ;
- la recherche n'a couvert que 12,1 ≤ Re s ≤ 16,1 et 0 < Im s ≤ 60.

Reproduire : voir `experiments/F1_leech_zeros/README.md` (environ 10 minutes sur deux cœurs).
Brouillon de l'article : `paper/frustrated_optimality.pdf`.

## Ce qui n'est pas établi

- **Lean** : aucun fichier n'est encore compilé. Les énoncés de `lean/` sont des cibles.
- **D5, D6** (zéros des énergies de A2 et E8) dépendent de RH/GRH, importées de l'archive
  Lean d'Alpöge–Claude (vérifiée par le noyau, pas encore relue par des pairs).
- **U2** dépend d'un théorème d'optimalité universelle de A2 généré par IA, non relu.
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
