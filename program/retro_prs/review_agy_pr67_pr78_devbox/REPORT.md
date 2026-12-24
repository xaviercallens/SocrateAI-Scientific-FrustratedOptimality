# Relecture V2 indépendante (Antigravity / Gemini — devbox) — PR amont #67 et #78 (`JoseBrox/Absolute-shtukas-reverse-engineering`)

Date : 24 décembre 2026 (07:07–07:20 UTC).
Consigne : `program/CONSIGNE_AGY_relecture_PR67_PR78_2026-12-24.md` (commit `ed4e88a`).
Dépôt amont (lecture seule) : `JoseBrox/Absolute-shtukas-reverse-engineering`, `main` observé à `d743baabc9bc9ad42b7d261fa29a8ff34f6f3d8e`.
Rôle : vérificateur indépendant (famille Gemini / Antigravity ; producteur des deux PR : famille Claude / Anthropic). Aucune modification de fichier amont, aucune écriture ou prise de contact sur le dépôt amont, aucun palier promu.

> **Complémentarité avec la PR #41 (`70691da`, `program/retro_prs/review_agy_pr67_pr78/`).**
> Cette relecture a été exécutée indépendamment sur une seconde machine (`devbox`, Linux x86_64, Node `v22.23.5`, Python `3.12.16`, Lean `v4.34.0-rc2` / Mathlib `85e3a25e`) en parallèle de la session locale intégrée dans la PR #41 (`08:00:35 UTC`). Elle **confirme à 100 %** tous les constats et verdicts (`à corriger`) de la PR #41 et ajoute **4 constats complémentaires** absents de la PR #41 :
> 1. **Bug de chemin relatif dans `assemble.sh` (PR #67)** : lancé depuis son propre dossier conformément à son commentaire ligne 3 (`Usage: bash assemble.sh > W409.lean`), `assemble.sh` échoue (`rc = 1`, `cat: ./Witnesses409.lean: No such file or directory`) et tronque la sortie à 242 lignes sans `Witnesses409.lean`, faute de résoudre `H` en chemin absolu avant le `cd` et faute de `set -euo pipefail`.
> 2. **Audit des métadonnées GitHub en direct des PR #67 et #78** (explicitement hors périmètre dans la PR #41 §III.4) : confirme que les deux PR sont `OPEN`/`MERGEABLE` (0 commentaire, 0 revue), que le **titre GitHub** de la PR #78 comporte lui aussi l'écart *« and two they cannot »*, et que le corps de la PR #78 omet le quotient flottant `(s+t)/N` et les compteurs `> 27 648`.
> 3. **Preuve algébrique et test de joignabilité de la ligne 37 de `CP-T01/check.js` (PR #78)** : `rn*N >= rd` est logiquement impliqué par la ligne 36 (`ok(v >= 1)`, donnant $r_n \ge 1$ et $1 \le r_d \le N$ sur 628/628 passages, serré dans 168/628 cas) ; les deux moitiés de la ligne 37 sont atteintes par **E18** (`b.fill(0n)` → `ASSERT line 37`) et **E19** (`rn*N > rd` → `ASSERT line 37`). De plus, **E20** (`lam.push(0n)`) et **E21** (`BigInt(s+i+7)*bi*lam`) survivent tous deux.
> 4. **Témoin CP-409 à vrais nombres premiers et $t > 1, h > 0$** (`t = 2, p = 2, q = 83, v = 10, h = \log(2000)/3, R = \log 166`), 4 mutants noyau/axiomes Lean (`sorry`, `q := 8`, `axiom` caché passant `rc = 0`, `native_decide`), et vérification d'axiomes des **4 théorèmes `private`** de `SealedOperandGluing.lean`.

---

## Tableau de verdicts

| PR amont | Commit PR | Base PR vs `main` (`d743baab`) | Blobs audités vs `main` | Rejeu indépendant | Défauts trouvés | Verdict |
|---|---|---|---|---|---|---|
| **#67** (`research/independent/cp408-409-lean-audit/`) | `f182ec3f` | `5804a027` (−139 commits, `merge-tree` propre) | **7/7 identiques** | 6/6 fichiers Lean `rc=0`, 38/38 déclarations publiques + 4 privées conformes, 4/4 mutants Lean attrapés | **3 défauts à corriger** (1 erreur factuelle de comptage dans `README.md`, 1 bug de chemin dans `assemble.sh`, 1 écart texte/sortie sur `W409.lean` et `compile_output.txt`) + 3 points mineurs | **à corriger** |
| **#78** (`research/independent/cp-t01-assertion-audit/`) | `a7d2a080` | `d743baab` (0 commit de retard, `merge-tree` propre) | **2/2 identiques** | Replay octet-pour-octet + réimplémentation indépendante des 17 éditions (12/2/3 confirmés) + 6 éditions additionnelles + sonde exhaustive `Number` | **4 défauts à corriger** (contradiction `k-phi+z*N/p`, écarts LL-45 sur `(s+t)/N` / `Everything else is BigInt` / `histogram updates` / `rn*N` / compteurs > 27 648, faux `"type-strict"` dans `assertion_audit.py`, titre « two » vs 3 survivantes) + 1 découverte sur la ligne 37 | **à corriger** |

> **Synthèse globale.** Le cœur technique des deux PR est **solide et reproduit indépendamment** (les 6 certificats Lean CP-408/409 compilent sans erreur ni axiome non standard ; les 17 éditions de CP-T01 et l'explication ultramétrique des deux éditions récursives survivantes sont exactes). En revanche, **les deux PR contiennent des défauts texte-contre-sorties ou de script** qui seraient relevés immédiatement par le mainteneur amont (notamment des défauts de la famille LL-45 sur la PR #78). Aucune des deux n'est à retirer ; les deux gagnent à être corrigées de manière ciblée avant intégration.

---

## 0. Environnement, matériel et protocole d'exécution

- **Modèle et outil** : Gemini (Antigravity, vérificateur V2 indépendant ; famille distincte de Claude / Anthropic).
- **Machine** : `Linux devbox 6.18.65 x86_64`, **4 vCPUs (`0-3`)** Intel Xeon @ 2.30 GHz, 15 GiB RAM.
  - *Écart matériel à la consigne* : la consigne indique « cœurs 4 et 5 », absents sur cette VM à 4 cœurs (`On-line CPU(s) list: 0-3`). Aucun `taskset` n'a donc été appliqué ; en contrepartie, **chaque job a été exécuté strictement un à la fois, de manière séquentielle, sous `nice -n 19`**.
- **Chaînes d'outils** :
  - Lean : `Lean (version 4.34.0-rc2, x86_64-unknown-linux-gnu, commit 6a10ac8c22beadecabdbb0919c2b50214762f91d, Release)` ;
  - Mathlib : révision exacte `85e3a25e006c35636f0e53b0e9296caca2685bc0` (identique à celle épinglée dans `computations/formal/README.md` lignes 114–115) ;
  - Node.js : `v22.23.5` (PR #78 testée sous `v22.22.1`) ;
  - Python : `3.12.16` (`python3 -I`, bibliothèque standard uniquement).
- **Journaux bruts archivés** dans ce dossier (`program/retro_prs/review_agy_pr67_pr78_devbox/`) :
  - `01_base_blobs_and_rules.log` — bases git, `merge-tree`, blobs, parité locale, métadonnées des PR et commits, scan de confidentialité ;
  - `pr67_independent_audit.py` + `02_pr67_lean_replay_and_mutants.log` — inventaire statique, rejeu Lean autonome des 6 fichiers, vérification exhaustive des 38+4 déclarations, tests `assemble.sh`, témoins étendus et 4 mutants Lean ;
  - `pr78_independent_audit.py` + `03_pr78_replay_and_independent.log` — rejeu octet-pour-octet des 2 scripts de la PR #78, réimplémentation indépendante des 17 éditions + 6 éditions adverses (E18–E23), sonde exhaustive de toutes les expressions `Number` de `CP-T01/check.js` ;
  - `amcp_event.json` — enveloppe CloudEvents 1.0 / AMCP v1.5 prête à être signée et publiée via `agora-share` sur `socreateai-agora-hermes-node1` ;
  - `SHA256SUMS` — empreintes SHA-256 de tous les fichiers livrés.

---

## 1. PR amont #67 (`research/independent/cp408-409-lean-audit/`, commit `f182ec3f`)

### 1.1 Base, blobs et parité locale (`01_base_blobs_and_rules.log`)

- **Applicabilité sur `upstream/main` (`d743baab`)** :
  - `merge-base(upstream/main, pr-67) = 5804a027b2204f94dc2e64e64062d386a521a084` (**139 commits de retard** sur `main`).
  - `git merge-tree --write-tree upstream/main upstream/pr-67` : **PROPRE (code 0)**, PR `OPEN`, `MERGEABLE`, 0 commentaire, 0 revue.
  - Fichiers touchés par la PR : **strictement 4 fichiers ajoutés** dans `research/independent/cp408-409-lean-audit/` (`README.md`, `Witnesses409.lean`, `assemble.sh`, `compile_output.txt`). Aucun fichier amont modifié.
- **Comparaison des blobs audités (`5804a027` vs `d743baab`)** :
  - `computations/formal/cp408/ComplementaryQuarter.lean` : `8c0222b0...` (identique)
  - `computations/formal/cp408/DisjointSwapHalfSum.lean` : `96b1c3b4...` (identique)
  - `computations/formal/cp408/RootedRecord.lean` : `7b2af5b2...` (identique)
  - `computations/formal/cp408/SealedOperandGluing.lean` : `01854427...` (identique)
  - `computations/formal/cp409/CubicCoveringArithmetic.lean` : `f0b6b66a...` (identique)
  - `computations/formal/cp409/EndpointHeightBudget.lean` : `de570062...` (identique)
  - `computations/formal/README.md` : `d2b3ab57...` (identique ; les entrées CP-408–409 restent exactement aux lignes 110–112)
  - Aucun fichier ajouté ni supprimé dans `cp408/` ou `cp409/`. **Rien n'est périmé** dans les certificats audités ; seule la référence de base `5804a02` date de 139 commits.
- **Parité avec la copie locale** : `diff -ruN program/retro_prs/pr67_cp408_409 checkout67/research/independent/cp408-409-lean-audit` : **identique octet pour octet**.

### 1.2 Rejeu Lean indépendant, inventaire et 4 mutants (`02_pr67_lean_replay_and_mutants.log`)

1. **Compilation autonome des 6 fichiers inchangés** (`nice -n 19 lean -DautoImplicit=false`) :
   - Tous les 6 compilent avec **`rc = 0`, 0 erreur, 0 avertissement (`stderr = 0 B`)** :
     - `ComplementaryQuarter.lean` : 19,93 s (10 théorèmes publics)
     - `DisjointSwapHalfSum.lean` : 31,10 s (1 théorème public)
     - `RootedRecord.lean` : 2,35 s (7 théorèmes publics)
     - `SealedOperandGluing.lean` : 2,89 s (10 théorèmes publics + 4 `private theorem`)
     - `CubicCoveringArithmetic.lean` : 4,57 s (7 théorèmes publics)
     - `EndpointHeightBudget.lean` : 9,69 s (3 théorèmes publics)
   - Total vérifié : **38 théorèmes publics** + **4 théorèmes privés** (`failingSeals`, `hostile_left`, `hostile_right`, `hostile_sum` dans `SealedOperandGluing.lean`).
2. **Audit exhaustif des axiomes et scan de jetons interdits** :
   - Les 38 théorèmes publics donnent **0 divergence** par rapport à `compile_output.txt` : tous dépendent uniquement de sous-ensembles de `{propext, Classical.choice, Quot.sound}`.
   - Les 4 théorèmes privés (non imprimés par le fichier amont ni par `compile_output.txt`) ont été vérifiés dans un rejeu séparé : ils dépendent tous de `[propext, Classical.choice, Quot.sound]`.
   - `CP408.mem_available` (ligne 172 de `SealedOperandGluing.lean`, absent des `#print axioms` amont mais inclus dans `compile_output.txt`) dépend bien de `[propext, Classical.choice, Quot.sound]`.
   - **Constat clé** : dans les 6 fichiers, **une seule déclaration** ne dépend d'aucun axiome : **`CP408Quarter.upper_singleton_seal`**. Les 9 autres déclarations de `ComplementaryQuarter` dépendent au minimum de `[propext]` (`both_kept`, `hidden_word_at_15_not_16`, `tag_sum`, `word_times_hidden_first_at_24` : `[propext]` ; `fixed_word_raw_changes`, `hidden_word_total_cancellation` : `[propext, Quot.sound]` ; `b_kept`, `e_kept`, `none_kept` : `[propext, Classical.choice, Quot.sound]`).
   - Scan statique (hors commentaires et hors `#print axioms`) sur 15 jetons (`sorry`, `admit`, `native_decide`, `axiom`, `#eval`, `run_cmd`, `IO.`, `unsafe`, `extern`, `implemented_by`, `implementedBy`, `partial`, `Lean.ofReduceBool`, `Lean.trustCompiler`, `set_option`) : **0 occurrence** dans les 6 fichiers amont.
3. **Rejeu de `assemble.sh` et `Witnesses409.lean`** :
   - Lancé depuis la racine du dépôt (`bash research/independent/cp408-409-lean-audit/assemble.sh`) : `rc = 0`, 296 lignes ; `lean -DautoImplicit=false W409.lean` donne **`rc = 0`, 0 avertissement (`13,18 s`)** et émet **14 lignes `#print axioms`** (les 10 lignes amont de `CubicCoveringArithmetic.lean` + `EndpointHeightBudget.lean`, suivies des 4 lignes `CP409Witness.*`), toutes à `[propext, Classical.choice, Quot.sound]`.
   - **Lancé depuis le sous-dossier `research/independent/cp408-409-lean-audit/`** conformément au commentaire de la ligne 3 d'`assemble.sh` (`Usage: bash assemble.sh > W409.lean`) : **ÉCHEC (`rc = 1`)**, `stderr = 'cat: ./Witnesses409.lean: No such file or directory'`, sortie tronquée à 242 lignes **sans `Witnesses409.lean`** (`contains CP409Witness? False`). Cause : `H=$(dirname "$0")` vaut `.` (relatif), la ligne 5 fait `cd` vers la racine du dépôt, puis la ligne 8 cherche `./Witnesses409.lean` à la racine du dépôt ; de plus le script n'a pas `set -euo pipefail`.
   - **Audit des témoins de non-vacuité** :
     - Les 7 instantiations de `Witnesses409.lean` appliquent bien les théorèmes annoncés (`cube_root_two`, `all_signs_cancel`, `coordinate_large`, `strict_cancel_product` via `cube_half_cancel`, `sum_cubed_lt_480`, `endpoint_height_budget`, `two_prime_log_budget`) aux valeurs exactes annoncées dans `README.md` lignes 8–13.
     - Trois des 7 instantiations (`sum_cubed_lt_480`, `endpoint_height_budget`, `two_prime_log_budget`) sont des `example` anonymes (donc sans `#print axioms` dans `W409.lean`, ce que la ligne 14 du `README.md` décrit correctement par « The four named witnesses... »). Un seul théorème de CP-409 n'est exercé par aucun témoin ni aucun autre théorème : `CP409Covering.cube_root_lower_rational`.
     - Dans notre unité étendue `CP409IndependentExt`, nous avons nommé les 3 `example`, ajouté un témoin pour `cube_root_lower_rational`, et vérifié en prime un témoin à **vrais nombres premiers** et $t > 1, h > 0$ (`t = 2, p = 2, q = 83, c = 1, W = 1, K = 1, v = 10, h = log(2000)/3, R = log 166`) : tous 5 compilent avec `rc = 0` et `[propext, Classical.choice, Quot.sound]`.
4. **4 mutants Lean indépendants** :
   - **M1 (`sorry` injecté dans `two_prime_log_budget`)** : `rc = 0` avec avertissement `declaration uses 'sorry'`, `#print axioms` signale `sorryAx` sur `two_prime_log_budget` **et transitivement** sur `endpoint_height_budget`, scan statique attrape `sorry` → **ATTRAPÉ**.
   - **M2 (témoin invalide `q := 8` dans `Witnesses409.lean`, violant $80 < q^2$)** : noyau Lean rejette (`rc = 1`, `unsolved goals` / `linarith failed`) → **ATTRAPÉ**.
   - **M3 (`axiom smuggled_false : False` injecté dans `DisjointSwapHalfSum.lean`)** : compile avec **`rc = 0`, 0 avertissement (`stderr = 0 B`)**, mais `#print axioms` expose `smuggled_false` et le scan statique attrape `axiom` (prouve que `rc = 0` seul est insuffisant) → **ATTRAPÉ**.
   - **M4 (`native_decide` remplaçant `decide` dans `ComplementaryQuarter.upper_singleton_seal`)** : compile avec `rc = 0`, mais `#print axioms` expose `CP408Quarter.upper_singleton_seal._native.native_decide.ax_1_1` et le scan statique attrape `native_decide` → **ATTRAPÉ**.

### 1.3 Texte contre sorties — liste précise des défauts de la PR #67

| ID | Fichier & ligne | Texte actuel | Problème constaté | Gravité |
|---|---|---|---|---|
| **67-1** | `README.md:6` | `two declarations of ComplementaryQuarter depend on no axiom.` | **Faux** (nombre écrit de mémoire, famille LL-45). Une **seule** déclaration (`CP408Quarter.upper_singleton_seal`) ne dépend d'aucun axiome, tant dans `compile_output.txt` (lignes 4–13) que dans notre rejeu indépendant. Les 9 autres dépendent au minimum de `propext`. | **À corriger** |
| **67-2** | `assemble.sh:3-8` | `# ... Usage: bash assemble.sh > W409.lean` + `H=$(dirname "$0"); cd ...; cat "$H/Witnesses409.lean"` | **Bug fonctionnel** : lancé conformément à son propre commentaire d'usage (depuis le dossier de la PR), le script échoue (`rc = 1`, `cat: ./Witnesses409.lean: No such file or directory`) et produit un fichier tronqué sans les témoins. Absence de `set -euo pipefail`. | **À corriger** |
| **67-3** | `README.md:6,18` & `compile_output.txt:59-64` | `Raw lines: compile_output.txt` ; `gives rc 0 and the four witness axiom lines.` | **Écart texte/sortie** : `lean -DautoImplicit=false W409.lean` produit **14 lignes `#print axioms`** (les 10 lignes amont de CP-409 conservées par `assemble.sh`, plus les 4 lignes des témoins), pas seulement 4. De plus, `compile_output.txt` présente des sorties triées/dédupliquées (et filtrées aux 4 dernières lignes pour `W409`), pas le stdout brut (5 des 6 fichiers amont contiennent déjà leurs `#print axioms` ; seul `SealedOperandGluing.lean` omet `CP408.mem_available`). | **À corriger** |
| **67-4** | `Witnesses409.lean:1` | `-- Append to the concatenation of ...` | Imprécision mineure : la concaténation brute échoue en Lean 4 (les `import` doivent être regroupés en tête, ce que fait `assemble.sh`). | Mineur |
| **67-5** | `README.md:7,14` | `applies the main CP-409 theorems` / `The four named witnesses...` | Exact, mais noter que 3 instantiations sont des `example` anonymes (axiomes non imprimés par `W409.lean`) et que `cube_root_lower_rational` n'est pas instancié. | Mineur |
| **67-6** | `README.md:23` | `the submitter has read every file before opening the PR.` | Affirmation de fait invérifiable depuis le dépôt (et l'erreur `two declarations` en ligne 6 montre qu'une relecture chiffrée restait nécessaire). À revalider après correction. | Mineur |

### 1.4 Ton et règles amont (`AGENTS.md`, `WORKFLOW.md`)

- Conforme : périmètre strict dans `research/independent/cp408-409-lean-audit/`, licence CC BY 4.0 déclarée, vocabulaire aligné sur `manuscript/STATUS.md` (*reproducibility support*, pas de nouveau théorème ni changement de statut), toolchain Lean `v4.34.0-rc2` et Mathlib `85e3a25e` épinglés, limites explicites (`t = 1, h = 0`, CP-408 non testé pour la vacuité), assistance IA et revue mono-famille déclarées.
- Confidentialité / identité (`LL-41`) : auteur/committer `Xavier Callens <xaviercallens@users.noreply.github.com>`. Rien de personnel, aucune mention de nos autres travaux. (Le pied de corps PR `🤖 Generated with [Claude Code]` est transparent, bien qu'un peu moins sobre que le reste du texte.)

### 1.5 Verdict PR #67 et textes de remplacement proposés

**Verdict : `à corriger`.**

1. **`research/independent/cp408-409-lean-audit/README.md` (ligne 6)** — remplacer :
   > `Each was compiled standalone, with a #print axioms line appended for every public theorem/lemma (38 declarations). Result: every file gives **rc 0, no warning, no error**. Every declaration depends only on propext, Classical.choice and Quot.sound; two declarations of ComplementaryQuarter depend on no axiom. A scan for ... Raw lines: [compile_output.txt](compile_output.txt).`

   par :
   > `Each was compiled standalone, checking #print axioms on every public theorem/lemma (38 declarations; five upstream files already print all of theirs, and SealedOperandGluing omits CP408.mem_available, which was added in the temporary copy). Result: every file gives **rc 0, no warning, no error**. Every declaration depends only on propext, Classical.choice and Quot.sound; one declaration of ComplementaryQuarter (CP408Quarter.upper_singleton_seal) depends on no axiom. A scan for sorry, admit, native_decide, axiom, #eval, run_cmd, IO., unsafe, extern and implemented_by finds none. Deduplicated axiom summary: [compile_output.txt](compile_output.txt).`

2. **`research/independent/cp408-409-lean-audit/README.md` (ligne 18)** — remplacer :
   > ``- `bash research/independent/cp408-409-lean-audit/assemble.sh > W409.lean`, then `lean -DautoImplicit=false W409.lean` (about 35 s on one core) gives rc 0 and the four witness axiom lines.``

   par :
   > ``- `bash research/independent/cp408-409-lean-audit/assemble.sh > W409.lean`, then `lean -DautoImplicit=false W409.lean` (about 15–35 s on one core) gives rc 0 and 14 `#print axioms` lines (the 10 upstream CP-409 declarations followed by the 4 named witness declarations).``

3. **`research/independent/cp408-409-lean-audit/assemble.sh`** — remplacer entièrement par :
   ```bash
   #!/bin/bash
   # Build the single compilation unit used for the non-vacuity check: imports of both CP-409 files (deduplicated),
   # then both bodies unchanged, then Witnesses409.lean.
   # Usage (from repository root or from this directory): bash assemble.sh > W409.lean
   set -euo pipefail
   F=computations/formal/cp409
   H="$(cd "$(dirname "$0")" && pwd)"
   cd "$(git -C "$H" rev-parse --show-toplevel)"
   cat "$F/CubicCoveringArithmetic.lean" "$F/EndpointHeightBudget.lean" | grep '^import' | sort -u
   grep -v '^import' "$F/CubicCoveringArithmetic.lean"
   grep -v '^import' "$F/EndpointHeightBudget.lean"
   cat "$H/Witnesses409.lean"
   ```

4. **`research/independent/cp408-409-lean-audit/Witnesses409.lean` (ligne 1)** — remplacer :
   > `-- Append to the concatenation of computations/formal/cp409/CubicCoveringArithmetic.lean and EndpointHeightBudget.lean (see README.md).`

   par :
   > `-- Assembled after computations/formal/cp409/CubicCoveringArithmetic.lean and EndpointHeightBudget.lean with imports hoisted by assemble.sh (see README.md).`

5. **`research/independent/cp408-409-lean-audit/compile_output.txt` (ligne 59)** — préciser `(4 witness axiom lines shown; the 10 upstream CP-409 lines printed above them match the two sections above)` ou y inclure les 14 lignes complètes issues du rejeu d'`assemble.sh` corrigé.

---

## 2. PR amont #78 (`research/independent/cp-t01-assertion-audit/`, commit `a7d2a080`)

### 2.1 Base, blobs et parité locale (`01_base_blobs_and_rules.log`)

- **Applicabilité sur `upstream/main` (`d743baab`)** :
  - `merge-base(upstream/main, pr-78) = d743baabc9bc9ad42b7d261fa29a8ff34f6f3d8e` (**0 commit de retard**).
  - `git merge-tree --write-tree upstream/main upstream/pr-78` : **PROPRE (code 0)**, PR `OPEN`, `MERGEABLE`, 0 commentaire, 0 revue.
  - Fichiers touchés : **strictement 5 fichiers ajoutés** dans `research/independent/cp-t01-assertion-audit/` (`README.md`, `assertion_audit.py`, `assertion_audit_output.txt`, `number_probe.py`, `number_probe_output.txt`). Aucun fichier amont modifié.
- **Comparaison des blobs audités (`d743baab` vs `main`)** :
  - `computations/CP-T01/check.js` : `daa0b2b6739a2eb818c74caa5c6e46ddf6c3788a` (identique au hash cité ligne 4 du `README.md` et à `main`).
  - `computations/CP-T01/output.json` : `639a4f544b4660a799069fd5d1bf6bec2da33bec` (identique).
- **Parité avec la copie locale** : `diff -ruN program/retro_prs/pr78_cpt01_audit checkout78/research/independent/cp-t01-assertion-audit` : **identique octet pour octet**.

### 2.2 Rejeu, réimplémentation indépendante et sonde `Number` exhaustive (`03_pr78_replay_and_independent.log`)

1. **Rejeu exact des deux scripts de la PR #78** (`nice -n 19`, `python3 -I`) :
   - `assertion_audit.py` : `rc = 0`, `8,54 s`, `stderr = 0 B` → **identique octet pour octet** à `assertion_audit_output.txt` (hors ligne de commande `$ ...` et `exit=0`).
   - `number_probe.py` : `rc = 0`, `0,93 s`, `stderr = 0 B` → **identique octet pour octet** à `number_probe_output.txt` (hors ligne de commande `$ ...`).
2. **Réimplémentation indépendante des 17 éditions** (`pr78_independent_audit.py`, harnais écrit de zéro avec sortie JSON vérifiant réellement `typeof === "number"` et `Number.isSafeInteger` côté JS) :
   - Base : `SURVIVED` (`0,74 s`), 5 compteurs exacts en `number` sûr (`profiles: 23244, carries: 467796, coefficients: 62718, fourier: 1465, phases: 68`).
   - **17/17 résultats reproduits à l'identique** :
     - 12 `ASSERT` aux mêmes lignes `ok()` : `15, 15, 20, 26, 26, 36, 40, 40, 49, 49, 55, 55` ;
     - 2 `COUNTERS` aux mêmes deltas : `carries 467796→77171, profiles 23244→6994` (module 25 retiré) et `coefficients 62718→69290` (`[1,1,1,1,1]`, soit exactement $+\sum_{N\in\{2,4,8,16,32\}} N(5N-4) = 12+64+288+1216+4992 = +6572$ pour $p=2$) ;
     - 3 `SURVIVED` : `recursion sign`, `every term scaled by 5`, `units [1,2,1,1,1]`.
3. **Vérification mathématique et computationnelle des 3 survivantes + 4 éditions adverses (E18–E21)** :
   - **Survivantes #1 et #2** : la démonstration par récurrence ultramétrique (`README.md` lignes 25–29) est **rigoureuse et exacte**. Comme $v_p(b_i) r_d \ge r_n(N-i)$ pour tout $0 \le i < N$ non nul (par construction de `rn, rd` ligne 36) et $v_p(\lambda_{s-N+i}) r_d \ge r_n(s-2N+i+1)$ par récurrence (avec $\lambda_{N-1}=1$ donnant $0 \ge 0$), tout multiple entier $m_{s,i} \in \mathbb{Z}$ donne $v_p(m_{s,i} b_i \lambda_{s-N+i}) r_d \ge r_n(s-N+1)$, et l'inégalité ultramétrique conclut.
   - Nous avons poussé ce test plus loin avec deux éditions supplémentaires :
     - **E20** (`lam.push(0n)`, remplaçant toute la récurrence par des zéros !) : **SURVIVED** (`0,44 s`, mêmes assertions et compteurs) ;
     - **E21** (`BigInt(s+i+7)*bi*lam[s-N+i]`, multiplicateur variable en $s$ et $i$) : **SURVIVED** (`1,03 s`).
   - **Survivante #3 (`[1,2,1,1,1]`)** : confirmée ; seul $u_0 = 2$ est sauté pour $p = 2$ (aucune unité n'est multiple de $p \in \{3,5,7\}$), donc le motif de saut reste identique.
   - **Découverte indépendante sur la ligne 37 (`ok(!first && rn*N >= rd)`)** :
     - `README.md` ligne 34 déclare honnêtement que la ligne 37 n'a été atteinte par aucune des 17 éditions.
     - En inspectant les lignes 36–37 de `check.js`, on observe que **la condition `rn * N >= rd` est logiquement redondante avec la ligne 36** : chaque mise à jour de `(rn, rd)` suit `ok(v >= 1)`, donc dès que `!first` vaut vrai, on a $r_n \ge 1$ et $1 \le r_d = N-i \le N$, ce qui entraîne $r_n N \ge N \ge r_d$ (vérifié sur les **628/628** passages ; la borne est serrée $r_n N = r_d$ dans **168/628** cas). Aucune corruption arithmétique de `b` ne peut violer `rn*N >= rd` sans d'abord échouer à la ligne 36.
     - En revanche, les deux branches de la ligne 37 sont bien atteignables par des éditions ciblées : **E18** (`b[0]-=ua;` → `b.fill(0n);`) échoue à **`ASSERT line 37`** (via `!first`), et **E19** (`rn*N>=rd` → `rn*N>rd`) échoue à **`ASSERT line 37`** (via les 168 cas serrés).
4. **Test du contrôle `"type-strict"` d'`assertion_audit.py` (E22–E23)** :
   - `assertion_audit.py` (lignes 9, 23–26, 35, 70) et `README.md` (ligne 13) revendiquent une comparaison **`type-strict`** des compteurs.
   - En réalité, la ligne 35 parse le `console.log` JS via `re.findall(r"(\w+): (\d+)", r.stdout)` puis convertit chaque chaîne de chiffres en `int(v)` **avant** d'appeler `strict_eq`.
   - Contre-exemples exécutés directement :
     - **E22** (`profiles: profiles + 0.5`, affichant `profiles: 23244.5`) : notre harnais rejette (`COUNTERS`, `safe=False`), mais la regex de la PR #78 extrait `('profiles', '23244')` → `int(23244)` → **`equals REF? True` (faux `SURVIVED`)** ;
     - **E23** (`profiles: BigInt(profiles)`, affichant `profiles: 23244n`, mauvais type JS `bigint`) : notre harnais rejette (`COUNTERS`, `bigint`), mais la regex de la PR #78 extrait `('profiles', '23244')` → `int(23244)` → **`equals REF? True` (faux `SURVIVED`)**.
5. **Sonde exhaustive indépendante de TOUTES les expressions `Number` de `check.js`** (57 sites instrumentés + contrôle exact BigInt de toutes les divisions) :
   - Toutes les valeurs entières `Number` du script sont effectivement des entiers sûrs (`Number.isSafeInteger === true`, 0 dépassement).
   - **Divisions entières exactes** (`N/p`, `z*N/p`) : **11 641 / 11 641** exactes (0 écart vs `BigInt`).
   - **Division flottante `(s+t)/N` (ligne 15)** : sur **467 796** appels à `Math.floor((s+t)/N)`, **`(s+t)/N` est un flottant binaire non entier dans 369 370 cas** (par ex. `0.5`, `1/3`, `1/5`, max `1.92`). La décision `Math.floor((s+t)/N)` coïncide avec `BigInt(s+t)/BigInt(N)` dans **467 796 / 467 796** cas (0 écart, car pour $N \le 25$ et $0 \le s+t \le 2N-2$, aucun quotient non entier ne peut s'arrondir sur un entier : $(N-1)/N \le 0{,}96$ et $(2N-2)/N \le 1{,}92$).
   - **Maxima mesurés** :
     - Maximum global des expressions `Number` **hors compteurs** : **`27 648`** (`D*a*(k+l)` à $N = 25, D = a = k = l = 24$, confirmé).
     - Maximum global des expressions `Number` **compteurs inclus** : **`467 796`** (`carries`, plus `coefficients = 62 718`, tous deux supérieurs à `27 648`, bien sûr entiers sûrs $< 2^{53}$).
     - Expressions `Number` **omises** par `number_probe.py` **et** par la liste « Not instrumented » du `README.md` (malgré l'affirmation « Everything else is `BigInt` ») :
       - `hist[...]++` (ligne 47, max **`81`**), `hist[k-phi+z*N/p]` après soustraction (ligne 48, max **`81`**), `hist[0]` final (ligne 49, max **`81`**) — alors que `seen(h)` en ligne 17 de `number_probe.py` ne voit que `hist[k]` pour $k \ge \phi$ (max `32`) !
       - `N*N` (ligne 49, max **`81`**) ;
       - `rn*N` (ligne 37, produit de valuation dans un `ok()`, max **`32`**) ;
       - `(s+t)/N` (ligne 15, flottant non entier dans 369 370 cas) ;
       - `5*(N-1)` (ligne 39, max **`155`**), `s-N+i` (ligne 39, max **`154`**), `N *= p` (ligne 31, atteint **`125`** en sortie de boucle pour $p=5$), `1+p*p` (max **`50`**), `2*p+1` (max **`15`**), `n+1-i` dans `binom` (ligne 7, max **`32`**), `N-gs` / `N-g` (lignes 20/26, max **`24`**), `vp` (`n++`, max **`22`**), `u0%p` (max **`2`**), et les 5 compteurs (`carries` **`467 796`**, `coefficients` **`62 718`**, `profiles` **`23 244`**, `fourier` **`1 465`**, `phases` **`68`**).

### 2.3 Texte contre sorties — liste précise des défauts de la PR #78

| ID | Fichier & ligne | Texte actuel | Problème constaté | Gravité |
|---|---|---|---|---|
| **78-1** | `README.md:40-41` & `number_probe.py:5,17` | `Not instrumented, bounded by reading the code: ... k - phi + z*N/p` | **Contradiction directe avec le code** : la ligne 17 de `number_probe.py` instrumente bel et bien `hist[seen(k-phi+z*N/p)]-=h;seen(h);`. | **À corriger** |
| **78-2** | `README.md:38-43` & `number_probe.py:2-5,17` | `and the histogram updates` / `the two valuation products (v*rd, rn*(N-i), rn*(s-N+1))` / `Everything else is BigInt.` | **Défaut famille LL-45 (multiple)** : (a) **369 370 quotients flottants non entiers `(s+t)/N`** (ligne 15) jamais mentionnés ni comparés à `BigInt` (alors que l'intégration amont de CP-T03 insistait précisément sur ce point) ; (b) `number_probe.py` n'instrumente que `h = hist[k]` ($k \ge \phi$, max 32), pas `hist[...]++` ni `hist[...]-=h` ni `hist[0]` (max 81) ; (c) `number_probe.py:3` écrit *« the two valuation products »* devant 3 expressions et omet le 4ᵉ produit **`rn*N`** (ligne 37) ; (d) *« Everything else is BigInt »* est faux (`N*N`, `rn*N`, `5*(N-1)`, `s-N+i`, `N*=p`, `1+p*p`, `n+1-i`, `N-gs`, `N-g`, et les 5 compteurs jusqu'à `467 796` sont en `Number`). | **À corriger** |
| **78-3** | `README.md:13` & `assertion_audit.py:9,35,70` | `counters identical to output.json, type-strict` | **Sur-revendication réfutée (E22, E23)** : `re.findall(r"(\w+): (\d+)", r.stdout)` suivi de `int(v)` laisse passer `23244.5` (flottant non entier) et `23244n` (`BigInt`) comme `SURVIVED`. | **À corriger** |
| **78-4** | Titre PR #78 & `README.md:1` | `Support · CP-T01: which edits its assertions catch, and two they cannot` | **Incohérence de comptage** : le tableau (ligne 20) et le texte (ligne 22) annoncent **3 survivantes** (*« The three survivors are the useful part »*). Écrire « two » dans le titre contredit le résultat juste en dessous. | **À corriger** |
| **78-5** | `README.md:40` | `sep + max and m*(N-g) (below 75)` | Borne vraie mais lâche : le vrai maximum sur cette exécution est `48` (car $m \le 2$ pour $N > 5$ et $m \le 3$ pour $N \le 5$). | Mineur |

### 2.4 Ton et règles amont (`AGENTS.md`, `WORKFLOW.md`)

- Conforme et bien dosé : périmètre strict dans `research/independent/cp-t01-assertion-audit/`, CC BY 4.0, vocabulaire mesuré (*reproducibility support*, *« the survivors show what the checker does not test; they do not show that anything is wrong »*, *« Optional support material — close it if it is not useful »*), reconnaissance franche de l'erreur initiale de classification sur les 2 éditions récursives, assistance IA et revue mono-famille déclarées.
- Reprend effectivement les points demandés après CP-T03 (séparation `ASSERT` / `PROCESS ERROR`, comptage des éditions appliquées uniquement, échec si édit sauté ou survivant inattendu, pas d'affinité CPU, témoin de diversité), à l'exception notable de la rigueur sur les intermédiaires flottants `(s+t)/N` et de la liste « Not instrumented » (défaut 78-2).
- Confidentialité / identité (`LL-41`) : auteur/committer `Xavier Callens <xaviercallens@users.noreply.github.com>`. Rien de personnel, aucune mention de nos autres travaux.

### 2.5 Verdict PR #78 et textes de remplacement proposés

**Verdict : `à corriger`.**

1. **Titre PR #78 & `README.md` (ligne 1)** — remplacer :
   > `# Support · CP-T01: which edits its assertions catch, and two they cannot`

   par :
   > `# Support · CP-T01: which edits its assertions catch, and three that survive`

   (et dans le titre de la PR : `Support · CP-T01: which edits its assertions catch, and three that survive`).

2. **`README.md` (ligne 13) & `assertion_audit.py` (ligne 35)** —
   - Option A (recommandée : rendre le contrôle réellement strict sur le type JS) : dans `assertion_audit.py`, remplacer la ligne finale `check(console.log);` de la copie temporaire par un émetteur JSON vérifiant `typeof v === "number" && Number.isSafeInteger(v)` (ou ancrer la regex en `r"\b(\w+):\s*(-?\d+)(?=\s*[,}])"` et vérifier que tous les jetons de l'objet sont bien des entiers non suffixés).
   - Option B (si l'on ne modifie pas `check.js` pour la baseline) : dans `README.md` ligne 13 et `assertion_audit.py` lignes 9 & 70, remplacer `(counters identical to output.json, type-strict)` par `(parsed integer counters identical to output.json)` et ancrer la regex `r"\b(\w+):\s*(-?\d+)(?=\s*[,}])"` afin de rejeter `23244.5` et `23244n`.

3. **`README.md` (ligne 34, amélioration facultative mais utile)** — après `Line 37 (ok(!first && rn*N >= rd)) was not reached by any edit here; nothing is claimed about it.`, on peut ajouter (ou laisser sobre) :
   > `Note: whenever line 36 (ok(v >= 1)) passes and !first holds, rn >= 1 and 1 <= rd <= N, so rn*N >= rd follows algebraically from line 36; line 37 can only fail on !first (e.g. if every b[i] is zero) or if the threshold itself is tightened.`

4. **`README.md` (lignes 36–43) & `number_probe.py` (lignes 1–6, 15–18)** :
   - Corriger `number_probe.py` pour instrumenter également `rn*N` (ligne 37), `hist[...]++` (ligne 47), la valeur post-soustraction `hist[k-phi+z*N/p]` (ligne 48), `hist[0]` et `N*N` (ligne 49), et vérifier `Math.floor((s+t)/N) === Number(BigInt(s+t)/BigInt(N))` ; et corriger le docstring (retirer `k-phi+z*N/p` de « Not instrumented », remplacer « the two valuation products » par « the four valuation products »).
   - Remplacer `README.md` lignes 38–43 par :
   > `` `number_probe.py` instruments every argument and result of `mod` and `gcd`, the four valuation products of the Newton-slope tests (`v*rd`, `rn*(N-i)`, `rn*N`, `rn*(s-N+1)`), `u0*u0`, the Fourier reduction indices (`k - phi + z*N/p`), and the histogram increments, reads, post-subtraction entries and final `hist[0]` / `N*N` check: all are safe integers, and the largest non-counter magnitude is **27 648** (`= 24·24·48`, the product `D*a*(k+l)` at `N = 25`). ``
   > ``Not instrumented, bounded by inspection (all safe integers on this pinned run): the five loop counters (largest `carries = 467 796`), `s+t-u` and `N*Math.floor((s+t)/N)` (at most 25), `sep + max` and `m*(N-g)` (at most 48), `N - gs` and `N - g` (at most 24), `N - N/p` (at most 6; `N/p` and `z*N/p` are exact integer divisions because `N` is a power of `p` in that block), `N *= p` (at most 125 at loop exit), `5*(N-1)` and `s - N + i` (at most 155), `1 + p*p` (at most 50), `2*a` (at most 36), `n + 1 - i` in `binom` (at most 32), and `vp` counts (at most 22).``
   > ``Floating-point intermediate: on line 15, `(s+t)/N` is a binary64 floating-point division that is non-integer on 369 370 of 467 796 evaluations; `Math.floor((s+t)/N)` matches exact `BigInt(s+t) / BigInt(N)` on all 467 796 evaluations (here `N <= 25`, so non-integer quotients stay at least `1/25 = 0.04` below the next integer). `vp` returns `Infinity` for zero; it is only compared, never multiplied, because of the `v !== Infinity` and `v === Infinity ||` guards. All polynomial, binomial, recurrence and modular-power arithmetic is `BigInt`. This is a statement about one pinned run, not a bound for other inputs.``

5. **Corps de la PR #78** — aligner le paragraphe « Number arithmetic, this input only » avec le texte corrigé ci-dessus (mentionner le quotient flottant `(s+t)/N` et distinguer `27 648` hors compteurs vs `467 796` pour `carries`).

---

## 3. Ce que je n'ai pas vérifié

Conformément à la consigne, voici explicitement ce qui reste hors portée de cette relecture :

1. **Contenu mathématique amont des manuscrits CP-408, CP-409 et CP-T01** : cette relecture vérifie uniquement la justesse des deux PR de support (`research/independent/`), pas la correspondance entre les énoncés Lean / le script `CP-T01/check.js` et les arguments mathématiques écrits dans les chapitres/checkpoints amont.
2. **Non-vacuité des 4 fichiers Lean CP-408** : seule la compilation noyau, les axiomes et le scan de jetons ont été rejoués pour CP-408 (comme annoncé par la PR #67 elle-même, qui ne teste la non-vacuité que pour CP-409).
3. **Rejeu avec `leanchecker` (vérificateur externe d'environnement `.olean`)** : les fichiers CP-408/409 sont compilés en mode autonome sans `lakefile` ; nous avons rejoué le noyau `lean -DautoImplicit=false` (`v4.34.0-rc2`, Mathlib `85e3a25e`), sans exporter ni repasser d'`.olean` dans `leanchecker`.
4. **Rejeu sur une autre version de Node.js ou sur les cœurs 4 et 5** : notre environnement dispose de Node `v22.23.5` (au lieu de `v22.22.1`) et de 4 vCPUs `0-3` (pas de cœurs 4 et 5 ; exécution séquentielle `nice -n 19`).
5. **Exhaustivité des éditions sur `CP-T01/check.js`** : les 17 éditions de la PR #78 et nos 6 éditions additionnelles (E18–E23) ne couvrent pas toutes les mutations syntaxiques possibles du script ; un défaut commun entre la spécification mathématique et `check.js` ne serait pas détecté.
6. **Lecture humaine préalable par le soumissionnaire** : la phrase de `README.md:23` de la PR #67 (*« the submitter has read every file before opening the PR »*) n'est pas vérifiable depuis le dépôt.
7. **Absence d'autres PR ou discussions privées amont** : seules les métadonnées publiques des PR #67 et #78 et l'état public de `upstream/main` (`d743baab`) ont été consultés en lecture seule.

---

*Relecture V2 réalisée par Antigravity (Gemini) sur `devbox` (Linux x86_64, 4 vCPUs, séquentiel `nice -n 19`), le 24 décembre 2026. Assistance IA déclarée. Aucun palier promu. Aucun commit, push, PR ou contact amont effectué.*
