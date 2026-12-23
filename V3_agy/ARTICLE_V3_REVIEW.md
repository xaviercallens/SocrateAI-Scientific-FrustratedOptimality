# Vérification croisée V3 — Priorité 3 : Relecture des passages modifiés de l'article (`CHANGES_V2.md`, addenda 1–3, W4, et arbitrage sur `EN-3(b)`)

- **Consigne :** `program/CONSIGNE_AGY_V3_2026-12-23.md` (§3)
- **Commit de base (`origin/main`) :** `69916b7f4b1b3fe79fccc5e61b0cdb419711f0a5`
- **Plage auditée :** `30704fa..69916b7` (commits `b59fadc`, `a426387`, `42af5c8`, `27a54af`, `d5e48f6`)
- **Documents audités (en lecture seule — aucun fichier de `paper/` modifié) :**
  - `paper/article_charged_lattice_zeros.tex` (EN, fait foi)
  - `paper/article_charged_lattice_zeros_fr.tex` (FR, resynchronisé)
  - `paper/CHANGES_V2.md`
  - `paper/cristaux_a_la_main_fr.tex` & `paper/cristaux_a_la_main_check.py`
- **Date UTC :** `2026-12-23` (`12:51:15Z` – `12:52:19Z`)
- **Vérificateur & machine :** Antigravity / Gemini (Google), Linux 6.18.65 x86_64 (4 vCPUs, 15 GiB RAM), `Python 3.12.16`, `python-flint 0.9.0`. (`xelatex` non installé sur cette VM : audit des sources `.tex` et des sorties archivées, sans recompilation PDF.)
- **Politique de paliers :** **Aucun palier promu** par cet agent (seul Xav décide).

---

## Tableau de verdicts

| Passage modifié (`30704fa..69916b7`) | Verdict | Détail | Durée | Journal brut |
|---|---|---|---:|---|
| Résumé (EN l. 43–52, FR l. 43–54) : $T_2$ rationnel + statut V2 | **confirmé** | Conforme à `table3_closure/V2_REPORT.md` | — | `01_article_v3_checks.log` |
| Statut Thm 2 (EN l. 142–145, FR l. 155–158) | **confirmé** | `500` bits, série formelle, indice aux deux rayons $10^{-8}, 10^{-11}$, témoin négatif `1,9+9,4i` : correspond exactement à `table3_closure/02_f22b_independent.log` | — | `01_article_v3_checks.log` |
| Statut Thm 3 (EN l. 156–158, FR l. 170–172) | **confirmé** | 23 rectangles, Tchebychev + Cauchy–Hermite, `380` bits, total `6`, contrôle planté `t=68` : correspond exactement à `table3_closure/04_f37e_independent_full.log` | — | `01_article_v3_checks.log` |
| Paragraphe « How much evidence is this? » / « Quel poids de preuve ? » (témoin W4, `d5e48f6`) | **confirmé** | `5` graines, `17 sur 19` près $kT_2$, `10 sur 10` près $(k+\frac12)T_2$, post hoc, échec de l'attente préenregistrée, rejeu aveugle V2 : conforme à `E4/w4_descriptive_output.txt` et `V2_REVIEW.md` | — | `01_article_v3_checks.log` |
| Formules thêta, inversions de Jacobi et Mellin de CsCl & ZnS après le lemme 6 (`27a54af`) | **confirmé** | Revérifiées indépendamment en Arb 250 bits : inversions à `< 1,5e-73`, Madelung et $Z_X(4)$ à `10^{-18}` | `~3 s` | `01_article_v3_checks.log` |
| Puce *Protocole* par tour (fix EN-1, EN l. 403–405, FR l. 444–447) | **confirmé** | Conforme aux scripts `f37b.py`, `f37c.py`, `f40.py`, `f40_c2b.py` | — | — |
| Tableau 3 (lignes EN l. 433, 435 ; FR l. 478, 480) et **légende** (EN l. 441–442, FR l. 487–488) | **erreur trouvée (mineure, légende)** | Les lignes du tableau sont exactes, mais la légende dit *« supplies **the last two rows** »* / *« fournit **les deux dernières lignes** »* alors que `table3_closure/` fournit les **lignes 5 et 7** (la 8e et dernière ligne est `Thm 4` Lean, venue de `v2_gemini_2026-12-20/`) | — | — |
| Resynchronisation FR (fix FR-1, `42af5c8`) & ordre bibliographique (fix EN-3c) | **confirmé** | Parité exacte EN/FR : `\cite` (27), `\ref` (48), `\label` (22), environnements (46), décimaux ≥ 3 chiffres (82/82) ; 18/18 clés triées alphabétiquement | `< 1 s` | `01_article_v3_checks.log` |
| Compagnon (`cristaux_a_la_main_fr.tex` + `cristaux_a_la_main_check.py`) | **confirmé** | `COMP-1/2/3` et assertion `c*` bien appliqués ; script passe (`rc = 0`) | `< 1 s` | `01_article_v3_checks.log` |
| Arbitrage sur le désaccord du producteur au sujet d'**`EN-3(b)`** | **d'accord avec le producteur** *(pas un défaut)* | Voir §2 ci-dessous : les deux bornes (`< 4e-14` et `< 5e-14`) sont strictement vraies (écart max exact = `3,759e-14`) | `< 1 s` | `01_article_v3_checks.log` |

---

## 1. Erreur factuelle mineure trouvée dans la légende du tableau 3 (EN l. 441–442, FR l. 487–488)

Dans `paper/article_charged_lattice_zeros.tex` (lignes 441–442) :
> *"A fourth report (`v2_gemini_2026-12-21/table3_closure/`) supplies **the last two rows**."*

Et dans `paper/article_charged_lattice_zeros_fr.tex` (lignes 487–488) :
> *"Un quatrième rapport (`v2_gemini_2026-12-21/table3_closure/`) fournit **les deux dernières lignes**."*

**Inexactitude :** le tableau 3 comporte **8 lignes** :
- ligne 5 : `Thm 2, NaCl` $\leftarrow$ fournie par `table3_closure/` ;
- ligne 6 : `Thm 3, t > 11.1 T_2` $\leftarrow$ fournie par `v2_gemini_2026-12-21/` ;
- ligne 7 : `Thm 3, t <= 11.1 T_2` $\leftarrow$ fournie par `table3_closure/` ;
- ligne 8 *(dernière ligne)* : `Thm 4` (Lean) $\leftarrow$ fournie par `v2_gemini_2026-12-20/`, **pas** par `table3_closure/`.

**Correction proposée (pour le producteur / Xav ; non appliquée ici) :** remplacer *« supplies the last two rows »* par *« supplies the two rows previously left open (Theorem~\ref{thm:zeros} for NaCl and Theorem~\ref{thm:alignment} for $t\le11.1\,T_2$) »* (et de même en français).

---

## 2. Réponse à la question sur `EN-3(b)` (`CHANGES_V2.md`, ligne 12) : es-tu d'accord avec le producteur ?

**Réponse directe : oui, je suis d'accord avec le producteur pour dire qu'`EN-3(b)` n'est pas un défaut mathématique.**

Recalcul exact en arithmétique rationnelle exacte (`fractions.Fraction` + `arb`, `01_article_v3_checks.log`) de la distance $|c - p|$ entre les points imprimés au théorème 2 (l. 135–137) et les centres archivés (`e1b_results.json` pour NaCl, `e1_results2.json` pour ZnS et CsCl) :

| Cristal | Point imprimé $p$ (Thm 2) | Centre certifié $c$ | Exact $|c - p|$ | Soustraction `f64` | `< 4·10⁻¹⁴` ? | `< 5·10⁻¹⁴` ? |
|---|---|---|---:|---:|:---:|:---:|
| NaCl | `1.75209738616538 + 9.41645709877172 i` | `c = p` | **`0`** | `0.000e+00` | oui | oui |
| ZnS | `1.76173161316177 + 12.3044394673752 i` | `1.7617316131617681290 + 12.304439467375193626 i` | **`6.64293e-15`** | `7.324e-15` | oui | oui |
| CsCl | `1.85488414074901 + 45.3097119638443 i` | `1.8548841407490118574 + 45.309711963844337548 i` | **`3.75939e-14`** | `3.557e-14` | oui | oui |

- Les deux inégalités imprimées dans l'article (`< 5·10⁻¹⁴` au théorème 2 et `< 4·10⁻¹⁴` à la section 3) sont **toutes deux strictement vraies** : la décision du producteur de ne pas modifier le texte est donc entièrement justifiée.
- Deux remarques techniques mineures, sans appel à modification :
  1. L'argument de `CHANGES_V2.md` (*« Thm 2 covers three crystals (≤ 5e-14), l. 380 covers two (≤ 4e-14) »*) laisse entendre que le troisième cristal (NaCl) aurait nécessité de passer de `4e-14` à `5e-14`, alors que pour NaCl $|c - p| = 0$ : la borne `< 4·10⁻¹⁴` vaut donc aussi pour les trois. C'est uniquement pour éviter ce léger étonnement de lecture qu'`EN-3(b)` avait été classé en polissage cosmétique mineur (jamais en défaut bloquant).
  2. Les valeurs `7.3e-15` et `3.6e-14` inscrites dans `CHANGES_V2.md` viennent d'une soustraction en virgule flottante `f64` (`7.324e-15` et `3.557e-14`, affectée par l'arrondi binaire à 53 bits autour de `45.3`), alors que la soustraction décimale exacte donne `6.643e-15` et `3.759e-14`. Aucune borne n'est affectée.

---

## 3. Vérification détaillée des autres ajouts depuis le 22 décembre

1. **Témoin W4 dans « How much evidence is this? » / « Quel poids de preuve ? » (`d5e48f6`) :**
   - Tous les chiffres concordent exactement avec `experiments/F44_temoins/E4/w4_descriptive_output.txt` : `17 sur 19` près de $kT_2$ (`|off| <= 0.1`, graines 2, 4, 5 à signes opposés) et `10 sur 10` près de $(k+\frac12)T_2$ (`|off| >= 0.4`, graines 1, 3 à signes égaux), après le filtre `|Z| < 10⁻³` à $N = 400\,000$.
   - Les réserves épistémiques sont formulées avec une honnêteté exemplaire : *« floating-point scan, not a certified count »*, *« reading was made after the fact »*, *« preregistered expectation … failed »*.
   - Deux micro-nuances acceptables dans un résumé d'un paragraphe : (a) la fenêtre de W4 est $0{,}5 \le t \le 146$ contre $0 \le t \le 16{,}1\,T_2 \approx 145{,}942$ dans le théorème 3 (quasiment identique ; le contrôle positif NaCl rend exactement les 7 mêmes zéros) ; (b) lors du rejeu aveugle V2 (`F44_temoins/V2_REVIEW.md`), 3 scans sur 11 ont été relancés depuis zéro (`diff = 0`) et les 11/11 ont été réévalués à $N = 400\,000$ et recomptés à l'aveugle, retrouvant le même partage `17/19` et `10/10`.
2. **Formules thêta et Mellin de CsCl et ZnS ajoutées après le lemme 6 (`27a54af`) :**
   - Vérification indépendante complète en Arb 250 bits (`01_article_v3_checks.log`) :
     - inversions de Jacobi $\Theta_{\mathrm{CsCl}}(1/\tau)$ et $\Theta_{\mathrm{ZnS}}(1/\tau)$ exactes à $\le 1{,}5\times 10^{-73}$ pour $\tau \in \{1{,}0;\ 1{,}7;\ 2{,}3;\ 5{,}0\}$ ;
     - intégrale de Mellin imprimée $\pi^{-s}\Gamma(s)Z_X(s) = -\frac{1}{s} + \int_1^\infty (\tau^{s-1}(\Theta_X(\tau)-1) + \tau^{-s-1}\Theta_X(1/\tau))\,d\tau$ reproduit les constantes de Madelung $-\sqrt{3}\,Z_X(1/2)$ (`1.76267477307098840`, `1.63805505338878942`) et les valeurs à $s = 4$ (`-0.07357782505499479`, `-0.04722947067848197`) à $10^{-18}$ près.
3. **Resynchronisation FR (`42af5c8` + `27a54af` + `d5e48f6`) :**
   - Les 8 divergences majeures de `FR-1` sont toutes résolues (résumé, `c_2 > 0`, pôle/résidu de Mellin, *Quel poids de preuve ?* avec W4, 7 références bibliographiques, version/DOI, tableau 3, formules CsCl/ZnS).
   - Parité structurelle et numérique vérifiée par script : `\cite` = 27/27, `\ref` = 48/48, `\label` = 22/22, environnements = 46/46, décimaux ≥ 3 chiffres = 82/82 (hors intervalles entiers `[1,120]`/`[1,240]`).
4. **Compagnon pédagogique (`cristaux_a_la_main_fr.tex` & `cristaux_a_la_main_check.py`) :**
   - `COMP-1`, `COMP-2`, `COMP-3` et l'assertion `c*` (`COMP-4` partiel) sont mathématiquement corrects (y compris l'inégalité $1 + e^{-2\pi\tau}/(1-e^{-4\pi\tau}) \le (1+e^{-2\pi})/(1-e^{-4\pi})$ pour $\tau \ge 1$) et le script passe (`rc = 0`).

---

## Ce que ce rapport ne montre pas

1. **Aucune recompilation LaTeX / PDF locale :** `xelatex` n'est pas installé sur cette VM ; la mise en page visuelle des PDF régénérés (`article_charged_lattice_zeros.pdf`, `_fr.pdf`, `cristaux_a_la_main_fr.pdf`) n'a donc pas été contrôlée ici.
2. **Périmètre limité aux diff `30704fa..69916b7` :** les sections inchangées depuis le second rapport (`v2_gemini_2026-12-21/article_review_2/REPORT.md`) n'ont pas été relues intégralement.
3. **Hors périmètre :** relecture humaine des preuves et des références marquées `$^\dagger$`, et gel de la version Zenodo finale (`paper/RELEASE_CHECK.md`).

---

*Vérification croisée V3 (Priorité 3 — passages modifiés de l'article) réalisée par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM) le 2026-12-23, assistance IA déclarée. Aucun palier promu.*
