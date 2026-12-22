# Revue V2 indépendante — Les 7 matériaux ajoutés dans `cert_check_g.rs` (`cf2b92a`)

- **Objet :** Réfutation / vérification V2 indépendante (§1 de `CONSIGNE_AGY_relance.md`) des ajouts producteur de Claude dans `rust/frustopt/src/bin/cert_check_g.rs` (commit `cf2b92a4303b6faa00264e30780ee627d93718c2`, base `b51f3d6`, PR #21).
- **Vérificateur :** Antigravity / Gemini (Google) sur Linux `devbox` (`6.18.65 x86_64`, **4 vCPUs**, 15 GiB RAM — note §0 : machine à 4 cœurs < 6, donc exécution séquentielle avec `nice -n 19` sans `taskset -c 4,5`), `rustc 1.100.0`, Python `3.12.16`, `python-flint 0.9.0`, `mpmath 1.4.1`.
- **Date (UTC) :** 2026-12-22.
- **Règles observées :** Producteur ≠ vérificateur ; aucun palier promu ; aucun `PREREG*` modifié ; commits locaux uniquement sur branche isolée `agora/agy/cert-check-v2` (sans push ni PR).

---

## Verdict V2 sur les 7 ajouts de `cf2b92a`

**Verdict : `confirmé avec réserves (2 trous de test / C2 trouvés par mutation)`**

- **Charges $q(x)$, énumération et identités thêta (§1.1) : CONFIRMÉS** (accord exact $1 \le n \le 2000$ avec notre énumération indépendante depuis les positions de Wyckoff publiées, neutralité vérifiée, 4 formes thêta vérifiées à $< 3\times 10^{-51}$).
- **Validité mathématique de la queue $q_{\max}\cdot\mathrm{tail}_{\Z^3}$ (§1.3) : CONFIRMÉE** (preuve écrite ci-dessous + vérification numérique $1 \le n \le 2000$).
- **Mise à l'échelle par $q_{\max}$ des DEUX côtés de C2 (§1.2) : CONFIRMÉE pour les erreurs asymétriques (`Q1` rejeté, `Q2` démontre l'affaiblissement si omis d'un côté), MAIS TROU DÉTECTÉ SUR `M1` (`q_max = 1` sur pérovskite) et `M8` (`cs` à charge 2) :**
  - **Constat majeur #1 (mutant survivant `M1`) :** le mutant même cité dans la consigne §1.4 (*« `q_max` à 1 pour la pérovskite »*) **passe `cargo test` (10/10 OK) ET passe le contrôle C2 à l'exécution (`pass`) ET certifie `perovA` et `perovB` avec une queue 4× trop petite (mathématiquement fausse : la vraie queue de `perovA`/`perovB` vaut $\approx 1{,}50\times$ celle de $\Z^3$)** ! Cause : `q_max()` multiplie les deux côtés de C2 du même facteur (il se simplifie algébriquement), C2 ne vérifie jamais que $\max |q(x)| \le q_{\max}$ (ni $|a(n)| \le q_{\max} r_3(n)$), et les 7 nouveaux matériaux n'ont pas été ajoutés au test unitaire `tails_exceed_direct_sums_and_c2_lower_bounds`.
  - **Constat mineur #2 (mutant survivant en test unitaire `M5`) :** couper la vérification de parité `z` dans `bcc` (`x%2 == y%2` seul) **passe 10/10 tests unitaires**, car `coefficients_first_terms_f46_f47_materials` ne vérifie que 4 couches non nulles (`n = 3, 4, 8, 11`) et jamais les couches nulles (`n = 1, 2, 5, 6, 7`). Le mutant est rejeté à l'exécution sur un certificat `bcc` authentique (`worst = -1,08`), mais échappe à `cargo test`.

---

## §1.1 Énumération indépendante depuis les positions cristallographiques (Wyckoff) et formes thêta

Script indépendant : `verify_f46_f47_materials.py`, journal brut : `01_wyckoff_and_theta_audit.log` (`rc = 0`).

**Sources cristallographiques utilisées** (International Tables for Crystallography, Vol. A ; R. W. G. Wyckoff, *Crystal Structures*, Vols. 1–2) :
- **`cs`** ($Pm\bar{3}m$, #221, $a = 1$) : Wyckoff `1a` $(0,0,0)$, $q = +1$.
- **`fcc`** ($Fm\bar{3}m$, #225, $a = 2$) : Wyckoff `4a` $(0,0,0), (0,\frac12,\frac12), (\frac12,0,\frac12), (\frac12,\frac12,0)$, $q = +1$.
- **`bcc`** ($Im\bar{3}m$, #229, $a = 2$) : Wyckoff `2a` $(0,0,0), (\frac12,\frac12,\frac12)$, $q = +1$.
- **`cuprite`** ($\mathrm{Cu}_2\mathrm{O}$, $Pn\bar{3}m$, #224, choix d'origine 1 en $\bar{4}3m$ = site O, $a = 4$) :
  - O (`2a`, 2/maille, $q = +2$, signe renversé par rapport à $\mathrm{O}^{2-}$ sans effet sur les zéros) : $(0,0,0), (\frac12,\frac12,\frac12)$ → $(0,0,0), (2,2,2) \bmod 4$ ;
  - Cu (`4b`, 4/maille, $q = -1$) : $(\frac14,\frac14,\frac14), (\frac34,\frac34,\frac14), (\frac34,\frac14,\frac34), (\frac14,\frac34,\frac34)$ → $(1,1,1), (3,3,1), (3,1,3), (1,3,3) \bmod 4$.
  - Coordination vérifiée : 4 Cu en tétraèdre régulier autour de O ($n = 3$, $a(3) = -4$), 2 O colinéaires autour de Cu. Neutralité de maille : $2(+2) + 4(-1) = 0$.
- **`perovA`, `perovB`, `perovO`** (pérovskite cubique idéale $\mathrm{A}^{2+}\mathrm{B}^{4+}\mathrm{O}_3^{2-}$, $Pm\bar{3}m$, #221, $a = 2$) :
  - A (`1a`, $q = +2$) : $(0,0,0)$ ; B (`1b`, $q = +4$) : $(\frac12,\frac12,\frac12)$ ; O (`3c`, $q = -2$) : $(0,\frac12,\frac12), (\frac12,0,\frac12), (\frac12,\frac12,0)$ ; sites vides (`3d`, $q = 0$).
  - Neutralité de maille : $1(+2) + 1(+4) + 3(-2) = 0$.
  - Coordinations vérifiées : A a 12 voisins O (cuboctaèdre, $n=2, a(2)=-24$) ; B a 6 voisins O (octaèdre, $n=1, a(1)=-12$) ; O a 2 voisins B ($n=1, a(1)=+8$) puis 4 A et 8 O ($n=2, a(2)=4(+2)+8(-2)=-8$).
  - *Note de convention de signe :* pour `perovO`, la charge à l'origine est $q(0) = -2 < 0$ (contrairement à $+2$ pour `cuprite`/`perovA` et $+4$ pour `perovB`) ; cela n'affecte pas l'ensemble des zéros de $Z(s)$ ni les bornes de module $|Z(s)|$.

### Résultats numériques (`01_wyckoff_and_theta_audit.log`)

| Matériau | Charge maille | $q(0)$ | $q_{\max}$ | Accord Wyckoff vs `cert_check_g` ($1 \le n \le 2000$) | $\max_{n\le 2000} \frac{|a(n)|}{r_3(n)}$ | 4 premières couches $(n, a(n))$ |
|---|---:|---:|---:|:---:|---:|---|
| `cs` | $+1$ | $+1$ | 1 | **EXACT (0 écart)** | $1{,}00$ ($n=1$) | `(1,6), (2,12), (3,8), (4,6)` |
| `fcc` | $+4$ | $+1$ | 1 | **EXACT (0 écart)** | $1{,}00$ ($n=2$) | `(2,12), (4,6), (6,24), (8,12)` |
| `bcc` | $+2$ | $+1$ | 1 | **EXACT (0 écart)** | $1{,}00$ ($n=3$) | `(3,8), (4,6), (8,12), (11,24)` |
| `cuprite` | $0$ | $+2$ | 2 | **EXACT (0 écart)** | $2{,}00$ ($n=12$) | `(3,-4), (11,-12), (12,16), (16,12)` |
| `perovA` | $0$ | $+2$ | 4 | **EXACT (0 écart)** | $4{,}00$ ($n=3$) | `(2,-24), (3,32), (4,12), (6,-48)` |
| `perovB` | $0$ | $+4$ | 4 | **EXACT (0 écart)** | $4{,}00$ ($n=4$) | `(1,-12), (3,16), (4,24), (5,-48)` |
| `perovO` | $0$ | $-2$ | 4 | **EXACT (0 écart)** | $2{,}00$ ($n=4$) | `(1,8), (2,-8), (4,-12), (5,32)` |

**Comparaison aux formes thêta (`experiments/F47_cristaux_charges/theta_check.py`) à 50 décimales (`mpmath`) :**
À $\tau \in \{0{,}25, 0{,}35, 0{,}60, 1{,}00\}$, l'écart entre la somme de Wyckoff $q(0) + \sum_{n=1}^{2000} a(n) e^{-\pi\tau n}$ et les 4 formes thêta est $\le 2{,}67\times 10^{-51}$ (`cuprite`, `perovA`, `perovB`, `perovO` : **toutes 4 exactes**).

---

## §1.3 Preuve écrite de la borne de queue $q_{\max}\cdot\mathrm{tail}_{\Z^3}(\sigma, N)$

Soit $X$ l'un des sept matériaux (`cs`, `fcc`, `bcc`, `cuprite`, `perovA`, `perovB`, `perovO`). Dans le système de coordonnées entières choisi :
1. **Injection dans $\Z^3$ (unicité du site par point entier) :** les positions de base modulo $a\Z^3$ ($a \in \{1, 2, 4\}$) sont deux à deux distinctes (vérifié explicitement dans `verify_f46_f47_materials.py`). Chaque point $x \in \Z^3 \setminus \{0\}$ porte donc **au plus un ion**, de charge $q(x) \in \Z$ avec $|q(x)| \le q_{\max}$ ($q_{\max} = 1, 1, 1, 2, 4, 4, 4$). Aucun couple de sites distincts ne peut occuper le même point de $\Z^3$ ni additionner leurs charges sur un même $x$.
2. **Majoration couche par couche :** pour tout $n \ge 1$, par inégalité triangulaire :
   $$|a_X(n)| = \left|\sum_{\substack{x \in \Z^3 \\ |x|^2 = n}} q(x)\right| \le \sum_{\substack{x \in \Z^3 \\ |x|^2 = n}} |q(x)| \le q_{\max} \sum_{\substack{x \in \Z^3 \\ |x|^2 = n}} 1 = q_{\max}\,r_3(n).$$
   De plus cette borne ponctuelle par couche est atteinte avec égalité sur une infinité de couches (par ex. $n \equiv 3 \pmod 8$ pour `perovA` où tout point impair est un site B de charge $+4$, donnant $|a_{\mathrm{perovA}}(n)| = 4\,r_3(n)$).
3. **Intégration par cellules de Voronoï de $\Z^3$ :** pour tout $\sigma > 3/2$ et tout $N \ge 1$ tel que $R = \sqrt{N} > h = \sqrt{3}/2$, les cubes unités $x + [-\frac12, \frac12]^3$ ($x \in \Z^3, |x| > R$) sont disjoints, de volume $1$, de rayon de recouvrement $h = \sqrt{3}/2$, et contenus dans $\{y \in \R^3 : |y| > R - h\}$. Sur chaque cube, $|y|/|x| \le (|x|+h)/|x| < (R+h)/R < R/(R-h)$, d'où :
   $$\sum_{n > N} |a_X(n)| n^{-\sigma} \le q_{\max} \sum_{\substack{x \in \Z^3 \\ |x| > R}} |x|^{-2\sigma} \le q_{\max} \left(\frac{R}{R-h}\right)^{2\sigma} \frac{4\pi (R - h)^{3 - 2\sigma}}{2\sigma - 3} = q_{\max}\,\mathrm{tail}_{\Z^3}(\sigma, N).$$
4. **Insuffisance de $q_{\max} = 1$ pour les pérovskites (`01_wyckoff_and_theta_audit.log` §3) :**
   Sur $20\,001 \le n \le 100\,000$ à $\sigma = 2{,}2$, la somme directe exacte de `perovA` vaut $1{,}4999\times$ celle de $\Z^3$ (et `perovB` $1{,}5001\times$, densité moyenne exacte $\frac{1\cdot 2 + 1\cdot 4 + 3\cdot 2}{8} = \frac32$). Dès $N = 20\,000$, la somme partielle `20001..100000` représente déjà $97{,}83\%$ de $1\times\mathrm{tail}_{\Z^3}(2{,}2, 20000)$, donc la vraie queue complète `20001..∞` de `perovA`/`perovB` **dépasse d'environ $46\%$** la borne non mise à l'échelle $1\times\mathrm{tail}_{\Z^3}$. Le facteur $q_{\max} = 4$ est donc indispensable (et $q_{\max} = 1$ est rigoureusement **faux / non sûr**).

---

## §1.2 & §1.4 Banc de 11 mutants contre `cert_check_g.rs` non modifié (`cf2b92a`)

Script : `run_mutants_v2.py`, journal brut : `02_mutants_cf2b92a.log` (`rc = 0`).
D'abord, les 7 certificats de référence (générés avec marge `pad = 0.02..0.03`) passent tous (`certified=True`), et **le piège `pad = 0` sur `cs [2.2395, 2.2405]` est reproduit exactement** (`cs` à `pad=0.02` : `certified=True`, `rc=0` ; `cs` à `pad=0.0` : `certified=False`, `rc=1`).

| Mutant | Modification injectée dans `cf2b92a` | Tests unitaires (`rustc --test`) | Exécution `cert_check_g` (certificat valide) | Diagnostic |
|---|---|---:|---|---|
| **Q1** | `q_max` retiré de `tail_upper` SEULEMENT (conservé sur C2) | PASS (10/10) | **REJETÉ par C2 (`rc=2`)** sur `perovA` (`tail=0.00907 < lower=0.03466`) et `cuprite` (`0.00907 < 0.01733`) | **Attrapé par C2.** Confirme que C2 bloque l'omission asymétrique sur `tail_upper`. |
| **Q2** | `q_max` retiré de C2 SEULEMENT + `perovA` réduit abusivement à `2.0` sur `tail_upper` | PASS (10/10) | **PASSE C2 et certifie (`rc=0`, `certified=True`)** avec une queue `0.0181` (2× trop petite) vs `lower=0.00867` | **Démontre §1.2 :** sans `q_max` des deux côtés, C2 est affaibli d'un facteur 4 et accepte une queue non sûre. |
| **M1** | **`q_max = 1.0` pour `perovA/B/O` dans `Material::q_max()`** (mutant exact cité en §1.4 !) | **PASS (10/10)** | **SURVIT : PASSE C2 (`pass`) ET CERTIFIE (`rc=0`, `certified=True`)** `perovA` et `perovB` avec queue 4× trop petite (`0.0511` au lieu de `0.2045` sur `perovB`, marge gonflée `0.0120` vs `0.00299`) ! | **ÉCHEC DE DÉTECTION (trou réel dans `cf2b92a`) :** `q_max` se simplifie dans C2 et C2 ne vérifie jamais $\max |q(x)| \le q_{\max}$. |
| **M2** | Charge Cu de `cuprite` inversée (`-1 → +1`, brise neutralité) | **REJETÉ (`rc=101`, 1 fail)** | **REJETÉ (`rc=1`, `certified=False`, `worst=-0.1728`)** | **Attrapé (unit + runtime).** |
| **M3** | Décalage `perovO` faussé `(1,1,0) → (1,0,0)` (site vide `3d`) | **REJETÉ (`rc=101`, 1 fail)** | **REJETÉ (`rc=1`, `certified=False`, `worst=-6.632`)** | **Attrapé (unit + runtime).** |
| **M4** | Parité `fcc` inversée (`pair → impair`) | **REJETÉ (`rc=101`, 1 fail)** | `rc=0` à `2.06` (car la somme impaire a $a(1)=6$ dominant dès $2.06$) | **Attrapé par test unitaire.** |
| **M5** | Parité `bcc` oublie la coordonnée `z` (`x%2 == y%2` seul) | **SURVIT (10/10 OK !)** | **REJETÉ (`rc=1`, `certified=False`, `worst=-1.082`)** | **Trou de test unitaire :** `coefficients_first_terms_f46_f47_materials` ne teste pas les couches nulles `n=1,2,5,6,7` de `bcc`. |
| **M6** | Site Cu de `cuprite` `(3,3,1) → (3,3,3)` | PASS (10/10) | `rc=0` (identique au bit près) | **Mutant équivalent pour la somme radiale** : $x \mapsto -x$ échange $1 \leftrightarrow 3 \pmod 4$ en conservant $x^2$, donc tout sous-ensemble de 4 classes impaires donne exactement les mêmes $a(n)$ pour tout $n \ge 1$. |
| **M6b** | Site Cu de `cuprite` `(3,3,1)` supprimé (3 Cu, non neutre) | **REJETÉ (`rc=101`, 1 fail)** | **REJETÉ (`rc=1`, `certified=False`, `worst=-0.0507`)** | **Attrapé (unit + runtime).** |
| **M7** | Inversion globale de signe sur `perovB` (`q → -q`) | **REJETÉ (`rc=101`, 1 fail)** | `rc=0` (attendu : $|Z(s)|$ est invariant par $Z \mapsto -Z$) | **Attrapé par test unitaire.** |
| **M8** | Charge `cs` mise à `2` avec `q_max = 1` (`|a(n)| = 2 r_3(n)`) | **REJETÉ (`rc=101`, 1 fail)** | **SURVIT AU C2 (`rc=0`, `certified=True`)** avec queue 2× trop petite (`worst=+0.00307` vs `+8.76e-4`) | **Confirme le même trou C2 que M1 :** C2 ne vérifie pas $\max |q(x)| \le q_{\max}$ à l'exécution. |

### Correctif défensif proposé (implémenté dans le commit suivant, séparé de ce constat)

1. Dans `exact_coefs`, suivre `max_site_abs_q = max |q(x)|` sur tous les sites non nuls énumérés ($|x|^2 \le N$) et vérifier dans **C2 à l'exécution** que `max_site_abs_q <= mat.q_max()` (coût nul, tue immédiatement **M1** et **M8** avec `C2 FAIL`, `rc = 2`).
2. Dans `mod tests`, ajouter les 7 matériaux F46/F47 (plus `wurtzite`) dans `tails_exceed_direct_sums_and_c2_lower_bounds`, et vérifier des tranches contiguës complètes `a[1..=16]` (incluant les couches nulles) dans `coefficients_first_terms_f46_f47_materials` (tue immédiatement **M5** en test unitaire).

---

*Revue V2 réalisée par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM), assistance IA déclarée. Aucun palier promu.*
