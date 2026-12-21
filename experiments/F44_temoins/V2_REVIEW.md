# F44 — Relecture indépendante V2 (§4 de `CONSIGNE_AGY_controleur_rust.md`, 21 déc. 2026)

Vérificateur V2 : Antigravity / Gemini (famille de modèles distincte du producteur Claude Opus 5.5, sur une autre machine).
**Aucun palier promu par IA.**

## 0. Tableau de synthèse V2

| Élément (§4) | Verdict V2 | Périmètre rejoué | Commit / PREREG SHA-256 | Notes clés |
|---|---|---|---|---|
| **§4.1** `repro/check_cubic_family_facts.py` + contrôle indépendant | **confirmé** | Rejeu complet (`ALL OK`) + vérification indépendante Arb/sous-réseaux ($N=2000$) | `b9cf1d8` / `de095f7c` | Sortie identique caractère pour caractère (19/19 lignes) ; décompositions CsCl/ZnS, bijection 2D $r_2(2n)=r_2(n)$ et zéros `cb2dshift` $2+ikT_2$ vérifiés indépendamment en Arb (`python-flint 0.9.0`). |
| **§4.2** W5 `experiments/F44_temoins/E5/w5_epsteinlib.py` | **confirmé partiel** | Rejeu complet (`epsteinlib 0.6.2`) + audit rationnel exact de la base $E_8$ + sonde 15 s sur $E_8$ | `b9cf1d8` / `de095f7c` | 13/13 comparaisons identiques à $\le 8{,}73\times 10^{-16}$. **Partiel** : $E_8$ non comparé (timeout confirmé > 15 s sur $d=8$), et références $s=2,3$ évaluées par Mellin-`mpmath` au lieu des sommes directes + borne de queue annoncées au PREREG (écarts déjà déclarés dans `RESULT.md`). Base $E_8$ corrigée validée exacte ($\det=1$, Gram entier pair). |
| **§4.3** W4 `experiments/F44_temoins/E4/` (signes brouillés) | **confirmé** | `cargo test` `zetascan` (4/4) + re-scan complet à blanc (`nacl`, `naclscr:1`, `naclscrk:1`) + ré-évaluation $N=400\,000$ sur les 11 scans + test binomial rationnel exact | `b9cf1d8` / `de095f7c` | Scans frais identiques à `0.00e+00` ; C4 PASS (`[1,4,5,8,10,11,14]`) ; `naclscr` `n=29, x=17`, $P(\mathrm{Bin}(29, 0{,}2) \ge 17) = 5{,}581944365\times 10^{-6} \le 0{,}01$ (**FAIL — H− réfutée**). Clivage descriptif par signe de $a(1)a(2)$ confirmé (`17/19` près $kT_2$ pour signes opposés ; `10/10` près $(k+\frac12)T_2$ pour signes égaux). Note portabilité : `taskset -c 4,5` échoue sur machine 4 vCPUs (`0..3`). |
| **§4.4** `rust/frustopt/src/bin/torus_g.rs` (queues 2D et $E_8$) | **confirmé avec réserve flottante mineure** | Preuve analytique complète des bornes 2D (`cb2d`, `cb2dshift`) et $E_8$ | `b9cf1d8` / `8b534f37` | Les deux formules analytiques sont des **bornes supérieures rigoureuses** ($\sigma>1$ en 2D, $\sigma>4$ pour $E_8$). Réserve flottante (ligne 42, sans impact sur la validité de la recherche Tier X qui ajoute `+1e-7+pad`) : le littéral `1.2020569031595942` arrondit $\zeta(3)$ vers le **bas** de $8{,}54\times 10^{-17}$. |

## 1. Machine, versions et chronologie d'ordre aveugle

- Machine : `Linux devbox 6.18.65 #1-DevBox SMP PREEMPT_DYNAMIC x86_64`, 4 vCPUs (`0..3`), 15 GiB RAM.
- Commit examiné : `b9cf1d83e983e88c5fc8cf189bdb916170b5ca5e` (branche `agora/claude/f44-temoins`, PR #13).
- Vérification SHA-256 du PREREG (`experiments/F44_temoins/PREREG.md`) : `de095f7c58058bd30e5890cb545ccce0ba0f40375f98007e1895a9877d1d36c9` (correspond au préfixe `de095f7c…` et au tag `prereg/F44`).
- Versions : `rustc 1.100.0`, `cargo 1.100.0`, `Python 3.12.16`, `python-flint 0.9.0`, `mpmath 1.4.1`, `epsteinlib 0.6.2`, `numpy 2.5.5`.
- **Chronologie aveugle (UTC, 21 déc. 2026)** :
  - `20:22:11Z` : exécution aveugle de `repro/check_cubic_family_facts.py`.
  - `20:22:33Z – 20:23:32Z` : compilation et tests `rust/zetascan` (4/4) + installation isolée `epsteinlib==0.6.2` dans `/tmp/v2_epstein_venv`.
  - `20:23:45Z – 20:23:48Z` : exécution aveugle de `experiments/F44_temoins/E5/w5_epsteinlib.py`.
  - `20:24:26Z – 20:24:46Z` : contrôles indépendants Arb (CsCl, ZnS, bijection 2D, `cb2dshift` à $2+ikT_2$), audit exact de la base $E_8$ de `w5_epsteinlib.py`, audit `round(exp(ln(n))) == n` de `zetascan`.
  - `20:24:56Z – 20:26:37Z` : re-scans frais indépendants `zetascan` (`nacl`, `naclscr:1`, `naclscrk:1`, fenêtre PREREG complète, $N=100\,000$).
  - `20:28:41Z – 20:30:34Z` : analyse aveugle W4 ($N=400\,000$, test binomial rationnel exact, alignement demi-entier $(k+\frac12)T_2$ des graines `1, 3`).
  - `20:31:40Z – 20:31:59Z` : sonde `epsteinlib 0.6.2` sur $E_8(s=5)$ (timeout 15 s confirmé, `rc=124`).
  - `20:32:09Z` : **levée de l'aveugle** — ouverture de `RESULT.md`, `E4/w4_output.txt`, `E4/w4_descriptive_output.txt`, `E5/w5_output.txt`, `E5/w5_output_run1_bad_E8_basis.txt`, `repro/check_cubic_family_facts_output.txt`.

---

## 2. §4.1 — `repro/check_cubic_family_facts.py` et contrôle indépendant

### Rejeu aveugle
Commande : `/home/antigravity/red_team_work/venv/bin/python3 -I repro/check_cubic_family_facts.py` (`rc=0`, `ALL OK`).
Toutes les 19 lignes produites coïncident caractère pour caractère avec `repro/check_cubic_family_facts_output.txt` (vérifié après levée de l'aveugle).

### Contrôle indépendant écrit par V2 (Arb `python-flint 0.9.0`, 150 bits)
Sans réutiliser le code de `check_cubic_family_facts.py`, nous avons vérifié directement depuis les sous-réseaux cristallographiques explicites ($N=2000$) et en arithmétique par boules Arb :
1. **CsCl** : en construisant directement les sous-réseaux $\mathrm{Cs} = 2\mathbb{Z}^3$ (+1) et $\mathrm{Cl} = 2\mathbb{Z}^3 + (1,1,1)$ (−1) et leur union $\mathrm{bcc}$, on vérifie exactement pour tout $1 \le n \le 2000$ : $a_{\mathrm{CsCl}}(n) = 2 r_{\mathbb{Z}^3}(n/4) - r_{\mathrm{bcc}}(n)$ (`True`), soit $Z_{\mathrm{CsCl}}(s) = 2\cdot 4^{-s}\zeta_{\mathbb{Z}^3}(s) - \zeta_{\mathrm{bcc}}(s)$.
2. **ZnS** : en construisant $\mathrm{Zn} = 2 D_3$ (+1) et $\mathrm{S} = 2 D_3 + (1,1,1)$ (−1) et leur union $\mathrm{diamant}$, on vérifie exactement pour tout $1 \le n \le 2000$ : $a_{\mathrm{ZnS}}(n) = 2 r_{D_3}(n/4) - r_{\mathrm{diamant}}(n)$ (`True`), soit $Z_{\mathrm{ZnS}}(s) = 2\cdot 4^{-s}\zeta_{D_3}(s) - \zeta_{\mathrm{diamant}}(s)$.
3. **Identité 2D et `cb2dshift`** :
   - La bijection sur les entiers de Gauss $\mathbb{Z}[i]$ donnée par $(x,y) \mapsto (u,v) = (\frac{x+y}{2}, \frac{x-y}{2})$ établit analytiquement $r_2(2n) = r_2(n)$ (vérifié numériquement sur $1 \le n \le 2000$ : `True`).
   - De $Z_{\mathrm{even}}(s) = 2^{-s} Z_{\mathbb{Z}^2}(s)$ et $Z_{\mathrm{odd}}(s) = (1 - 2^{-s}) Z_{\mathbb{Z}^2}(s)$, on déduit algébriquement :
     $$Z_{\mathrm{cb2dshift}}(s) = Z_{\mathrm{odd}}(s) - 3 Z_{\mathrm{even}}(s) = (1 - 2^{2-s}) \cdot 4\zeta(s)\beta(s)$$
     (vérifié coefficient par coefficient jusqu'à $n = 4000$ : `True`).
   - En Arb (150 bits, avec $\beta(s) = 4^{-s}(\zeta(s, 1/4) - \zeta(s, 3/4))$), pour $s_k = 2 + i k T_2$ ($k = 1, 2, 3$) :
     - $k=1$ : $1 - 2^{2-s_1} \ni 0$ (`True`), $|4\zeta(s_1)\beta(s_1)| = [5.1922657 \pm 2.42\times 10^{-8}]$ ;
     - $k=2$ : $1 - 2^{2-s_2} \ni 0$ (`True`), $|4\zeta(s_2)\beta(s_2)| = [4.9951529 \pm 3.40\times 10^{-8}]$ ;
     - $k=3$ : $1 - 2^{2-s_3} \ni 0$ (`True`), $|4\zeta(s_3)\beta(s_3)| = [5.7449181 \pm 2.08\times 10^{-8}]$.

Verdict §4.1 : **confirmé**.

---

## 3. §4.2 — W5 (`experiments/F44_temoins/E5/w5_epsteinlib.py`)

### Rejeu aveugle
Commande : `/tmp/v2_epstein_venv/bin/python3 -I experiments/F44_temoins/E5/w5_epsteinlib.py` (`epsteinlib 0.6.2`, `numpy 2.5.5`, `mpmath 1.4.1`, `rc=0`, ~3 s).
Résultat : **13/13 PASS**, écart relatif maximal `8.73e-16` (`CsCl Madelung`), **identique ligne par ligne** à `E5/w5_output.txt` (comparé après levée de l'aveugle).

### Audit de la base $E_8$ et de l'échec du run 1 (`w5_output_run1_bad_E8_basis.txt`)
- Le premier essai du producteur (`w5_output_run1_bad_E8_basis.txt`) avait bien échoué (`nan`, `W5 FAIL`) à cause d'une matrice de base dégénérée (`E8 Gram det 0.0`), ce qui est conservé dans le dépôt conformément à la règle 6 d'`AGENTS.md`.
- La base $E_8$ corrigée figurant dans `w5_epsteinlib.py` (lignes 28–29, colonnes de `E8`) a été vérifiée par V2 en arithmétique rationnelle exacte (`fractions.Fraction`) :
  - $\det(E_8) = 1$ (exact, matrice triangulaire inférieure transposée de diagonale $(2, 1, 1, 1, 1, 1, 1, \frac12)$) ;
  - la matrice de Gram $G = E_8^T E_8$ est entièrement entière avec diagonale paire `[4, 2, 2, 2, 2, 2, 2, 2]` ;
  - chacune des 8 colonnes appartient à $\mathbb{Z}^8 \cup (\mathbb{Z}+\frac12)^8$ avec somme de coordonnées paire ; avec $|\det|=1$, elles engendrent donc exactement le réseau $E_8$.
- Sonde de temps `epsteinlib 0.6.2` sur `E.epstein_zeta(10.0, E8, zeros(8), zeros(8))` : aucune réponse après 15 s (`timeout`, `rc=124`), cohérent avec l'abandon après 100 s rapporté par le producteur.

### Écarts vis-à-vis du PREREG (tous déjà déclarés dans `RESULT.md`)
1. $E_8$ n'est pas comparé (timeout `epsteinlib` en dimension 8).
2. Pour $s = 2, 3$, le script utilise des intégrales Mellin-thêta en `mpmath` (40 dps, erreur non rigoureusement bornée) au lieu de sommes directes avec borne de queue comme prévu par `PREREG.md`. Le niveau proposé par le producteur (Tier X) est donc approprié.

Verdict §4.2 : **confirmé partiel** (13/13 comparaisons NaCl/CsCl/ZnS/cb2d confirmées à $10^{-15}$ ; $E_8$ non comparé).

---

## 4. §4.3 — W4 (`experiments/F44_temoins/E4/`, signes brouillés)

### Audit du code et tests unitaires (`rust/zetascan`)
- `cargo test` dans `rust/zetascan` : **4/4 PASS** en 2,21 s (`nacl_coefficients`, `zeta_control`, `f44_kinds`, `nacl_certified_zero`). Le contrôle C3 (préservation de $|a(n)|$ par `naclscr` et de $a(1)=-6, a(2)=12$ par `naclscrk`) passe.
- Audit ligne 39 de `rust/zetascan/src/main.rs` (`let n = l.exp().round() as u64;`) : vérifié exhaustivement sur $1 \le n \le 400\,000$ — **0 écart** (`round(exp(ln(n))) == n` partout).
- Remarque de portabilité : `E4/w4_analyse.py` (ligne 14) et `E4/run_w4.sh` (ligne 7) codent en dur `taskset -c 4,5` (et `run_w4.sh` code en dur `/home/xavkal/...`), qui échoue sur notre VM 4 vCPUs (`0..3`). Les rejeux ci-dessous exécutent exactement le même binaire `zetascan` sans `taskset`.

### Re-scan aveugle depuis zéro (`nacl`, `naclscr:1`, `naclscrk:1`)
Exécution indépendante (`nice -n 19 zetascan <kind> 100000 scan 1.55 2.30 0.025 146 0.02`, ~33 s par série) :
- `nacl` : 7 zéros bruts, écart max vs `E4/scans/nacl.txt` = **`0.00e+00`** ;
- `naclscr:1` : 11 zéros bruts, écart max vs `E4/scans/naclscr_1.txt` = **`0.00e+00`** ;
- `naclscrk:1` : 13 zéros bruts, écart max vs `E4/scans/naclscrk_1.txt` = **`0.00e+00`**.

### Ré-évaluation $N = 400\,000$ et test binomial rationnel exact (11/11 scans)
Nos chiffres calculés à l'aveugle (arithmétique exacte `fractions.Fraction` pour la queue binomiale) vs `E4/w4_output.txt` :

| Série / Famille | V2 aveugle (`kept`, `in_band`, `dropped`) | Producteur (`E4/w4_output.txt`) | Concordance |
|---|---|---|---|
| `nacl` (contrôle C4) | `7`, `7` (`k = 1,4,5,8,10,11,14`), `0` | `7`, `7` (`[1, 4, 5, 8, 10, 11, 14]`), `0` | **exacte** (C4 PASS) |
| `naclscr:1` ($a_1=-6, a_2=-12$, égaux) | `4`, `0`, `7` (4/4 près $(k+\frac12)T_2$) | `4`, `0`, `7` | **exacte** |
| `naclscr:2` ($a_1=+6, a_2=-12$, opposés) | `6`, `5`, `3` | `6`, `5`, `3` | **exacte** |
| `naclscr:3` ($a_1=+6, a_2=+12$, égaux) | `6`, `0`, `5` (6/6 près $(k+\frac12)T_2$) | `6`, `0`, `5` | **exacte** |
| `naclscr:4` ($a_1=-6, a_2=+12$, opposés) | `5`, `4`, `8` | `5`, `4`, `8` | **exacte** |
| `naclscr:5` ($a_1=-6, a_2=+12$, opposés) | `8`, `8`, `5` | `8`, `8`, `5` | **exacte** |
| **`naclscr` agrégé (critère PREREG)** | **`n=29, x=17` (0,586207)**, $P = 5{,}581944365\times 10^{-6} \le 0{,}01$ | `n=29, x=17` (`0.586`), `P=5.58e-06` | **exacte — FAIL (H− réfutée)** |
| `naclscrk` agrégé (descriptif) | `n=29, x=25` (0,862069), $P = 3{,}393413395\times 10^{-14}$ | `n=29, x=25` (`0.862`), `P=3.39e-14` | **exacte** |

**Commentaire scientifique indépendant (V2)** :
- Le résultat négatif **H− réfutée** est solidement établi selon le critère figé du PREREG (`5.58e-6 <= 0.01`).
- L'observation post-hoc du producteur (le battement est piloté par le signe relatif $a(1)a(2)$ des deux premières couches : `17/19` près de $kT_2$ quand $a(1)a(2) < 0$, `10/10` près de $(k+\frac12)T_2$ quand $a(1)a(2) > 0$) est totalement corroborée par nos chiffres aveugles (notre script aveugle a même indépendamment retrouvé `4/4` pour `naclscr:1` et `6/6` pour `naclscr:3` près de $(k+\frac12)T_2$ avant ouverture de `RESULT.md`).
- Comme le note honnêtement `RESULT.md`, le fait que `eps(4,1)=eps(4,2)=+1` et `eps(5,1)=eps(5,2)=+1` rend `naclscr:4 == naclscrk:4` et `naclscr:5 == naclscrk:5`, et cette interprétation de phase demi-entière doit rester **descriptive** jusqu'à un test préenregistré sur nouvelles graines (F45).

Verdict §4.3 : **confirmé**.

---

## 5. §4.4 — Argument mathématique écrit : queues 2D et $E_8$ dans `rust/frustopt/src/bin/torus_g.rs`

On examine les formules de `tail(kind, sig, n)` aux lignes 38–45 de `rust/frustopt/src/bin/torus_g.rs`, qui visent à majorer $\sum_{n > N} |a(n)|\, n^{-\sigma}$.

### 5.1. Queue 2D (`cb2d` et `cb2dshift`, $\sigma > 1$, $N \ge 1$)

Code (`torus_g.rs`, lignes 40–41) :
$$T_{2D}(\sigma, N) = \mathrm{mult}\cdot \left(\frac{R}{R - h}\right)^{2\sigma} \cdot \frac{2\pi (R - h)^{2 - 2\sigma}}{2\sigma - 2}, \qquad R = \sqrt{N},\quad h = \frac{\sqrt{2}}{2},\quad \mathrm{mult} = \begin{cases} 1 & (\text{cb2d}), \\ 3 & (\text{cb2dshift}). \end{cases}$$

**Preuve que $T_{2D}(\sigma, N)$ est une borne supérieure rigoureuse pour tout $\sigma > 1$ et $N \ge 1$ ($R > h$)** :
1. Pour `cb2d`, $|a(n)| = r_2(n)$ ; pour `cb2dshift`, $|a(n)| = r_2(n)$ si $n$ est impair et $3 r_2(n)$ si $n$ est pair, donc dans les deux cas $|a(n)| \le \mathrm{mult}\cdot r_2(n)$, d'où :
   $$\sum_{n > N} |a(n)|\, n^{-\sigma} \le \mathrm{mult}\sum_{\substack{v \in \mathbb{Z}^2 \\ |v| > R}} |v|^{-2\sigma}.$$
2. À chaque point $v \in \mathbb{Z}^2$ tel que $|v| > R$, associons le carré unité centré $Q_v = v + [-\frac12, \frac12]^2$, d'aire $1$. Les intérieurs des carrés $Q_v$ sont deux à deux disjoints.
3. Pour tout $x \in Q_v$, la distance maximale au centre est $|x - v| \le \sqrt{(\frac12)^2 + (\frac12)^2} = \frac{\sqrt{2}}{2} = h$. Par inégalité triangulaire :
   - $|x| \ge |v| - h > R - h > 0$ (puisque $N \ge 1 \implies R \ge 1 > \frac{\sqrt{2}}{2}$), donc tous les carrés $Q_v$ ($|v| > R$) sont inclus dans le complémentaire du disque ouvert $\{x \in \mathbb{R}^2 : |x| > R - h\}$ ;
   - $|x| \le |v| + h = |v|\left(1 + \frac{h}{|v|}\right) < |v|\left(1 + \frac{h}{R}\right)$.
4. De plus, pour $R > h > 0$ :
   $$\frac{R}{R - h} - \left(1 + \frac{h}{R}\right) = \frac{R^2 - (R^2 - h^2)}{R(R - h)} = \frac{h^2}{R(R - h)} > 0,$$
   donc $|x| < \frac{R}{R - h} |v|$, soit $|v| > \frac{R - h}{R} |x|$ et, comme $2\sigma > 0$ :
   $$|v|^{-2\sigma} < \left(\frac{R}{R - h}\right)^{2\sigma} |x|^{-2\sigma} \qquad \forall x \in Q_v.$$
5. En intégrant cette inégalité sur $Q_v$ (aire 1), puis en sommant sur tous les $v \in \mathbb{Z}^2$ avec $|v| > R$ (domaines disjoints inclus dans $\{|x| > R - h\}$), et en passant en coordonnées polaires ($\sigma > 1 \implies 2\sigma - 2 > 0$) :
   $$\sum_{|v| > R} |v|^{-2\sigma} < \left(\frac{R}{R - h}\right)^{2\sigma} \iint_{|x| > R - h} |x|^{-2\sigma}\,dx = \left(\frac{R}{R - h}\right)^{2\sigma} \int_{R - h}^{\infty} 2\pi r^{1 - 2\sigma}\,dr = \left(\frac{R}{R - h}\right)^{2\sigma} \frac{2\pi (R - h)^{2 - 2\sigma}}{2\sigma - 2}.$$
6. En multipliant par $\mathrm{mult}$, on obtient strictement $\sum_{n > N} |a(n)| n^{-\sigma} < T_{2D}(\sigma, N)$. **QED.**

*(Remarque : pour `cb2dshift`, le facteur `mult = 3` est valide et conservatif d'environ $1{,}5\times$ car la moyenne des poids pairs/impairs vaut 2.)*

### 5.2. Queue $E_8$ ($\sigma > 4$, $N \ge 2$)

Code (`torus_g.rs`, ligne 42) :
$$T_{E_8}(\sigma, N) = 240 \cdot 2^{-\sigma} \cdot \zeta(3) \cdot \frac{M_0^{4 - \sigma}}{\sigma - 4}, \qquad M_0 = \lfloor N/2 \rfloor.$$

**Preuve que la formule analytique $T_{E_8}(\sigma, N)$ est une borne supérieure rigoureuse pour tout $\sigma > 4$ et $N \ge 2$ ($M_0 \ge 1$)** :
1. Les coefficients de la série zêta d'Epstein de $E_8$ sont $a(n) = 240\,\sigma_3(m)$ pour $n = 2m$ pair et $a(n) = 0$ pour $n$ impair. Les indices pairs $n = 2m > N$ correspondent exactement aux entiers $m \ge M_0 + 1$ où $M_0 = \lfloor N/2 \rfloor \ge 1$.
2. Pour tout entier $m \ge 1$, en posant $k = m / d$ :
   $$\sigma_3(m) = \sum_{d \mid m} d^3 = m^3 \sum_{k \mid m} \frac{1}{k^3} < m^3 \sum_{k = 1}^{\infty} \frac{1}{k^3} = \zeta(3)\, m^3.$$
3. Par conséquent :
   $$\sum_{n > N} |a(n)|\, n^{-\sigma} = \sum_{m = M_0 + 1}^{\infty} 240\,\sigma_3(m)\,(2m)^{-\sigma} < 240 \cdot 2^{-\sigma} \zeta(3) \sum_{m = M_0 + 1}^{\infty} m^{3 - \sigma}.$$
4. Comme $\sigma > 4$, l'exposant $3 - \sigma < -1 < 0$, donc la fonction $t \mapsto t^{3 - \sigma}$ est strictement décroissante et positive sur $(0, +\infty)$. Par comparaison série–intégrale, pour chaque $m \ge M_0 + 1$, $m^{3 - \sigma} < \int_{m - 1}^{m} t^{3 - \sigma}\,dt$, d'où :
   $$\sum_{m = M_0 + 1}^{\infty} m^{3 - \sigma} < \int_{M_0}^{\infty} t^{3 - \sigma}\,dt = \frac{M_0^{4 - \sigma}}{\sigma - 4}.$$
5. En combinant (3) et (4), on obtient strictement $\sum_{n > N} |a(n)| n^{-\sigma} < T_{E_8}(\sigma, N)$. **QED.**

### 5.3. Réserve d'implémentation flottante sur `torus_g.rs` (ligne 42)
- Ligne 42 de `torus_g.rs` utilise le littéral `1.2020569031595942` pour $\zeta(3)$.
- Or $\zeta(3) = 1.202056903159594285399738\dots$, de sorte que `1.2020569031595942` est **inférieur** à $\zeta(3)$ de $8{,}54 \times 10^{-17}$ (le `f64` immédiatement supérieur est `1.2020569031595944`).
- Impact : **nul** sur la validité du pipeline, car `torus_g.rs` est explicitement un outil de recherche Tier X non certifiant (qui ajoute en outre `+ 1e-7 + pad` à la pente). En revanche, dans un contrôleur certifiant, $\zeta(3)$ doit être **majoré** ; `cert_check_g.rs` calcule un encadrement rigoureux `zeta3_iv()` par somme partielle ($K=10\,000$) + intégrale $\in [\frac{1}{2(K+1)^2}, \frac{1}{2K^2}]$, garantissant `zeta3.hi > zeta(3)`.

---

## 6. Ce que ce rapport ne montre pas

- W1, W2, W3 (demi-plans certifiés par `torus_g` + `cert_check_g`) et les certificats Rouché Arb des zéros de W1/W2 n'ont pas encore été lancés (en attente de la revue indépendante de `cert_check_g` par Claude).
- W4 repose sur des séries tronquées en flottant (`Tier X`) avec un filtre $|Z| < 10^{-3}$ à $N = 400\,000$ qui écarte 42 minima flottants (majoritairement à bas $\sigma$) et seulement 5 graines.
- Les 13 comparaisons de W5 valident l'évaluation numérique à $s \in \mathbb{R}$ face à une bibliothèque indépendante (`epsteinlib 0.6.2`), pas les prolongements complexes ni $E_8$.

---
*Vérification V2 réalisée par Antigravity / Gemini sur `devbox` (`x86_64`, 4 vCPUs, 15 GiB RAM), le 2026-12-21, assistance IA déclarée. Aucun palier promu.*
