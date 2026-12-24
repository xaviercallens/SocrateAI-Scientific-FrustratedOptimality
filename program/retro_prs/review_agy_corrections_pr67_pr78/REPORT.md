# Rapport de contre-vérification inter-familles — Corrections du 24 décembre 2026 sur les PR amont #67 et #78

- **Date de vérification :** 24 décembre 2026
- **Famille du vérificateur :** Google Gemini (modèle distinct de la famille productrice Claude / Anthropic ; nous n'avons rédigé aucune des corrections auditées)
- **Posture :** relecture contradictoire visant à réfuter les corrections poussées après deux revues antérieures de notre famille
- **Périmètre audité :**
  - **Contribution #67** (`CHECKOUT67=CHECKOUT67`, branche `support/cp408-409-lean-audit`, tête `c3a8a8f43ff57794bcaf0afb0811c235916e0bda`, diff `f182ec3f..c3a8a8f4`, dossier `research/independent/cp408-409-lean-audit/`)
  - **Contribution #78** (`CHECKOUT78=CHECKOUT78`, branche `support/cpt01-assertion-audit`, tête `9dfb562ebd6bafe9d63161ca2970b2ea57154201`, diff `a7d2a080..9dfb562e`, dossier `research/independent/cp-t01-assertion-audit/`)
- **Contraintes respectées :** aucun commit, aucun push, aucune PR, aucun commentaire, aucun contact réseau ; aucun fichier suivi (ni non suivi) créé ou modifié dans `CHECKOUT67` ni `CHECKOUT78` (`git status --porcelain` vide avant et après) ; un seul travail à la fois sous `taskset -c 5 nice -n 19` ; Python lancé via `python3 -I` ; aucune installation.

---

## Synthèse des verdicts

| Contribution | Plage de commits revue | Défauts antérieurs corrigés ? | Rejeu complet & comparaison aux sorties archivées | Nouveaux tests adverses / mutants | Audit ligne par ligne du `README.md` | Verdict final |
|---|---|---|---|---|---|---|
| **#67** (`cp408-409-lean-audit`) | `f182ec3f..c3a8a8f4` (`6e4b3e59`, `c3a8a8f4`) | **Oui (5/5)** : `67-D1`..`67-D4` + bogue de chemin / `set -euo pipefail` de `assemble.sh` (+ commentaire d'en-tête de `Witnesses409.lean`) | **Confirmé** : `assemble.sh` identique octet pour octet depuis la racine, son propre dossier et l'extérieur ; `lean v4.34.0-rc2` + Mathlib `85e3a25e` (`-DautoImplicit=false`) donne `rc=0`, 0 warning, `38/38` lignes des 6 fichiers et `10/10` lignes brutes de `W409.lean` identiques à `compile_output.txt` | **M3** désormais **rejeté (`rc=1`)** ; **N1** (`480 → 478` dans `sum_cubed_lt_480`) **rejeté (`rc=1`)** ; **N2** (`p < 0` vacu dans `logarithmic_width` indirect) **rejeté (`rc=1`)** ; **N3** (verrou de régime `K=c=W=1, t≤2`) survit (`rc=0`), confirmant la section `Limits` | **Aucune erreur factuelle** (tous les comptes `30/3/4/1`, `37/38`, `8/10 + 2`, `10` témoins, blobs et mentions du relecteur sont exacts) | **CONFORME EN L'ÉTAT** (*fine as it is*) |
| **#78** (`cp-t01-assertion-audit`) | `a7d2a080..9dfb562e` (`d0be8716`, `9dfb562e`) | **Oui (6/6)** : `78-D1`..`78-D5` + atteinte et remarque mathématique de la ligne 37 | **Confirmé** : `assertion_audit.py` (`2831` octets) et `number_probe.py` (`278` octets) reproduisent `assertion_audit_output.txt` et `number_probe_output.txt` **octet pour octet** (`rc=0`, `stderr` vide) | **A1** (`"23244"` string), **A2** (`new Number(23244)`), **A4** (clé manquante), **A5** (`-23244`/`NaN`) détectés en `COUNTERS` (**A3** `[Symbol("corrupted")]: 1` ignoré par `Object.entries`, note non bloquante) ; **E1** (`b.fill(0n)`) échoue à `ASSERT line 37` via `!first` ; **E2** (`u**P%p2 → u**P%P`) révèle une 4e édition survivante dans `phases` (compatible avec la non-exhaustivité déclarée) | **Aucune erreur factuelle** (comptes `18 = 13 + 2 + 3`, `369 370 / 467 796`, `27 648`, toutes les bornes `at most 154 / 125 / 50 / 32` vraies, mention du relecteur exacte) | **CONFORME EN L'ÉTAT** (*fine as it is*) |

---

## Partie I — Contribution #67 (`f182ec3f..c3a8a8f4`, tête `c3a8a8f4`)

### 1. Vérification point par point des défauts antérieurs (`67-D1`..`67-D4` et `assemble.sh`)

Chaque constat antérieur a été vérifié par commande directe sur `CHECKOUT67` à `c3a8a8f4` (voir aussi `verify_corr_pr67.py` et `pr67_corr_verify.log`) :

1. **`67-D1` (décompte erroné des axiomes dans `README.md`, qui affirmait *« two declarations of ComplementaryQuarter depend on no axiom »* au lieu d'une seule)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     taskset -c 5 nice -n 19 python3 -I -c '
     import pathlib, re
     from collections import Counter
     lines = [l for l in pathlib.Path("CHECKOUT67/research/independent/cp408-409-lean-audit/compile_output.txt").read_text().splitlines() if l.startswith("\x27") and not l.startswith("\x27CP409Witness.")]
     c = Counter("none" if "does not depend" in l else re.search(r"\[(.*)\]", l).group(1) for l in lines)
     print(len(lines), dict(c))
     '
     ```
   - *Résultat confirmé à la compilation Lean réelle :* `38` déclarations publiques réparties en `30` sur `[propext, Classical.choice, Quot.sound]`, `3` sur `[propext, Quot.sound]`, `4` sur `[propext]` et **1 seule** (`CP408Quarter.upper_singleton_seal`) sans axiome (`README.md` l. 6).

2. **`67-D2` (`assemble.sh` conservait les 10 `#print axioms` des deux fichiers CP-409 amont, produisant 14 lignes au lieu des lignes des seuls témoins annoncées par `README.md` et `compile_output.txt`)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     (cd CHECKOUT67 && taskset -c 5 nice -n 19 bash research/independent/cp408-409-lean-audit/assemble.sh) > OUT/pr67_work/W409_from_root.lean
     grep -c '^#print axioms' OUT/pr67_work/W409_from_root.lean
     ```
   - *Résultat :* `assemble.sh` filtre désormais `grep -Ev '^(import|#print axioms)'` sur les deux fichiers CP-409 amont ; `W409.lean` contient exactement `10` directives `#print axioms` (celles de `Witnesses409.lean`), et `lean -DautoImplicit=false W409.lean` imprime exactement les `10` lignes archivées au bas de `compile_output.txt` (l. 60–69).

3. **`67-D3` (`README.md` présentait `compile_output.txt` comme des « *Raw lines* » obtenues en ajoutant `#print axioms` partout, sans dire que 37/38 figuraient déjà en amont ni que les lignes étaient triées ; absence des SHA des 6 blobs)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     git -C CHECKOUT67 rev-parse \
       5804a027:computations/formal/cp408/ComplementaryQuarter.lean \
       5804a027:computations/formal/cp408/DisjointSwapHalfSum.lean \
       5804a027:computations/formal/cp408/RootedRecord.lean \
       5804a027:computations/formal/cp408/SealedOperandGluing.lean \
       5804a027:computations/formal/cp409/CubicCoveringArithmetic.lean \
       5804a027:computations/formal/cp409/EndpointHeightBudget.lean
     ```
   - *Résultat :* `README.md` l. 3 cite désormais `5804a027` et les 6 préfixes de blobs dans l'ordre exact (`8c0222b0`, `96b1c3b4`, `7b2af5b2`, `01854427`, `f0b6b66a`, `de570062`, tous inchangés jusqu'à `origin/main` `d743baab`). La l. 6 précise explicitement que 37 des 38 théorèmes publics ont déjà `#print axioms` en amont, que seul `CP408.mem_available` a été ajouté dans la copie compilée de `SealedOperandGluing.lean`, et que `compile_output.txt` contient une ligne par déclaration triée au sein de chaque fichier.

4. **`67-D4` (`cube_root_lower_rational` omis de `Witnesses409.lean` — survie du mutant M3 —, 3 témoins `example` anonymes sans `#print axioms`, et témoins de budget uniquement dégénérés `h = 0, p = 1, q = 9`)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     grep -E '^(theorem|example|#print axioms)' CHECKOUT67/research/independent/cp408-409-lean-audit/Witnesses409.lean
     ```
   - *Résultat :* `Witnesses409.lean` contient désormais `0` `example`, `10` théorèmes nommés tous vérifiés par `#print axioms` : ajout de `cube_root_lower_instance` (qui tue M3), nommage de `sum_cubed_instance`, `endpoint_budget_instance` et `two_prime_budget_instance`, et ajout de deux témoins non dégénérés avec `p, q` premiers et `h > 0` (`endpoint_budget_primes_instance` avec `t = 1, p = 2, q = 11, R < h`, et `endpoint_budget_t2_instance` avec `t = 2, p = 2, q = 83, h > 0`). De plus, le commentaire erroné en tête de `Witnesses409.lean` (qui parlait d'une simple concaténation) a été rectifié en `c3a8a8f4` pour expliquer la remontée des `import` par `assemble.sh`.

5. **Bogue de chemin et d'arrêt sur erreur de `assemble.sh` (lorsqu'exécuté depuis son propre répertoire : `H=$(dirname "$0")` valait `.`, puis `cd "$(git ... --show-toplevel)"` changeait de répertoire avant `cat "$H/Witnesses409.lean"`, provoquant une erreur `No such file or directory` sans `set -euo pipefail`)** — **RÉELLEMENT CORRIGÉ.**
   - *Commandes de vérification :*
     ```sh
     OUT=OUT/pr67_work
     (cd CHECKOUT67 && taskset -c 5 nice -n 19 bash research/independent/cp408-409-lean-audit/assemble.sh) > "$OUT/W409_from_root.lean"
     (cd CHECKOUT67/research/independent/cp408-409-lean-audit && taskset -c 5 nice -n 19 bash assemble.sh) > "$OUT/W409_from_own_dir.lean"
     cmp -s "$OUT/W409_from_root.lean" "$OUT/W409_from_own_dir.lean" && echo "IDENTICAL"
     ```
   - *Résultat :* `assemble.sh` commence désormais par `set -euo pipefail` et résout un chemin absolu `H="$(cd "$(dirname "$0")" && pwd)"` avant le `cd` à la racine Git. Les sorties produites depuis la racine du dépôt, depuis `research/independent/cp408-409-lean-audit/` (`bash assemble.sh`) et depuis `OUT` sont identiques octet pour octet (`16 302` octets, SHA-256 `bc733c8d98ce2b03be798299e93cfb35b233db86c713c581fc07052a5e2d2c08`). Copié hors dépôt sans les fichiers cibles (`pr67_work/broken_assemble_test`), `bash assemble.sh` s'arrête immédiatement avec `rc = 1`.

---

### 2. Rejeu complet Lean `v4.34.0-rc2` + Mathlib `85e3a25e` et mutants (`M3` + nouveaux mutants `N1`, `N2`, `N3`)

Exécuté par `verify_corr_pr67.py` (`taskset -c 5 nice -n 19 python3 -I`, journal complet dans `pr67_corr_verify.log`, résumé JSON dans `pr67_corr_summary.json`) avec `~/.elan/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean` (`commit 6a10ac8c22be`) et le même build Mathlib `85e3a25e` que lors de la première revue :

- **Rejeu des 6 fichiers amont (`lean -DautoImplicit=false`) :**
  - `ComplementaryQuarter.lean` : `rc = 0` (`7,21 s`), 0 warning, `10/10` lignes triées identiques à `compile_output.txt`.
  - `DisjointSwapHalfSum.lean` : `rc = 0` (`8,95 s`), 0 warning, `1/1` ligne identique.
  - `RootedRecord.lean` : `rc = 0` (`5,87 s`), 0 warning, `7/7` lignes triées identiques.
  - `SealedOperandGluing.lean` : `rc = 0` inchangé (`9` lignes) et `rc = 0` (`7,91 s`) avec `#print axioms CP408.mem_available` ajouté sur copie temporaire dans `OUT`, `10/10` lignes triées identiques.
  - `CubicCoveringArithmetic.lean` : `rc = 0` (`15,93 s`), 0 warning, `7/7` lignes triées identiques.
  - `EndpointHeightBudget.lean` : `rc = 0` (`25,07 s`), 0 warning, `3/3` lignes triées identiques.
- **Rejeu de `W409.lean` assemblé :**
  - `rc = 0` (`53,20 s` sous `nice -n 19` sur 1 cœur), `stderr` vide, 0 warning, et les **10 lignes brutes** de `stdout` coïncident dans l'ordre exact, caractère pour caractère, avec la section `W409` de `compile_output.txt`.
- **Scan lexical des mots-clés interdits** (`sorry`, `admit`, `native_decide`, `axiom`, `#eval`, `run_cmd`, `IO.`, `unsafe`, `extern`, `implemented_by`, hors directives `#print axioms`) : `0` occurrence sur les 6 fichiers amont et `Witnesses409.lean`.

#### Rejeu de `M3` et nouveaux mutants du vérificateur

| Identifiant | Cible et mutation effectuée (dans `OUT/pr67_work/`) | Compilation du fichier CP-409 muté seul | Compilation de l'unité assemblée `W409` mutée | Enseignement |
|---|---|---|---|---|
| **M3** *(rejeu)* | Ajout de `(hvac : b < 1)` contradictoire à `CP409Covering.cube_root_lower_rational` (`Mutant_M3_W409.lean`) | `rc = 0` *(preuve vacuement valide)* | **`rc = 1` (REJETÉ)** : `Application type mismatch` dans `cube_root_lower_instance` (`s < 1 → 1259/1000 ≤ s`) | Confirme l'affirmation de `README.md` l. 26 : l'angle mort `M3` est effectivement fermé. |
| **N1** *(nouveau)* | Resserrement de la constante `480 → 478` dans la conclusion de `CP409Covering.sum_cubed_lt_480` (alors qu'au point témoin `(1, 1.259, 5)`, `(1+1.259+5)^3 = 382,499 < 478`) (`Mutant_N1_SumCubed478_W409.lean`) | `rc = 1` | **`rc = 1` (REJETÉ)** : `unsolved goals` à `norm_num [r]` car `(1 + 1.259 + 7/1.259)^3 ≈ 478,0228 > 478` | Teste la finesse de la preuve noyau : la borne `480` est tendue à moins de `1,98` près au supremum analytique du lemme. |
| **N2** *(nouveau)* | Injection d'une contradiction `∧ p < 0` dans `hwidth` du lemme **non appelé directement** `CP409.logarithmic_width` (propagée à `hwidth` de `endpoint_height_budget` à arité constante) (`Mutant_N2_IndirectLogWidthVacuous_*.lean`) | `rc = 0` *(fichier `EndpointHeightBudget` muté vacuement valide seul !)* | **`rc = 1` (REJETÉ)** : `unsolved goals ⊢ False` sur les 3 témoins `endpoint_budget_*` | Confirme par le calcul que la non-vacuité de `endpoint_height_budget` protège bien indirectement `logarithmic_width` (invoqué inconditionnellement dans sa preuve). |
| **N3** *(nouveau, sonde de portée)* | Verrouillage de `hwidth` dans `endpoint_height_budget` à `K = 1 ∧ c = 1 ∧ W = 1 ∧ t ≤ 2 ∧ c^t ≤ W^t * p` (`Mutant_N3_RegimeLock_K1_t_le_2_W409.lean`) | `rc = 0` | **`rc = 0` (SURVIT)** : `norm_num` prouve `K=c=W=1` et `t ≤ 2` sur les 3 témoins | Ne réfute aucune affirmation du `README.md` : illustre par le calcul la frontière de portée explicitement déclarée dans `Limits` (l. 24 : `t = 1 or 2`, `K = c = W = 1`, et non le régime `t` grand / `K = 3367 N(J₀)/c`). |

---

### 3. Vérification phrase par phrase et nombre par nombre de `README.md` (#67)

Toutes les lignes (`1` à `26`) de `research/independent/cp408-409-lean-audit/README.md` ont été confrontées aux fichiers et sorties :
- **L. 1–3 :** Licence CC BY 4.0, statut `reproducibility support`, base `5804a027`, liste ordonnée des 6 blobs (`8c0222b0`, `96b1c3b4`, `7b2af5b2`, `01854427`, `f0b6b66a`, `de570062`), absence de toute édition amont — **exact**.
- **L. 6 :** `6` fichiers, `37` sur `38` théorèmes publics déjà munis de `#print axioms` en amont, ajout du seul manquant `CP408.mem_available` sur copie compilée, `rc 0, no warning, no error`, répartition exacte `30 + 3 + 4 + 1 = 38` (`CP408Quarter.upper_singleton_seal` sans axiome), scan des 10 mots-clés vide hors `#print axioms`, tri par fichier dans `compile_output.txt` — **exact**.
- **L. 7–17 :** `8` théorèmes CP-409 sur `10` appliqués directement (`cube_root_lower_rational`, `sum_cubed_lt_480`, `all_signs_cancel`, `coordinate_large`, `cube_half_cancel` + `strict_cancel_product`, `endpoint_height_budget`, `two_prime_log_budget`) et `2` non appliqués directement (`same_sign_gap` utilisé dans `all_signs_cancel`, `logarithmic_width` utilisé dans `endpoint_height_budget`) ; toutes les valeurs numériques des 9 puces correspondent exactement à `Witnesses409.lean` ; les `10` témoins sont bien des `theorem` nommés ne dépendant que des axiomes standard — **exact**.
- **L. 19–21 :** Chaîne `v4.34.0-rc2` + Mathlib `85e3a25e`, commande `assemble.sh` exécutable depuis la racine ou depuis son propre dossier, suppression uniquement de `import` et `#print axioms` dans les deux fichiers amont, `rc 0` et `10` lignes d'axiomes témoins — **exact**.
- **L. 23–26 (`Limits` et mention du relecteur) :** Description fidèle des petits paramètres (`t = 1 or 2`, `h = 0` et `p = 1, q = 9` non premiers dans les deux premiers témoins de budget), de l'absence de test de vacuité sur CP-408, et du rôle de la revue de seconde famille (Gemini, Google) ayant fourni les deux témoins premiers (`p=2, q=11` lors du premier passage ; `t=2, p=2, q=83` lors du second passage) et le mutant `M3` sur `cube_root_lower_rational` désormais rejeté — **exact**.

### 4. Verdict pour la contribution #67
**CONFORME EN L'ÉTAT (*fine as it is*).** Aucune modification supplémentaire n'est requise.

---

## Partie II — Contribution #78 (`a7d2a080..9dfb562e`, tête `9dfb562e`)

### 1. Vérification point par point des défauts antérieurs (`78-D1`..`78-D5` et remarque sur la ligne 37)

Chaque constat antérieur a été vérifié par commande directe sur `CHECKOUT78` à `9dfb562e` (voir aussi `verify_corr_pr78.py` et `pr78_corr_verify.log`) :

1. **`78-D1` (le parseur `re.findall(r"(\w+): (\d+)", r.stdout)` de `assertion_audit.py` détruisait la comparaison stricte et laissait survivre `23244.5`, `23244n` et des clés supplémentaires)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     (cd CHECKOUT78 && taskset -c 5 nice -n 19 env REPO=. python3 -I research/independent/cp-t01-assertion-audit/assertion_audit.py) | tail -n 6
     ```
   - *Résultat :* `assertion_audit.py` remplace `check(console.log);` dans la copie temporaire par `HOOK` (`Object.entries(o).map(([k,v])=>[k,typeof v,String(v)])`), n'accepte en `int` que `t == "number" and re.fullmatch(r"\d+", v)`, compare le dictionnaire à `output.json` via `strict_eq`, et exécute à chaque lancement 3 contrôles dédiés (`profiles+0.5`, `BigInt(profiles)`, `extra:1`) qui sont tous trois classés `COUNTERS` (`3 comparison controls, 0 unexpected outcome(s)`).

2. **`78-D2` (contradiction interne entre `README.md` / docstring `number_probe.py` affirmant que `k - phi + z*N/p` n'était pas instrumenté et le code de `number_probe.py` qui l'instrumentait)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     grep -n 'k.*phi' CHECKOUT78/research/independent/cp-t01-assertion-audit/README.md \
                      CHECKOUT78/research/independent/cp-t01-assertion-audit/number_probe.py
     ```
   - *Résultat :* `README.md` l. 43, le docstring de `number_probe.py` l. 9 et le code l. 37 (`seen(hist[seen(k-phi+seen(z*N/p))]-=seen(h))`) classent tous uniformément `k - phi + z*N/p` parmi les expressions instrumentées.

3. **`78-D3` (`rn * N` à la ligne 37 et les valeurs écrites dans `hist` via `++` et `-= h` n'étaient ni instrumentés ni mentionnés dans « *Not instrumented* »)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     grep -nE 'rn\*N|\+\+hist|-=seen\(h\)' CHECKOUT78/research/independent/cp-t01-assertion-audit/number_probe.py
     ```
   - *Résultat :* `number_probe.py` instrumente désormais `seen(rn*N)` (l. 32), `seen(++hist[...])` (l. 36) et `seen(hist[...]-=seen(h))` (l. 37), en accord exact avec `README.md` l. 42–44.

4. **`78-D4` (quotient flottant non entier `(s+t)/N` sur `369 370 / 467 796` évaluations passé sous silence, et phrase fausse « *Everything else is `BigInt`.* »)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     (cd CHECKOUT78 && taskset -c 5 nice -n 19 env REPO=. python3 -I research/independent/cp-t01-assertion-audit/number_probe.py)
     ```
   - *Résultat :* `number_probe.py` enveloppe `(s+t)/N` dans `quo(s+t, N)` qui compte `467796 evaluated, 369370 not integers` et vérifie `BigInt(Math.floor(q)) === BigInt(x)/BigInt(n)` sur les `467 796` cas ; vérifie séparément que les 5 compteurs sont des entiers sûrs (`largest counter: 467796`) ; et `README.md` l. 47–59 remplace « *Everything else is `BigInt`* » par l'inventaire précis des expressions `Number` non instrumentées et la liste nominative des valeurs `BigInt` (`U`, `ua`, `c`, `b`, `lam`, `P`, `p2`, `u`).

5. **`78-D5` (titre incohérent « *and two they cannot* », espace français `27 648`, absence du SHA de `output.json` et du lien relatif vers l'audit CP-T03)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     sed -n '1,10p;44,53p' CHECKOUT78/research/independent/cp-t01-assertion-audit/README.md
     ```
   - *Résultat :* titre corrigé (`# Support · CP-T01: which edits its assertions catch, three that survive, and Number exactness`), blob `output.json` `639a4f544b4660a799069fd5d1bf6bec2da33bec` ajouté, lien relatif `[the CP-T03 audit](../cp-t03-mutation-and-exactness-audit/README.md)` valide sur `d743baab`, séparateurs anglais `27,648`, `369,370`, `467,796`.

6. **Atteinte et remarque mathématique de la ligne 37 (`ok(!first && rn*N >= rd)`)** — **RÉELLEMENT CORRIGÉ.**
   - *Commande de vérification :*
     ```sh
     grep -n 'line-37' CHECKOUT78/research/independent/cp-t01-assertion-audit/assertion_audit.py \
                       CHECKOUT78/research/independent/cp-t01-assertion-audit/assertion_audit_output.txt
     ```
   - *Résultat :* une 18e édition (`rn*N>=rd` → `rn*N>rd`) déclenche `ASSERT line 37` (les 8 sites `ok()` sont désormais tous atteints). La preuve donnée dans `README.md` l. 37–39 est mathématiquement exacte : chaque mise à jour de `rn, rd` à la ligne 36 a lieu après `v !== Infinity` et `ok(v >= 1)`, donc `rn = v ≥ 1` (entier) et `rd = N - i` avec `0 ≤ i < N`, soit `1 ≤ rd ≤ N` et `rn * N ≥ N ≥ rd` dès que `first` est `false`. Notre sonde exhaustive confirme que l'égalité `rn * N === rd` est atteinte sur **`168` des `628`** passages à la ligne 37.

---

### 2. Rejeu octet pour octet, 3 nouvelles entrées adverses sur le comparateur et 2 nouvelles éditions de `check.js`

Exécuté par `verify_corr_pr78.py` (`taskset -c 5 nice -n 19 python3 -I`, Node `v22.22.1`, journal complet dans `pr78_corr_verify.log`, résumé JSON dans `pr78_corr_summary.json`) :

#### 2.1 Comparaison octet pour octet avec les sorties archivées
- `REPO=. python3 -I research/independent/cp-t01-assertion-audit/assertion_audit.py` : `rc = 0`, `stderr` vide (`0` octet), `stdout` de **`2 831` octets identique octet pour octet** au corps de `assertion_audit_output.txt` (hors ligne d'en-tête `$ REPO=. …` et pied `exit=0`).
- `REPO=. python3 -I research/independent/cp-t01-assertion-audit/number_probe.py` : `rc = 0`, `stderr` vide (`0` octet), `stdout` de **`278` octets identique octet pour octet** au corps de `number_probe_output.txt` (hors en-tête `$ REPO=. …` et pied `exit=0`).

#### 2.2 Trois nouvelles entrées adverses sur le comparateur de compteurs (distinctes des 3 `CONTROLS` existants)
Nous avons soumis directement la fonction `assertion_audit.run()` à cinq entrées adverses nouvelles (les trois principales `A1`–`A3` plus deux contrôles complémentaires `A4`–`A5`) :

| Entrée adverse | Mutation de l'objet journalisé `log(...)` | Sortie `node` brute (`console.log`) | Verdict `assertion_audit.run()` | Analyse |
|---|---|---|---|---|
| **A1** *(nouvelle)* | `profiles: String(profiles)` (`"23244"`) | `{ profiles: '23244', … }` | **`COUNTERS`** (`profiles 23244->string:23244`) | Bien que `"23244"` satisfasse `re.fullmatch(r"\d+", v)`, la garde `t == "number"` bloque toute coercition chaîne → entier. |
| **A2** *(nouvelle)* | `profiles: new Number(profiles)` (objet `Number` emballé) | `{ profiles: [Number: 23244], … }` | **`COUNTERS`** (`profiles 23244->object:23244`) | Test piégeux : `JSON.stringify` seul sérialiserait `new Number(23244)` en `23244` indiscernable de `output.json`, mais `typeof v === "object"` le détecte. |
| **A3** *(nouvelle)* | Ajout d'une propriété à clé `Symbol` `{ …, [Symbol("corrupted")]: 1 }` | `{ …, [Symbol(corrupted)]: 1 }` | **`SURVIVED`** | *Observation technique non bloquante :* `Object.entries(o)` n'énumère que les propriétés propres énumérables à clé chaîne (comme JSON), ignorant les clés `Symbol` (et les propriétés héritées du prototype), alors que `console.log` affiche `[Symbol(corrupted)]: 1`. Aucune mutation arithmétique de `check.js` ne peut créer de `Symbol`, et cela ne contredit pas `README.md` l. 13–15. |
| **A4** *(bonus)* | Omission de la clé `phases` (`log({profiles,carries,coefficients,fourier})`) | `{ profiles: 23244, …, fourier: 1465 }` | **`COUNTERS`** (`phases 68->None`) | Détectée proprement. |
| **A5** *(bonus)* | Compteur négatif et `NaN` (`profiles: -profiles, phases: NaN`) | `{ profiles: -23244, …, phases: NaN }` | **`COUNTERS`** (`phases 68->number:NaN, profiles 23244->number:-23244`) | Détectés proprement sans exception Python. |

#### 2.3 Deux nouvelles éditions simples de `computations/CP-T01/check.js` (absentes des 18 éditions de la PR)

| Édition nouvelle | Ancre unique dans `check.js` → Remplacement | Verdict `assertion_audit.run()` | Interprétation mathématique et algorithmique |
|---|---|---|---|
| **E1** *(test de la branche `!first` de la ligne 37)* | `b[0]-=ua;` (l. 34) → `b.fill(0n);` | **`ASSERT` `line 37`** | Tous les `b[i]` valent `0n`, `vp(0n, p) = Infinity`, la ligne 36 n'exécute jamais `first = false`, et la ligne 37 non modifiée échoue par `!first` — ce qui confirme expérimentalement la première moitié de la nouvelle remarque du `README.md` l. 38–39. |
| **E2** *(nouvel angle mort dans le bloc `phases`)* | `u**P%p2` (l. 53) → `u**P%P` *(et variante **E2b** : `if(u%P!==0n)` → `if(u%P===0n)`)* | **`SURVIVED`** *(compteurs et assertions inchangés)* | **Découverte d'une 4e famille de mutations survivantes dans `check.js` :** aux lignes 52–54, `check.js` construit l'ensemble `powers` sans jamais vérifier `powers.size === p - 1` ni incrémenter de compteur dans la boucle `u`, puis teste uniquement la non-appartenance `!powers.has(...)` sur `(1+p)^{2a} mod p²`. Or, pour tout `p ∈ {3,5,7,11,13,17,19}` impair et `1 ≤ a < p`, `p ∤ 2a`, donc `(1+p)^{2a} mod p² = 1 + (2a mod p)p ≥ 1 + p > p`, tandis que `u^p mod p ∈ {1, …, p-1}` (et `u^p mod p² = 0` si `p ∣ u`). Les deux ensembles sont disjoints : réduire `powers` modulo `p` au lieu de `p²` détruit le test mathématique de `phases` tout en survivant à `check.js`. Ceci est pleinement compatible avec `README.md` l. 71 (*« The 18 edits were chosen by reading the file and are not exhaustive »*). |

---

### 3. Vérification phrase par phrase, nombre par nombre et borne par borne (`at most N`) de `README.md` (#78)

Notre sonde exhaustive (`73` sites `Number` instrumentés dans `verify_corr_pr78.py`, tableau complet dans `pr78_corr_verify.log`) a confronté chaque phrase et chaque nombre de `research/independent/cp-t01-assertion-audit/README.md` (`l. 1` à `78`) :

- **L. 1–10 :** Titre (`three that survive`), licence CC BY 4.0, base `d743baab`, blobs `daa0b2b6739a2eb818c74caa5c6e46ddf6c3788a` (`check.js`) et `639a4f544b4660a799069fd5d1bf6bec2da33bec` (`output.json`), lien relatif `../cp-t03-mutation-and-exactness-audit/README.md` — **exact**.
- **L. 13–24 (`Result`) :** `18` éditions appliquées, `3` contrôles de comparaison tous classés `COUNTERS`, `13` échecs sur `ok()` couvrant les `8` sites `[15, 20, 26, 36, 37, 40, 49, 55]` (chacune des 13 échoue effectivement sur l'assertion `ok()` du bloc modifié, même si `assertion_audit.py` teste génériquement `expect == "caught"`), `2` éditions détectées uniquement par les compteurs (`modulus 25 dropped` et `all units u0 = 1`), `3` survivantes — **exact**.
- **L. 26–39 (explication des 3 survivantes et remarque sur la ligne 37) :** Preuve par récurrence ultramétrique sur `v_p(lam[s]) * rd >= rn * (s - N + 1)`, contrôle de diversité `[1, 2, 1, 1, 1]`, et déduction de `rn*N >= N >= rd` à partir de la ligne 36 (avec égalité atteinte `168 / 628` fois) — **exact**.
- **L. 41–52 (`Number arithmetic`, parties instrumentées et quotient `(s+t)/N`) :**
  - Toutes les expressions listées aux l. 41–44 sont effectivement enveloppées dans `seen(...)` dans `number_probe.py` ; leur plus grande valeur absolue est exactement **`27,648`** (`D*a*(k+l) = 24·24·48` en `N = 25`).
  - `(s+t)/N` est bien la **seule** opération `Number` finie non entière du fichier (`nonInt = 0` sur les `71` autres sites finis de notre sonde exhaustive !), non entière sur **`369,370`** de ses **`467,796`** évaluations, avec `Math.floor((s+t)/N) === Number(BigInt(s+t)/BigInt(N))` sur `467,796 / 467,796` cas ; `N/p` (et `z*N/p`) dans le bloc Fourier est bien un entier sûr (`1..4` et `0..6`).
  - Les `5` compteurs sont bien vérifiés comme entiers sûrs, maximum **`467,796`** (`carries`).
- **L. 54–59 (`Not instrumented, read in the code` — vérification de toutes les bornes `at most N`) :**
  - `s-N+i (at most 154)` : maximum mesuré = **`154`** (`min = 0, max = 154`, `1 277 624` évaluations) — **vrai et optimal**. *(Les variables de boucle `s` aux l. 39–40 et `lam.length` montent jusqu'à `156`, et l'indice `s` de `lam[s]` jusqu'à `155`, ce qui est compatible avec la formulation « loop variables and array indices, including `s-N+i` (at most 154) ».)*
  - `N *= p (at most 125)` : maximum mesuré = **`125`** (`min = 4, max = 125`, atteint pour `p = 5` après `N = 25`) — **vrai et optimal**.
  - `the unit list 1+p, 1+p*p, 2*p+1 (at most 50)` : maxima mesurés = `8`, **`50`** (et `p*p = 49`), `15` (et `2*p = 14`) — **vrai et optimal**.
  - `n+1-i in binom and N-i, N-gs (at most 32)` : maxima mesurés = **`32`** pour la valeur de `n+1-i` (`min = 2, max = 32` ; noter que la sous-expression intermédiaire gauche `(n+1)` atteint `33` pour `n = 32, i = 1`), **`32`** pour `N-i` (`min = 1, max = 32`), et **`24`** (`≤ 32`) pour `N-gs` (ainsi que `24` pour `N-g` l. 26) — **vrai**.
  - `vp` : compteur fini jusqu'à `22`, `Infinity` retourné `12 695` fois pour `0n` et protégé des multiplications par `v !== Infinity` et `v === Infinity ||` — **vrai**.
  - `U, ua, c, b, lam, P, p2, u` en `BigInt` — **vrai**.
- **L. 61–78 (`Reproduce`, `Limits` et mention du relecteur) :** Commandes, durées (~20 s et ~3 s), code de retour `0`, Node `v22.22.1`, et description du rôle de Gemini (`re-ran both scripts and reimplemented 17 of the edits; the comparison controls, the wider probe, the quotient check and the remark on line 37 answer what it found`) — **exact**.

### 4. Verdict pour la contribution #78
**CONFORME EN L'ÉTAT (*fine as it is*).** Aucune correction n'est requise avant soumission amont.

---

## Partie III — Ce que cette vérification n'a pas vérifié

1. **Validité mathématique des arguments amont CP-408, CP-409 et CP-T01 :** nous n'avons pas audité les preuves mathématiques écrites du dépôt amont ni l'adéquation entre les énoncés Lean / les quatre boucles de `computations/CP-T01/check.js` et les théorèmes du manuscrit.
2. **Non-vacuité des 28 théorèmes publics de CP-408 et régime asymptotique de CP-409 :** conformément aux limites déclarées dans le `README.md` de #67 (et illustrées par notre mutant `N3`), les témoins de CP-409 prouvent la satisfaisabilité conjointe des hypothèses à petits paramètres (`t ∈ {1, 2}`, `K = c = W = 1`), pas l'existence des réseaux/premiers dans le régime asymptotique de CP-409 ; CP-408 n'a pas fait l'objet de nouveaux témoins dans cette PR.
3. **Second vérificateur externe de bas niveau pour Lean :** les fichiers Lean ont été vérifiés par le noyau de `lean v4.34.0-rc2` (`-DautoImplicit=false`), sans export vers un second noyau indépendant (`leanchecker` ou `nanoda_lib`).
4. **Métadonnées GitHub en ligne :** aucun accès réseau n'ayant été effectué conformément aux consignes, les titres, descriptions et discussions web des PR sur GitHub n'ont pas été consultés.

---

## Artefacts déposés dans `OUT` (`OUT`)

- `REPORT.md` : le présent rapport en français.
- `pr67_diff_f182ec3f_c3a8a8f4.patch`, `pr78_diff_a7d2a080_9dfb562e.patch` : journaux et diffs Git exacts audités.
- `verify_corr_pr67.py`, `pr67_corr_verify.log`, `pr67_corr_summary.json` : script, journal brut et résumé JSON du rejeu Lean et des mutants (`M3`, `N1`, `N2`, `N3`) pour #67.
- `pr67_work/` : unités `W409_from_root.lean`, `W409_from_own_dir.lean`, copie `SealedOperandGluing_with_mem_available.lean`, test d'erreur `broken_assemble_test/` et fichiers Lean des mutants `M3`, `N1`, `N2`, `N3`.
- `verify_corr_pr78.py`, `pr78_corr_verify.log`, `pr78_corr_summary.json`, `pr78_assertion_audit_stdout.txt`, `pr78_number_probe_stdout.txt` : script, journaux bruts, sorties capturées octet pour octet et résumé JSON du rejeu, des entrées adverses (`A1`–`A5`), des nouvelles éditions (`E1`, `E2`, `E2b`) et de la sonde exhaustive `Number` pour #78.
- `SHA256SUMS` : empreintes SHA-256 de tous les fichiers produits dans `OUT`.
