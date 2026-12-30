# VR-32 — Rapport de vérification indépendante V2 : lot `NIEMEIER-SUP`

- **Verdict global :** `accept_with_notes` (aucun palier promu — décision réservée à Xav).
- **Vérificateur V2 (assistance IA déclarée) :** Antigravity (`agy`), modèle Gemini (famille Google, distincte du producteur Claude / Anthropic).
- **Date UTC :** 2026-12-30 (début ~07:01 UTC, fin ~07:20 UTC).
- **Machine :** `Linux devbox 6.18.65 x86_64`, 4 vCPU, 15 GiB RAM.
- **Outils :** PARI/GP `2.15.4` (GMP 6.3.0), Python `3.12.16`, `mpmath 1.4.1`, `python-flint 0.9.0` (Arb).
- **Dépôt / référence vérifiée :** `xaviercallens/SocrateAI-Scientific-FrustratedOptimality`, branche `main` au commit `f44f7a56692da23d3791dc057350e2a8de7579d5` (PR #87 + PR #88). Gel PREREG producteur : commit `7ed1f6b`, `sha256(PREREG_NIEMEIER_SUP.md) = 4ba080ef85519882b47d0087f7f4313d0e13285e7991b3246504af61d53ab325` (vérifié conforme à `PREREG_NIEMEIER_SUP.md.sha256`).
- **Divulgation d'ordre de lecture (non aveugle) :** le propriétaire (Xav) a collé `RESULT_NIEMEIER_SUP.md` et déposé l'archive `Niemeier_sup.zip` directement dans l'invite avant la lecture de `V2_agy/BRIEF.md` sur `origin/main`. La présente vérification n'est donc **pas aveugle** vis-à-vis des résultats du producteur. En revanche, **tout le code de vérification (`vr32_verify_parigp.gp`, `vr32_verify_p4.py`) a été écrit à neuf** à partir des définitions mathématiques, sans importer aucun module du producteur, et les racines (Tâche 3) ont été recalculées avec un outil indépendant de `python-flint` (**PARI/GP 2.15.4**).

---

## Synthèse par tâche

| Tâche | Objet | Verdict V2 | Résumé |
|---|---|---|---|
| **1** | Lemme 1 (maximum global en $\theta = \pi$) | **confirmé** | Preuve analytique exacte vérifiée pas à pas (y compris $p=2,3$, $\sigma \to 12^+$, Deligne) + grille numérique $25 \text{ premiers} \times 4\ \sigma \times 2005\ \theta$ : **0 violation** sur 200 500 points. |
| **2** | Lemmes 2 et 3 (monotonie + forme close) | **confirmé** | Dérivations à la main exactes (signes compris) ; forme close vs série de Dirichlet ($N=6000$) et produit eulérien brut ($p \le 10^5$) conformes aux bornes de troncature ; identité automorphe $L_\lambda(\sigma) = L(\operatorname{Sym}^2\Delta, 2\sigma)/(L(\Delta,\sigma)\zeta(2\sigma-11))$ vérifiée. |
| **3** | Racines $\sigma^*(A_1^{24})$ et $\sigma^*(A_2^{12})$ | **confirmé** | Recalcul indépendant en PARI/GP 2.15.4 (60 chiffres, $P = 10^5$) avec borne d'erreur analytique rigoureuse : accord sur les **30 chiffres** du producteur (erreur $\le 1{,}03\cdot 10^{-30}$ et $6{,}32\cdot 10^{-29}$). |
| **4** | Passage « sup sur le tore » $\to \sigma^*$ | **confirmé partiel (D1)** | L'énoncé N1 est **mathématiquement vrai** (preuve complète reconstruite ci-dessous), mais le texte de `RESULT_NIEMEIER_SUP.md` n'en donne qu'une esquisse incomplète (4 étapes omises + détour superflu par la branche $< 2\pi$). |
| **5** | Non-atteinte (N3) et ordre (N4) | **confirmé** | Irrationalité de $\log 3/\log 2$ + unicité du Lemme 1 $\Rightarrow$ N3 ; $12{,}194127 < 12{,}569075 < 12{,}926342$ $\Rightarrow$ N4. |
| **6** | Zéro certifié P4 ($A_1^{24}$, $t \approx 231\,499$) | **confirmé** | Opérateur de Krawczyk indépendant (Arb, 220 bits) sur $F_2$ et $G - 1/\kappa(2)$ + principe de l'argument (`mpmath` 35 chiffres, indice $1{,}0$) ; **6/6 mutants décalés de $10^{-3}$ rejetés** (Krawczyk faux, $0 \notin f(B)$, indice $0$). |
| **7** | Cohérence avec `F21_niemeier` et `N3` | **confirmé** | Aucune contradiction ; écarts $U(2) - \sigma^*(A_1^{24}) = +0{,}0124$ et $U(3) - \sigma^*(A_2^{12}) = +0{,}0041$ entièrement expliqués par le remplacement de $L_\lambda(\sigma)$ par la borne de Deligne $\zeta(\sigma-11/2)^2$ dans le critère (ii) de F21. |
| **8** | Audit de `RESULT_NIEMEIER_SUP.md`, `LOG.md`, scripts | **notes (D1–D6)** | Deux défauts moyens (D1 preuve esquissée, D2 témoin positif $\kappa=1$ impossible et témoin négatif non consigné) et quatre mineurs/procéduraux (D3–D6). |

---

## Détail des vérifications

### Tâche 1 — Lemme 1 (maximum global en $\theta = \pi$)

Pour $\sigma > 12$, premier $p \ge 2$, $x = p^{-\sigma}$, $y = p^{11}x = p^{11-\sigma} \in (0, 1/2)$ et $u = p^{5{,}5}x = p^{5{,}5-\sigma} \in (0, 2^{-6{,}5})$, on écrit $z = x e^{i\theta}$ et
$$\operatorname{Re}\ell_p(z) = \ln|1 - z| + \ln|1 - p^{11}z| - \ln|1 - \tau(p)z + p^{11}z^2|.$$
1. **Numérateur.** Pour tout $a \in (0, 1)$,
   $$\frac{|1 - a e^{i\theta}|^2}{(1+a)^2} = \frac{1 - 2a\cos\theta + a^2}{(1+a)^2} = 1 - \frac{2a(1+\cos\theta)}{(1+a)^2}.$$
   En prenant $\frac{1}{2}\ln(\cdot)$ et en utilisant $\ln(1 - w) \le -w$ pour $w \in [0, 1)$, la perte sur $\ln|1 - p^{11}z|$ quand on quitte $\theta = \pi$ est au moins
   $$\Delta_{\text{num}} \ge \frac{y(1+\cos\theta)}{(1+y)^2}$$
   (et $\ln|1 - z| \le \ln(1+x)$ ajoute encore une perte positive $\ge \frac{x(1+\cos\theta)}{(1+x)^2} \ge 0$).
2. **Dénominateur.** Par la borne de Deligne $|\tau(p)| \le 2 p^{5{,}5}$, on factorise $1 - \tau(p)z + p^{11}z^2 = (1 - \alpha_p z)(1 - \bar{\alpha}_p z)$ avec $|\alpha_p| = p^{5{,}5}$, soit $\alpha_p = p^{5{,}5} e^{i\varphi_p}$. Alors
   $$-\ln|1 - \tau(p)z + p^{11}z^2| = \operatorname{Re}\sum_{k=1}^\infty \frac{\alpha_p^k + \bar{\alpha}_p^k}{k} z^k = \sum_{k=1}^\infty \frac{2\cos(k\varphi_p)}{k} u^k \cos(k\theta).$$
   Le gain du dénominateur par rapport à $\theta = \pi$ est donc majoré par
   $$\Delta_{\text{den}} \le \sum_{k=1}^\infty \frac{2}{k} u^k \bigl|\cos(k\theta) - (-1)^k\bigr|.$$
   En posant $\phi = \pi - \theta$, on a $\cos(k\theta) - (-1)^k = (-1)^k(\cos(k\phi) - 1) = (-1)^{k+1} 2\sin^2(k\phi/2)$. Par l'inégalité $|\sin(k\alpha)| \le k|\sin\alpha|$ (valable pour tout $k \in \mathbb{N}$ et $\alpha \in \mathbb{R}$),
   $$\bigl|\cos(k\theta) - (-1)^k\bigr| = 2\sin^2\!\left(\frac{k\phi}{2}\right) \le 2 k^2 \sin^2\!\left(\frac{\phi}{2}\right) = k^2(1 + \cos\theta).$$
   D'où
   $$\Delta_{\text{den}} \le (1 + \cos\theta) \sum_{k=1}^\infty 2k u^k = (1 + \cos\theta)\frac{2u}{(1-u)^2}.$$
3. **Domination uniforme pour tout $p \ge 2$ et tout $\sigma > 12$.** Comme $y/u = p^{5{,}5} \ge 2^{5{,}5} = 32\sqrt{2} \approx 45{,}2548$, $y < 1/2 \implies (1+y)^2 < 9/4 = 2{,}25$, et $u < 2^{-6{,}5} \implies (1-u)^2 > (1 - 2^{-6{,}5})^2 = 0{,}978024\dots$, le rapport perte/gain vérifie uniformément
   $$\frac{\Delta_{\text{num}}}{\Delta_{\text{den}}} \ge \frac{y}{2u} \cdot \frac{(1-u)^2}{(1+y)^2} > \frac{2^{5{,}5}}{2} \cdot \frac{0{,}978024}{2{,}25} \approx 9{,}8355 > 1.$$
   Pour $p = 3$, $y < 1/3$, $u < 3^{-6{,}5}$, le rapport dépasse $117$. Ainsi $\operatorname{Re}\ell_p(x e^{i\theta}) < \ell_p(-x)$ pour tout $\theta \not\equiv \pi \pmod{2\pi}$, avec égalité **uniquement** en $\theta \equiv \pi \pmod{2\pi}$. **La preuve analytique du Lemme 1 est entièrement valide** (et Deligne y est essentiel : il garantit $|\alpha_p| = p^{5{,}5}$ et donc $y/u = p^{5{,}5}$ ; la borne élémentaire de Rankin $|\tau(p)| = O(p^6)$ suffirait à $p$ grand, mais pas uniformément à $p = 2, 3$ sans constante explicite).

**Contrôle numérique indépendant (`vr32_verify_parigp.gp`, sortie dans `vr32_parigp_output.txt`) :**
Grille uniforme de 1 999 angles sur $(0, 2\pi) \setminus \{\pi\}$ plus 6 angles locaux $\pi + 10^{-j}$ ($j = 1,\dots,6$), pour tous les 25 premiers $p \le 100$ et $\sigma \in \{12{,}01 ; 12{,}2 ; 12{,}57 ; 13\}$ (200 500 évaluations) :
- `sigma=12.01`: `violations=0`, `min_drop=4.766e-8`, `p=2 loss/gain ratio=9.8826`
- `sigma=12.20`: `violations=0`, `min_drop=2.021e-8`, `p=2 loss/gain ratio=10.7738`
- `sigma=12.57`: `violations=0`, `min_drop=3.744e-9`, `p=2 loss/gain ratio=12.4741`
- `sigma=13.00`: `violations=0`, `min_drop=5.244e-10`, `p=2 loss/gain ratio=14.3220`

---

### Tâche 2 — Lemmes 2 et 3 (monotonie de $S$ et forme close)

1. **Lemme 2.** Pour $x = p^{-\sigma} \in (0, p^{-12})$ et $h_p(x) := \ln g_p(-x) = \ln(1+x) + \ln(1+p^{11}x) - \ln(1 + \tau(p)x + p^{11}x^2)$,
   $$h_p'(x) = \frac{1}{1+x} + \frac{p^{11}}{1+p^{11}x} - \frac{\tau(p) + 2 p^{11}x}{1 + \tau(p)x + p^{11}x^2}.$$
   Pour $\sigma > 12$ et $p \ge 2$ :
   - $p^{11}x < p^{-1} \le 1/2 \implies \frac{p^{11}}{1+p^{11}x} > \frac{2}{3}p^{11}$ ;
   - $|\tau(p) + 2p^{11}x| \le 2p^{5{,}5} + 2/p \le 2p^{5{,}5} + 1$ ;
   - $1 + \tau(p)x + p^{11}x^2 = |1 + \alpha_p x|^2 \ge (1 - p^{5{,}5}x)^2 > (1 - 2^{-6{,}5})^2 = 0{,}978024 > 0{,}978$.
   Donc $h_p'(x) > \frac{2}{3}p^{11} - \frac{2p^{5{,}5}+1}{0{,}978}$. La valeur minimale (atteinte en $p = 2$) vaut $1271{,}7652 > 0$, et la différence croît strictement avec $p$. Comme $\frac{d}{d\sigma} h_p(p^{-\sigma}) = -(\ln p) p^{-\sigma} h_p'(p^{-\sigma}) < 0$ (série dérivée uniformément convergente sur $[\sigma_0, \infty)$ pour tout $\sigma_0 > 12$), $S'(\sigma) < 0$ sur $(12, \infty)$. **Validé.**

2. **Lemme 3 (forme close).** Pour $\sigma > 12$,
   $$\prod_p (1 + p^{-\sigma}) = \frac{\zeta(\sigma)}{\zeta(2\sigma)}, \qquad \prod_p (1 + p^{11-\sigma}) = \frac{\zeta(\sigma-11)}{\zeta(2\sigma-22)}.$$
   Pour le dénominateur, la fonction de Liouville $\lambda(n) = (-1)^{\Omega(n)}$ est complètement multiplicative ($\lambda(p^k) = (-1)^k$), donc la série de Dirichlet $L_\lambda(s) := \sum_{n=1}^\infty \lambda(n)\tau(n)n^{-s}$ (absolument convergente pour $\operatorname{Re} s > 13/2$ par Deligne) admet le produit eulérien :
   $$L_\lambda(s) = \prod_p \left(\sum_{k=0}^\infty \tau(p^k)(-p^{-s})^k\right) = \prod_p \left(1 + \tau(p)p^{-s} + p^{11-2s}\right)^{-1},$$
   car la récurrence de Hecke $\tau(p^{k+1}) = \tau(p)\tau(p^k) - p^{11}\tau(p^{k-1})$ implique $\sum_{k\ge 0}\tau(p^k)X^k = (1 - \tau(p)X + p^{11}X^2)^{-1}$, évaluée en $X = -p^{-s}$. On retrouve exactement
   $$e^{S(\sigma)} = \frac{\zeta(\sigma)\zeta(\sigma-11)}{\zeta(2\sigma)\zeta(2\sigma-22)} L_\lambda(\sigma).$$
   *(Remarque structurelle vérifiée en complément :)* en multipliant les facteurs locaux de $L(\Delta, s)^{-1}$ et $L_\lambda(s)^{-1}$, on obtient $(1 - \alpha_p^2 p^{-2s})(1 - \beta_p^2 p^{-2s})$, d'où la factorisation purement automorphe $L_\lambda(s) = \frac{L(\operatorname{Sym}^2\Delta, 2s)}{L(\Delta, s)\zeta(2s-11)}$.

3. **Test numérique indépendant (`vr32_parigp_output.txt`) :**
   Comparaison entre $S_{\text{closed}}$ (forme close, $L_\lambda$ en produit eulérien sur les $9\,592$ premiers $p \le 10^5$, queue rigoureuse $\le 2{,}001\,P^{6{,}5-\sigma}/(\sigma-6{,}5)$), $S_{\text{dir}}$ ($L_\lambda$ en série de Dirichlet $N = 6000$, queue de Deligne $\le 2 N^{7-\sigma}/(\sigma-7)$) et le produit eulérien brut $S_{\text{eu}}$ ($p \le 10^5$, sans forme close au numérateur) :

   | $\sigma$ | $S_{\text{closed}}$ | Borne queue $S_{\text{closed}}$ | $|S_{\text{closed}} - S_{\text{dir}}(6000)|$ | Borne queue Dir. | $|S_{\text{closed}} - S_{\text{eu}}(10^5)|$ |
   |---|---|---|---|---|---|
   | `12.1941` | `1.424478641457716` | $1{,}19\cdot 10^{-29}$ | $4{,}79\cdot 10^{-25}$ | $9{,}15\cdot 10^{-21}$ | $3{,}55\cdot 10^{-2}$ (attendu $\sim 4{,}8\cdot 10^{-2}$) |
   | `12.5691` | `0.705654637934840` | $1{,}49\cdot 10^{-31}$ | $1{,}80\cdot 10^{-26}$ | $3{,}27\cdot 10^{-22}$ | $1{,}92\cdot 10^{-4}$ (attendu $\sim 2{,}2\cdot 10^{-4}$) |
   | `12.8000` | `0.525985341607212` | $1{,}00\cdot 10^{-32}$ | $2{,}38\cdot 10^{-27}$ | $4{,}21\cdot 10^{-23}$ | $9{,}86\cdot 10^{-6}$ (attendu $\sim 1{,}1\cdot 10^{-5}$) |

   La lenteur de $S_{\text{eu}}$ à $12{,}1941$ confirme l'utilité de la forme close du Lemme 3. Le contrôle non tordu $-\log G(12{,}8)$ vaut `0.63579582724746916200027166997392172` (queue $\le 1{,}00\cdot 10^{-32}$), identique aux 32 chiffres du producteur (`[0.63579582724746916200027166997392 +/- 7.64e-33]`).

---

### Tâche 3 — Recalcul indépendant des racines en PARI/GP 2.15.4

Commande : `gp -q -s 128M experiments/NIEMEIER_SUP/V2_agy/vr32_verify_parigp.gp` (précision 60 chiffres, $P = 100\,000$, 9 592 premiers, 12,0 s).
Pour la borne d'erreur sur la racine : par le Lemme 2, $|S'(\sigma)|$ est minoré par son seul terme en $p = 2$, à savoir $|S'(\sigma)| \ge (\ln 2) 2^{-\sigma} (\frac{2}{3}\cdot 2^{11} - \frac{2\cdot 2^{5{,}5}+1}{0{,}978})$, qui vaut $\ge 0{,}1451$ près de $12{,}569$ et $\ge 0{,}1881$ près de $12{,}194$. Par le théorème des accroissements finis, $|\sigma^* - \sigma^*_{\text{PARI}}| \le \delta_S / \inf |S'|$.

| Réseau | $h$ | Cible $1/\kappa(h)$ | Racine PARI/GP (V2) | Borne d'erreur V2 | Encadrement Arb producteur (`RESULT_NIEMEIER_SUP.json`) | Accord |
|---|---|---|---|---|---|---|
| $A_1^{24}$ | 2 | $1365/674$ | **`12.56907475897405163909206314858780995`** | $\le 1{,}03\cdot 10^{-30}$ | `[12.5690747589740516390920631486 +/- 3.49e-29]` (largeur $3{,}23\cdot 10^{-29}$) | **30/30 chiffres** |
| $A_2^{12}$ | 3 | $910/219$ | **`12.19412678602763187294651883703046907`** | $\le 6{,}32\cdot 10^{-29}$ | `s_minus=…188369 ± 1.33e-29`, `s_plus=…188371 ± 2.52e-29` (largeur $1{,}62\cdot 10^{-28}$) | **30/30 chiffres** |

---

### Tâche 4 — Passage du « sup sur le tore » à $\sigma^*$ (audit de complétude)

1. **Verdict mathématique sur N1 : l'énoncé est VRAI.** Voici l'argument complet manquant dans `RESULT_NIEMEIER_SUP.md` :
   - **Équivalence $Z_N(s) = 0 \iff G(s) = 1/\kappa(h)$ pour $\operatorname{Re} s > 12$ :** $\zeta(s)$ et $\zeta(s-11)$ ne s'annulent pas pour $\operatorname{Re} s > 12$ (produits eulériens absolument convergents) ; $L(\Delta, s)$ ne s'annule pas non plus pour $\operatorname{Re} s > 13/2$ (Deligne donne $|\alpha_p p^{-s}| = p^{11/2 - \sigma} < 1$, donc chaque facteur local est non nul et le produit converge absolument).
   - **(a) Aucun zéro pour $\sigma > \sigma^*$ :** par le Lemme 1 et le Lemme 2, pour tout $s = \sigma + it$ avec $\sigma > \sigma^*$,
     $$|G(\sigma+it)| = \prod_p |g_p(p^{-\sigma - it})| \le \prod_p g_p(-p^{-\sigma}) = e^{S(\sigma)} < e^{S(\sigma^*)} = \frac{1}{\kappa(h)},$$
     donc $G(s) \ne 1/\kappa(h)$. **Remarque importante :** cet argument par le module ne fait **aucun appel** à la condition de branche $\sum m_p(\sigma^*) < 2\pi$ (qui n'était nécessaire que si l'on passait par $\Lambda_\sigma(z) = \ln(1/\kappa)$).
   - **(b) Existence de zéros arbitrairement proches de $\sigma^*$ par la gauche :** on définit sur le demi-plan ouvert $\Omega = \{\operatorname{Re} s > 12\}$ le relèvement de Bohr $G(s;\omega) := \prod_p g_p(p^{-s}\omega_p)$ pour $\omega = (\omega_p)_p \in \mathbb{T}^\infty$, et on pose $H(s) := G(s; \omega^*) - 1/\kappa(h)$ en $\omega^* = (-1, -1, \dots)$.
     - $H$ est holomorphe sur $\Omega$ (convergence normale de $\sum_p |\ln g_p(p^{-s}\omega_p)|$ sur tout compact de $\Omega$, uniformément en $\omega \in \mathbb{T}^\infty$).
     - $H(\sigma^*) = e^{S(\sigma^*)} - 1/\kappa(h) = 0$, et par le Lemme 2, $H'(\sigma^*) = S'(\sigma^*) e^{S(\sigma^*)} < 0$, donc $H \not\equiv 0$ et $\sigma^*$ est un **zéro simple isolé** de $H$.
     - Pour tout $\varepsilon \in (0, \sigma^* - 12)$ assez petit pour que $\overline{D}(\sigma^*, \varepsilon) \subset \Omega$ ne contienne aucun autre zéro de $H$, soit $m_\varepsilon := \min_{|s-\sigma^*|=\varepsilon} |H(s)| > 0$.
     - Par convergence uniforme en $(s, \omega) \in \overline{D}(\sigma^*,\varepsilon) \times \mathbb{T}^\infty$, on choisit $P$ tel que $\sup_{\overline{D}\times\mathbb{T}^\infty} |G(s;\omega) - G_P(s;\omega)| < m_\varepsilon/3$. Par continuité uniforme du produit fini $G_P$, il existe $\eta > 0$ tel que $|\omega_p + 1| < \eta$ ($\forall p \le P$) $\implies \sup_{\overline{D}} |G_P(s;\omega) - G_P(s;\omega^*)| < m_\varepsilon/3$.
     - Par le théorème de Kronecker (indépendance linéaire des $\{\ln p : p \le P\}$ sur $\mathbb{Q}$), il existe des $t \in \mathbb{R}$ arbitrairement grands (et même d'ensemble de densité inférieure strictement positive) tels que $|p^{-it} + 1| < \eta$ pour tout $p \le P$.
     - Alors $|(G(s+it) - 1/\kappa(h)) - H(s)| < m_\varepsilon \le |H(s)|$ sur $|s - \sigma^*| = \varepsilon$. Par le théorème de Rouché, $s \mapsto G(s+it) - 1/\kappa(h)$ possède un unique zéro simple $s_t \in D(\sigma^*, \varepsilon)$, donc $\rho_t = s_t + it$ est un zéro de $Z_N$ avec $\operatorname{Re} \rho_t > \sigma^* - \varepsilon$. D'où $\sup \operatorname{Re} \rho = \sigma^*$.

2. **Verdict sur le texte du producteur (défaut D1) :** dans `RESULT_NIEMEIER_SUP.md`, cette démonstration est réduite à une seule phrase (*« pas de zéro à droite de la racine (majoration et branche), et des zéros qui s'en approchent (Kronecker, Hurwitz) »*). Les quatre points (convergence uniforme en $\omega$, non-constance $H'(\sigma^*) < 0$, non-annulation de $\zeta\cdot\zeta$ et $L(\Delta,s)$, inutilité de la branche $< 2\pi$) manquent explicitement. L'argument écrit n'était donc **pas complet** en l'état, bien que complétable sans nouvel ingrédient.

---

### Tâche 5 — Non-atteinte (N3) et ordre (N4)

- **N3 :** si $Z_N(\sigma^* + it) = 0$ pour un $t \in \mathbb{R}$, alors $|G(\sigma^*+it)| = 1/\kappa(h) = \prod_p g_p(-p^{-\sigma^*})$. Comme chaque facteur vérifie $|g_p(p^{-\sigma^*-it})| \le g_p(-p^{-\sigma^*})$ avec égalité stricte seulement en $p^{-it} = -1$ (Lemme 1), on doit avoir $2^{-it} = -1$ et $3^{-it} = -1$, soit $t \ln 2 = (2m+1)\pi$ et $t \ln 3 = (2n+1)\pi$ avec $m, n \in \mathbb{Z}$, d'où $\frac{\ln 3}{\ln 2} = \frac{2n+1}{2m+1} \in \mathbb{Q}$, absurde ($2^{|2n+1|} = 3^{|2m+1|}$ contredit l'unicité de la décomposition en facteurs premiers). **Validé.**
- **N4 :** nos racines certifiées en PARI/GP donnent $12{,}194127 < 12{,}569075 < 12{,}926342 = \sigma^*(\text{Leech})$ (F8-A3). **Validé.**

---

### Tâche 6 — Zéro certifié P4 ($A_1^{24}$ près de $t \approx 231\,499$) et mutants

Script indépendant : `vr32_verify_p4.py` (sortie brute dans `vr32_p4_output.txt`, 52,1 s, aucun import producteur).
1. **Certification par opérateur de Krawczyk en Arb (220 bits, $N = 120\,000$, borne de queue de Deligne indépendante $\ln n \le 37 n^{0{,}01}$)** sur boîte $B$ de demi-côté $r = 10^{-8}$ centrée en $s_0 = 12{,}49430394133093951308 + 231499{,}0508177986700787 i$ :
   - Sur $F_2(s) = \zeta(s)\zeta(s-11) - \frac{674}{1365} L(\Delta, s)$ : $K(s_0, B) \subset \operatorname{int}(B)$ (`max |K-s0| = 1.064e-14 < 1e-8`), encadrement certifié :
     $$s^* \in [12{,}4943039413309 \pm 5{,}02\cdot 10^{-14}] + [231499{,}0508177986701 \pm 3{,}20\cdot 10^{-14}] i, \quad \operatorname{Re} s^* > 12{,}4943039413309288.$$
   - Sur $G(s) - \frac{1365}{674}$ : $K(s_0, B) \subset \operatorname{int}(B)$ (`max |K-s0| = 1.530e-14 < 1e-8`), même encadrement certifié ($\operatorname{Re} s^* > 12{,}4943039413309242$).
   - **Comparaison avec `ZERO_h2.json` :** `N(s0,B) = [12.494303941330939513 +/- 5.80e-19] + [231499.050817798670078690 +/- 7.94e-19]j` est strictement contenu dans notre boîte de Krawczyk (accord à 19 chiffres).
2. **Contrôle indépendant par principe de l'argument (`mpmath` 1.4.1, 35 chiffres, $N=4000$, $r = 10^{-8}$) :**
   - Boîte vraie : indice d'enroulement `= 1.0` (`max |darg| = 0.1651 rad`).
   - Boîte mutante décalée de $+10^{-3}$ en $\operatorname{Re}$ : indice `= -1.07e-43` (zéro).
3. **Mutants de boîte décalée de $10^{-3}$ (Krawczyk Arb) :**
   - `shift Re +1e-3`, `shift Re -1e-3`, `shift Im +1e-3` testés sur $F_2$ et sur $G - 1/\kappa(2)$ : **6/6 rejetés** (`inside=False`, et `0 in f(B) = False` pour tous les six).

---

### Tâche 7 — Cohérence avec `F21_niemeier` et `N3`

- **Aucune contradiction :** F21 partie B certifiait des demi-plans sans zéro $U(2) = 12{,}582$ et $U(3) = 12{,}199$ (grille de pas $0{,}001$). Nos racines exactes $12{,}569075 < 12{,}582$ et $12{,}194127 < 12{,}199$ sont strictement en dessous. Le zéro P4 ($12{,}4943$) améliore le record $12{,}4360$ de F21/N3 tout en restant sous $12{,}5691$.
- **Explication quantitative de l'écart $U(h) - \sigma^*$ (`vr32_parigp_output.txt`) :** le critère (ii) de F21 (`experiments/F21_niemeier/PREREG.md` §3) résout $m(\sigma) := \frac{\zeta(2\sigma)\zeta(2\sigma-22)}{\zeta(\sigma)\zeta(\sigma-11)\zeta(\sigma-11/2)^2} > \kappa(h)$, ce qui revient à majorer $|L(\Delta, s)|$ par $\zeta(\sigma - 11/2)^2$ séparément du numérateur. Ses seuils exacts (avant arrondi sur la grille $0{,}001$) sont :
  - $h = 2$ : $12{,}581464$ (arrondi grille $12{,}582$), écart $+0{,}012389$ au-dessus de $\sigma^*(A_1^{24})$ ;
  - $h = 3$ : $12{,}198242$ (arrondi grille $12{,}199$), écart $+0{,}004115$ au-dessus de $\sigma^*(A_2^{12})$.
  La seule différence entre $1/m(\sigma)$ et $E(\sigma)$ est le remplacement de $L_\lambda(\sigma)$ par $\zeta(\sigma - 11/2)^2$ : à $\sigma^*(A_1^{24})$, $L_\lambda = 1{,}003647$ contre $\zeta^2 = 1{,}015949$ (excès $+1{,}23\ \%$) ; à $\sigma^*(A_2^{12})$, $L_\lambda = 1{,}004655$ contre $\zeta^2 = 1{,}020952$ (excès $+1{,}62\ \%$). L'écart est donc **100 % expliqué**.

---

### Tâche 8 — Audit de `RESULT_NIEMEIER_SUP.md`, `LOG.md` et défauts classés

| ID | Gravité | Cible | Constat |
|---|---|---|---|
| **D1** | **Moyen** | `RESULT_NIEMEIER_SUP.md` (§ Preuves à la main) | Passage tore $\to \sigma^*$ (N1) réduit à une esquisse d'une phrase (4 étapes manquantes : convergence uniforme en $\omega$, $H'(\sigma^*) < 0$, non-annulation de $\zeta\zeta$ et $L(\Delta)$, inutilité de la condition de branche $< 2\pi$). À rédiger complètement avant toute publication. |
| **D2** | **Moyen** | `PREREG_NIEMEIER_SUP.md` (§ Témoins) & `RESULT_NIEMEIER_SUP.md` | Le témoin positif prescrit au PREREG (« remettre $\kappa = 1$ pour retrouver $\sigma^*(\text{Leech})$ ») est **mathématiquement impossible** : $E(\sigma) > 1$ pour tout $\sigma > 12$ ($E(12{,}9263) = 1{,}5779$, $E(20) = 1{,}0020$), car Leech est frustré ($z_2 = -1, z_{p\ge 3} = +1$). `certify.py` l'a substitué par $-\log G(12{,}8)$ (qui est valide), sans le signaler dans `RESULT` ni `LOG`. Le témoin négatif du PREREG ($h=2$ avec $\kappa(3)$ $\Rightarrow$ P3 échoue) n'est ni scripté ni consigné. |
| **D3** | **Mineur** | `LOG.md`, `PREREG_NIEMEIER_SUP.md` | Écarts procéduraux déclarés honnêtement dans `LOG.md` : tag `prereg/NIEMEIER_SUP` non poussé (seul le sha256 producteur `4ba080ef…` / commit `7ed1f6b` fait foi, sans relecture humaine préalable) ; recoupement F21/N3 après coup (`LL-55`) ; tour non aveugle pour P3. |
| **D4** | **Mineur** | `certify.py:29` | Le commentaire `# sum_p m_p = -log G(s)` assimile $-\log G(\sigma)$ à $\sum_p m_p(\sigma)$, alors que pour $\tau(p) > 0$ le facteur de $\Delta$ entre avec signe négatif dans $-\log G(\sigma)$. Sans impact sur les résultats : notre majoration rigoureuse indépendante $\sum_p(\arcsin x + \arcsin y + 2\arcsin u)$ reste sous $2\pi$ ($0{,}7935$ et $2{,}1004$), et la condition de branche est superflue (D1). |
| **D5** | **Mineur** | `ZERO_h2.json`, `search_zero.py`, `prefiltre/pre.c` | (a) `ZERO_h2.json` sérialise `"np.float64(...)"` (repr NumPy 2.x) ; (b) la recherche `search_zero.py` est en Python/NumPy `float64` (pas en Rust comme évoqué au PREREG) avec constante grossière `1000` dans $\ln n \le 1000 n^{0,01}$ (valide, max réel $100/e \approx 36{,}79$) ; (c) `prefiltre/pre.c` utilise une fonction imbriquée GCC (`int cmp` dans `main`, non C standard) et ne score que 8 premiers $3 \le p \le 23$ alors que pour $h=3$ même l'alignement parfait jusqu'à $p = 41$ reste sous la cible ($1{,}4209 < 1{,}4244$ à $\sigma = 12{,}01$ ; il faut au moins $p \le 43$). |
| **D6** | **Info** | P5 & P6 | P5 est honnêtement déclarée « non concluant » ($t \le 10^6$), P6 « non faite » (traitée en VR-33). |

---

## Ce que nous n'avons PAS vérifié

1. Nous n'avons **pas** ré-exécuté `certify.py`, `search_zero.py` ni `prefiltre/pre.c` du producteur (les valeurs numériques ont été vérifiées par nos propres scripts indépendants en PARI/GP 2.15.4, `mpmath 1.4.1` et Krawczyk Arb).
2. Nous n'avons **pas** vérifié en Lean `ComplexZero.lean` du dépôt Ramanujan (hors périmètre de VR-32).
3. Nous n'avons **pas** vérifié les trois autres candidats flottants de `ZERO_h2.json` entre $12{,}470$ et $12{,}474$ (seul le zéro certifié à $12{,}4943$ l'a été).
4. **Note séparée hors verdict VR-32 (piste exploratoire palier X transmise au producteur) :** en dehors du verdict ci-dessus, un essai exploratoire LLL (`qflll` en PARI/GP) a produit trois candidats de zéros de $A_2^{12}$ ($h=3$) dans $\operatorname{Re} s > 12$ (dès $t \approx 4{,}08\cdot 10^7$, $\operatorname{Re} s \approx 12{,}0049$, et jusqu'à $\operatorname{Re} s \approx 12{,}0252$ vers $t \approx 3{,}33\cdot 10^9$). Par respect strict de la règle *Producteur $\neq$ Vérificateur*, ces candidats ne sont **pas** inclus dans le présent dossier V2 et seront transmis séparément au producteur pour une éventuelle certification Arb indépendante.

---

## Fichiers livrés dans `experiments/NIEMEIER_SUP/V2_agy/` et empreintes

- `vr32_verify_parigp.gp` — script indépendant PARI/GP (Tâches 1, 2, 3, 7)
- `vr32_parigp_output.txt` — sortie brute archivée de PARI/GP
- `vr32_verify_p4.py` — script indépendant Krawczyk Arb + principe de l'argument `mpmath` + 6 mutants (Tâche 6)
- `vr32_p4_output.txt` — sortie brute archivée de la Tâche 6
- `REPORT.md` — le présent rapport

*Vérification V2 (VR-32) réalisée par Antigravity (`agy`, Gemini) sur `devbox`, assistance IA déclarée. Aucun palier promu.*
