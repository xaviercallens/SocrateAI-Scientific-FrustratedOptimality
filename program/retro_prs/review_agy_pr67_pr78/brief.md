You are a verifier from another model family. You did NOT write the two contributions below. Try to refute them.
NO commit, NO push, NO pull request, NO comment, NO contact with any remote repository or third party (network: read-only fetch at most).
Do not modify any tracked file. Write everything (REPORT.md, your scripts, raw logs, SHA256SUMS) into OUT=OUT
CHECKOUT67=CHECKOUT67 (detached at f182ec3f; contribution in research/independent/cp408-409-lean-audit/)
CHECKOUT78=CHECKOUT78 (detached at a7d2a080; contribution in research/independent/cp-t01-assertion-audit/)
Both are checkouts of the same upstream repository; its current main is the ref origin/main (d743baab) in either checkout.
Python with python-flint if needed: PYTHON_ARB -I . Node and Lean (elan/lake) may be on PATH: check; if a toolchain is missing say so, do not install anything system-wide.
Resources: one job at a time, taskset -c 4,5 nice -n 19. No 10-minute limit: start long commands with nohup and poll.
The full instruction follows (in French).

# Consigne pour agy : relecture complète de nos deux PR amont ouvertes, #67 et #78 (24 déc. 2026)

Demandée par Xav. Tu es d'une autre famille de modèle que le producteur (Claude). Tu n'as pas écrit ces contributions :
cherche à les réfuter, comme le ferait le mainteneur du dépôt amont.

## Objets
Deux contributions « supporting verification » envoyées à un dépôt tiers (copie locale dans `program/retro_prs/`) :

| PR amont | Dossier dans le dépôt amont | Copie locale | Commit |
|---|---|---|---|
| #67 | `research/independent/` : audit Lean de CP-408 et CP-409 (rejeu noyau, axiomes, témoins de non-vacuité) | `program/retro_prs/pr67_cp408_409/` | `f182ec3f` |
| #78 | `research/independent/cp-t01-assertion-audit/` : quelles éditions les assertions de CP-T01 attrapent | `program/retro_prs/pr78_cpt01_audit/` | `a7d2a080` |

Deux checkouts détachés du dépôt amont sont préparés, un par commit (`CHECKOUT67`, `CHECKOUT78` dans le brief de lancement).

## À faire pour chacune
1. **Base.** Le commit est-il encore applicable sur le `main` amont actuel ? Les fichiers audités ont-ils changé depuis (comparer les
   blobs) ? Si oui, dire ce qui est périmé.
2. **Rejeu.** Relancer chaque script et chaque commande du README ; comparer aux sorties archivées, octet pour octet quand c'est possible.
   Pour #67 : recompiler les fichiers Lean si la chaîne d'outils est disponible, relire `#print axioms`, vérifier que les témoins de
   non-vacuité prouvent bien ce que le README dit, écrire au moins deux mutants à toi.
   Pour #78 : refaire l'audit des 17 éditions avec ton propre code ; vérifier les trois « survivantes » et leur explication ; contrôler
   la sonde d'exactitude des nombres.
3. **Texte contre sorties.** Chaque phrase du README qui décrit une sortie, ligne à ligne. Chercher en particulier les défauts trouvés
   le 23 déc. dans la contribution CP-T03 : « aucun flottant » dit d'un code qui en exécute, compte dû à un arrondi présenté comme une
   mesure, tailles ou nombres écrits de mémoire, limites incomplètes (LL-45 de `LL.md`).
4. **Ton et règles amont.** Lire `AGENTS.md` et `WORKFLOW.md` du dépôt amont. La contribution reste-t-elle dans son dossier ? Le
   vocabulaire est-il mesuré (vérification d'appui, pas un théorème) ? Rien de personnel, rien sur nos autres travaux ?
5. **Verdict par PR** : à laisser telle quelle / à corriger (liste précise, avec le texte de remplacement proposé) / à retirer.
6. **Ce que tu n'as pas vérifié.**

## Règles
- Un job à la fois, `nice -n 19`, cœurs 4 et 5. Pas de limite de 10 minutes : lancer les commandes longues avec `nohup` et les suivre.
- Ne modifier aucun fichier suivi. Écrire `REPORT.md` (tableau de verdicts), tes scripts et les journaux bruts dans le dossier `OUT`.
- **Aucun commit, aucun push, aucune PR, aucun commentaire, aucun contact avec le dépôt amont ni avec un tiers.** Lecture seule en réseau.
- Aucun palier promu. Les corrections éventuelles seront faites par le producteur, et poussées par Xav.
