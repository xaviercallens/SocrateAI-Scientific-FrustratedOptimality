# SocrateAI-Scientific-FrustratedOptimality

DOI (toutes versions) : [10.5281/zenodo.25205382](https://doi.org/10.5281/zenodo.25205382) — v3.7.0 : [10.5281/zenodo.25291259](https://doi.org/10.5281/zenodo.25291259) — v3.6.0 : [10.5281/zenodo.25276092](https://doi.org/10.5281/zenodo.25276092)

Volet physique : [SocrateAI-Scientific-FrustratedMatter](https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedMatter)

Carnet de recherche de SocrateAI Lab, ouvert et en cours. Ce n'est pas une théorie :
c'est un ensemble de questions, des calculs certifiés, et des énoncés à vérifier.

**Question de départ.** Les réseaux E8 et Leech sont optimaux pour tous les potentiels
complètement monotones à la fois (on dit « universellement optimaux » ; Cohn, Kumar, Miller,
Radchenko, Viazovska, *Annals* 2022). Pour A2, c'était la conjecture de Cohn et Kumar ; OpenAI
en a annoncé une preuve en 2026, non relue par des pairs à notre connaissance. Par le théorème de
Bernstein, c'est être optimal à toutes les échelles en même temps. Nous appelons
*frustration* le cas contraire, où l'optimum dépend du critère. Ce dépôt étudie si cette
absence de frustration géométrique se retrouve dans l'arithmétique de ces réseaux.

## Zéros de Leech dans Re s > 12 : ce qui est connu, ce que nous ajoutons

La fonction zêta d'Epstein du réseau de Leech, ζ_Λ(s) = Σ |x|^{-2s}, a des zéros dans son
demi-plan de convergence absolue Re s > 12. **Ce n'est pas un résultat à nous** :

- **connu (théorème)** : Nakamura et Pańkowski démontrent qu'elle a une infinité de zéros dans
  Re s > 12 (*J. Math. Anal. Appl.* 433 (2016) 566–577, corollaire 1.6 ; ils nomment ζ(s; L24) et
  le demi-plan σ > 12) ;
- **connu (calcul)** : Proskurin (*Zap. Nauchn. Semin. POMI* 404 (2012) 214–221 ; *J. Math. Sci.*
  193 (2013) 124–128) a calculé 3,2 millions de zéros jusqu'à Im s ≤ 1 845 107, de parties réelles
  comprises entre 11,13 et 12,85, sans certificat et sans table de valeurs.

Ce que nous ajoutons, dans la limite de nos recherches (`literature/F4_revue.md`,
`literature/F4_VERIFY.md`) : des **certificats** pour des zéros explicites, par arithmétique
d'intervalles (bibliothèque Arb, principe de l'argument). Ce sont des calculs certifiés pour des
instances de méthodes connues, pas un théorème nouveau. Trois exemples :

| centre du carré (demi-côté 0,01) | nombre de zéros certifié |
|---|---|
| 12.38401494645 + 23.32995957481 i | 1 |
| 12.35043286231 + 38.41490865739 i | 1 |
| 12.22245643537 + 52.45043044130 i | 1 |

Par contraste, les zêtas de A2 et E8 sont des produits eulériens et n'ont pas de zéro dans
ce demi-plan (fait élémentaire). Ce contraste reste modeste :

- la revue F4 (zbMATH et suivi des citations, vérifiée par un second agent) a trouvé les deux sources ci-dessus, que la revue F1 (`literature/F1_revue.md`, arXiv seulement) avait manquées (voir `LL.md`, LL-13). Verdict de nouveauté recommandé : « partiellement connu » ; les corrections ont été décidées par le propriétaire du dépôt ;
- le phénomène est attendu pour une série de Dirichlet qui n'est pas un produit eulérien ;
- la recherche (grille, sans garantie d'exhaustivité) a couvert 12,1 ≤ Re s ≤ 13,5 et 0 < Im s ≤ 1000 : 51 zéros certifiés, centres des carrés de Re s = 12,0027 à 12,6964 (borne certifiée pour le plus à droite : Re ρ > 12,6864) (`certificate_1000.json`). Un argument classique de dominance du premier terme donne Re ρ < 13,412 pour tout zéro (valeur certifiée par Arb, relecture en attente : `certify_dominance.py`) ; la méthode est connue (par exemple Banks 2026, prop. 4.1 ; Nakamura 2022, lemme 2.9), seule la valeur certifiée pour Leech est à nous ;
- l'encadrement certifié de sup Re ρ (voir l'article) applique la méthode de Bombieri–Ghosh (2011, th. 7) ; seul le calcul certifié est à nous.

Reproduire : voir `experiments/F1_leech_zeros/README.md` (environ 10 minutes sur deux cœurs).

### Ce qui est formalisé en Lean 4 (v3.7.0)

Énoncés vérifiés par le noyau, sans `sorry`, avec les seuls axiomes `propext`, `Classical.choice`, `Quot.sound`, et
recompilés depuis un clone neuf par un second agent (`lean/LEECH_M1_VERIFY.md`, `lean/LEECH_M1b_VERIFY.md`,
`lean/LEECH_M2e_VERIFY.md`). Tier A **proposé**, pas encore accepté. Tous concernent des mathématiques connues.
La série est Σ a(n) n^{-s}, où a(n) est défini par une formule en sommes de diviseurs σ₁₁, σ₅ :

- a(1), a(2), a(3) = 0, 196560, 16773120 ; a(n) ≥ 0 ; a(n) ≤ 259·n¹¹ ;
- 691·a(n) = 65520·(σ₁₁(n) − τ(n)), où τ(n) est le coefficient de la forme Δ de Mathlib ;
- pour Re s > 12, la série vaut (65520/691)(ζ(s)ζ(s−11) − L(Δ,s)) ;
- elle n'a aucun zéro pour Re s ≥ 27/2 (plus faible que la borne 13,412 certifiée par Arb) ;
- |τ(n)| ≤ (6/5)·n⁶ pour tout n ≥ 1 (borne de type Hecke, explicite).

Limites : que a(n) compte les vecteurs du réseau de Leech est classique mais **n'est pas prouvé ici** ; aucun zéro
n'est encore certifié en Lean ; ces fichiers ne sont pas importés par la racine et `lake build` ne les couvre pas
(compilation : `lean/lc_leech.sh`, chemins propres à la machine du projet, voir `lean/ROADMAP_LEECH.md`).

Article : `paper/frustrated_optimization_programme.pdf` (EN) et `paper/optimisation_frustree_programme_fr.pdf` (FR). Le premier brouillon `paper/frustrated_optimality.pdf` est périmé : sa remarque sur la nouveauté précède la revue F4.

## Ce qui n'est pas établi

- **Lean** : les énoncés de `lean/FrustratedOptimality/LeechZeros.lean` (existence de zéros au-delà de 12) restent des
  cibles avec `sorry` ; seuls les résultats listés ci-dessus et dans l'article sont prouvés.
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
| `lean/` | preuves Lean 4 et énoncés cibles |
| `paper/` | brouillon d'article (XeLaTeX) |

Travail mené avec l'aide de Claude (Anthropic). Les vérifications indépendantes par
d'autres personnes ou d'autres modèles restent à faire.
