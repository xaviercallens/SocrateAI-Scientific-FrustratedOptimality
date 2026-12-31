# VR-33 — Recherche d'antériorité pour le lot `NIEMEIER-SUP` (P6)

- **Réalisée par (assistance IA déclarée) :** Antigravity (`agy`), modèle Gemini (famille Google), sur `devbox`.
- **Date UTC :** 2026-12-30 (07:05–07:20 UTC).
- **Dépôt / référence :** `xaviercallens/SocrateAI-Scientific-FrustratedOptimality`, `main @ f44f7a5` (PR #87 + PR #88).
- **Périmètre :** uniquement `experiments/NIEMEIER_SUP/LIT_agy/REPORT.md`. Aucun contact avec des auteurs. Aucun palier promu.
- **Codes de lecture (`LL-20 §4`) :**
  - **`(L)`** = lu en texte intégral (HTML arXiv complet lu dans cette session, ou rapport VR-29 déjà vérifié sur texte intégral dans ce dépôt).
  - **`(S)`** = lu en résumé / extrait (abstract arXiv, extrait PDF indexé ou notice OEIS).
  - **`(U)`** = non trouvé / non lu en texte intégral (jamais cité de mémoire comme preuve).

---

## 1. Synthèse des verdicts (E1 à E5)

| ID | Énoncé | Verdict VR-33 | Base documentaire principale |
|---|---|---|---|
| **E1** | $Z_N(s) = Z_{\text{Leech}}(s) + 24h \cdot L(\Delta, s)$ pour tout réseau de Niemeier $N$ de nombre de Coxeter $h$ (via $\theta_N = E_{12} + c\Delta$) | **connu** (conséquence directe immédiate de la formule $\theta_N = E_4^3 + (24h - 720)\Delta$ et de la transformée de Mellin) | Nagaoka–Takemori 2015 `(L)`, eq. (4) ; Nebe 2012 `(L)`, Thm. 2.13 & 2.15 ; Conway–Sloane 1999, Table 16.1 p. 407 `(S via NT15)` ; OEIS A056947/A008408 `(S)`. |
| **E2** | Changement de signe de $\kappa(h) = 1 - 691h/2730$ entre $h=3$ et $h=4$ et son effet sur les zéros de $Z_N$ dans $\operatorname{Re} s > 12$ | **non trouvé** pour le changement de signe de $\kappa(h)$ et la séparation frustré / non frustré des zéros ; en revanche, l'**existence d'une infinité de zéros dans $\operatorname{Re} s > 12$** pour les 24 réseaux est **conséquence directe de Bohr (1911, 1918) / Righetti (`1601.05212v3` `(L)`, Thm. A & B)** (et **non** littéralement de Booker–Thorne 2014 ni Righetti `1412.6331` tels qu'énoncés — voir §2.2 !) | Righetti `1601.05212v3` `(L)`, Thm. A & B ; Righetti `1412.6331` `(S)` ; Booker–Thorne `1306.6362` `(S)`. |
| **E3** | Formule exacte de $\sigma^*(N)$ pour $A_1^{24}$ et $A_2^{12}$ comme racine de $\sum_p \log g_p(-p^{-\sigma}) = \log(1/\kappa)$, et forme close $\frac{\zeta(\sigma)\zeta(\sigma-11)}{\zeta(2\sigma)\zeta(2\sigma-22)} L_\lambda(\sigma)$ | **non trouvé** pour les réseaux de Niemeier et cette équation spécifique ; la **méthode générale** de détermination exacte de $\sigma^*$ sur le tore de Bohr pour une combinaison de deux produits eulériens est **connue** (Bombieri–Mueller 2008, Bombieri–Ghosh 2011) ; l'identité locale $L_\lambda(s) = L(\operatorname{Sym}^2\Delta, 2s)/(L(\Delta,s)\zeta(2s-11))$ est une **conséquence algébrique directe** du produit d'Euler du carré symétrique (Lau–Liu–Wu `(S)`). | Bombieri–Ghosh 2011 `(S / L via VR-29)` Thm. 7 & §6 ; Bombieri–Mueller 2008 `(S)` ; Righetti `1506.05716v2` `(S / L via VR-29)`. |
| **E4** | Valeurs numériques $\sigma^*(A_1^{24}) = 12{,}569\dots$ et $\sigma^*(A_2^{12}) = 12{,}194\dots$ | **non trouvé** | 0 occurrence mathématique dans toutes les requêtes Web/arXiv (ne prouve pas l'inexistence dans une source non indexée). |
| **E5** | Non-atteinte de $\sigma^*$ pour $A_1^{24}$ et $A_2^{12}$ | **non trouvé** pour ces deux réseaux spécifiquement ; mécanisme général (unicité sur le tore + indépendance sur $\mathbb{Q}$ des $\log p$) relevant de Bohr 1918 / Righetti `1601.05212v3` `(L)`. | Righetti `1601.05212v3` `(L)`, Thm. B eq. (1). |

---

## 2. Analyse détaillée par énoncé

### 2.1. Énoncé E1 — Formule $Z_N(s) = Z_{\text{Leech}}(s) + 24h \cdot L(\Delta, s)$

**Verdict : `connu` (conséquence directe immédiate de l'expression standard de $\theta_N$ dans $M_{12}(\mathrm{SL}_2(\mathbb{Z}))$ et de la transformation de Mellin).**

- **S. Nagaoka & S. Takemori (2015)**, *Notes on theta series for Niemeier lattices*, `arXiv:1504.06715v1`, §3.2, eq. (4) **`(L)`** :
  > *« Let $\mathcal{L}$ be a Niemeier lattice. It is known that if the Coxeter number of $\mathcal{L}$ is $h$, then the $q$-expansion of $\vartheta_{\mathcal{L}}^{(1)}$ is given as follows: $\vartheta_{\mathcal{L}}^{(1)} = 1 + 24h\cdot q + \cdots$. Since $\vartheta_{\mathcal{L}}^{(1)} \in \mathbb{Z}[E_4^{(1)}, \Delta]$, the form $\vartheta_{\mathcal{L}}^{(1)}$ can be expressed as (4) $\vartheta_{\mathcal{L}}^{(1)} = (E_4^{(1)})^3 + (24h - 720)\Delta$. »*
  En §2.6, les auteurs renvoient à Conway & Sloane (*Sphere Packings, Lattices and Groups*, 3e éd., Springer, 1999, p. 407, Table 16.1, `(S)` via citation). Le cas Leech ($\omega$, $h = 0$, Table 1) donne $\vartheta_{\text{Leech}} = E_4^3 - 720\Delta$, d'où $\vartheta_N - \vartheta_{\text{Leech}} = 24h \cdot \Delta$. En utilisant $E_4^3 = E_{12} + \frac{432000}{691}\Delta$ (soit $E_{12} - \frac{65520}{691}\Delta = \vartheta_{\text{Leech}}$) et en appliquant la transformée de Mellin (classique de Hecke : $E_{12} \leftrightarrow \frac{65520}{691}\zeta(s)\zeta(s-11)$, $\Delta \leftrightarrow L(\Delta, s)$), on obtient directement E1 pour $\operatorname{Re} s > 12$.
- **G. Nebe (2012)**, *Boris Venkov's Theory of Lattices and Spherical Designs*, `arXiv:1201.1834v1`, §2.3 Thm. 2.13 et §2.4 Thm. 2.15 **`(L)`** : établit $\theta_L \in \mathbb{C}[E_4, \Delta]_{12}$ pour tout réseau pair unimodulaire de dimension 24 et rappelle le théorème de Venkov (1978) montrant que toutes les composantes du système de racines partagent le même nombre de Coxeter $h = |\operatorname{Min}(L)|/24$.
- **A. Laurinčikas (2018)**, *A Bohr–Jessen Type Theorem for the Epstein Zeta-Function*, *Results Math.* **73**, 148, §2 eq. (1)–(2), p. 5 **`(S)`** : écrit la décomposition générale $\zeta(s; Q) = \zeta(s; E_Q) + \zeta(s; F_Q)$ en série d'Eisenstein (combinaison de produits de fonctions $L$) plus série de forme parabolique pour toute forme quadratique de dimension paire $n \ge 4$.
- **OEIS A056947 & A008408** **`(S)`** : donnent explicitement $\theta_N(z) = E_{12}(z) + (24h - \frac{65520}{691})\Delta(z)$ en citant Conway & Sloane (1988).
- *(Non lus en texte intégral :)* Conway–Sloane 3e éd. ch. 7 et 16 **`(U)`**, Serre *A Course in Arithmetic* ch. VII **`(U)`**, Venkov 1978 **`(U)`**.

---

### 2.2. Énoncé E2 — Changement de signe de $\kappa(h)$ et existence de zéros dans $\operatorname{Re} s > 12$ (rectification importante sur P6 !)

1. **Changement de signe de $\kappa(h) = 1 - 691h/2730$ entre $h=3$ et $h=4$ et effet sur les zéros :** **`non trouvé`**. Aucune source lue ne relève le seuil $2730/691 \approx 3{,}95$ pour la distribution des zéros de $Z_N(s)$ à droite de 12 (séparant les cas non frustrés $h \in \{2, 3\}$ des cas à cible négative $h \ge 4$).
2. **Existence d'une infinité de zéros dans $\operatorname{Re} s > 12$ pour les 24 réseaux — précision critique sur la conjecture P6 du PREREG :**
   Le PREREG (P6) supposait que l'existence de zéros dans $\operatorname{Re} s > 12$ pour les 23 réseaux de Niemeier relevait directement de **Righetti (`arXiv:1412.6331`)** ou **Booker–Thorne (`arXiv:1306.6362`)**. L'examen précis des énoncés montre une **subtilité essentielle sur les abscisses de convergence** :
   - **A. R. Booker & F. Thorne (2014)**, *Zeros of $L$-functions outside the critical strip*, *Algebra & Number Theory* **8**(9), 2027–2042, `arXiv:1306.6362` **`(S)`** (abstract + extraits p. 2027, 2031–2032) :
     > *« For instance, we prove that if $f \in S_k(\Gamma_1(N))$ is a classical holomorphic modular form whose $L$-function does not vanish for $\operatorname{Re}(s) > (k+1)/2$, then $f$ is a Hecke eigenform. »*
     Cet énoncé vise les **formes paraboliques** $f \in S_k$ (ou des combinaisons de fonctions $L$ automorphes **de même abscisse de convergence** normalisée $\sigma_a = 1$). Or $\theta_N \in M_{12}(\mathrm{SL}_2(\mathbb{Z}))$ n'est pas parabolique : en posant $s' = s - 11$ (pour ramener $\operatorname{Re} s > 12$ à $\operatorname{Re} s' > 1$), on obtient
     $$Z_N(s' + 11) = \frac{65520}{691}\,\zeta(s'+11)\,\zeta(s') + \left(24h - \frac{65520}{691}\right) L(\Delta, s'+11).$$
     Sur $\operatorname{Re} s' \ge 1$, **seul $\zeta(s')$ a pour abscisse $\sigma_a = 1$** ; les deux autres facteurs $\zeta(s'+11)$ (abscisse $-10$) et $L(\Delta, s'+11)$ (abscisse $-9/2$ par Deligne) sont **absolument convergents, bornés et non nuls** sur tout le demi-plan fermé $\operatorname{Re} s' \ge 1$ !
   - **M. Righetti (2016)**, *Zeros of combinations of Euler products for $\sigma > 1$*, *Monatsh. Math.* **180**(2), 337–356, `arXiv:1412.6331` **`(S)`** (abstract) :
     > *« Let $N \ge 1$, $F_1(s), \dots, F_N(s)$ be as above and $P(X_1, \dots, X_N)$ be a non-monomial polynomial with coefficients in the ring of $p$-finite Dirichlet series absolutely converging for $\sigma \ge 1$; then $P(F_1(s), \dots, F_N(s))$ has infinitely many zeros for $\sigma > 1$. »*
     Là encore, pour $N = 1$ ($F_1(s') = \zeta(s')$), les coefficients $\zeta(s'+11)$ et $L(\Delta, s'+11)$ ne sont **pas $p$-finis** (ils dépendent d'une infinité de premiers), donc l'énoncé de Righetti (2016) ne s'applique pas *littéralement* sans adaptation.
   - **Conséquence directe beaucoup plus élémentaire :** l'existence d'une infinité de zéros de $Z_N(s)$ dans $\operatorname{Re} s > 12$ pour **les 24 réseaux** (quel que soit le signe de $\kappa(h) \ne 0$) est en réalité **une conséquence directe du théorème d'équivalence de Bohr (Bohr 1918, Satz 4 ; cité et énoncé comme Theorem A & Theorem B dans M. Righetti, *On Bohr's equivalence theorem*, `arXiv:1601.05212v3` `(L)`, §1)** combiné au fait classique que $\log \zeta(1 + \varepsilon + it)$ prend toutes les valeurs complexes quand $\varepsilon \to 0^+$ (Bohr 1911 ; Titchmarsh *Theory of the Riemann Zeta-Function* §11.4 `(U)`), tandis que $\log\frac{L(\Delta, s'+11)}{\zeta(s'+11)}$ reste uniformément borné par $O(1)$ sur $\operatorname{Re} s' \ge 1$. Il convient donc de **ne pas citer Booker–Thorne (2014) ni Righetti (2016) comme donnant littéralement E2** sans préciser ce point sur les abscisses ; la vraie référence de fond pour l'existence est **Bohr (1911, 1918)** (exposé dans Righetti `1601.05212v3` `(L)` Thm. A–B).

---

### 2.3. Énoncé E3 — Formule exacte de $\sigma^*(N)$ et forme close avec torsion de Liouville $L_\lambda$

**Verdict : `non trouvé` pour l'équation de $\sigma^*(A_1^{24}), \sigma^*(A_2^{12})$ et la forme close $E(\sigma)$ ; `connu` pour la méthode générale (tore de Bohr sur 2 produits eulériens) et `conséquence directe` pour le lien $L_\lambda \leftrightarrow L(\operatorname{Sym}^2\Delta)$.**

1. **Méthode générale de calcul exact de $\sigma^*$ pour deux produits eulériens :**
   - **E. Bombieri & J. Mueller (2008)**, *On the zeros of certain Epstein zeta functions*, *Forum Math.* **20**(2), 359–385 **`(S)`** (via Righetti `1506.05716v2` et Lee `1204.6297`) : densité des parties réelles des zéros dans $[1, \sigma^*]$ pour certaines fonctions d'Epstein binaires (combinaison de deux fonctions $L$ de Hecke).
   - **E. Bombieri & A. Ghosh (2011)**, *Around the Davenport–Heilbronn function*, *Russian Math. Surveys* **66**(2), 221–270 **`(S / L via VR-29)`** : Theorem 7 (§5.1) et §6 calculent exactement $\sigma^* = 2{,}3822861089\dots$ pour la fonction de Davenport–Heilbronn $f(s, \tau_-)$ en résolvant une équation explicite sur les premiers issue du tore de Bohr pour une combinaison de **deux** produits eulériens (cf. audit VR-29 de ce dépôt, constat F2).
   - **M. Righetti (2017)**, *On the density of zeros of linear combinations of Euler products for $\sigma > 1$*, *Algebra & Number Theory* **11**(9), 2131–2163, `arXiv:1506.05716v2` **`(S / L via VR-29)`** : Theorem 1.4 (p. 3) exclut les droites verticales isolées de zéros pour $N = 2$ produits eulériens orthogonaux ; Theorem 1.6 (p. 5) caractérise la densité jusqu'à $\sigma^*$.
   - **Y. Lee (2014)**, *On the zeros of Epstein zeta functions*, *Forum Math.* **26**(6), 1807–1836, `arXiv:1204.6297` **`(S)`** : traite les formes quadratiques binaires ($n = 2$), pas les réseaux pairs unimodulaires en dimension 24.
   - **C. Schmeller (2021)**, *Uniform distribution of zero ordinates of Epstein zeta-functions*, thèse Univ. Würzburg, `https://d-nb.info/1249073561/34` **`(S)`** : les extraits indexés montrent que la thèse considère explicitement la fonction zêta d'Epstein du **réseau de Leech $L_{24}$** et la fonction $L$ de $\tau$ de Ramanujan, dans le cadre de la distribution uniforme des ordonnées de zéros (en citant Hejhal 1987 et Lee 2014). **Point d'attention :** le PDF complet n'ayant pas été lu (`(S)` seulement), cette thèse doit être vérifiée avant toute revendication forte d'antériorité sur les zéros d'Epstein en dimension 24.
2. **Torsion de Liouville $L_\lambda(\Delta, s)$ et carré symétrique :**
   - En écrivant le facteur local de $L(\Delta, s)$ sous la forme $(1-\alpha_p p^{-s})^{-1}(1-\beta_p p^{-s})^{-1}$ avec $\alpha_p\beta_p = p^{11}$, le produit local de $L(\Delta, s)^{-1} L_\lambda(\Delta, s)^{-1}$ vaut $(1-\alpha_p^2 p^{-2s})(1-\beta_p^2 p^{-2s})$. En rapprochant du facteur local standard du carré symétrique $L(\operatorname{Sym}^2\Delta, 2s)^{-1} = \prod_p (1-\alpha_p^2 p^{-2s})(1 - p^{11-2s})(1-\beta_p^2 p^{-2s})$ (cf. Y.-K. Lau, J. Liu & J. Wu, *Coefficients of symmetric square $L$-functions*, eq. (1.3)–(1.5) **`(S)`**), on obtient immédiatement
     $$L_\lambda(\Delta, s) = \frac{L(\operatorname{Sym}^2\Delta, 2s)}{L(\Delta, s)\,\zeta(2s - 11)}.$$
     Nous n'avons pas trouvé de référence utilisant cette identité pour évaluer $\sigma^*$ d'un réseau de Niemeier, mais l'identité algébrique elle-même sur les facteurs d'Euler est élémentaire et standard.

---

### 2.4. Énoncés E4 et E5 — Valeurs `12,569…` / `12,194…` et non-atteinte de $\sigma^*$

- **E4 (`non trouvé`) :** aucune occurrence mathématique des valeurs `12.569` ou `12.194` associées aux réseaux de Niemeier, aux fonctions zêta d'Epstein ou à la fonction $\tau$ de Ramanujan dans les requêtes Web et arXiv effectuées (tous les résultats retournés pour `"12.569"` concernaient des articles de psychologie/biologie sans rapport).
- **E5 (`non trouvé` spécifiquement pour $A_1^{24}, A_2^{12}$) :** aucun article trouvé démontrant la non-atteinte de $\sigma^*$ pour les réseaux de Niemeier. En revanche, l'outil général qui relie les valeurs prises sur une droite verticale $\sigma = \sigma_0$ à l'adhérence des séries Bohr-équivalentes (et donc montre qu'un maximum unique atteint uniquement en $(-1, -1, \dots)$ sur le tore n'est atteint par aucun $t \in \mathbb{R}$ par indépendance sur $\mathbb{Q}$ des $\log p$) est standard : **Bohr (1918, Satz 3)**, repris comme **Theorem B eq. (1)** dans **Righetti (`arXiv:1601.05212v3` `(L)`)** :
  > *« If moreover $\Lambda$ has an integral basis $B$, [...] and $V_f(\sigma_0)$ is the set of values taken by $f(s)$ on the vertical line $\sigma = \sigma_0 > \alpha$, then $\overline{V_f(\sigma_0)} = \{g(\sigma_0) \mid g \sim f\}$. »*

---

## 3. Journal des requêtes et ce qui n'a PAS été cherché

### 3.1. Requêtes exécutées (2026-12-30, 07:09–07:14 UTC)

Base utilisée : recherche Web Google indexant arXiv (`math.NT`, `math.AG`, `math.MG`), MSP, Cambridge Core, ResearchGate, Math-Net.Ru, DNB, OEIS ; lectures en texte intégral via `browse` sur les versions HTML d'arXiv ; relecture des dossiers internes `experiments/LIT_REVIEW_2026-12/SIGMA_STAR_PRIOR_ART.md`, `EPSTEIN_ZEROS.md`, `BOHR_INFINITE_ZEROS.md` et `V2_agy_VR29/REPORT.md`.

| # | Requête exacte | Résultats examinés | Sources notables |
|---|---|---|---|
| 1 | `"Niemeier" "Epstein zeta" "zeros" "12"` | 12 | aucun hit pertinent (énergie potentielle `2105.07868`) |
| 2 | `"Epstein zeta" "even unimodular" "zeros" "Re(s)" OR "half-plane"` | 11 | `2105.07868`, `srfp311t1.com/epstein.pdf` (inaccessible) |
| 3 | `"Leech lattice" "Epstein zeta" "zeros" "Ramanujan" "691"` | 11 | aucun hit sur les zéros d'Epstein |
| 4 | `"12.569" OR "12.194" "Niemeier" OR "Epstein" OR "Ramanujan"` | 11 | 0 résultat mathématique |
| 5 | `"Righetti" "Zeros of combinations of Euler products" "1412.6331" OR "1506.05716"` | 12 | `1412.6331` `(S)`, `1506.05716v2` `(S + L via VR-29)` |
| 6 | `"Liouville" "Ramanujan" "tau" "symmetric square" "zeta" "product"` | 11 | Lau–Liu–Wu `(S)` |
| 7 | `"Booker" "Thorne" "zeros of modular forms" OR "L-functions" "Re(s) > 1"` | 11 | `1306.6362` `(S)` |
| 8 | `"Bombieri" "Ghosh" "supremum" OR "zeros" "Epstein" OR "Dirichlet series" "half-plane"` | 11 | Bombieri–Ghosh 2011 `(S + L via VR-29)` |
| 9 | `"Conway" "Sloane" "Niemeier" "E_12" OR "691" "theta" "Coxeter"` | 12 | Nagaoka–Takemori `1504.06715v1` **`(L)`**, OEIS A056947 `(S)` |
| 10 | `"Conrey" "Ghosh" "zeros of Dirichlet series" "modular" OR "Delta" OR "Ramanujan"` | 11 | `1306.6362` MSP `(S)` |
| 11 | `"Leech" OR "Niemeier" "Epstein zeta" "Re(s) > 12" OR "12." "zeros"` | 11 | Laurinčikas 2018 `(S)`, Steuding `(S)` |
| 12 | `"2730" "691" "Niemeier" OR "Coxeter" OR "Leech" "theta"` | 11 | 0 hit sur le changement de signe de $\kappa(h)$ |
| 13 | `"1306.6362" "Booker" "Thorne" "Zeros of L-functions outside the critical strip"` | 15 | `1306.6362` `(S)`, Nakamura–Pańkowski `1501.02045` `(S)` |
| 14 | `"Bombieri" "Mueller" "2008" "zeros" "Epstein" "dense"` | 15 | Bombieri–Mueller 2008 `(S)`, Lee `1204.6297` `(S)` |
| 15 | `"Sepulcre" "Vidal" "zeros" "Dirichlet series" "supremum" OR "half-plane"` | 15 | Sepulcre–Vidal `1801.08035v2` `(S)` |
| 16 | `"Liouville" "L-function" "symmetric square" "Euler product" "1 + a_p" OR "tau(p)"` | 0 | 0 résultat |
| 17 | `"Schmeller" "Uniform distribution of zero ordinates of Epstein" "Leech"` | 12 | **C. Schmeller 2021** `d-nb.info/1249073561/34` `(S)` |
| 18 | `"Serre" "A Course in Arithmetic" "691" "theta" "unimodular" OR "Leech"` | 11 | secondaire seulement |
| 19 | `"Conway" "Sloane" "Niemeier" "24h" OR "691" "196560" "theta"` | 11 | secondaire seulement |
| 20 | `"Liouville" "symmetric square" "L(s, f)" "Euler product" OR "twist"` | 11 | Fouvry–Ganguly 2014 `(S)` |
| 21 | `"Venkov" "Niemeier" "Coxeter" "24h" OR "theta" "modular form"` | 20 | Nebe `1201.1834v1` **`(L)`**, `math/9805132` `(S)` |
| 22–28 | Requêtes ciblées complémentaires (`Schmeller`, `Conway-Sloane ch.7`, `Nakamura-Pańkowski`, `Hejhal`, `Rankin`, `Lee 2014`, `1412.6331`) | ~90 | confirmation des sources ci-dessus ; 0 nouveau hit sur E2–E5 |

**Textes lus en intégralité `(L)` dans cette session :**
1. S. Nagaoka & S. Takemori, `arXiv:1504.06715v1` (*Notes on theta series for Niemeier lattices*)
2. G. Nebe, `arXiv:1201.1834v1` (*Boris Venkov's Theory of Lattices and Spherical Designs*)
3. M. Righetti, `arXiv:1601.05212v3` (*On Bohr's equivalence theorem*)
*(Complétés par les sources déjà lues en intégralité dans le rapport interne `V2_agy_VR29/REPORT.md` : Bombieri–Ghosh 2011, Righetti `1506.05716v2`, Lee `1204.6297`, Sepulcre–Vidal `1805.02041`.)*

### 3.2. Ce qui n'a PAS été cherché ou lu en texte intégral (limites explicites)

1. **Bases non consultées :** **MathSciNet** (accès payant absent), **zbMATH Open** (pas d'interrogation directe de la base), **Google Scholar** (accès direct bloqué). Toute conclusion `non trouvé` est donc une **absence d'antériorité connue au sens faible**, jamais une preuve d'originalité absolue.
2. **Textes intégraux non accessibles/non lus :**
   - **C. Schmeller (2021)**, *Uniform distribution of zero ordinates of Epstein zeta-functions* (`d-nb.info/1249073561/34`, PDF non lu) — **priorité n° 1 à lire en texte intégral** avant toute publication, car les extraits mentionnent explicitement le réseau de Leech $L_{24}$ et $L(\Delta, s)$ ;
   - **M. Righetti (2016)**, *Zeros of combinations of Euler products for $\sigma > 1$*, thèse Univ. Genova (PDF non téléchargé) et PDF de `1412.6331` (`browse` bloqué sur les PDF arXiv) ;
   - **A. R. Booker & F. Thorne (2014)**, PDF intégral de `1306.6362` (lu seulement par résumé et extraits indexés) ;
   - **D. A. Hejhal (1987)** (*Zeros of Epstein zeta functions and supercomputers*, Proc. ICM Berkeley 1986) et **R. A. Rankin** (articles sur les zéros de formes d'Epstein) — non lus ;
   - **Conway & Sloane**, *Sphere Packings, Lattices and Groups* (3e éd., ch. 7 & 16) et **J.-P. Serre**, *A Course in Arithmetic* (ch. VII) — non lus directement (seulement via citations `(L)`).
   - **`srfp311t1.com/epstein.pdf`** (apparu dans la requête 2 sous le titre *A Unified Analytic Theory of Epstein Zeta Functions for Even Unimodular Lattices*) — PDF non accessible via `browse`, origine/statut éditorial non vérifiés.

---

*Recherche VR-33 réalisée par Antigravity (`agy`, Gemini) sur `devbox`, assistance IA déclarée. Aucun palier promu.*
