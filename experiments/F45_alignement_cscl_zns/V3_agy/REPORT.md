# V3 — Vérification croisée indépendante : F45 étage B (relance fine `f45b_fine.py`)

- **Consigne :** `program/CONSIGNE_AGY_V3_2026-12-23.md` §1 (commit de départ `main` = `69916b7f4b1b3fe79fccc5e61b0cdb419711f0a5`, `SHA256SUMS` : 0 écart).
- **Vérificateur :** Antigravity / Gemini (Google), autre famille de modèle et autre machine (`Linux devbox 6.18.65 x86_64`, **4 vCPUs** < 6 cœurs → exécution strictement séquentielle `nice -n 19`, 15 GiB RAM), `Python 3.12.16 -I`, `python-flint 0.9.0`, `mpmath 1.4.1`.
- **Ordre aveugle (heures UTC, 23 déc. 2026) :**
  - `10:05:41Z` : lecture des seuls `PREREG.md`, `ADDENDUM_2026-12-22_stageB.md`, `ADDENDUM_2026-12-22_stageB_fine.md`, `B/TAIL_BOUNDS.md`, `B/f45b_fine.py`, `X/x_output.txt`.
  - `10:06:59Z – 10:07:10Z` : audit `TAIL_BOUNDS.md`, mutants constantes ÷10, majorant de Cauchy (`01_tail_cauchy_mutants_bench.log`).
  - `10:12:48Z – 10:17:55Z` : contrôles indépendants (MMP, `mpmath`, zéro planté), **20/20 boîtes**, et resserrement bord de bande (`02_indep_controls_and_boxes.log`, `03_indep_boxes.json`).
  - `10:18:17Z – 10:47:41Z` : **recomptage indépendant complet (100 %) de ZnS** `[1,55 ; 2,20] × [200 ; 360]` (`04_indep_zns_boundary.log`, `02_indep_zns.jsonl`).
  - `10:48:02Z – 11:15:26Z` : **recomptage indépendant de 3 sous-rectangles complets de CsCl** (`[200, 260]`, `[260, 296]`, `[480, 500]` jusqu'au bord supérieur `t = 500`, `05_indep_cscl_subrects.log`).
  - `11:15:44Z` : **levée de l'aveugle** — rejeu de `join` sur copie de `B/out_fine/`, lecture de `B/out_fine/f45b_results.json`, `timeline.txt`, `RESULT.md`, et contrôle des dates git (`06_join_replay_and_dates.log`).
- **Statut épistémique :** **Aucun palier promu** (seul Xav pose les paliers). Aucun `PREREG*`, `ADDENDUM*` ni script producteur modifié.

---

## Tableau de verdicts V3 (Priorité 1)

| Volet | Verdict V3 | Portion couverte / résultat | Durée | Commit / SHA-256 clé |
|---|---|---|---|---|
| **§1.1 Bornes de queue (`TAIL_BOUNDS.md`) & mutants ÷10** | **`confirmé`** *(avec 1 note d'audit)* | Toutes constantes (`C1`, `a1`, `C2`) et queues de Taylor redémontrées ; `C1/10`, `C2/10`, `a1×10` attrapés par `tail_constants_*` (`rc=2`) ; `a1/10` attrapé par `AssertionError` (`rc=1`). **Note :** `(t1+t2)/10` dans `lam_coeffs` survit à `selftest` (`rc=0`). | 11 s | `f45b_fine.py` `8da63d39…` |
| **§1.2 Majorant de Cauchy `M = ζ_{Z³}(1,51)`** | **`confirmé`** | `|a_X(n)| ≤ r_3(n)` prouvé + vérifié `n ≤ 5000` ; `ζ_{Z³}(1,51) = 632,1435436487 < 632,14354365` (Arb + `mpmath`) ; bord gauche `1,55 − 0,04 = 1,51` exact ; 20 boîtes `min ≥ 1,524846 > 1,51`. | (inclus) | `M_DEC = 632.14354365` |
| **§1.3 Recomptage indépendant — ZnS** | **`confirmé`** | **100 %** de `W_ZnS = [1,55 ; 2,20] × [200 ; 360]` : `W = 11.00000000000 ± 1,32×10⁻¹²` (`1 054` pièces Chebyshev–Lobatto) + **11/11 boîtes** (`w = 1 ± ≤ 4,5×10⁻¹²`). | 29,6 min | `02_indep_zns.jsonl` |
| **§1.3 Recomptage indépendant — CsCl** | **`confirmé partiel`** (`38,7 %` frontière + `100 %` boîtes) | **9/9 boîtes** (`w = 1 ± ≤ 5,0×10⁻¹⁵`) + **3 sous-rectangles complets (`116/300` unités)** : `[200, 260]` → `0 ± 5,9e-13` ; `[260, 296]` → `2 ± 9,2e-14` ; `[480, 500]` (jusqu'à `t=500`) → `1 ± 2,9e-14`. Non couverts indépendamment sur le bord : `t ∈ [296, 480]` (`184` unités). | 28,0 min | `04_indep_cscl_*.jsonl` |
| **§1.4 Rejeu de `f45b_fine.py join`** | **`confirmé`** | Rejeu sur copie de `B/out_fine/` : **identique octet pour octet** (`diff` vide, `rc=0`, `47 236` pièces, `78,2` c·h). | < 1 s | `f45b_results.json` `6384d51d…` |
| **§1.5 Zéro de bord de bande `ZnS[10]`** | **`confirmé`** | Boîte resserrée demi-côté `0,0005` autour de `1,623104 + 359,3588 i` : `w = 1 ± 3,08×10⁻¹⁵`, `offset ∈ [0,0972048 ; 0,0973609]` (distance `> 0,00264` du bord `0,10`). `ZnS[2]` (`half=0,001`) : `[-0,09233 ; -0,09201]`. | 26 s | `03_indep_boxes.json` |
| **§1.6 Critère inchangé & antériorité** | **`confirmé`** | `diff f45b.py f45b_fine.py` : 2 lignes (`RHO_MAX`, `OUT`), critère `|w−n|<0,1` inchangé ; commit `4934eb5` (`19:37:57Z`) antérieur de 5 min au départ `19:43:12Z` (`timeline.txt`), fin `08:52:21Z`, commit `2271a78` (`09:28:05Z`). | < 1 s | `4934eb5` → `2271a78` |

---

## 1. Redémonstration des bornes de queue (`TAIL_BOUNDS.md`) et mutants ÷10 (§1.1)

Script : `v3_p1_bounds_and_bench.py`, journal : `01_tail_cauchy_mutants_bench.log`.

### 1.1 Vérification analytique et en Arb (300 bits)
Pour $v \ge 1$ réel ($q = e^{-\pi v} \le e^{-\pi} \approx 0{,}04321392 < 0{,}04322$) :
1. $\theta_3(v) - 1 = 2\sum_{n\ge 1} q^{n^2} \le \frac{2q}{1-q^3} \le 2{,}000162\,q \le 2{,}0002\,q \implies \theta_3(v) \le 1{,}086435 \le 1{,}08645$ (car $n^2 \ge 3n-2$ pour $n \ge 1$).
2. $\theta_4(v) = 1 - 2q + 2q^4 - \dots$ est alternée à termes décroissants $\implies 0{,}91357 < 1-2q \le \theta_4 < 1$, $0 \le 1-\theta_4 \le 2q$.
3. $\theta_3 - \theta_4 = 4\sum_{k\ge 0} q^{(2k+1)^2} \le \frac{4q}{1-q^8} \le 4{,}000001\,q \le 4{,}0001\,q$ (car $(2k+1)^2 \ge 8k+1$).
4. $\theta_3^3 - \theta_4^3 = (\theta_3-\theta_4)(\theta_3^2+\theta_3\theta_4+\theta_4^2) \le 4{,}0001 \cdot 3 \cdot 1{,}08645^2\,q \le 14{,}1641\,q \le \mathbf{14{,}2}\,e^{-\pi v}$ → **`C1(CsCl) = 14.2`, `a1 = π` validés**.
5. $\theta_2(v) = 2q^{1/4}\sum_{n\ge 0} q^{n(n+1)} \le \frac{2q^{1/4}}{1-q^2} \le 2{,}003742\,q^{1/4} \implies \theta_2^3 \le 8{,}04499\,e^{-3\pi v/4} \le \mathbf{8{,}05}\,e^{-3\pi v/4}$.
6. `G1(ZnS)` : $0 \le \frac12(\theta_3^3-\theta_4^3) + \frac12\theta_2^3 \le (7{,}0821\,e^{-\pi/4} + 4{,}0225)\,e^{-3\pi v/4} \le 7{,}2515\,e^{-3\pi v/4} \le \mathbf{7{,}3}\,e^{-3\pi v/4}$ → **`C1(ZnS) = 7.3`, `a1 = 3π/4` validés**.
7. `G2` ($w = 4t \ge 4$, $q_w = e^{-4\pi t} \le 3{,}4874\times 10^{-6}$) : $\theta_3(w)^3-1 \le 6{,}00005\,q_w \le 6{,}01\,q_w$, $1-\theta_4(w)^3 \le 6\,q_w$, $\theta_2(w)^3 \le 8{,}05\,e^{-3\pi t}$. Avec $e^{-4\pi t} \le e^{-\pi}e^{-3\pi t}$ : `C2(CsCl)` $\le 8{,}3043 \le \mathbf{8{,}4}$, `C2(ZnS)` $\le 4{,}2818 \le \mathbf{4{,}3}$ → **validés**.
8. **Queues de Taylor (`tail1_j`, `tail2_j`) :** pour $\sigma \ge 3/2$ et $v \ge T_c \ge 8$, $|(4v)^{-c} v^{1/2}| \le 4^{-3/2} = 1/8$. La concavité de $\phi(v) = j\ln\ln(4v)$ ($\phi'' \le 0$ sur $v > 1/4$) et $\psi(t) = e\ln t + j\ln\ln t$ ($\psi'' < 0$ sur $t > 1$) entraîne rigoureusement les deux majorants exponentiels dès que $a_1 > b$ et $3\pi > b_2$ (vérifiés par `assert > 1` dans le code). L'ajout symétrique `acb(sym(tail), sym(tail))` encadre rigoureusement parties réelle et imaginaire.

### 1.2 Banc de mutants (constante ÷10) contre `f45b_fine.py selftest`
| Mutant injecté dans `f45b_fine.py` | Code retour `selftest` | Résultat / où est-ce signalé ? |
|---|---:|---|
| Intact | `0` | Tous les contrôles passent. |
| `C1["cscl"]`: `14.2 → 1.42` (`÷10`) | **`2`** | **Attrapé :** `control tail_constants_cscl: FAIL`, `NO VERDICT`. |
| `C1["zns"]`: `7.3 → 0.73` (`÷10`) | **`2`** | **Attrapé :** `control tail_constants_zns: FAIL`, `NO VERDICT`. |
| `C2["cscl"]`: `8.4 → 0.84` (`÷10`) | **`2`** | **Attrapé :** `control tail_constants_cscl: FAIL`, `NO VERDICT`. |
| `C2["zns"]`: `4.3 → 0.43` (`÷10`) | **`2`** | **Attrapé :** `control tail_constants_zns: FAIL`, `NO VERDICT`. |
| `A1["cscl"]`: `1 → 1/10` (`÷10`, conservateur) | **`1`** | **Attrapé par `assert a1 - b > 1`** (`π/10 < 1`, `AssertionError`). |
| `A1["zns"]`: `3/4 → 3/40` (`÷10`, conservateur) | **`1`** | **Attrapé par `assert a1 - b > 1`** (`3π/40 < 1`, `AssertionError`). |
| `A1["cscl"]`: `1 → 10` (`×10`, non sûr) | **`2`** | **Attrapé :** `control tail_constants_cscl: FAIL`, `NO VERDICT`. |
| `A1["zns"]`: `3/4 → 30/4` (`×10`, non sûr) | **`2`** | **Attrapé :** `control tail_constants_zns: FAIL`, `NO VERDICT`. |
| `tail = (t1 + t2) / 10` dans `lam_coeffs` | **`0` (SURVIT)** | **Non détecté par `selftest` :** à `T_c ≥ 30`, `t1 + t2 ~ 10⁻⁵⁰` est inférieur à la tolérance d'intégrale ; la formule de queue elle-même n'est protégée que par la preuve écrite et notre certifieur indépendant. |

---

## 2. Majorant de Cauchy `M = ζ_{Z³}(1,51)` (§1.2)

- **Validité sur CsCl et ZnS :** dans les coordonnées entières utilisées (`CsCl` : `×2`, tout-pair `+1`, tout-impair `-1` ; `ZnS` : `×4`, sous-réseau pair `D3` `+1`, translaté `+(1,1,1)` `-1`), chaque point $x \in \mathbb{Z}^3 \setminus \{0\}$ porte **au plus une charge** avec $|q(x)| \le 1$. Donc $|a_X(n)| \le r_3(n)$ pour tout $n \ge 1$ (également vérifié exhaustivement sur $1 \le n \le 5000$ : $\max |a_X(n)|/r_3(n) = 1{,}0000$). Pour tout $s$ de $\mathrm{Re}\,s \ge 1{,}51$, $|Z_X(s)| \le \sum_{n\ge 1} r_3(n) n^{-1,51} = \zeta_{\mathbb{Z}^3}(1,51)$.
- **Valeur numérique indépendante :**
  - Arb (300 bits) : $\zeta_{\mathbb{Z}^3}(1,51) = [632{,}14354364870 \pm 1{,}14\times 10^{-12}] < 632{,}14354365 = M_{\mathrm{DEC}}$.
  - `mpmath` (45 décimales) : `632.1435436487 < 632.14354365`.
- **Tous les disques $|s - c| \le R_0 = 0{,}04$ restent dans $\mathrm{Re}\,s \ge 1{,}51$ :**
  - Bord gauche $\sigma = 1{,}55$ : $\mathrm{Re}(s) \ge 1{,}55 - 0{,}04 = 1{,}5100$ (atteint exactement au bord gauche de chaque disque, où la série converge absolument).
  - 11 boîtes ZnS : $\min(s_0 - 0{,}01 - 0{,}04) = 1{,}574846 - 0{,}05 = 1{,}524846 > 1{,}51$.
  - 9 boîtes CsCl : $\min(s_0 - 0{,}01 - 0{,}04) = 1{,}684182 - 0{,}05 = 1{,}634182 > 1{,}51$.

---

## 3. Recomptage indépendant avec notre propre certifieur (§1.3 & §1.5)

Script indépendant : `v3_independent_f45_cert.py` (zéro code importé de `B/f45b*.py`).
**Indépendance algorithmique :**
- Aucun calcul d'intégrales de dérivées de Taylor d'ordre 24 (`lam_coeffs`, `acb_series`).
- Changement de variable $v = e^u, t = e^u$ (supprimant la singularité logarithmique en $v = 0$) avec évaluations pures $j = 0$ et mémoïsation exacte de $G_1(v)$ et $G_2(t)$.
- Interpolation de **Chebyshev–Lobatto de degré $D = 10$** + reste de **Cauchy–Hermite** + **théorème du demi-plan** sur 16 sous-intervalles de $[-1, 1]$ (zéro erreur de troncature dans l'enroulement).
- Pour disposer de disques analytiques de rayon $R = 0{,}60$ jusqu'à $\sigma_{\mathrm{lo}} = 0{,}95$ le long du bord gauche $\sigma = 1{,}55$, majorant $|Z_X(s)| \le M(\sigma_{\mathrm{lo}}, T)$ prouvé par le **principe du maximum** sur le rectangle compact $[-0{,}05 ; 1{,}55] \times [t_* - 60 ; t_* + 60]$ via l'équation fonctionnelle exacte $Z_X(s) = 4^{-s}\pi^{2s-3/2}\frac{\Gamma(3/2-s)}{\Gamma(s)}\widetilde{Z}_X(3/2-s)$, avec **chaque bord certifié en Arb** (`max_tb_F ≤ 2,3×10⁻¹³⁶ ≪ 1`).
- Contrôles internes passés : `mpmath` pur vs `IndepArb` sur 4 points jusqu'à `t = 450` (`|diff| = 0,00e+00` sur les 4) ; contrôle zéro planté à haut `t` (`ZnS 1,80 + 220i`) : `w_Z = [± 5,19e-15]`, `w_g = [1,00000000000 ± 9,03e-15]`.

### Comparaison ligne à ligne (nos chiffres aveugles vs `B/out_fine/f45b_results.json` lu après)

| Région / boîte | Notre certifieur indépendant (V3, aveugle) | Producteur `f45b_fine.py` (`B/out_fine/`) | Accord |
|---|---|---|---|
| **Bord complet `W_ZnS` `[1,55 ; 2,20] × [200 ; 360]`** | **`[11.00000000000 ± 1,32×10⁻¹²]`** (`1 054` pcs, `28,4 min`) | `[11.0000000 ± 1,11×10⁻⁸]` (`78,2` c·h tot.) | **EXACT (11)** |
| **11/11 boîtes ZnS (`half = 0,01`)** | Toutes `w = 1,0000000000 ± ≤ 4,50×10⁻¹²` (`4` pcs/boîte) | Toutes `w = 1,0000000 ± ≤ 1×10⁻¹²` | **EXACT (11/11)** |
| **9/9 boîtes CsCl (`half = 0,01`)** | Toutes `w = 1,0000000000 ± ≤ 4,96×10⁻¹⁵` (`4` pcs/boîte) | Toutes `w = 1,0000000 ± ≤ 1×10⁻¹²` | **EXACT (9/9)** |
| **Sous-rectangle CsCl `[200, 260]`** | **`[± 5,86×10⁻¹³]`** (`407` pcs, `459,8 s`) → **0 zéro** | 0 zéro Stage X dans `[200, 260]` | **EXACT (0)** |
| **Sous-rectangle CsCl `[260, 296]`** | **`[2.000000000000 ± 9,24×10⁻¹⁴]`** (`246` pcs, `374,6 s`) → **2 zéros** | 2 zéros (`262,68` in, `287,52` out) | **EXACT (2)** |
| **Sous-rectangle CsCl `[480, 500]` (jusqu'à `t = 500`)** | **`[1.000000000000 ± 2,88×10⁻¹⁴]`** (`142` pcs, `723,0 s`) → **1 zéro** | 1 zéro (`480,58` in) | **EXACT (1)** |
| **Bord de bande `ZnS[10]` (`half = 0,0005`)** | `w = [1 ± 3,08×10⁻¹⁵]`, `offset ∈ [0,0972048 ; 0,0973609]` | `half = 0,01`: `[0,09572 ; 0,09884]` | **Strictement dans `±0,1`** |
| **Bord de bande `ZnS[2]` (`half = 0,001`)** | `w = [1 ± 1,80×10⁻¹⁴]`, `offset ∈ [-0,0923272 ; -0,0920150]` | `half = 0,01`: `[-0,09373 ; -0,09061]` | **Strictement dans `±0,1`** |

---

## 4. Rejeu de la jonction (§1.4) et audit des dates (§1.6)

- **Rejeu `join` (`06_join_replay_and_dates.log`) :** les 6 fichiers `shard_0_of_6.jsonl` … `shard_5_of_6.jsonl` copiés dans un dossier temporaire ; `F45B_OUT=$TMPJ python3 -I B/f45b_fine.py join` rend `rc = 0` en `< 1 s`, tous les contrôles `pass`, et produit un `f45b_results.json` **identique octet pour octet** (`SHA-256 = 6384d51d2f260025d1b1104a9d5c2e014deb641ac0a56d7e1f1347a302f313ef`).
- **Critère et antériorité :** `diff -u B/f45b.py B/f45b_fine.py` ne touche qu'à `RHO_MAX` (`1/50 → 1/100`) et `OUT` (`out → out_fine`). Le critère `|w − n| < 0,1` est **strictement inchangé**. Commit `4934eb5` (addendum + prédiction `radius < 1e-6`) daté `2026-12-22 20:37:57 +0100` (`19:37:57 UTC`), soit **5 min 15 s avant** `start 2026-12-22T19:43:12Z` (`timeline.txt`), fin `2026-12-23T08:52:21Z`, commit des résultats `2271a78` daté `2026-12-23 10:28:05 +0100` (`09:28:05 UTC`).

---

## 5. Ce que ce rapport ne montre pas

1. **Portion non recomptée indépendamment sur CsCl :** les `184` unités de frontière `t ∈ [296, 480]` de `W_CsCl` (`61,3 %` de la hauteur de CsCl) n'ont pas été recomptées par notre certifieur indépendant (budget séquentiel sur 1 cœur ; leurs 6 boîtes de zéros ont toutes été certifiées indépendamment et l'enroulement complet `9 ± 1,11e-8` est confirmé par le rejeu octet-identique de `join` sur les 6 shards de `f45b_fine.py`).
2. **Base de confiance commune :** les deux certifieurs utilisent `python-flint 0.9.0` (Arb `acb.integral` et `acb.modular_theta`), bien qu'avec des intégrands, substitutions, degrés et schémas de certification complètement distincts ; notre contrôle `mpmath` pur ne couvre que 4 évaluations ponctuelles (pas l'intégrale de contour complète).
3. **Portée physique / statistique :** certifier 11/11 (ZnS) et 6/9 (CsCl) dans ces deux fenêtres ne démontre aucune loi asymptotique au-delà de $t = 360$ / $500$, et les réserves sur l'hypothèse nulle uniforme (F44 W4) restent entières.
4. **Horodatage `timeline.txt` :** seule la chaîne de commits git (`4934eb5` → `2271a78`) est cryptographiquement vérifiable ; les horodatages internes de `timeline.txt` proviennent de la VM productrice.

---

*Vérification V3 (Priorité 1) réalisée par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, `nice -n 19` séquentiel), assistance IA déclarée. Aucun palier promu.*
