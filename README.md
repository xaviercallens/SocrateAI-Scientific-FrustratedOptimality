# SocrateAI-Scientific-FrustratedOptimality

SocrateAI Lab — optimalité frustrée : réseaux universellement optimaux (A2, E8, Leech),
fonctions zêta d'Epstein, unicité des optimiseurs, et corollaires des preuves récentes
de RH/GRH/ERH.

## Premier résultat (Tier B, 14 déc. 2026)

La fonction zêta d'Epstein du réseau de Leech, ζ_Λ(s) = Σ |x|^{-2s}, a des zéros dans
son **demi-plan de convergence absolue** Re s > 12. Trois sont certifiés par
arithmétique d'intervalles (Arb, principe de l'argument) :

| centre du carré (demi-côté 0,01) | enroulement |
|---|---|
| 12.38401494645 + 23.32995957481 i | 1 ± 3·10⁻¹¹ |
| 12.35043286231 + 38.41490865739 i | 1 ± 3·10⁻¹¹ |
| 12.22245643537 + 52.45043044130 i | 1 ± 5·10⁻¹¹ |

Par contraste, les zêtas de A2 et E8 sont des produits eulériens et n'ont aucun zéro
dans leur demi-plan de convergence absolue. Leech est universellement optimal
géométriquement mais « arithmétiquement frustré ». Détails : `paper/`.

## Structure

| Chemin | Contenu |
|---|---|
| `AGENTS.md` | règles communes (tiers, énoncés figés, producteur ≠ vérificateur) |
| `CLAUDE.md`, `GEMINI.md`, `.agent/rules/` | points d'entrée Claude Code, Gemini CLI, Antigravity |
| `program.md` | boucle autoresearch, échelons, budget |
| `RESEARCH_DIRECTIONS.md` | toutes les pistes, avec statut |
| `LL.md` | journal des erreurs et corrections |
| `experiments/F1_leech_zeros/` | recherche, double vérification, certificat Arb |
| `lean/` | énoncés Lean (D5, D6, U1, Leech, échelle Stepanov) — **non compilés à ce jour** |
| `paper/` | document scientifique (LaTeX, XeLaTeX) |

## Statut honnête

- F1 : Tier B (certificat reproductible). Nouveauté à confirmer par revue de littérature.
- D5, D6 : conditionnels à RH/GRH (archive Lean d'Alpöge, vérifiée par le noyau,
  pas encore relue par des pairs). Lean non compilé.
- U1 : Montgomery 1988 (Tier L). U2 conditionnel. U3 prouvé sur papier. U4 conjecture.
- Lean : aucun fichier n'a encore été compilé ; premier travail d'un agent.
