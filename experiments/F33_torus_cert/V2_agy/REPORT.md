# Vérification V2 indépendante — F33 (`experiments/F33_torus_cert`) et jonction F32 pour NaCl (`LL-56`)

## Tableau récapitulatif

| Cible | Verdict V2 | Fenêtre exécutée | Durée | Commit / tags | Sortie (SHA-256) |
|---|---|---|---|---|---|
| **F33 NaCl `[2.24, 2.29]`** (5 bandes, `56 482` feuilles) + `2.240` (`15 064` feuilles) | **`confirmé`** *(ensemble F33 : `accept_with_notes`, cf. D2–D7)* | **100 % feuille par feuille** (6/6 certificats NaCl, `71 546` feuilles, Arb 256 bits) | `10,7 s` (5 bandes + `2.240`) | `aecf7a6` / `prereg/F33`, `prereg/F33-a1`, `result/F33` | `blind_v2_results_0_2pi.json` (`5c4b9481510b…`) |
| **F32 NaCl dominance en `2.2900`** (jonction $\operatorname{Re} s \ge 2{,}29$) | **`confirmé`** | Exact $N=20\,000$ + C1 à $2N=40\,000$ (Arb 256 bits + `mpmath` 50 déc.) | `10,9 s` (Arb) / `51,4 s` (`mpmath`) | `aecf7a6` / `prereg/F32`, `prereg/F32-a1` | `mpmath_crosscheck.txt` |
| **Chaîne NaCl sans trou `[2.065, +∞)`** (`PC1A ∪ F33 ∪ F32`, `LL-56` / VR-31 D4) | **`confirmé`** *(ferme VR-31 D4)* | `[2.065, 2.240]` (VR-31) $\cup$ `[2.24, 2.29]` (ici) $\cup$ `[2.29, +∞)` (ici) | — | `aecf7a6` (`v3.20.0`) | — |
| **F33 `col` bandes `[2.48, 2.53]`** (5 bandes, `116 700` feuilles) | **`confirmé`** *(bandes `[2.48, 2.53]` seules)* | **100 % feuille par feuille** (5/5 certificats `col`, `116 700` feuilles, Arb 256 bits) | `22,6 s` | `aecf7a6` / `result/F33` | `blind_v2_results_0_2pi.json` (`5c4b9481510b…`) |
| **F33 `col` demi-plan `Re s ≥ 2.48`** (jonction `2.530` ↔ F32 `2.531`) | **`écart` (D1)** | Vérification dominance `col` à `2.5300`, `2.5305`, `2.5310` (`mpmath` 50 déc.) | — | `aecf7a6` / `result/F33` | `mpmath_crosscheck.txt` |
| **Porte des 8 mutants hostiles (`M1..M8`)** | **`écart` sur `E1/check_cert.py` (D2–D4)** ; **9/9 OK sur vérificateur V2** | 1 témoin sain (`M0`) + 8 mutants hostiles (`M1..M8`) | `~15 s` | `aecf7a6` | `mutants_both.txt` |

> **Verdict global V2 :** **`accept_with_notes`** pour le demi-plan NaCl $\operatorname{Re} s \ge 2{,}24$ (et la chaîne continue $[2{,}065\,;\,+\infty)$ qui ferme le constat **D4** de VR-31 / `LL-56`) ainsi que pour les 5 bandes `col` $[2{,}48\,;\,2{,}53]$ ; **`écart` (D1)** pour l'affirmation de demi-plan `col` $\operatorname{Re} s \ge 2{,}48$ en raison d'un trou non certifié $(2{,}530\,;\,2{,}53078\dots)$ entre F33 et F32. **Aucun palier épistémique n'est promu (`H-TIER`).**

---

## 1. Machine, modèle et chronologie aveugle

- **Vérificateur (assistance IA déclarée) :** Antigravity (`agy`), modèle Gemini (famille Google), distinct de la famille productrice (Claude Sonnet 5.5).
- **Machine :** `devbox` (`Linux 6.18.65 x86_64`, 4 vCPU, 15 GiB RAM).
- **Outils :** Python `3.12.16` (`-I`), `python-flint 0.9.0` (Arb, `prec = 256` bits > `200` bits producteur), `mpmath 1.4.1` (`dps = 50`), `rustc 1.100.0`.
- **Dépôt et révision :** `xaviercallens/SocrateAI-Scientific-FrustratedOptimality`, `origin/main @ aecf7a647405f2a39ace52ce4cd66673b0dcee75` (`v3.20.0`), branche de livraison `agora/agy/v2-f33-nacl-strip-crosscheck`.
- **Intégrité amont :**
  - `SHA256SUMS` : **43/43 fichiers** de `experiments/F32_dominance/` et `experiments/F33_torus_cert/` vérifiés `OK` (`sha256sum -c`).
  - Ancestralité git vérifiée : `prereg/F32` (`5daee58`, `2026-12-19 08:48+01`) $\prec$ `prereg/F32-a1` (`80afd14`, `08:51+01`) ; `prereg/F33` (`da99b0e`, `09:34+01`) $\prec$ `prereg/F33-a1` (`b6190f1`, `09:39+01`) $\prec$ `result/F33` (`2bbc279`, `09:41+01`).
- **Chronologie UTC de l'ordre aveugle :**
  1. `08:19:04Z` — Lecture **uniquement** de `F33_torus_cert/PREREG.md`, `F32_dominance/PREREG.md`, `F31_existence/bohr.py` (définition des matériaux) et de notre propre rapport `SIGMA_STAR_PC/V2_agy_1A/REPORT.md` ; vérification des tags git et de `SHA256SUMS`. Aucune ouverture de `check_cert.py`, `RESULT.md` ni `run*_output.txt`.
  2. `08:21:34Z–08:22:24Z` — Exécution aveugle #1 (`v2_f33_independent_checker.py`, domaine littéral `[-π, π]^d` de `PREREG.md` ligne 5) : échec sur 24–40 feuilles grossières par bande (`blind_v2_output_minuspi_pi.txt`), révélant par la géométrie des profondeurs que les arbres encodent en réalité **`[0, 2π]^d`** (constat **D5**).
  3. `08:22:21Z–08:23:16Z` — Exécution aveugle du contrôle indépendant en **seconde bibliothèque (`mpmath`, 50 déc.)** (`v2_f33_mpmath_crosscheck.py` → `mpmath_crosscheck.txt`), révélant en aveugle que `F32 col` échoue à `2.5300` et `2.5305` (constat **D1**).
  4. `08:23:44Z–08:24:35Z` — Exécution aveugle #2 (`v2_f33_independent_checker.py`, domaine `[0, 2π]^d`) sur **100 % des 11 certificats F33 + C6 + C3 + F32 NaCl**, figée dans `blind_v2_results_0_2pi.json` (`sha256 = 5c4b9481510b72bacc3fa7379e2cb5b18a0bd0b7bd83ecdb861e8901f426e910`) et `blind_v2_output_0_2pi.txt`.
  5. `08:24:19Z–08:25:06Z` — Mutants `M0..M8` sur le vérificateur V2 (`9/9 OK`) + balayage de cohérence non certifiant de $Z_{\mathrm{NaCl}}$ sur $[2{,}24\,;\,2{,}29] \times [0\,;\,500]$ (`12 006` points, $\min|Z| = 2{,}264111$).
  6. `08:25:14Z` — **Ouverture seulement après gel** de `F33_torus_cert/E1/check_cert.py`, `RESULT.md`, `run1_output.txt`, `run2_output.txt`, `run_all.sh`, `run2.sh`, `F32_dominance/RESULT.md`, `F32_dominance/VERIFY.md` et `F32_dominance/E2_exact/`.
  7. `08:25:40Z–08:26:18Z` — Exécution des 8 mutants hostiles sur `E1/check_cert.py` (`mutants_both.txt`) et test diagnostique de `cert_col_2.525.json` sur `[2.52, 2.531]`.

*(Divulgation honnête sur l'aveuglement : les titres de commits sur `main` et `LL-56` mentionnaient déjà le périmètre `[2.24, 2.29]` et `2.2900` ; aucun chiffre de marge, aucun compte de feuilles, aucun code de `check_cert.py` ni `RESULT.md` n'avait été ouvert avant le gel de `08:24:35Z`.)*

---

## 2. Vérification mathématique de la méthode (de zéro)

1. **Coefficients entiers exacts :** réénumérés en arithmétique entière pure Python sur $\mathbb{Z}^3 \setminus \{0\}$ (`compute_r3_and_coefs`) avec vérification indépendante de la parité $a_{\mathrm{NaCl}}(n) = (-1)^n r_3(n)$, du théorème des trois carrés de Legendre ($r_3(n)=0 \iff n=4^k(8m+7)$) sur tout $1 \le n \le 40\,000$, et des valeurs classiques $r_3(1..10)$.
2. **Borne de queue $\mathbb{Z}^3$ (`T(σ, N)`) :** démontrée indépendamment par comparaison aux cubes unitaires ouverts disjoints $Q_v = v + (-1/2, 1/2)^3 \subset \{|x| > R - \sqrt{3}/2\}$ ($R = \sqrt{N} > \sqrt{3}/2$). Pour tout $x \in Q_v$ avec $|v| > R$, $|x|/|v| \le 1 + \frac{\sqrt{3}}{2R} < \frac{R}{R - \sqrt{3}/2}$, d'où pour tout $\sigma > 3/2$ :
   $$\sum_{|v|^2 > N} |v|^{-2\sigma} \le \left(\frac{R}{R - \sqrt{3}/2}\right)^{2\sigma} \frac{4\pi (R - \sqrt{3}/2)^{3 - 2\sigma}}{2\sigma - 3}.$$
   Contrôle C1 en Arb 256 bits à $\sigma = 2{,}2$ :
   - $N = 4000$ : $T(2{,}2, 4000) = 0{,}029266428595\dots > \sum_{4000<n\le 8000} r_3(n)n^{-2{,}2} = 0{,}010387182055\dots$ (**PASS**).
   - $N = 20000$ : $T(2{,}2, 20000) = 0{,}009074722488\dots > \sum_{20000<n\le 40000} r_3(n)n^{-2{,}2} = 0{,}003366405011\dots$ (**PASS**).
3. **Inégalité de feuille sur la bande $\sigma \in [s_1, s_2]$ :** pour $\theta \in B = \prod_j [c_j - h_j, c_j + h_j]$ et $w_n = a(n) n^{-[s_1, s_2]}$ (boule Arb couvrant tout l'intervalle), $|e^{-iK(n)\cdot\theta} - e^{-iK(n)\cdot c}| \le \sum_j K_j(n) h_j$, d'où
   $$|Z(\sigma + it)| \ge \left|\sum_{n\le M} w_n e^{-iK(n)\cdot c}\right| - \sum_{n\le M} |w_n|\sum_j K_j(n) h_j - \sum_{M<n\le N} |a(n)| n^{-s_1} - T(s_1, N).$$
4. **Partition exacte du tore (`verify_exact_binary_partition`) :** au lieu du test insuffisant `kraft == 1 and prefix_free`, notre vérificateur reconstruit l'**arbre binaire complet de découpe d'axes** et vérifie à chaque nœud interne qu'un **unique axe** `a ∈ {0..d-1}` est découpé en ses **deux enfants** `2a` et `2a+1`, avec somme de Kraft rationnelle exacte $= 1$ et `n_internal == n_leaves - 1`. Les **11/11 certificats archivés** vérifient cette partition exacte sur $[0, 2\pi]^d$.

---

## 3. Comparaison ligne à ligne (chiffres aveugles V2 vs producteur)

### 3.1. NaCl — 5 bandes `[2.24, 2.29]` + témoins `2.240`, `C6`, `C3` (`M=30, N=4000, d=10`)

| Bande / Contrôle | Certificat (`SHA-256[:12]`) | Feuilles (prof. max) | Partition exacte V2 | `slack` Arb 256b = `mpmath` 50d | **V2 aveugle `worst_lo`** | Producteur (`run2_output.txt`) | Écart / Note |
|---|---|---|---|---|---|---|---|
| **`[2.24, 2.25]`** | `cert_nacl_2.245.json` (`52456b541b26`) | `21 540` (`22`) | **EXACT** (`0` échec) | `0.662246568619217620` | **`0.106191477158235`** | `0.106191` | **Accord 6/6 chiffres** |
| **`[2.25, 2.26]`** | `cert_nacl_2.255.json` (`8988e100b3d3`) | `14 532` (`21`) | **EXACT** (`0` échec) | `0.631189244357964267` | **`0.115632305114443`** | `0.115632` | **Accord 6/6 chiffres** |
| **`[2.26, 2.27]`** | `cert_nacl_2.265.json` (`58a096edaf00`) | `9 516` (`20`) | **EXACT** (`0` échec) | `0.601697567333281584` | **`0.115136670923209`** | `0.115137` | Accord *(prod. arrondi au plus près `+3.3e-7`, D6)* |
| **`[2.27, 2.28]`** | `cert_nacl_2.275.json` (`8fa583ef16b4`) | `6 382` (`20`) | **EXACT** (`0` échec) | `0.573685182406203358` | **`0.117753814560889`** | `0.117754` | Accord *(prod. arrondi `+1.9e-7`, D6)* |
| **`[2.28, 2.29]`** | `cert_nacl_2.285.json` (`ffedc4159d79`) | `4 512` (`18`) | **EXACT** (`0` échec) | `0.547071032997630214` | **`0.121317831812782`** | `0.121318` | Accord *(prod. arrondi `+1.7e-7`, D6)* |
| `2.240` pt `[2.24, 2.24]` | `cert_nacl_2.240.json` (`2426472a7365`) | `15 064` (`21`) | **EXACT** (`0` échec) | `0.662246568619217620` | **`0.050061679343298`** | *(non dans `run2`)* | Certifié ; `min_center_ZM = 2.1831` |
| **C6** pt `[2.24, 2.24]` | `cert_nacl_2.245.json` | `21 540` | **EXACT** (`0` échec) | `0.662246568619217620` | **`0.140640514362971`** | *(omis, D7)* | **C6 confirmé par V2** |
| **C3** planté `a(1)=0` | `cert_nacl_2.245.json` `[2.24, 2.25]` | `21 540` | **REJETÉ** (`1 660` échecs) | `0.662246568619217620` | **`-5.60366888759813`** | `-1.102040` *(break 1re feuille)* | **C3 confirmé** (prod. s'arrête à la 1re feuille) |

- **Sondage de cohérence interne des boîtes :** `0 / 1 000` violations (20 boîtes dont la pire × 10 points aléatoires par bande, évalués sans factorisation).
- **Balayage direct de $Z_{\mathrm{NaCl}}(\sigma + it)$ (non certifiant) :** `12 006` points ($N=4000$, $\sigma \in \{2{,}24..2{,}29\}$, $t \in [0, 500]$ pas `0.25`) : $\min|Z_{\mathrm{NaCl}}| = 2{,}264111$ en $(\sigma=2{,}24, t=380{,}75)$.

### 3.2. Jonction F32 NaCl en `σ = 2.2900` et chaîne complète `[2.065, +∞)`

- **Arb 256 bits (`v2_f33_independent_checker.py`, $N=20\,000$ exact entier) :**
  - `margin(2.2900)` = **`+0.00462314594636158 > 0`** (certifié `True`) ;
  - seuil exact sur $N=20\,000$ : $\sigma_{\mathrm{dom}} = 2{,}289529233005 < 2{,}2900$ (grille `0.0005` → `2.2900`) ;
  - cohérent avec `F32_dominance/E2_exact/output.txt` (`nacl 2.29 [0.0046231 +/- 4.60e-8] True`).
- **Seconde bibliothèque (`mpmath`, 50 déc.) :** `rest = 5.9920718502368659322`, `T(2.29, 20000) = 0.0033050038167724869415`, `margin = 0.0046231459463615808597`, exact $\sigma_{\mathrm{dom}} = 2{,}28952923300493347$ — **accord 15/15 chiffres** avec Arb 256 bits.
- **Monotonie de la dominance :** pour tout $\sigma \ge 2{,}29$, $\sum_{n \ge 2} |a(n)| n^{-\sigma}$ est strictement décroissante en $\sigma$ tandis que $|a(1)| 1^{-\sigma} = 6$ est constant, donc $Z_{\mathrm{NaCl}}(\sigma + it) \ne 0$ sur tout le demi-plan $\operatorname{Re} s \ge 2{,}29$.
- **Chaîne NaCl sans trou (`LL-56` / fermeture de VR-31 D4) :**
  $$[2{,}065\,;\,2{,}240]\text{ (PC1A, VR-31)} \;\cup\; [2{,}24\,;\,2{,}29]\text{ (F33, 56 482/56 482 feuilles ici)} \;\cup\; [2{,}29\,;\,+\infty)\text{ (F32, Arb 256b + mpmath 50d ici)} = [2{,}065\,;\,+\infty).$$

### 3.3. `col` — 5 bandes `[2.48, 2.53]` (`M=40, N=20000, d=12`) et écart de jonction D1

| Bande | Certificat (`SHA-256[:12]`) | Feuilles (prof. max) | Partition exacte V2 | **V2 aveugle `worst_lo`** | Producteur (`run1` / `run2`) | Note |
|---|---|---|---|---|---|---|
| `[2.48, 2.49]` | `cert_col_2.485.json` (`28723908f214`) | `57 062` (`27`) | **EXACT** (`0` échec) | **`0.0283273444948618`** | `True`, `[+/- 0.0526]` (`run1`) | 1re borne numérique exacte |
| `[2.49, 2.50]` | `cert_col_2.495.json` (`c224bb75c6a3`) | `30 280` (`26`) | **EXACT** (`0` échec) | **`0.0233888000446560`** | `True`, `[+/- 0.0432]` (`run1`) | 1re borne numérique exacte |
| `[2.50, 2.51]` | `cert_col_2.505.json` (`401f4c7315a3`) | `16 022` (`25`) | **EXACT** (`0` échec) | **`0.0283258830201777`** | `True`, `[+/- 0.0527]` (`run1`) | 1re borne numérique exacte |
| `[2.51, 2.52]` | `cert_col_2.515.json` (`497769faa602`) | `8 272` (`24`) | **EXACT** (`0` échec) | **`0.0223073539203028`** | `True`, `[0.03 +/- 8.14e-3]` (`run1`) | 1re borne numérique exacte |
| `[2.52, 2.53]` | `cert_col_2.525.json` (`612fa5930cdc`) | `5 064` (`22`) | **EXACT** (`0` échec) | **`0.0228046525899457`** | `0.022805` (`run2`) | **Accord 6/6 chiffres** |

- **Sondage interne des boîtes `col` :** `0 / 1 000` violations.
- **ÉCART D1 sur la jonction `col` (`2.530` vs `2.531`) :** en `mpmath` 50 décimales (entiers exacts, $a_{\mathrm{col}}(1) = -2$, $N=20\,000$), la marge de dominance F32 vaut :
  - $\sigma = 2{,}5300$ : **`-0.00222870691442071 < 0`** (NON dominant) ;
  - $\sigma = 2{,}5305$ : **`-0.00080293613055568 < 0`** (NON dominant) ;
  - $\sigma = 2{,}5310$ : **`+0.00062138068333438 > 0`** (dominant, confirmant F32 `2.5310`).
  Or `run_all.sh` et `run2.sh` s'arrêtent à `[2.52, 2.53]`. Le demi-plan `col` $\operatorname{Re} s \ge 2{,}48$ annoncé dans `RESULT.md` laisse donc **`(2.530, 2.53078…)` non certifié** ! *(Note diagnostique : le certificat existant `cert_col_2.525.json` testé sur `[2.52, 2.531]` passe chez V2 avec `0` échec et `worst_lo = 0.0215972093732855` ; un addendum du producteur rejouant `[2.52, 2.531]` fermerait ce trou sans régénérer l'arbre.)*

---

## 4. Mutants hostiles (`M0..M8`) — V2 indépendant vs `E1/check_cert.py`

| Cas | Description | Attendu | V2 indépendant | Producteur `E1/check_cert.py` | Verdict porte |
|---|---|---|---|---|---|
| `M0` | Témoin sain (`cert_nacl_2.285`, `[2.28, 2.29]`) | certifié | `True` (`+0.121318`) | `rc=0`, `STRIP_CERTIFIED: pass` | OK / OK |
| `M1` | `drop_leaf` (1 feuille supprimée) | rejeté | `False` (`incomplete_internal_node`) | `rc=2`, `C1_complete_tree FAIL` | OK / OK |
| `M2` | `duplicate_leaf` (1 feuille dupliquée) | rejeté | `False` (`duplicate_or_prefix`) | `rc=2`, `C1_complete_tree FAIL` | OK / OK |
| `M3` | `prefix_collision` (feuille tronquée en préfixe) | rejeté | `False` (`prefix_collision`) | `rc=2`, `C1_complete_tree FAIL` | OK / OK |
| **`M4`** | **`mixed_axis_overlap_kraft1`** (paire sœur remplacée par un autre axe dans la zone sûre : **sans préfixe ET Kraft = 1**, mais **trou réel sur le tore** !) | **rejeté** | **`False` (`mixed_split_axis`)** | **`rc=0`, `STRIP_CERTIFIED: pass` (SURVIT !)** | **OK / ÉCHEC (D2 / LL-33)** |
| `M5` | `plant_zero_a1` (`a(1)=0` sur `[2.24, 2.25]`) | rejeté | `False` (`1 660` échecs) | `rc=0`, `C3_planted_zero: pass` | OK / OK |
| `M6` | `shift_strip_below_2.20` (`[2.20, 2.21]`) | rejeté | `False` (`4 502` échecs) | `rc=2`, `STRIP_CERTIFIED: FAIL` | OK / OK |
| **`M7`** | **`oob_axis_step`** (étape `= 2*dim`) | **rejeté (`C1`)** | **`False` (`invalid_step`)** | **`rc=1`, `IndexError` non capturé** | **OK / PLANTAGE (D4 / LL-54)** |
| **`M8`** | **`material_mismatch`** (`material="col"` dans JSON passé comme `nacl`) | **rejeté** | **`False` (`material_mismatch`)** | **`rc=0`, `STRIP_CERTIFIED: pass` (SURVIT !)** | **OK / ÉCHEC (D3)** |

---

## 5. Écarts et défauts classés (`D1` à `D7`)

- **D1 [MODÉRÉ — nouveau, `col` uniquement] :** trou non certifié `(2.530, 2.53078…)` entre la bande haute `col` F33 (`[2.52, 2.53]`) et la dominance F32 (`2.5310`). **N'affecte pas NaCl** (où F32 est certifiée dès `2.289529 < 2.2900`).
- **D2 [MODÉRÉ — connu LL-33, encore non corrigé dans `E1/check_cert.py`] :** `E1/check_cert.py` laisse passer `M4_mixed_axis_overlap_kraft1` (`rc=0`). L'addendum de `RESULT.md` (LL-33) et notre vérification indépendante sur les 11 certificats prouvent cependant que les 11 arbres archivés sont bien des partitions binaires exactes.
- **D3 [MINEUR — nouveau] :** `E1/check_cert.py` ne vérifie pas `cert["material"] == mat` (`M8` survit avec `rc=0`).
- **D4 [MINEUR — nouveau] :** `E1/check_cert.py` plante avec `IndexError` (`rc=1`) sur `M7` (étape hors bornes) au lieu d'un échec nommé `C1` (`rc=2`, règle `LL-54`).
- **D5 [MINEUR — nouveau, divergence `PREREG.md` vs code] :** `PREREG.md` ligne 5 énonce le domaine `[-π, π]^d`, tandis que les arbres Rust et `E1/check_cert.py` ligne 62 utilisent `[0, 2π]^d`. Mathématiquement équivalent comme domaine fondamental de $\mathbb{T}^d$, mais une réimplémentation aveugle littérale de `PREREG.md` échoue sur les 11 certificats (`blind_v2_output_minuspi_pi.txt`).
- **D6 [MINEUR — nouveau] :** `E1/check_cert.py` ligne 73 formate `worst_lower_endpoint` avec `:.6f` (arrondi au plus près, majorant jusqu'à `+3.3e-7` sur l'affichage des bandes `2.26`, `2.27`, `2.28`, `col 2.52`), et ne teste pas `s1 <= s2` en entrée CLI.
- **D7 [DIVULGUÉ dans `RESULT.md`] :** Addendum 1 post hoc (`prereg/F33-a1` : `pad` NaCl `0.05 → 0.20` + bug `--plant` corrigé) ; C5 et C6 omis dans les logs producteur (C6 maintenant exécuté et confirmé ici).

---

## 6. Ce que ce rapport ne montre pas

1. Un rejeu certifié ne prouve pas que les paramètres du `PREREG` (et l'addendum 1 post hoc) étaient posés sans information préalable : `PREREG.md` divulgue que l'exploration flottante F31 avait déjà inspecté NaCl à `2.2` et `col` à `2.5`.
2. L'échantillonnage de $Z_{\mathrm{NaCl}}$ sur `12 006` points et le sondage interne de `2 000` points dans les boîtes ne certifient rien par eux-mêmes (seuls les encadrements Arb 256 bits sur l'intégralité des feuilles et la preuve analytique de queue certifient).
3. Les matériaux F32 autres que NaCl et `col` (`pent2`, `tri3`, `pent`, `cscl`, `zns`) n'ont pas été réévalués dans ce lot.
4. Les certificats ne concernent que l'absence de zéros de $Z_{\mathrm{NaCl}}(s)$ sur $\operatorname{Re} s \ge 2{,}24$ (et $\operatorname{Re} s \ge 2{,}065$ combiné à PC1A) ; ils ne prouvent aucun énoncé physique ni aucune localisation de zéros sous $2{,}065$.

---

## 7. Fichiers livrés (`experiments/F33_torus_cert/V2_agy/`)

- `REPORT.md` — le présent rapport ;
- `v2_f33_independent_checker.py` — vérificateur Arb 256 bits autonome (réécrit de zéro, partition binaire exacte, coefficients entiers exacts) ;
- `v2_f33_mpmath_crosscheck.py` — second contrôle indépendant en `mpmath` 50 décimales ;
- `v2_f33_mutants.py` — banc de 8 mutants hostiles (`M1..M8`) + témoin sain (`M0`) ;
- `blind_v2_output_minuspi_pi.txt`, `blind_v2_output_0_2pi.txt`, `blind_v2_results_0_2pi.json`, `mpmath_crosscheck.txt`, `mutants_both.txt` — sorties brutes horodatées ;
- `SHA256SUMS.txt` — empreintes SHA-256 de tous les fichiers du dossier.

---

*Vérification V2 réalisée par Antigravity (`agy`, Gemini) sur `devbox`, assistance IA déclarée. Aucun palier promu.*
