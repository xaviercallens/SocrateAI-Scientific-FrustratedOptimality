# Rapport de vérification croisée inter-familles — PR amont #67 et #78

- **Date de vérification :** 24 décembre 2026
- **Famille du vérificateur :** Google Gemini (modèle distinct de la famille productrice Claude / Anthropic)
- **Rôle :** relecture contradictoire (« chercher à réfuter, comme le ferait le mainteneur du dépôt amont »)
- **Référence amont actuelle (`origin/main`) :** `d743baabc9bc9ad42b7d261fa29a8ff34f6f3d8e` (`d743baab`)
- **Contraintes respectées :** aucun commit, aucun push, aucune PR, aucun commentaire, aucun contact réseau ; aucun fichier suivi modifié (`git status --porcelain` vide dans `CHECKOUT67` et `CHECKOUT78`) ; exécution séquentielle sur les cœurs `4,5` (`taskset -c 4,5 nice -n 19`).

---

## Tableau récapitulatif des verdicts

| PR amont | Commit audité | Base du commit | Applicable sur `origin/main` (`d743baab`) ? | Blobs amont audités modifiés depuis ? | Rejeu des calculs / preuves | Défauts trouvés (code, sorties ou texte) | Verdict |
|---|---|---|---|---|---|---|---|
| **#67** (`research/independent/cp408-409-lean-audit/`) | `f182ec3f659df1eaeadabfd90b829ba7d96017fb` | `5804a027` (139 commits derrière `origin/main`) | **Oui**, fusion sans conflit (`git merge-tree` vide, aucune collision de chemin) | **Non** (0 octet modifié sur les 6 fichiers Lean et `computations/formal/README.md`) | **Confirmé** : `lean v4.34.0-rc2` + Mathlib `85e3a25e` (`-DautoImplicit=false`), 6/6 fichiers + `W409.lean` `rc=0`, axiomes standard uniquement | **4 défauts** : **(67-D1)** erreur factuelle `README.md` l. 7 (« *two declarations… depend on no axiom* » alors qu'il n'y en a qu'**une**, `upper_singleton_seal`) ; **(67-D2)** `README.md` l. 18 et `compile_output.txt` l. 58–63 annoncent/montrent **4** lignes `#print axioms` pour `W409.lean` alors que `assemble.sh` + `lean` en impriment **14** ; **(67-D3)** `README.md` l. 6–8 présente `compile_output.txt` comme « *Raw lines* » obtenues en ajoutant `#print axioms`, alors que 37/38 lignes existent déjà en amont (75 lignes brutes, triées/dédupliquées par `sort -u`) ; **(67-D4)** `cube_root_lower_rational` est omis de `Witnesses409.lean` (notre mutant vacu **M3** survit à `W409.lean` avec `rc=0`) et 3 témoins (`example`) n'ont pas de `#print axioms` | **À CORRIGER** |
| **#78** (`research/independent/cp-t01-assertion-audit/`) | `a7d2a08089e23ea501ac395d4c8c35775c01aa9f` | `d743baab` (`origin/main` exact, 0 commit d'écart) | **Oui**, fast-forward direct sur `origin/main` | **Non** (`check.js` blob `daa0b2b6…`, `output.json` blob `639a4f54…` inchangés) | **Confirmé** : `assertion_audit.py` et `number_probe.py` reproduisent les sorties archivées **octet pour octet** ; notre réimplémentation indépendante confirme `12 ASSERT + 2 COUNTERS + 3 SURVIVED` et la preuve p-adique des survivantes | **5 défauts** : **(78-D1)** `assertion_audit.py` l. 31 détruit la comparaison dite `type-strict` (`re.findall(r"(\w+): (\d+)", ...)` laisse **survivre** `23244.5`, `23244n` et des clés parasites `corrupted: true, neg: -99`) ; **(78-D2)** contradiction interne entre `README.md` l. 43 / docstring `number_probe.py` l. 6 (« *Not instrumented: … `k - phi + z*N/p`* ») et `number_probe.py` l. 18 qui l'instrumente effectivement ; **(78-D3)** `rn * N` (l. 37, produit de pente, max `32`) et les valeurs écrites dans `hist` (`++` et `-= h`, max `81`) ne sont ni instrumentés ni mentionnés dans « *Not instrumented* » ; **(78-D4)** la division flottante **non entière** `(s+t)/N` (non entière sur **369 370 / 467 796** évaluations, max `1,92`, bien que `Math.floor` soit exact) n'est pas signalée (`LL-45`), et la phrase « *Everything else is `BigInt`.* » est fausse (compteurs `Number` jusqu'à `467 796 > 27 648`, `5*(N-1)=155`, `N*=p` jusqu'à `125`, `N*N=81`, etc.) ; **(78-D5)** titre `README.md` l. 1 (« *and two they cannot* ») incohérent avec les **3** survivantes (et 2 éditions vues seulement par les compteurs), séparateur français `27 648` et lien relatif manquant vers l'audit CP-T03 | **À CORRIGER** |

---

## Partie I — Audit détaillé de la PR #67 (`f182ec3f`)

### 1. Base et applicabilité sur `origin/main`
- **Commit audité :** `f182ec3f659df1eaeadabfd90b829ba7d96017fb` (parent `5804a027b2204f94dc2e64e64062d386a521a084`).
- **Avance de `origin/main` :** 139 commits séparent `5804a027` de `d743baab` (`git rev-list --count 5804a027..origin/main` = `139`).
- **Applicabilité :** `git merge-tree 5804a027 origin/main f182ec3f` ne produit aucun conflit. Le dossier `research/independent/cp408-409-lean-audit/` n'existe pas sur `origin/main`.
- **Comparaison des blobs audités entre `5804a027` et `origin/main` (`d743baab`) :** **aucun fichier audité n'a changé** (ni aucun fichier `*408*` ou `*409*` du dépôt) :
  - `computations/formal/cp408/ComplementaryQuarter.lean` : `8c0222b0d7d3a2f48768414b8cf4141b47364e76`
  - `computations/formal/cp408/DisjointSwapHalfSum.lean` : `96b1c3b471d8b7c0736de8cc52c816f589e6fccf`
  - `computations/formal/cp408/RootedRecord.lean` : `7b2af5b253391c40113d465cfcc55821a35704c8`
  - `computations/formal/cp408/SealedOperandGluing.lean` : `018544275ee4a39ca2538cae4c990aefc6fa4f3c`
  - `computations/formal/cp409/CubicCoveringArithmetic.lean` : `f0b6b66aeed596d070f38ef35191046d8e256fcb`
  - `computations/formal/cp409/EndpointHeightBudget.lean` : `de570062a9c85b25140361957cc4149a7ce990e0`
  - `computations/formal/README.md` : `d2b3ab57a4cbdb2bb220493c753ebae0f77d8f36`
- Rien n'est donc périmé. En revanche, contrairement aux intégrations précédentes dans `research/independent/` (`wc4-independent-verification`, `cp-t03-mutation-and-exactness-audit`) et à la PR #78, le `README.md` de la PR #67 ne mentionne pas les SHA des blobs des six fichiers Lean audités (seulement `5804a02` sur 7 caractères).

### 2. Rejeu noyau Lean, `#print axioms`, témoins de non-vacuité et mutants du vérificateur

#### 2.1 Recompilation avec la chaîne d'outils exacte
La chaîne d'outils exacte déclarée par la PR est présente localement :
- Compilateur : `~/.elan/toolchains/leanprover--lean4---v4.34.0-rc2/bin/lean` (`Lean version 4.34.0-rc2, commit 6a10ac8c22beadecabdbb0919c2b50214762f91d`).
- Mathlib : révision `85e3a25e006c35636f0e53b0e9296caca2685bc0` (`8 918` `.olean` précompilés, passés via `LEAN_PATH` sans appel réseau).

Nous avons compilé chaque fichier avec `lean -DautoImplicit=false` selon deux modalités (`verify_pr67.py`, journaux dans `pr67_verify.log` et `pr67_verification_summary.json`) :

| Fichier amont | Théorèmes publics (`privés`) | `#print axioms` déjà présents en amont | Compilation fichier inchangé (`rc`, lignes stdout) | Compilation avec `#print axioms` ajoutés (`rc`, lignes brutes → `sort -u`) | Concordance `sort -u` avec `compile_output.txt` |
|---|---:|---:|---|---|---|
| `cp408/ComplementaryQuarter.lean` | 10 (`0`) | 10 | `rc=0`, 10 lignes (`5,3 s`) | `rc=0`, 20 → **10** lignes (`5,2 s`) | **10/10 identiques** |
| `cp408/DisjointSwapHalfSum.lean` | 1 (`0`) | 1 | `rc=0`, 1 ligne (`8,6 s`) | `rc=0`, 2 → **1** ligne (`8,7 s`) | **1/1 identique** |
| `cp408/RootedRecord.lean` | 7 (`0`) | 7 | `rc=0`, 7 lignes (`4,8 s`) | `rc=0`, 14 → **7** lignes (`4,9 s`) | **7/7 identiques** |
| `cp408/SealedOperandGluing.lean` | 10 (`4`) | **9** (`mem_available` omis en amont) | `rc=0`, 9 lignes (`7,0 s`) | `rc=0`, 19 publiques + 4 privées → **10** publiques (`5,9 s`) | **10/10 identiques** |
| `cp409/CubicCoveringArithmetic.lean` | 7 (`0`) | 7 | `rc=0`, 7 lignes (`11,1 s`) | `rc=0`, 14 → **7** lignes (`10,1 s`) | **7/7 identiques** |
| `cp409/EndpointHeightBudget.lean` | 3 (`0`) | 3 | `rc=0`, 3 lignes (`18,2 s`) | `rc=0`, 6 → **3** lignes (`19,0 s`) | **3/3 identiques** |
| **Total** | **38 (`4`)** | **37** | `rc=0`, **37** lignes, 0 warning | `rc=0`, **75** brutes → **38** dédupliquées, 0 warning | **38/38 identiques** |

- **Axiomes :** les 38 théorèmes publics (ainsi que les 4 théorèmes `private` de `SealedOperandGluing.lean` : `failingSeals`, `hostile_left`, `hostile_right`, `hostile_sum`) ne dépendent que d'un sous-ensemble de `{propext, Classical.choice, Quot.sound}`.
- **Scan lexical :** aucune occurrence en mot entier de `sorry`, `admit`, `native_decide`, `axiom`, `#eval`, `run_cmd`, `IO.`, `unsafe`, `extern` ou `implemented_by` dans les 6 fichiers ni dans `Witnesses409.lean` (la sous-chaîne `axiom` apparaît uniquement dans les directives `#print axioms`).
- **Rejeu de `assemble.sh` + `W409.lean` :**
  `bash research/independent/cp408-409-lean-audit/assemble.sh > W409.lean` suivi de `lean -DautoImplicit=false W409.lean` termine en `26,2 s` avec `rc=0`, `0` warning et `0` erreur. **Toutefois**, `stdout` contient **14 lignes** `#print axioms` (les 7 de `CubicCoveringArithmetic.lean` + les 3 de `EndpointHeightBudget.lean`, que `grep -v '^import'` conserve dans `W409.lean`, suivies des 4 lignes `CP409Witness.*`), et non **4 lignes** comme l'affirme le `README.md` l. 18 et comme l'archive `compile_output.txt` l. 58–63.

#### 2.2 Examen des témoins de non-vacuité (`Witnesses409.lean`) et témoins étendus du vérificateur (`VerifierWitnesses.lean`)
- Dans la logique de Lean 4, appliquer dans un contexte fermé (sous les seuls axiomes standard) un théorème polymorphe `(x₁ : T₁) → (h₁ : P₁ x₁) → … → Q x₁` à des valeurs explicites oblige le noyau à vérifier des termes de preuve pour toutes les hypothèses `P₁(v₁), …, Pₖ(vₖ)` simultanément : cela établit effectivement leur satisfaisabilité conjointe.
- **Limites et trous de couverture relevés dans `Witnesses409.lean` :**
  1. **Un théorème public de CP-409 est totalement absent, même indirectement :** sur les 10 théorèmes de CP-409 (`7` dans `CubicCoveringArithmetic.lean`, `3` dans `EndpointHeightBudget.lean`), `Witnesses409.lean` en appelle directement `7` (`cube_half_cancel`, `strict_cancel_product`, `sum_cubed_lt_480`, `coordinate_large`, `all_signs_cancel`, `endpoint_height_budget`, `two_prime_log_budget`). Deux autres (`same_sign_gap` et `logarithmic_width`) sont appelés à l'intérieur des preuves de `all_signs_cancel` et `endpoint_height_budget`. En revanche, **`CP409Covering.cube_root_lower_rational` n'est appelé nulle part** (`sum_cubed_lt_480` prend `(1259/1000 : ℝ) ≤ b` directement en hypothèse).
  2. **Trois témoins sont des `example` anonymes sans `#print axioms` :** `sum_cubed_lt_480`, `endpoint_height_budget` et `two_prime_log_budget` sont instanciés via `example : …`, de sorte que `#print axioms` en fin de fichier ne couvre que 4 témoins sur les 7 listés dans le `README.md`.
  3. **Régime dégénéré `h = 0, p = 1, q = 9` pour les deux théorèmes de budget :** comme le reconnaît la section `Limits`, `Witnesses409.lean` prend `t = 1, p = 1, q = 9, h = 0, R = log 9`, ce qui réduit la conclusion `((t : ℝ) / (t + 1)) * h < R` à `0 < log 9` (où le facteur critique `t / (t + 1)` ne joue aucun rôle, et où `p = 1, q = 9` ne sont pas premiers).
- **Témoins supplémentaires compilés par le vérificateur (`pr67_work/VerifierWitnesses.lean`, `rc=0`, axiomes standard uniquement, journal `pr67_verifier_witnesses.log`) :**
  - Nommage et vérification `#print axioms` des 3 `example` anonymes de `Witnesses409.lean` (`w409_example_sum_cubed`, `w409_example_endpoint_budget`, `w409_example_two_prime_budget`).
  - Témoins explicites pour les 3 théorèmes non appelés directement (`witness_cube_root_lower_rational`, `witness_same_sign_gap`, `witness_logarithmic_width`), plus chaînage réel `cube_root_lower_rational` → `sum_cubed_lt_480` en `b = 2^(1/3)` (`witness_sum_cubed_chained`).
  - Témoin non dégénéré avec de **vrais nombres premiers** `p = 2, q = 11` (`80 < 121`), `t = 1, K = c = W = 1, v = 15 (< 44)`, `h = (log 4500)/3` et `R = (2/3)(log 2 + log 11) = (log 484)/3` (`witness_endpoint_budget_primes_h_gt_R`), qui prouve dans Lean **à la fois `R < h` (car `484 < 4500`) et `(1 / (1 + 1)) * h < R`** : ce témoin sollicite réellement le facteur `t / (t + 1)`.
  - Témoin de non-vacuité sur `P = ℤ × ℤ` pour CP-408 `DisjointSwapHalfSum.halfSum_obstruction` (`witness_cp408_halfSum_ambient_satisfiable`) : avec le cisaillement `q(u, v) = (u + 2v, v)`, `a = id`, `word₁(u, v) = v`, `word₂ = 0`, `x = (0, 1)`, `z = (0, 0)`, `h = (1, 0)` et `w = (-1, -1)`, les **8 hypothèses précédant `half`** sont satisfaites simultanément *et* `a z - z - (q x + x) = (-2, -2) = w + w` est pair (seule l'invariance `q w = w` fait défaut).

#### 2.3 Quatre mutants du vérificateur (tous compilés avec `lean -DautoImplicit=false`)
1. **Mutant M1 (`pr67_work/Mutant1_BudgetNoFactor.lean`) — renforcement mathématiquement faux dans CP-409 :** remplacement de la conclusion `((t:ℝ)/((t:ℝ)+1))*h < R` par `h < R` dans `EndpointHeightBudget.lean` (faux d'après notre témoin `R < h`, mais satisfait par le témoin `h = 0` de `Witnesses409.lean`). **Résultat : rejeté par le noyau Lean (`rc = 1`, `linarith failed`).**
2. **Mutant M2 (`pr67_work/Mutant2_VacuousAllSigns_*.lean`) — test positif de détection de vacuité par `Witnesses409.lean` :** remplacement de `(un : 1 ≤ |u 0| * |u 1| * |u 2|)` par `(un : 8 ≤ |u 0| * |u 1| * |u 2|)` dans `all_signs_cancel` (hypothèse incompatible avec `|u i| < 2^(1/3)`). **Résultat : le fichier `CubicCoveringArithmetic` muté compile seul avec `rc = 0` et axiomes standard (preuve vacuement valide !), et `W409.lean` (`Witnesses409.lean`) le rejette avec `rc = 1`.**
3. **Mutant M3 (`pr67_work/Mutant3_UncoveredCubeRootLower_WithWitnesses409.lean`) — angle mort de `Witnesses409.lean` :** ajout d'une hypothèse contradictoire `(hvac : b < 1)` à `CP409Covering.cube_root_lower_rational` (incompatible avec `1,259 < 2^(1/3) ≤ b`). **Résultat : `W409.lean` (`assemble.sh` + `Witnesses409.lean`) compile avec `rc = 0` et axiomes standard (le mutant SURVIT !)**, car `cube_root_lower_rational` a été oublié dans `Witnesses409.lean`. (Notre `VerifierWitnesses.lean` le rejette.)
4. **Mutant M4 (`pr67_work/Mutant4_HalfSumDropInvariant.lean`) — suppression d'une hypothèse nécessaire dans CP-408 :** remplacement de `(invariant : q h = h)` par `(invariant : True)` dans `CP408DisjointSwap.halfSum_obstruction`. **Résultat : rejeté par le noyau Lean (`rc = 1`)**, en accord exact avec notre contre-modèle sur `ℤ × ℤ`.

### 3. Confrontation phrase par phrase (`README.md` de la PR #67 contre sorties réelles)
- **L. 3 (`Base: upstream main at 5804a02. Nothing upstream is edited.`) :** Vrai. (Préférer le SHA court à 8 caractères `5804a027` ou complet, et indiquer les blobs des 6 fichiers.)
- **L. 6 (`Each was compiled standalone, with a #print axioms line appended for every public theorem/lemma (38 declarations).`) :** Le compte `38` théorèmes publics (`0` `lemma`, `4` `private theorem` dans `SealedOperandGluing.lean`) est exact, mais **omet de dire que 37 de ces 38 `#print axioms` figurent déjà au bas des fichiers amont** (seul `CP408.mem_available` manquait).
- **L. 6–7 (`Result: every file gives rc 0, no warning, no error.`) :** Exact.
- **L. 7 (`Every declaration depends only on propext, Classical.choice and Quot.sound; two declarations of ComplementaryQuarter depend on no axiom.`) :** **FAUX sur la seconde moitié.** Dans `compile_output.txt` (l. 4–13) comme au rejeu réel, **une seule** déclaration de `ComplementaryQuarter` (et des 6 fichiers) ne dépend d'aucun axiome :
  - `'CP408Quarter.upper_singleton_seal' does not depend on any axioms` (1 seule !).
  - Quatre autres déclarations de `ComplementaryQuarter` dépendent uniquement de `[propext]` (`both_kept`, `hidden_word_at_15_not_16`, `tag_sum`, `word_times_hidden_first_at_24`), deux de `[propext, Quot.sound]` (`fixed_word_raw_changes`, `hidden_word_total_cancellation`) et trois des trois axiomes (`b_kept`, `e_kept`, `none_kept`).
- **L. 7–8 (`A scan for sorry, admit, native_decide, axiom, #eval, run_cmd, IO., unsafe, extern and implemented_by finds none. Raw lines: compile_output.txt.`) :**
  - Le scan par mot entier est exact (`0` hit ; préciser « declaration/keyword scan » car le mot pluriel `axioms` figure dans `#print axioms`).
  - **« `Raw lines: compile_output.txt` » est inexact** : l'ajout des 38 `#print axioms` aux fichiers inchangés produit **75 lignes** dans l'ordre des déclarations ; `compile_output.txt` archive les **38 lignes triées alphabétiquement et dédupliquées (`sort -u`)**, plus une section `W409` tronquée de 14 à 4 lignes.
- **L. 9–15 (liste des témoins de `Witnesses409.lean` et « `The four named witnesses also depend on standard axioms only.` ») :** Les valeurs décrites dans chacune des 6 puces correspondent fidèlement à `Witnesses409.lean`, mais « *applies the main CP-409 theorems* » passe sous silence l'omission de `cube_root_lower_rational` (Mutant M3) et le fait que 3 des 7 applications sont des `example` non couverts par `#print axioms`.
- **L. 18 (`bash research/independent/cp408-409-lean-audit/assemble.sh > W409.lean, then lean -DautoImplicit=false W409.lean (about 35 s on one core) gives rc 0 and the four witness axiom lines.`) :** **INEXACT.** La commande imprime **14** lignes `#print axioms` (les 10 des fichiers CP-409 + les 4 de `Witnesses409.lean`), pas seulement les 4 lignes des témoins. Pour n'obtenir que les 4 lignes des témoins, `assemble.sh` doit filtrer `^#print axioms` dans les deux fichiers amont (`grep -Ev '^(import|#print axioms)'`), ou `compile_output.txt` et le `README.md` doivent enregistrer les 14 lignes.
- **L. 20–23 (`Limits`) :** Honnête, mesuré et exact.

### 4. Ton et règles amont (`AGENTS.md`, `WORKFLOW.md`)
- **Confinement :** `4` fichiers ajoutés uniquement sous `research/independent/cp408-409-lean-audit/`, aucun fichier existant modifié.
- **Vocabulaire et statut :** conforme à `manuscript/STATUS.md` et `WORKFLOW.md` (« *reproducibility support, not new mathematics, not an independent mathematical review* », licence `CC BY 4.0`, assistance IA déclarée).
- **Confidentialité / travaux tiers :** auteur `Xavier Callens <xaviercallens@users.noreply.github.com>`, zéro donnée personnelle, zéro chemin local, zéro référence à d'autres dépôts ou projets.

### 5. Verdict PR #67 : **À CORRIGER** (liste précise et textes de remplacement proposés)

1. **`assemble.sh` (l. 7)** — filtrer les `#print axioms` existants des deux fichiers CP-409 lors de l'assemblage de `W409.lean` pour que `lean -DautoImplicit=false W409.lean` produise réellement uniquement les lignes `#print axioms` de `Witnesses409.lean` (ce qui rend `compile_output.txt` et le `README.md` exacts) :
   ```sh
   grep -Ev '^(import|#print axioms)' $F/CubicCoveringArithmetic.lean
   grep -Ev '^(import|#print axioms)' $F/EndpointHeightBudget.lean
   ```
2. **`Witnesses409.lean`** — ajouter un témoin nommé pour `cube_root_lower_rational` (fermant l'angle mort du Mutant M3), transformer les 3 `example` anonymes en théorèmes nommés, et ajouter leurs `#print axioms` (8 témoins nommés au total, tous vérifiés par `#print axioms`) :
   ```lean
   theorem cube_root_lower_instance : ∃ s : ℝ, 0 < s ∧ s ^ 3 = 2 ∧ (1259 / 1000 : ℝ) ≤ s := by
     obtain ⟨s, hs, h⟩ := cube_root_two
     exact ⟨s, hs, h, cube_root_lower_rational s s hs h le_rfl⟩

   theorem sum_cubed_instance : (1 + 1259/1000 + 5 : ℝ) ^ 3 < 480 :=
     sum_cubed_lt_480 1 (1259/1000) 5 le_rfl (by norm_num) (by norm_num) (by norm_num) le_rfl
   ```
   *(et nommer de même `endpoint_budget_instance` et `two_prime_budget_instance`, puis lister les 8 `#print axioms` en fin de fichier et mettre à jour les 8 lignes correspondantes au bas de `compile_output.txt`).*
3. **`README.md` (remplacement des lignes 3, 6–8, 14 et 18)** :
   - **L. 3 :**
     > Contributed under CC BY 4.0. Status: **reproducibility support**, not new mathematics, not an independent mathematical review of the written CP-408/CP-409 arguments. Base: upstream `main` at `5804a027` (all six audited Lean blobs unchanged through `d743baab`: `8c0222b0`, `96b1c3b4`, `7b2af5b2`, `01854427`, `f0b6b66a`, `de570062`). Nothing upstream is edited.
   - **L. 6–8 :**
     > 1. **Kernel replay of all six files**, unchanged: `cp408/ComplementaryQuarter.lean`, `DisjointSwapHalfSum.lean`, `RootedRecord.lean`, `SealedOperandGluing.lean`, `cp409/CubicCoveringArithmetic.lean`, `EndpointHeightBudget.lean`. Upstream already includes `#print axioms` for 37 of the 38 public `theorem` declarations (`CP408.mem_available` in `SealedOperandGluing.lean` is the only omission); each file was compiled standalone with `#print axioms` ensured for all 38 public theorems. Result: every file gives **rc 0, no warning, no error**. Every declaration depends only on a subset of `{propext, Classical.choice, Quot.sound}`; **one declaration** of `ComplementaryQuarter` (`CP408Quarter.upper_singleton_seal`) depends on no axiom, and four depend only on `propext`. A keyword scan for `sorry`, `admit`, `native_decide`, `axiom` declarations, `#eval`, `run_cmd`, `IO.`, `unsafe`, `extern` and `implemented_by` finds none. Deduplicated sorted `#print axioms` output: [compile_output.txt](compile_output.txt).
   - **L. 9–15 & 18 :** mentionner `cube_root_lower_rational` (avec `b = s = 2^(1/3)`), indiquer que `same_sign_gap` et `logarithmic_width` sont exercés via `all_signs_cancel` et `endpoint_height_budget`, et remplacer « *The four named witnesses* » / « *the four witness axiom lines* » par « *All eight named witnesses* » / « *the eight witness axiom lines* » (si `assemble.sh` filtre `^#print axioms` comme ci-dessus ; sinon préciser « *14 axiom lines: 10 from the two upstream CP-409 files followed by the witness lines* »).

---

## Partie II — Audit détaillé de la PR #78 (`a7d2a080`)

### 1. Base et applicabilité sur `origin/main`
- **Commit audité :** `a7d2a08089e23ea501ac395d4c8c35775c01aa9f`.
- **Parent :** `d743baabc9bc9ad42b7d261fa29a8ff34f6f3d8e`, qui est **exactement `origin/main` actuel** (`0` commit d'écart).
- **Blobs audités sur `origin/main` :**
  - `computations/CP-T01/check.js` : `daa0b2b6739a2eb818c74caa5c6e46ddf6c3788a` (identique au SHA de 40 caractères cité dans `README.md` l. 4).
  - `computations/CP-T01/output.json` : `639a4f544b4660a799069fd5d1bf6bec2da33bec`.
- Rien n'est périmé ; application en fast-forward direct sans aucun conflit.

### 2. Rejeu des scripts, réimplémentation indépendante des 17 éditions, attaque du comparateur et sonde `Number`

#### 2.1 Rejeu octet pour octet des scripts fournis
Exécutés depuis `CHECKOUT78` avec Node `v22.22.1` et Python `3.14.7` (`python3 -I`) :
- `REPO=. python3 -I research/independent/cp-t01-assertion-audit/assertion_audit.py` → `rc = 0`, `stderr` vide, **`stdout` identique octet pour octet** aux lignes 2–22 de `assertion_audit_output.txt` (la ligne 1 de `assertion_audit_output.txt` est l'en-tête `$ REPO=. …` et la ligne 23 le pied `exit=0`).
- `REPO=. python3 -I research/independent/cp-t01-assertion-audit/number_probe.py` → `rc = 0`, **`stdout` identique octet pour octet** aux lignes 2–4 de `number_probe_output.txt` (`MAXABS=27648 MAX_SAFE_INTEGER=9007199254740991`, compteurs `{ profiles: 23244, carries: 467796, coefficients: 62718, fourier: 1465, phases: 68 }`).

#### 2.2 Réimplémentation indépendante des 17 éditions et vérification des 3 survivantes (`verify_pr78.py`)
Notre propre harnais (`verify_pr78.py`), qui remplace `check(console.log);` par une sérialisation JSON stricte enregistrant `typeof` pour chaque clé en JavaScript (sans regex sur `util.inspect`), retrouve exactement :
- Les 8 sites d'appel `ok()` aux lignes `[15, 20, 26, 36, 37, 40, 49, 55]` de `computations/CP-T01/check.js`.
- **12 échecs `ASSERT`** aux mêmes lignes (`15, 15, 20, 26, 26, 36, 40, 40, 49, 49, 55, 55`), **2 changements `COUNTERS`** (`modulus 25 dropped` : `carries 467796 → 77171, profiles 23244 → 6994` ; `all units u0 = 1` : `coefficients 62718 → 69290`) et **3 survivantes**.
- Vérification de la ligne 37 (`ok(!first && rn*N >= rd)`) non atteinte par les 17 éditions : une édition ciblée (`rn > rd`) déclenche bien `ASSERT line 37`.
- **Vérification mathématique et informatique des 3 survivantes :**
  1. *Changement de signe de la récurrence (`lam.push(b.reduce(...))`)* et
  2. *Multiplication de chaque terme par `5n` (`v + 5n*bi*lam[s-N+i]`)* : **l'explication par valuations p-adiques du `README.md` est rigoureusement exacte.** Pour `0 ≤ s ≤ N - 2`, `lam[s] = 0` (`v_p = +∞`) ; pour `s = N - 1`, `lam[N - 1] = 1` donne `v_p(1) = 0 ≥ (rn/rd) · 0`. Par récurrence sur `s ≥ N`, pour toute combinaison entière `lam[s] = ∑_{i=0}^{N-1} c_{s,i} b_i lam[s - N + i]` (`c_{s,i} ∈ ℤ`), les termes avec `s - N + i < N - 1` sont nuls et ceux avec `s - N + i ≥ N - 1` vérifient `v_p(c_{s,i} b_i lam[s - N + i]) ≥ 0 + (rn/rd)(N - i) + (rn/rd)(s - 2N + i + 1) = (rn/rd)(s - N + 1)`, d'où `v_p(lam[s]) · rd ≥ rn · (s - N + 1)` par l'inégalité ultramétrique. Confirmé par calcul : même `lam.push(0n)` et `BigInt(s + 7) * bi * lam[...]` survivent, tandis qu'un décalage inhomogène `1n - b.reduce(...)` échoue à `ASSERT line 40`.
  3. *Contrôle de diversité `[1, 2, 1+p, 1+p*p, 2*p+1]` → `[1, 2, 1, 1, 1]`* : **exact.** La garde `if (u0 % p === 0) continue` ne saute que `2` pour `p = 2` dans les deux listes ; remplacer par `[1, 1, 1, 1, 1]` supprime cet unique saut pour `p = 2` et ajoute exactement `∑_{N ∈ {2,4,8,16,32}} N(5N - 4) = 12 + 64 + 288 + 1216 + 4992 = 6 572` pas (`62 718 + 6 572 = 69 290`).

#### 2.3 Défaut du comparateur de `assertion_audit.py` (réfutation de l'affirmation `type-strict`)
`README.md` l. 12 et `assertion_audit.py` l. 11 affirment comparer les compteurs à `output.json` de manière **`type-strict`**. Or, bien que `strict_eq(a, b)` teste `type(a) is not type(b)` aux lignes 20–23, la ligne 31 construit :
```python
got = {k: int(v) for k, v in re.findall(r"(\w+): (\d+)", r.stdout)}
```
Comme `int(v)` force systématiquement le type Python `int` et que `(\w+): (\d+)` n'impose aucune borne à droite du nombre entier ni n'analyse l'objet complet, **trois mutants adverses testés dans `verify_pr78.py` passent `assertion_audit.py` avec le verdict `SURVIVED`** (alors que notre comparateur strict les rejette tous) :
1. **Mutant flottant** `{ profiles: 23244.5, … }` → `\d+` capture `23244` en tronquant `.5` → **`SURVIVED`** ;
2. **Mutant `BigInt`** `{ profiles: 23244n, … }` → `\d+` capture `23244` en ignorant le suffixe `n` → **`SURVIVED`** ;
3. **Mutant clés supplémentaires** `{ …, corrupted: true, neg: -99 }` → ignorées par `(\w+): (\d+)` → **`SURVIVED`**.

#### 2.4 Contrôle exhaustif de la sonde `Number` (`verify_pr78.py`, 49 sites `Number` instrumentés)
Notre sonde exhaustive confirme que toutes les opérations entières de `check.js` restent dans la plage des entiers sûrs `binary64` (`≤ 467 796 ≪ 2^53 - 1`), que `N / p` dans le bloc Fourier est exacte (`6/6` divisions entières), et que le maximum des sites instrumentés par `number_probe.py` est bien `27 648` (`D * a * (k + l)` en `N = 25, D = a = k = l = 24`). En revanche, elle réfute **quatre affirmations précises** de la section `Number arithmetic` :
1. **Contradiction interne sur `k - phi + z*N/p` :** `README.md` l. 43 et le docstring de `number_probe.py` l. 6 classent `k - phi + z*N/p` dans « *Not instrumented, bounded by reading the code* », alors que **`number_probe.py` l. 18 l'instrumente explicitement** (`hist[seen(k-phi+z*N/p)]-=h;seen(h);`, évalué `11 635` fois, plage `0..8`).
2. **Omission de `rn * N` (ligne 37) et description inexacte des mises à jour d'histogramme :**
   - `README.md` l. 40 affirme que `number_probe.py` instrumente « *the valuation products of the slope tests* », mais **le produit de pente `rn * N` à la ligne 37 (`ok(!first && rn*N >= rd)`) n'est ni instrumenté dans `number_probe.py`, ni cité dans « *Not instrumented* »** (évalué `628` fois, plage `2..32`). De plus, à la ligne 36, le court-circuit `first || seen(v*rd) < …` n'appelle pas `seen` lors du premier terme non nul `first === true` (`v ≤ 22, rd ≤ 32`).
   - `README.md` l. 41 dit instrumenter « *the histogram updates* » (et `number_probe.py` l. 5 « *the histogram entries* »), alors que `number_probe.py` n'instrumente que la **lecture** `h = hist[k]` pour `k ≥ phi` (`4 523` lectures, plage `0..32`) et l'indice `k - phi + z*N/p`, sans instrumenter ni les incréments `hist[...]++` de la ligne 47 (`96 241` mises à jour, max **`81`**), ni les valeurs `hist[...] -= h` après soustraction à la ligne 48 (`11 635` mises à jour, plage `0..81`).
3. **Division flottante non entière `(s + t) / N` non mentionnée (`LL-45`) :**
   - À la ligne 15 (`N * Math.floor((s + t) / N)`), la sous-expression `(s + t) / N` est un flottant `binary64` **non entier sur `369 370` des `467 796` évaluations** (plage `[0 ; 1,92]`, p. ex. `1/3`, `7/25`). Le `README.md` justifie l'exactitude de `N / p` mais passe sous silence le caractère non entier de `(s + t) / N`. Notre sonde vérifie qu'il y a **`0` écart sur les `467 796` cas** entre `Math.floor((s + t) / N)` et le quotient euclidien exact `⌊(s + t) / N⌋` (`BigInt(s + t) / BigInt(N)`), car pour `N ≤ 25` et `0 ≤ s + t ≤ 2N - 2`, `(N - 1)/N ≤ 0,96 < 1` et `(2N - 2)/N ≤ 1,92 < 2` restent loin des seuils d'arrondi. Il faut l'énoncer explicitement (comme l'a fait le mainteneur dans `cp-t03-mutation-and-exactness-audit/README.md` l. 19).
4. **« *Everything else is `BigInt`.* » (`README.md` l. 45 et `number_probe.py` l. 6) est factuellement faux :**
   Outre les expressions listées dans le `README.md`, `check.js` exécute en `Number` :
   - les **5 compteurs** `carries` (**`467 796`**, supérieur à `27 648`), `coefficients` (**`62 718`**), `profiles` (`23 244`), `fourier` (`1 465`), `phases` (`68`) ;
   - la borne de boucle `5 * (N - 1)` (max **`155`** en `N = 32`), l'indice `s - N + i` (max **`154`**), la mise à jour de boucle `N *= p` (atteint **`125`** en fin de boucle `p = 5`), `s - N + 1` (max `124`), `N * N` ligne 49 (max **`81`** en `N = 9`), `1 + p*p` (max **`50`** en `p = 7`), `p * p` (`49`), `rn * N` ligne 37 (`32`), `n + 1 - i` dans `binom` (`32`), le compteur `n` de `vp` (max `22`), `N - gs` et `N - g` (`24`), `Math.max(...)` (`24`), `2*p + 1` (`15`), `1 + p` (`8`).
   *(Par ailleurs, toutes les bornes majorantes explicites écrites dans le `README.md` l. 42–43 sont numériquement vraies : `s+t-u` et `N*Math.floor((s+t)/N)` valent au plus `25 < 50` avec `s+t ≤ 48 < 50` ; `sep + max` et `m*(N-g)` valent au plus `48 < 75` ; `N - N/p ≤ 6 < 10` et `k - phi + z*N/p ≤ 8 < 10` ; `2*a ≤ 36 < 40`.)*

### 3. Confrontation phrase par phrase (`README.md` de la PR #78 contre sorties réelles)
- **L. 1 (`# Support · CP-T01: which edits its assertions catch, and two they cannot`) :** **Incohérent** avec le tableau l. 15–19 et la phrase l. 21 (`The three survivors are the useful part.`) : sur 17 éditions, 12 échouent sur une assertion `ok()`, **2** ne sont vues que par les compteurs (donc *pas* par les assertions), et **3** survivent à tout le vérificateur.
- **L. 3–8 :** Exact sur la base `d743baab` et le blob `daa0b2b6739a2eb818c74caa5c6e46ddf6c3788a`. Ajouter le blob de `output.json` (`639a4f544b4660a799069fd5d1bf6bec2da33bec`) et un lien relatif vers `[the CP-T03 audit](../cp-t03-mutation-and-exactness-audit/README.md)` (`AGENTS.md` l. 29).
- **L. 12–36 (`Result`) :** Tous les comptes (`17`, `12`, `2`, `3`), les numéros de lignes `[15, 20, 26, 36, 40, 49, 55]`, la remarque sur la ligne `37` non atteinte et la preuve arithmétique des 3 survivantes sont **exacts**, à l'exception de la mention **`type-strict`** l. 12 tant que `assertion_audit.py` utilise `re.findall(r"(\w+): (\d+)", r.stdout)`.
- **L. 38–46 (`Number arithmetic, on this input only`) :** Contient les défauts **78-D2, 78-D3, 78-D4** détaillés en § 2.4, ainsi que l'espace français `27 648` au lieu de `27,648`.
- **L. 48–60 (`Reproduce`, `Limits`) :** Commandes, durées (~20 s et ~2 s, exit 0), version Node (`v22.22.1`) et limites méthodologiques vérifiées et exactes.

### 4. Ton et règles amont (`AGENTS.md`, `WORKFLOW.md`)
- **Confinement :** `5` fichiers ajoutés uniquement sous `research/independent/cp-t01-assertion-audit/`, aucun fichier amont modifié, exécution exclusivement sur copies temporaires.
- **Vocabulaire et statut :** très mesuré (« *reproducibility support. Not new mathematics, and not a review of the statements CP-T01 samples* », licence `CC BY 4.0`, assistance IA déclarée). (Note mineure de style : la phrase l. 31–32 « *Both edits were first declared "caught"; the declaration was wrong and was corrected* » relève du journal de session et peut être allégée, bien qu'elle ne viole aucune règle.)
- **Confidentialité / travaux tiers :** auteur `Xavier Callens <xaviercallens@users.noreply.github.com>`, zéro donnée personnelle, zéro chemin local, zéro référence externe hors du dépôt amont.

### 5. Verdict PR #78 : **À CORRIGER** (liste précise et textes de remplacement proposés)

1. **`assertion_audit.py` (l. 26–33)** — remplacer le parseur regex `re.findall(r"(\w+): (\d+)", r.stdout)` par une sérialisation JSON fidèle aux types JavaScript dans la copie temporaire (ce qui rend `strict_eq(got, REF)` réellement strict sur les types, rejette `23244.5`, `23244n` et toute clé supplémentaire, sans changer d'un octet la sortie de `assertion_audit.py` sur les 17 éditions !) :
   ```python
   HOOK = (
       'check((o)=>{for(const [k,v] of Object.entries(o))'
       'if(typeof v!=="number"||!Number.isInteger(v))throw TypeError("bad counter "+k);'
       'console.log(JSON.stringify(o))});'
   )

   def run(text):
       assert text.count("check(console.log);") == 1
       with tempfile.TemporaryDirectory() as d:
           p = os.path.join(d, "check.js")
           open(p, "w").write(text.replace("check(console.log);", HOOK, 1))
           try: r = subprocess.run(["node", p], capture_output=True, text=True, timeout=600)
           except subprocess.TimeoutExpired: return "PROCESS ERROR", "timeout"
           if r.returncode == 0:
               try: got = json.loads(r.stdout.strip())
               except json.JSONDecodeError as e: return "PROCESS ERROR", str(e)[:80]
               return ("SURVIVED", "") if strict_eq(got, REF) else (
                   "COUNTERS",
                   ", ".join("%s %s->%s" % (k, REF.get(k), got.get(k))
                             for k in sorted(set(REF) | set(got)) if not strict_eq(REF.get(k), got.get(k))),
               )
   ```
   *(Note : si `TypeError("bad counter …")` est levé sur un compteur devenu `BigInt` ou flottant non entier, `run()` le classe en `PROCESS ERROR`, ou bien on peut encoder les types dans le JSON pour le classer en `COUNTERS`.)*
2. **`number_probe.py` (docstring l. 2–6 et instrumentation optionnelle de `rn*N` / `hist`)** — aligner exactement le docstring sur le code : soit retirer `k-phi+z*N/p` de « *Not instrumented* » (puisque la ligne 18 l'instrumente déjà) et préciser que seules la lecture `h = hist[k]` et l'indice `k - phi + z*N/p` sont instrumentés (pas `rn*N` ni `hist[...]++`), soit ajouter les 3 ancres `ok(!first&&seen(rn*N)>=rd)`, `seen(++hist[...])` et `seen(hist[seen(k-phi+z*N/p)]-=seen(h))` (`MAXABS` reste `27648`, donc `number_probe_output.txt` reste inchangé !).
3. **`README.md` (remplacement du titre l. 1, de la l. 6 et du bloc `Number arithmetic` l. 38–46)** :
   - **L. 1 :**
     > `# Support · CP-T01: assertion sensitivity, three surviving edits, and Number exactness`
   - **L. 4–6 :** ajouter le blob de `output.json` (`639a4f544b4660a799069fd5d1bf6bec2da33bec`) et remplacer `the CP-T03 audit` par `[the CP-T03 audit](../cp-t03-mutation-and-exactness-audit/README.md)`.
   - **L. 38–46 :**
     > ## Number arithmetic, on this input only
     >
     > `number_probe.py` instruments every argument and result of `mod` and `gcd`, the two slope comparisons at lines 36 and 40 (`v*rd` when `first` is false, `rn*(N-i)`, `rn*(s-N+1)`), `u0*u0`, and the Fourier reduction index `k - phi + z*N/p` and read value `h = hist[k]`: all are safe integers and the largest instrumented magnitude is **27,648** (`= 24·24·48`, the product `D*a*(k+l)` at `N = 25`).
     >
     > Other `Number` operations in `check.js` (not instrumented by `number_probe.py`):
     > - **Inexact binary64 intermediate quotient**: `(s+t)/N` in `N*Math.floor((s+t)/N)` at line 15 is non-integral on 369,370 of its 467,796 evaluations (range `[0, 1.92]`), unlike `N/p` at lines 45 and 48 which is an exact integer division (`N` is a power of `p` there). For `N <= 25` and `0 <= s+t <= 2N - 2`, `(N-1)/N <= 0.96` and `(2N-2)/N <= 1.92`, so `Math.floor((s+t)/N)` matches the exact integer quotient `⌊(s+t)/N⌋` on all 467,796 evaluations; `s+t-u` and `N*Math.floor((s+t)/N)` stay at most 25 (`s+t <= 48`).
     > - **Other integer `Number` values**: the five transcript counters (up to `carries = 467,796`), loop/index expressions `5*(N-1)` (up to 155), `s-N+i` (up to 154), `N *= p` (up to 125), `1+p*p` (up to 50), `sep + max` and `m*(N-g)` (at most 48), `2*a` (at most 36), `rn*N` at line 37 and `n+1-i` in `binom` (at most 32), `vp`'s finite valuation counter (at most 22), `N - N/p` (at most 6), and histogram entries after `++` and `-= h` (in `[0, 81]`, checked against `N*N <= 81` at line 49).
     > - `vp` returns `Infinity` for zero; it is only compared, never multiplied, because of the `v !== Infinity` and `v === Infinity ||` guards. The remaining polynomial, power, binomial and recursion values (`U`, `ua`, `c`, `b`, `lam`, `P`, `p2`, `u`) use `BigInt`. This is a statement about one pinned run, not a bound for other inputs.

---

## Partie III — Ce que ce rapport n'a pas vérifié

1. **Validité mathématique et adéquation des modèles amont :** nous n'avons pas vérifié les preuves écrites amont de CP-408, CP-409 et CP-T01, ni si les définitions Lean (`Drift`, `LiftOn`, `halfSum_obstruction`, `endpoint_height_budget`, etc.) et les quatre boucles de `computations/CP-T01/check.js` traduisent fidèlement les objets mathématiques du manuscrit et des checkpoints amont.
2. **Vérificateur externe d'export Lean :** les preuves Lean de CP-408, CP-409 et des témoins ont été intégralement rejouées par le noyau de `lean v4.34.0-rc2` (`-DautoImplicit=false`), mais n'ont pas été soumises à un second vérificateur indépendant de bas niveau (`leanchecker` ou `nanoda_lib`).
3. **Non-vacuité systématique de tous les énoncés de CP-408 :** nous avons construit un témoin formel sur `ℤ × ℤ` pour les 8 hypothèses ambiantes de `CP408DisjointSwap.halfSum_obstruction` (ainsi que le Mutant M4), mais nous n'avons pas écrit de témoins dédiés supplémentaires pour chacun des 27 autres théorèmes publics de CP-408 (plusieurs fichiers de CP-408 comportent toutefois déjà leurs propres instanciations concrètes vérifiées par `decide` ou sur `ZMod 2`, telles que `hidden_word_at_15_not_16`, `namedRawDisplacement`, `zmod2_hostile` et `zmod2_pair_witnesses`).
4. **Métadonnées web des PR sur GitHub :** conformément à l'interdiction de tout contact réseau avec le dépôt amont, nous avons audité exclusivement les commits `f182ec3f`, `a7d2a080` et la référence locale `origin/main` (`d743baab`), sans consulter les titres, descriptions web ou commentaires éventuels sur GitHub.

---

## Artefacts produits dans `OUT` (`OUT`)

- `REPORT.md` : le présent rapport et tableau de verdicts.
- `verify_pr67.py` : script autonome de vérification de la PR #67 (scan lexical, rejeu Lean `v4.34.0-rc2` des 6 fichiers inchangés et avec `#print axioms`, rejeu de `assemble.sh` / `W409.lean`, compilation de `VerifierWitnesses.lean` et des 4 mutants `M1`–`M4`).
- `pr67_verify.log`, `pr67_verifier_witnesses.log`, `pr67_verification_summary.json` : journaux bruts et résumé structuré de la PR #67.
- `pr67_work/` : unités de compilation Lean générées (`W409.lean`, `VerifierWitnesses.lean`, `Mutant1_BudgetNoFactor.lean`, `Mutant2_VacuousAllSigns_Standalone.lean`, `Mutant2_VacuousAllSigns_WithWitnesses409.lean`, `Mutant3_UncoveredCubeRootLower_WithWitnesses409.lean`, `Mutant4_HalfSumDropInvariant.lean` et copies `*_appended.lean`).
- `verify_pr78.py` : script autonome de vérification de la PR #78 (rejeu octet pour octet, réimplémentation stricte des 17 éditions + contrôles supplémentaires, attaque red-team à 3 mutants sur le comparateur de `assertion_audit.py`, et sonde exhaustive des 49 sites `Number` de `check.js`).
- `pr78_verify.log`, `pr78_verification_summary.json` : journal brut et résumé structuré de la PR #78.
- `blobs_pr67_base.txt`, `blobs_pr67_main.txt`, `pr67.patch`, `pr78.patch` : empreintes des blobs comparés et patches inspectés.
- `SHA256SUMS` : empreintes SHA-256 de tous les fichiers produits par cette vérification.
