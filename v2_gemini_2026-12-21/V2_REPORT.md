# Rapport de vérification croisée V2 indépendante — Lot 2 (2026-12-21)

**Dépôt :** `xaviercallens/SocrateAI-Scientific-FrustratedOptimality`
**Rôle :** Vérificateur indépendant V2 (autre famille de modèles : Gemini, autre machine : VM Linux isolée, protocole en ordre aveugle, suivi horaire de `origin/main`).
**Précédent lot V2 :** Lot 1 fusionné via PR #9 (`5b0f7f9`, `v2_gemini_2026-12-20/`). Ce Lot 2 couvre l'ensemble des nouvelles rondes, correctifs et demandes `V2 due` arrivés entre `fc0d67d` et `53f90c2269f2e8445fa2bc0381f233c0b90bdbbd` (`result/F40-a1`, capté en direct lors de la passe horaire de `06:51:57Z`).
**Politique de palier :** **Aucun palier promu.** Tous les paliers restent `proposé` (décision réservée à Xavier « Xav » Callens).

---

## 1. Tableau récapitulatif des verdicts V2 (Lot 2)

| Identifiant | Périmètre vérifié | Verdict V2 | Fenêtre exécutée | Durée V2 | Commit / Tag audité | Journal brut & SHA-256 |
|---|---|---|---|---|---|---|
| **Intégrité & Chronologie** | `SHA256SUMS` (2 312 puis 2 313 fichiers), `repro/test_controls.py` (30/30), audit UTC de tous les tags `prereg/*` vs `start*.txt` vs `result/*` | **confirmé** | Dépôt complet (`96a9fd4` puis `53f90c2`), 82 tags git + artefacts horaires | 8 s | `96a9fd4` → `53f90c2` | `logs/02_chronology_audit.log` (`ed153d81a689b0326e1b139ac973020dc0ab3e9233e4454c2dc302aa21c32ce7`) |
| **Correctif R-1 (`repro/lean_certify.sh`)** | Rejeu non modifié sur VM sans `/mnt/data/home/xavkal/.elan` (`0d84935`) | **confirmé** | Test d'échec fermé (`rc=127` → `FAIL`, `exit 1`) | 1 s | `0d84935` / `96a9fd4` | `logs/03_lean_certify_r1_retest.log` (`3e6ac760a6b9049f0a6be07ccca5928e52e18a0cc254ef4a33f4f34a384926ca`) |
| **VR-01 / Lean `ArgCriterion`** | `experiments/F18_beyond_lattices/lean/ArgCriterion.lean` (`ne_zero_of_support`, 10 constantes) | **confirmé** | Compilation complète sur Mathlib épinglé + `Lean.collectAxioms` | 111.69 s | `96a9fd4` | `logs/04_lean_batch2_compile.log` (`cc85648f1e713ba44fedffa324d6ff10bcc13e4e2eff1a5070511e1c9da28d99`) |
| **VR-01 / Lean `ArgBound.{OnePrime,Criterion,TailInt}`** | `lean/ArgBound/OnePrime.lean` (2 const.), `Criterion.lean` (3 const.), `TailInt.lean` (2 const.) | **confirmé** | Compilation complète sur Mathlib épinglé + `Lean.collectAxioms` | 31.73 s | `96a9fd4` | `logs/05_lean_batch2_axiom_audit.log` (`2101a053e14e59d958f3a9ef371d283cfed6987c0331fcee4d57223337a59213`) |
| **VR-01 + R9 / Lean `ArgBound.Q5`** | `lean/ArgBound/Q5.lean` (`q5_ne_zero`, `abs_im_log_ratio_le_two_arctan`, `q5_ne_zero_arctan`, 114 const.) | **confirmé** *(avec réserve R2-1 sur la docstring)* | Compilation complète sur Mathlib épinglé + `Lean.collectAxioms` + audit de domaine Arb/`mpmath` | 15.87 s | `96a9fd4` | `logs/04_lean_batch2_compile.log` (`cc85648f1e713ba44fedffa324d6ff10bcc13e4e2eff1a5070511e1c9da28d99`) |
| **VR-01 / Lean `Harmonic.TwoLayer`** | `lean/Harmonic/TwoLayer.lean` (`two_layer_zero_iff`, `nacl_toy_zeros`, `decide +kernel`, 42 const.) | **confirmé** | Compilation complète sur Mathlib épinglé + `Lean.collectAxioms` (aucun `Lean.ofReduceBool`) | 11.52 s | `96a9fd4` | `logs/05_lean_batch2_axiom_audit.log` (`2101a053e14e59d958f3a9ef371d283cfed6987c0331fcee4d57223337a59213`) |
| **Rétro-PR #63 / Lean `AP0076d`** | `program/retro_prs/pr63_ap0076d/AP0076d.lean` (9 théorèmes `#print axioms`, 17 const.) | **confirmé** | Compilation complète sur Mathlib épinglé + `Lean.collectAxioms` | 12.83 s | `96a9fd4` | `logs/05_lean_batch2_axiom_audit.log` (`2101a053e14e59d958f3a9ef371d283cfed6987c0331fcee4d57223337a59213`) |
| **VR-06 (`F18b–e`)** | Demi-plan sans zéro de $Z_{5\mathbb{Z}\cup(5\mathbb{Z}+1)}$ (`1.136` → `1.133` → `1.1323`) | **confirmé** *(avec réserve R2-1/R2-2)* | Rejeu Arb complet `E5`, `E6`, `E7b --dry`, `E8` (`1.1320..1.1326`) + **réimplémentation P-C `mpmath` 80 dps** | 501 s (Arb) + 246 s (`mpmath`) | `prereg/F18-b..e` → `96a9fd4` | `logs/07b_f18e_full_arb_replay.log` (`82979f8d994b791afe89d5e0707aa2a4e1096ad983e439c80f7e04c9160edd9a`), `logs/06_f18_q5_independent_mpmath.log` (`e6b0410f9528d5d9ec5008e750e0124b21ed11f40d50914b0cc5713493ada3f3`) |
| **`F42` (`result/F42`)** | Certificats dyadiques friables ($M=13, N=20000$, ordre 2 sur $\mathbb{T}^6$) pour CsCl (`[2.310, 2.365]`) et ZnS (`[2.170, 2.210]`) | **confirmé** *(avec réserve R2-3)* | **100 % des 19 bandes** : recompilation Rust `torus` (19/19 SHA-256 identiques), selftest partition, **9/9 mutants**, contrôles `--plant`/`drop_leaf`/`--sound`, certification Arb/Acb 96 bits de **1 791 948 feuilles** via réimplémentation factorisée multi-cœurs + `check_cert42.py` sur falaise ZnS `[2.195,2.200]` | ~1 890 s cumulés | `prereg/F42..a3` → `result/F42` (`96a9fd4`) | `logs/08d_f42_v2_acb_cscl_hi.log` (`466a4ee3c1d2ba278b4b052935b52cb9408cb4b786389d0f4456a887ec7db99f`), `logs/08e_f42_v2_acb_cscl_lo1_zns.log` (`9b784a2138893e6c426fcbe2dda8e7e5e63f77b861084372a015428a345e2195`), `logs/08f_f42_v2_acb_cscl_lo2.log` (`2f18a4949a4e3f9515ef0ce500284b6b17d035f2dba6d29663c006cd4aacc6d8`) |
| **VR-03 (`F22c-cert`)** | Certification Arb/Rouché (300 bits) du premier zéro rebelle de ZnS et de CsCl | **confirmé** | Rejeu complet `f22c_e1.py` + **réimplémentation P-C `mpmath` 60 dps** ($q$-séries thêta + quadrature de Mellin + enroulement discret) | 7.1 s (Arb) + ~25 s (`mpmath`) | `prereg/F22c-cert-a1` → `53f90c2` | `logs/10a_step5_batchA_blind.log` (`908afa3d46860f07e0f27669fcadd732e38b8ac79ef836ec3c92992aab547718`), `logs/10b_step5_batchB_blind.log` (`cee0ba1d4e757ebc5932803dc46de74f268b36b9d7a7459486b047a3bce7565e`) |
| **`F41-a3` (`prereg/F41-a3`)** | Abscisse de dominance du diamant `dom_diamond_v3.py` (`4413/2000 = 2.2065`) + barrière des 5 mutants (`tail_div15` inclus) | **confirmé** | Exécution complète `dom_diamond_v3.py` + `mutants_f41.py` (`5/5 ALL_CAUGHT`) | ~18 s | `prereg/F41-a3` → `53f90c2` | `logs/10a_step5_batchA_blind.log` (`908afa3d46860f07e0f27669fcadd732e38b8ac79ef836ec3c92992aab547718`) |
| **VR-05 (`F29`)** | Test hors échantillon $t \in [150, 400]$ de la règle d'intervalle sur 5 matériaux (palier X) | **confirmé** *(avec réserve R2-4 déjà notée en V1)* | Rejeu complet `analyse29.py` sur `hold_<mat>.json` (`P0` ok, `P1` échoue sur `col`, `P2` et `P3` tiennent) | 3 s | `prereg/F29` → `53f90c2` | `logs/10a_step5_batchA_blind.log` (`908afa3d46860f07e0f27669fcadd732e38b8ac79ef836ec3c92992aab547718`) |
| **VR-13 (`F34`)** | Échec pré-enregistré de la troncature non friable ($M=50, N=20000$, CsCl/ZnS) | **confirmé** | Rejeu Rust `torus` sur `cscl [2.35, 2.36]` jusqu'au plafond `20 000 000` nœuds (`UNDECIDED`, `open=39`) + `2 000 000` sur 3 bandes | ~75 s | `prereg/F34-a1` → `53f90c2` | `logs/10b_step5_batchB_blind.log` (`cee0ba1d4e757ebc5932803dc46de74f268b36b9d7a7459486b047a3bce7565e`) |
| **`F35` (`prereg/F35-pred`)** | Densité de Jessen Monte Carlo de NaCl chargé (`c ≈ 0.05141`) et prédiction hors échantillon pour `F40` (`W ∈ {1,2,3,4}`) | **confirmé partiel** *(échantillon Monte Carlo réduit `K = 20 000` au lieu de `200 000`)* | Rejeu aveugle `jessen.py 20000 20000` (tous les contrôles `C1–C4` passent, `c = 0.051486 ± 0.002091`, `pred_F40 = 2.334`) + audit code (`R2-5`) | ~390 s | `prereg/F35`, `prereg/F35-pred` → `53f90c2` | `logs/10b_step5_batchB_blind.log` (`cee0ba1d4e757ebc5932803dc46de74f268b36b9d7a7459486b047a3bce7565e`) |
| **`F40` + `F40-a1` (`result/F40-a1`)** | Recensement hors échantillon de NaCl chargé ($11.1 T_2 \le t \le 16.1 T_2$) + contrôle remplacé `C2b` sur `G13` | **confirmé partiel sur `F40`** *(recalcul Arb 1000 bits complet de `B14` + `H4` + audit des 10 rectangles)* / **confirmé sur `F40-a1` (`C2b`)** *(100 % des `802` segments de `G13` recalculés en Arb 1000 bits)* | `B14` complet (`258` pièces, `299.3 s`) + `H4` (`38` pièces, `47.3 s`) + **`G13` `C2b` complet (`802/802` segments, `913.3 s` sur 4 cœurs)** | 1 260 s | `prereg/F40`, `prereg/F40-a1` → `result/F40-a1` (`53f90c2`) | `logs/10c_f40_fresh_b14_arb.log` (`29e6b9e60768ae35f878babda7887ad84d3a4d5def23d2ee5ec2fcc7e4299942`), `logs/10f_f40_c2b_g13_slice3_final.log` (`6ec0173573ebb968d652761a631e35f11a2650726dd6f1b97d01027f5c9cba2c`) |

---

## 2. Machine, modèle et journal horaire du protocole aveugle

- **Modèle IA vérificateur :** Google Gemini (famille Gemini, distincte de la famille Claude productrice/V1), exécuté via **Antigravity** (`SocrateAI Lab`, assistance IA déclarée).
- **Machine de vérification :** VM Linux dédiée isolée (`Linux 6.18.65 x86_64 GNU/Linux`, Ubuntu 24.04), CPU `Intel(R) Xeon(R) CPU @ 2.30GHz` (`4` vCPUs), `15 GiB` RAM.
- **Chaîne logicielle vérifiée :**
  - Lean : `Lean (version 4.34.0-rc2, x86_64-unknown-linux-gnu, commit 6a10ac8c22beadecabdbb0919c2b50214762f91d, Release)`
  - Mathlib épinglé (`lean/lake-manifest.json`) : `85e3a25e006c35636f0e53b0e9296caca2685bc0`
  - Python Arb/mpmath : `Python 3.12.16`, `python-flint 0.9.0` (FLINT `3.6.0` / Arb), `mpmath 1.4.1`
  - Python NumPy (pour `F29` / `F35`) : `Python 3.12.3` (`/usr/bin/python3`), `numpy 1.26.4`
  - Rust : `rustc 1.100.0 (0ef1bc386 2026-11-09)`, `cargo 1.100.0 (3acc79c0c 2026-11-05)`
- **Commits de `origin/main` audités et passes horaires :**
  - `2026-12-21T05:58:43Z` (passe horaire #0) : `HEAD = 96a9fd47657b82c253311ac052dddd04c2692d61` (`result/F42`) — `2 312` fichiers `SHA256SUMS` OK (`0` écart), `30/30` contrôles `repro/test_controls.py` OK.
  - `2026-12-21T06:04:56Z` : audit chronologique complet de tous les tags `prereg/*`, fichiers `start*.txt` et tags `result/*` (`0` inversion temporelle `result < prereg`).
  - `2026-12-21T06:51:57Z` (passe horaire #1) : détection en direct sur `origin/main` du commit `53f90c2269f2e8445fa2bc0381f233c0b90bdbbd` et du tag `result/F40-a1` (`2 313` fichiers `SHA256SUMS` OK, `30/30` contrôles OK).
  - `2026-12-21T07:53:38Z` (passe horaire #2) : `origin/main` stable sur `53f90c2269f2e8445fa2bc0381f233c0b90bdbbd`.
- **Chronologie stricte d'exécution aveugle (UTC) :**
  1. **Lean (7 modules) :** compilation aveugle `06:06:57Z → 06:10:03Z`, audit métaprogrammé `Lean.collectAxioms` `06:10:42Z → 06:10:52Z`, ouverture comparative de `lean_certify_output.txt` et `AP0076d/compile_output.txt` à `06:10:54Z`.
  2. **`VR-06` (`F18b–e`) :** réimplémentation aveugle `mpmath` 80 dps `06:11:44Z → 06:15:50Z`, rejeu aveugle Arb `E5`/`E6`/`E7b --dry`/`E8 --dry` `06:16:23Z → 06:18:01Z`, rejeu aveugle Arb complet `E8` (`F18e`) `06:18:15Z → 06:25:43Z`, ouverture comparative de `E8/e8_output.txt` et `F18/RESULT.md` à `06:26:00Z`.
  3. **`F42` (CsCl & ZnS, 19 bandes) :** compilation Rust `torus` + selftest partition + `9/9` mutants `06:26:12Z → 06:28:00Z`, contrôles `--plant`/`drop_leaf`/`--sound` + génération des 19 certificats `torus` + test `check_cert42.py` sur `zns [2.195,2.200]` `06:37:05Z → 06:51:03Z`, certification Arb/Acb 96 bits complète des 19 bandes via `v2_f42_parallel_arb_check.py` `06:52:18Z → 07:16:26Z`, ouverture comparative de `F42/RESULT.md` et `E1/verdicts/*.txt` à `07:16:41Z`.
  4. **`F22c-cert`, `F41-a3`, `F29`, `F34` :** exécutions aveugles Lot 5A `07:18:19Z → 07:21:15Z` et Lot 5B (réimplémentation `mpmath` 60 dps de `F22c`, `F34` à `20M` nœuds, `F35` à `K=20000`) `07:21:47Z → 07:29:55Z`, ouverture comparative de `F22c/RESULT.md`, `F29/RESULT.md`, `F34/RESULT.md`, `F41/RESULT.md` à `07:30:40Z`.
  5. **`F40` et `F40-a1` (`C2b`) :** audit aveugle des 10 rectangles + recalcul Arb 1000 bits de `H4` (`07:30:22Z`) et des 4 côtés complets de `B14` (`07:32:14Z → 07:37:14Z`), recalcul Arb 1000 bits complet des `802` segments de `G13` (`C2b`) en 3 tranches `07:37:39Z → 07:53:19Z`, ouverture comparative de `c2b_output.txt`, `F40/RESULT.md` et `F35/RESULT.md` à `07:53:32Z`.

---

## 3. Résultats détaillés : chiffres V2 (avant lecture) vs chiffres du producteur

### 3.1 Audit chronologique (« vérifier toutes les heures »)

L'audit automatisé (`logs/02_chronology_audit.log`) de l'ensemble des 82 tags git et des journaux `start*.txt` confirme l'absence totale d'inversion `result/* < prereg/*` (`0` anomalie). En particulier, la chaîne causale critique entre `F35`, `F40` et `F40-a1` est strictement ordonnée en UTC :

| Étape | Horodatage UTC vérifié | Source | Écart par rapport à l'étape précédente |
|---|---|---|---|
| Tag `prereg/F40` | `2026-12-19T23:19:44Z` | commit `60b503e` | — |
| Début `F40` (`E1/start.txt`) | `2026-12-19T23:19:46Z` | `2026-12-20T00:19:46+01:00` | `+2 s` après `prereg/F40` |
| Tag `prereg/F35` | `2026-12-20T17:50:50Z` | commit `a333502` | pendant le calcul des bords de `F40` |
| Exécution `F35` (`E1/start.txt`) | `2026-12-20T17:52:01Z → 18:41:36Z` | `18:52:01+01:00 → 19:41:36+01:00` | `+71 s` après `prereg/F35` |
| Tag `prereg/F35-pred` | `2026-12-20T18:47:26Z` | commit `22fdc95` | **3 h 29 m avant `result/F40`** |
| Tag `result/F40` (`C2` échoue à 2) | `2026-12-20T22:16:33Z` | commit `edc83ab` | `+3 h 29 m 07 s` après `prereg/F35-pred` |
| Tag `prereg/F40-a1` (`C2b` figé) | `2026-12-20T22:21:07Z` | commit `c9d5856` | `+4 m 34 s` après `result/F40` |
| Tag `result/F42` | `2026-12-21T05:21:50Z` | commit `96a9fd4` (`F42` fin `03:58:52Z`) | libère le verrou partagé |
| Exécution `F40-a1` (`c2b_output.txt`) | `2026-12-21T04:07:23Z → 06:08:22Z` | `05:07:23+01:00 → 07:08:22+01:00` | **+5 h 46 m après `prereg/F40-a1`** |
| Tag `result/F40-a1` | `2026-12-21T06:09:35Z` | commit `53f90c2` | `+73 s` après la fin de `c2b` |

### 3.2 Suite Lean complète (16 modules `repro/lean_certify.sh` + `AP0076d.lean`)

1. **Non-régression sur les 10 modules `Harmonic.*` du Lot 1 :** `git diff fc0d67d..53f90c2` sur les 10 fichiers `Harmonic/{Checkerboard,Triangular,InfiniteZeros,R3Summable,RelativeDensity,CrystalDensity,Chi3Mathlib,ZeroCount,ZeroUpperBound,ZeroCountTwoSided}.lean` est **vide** (`0` octet modifié).
2. **Test d'échec fermé de `repro/lean_certify.sh` (`0d84935`) :** exécuté sans modification sur cette VM où `/mnt/data/home/xavkal/.elan` n'existe pas, le script retourne désormais `exit_code = 1` avec `FAIL ... rc=127 ... FAILED` (`logs/03_lean_certify_r1_retest.log`), corrigeant effectivement le faux positif `R-1` signalé au Lot 1.
3. **Compilation sur Mathlib épinglé (`85e3a25e006c35636f0e53b0e9296caca2685bc0`) et audit métaprogrammé `Lean.collectAxioms` des 7 nouveaux modules (`190` constantes auditées au total) :**

| Module Lean | `rc` | Durée V2 | Constantes auditées (`collectAxioms`) | Axiomes bruts déclarés | Dépendances axiomatiques observées | Fidélité de l'énoncé |
|---|---|---|---|---|---|---|
| `ArgCriterion` | `0` | 111.69 s | 10 | 0 | sous-ensemble de `{propext, Classical.choice, Quot.sound}` | `ne_zero_of_support` prouve la séparation convexe abstraite ($1 + e^w \neq 0$ si $\operatorname{Re}(e^{-i\varphi} w) < \pi\sin\varphi$, $\varphi \in (0,\pi)$) ; ne formalise pas le produit d'Euler de $Q_5$ ni le principe du maximum harmonique. |
| `ArgBound.OnePrime` | `0` | 11.09 s | 2 | 0 | `{propext, Classical.choice, Quot.sound}` | `abs_im_log_one_sub_le_arcsin` borne $|\operatorname{Im}\operatorname{Log}(1-z)| \le \arcsin\|z\|$ pour $\|z\| < 1$. Conforme. |
| `ArgBound.Criterion` | `0` | 9.88 s | 3 | 0 | `{propext, Classical.choice, Quot.sound}` | `ne_zero_of_euler_ratio` prouve $1 + \prod_i (1-u_i)/(1-v_i) \neq 0$ lorsque $\sum (\arcsin\|u_i\| + \arcsin\|v_i\|) < \pi$. Conforme. |
| `ArgBound.TailInt` | `0` | 10.76 s | 2 | 0 | `{propext, Classical.choice, Quot.sound}` | `tsum_tail_rpow_le` borne $\sum_{n > N} n^{-\alpha} \le N^{1-\alpha}/(\alpha - 1)$ pour $\alpha > 1, N \ge 1$. Conforme. |
| `ArgBound.Q5` | `0` | 15.87 s | 114 | 0 | `{propext, Classical.choice, Quot.sound}` | `q5_ne_zero` et `q5_ne_zero_arctan` prouvent l'absence de zéro de la fonction $q=5$ sous leur hypothèse respective $A_0(\sigma) < \pi$ ou $A_b(\sigma) < \pi$. **Voir réserve R2-1** : `q5_ne_zero_arctan` couvre `F18b` ($\sigma \ge 1.136$), mais **pas** `F18c` ($\sigma = 1.133$) ni `F18e` ($\sigma = 1.1323$). |
| `Harmonic.TwoLayer` | `0` | 11.52 s | 42 | 0 | `{propext, Classical.choice, Quot.sound}` | Modèle jouet à deux couches de Dirichlet (`two_layer_zero_iff`, `two_layer_zero_iff_same`, `nacl_toy_zeros`). Les preuves `decide +kernel` n'introduisent pas `Lean.ofReduceBool`. Conforme. |
| `AP0076d` (Rétro-PR #63) | `0` | 12.83 s | 17 | 0 | `{propext, Classical.choice, Quot.sound}` | 9 théorèmes arithmétiques et matriciels (sommes de carrés mod 8, Cauchy–Schwarz sur la trace/rang, divisibilité du déterminant). Conforme à `compile_output.txt`. |

### 3.3 `VR-06` (`F18b–e`) et le pont Lean `Q5.lean`

Notre réimplémentation indépendante `mpmath` à 80 chiffres (`v2_f18_q5_independent_check.py`, exécutée à `06:11:44Z` avant lecture de `RESULT.md`) et le rejeu Arb 160/200 bits (`E5`, `E6`, `E8`) concordent intégralement :

| Niveau analytique | Seuil $\sigma$ testé | Réimplémentation V2 `mpmath` (80 dps, encadrement rigoureux) | Rejeu V2 Arb (`python-flint`) | Valeur producteur (`RESULT.md` / `e*_output.txt`) | Comparaison |
|---|---|---|---|---|---|
| `A0` (`Q5.lean` `q5_ne_zero`, `arcsin` seul) | `1.1510` / `1.1504` | `3.137179931 < π` / `3.141663263 > π` | — | Seuil ~`1.1504` | Concordant |
| `Ab` (`Q5.lean` `q5_ne_zero_arctan` / `F18b`) | `1.1360` / `1.1350` | `3.139015634 < π` / `3.146990745 > π` | `[3.139015633578 ± 4.96e-13]` / `[3.146990744625 ± 5.60e-13]` | `U_arg = 1.136` | **Identique chiffre pour chiffre** |
| `Ac` (`F18c`, borne jointe de Möbius en $p=5$) | `1.1330` / `1.1325` / `1.1323` | `3.137529880 < π` / `3.141533055 < π` / `3.143138356 > π` | `[3.137529879785 ± 3.79e-13]` à `1.133` | `U_arg = 1.133` | **Identique chiffre pour chiffre** |
| `D(σ, φ)` (`F18e`, fonction d'appui à $\varphi = \frac{\pi}{2} + 0.035$) | `1.1323` | `D ∈ [+0.0002112007, +0.0004811665] > 0` (**certifié**) | `[+0.000467271152860 ± 2.54e-16]` (**certifié**) | `+0.000467271152860` (`certified: True`) | **Identique bit-à-bit** (inclus dans notre encadrement `mpmath`) |
| `D(σ, φ)` (`F18e`, fonction d'appui à $\varphi = \frac{\pi}{2} + 0.035$) | `1.1322` | `D ∈ [-0.0005909463, -0.0003208662] < 0` (**échoue**) | `[-0.000334759923363 ± 2.71e-16]` (**échoue**) | `-0.000334759923363` (`certified: False`) | **Identique bit-à-bit** (inclus dans notre encadrement `mpmath`) |

### 3.4 `F42` (`result/F42`) — Recertification complète des 19 bandes (CsCl et ZnS)

- **Barrières préalables :** `torus_partition_check.py --selftest` (`4` arbres valides acceptés, `7` invalides rejetés), barrière des mutants sur `cert_cscl_2.4000.json` (`9/9 ALL_CAUGHT`), contrôles sur `cert_cscl_2.3625.json` (`--plant` : non certifié, `rc=0` ; `drop_leaf` : rejeté par `C1` avec Kraft `262143/262144`, `rc=2` ; `--sound` : `0` violation sur 70 boîtes et 40 points, `rc=0`).
- **Comparaison ligne à ligne des 19 bandes** (certificats régénérés par `torus` fraîchement compilé avec `rustc 1.100.0`, puis vérifiés à l'aveugle par notre vérificateur indépendant `v2_f42_parallel_arb_check.py` en boules `flint.acb`/`flint.arb` 96 bits factorisées sur les 6 caractères premiers, et par `check_cert42.py` sur la falaise `zns [2.195, 2.200]`) :

| Matériau & Bande | SHA-256 V2 vs Producteur (`E1/verdicts/*.txt`) | Feuilles | `o1` / `o2` V2 (`Acb`) | `worst_lower_bound` V2 (`Acb`/`Arb`) | `worst_lower_bound` Producteur | Verdict |
|---|---|---|---|---|---|---|
| `cscl [2.360,2.365]` | `b2593d2441a82a97...` (**identique 64/64 hex**) | 55 956 | 32 964 / 22 992 | `[+8.2371393e-6 ± 6.08e-15]` | `[+8.2371393e-6 ± 6.09e-15]` | **Certifié (`True`)** |
| `cscl [2.355,2.360]` | `e58e38e090694c8c...` (**identique 64/64 hex**) | 64 258 | 36 220 / 28 038 | `[+4.7042008e-7 ± 2.61e-15]` | `[+4.7042008e-7 ± 2.61e-15]` | **Certifié (`True`)** |
| `cscl [2.350,2.355]` | `38771a711e4fa590...` (**identique 64/64 hex**) | 74 522 | 40 020 / 34 502 | `[+1.8649595e-6 ± 1.74e-14]` | `[+1.8649595e-6 ± 1.74e-14]` | **Certifié (`True`)** |
| `cscl [2.345,2.350]` | `827fadce7b7645bc...` (**identique 64/64 hex**) | 86 356 | 44 188 / 42 168 | `[+4.3041332e-6 ± 1.50e-15]` | `[+4.3041332e-6 ± 1.50e-15]` | **Certifié (`True`)** |
| `cscl [2.340,2.345]` | `98d42ce0715a64f1...` (**identique 64/64 hex**) | 100 394 | 48 526 / 51 868 | `[+1.3019123e-6 ± 3.15e-14]` | `[+1.3019123e-6 ± 3.15e-14]` | **Certifié (`True`)** |
| `cscl [2.335,2.340]` | `97fb072df86c4796...` (**identique 64/64 hex**) | 117 100 | 52 766 / 64 334 | `[+3.7133517e-6 ± 2.55e-14]` | `[+3.7133517e-6 ± 2.55e-14]` | **Certifié (`True`)** |
| `cscl [2.330,2.335]` | `dde88d3ad7c67e28...` (**identique 64/64 hex**) | 139 766 | 57 436 / 82 330 | `[+1.7239954e-6 ± 9.21e-15]` | `[+1.7239954e-6 ± 9.21e-15]` | **Certifié (`True`)** |
| `cscl [2.325,2.330]` | `ddccd1a39086248d...` (**identique 64/64 hex**) | 148 872 | 43 780 / 105 092 | `[+2.3495295e-6 ± 1.25e-14]` | `[+2.3495295e-6 ± 1.25e-14]` | **Certifié (`True`)** |
| `cscl [2.320,2.325]` | `ad4d2200460b4993...` (**identique 64/64 hex**) | 183 740 | 47 672 / 136 068 | `[+8.3223783e-7 ± 2.31e-15]` | `[+8.3223783e-7 ± 2.31e-15]` | **Certifié (`True`)** |
| `cscl [2.315,2.320]` | `985518176f66b93e...` (**identique 64/64 hex**) | 238 780 | 52 322 / 186 458 | `[+1.6029449e-6 ± 3.21e-14]` | `[+1.6029449e-6 ± 3.21e-14]` | **Certifié (`True`)** |
| `cscl [2.310,2.315]` | `295f3ad64e5f5ff3...` (**identique 64/64 hex**) | 326 808 | 57 086 / 269 722 | `[+1.8546480e-6 ± 4.53e-14]` | `[+1.8546480e-6 ± 4.53e-14]` | **Certifié (`True`)** |
| `zns [2.205,2.210]` | `532bbb98470da6ac...` (**identique 64/64 hex**) | 114 668 | 57 694 / 56 974 | `[+3.5306813e-7 ± 4.13e-15]` | `[+3.5306813e-7 ± 4.08e-15]` | **Certifié (`True`)** |
| `zns [2.200,2.205]` | `784888ffba1bc650...` (**identique 64/64 hex**) | 140 728 | 66 554 / 74 174 | `[+1.3675413e-6 ± 2.33e-14]` | `[+1.3675413e-6 ± 2.28e-14]` | **Certifié (`True`)** |
| `zns [2.195,2.200]` | `149c8d7bdb6d7e50...` (**identique 64/64 hex**) | 172 764 | 66 / 38 (`check_cert42.py`) | `[-2.3194052e-5 ± 4.67e-13]` (`check_cert42.py`) | `[-2.3194052e-5 ± 4.67e-13]` | **Rejeté (`False`, `rc=2`)** |
| `zns [2.170..2.195]` (5 bandes) | **5/5 SHA-256 identiques** | 211k–465k | arrêt dès feuille < 0 | `< 0` sur chacune des 5 bandes | `< 0` (`rc=2`) sur chacune des 5 bandes | **Rejeté (`False`)** |

### 3.5 `VR-03` (`F22c-cert`), `F41-a3`, `VR-05` (`F29`), `VR-13` (`F34`), `F35` et `F40` / `F40-a1` (`C2b`)

1. **`VR-03` (`F22c-cert`, zéros rebelles de ZnS et CsCl) :**
   - **Rejeu Arb 300 bits (`f22c_e1.py`) :** constantes de Madelung `CsCl = 1.76267477307099 ± 1.61e-15` et `ZnS = 1.63805505338879 ± 5.77e-16` ; identités modulaires thêta à `6e-89` ; majorants vrais $Z_{\mathbb{Z}^3}$ `M = 105.623` (ZnS) et `44.4357` (CsCl) ; Rouché `2.64058e-13 < 7.80014e-9` (ZnS) et `2e-13 < 1.03e-8` (CsCl) ; témoin négatif `C5` rejeté (`7.80e-7 > 7.80e-9`).
   - **Réimplémentation indépendante `mpmath` 60 dps (`v2_f22c_independent_mpmath.py`, sans FLINT) :**
     - `ZnS` : racine raffinée `1.761731613161768128977 + 12.30443946737519362582i` (`|Z| = 3.04e-55`), enroulement discret à 24 points sur $|s - s_*| = 10^{-6}$ égal à `1.000000` ($\min |Z| = 7.80013 \times 10^{-7}$) — **accord sur les 20 chiffres significatifs** avec le centre Arb `[1.7617316131617681290, 12.304439467375193626]`.
     - `CsCl` : racine raffinée `1.854884140749011857403 + 45.30971196384433754778i` (`|Z| = 0.0` à 60 dps), enroulement discret sur $|s - s_*| = 10^{-6}$ égal à `1.000000` ($\min |Z| = 1.02941 \times 10^{-6}$) — **accord sur les 20 chiffres significatifs** avec le centre Arb `[1.8548841407490118574, 45.309711963844337548]`.
2. **`F41-a3` (dominance du diamant, v3) :**
   - `dom_diamond_v3.py` : tous les contrôles (`PI, C1–C6, B0, B1, PRED`) passent avant affichage ; `sigma_dom = 4413/2000 = 2.2065`, marge `[0.007231534864 ± 9.44e-15]`.
   - `mutants_f41.py` : **`caught 5/5 ALL_CAUGHT`** (`tail_dropped_from_margin`, `tail_without_4_power`, `tail_div20`, `tail_div15`, `wrong_lattice`, chacun `rc=2, wrote=False`).
3. **`VR-05` (`F29`, holdout $t \in [150, 400]$, palier X) :**
   - Rejeu `analyse29.py` identique au tableau de `RESULT.md` : `nacl` 18 zéros (`mean=0.021`, `P0` tient), `col` 33 zéros (`A: 0.126` vs `B: 0.124`, **`P1` échoue**), `pent2` 59 zéros (`A: 0.131`, `P2` tient), `tri3` `0` et `pent` `0` (`P3` tient).
4. **`VR-13` (`F34`, échec de la troncature non friable) :**
   - Rejeu `torus` à `M=50, N=20000, cap=20 000 000, pad=0.05` sur `cscl 2.3550` : `UNDECIDED nodes=20000001 open=39 min|Ztrunc| centre=0.1206 slack=0.1191`, reproduisant exactement le mur de slack documenté dans `F34/RESULT.md`.
5. **`F35` (densité de Jessen Monte Carlo, fenêtre réduite `K = 20 000`) :**
   - Rejeu aveugle `jessen.py 20000 20000` : contrôles `C1–C4` tous validés ; `c = 0.051486 ± 0.002091` (`pred_F40 = 2.3335`, `tol_F40 = 2`, `insample_F37 = 5.227`), cohérent à `0.04 σ` avec l'exécution figée `K = 200 000` du producteur (`c = 0.051410 ± 0.000685`, `pred_F40 = 2.33`).
6. **`F40` et `F40-a1` (`C2b`, Arb 1000 bits) :**
   - Audit des 10 rectangles depuis `align_checkpoint.json` : les 5 intervalles `G11–G15` ont un enroulement `[± 3.9e-6]` (`0`), les bandes `B12, B13, B15, B16` valent `0`, et `B14` vaut `[1.00000 ± 2.77e-6]` (`TOTAL = [1.0000 ± 3.28e-5]`, compatible avec `W ∈ {1, 2, 3, 4}` de `F35`).
   - Recalcul complet de zéro en Arb 1000 bits de la bande `B14` entière (`258` segments, `299.3 s`) : `[1.00000 ± 2.77e-6]`, **`mid_diff = 0`** par rapport au checkpoint archivé.
   - **Recalcul complet de zéro en Arb 1000 bits des `802/802` segments de `G13` pour `C2b` (`F40-a1`) :**
     - Chiffres V2 aveugles (`07:53:19Z`) : `winding(g, G13) = [1.0000 ± 2.77e-5] (pieces=802)`, `difference (g - Z) = [1.0000 ± 3.15e-5]`, `C2b PASS = True`.
     - Chiffres producteur (`c2b_output.txt`, ouvert à `07:53:32Z`) : `C2b winding of g on G13 [1.0000 +/- 2.77e-5] pieces 802`, `pass [1.0000 +/- 3.15e-5]`. **Concordance bit-à-bit exacte.**

---

## 4. Écarts, réserves techniques et points d'attention (R2-1 à R2-6)

- **R2-1 (Écart de domaine dans la docstring de `lean/ArgBound/Q5.lean` et `lean/ArgBound/README.md`) :**
  À la ligne 490 de `lean/ArgBound/Q5.lean`, la docstring de `q5_ne_zero_arctan` indique : *« Main theorem, arctan form (the inequality A(σ) < π certified by F18b/c/e in Arb) »*, et `lean/ArgBound/README.md` (lignes 28–30) n'a pas été mis à jour après R9. Or l'hypothèse `hA` de `q5_ne_zero_arctan` est :
  $$A_b(\sigma) := 2\sum_{p \equiv 2,3 \pmod 5} \arctan(p^{-\sigma}) + \arcsin(5^{-\sigma}) + \arcsin(3\cdot 5^{-\sigma}) < \pi.$$
  Cette hypothèse est vraie pour **`F18b` ($\sigma \ge 1.136$, $A_b(1.136) = 3.1390156 < \pi$)**, mais elle est **strictement fausse pour `F18c` ($\sigma = 1.133$, $A_b(1.133) = 3.1631104 > \pi$)** — qui utilise la borne circulaire jointe de Möbius $\arcsin(4r/(1+3r^2))$ en $p=5$, non formalisée dans `Q5.lean` — et **strictement fausse pour `F18e` ($\sigma = 1.1323$, $A_b(1.1323) = 3.1688066 > \pi$ et $A_c(1.1323) = 3.1431384 > \pi$)** — qui repose sur la fonction d'appui inclinée à $\varphi = \pi/2 + 0.035$. Le noyau Lean de `q5_ne_zero_arctan` ferme donc le pont analytique jusqu'à **`1.136` (`F18b`) uniquement**, tandis que `1.133` (`F18c`) et `1.1323` (`F18e`) restent appuyés sur les preuves à la main `c.1` et `d.1` (avec le lemme abstrait `ArgCriterion.ne_zero_of_support` pour la seule étape de séparation convexe).
- **R2-2 (Contrôles de `F18e` sur le terme cible $\pi\sin\varphi$) :**
  Nous confirmons la réserve déjà notée dans `VERIFY_de.md` : les points de contrôle `C5` (`second_hand_values.json`) ne testent que $R(\sigma, \varphi)$ à $\varphi \le \pi/2$ et aucun contrôle ne teste directement $\pi\sin\varphi$ pour $\varphi > \pi/2$. Notre réimplémentation indépendante `mpmath` 80 dps (`v2_f18_q5_independent_check.py`) élimine toutefois tout risque de bug dans `f18_e8.py` sur ce terme.
- **R2-3 (Référence croisée `F41` vs `F32` dans `experiments/F42_smooth_torus/RESULT.md`, ligne 11) :**
  `F42/RESULT.md` écrit pour la blende (ZnS) : *« Re s ≥ 2.200, with zinc blende dominance from F41, σ = 2.2065 »*. `F41` porte sur le **diamant** (poids tous $+1$), tandis que la dominance de la **blende (ZnS)** ($\sigma_{\text{dom}} = 2.2065$) provient de **`F32`** (`F32_dominance/E1/dom_arb.py`). Numériquement les deux seuils coïncident car $|a_{\text{ZnS}}(n)| = a_{\text{diamant}}(n)$ couche par couche (les sous-réseaux pair $0 \pmod 4$ et impair $3 \pmod 8$ étant disjoints), mais la citation exacte pour ZnS est `F32` (déjà vérifié en V2 au Lot 1).
- **R2-4 (Fenêtre du scanner `harm.py` dans `F29`) :**
  Comme déjà documenté dans la section de correction de `F29/RESULT.md`, `harm.py` a enregistré des candidats dans $\sigma \in [1.5, 2.6]$ au lieu de $[1.55, 2.25]$, et `nacl` présente 18 zéros (10 dans la fenêtre stricte) contre l'estimation $\ge 20$ mentionnée entre parenthèses dans `PREREG.md`. Aucun des quatre verdicts `P0–P3` n'est affecté, et `F29` demeure au palier exploratoire X (flottant non certifié).
- **R2-5 (Indépendance des tirages `C1` dans `F35/E1/jessen.py`, ligne 63) :**
  Le commentaire de `C1` indique *« same seed »* entre `N = 20000` (`block = 500`) et `N = 50000` (`block = 200`), mais `rng.uniform(0, 2*pi, size=(kb, N+1))` tire des tableaux de largeurs différentes (`20001` vs `50001`), de sorte que `La` et `Lb` ne partagent pas les mêmes phases $\theta_p$ (alors que `La` réutilise les `K/4` premiers échantillons de `L`). La formule `3 * math.hypot(sa, sb)` utilisée à la ligne 65 est néanmoins statistiquement valide pour deux tirages indépendants.
- **R2-6 (Regex `^axiom ` dans `repro/lean_certify.sh` et avertissements Lean bénins) :**
  Dans `repro/lean_certify.sh` ligne 31, `grep -nE "^axiom "` ne détecterait pas un `  axiom` indenté à l'intérieur d'un `namespace` s'il n'était pas atteint par les `#print axioms` listés. Notre audit métaprogrammé `Lean.collectAxioms` inspecte toutes les constantes du `.olean` compilé et garantit `0` axiome utilisateur dans les 16 modules + `AP0076d`. Par ailleurs, `Q5.lean` émet 26 avertissements bénins de dépréciation Mathlib (`if_pos`/`if_neg`/`Set.mem_setOf_eq`) et `TwoLayer.lean` un avertissement de variable inutilisée (`h₂` ligne 152), sans impact logique.

---

## 5. Ce que ce rapport ne montre pas

1. **Un rejeu (et même une réimplémentation du vérificateur) ne prouve pas la puissance statistique d'un pré-enregistrement :** dans `F40` / `F40-a1`, la fenêtre hors échantillon ne contient qu'un seul zéro (`B14`), et le contrôle `C2b` a été redéfini par addendum (`prereg/F40-a1`) après l'échec de conception de `C2`, sans témoin négatif dédié dans `f40_c2b.py`. De même, dans `F18e`, la grille $\varphi > \pi/2$ provenait d'une exploration flottante post-`F18d` (explicitement déclarée *« Not a blind test »* dans `PREREG.md`).
2. **Fenêtres partielles clairement délimitées :** pour `F35`, notre rejeu Monte Carlo a été exécuté à `K = 20 000` (1/10 de `K = 200 000`), d'où le verdict `confirmé partiel` ; pour `F40`, nous avons recalculé de zéro en Arb 1000 bits l'intégralité de la bande contenant le zéro (`B14`, `258` pièces), le bord `H4` (`38` pièces) et **100 % des `802` pièces de `G13` pour `F40-a1` (`C2b`)**, mais les autres bords des 9 bandes vides de `F40` ont été audités à partir de `align_checkpoint.json` (`confirmé partiel` sur le recensement complet `F40`, `confirmé` sur `F40-a1` `C2b`).
3. **Portée exacte des théorèmes Lean :** les modules Lean vérifiés ne portent que sur leurs énoncés mathématiques précis (modèle jouet à deux couches dans `TwoLayer.lean`, borne `arctan` jusqu'à `1.136` dans `Q5.lean`, séparation convexe abstraite dans `ArgCriterion.lean`), sans couvrir la blende en dessous de `2.200`, ni la fluorite dans `F38`, ni aucune interprétation physique.

---

**Signature :**
*Vérification V2 réalisée par Google Gemini (via Antigravity) sur machine virtuelle Linux isolée (`x86_64`, `Intel Xeon @ 2.30GHz`, 4 vCPUs, 15 GiB RAM) le 2026-12-21 (05:58Z–07:56Z), assistance IA déclarée. Aucun palier promu.*
