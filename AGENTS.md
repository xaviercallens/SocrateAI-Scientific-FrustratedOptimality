# AGENTS.md — règles communes à tous les agents

Ce fichier est la source unique des règles. `CLAUDE.md` (Claude Code), `GEMINI.md`
(Gemini CLI) et `.agent/rules/` (Antigravity) renvoient ici. En cas de conflit, ce
fichier gagne.

## Mission

Étudier l'**optimalité frustrée** : quand un même objet est-il optimal pour tout un
ensemble de critères (non frustré), et quand les critères se contredisent-ils
(frustré) ? Terrain principal : les réseaux universellement optimaux A2, E8, Leech,
leurs fonctions zêta d'Epstein, l'unicité des optimiseurs, et les retombées des
preuves récentes de RH/GRH (Alpöge–Claude, Lean, nov. 2026) et ERH (OpenAI, déc. 2026).

## Tiers épistémiques (obligatoires sur chaque énoncé)

| Tier | Sens | Preuve exigée |
|---|---|---|
| **A** | vérifié par le noyau Lean | `lake build` vert, zéro `sorry`, `#print axioms` ⊆ {propext, Classical.choice, Quot.sound} + hypothèses importées nommées |
| **B** | calcul exact ou certifié | script reproductible, arithmétique exacte ou par boules (Arb), sortie archivée |
| **L** | littérature publiée | référence précise, lue (pas citée de mémoire) |
| **C** | conjecture / heuristique | marquée comme telle, avec un test de réfutation |

Un énoncé **conditionnel** (RH, GRH, Imported Claim UO) garde son tier, mais
l'hypothèse importée apparaît dans l'énoncé Lean et dans le titre du résultat.

## Règles dures

1. **Énoncés figés.** Les fichiers `lean/FrustratedOptimality/*.lean` contiennent des
   énoncés validés par l'humain. Un agent peut changer une *preuve*, jamais un
   *énoncé*, sauf pour le faire typer sans changer son sens ; tout changement de
   sens passe par une issue et l'accord de Xav.
2. **Producteur ≠ vérificateur.** L'agent qui écrit une preuve ou un calcul ne le
   valide pas. Un second agent (autre modèle si possible) relit et rejoue.
3. **Aucune promotion de tier par une IA seule.** Passage C → B ou B → A :
   verdict humain, consigné dans `LL.md`.
4. **Pas de nombres inventés.** Toute constante a une source (script, référence).
   Toute trace d'exécution collée dans un document doit être reproductible.
5. **Pré-enregistrement.** Une expérience décrit sa métrique et son critère de
   réussite *avant* d'être lancée, dans `program.md`, sous un tag git `prereg/<id>`.
6. **Journal des leçons.** Toute erreur trouvée (bug, mauvaise citation, énoncé
   vacant) va dans `LL.md` avec la correction.
7. **Anti-numérologie.** Une coïncidence numérique (ex. 24 = 8+8+8) n'est pas un
   résultat. Elle devient au plus un énoncé Tier C avec un test.

## Boucle autoresearch (à la Karpathy)

Voir `program.md`. Résumé : une branche par hypothèse, une métrique scalaire
(nombre d'échelons clos sans `sorry`), un budget fixe par expérience (30 min),
on garde ou on jette, tout est commité. Le fichier d'échelons est figé.

## Commandes

```bash
# Lean
cd lean && lake exe cache get && lake build
# Tout revérifier et mettre à jour les empreintes : REPRODUCE.md
# F1 (zéros de Leech) — reproduire le certificat
pip install --require-hashes -r repro/requirements.lock
python3 -I experiments/F1_leech_zeros/scan.py        # recherche (~9 min, 2 cœurs)
python3 -I experiments/F1_leech_zeros/verify.py      # double calcul indépendant
python3 -I experiments/F1_leech_zeros/certify_Z.py   # certificat Arb (Tier B)
# Papier
cd paper && latexmk -xelatex frustrated_optimality.tex
```

## Routage des modèles

| Rôle | Usage | Exemples |
|---|---|---|
| T0 architecte | énoncés, plan, revue critique | Claude Opus / Fable, Gemini Deep Think |
| T1 exécutant | preuves Lean courtes, scripts | Claude Sonnet, Gemini Pro |
| T2 grind | tactiques répétitives avec vérificateur objectif | Haiku, Gemini Flash |

Règle : T2 seulement là où un vérificateur objectif (noyau Lean, Arb) tranche.
