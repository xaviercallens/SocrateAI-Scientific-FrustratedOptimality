# Design — Application quantique de la double échelle (Axe A2 / F7) : codes de grille bosoniques multimodes (GKP) & Axe A2-Sp

**Date :** 14 décembre 2026  
**Statut :** Document de conception uniquement (**aucun code implémenté**, aucun fichier `lean/` ou `rust/` modifié, `experiments/F8_decisive/PREREG.md` et `experiments/F7_dualscale_solver/PREREG.md` conservés intacts).  
**Référence croisée :** `xaviercallens/SocrateAI-Scientific-QuantumComputing#1` (QC Stream 2 — chantier W2).  
**Section LaTeX prête à intégrer (brouillon) :** [`paper/draft_bosonic_gkp_application_fr.tex`](../../paper/draft_bosonic_gkp_application_fr.tex).

---

## 1. Objet : ancrer la double échelle et `frustopt` sur une application quantique vérifiable

Dans `paper/optimisation_frustree_programme_fr.tex` (section 3 et section 5), le cadre *à double échelle* et le solveur Rust `rust/frustopt` (F7) sont formulés comme un objet purement mathématique autour de l'involution de Poisson des séries thêta de réseaux de covolume un :

$$\theta_L(\alpha) = \alpha^{-d/2}\,\theta_{L^*}(1/\alpha), \qquad L \in \mathcal{L}_d,\ \alpha > 0.$$

Ce document spécifie le pont exact qui relie cette involution, le théorème d'obstruction ($\Phi_d > 0$ pour $d \in \{3, 5, 6, 7\}$) et la méthodologie de certification Arb de l'**Axe A2** ($\Phi_3 \ge t > 0$) à une application physique et algorithmique concrète : **la conception de codes correcteurs d'erreurs bosoniques de Gottesman–Kitaev–Preskill (GKP) multimodes** [GKP01, CEA22, RSG22].

---

## 2. Pont mathématique exact : dualité $L \leftrightarrow L^*$ = transformée symplectique $q \leftrightarrow p$

### 2.1 Espace de phase symplectique et identité thêta exacte (Tier L)

Soit un système de $m \ge 1$ oscillateurs harmoniques (modes bosoniques) d'espace de phase $\mathbb{R}^{2m}$ (dimension **paire** $d = 2m$) muni de la forme symplectique canonique $\omega(u, v) = u^\top J v$, avec

$$J = \begin{pmatrix} 0 & I_m \\ -I_m & 0 \end{pmatrix} \in O(2m) \cap \mathrm{Sp}(2m, \mathbb{R}), \qquad J^\top = -J,\ J^2 = -I_{2m}.$$

Dans la formulation en réseaux des codes GKP multimodes (Gottesman–Kitaev–Preskill 2001, *Phys. Rev. A* 64, 012310, `arXiv:quant-ph/0008040` **[Tier L]** ; Conrad–Eisert–Arzani 2022, *Quantum* 6, 648, `arXiv:2109.14645`, §2 et §5 **[Tier L]** ; Royer–Singh–Girvin 2022, *PRX Quantum* 3, 010335, `arXiv:2201.12337` **[Tier L]**) :

1. Un **code stabilisateur GKP** encodant un espace logique de dimension $D \in \mathbb{N}^*$ est défini par un réseau plein $\Lambda \subset \mathbb{R}^{2m}$ **symplectiquement entier**, c'est-à-dire $\omega(u, v) \in \mathbb{Z}$ pour tous $u, v \in \Lambda$, soit $\Lambda \subseteq \Lambda^\perp$, où le **dual symplectique** (réseau des opérateurs logiques) vaut
   $$\Lambda^\perp := \{ w \in \mathbb{R}^{2m} : \omega(w, u) \in \mathbb{Z}\ \forall u \in \Lambda \} = J \Lambda^*,$$
   avec $\Lambda^* = \{ w \in \mathbb{R}^{2m} : \langle w, u \rangle \in \mathbb{Z}\ \forall u \in \Lambda \}$ le dual euclidien usuel. Le covolume vérifie $\det(\Lambda) = D$, $\det(\Lambda^\perp) = 1/D$ et $[\Lambda^\perp : \Lambda] = D^2$.
2. **Invariance exacte des longueurs par $J \in O(2m)$ :** comme la transformée symplectique canonique $J$ (échange des quadratures $q \leftrightarrow p$, c.-à-d. transformée de Fourier quantique sur chaque mode) est une **isométrie euclidienne** ($\|J v\|_2 = \|v\|_2$), les séries thêta du dual symplectique et du dual euclidien sont **identiques** :
   $$\theta_{\Lambda^\perp}(\alpha) = \theta_{\Lambda^*}(\alpha) \qquad \forall \alpha > 0.$$
3. **Involution à double échelle exacte en espace de phase :** la formule sommatoire de Poisson se transporte verbatim à la dualité symplectique $q \leftrightarrow p$ :
   - Pour tout réseau de covolume un $L \in \mathcal{L}_{2m}$ :
     $$\theta_L(\alpha) = \alpha^{-m}\,\theta_{L^\perp}(1/\alpha).$$
   - Pour un code stabilisateur GKP général de dimension logique $D$ (réseau stabilisateur $\Lambda$, réseau logique $\Lambda^\perp$) :
     $$\theta_{\Lambda^\perp}(\alpha) = D\,\alpha^{-m}\,\theta_{\Lambda}(1/\alpha).$$
   En posant les réseaux normalisés au covolume un $\tilde{\Lambda} = D^{-1/(2m)}\Lambda$ et $\tilde{\Lambda}^\perp = D^{1/(2m)}\Lambda^\perp = J \tilde{\Lambda}^*$, on retrouve exactement le lemme de réflexion (`lem:reflection`) :
   $$r_{\tilde{\Lambda}^\perp}(\alpha) = r_{\tilde{\Lambda}}(1/\alpha).$$

### 2.2 Rôle de $\theta_L(\alpha)$ dans la correction d'erreurs gaussiennes (Tier L)

Sous un canal de bruit de déplacement gaussien isotrope $\mathcal{N}(0, \sigma^2 I_{2m})$ de paramètre d'échelle inverse $\alpha = (2\pi\sigma^2)^{-1}$ (`arXiv:2109.14645`, §5–6 **[Tier L]**) :
- Le décodeur de vraisemblance maximale par classes (*coset MLD*) évalue des fonctions thêta de réseaux décalées sur $\Lambda$ et $\Lambda^\perp$.
- Les bornes d'union et de Bhattacharyya sur la probabilité d'erreur logique sont contrôlées par $\theta_{\Lambda^\perp}(\alpha) - 1$ : à faible bruit ($\alpha \to \infty$), la performance est gouvernée par la norme minimale logique $\lambda_1(\Lambda^\perp)$ (et son nombre de contact), tandis qu'à fort bruit ou sur l'enveloppe d'énergie finie duale ($\alpha \to 0$), l'identité de Poisson symplectique bascule le contrôle sur $\theta_\Lambda(1/\alpha)$ (le réseau stabilisateur $\Lambda$).
- Ainsi, un réseau $L \in \mathcal{L}_{2m}$ de frustration nulle ($\Phi_{2m} = 0$) minimise simultanément cette borne thêta gaussienne à **tous les niveaux de bruit** $\alpha > 0$, sans compromis entre régimes.

---

## 3. Distinction mathématique critique : codes scalés autoduaux $\mathcal{L}_{2m}^{\mathrm{Sp}}$ vs codes GKP généraux

Une erreur classique consiste à confondre l'espace de tous les réseaux de covolume un $\mathcal{L}_{2m}$ et le sous-espace des réseaux **symplectiquement autoduaux** (codes GKP *scalés* $\Lambda = \sqrt{D}\,L_0$ avec $L_0 = L_0^\perp$, c'est-à-dire $L_0 = S\mathbb{Z}^{2m}$ pour $S \in \mathrm{Sp}(2m, \mathbb{R})$). Il faut distinguer deux indices :

1. **Tout réseau symplectiquement autodual est euclidiennement isodual :**  
   Si $L_0 = L_0^\perp = J L_0^*$, alors $L_0^* = -J L_0 \cong L_0$ (isométrique puisque $-J \in O(2m)$), d'où $\theta_{L_0^*}(\alpha) = \theta_{L_0}(\alpha)$ identiquement pour tout $\alpha > 0$.
2. **Frustration symplectique ambiante $\Phi_{2m}^{\mathrm{amb,Sp}}$ (comparaison au plancher euclidien global $m_\alpha = \inf_{\mathcal{L}_{2m}} \theta_L(\alpha)$) :**
   $$\Phi_{2m}^{\mathrm{amb,Sp}} := \inf_{L \in \mathcal{L}_{2m}^{\mathrm{Sp}}} \sup_{\alpha > 0} \bigl[\log\theta_L(\alpha) - \log m_\alpha\bigr] \ge \Phi_{2m}.$$
   - **Conséquence rigoureuse en $m = 3$ modes ($d = 6$) :** d'après `experiments/F7_dualscale_solver/out_obstruct.txt` et le corollaire `cor:dims`, $E_6$ est l'unique réseau le plus dense en dimension 6 ($\lambda(E_6) \approx 1{,}665366$, contact $72$) tandis que son dual $E_6^*$ est strictement moins dense ($\lambda(E_6^*) \approx 1{,}601249$, contact $54$). Par conséquent $E_6 \notin \mathcal{L}_6^{\mathrm{Sp}}$ et
     $$\Phi_6^{\mathrm{amb,Sp}} \ge \Phi_6 > 0.$$
     Aucun code GKP scalé à 3 modes ne peut atteindre le plancher thêta euclidien $m_\alpha$ simultanément à toutes les échelles (et déjà pas en $\alpha \to \infty$ face à $E_6$).
3. **Frustration symplectique intrinsèque $\Phi_{2m}^{\mathrm{Sp}}$ (restreinte à $\mathcal{L}_{2m}^{\mathrm{Sp}}$) :**
   $$\Phi_{2m}^{\mathrm{Sp}} := \inf_{L \in \mathcal{L}_{2m}^{\mathrm{Sp}}} \sup_{\alpha > 0} \bigl[\log\theta_L(\alpha) - \log m_\alpha^{\mathrm{Sp}}\bigr], \qquad m_\alpha^{\mathrm{Sp}} := \inf_{L \in \mathcal{L}_{2m}^{\mathrm{Sp}}} \theta_L(\alpha).$$
   - **Point de vigilance épistémique (anti-surdéclaration) :** sur $\mathcal{L}_{2m}^{\mathrm{Sp}}$, la réflexion $L \mapsto L^*$ préserve déjà $\theta_L$, de sorte que le théorème d'obstruction `thm:obstruction` ne force **pas** automatiquement $\Phi_6^{\mathrm{Sp}} > 0$. Déterminer si $\Phi_6^{\mathrm{Sp}} = 0$ (atteint par un réseau symplectique extrémal unique en 6D, cf. Conway–Sloane 1994 / Bergé) ou si $\Phi_6^{\mathrm{Sp}} > 0$ (changement de minimiseur symplectique en fonction de $\alpha$) est une **question ouverte (Tier C)** directement testable dans `frustopt` grâce à la paramétrisation de Siegel ci-dessous.
4. **Codes GKP non scalés (symplectiquement entiers généraux $\Lambda \subsetneq \Lambda^\perp$, non isoduaux) et bruit anisotrope $(q, p)$ :**  
   Dès que le code GKP n'est pas un multiple scalaire d'un réseau symplectiquement autodual (par ex. codes CSS asymétriques ou bruit biaisé $\sigma_q \neq \sigma_p$), $\tilde{\Lambda}$ et $\tilde{\Lambda}^\perp$ sont deux réseaux distincts de $\mathcal{L}_{2m}$ échangés par l'involution $\alpha \leftrightarrow 1/\alpha$, et le compromis minimax complet de `frustopt` s'applique sans dégénérescence.

---

## 4. Cartographie par nombre de modes $m$ ($d = 2m$) — Statut épistémique strict

| Modes $m$ | Dim $d = 2m$ | Réseau candidat | $\lambda(L)$ / contact (covol. 1) | $\lambda(L^*)$ / contact | Statut de $\Phi_{2m}$ et $\Phi_{2m}^{\mathrm{amb,Sp}}$ | Référence & Tier |
|---|---|---|---|---|---|---|
| **1** | 2 | $A_2$ (hexagonal GKP) | $1{,}154701$ / $6$ | $1{,}154701$ / $6$ | $\Phi_2 = \Phi_2^{\mathrm{Sp}} = 0$ (réseaux) | Montgomery 1988 **[Tier L, peer-reviewed]** ; unicité périodique cond. `openai/math` + `arXiv:2611.06278` (preprints non relus) |
| **2** | 4 | $D_4$ (2-mode GKP) | $1{,}414214$ / $24$ | $1{,}414214$ / $24$ | $\Phi_4^{[1/8,8]} \approx 8{,}54 \times 10^{-15}$ en $D_4$ ; $\Phi_4 = 0$ annoncé sur réseaux | `frustopt` U3 (`out_lattice4.txt`, **[Tier X]**) ; Royer–Singh–Girvin 2022 `arXiv:2201.12337` **[Tier L]** ; Luo–Wei `arXiv:2609.37615` (29 sept. 2026, **preprint non relu**) |
| **3** | 6 | $E_6$ vs $E_6^*$ (non isodual) | $1{,}665366$ / $72$ | $1{,}601249$ / $54$ | **$\Phi_6^{\mathrm{amb,Sp}} \ge \Phi_6 > 0$** (obstruction) ; $\Phi_6^{\mathrm{Sp}}$ ouvert | `out_obstruct.txt` + `cor:dims` (**[Tier L/C]**) ; **cible Axe A2-Sp** (certification Arb + recherche `frustopt` sur $\mathbb{H}_3$) |
| **4** | 8 | $E_8$ (4-mode GKP) | $2{,}000000$ / $240$ | $2{,}000000$ / $240$ | $\Phi_8 = \Phi_8^{\mathrm{Sp}} = 0$ (toutes config. périodiques) | CKMRV 2022, *Ann. of Math.* 196 **[Tier L, peer-reviewed, inconditionnel]** |
| **12** | 24 | $\Lambda_{24}$ (Leech) | $4{,}000000$ / $196\,560$ | $4{,}000000$ / $196\,560$ | $\Phi_{24} = \Phi_{24}^{\mathrm{Sp}} = 0$, mais **frustration arithmétique** $\varphi(\Lambda_{24}) \in ]0{,}6864 ; 1{,}412[$ | CKMRV 2022 **[Tier L]** ; F1/F2/F5 de ce dépôt (`certify_1000_output.txt`, LL-12, **[Tier B proposé, relecture en attente]**) |

*Note sur les sources chiffrées :* les valeurs $\lambda(L), \lambda(L^*)$ et nombres de contact pour $d \in \{2, 4, 6, 8\}$ proviennent directement de `experiments/F7_dualscale_solver/out_obstruct.txt` ; $\Phi_4^{[1/8,8]}$ provient de `experiments/F7_dualscale_solver/out_lattice4.txt` ; l'encadrement de $\varphi(\Lambda_{24}) = \sup\Re\rho - 12$ reflète les bords certifiés $]12{,}6864 ; 13{,}412[$ (LL-12).

---

## 5. Rôle de l'Axe A2 ($\Phi_3 > 0$, Arb) et conception de l'Axe A2-Sp

### 5.1 Deux liens complémentaires avec l'Axe A2 (`experiments/F8_decisive/PREREG.md`)

1. **Modèle méthodologique de certification Arb (3D → 6D) :**  
   L'Axe A2 certifie une borne inférieure rigoureuse $\Phi_3 \ge t > 0$ sur la base de l'inégalité à une échelle (ou petit ensemble fini $S$) issue du lemme de réflexion :
   $$\Phi_d \ge \min_{L \in \mathcal{L}_d} \max_{\alpha \in S} \bigl[\log\theta_L(\alpha) - \log\theta_{L_{\mathrm{ref}}}(\alpha)\bigr],$$
   avec séparation et évaluation (*branch-and-bound*) en arithmétique de boules Arb (`python-flint`) sur un domaine réduit compact (régions à petit minimum $\lambda(L)$ éliminées analytiquement par $\theta_L(\alpha) \ge (\alpha\lambda(L))^{-1/2}$).  
   Le premier cas pair où le même mécanisme produit une obstruction quantique en espace de phase est $d = 6$ ($m = 3$ modes, $L_{\mathrm{ref}} = E_6$), avec la borne immédiatement valide $\Phi_6^{\mathrm{amb,Sp}} \ge \Phi_6 \ge t_6 > 0$.
2. **Application spatiale 3D (cavités / résonateurs micro-ondes 3D) :**  
   Bien que $d = 3$ soit impair (ce n'est pas un espace de phase symplectique $\mathbb{R}^{2m}$), l'indice $\Phi_3 > 0$ et le compromis minimax isodual **m.c.c.** ($F(\mathrm{m.c.c.}) = 6{,}8454 \times 10^{-4}$ contre $F(\mathrm{FCC}) = F(\mathrm{BCC}) = 9{,}5111 \times 10^{-4}$ dans `out_refine3.txt`, Tier X) s'appliquent aux réseaux spatiaux 3D de cavités ou d'atomes neutres soumis à des couplages multipolaires / écrantés sur plusieurs échelles de longueur — un sujet renouvelé par les prépublications de l'automne 2026 sur la transition FCC–BCC 3D (Luo–Wei `arXiv:2609.17356`, 15 sept. 2026 ; `arXiv:2612.01679`, 2 déc. 2026 — prépublications non relues par des pairs).

### 5.2 Paramétrisation symplectique de Siegel pour `rust/frustopt` (design uniquement)

Actuellement, `rust/frustopt/src/lattice.rs` (`gram_from_params`) paramètre $\mathcal{L}_d$ par une matrice triangulaire inférieure de déterminant un, soit $d(d+1)/2 - 1$ paramètres réels ($20$ paramètres en $d = 6$).

Pour explorer $\mathcal{L}_{2m}^{\mathrm{Sp}}$ (réseaux symplectiquement autoduaux, modulo $O(2m) \cap \mathrm{Sp}(2m, \mathbb{R}) \cong U(m)$), on utilise le demi-espace supérieur de Siegel $\mathbb{H}_m = \{ Z = X + i Y : X^\top = X,\ Y^\top = Y > 0 \}$. En factorisant $Y = L_Y L_Y^\top$ ($L_Y$ triangulaire inférieure à diagonale strictement positive), la matrice de base symplectique

$$S(X, Y) = \begin{pmatrix} L_Y^\top & 0 \\ L_Y^{-1} X & L_Y^{-1} \end{pmatrix} \in \mathrm{Sp}(2m, \mathbb{R})$$

donne la matrice de Gram symplectique globale et non contrainte :

$$G(X, Y) = S^\top S = \begin{pmatrix} Y + X Y^{-1} X & X Y^{-1} \\ Y^{-1} X & Y^{-1} \end{pmatrix}, \qquad G^{-1} = J^\top G J, \qquad \det G = 1.$$

**Avantage algorithmique concret :** la dimension tombe de $d(d+1)/2 - 1$ à $m(m+1)$ paramètres réels :
- $m = 1$ ($d = 2$) : $2$ paramètres (identique à $\mathcal{L}_2$ car $\mathrm{Sp}(2,\mathbb{R}) = \mathrm{SL}(2,\mathbb{R})$) ;
- $m = 2$ ($d = 4$) : $6$ paramètres (contre $9$ sur $\mathcal{L}_4$) ;
- $m = 3$ ($d = 6$) : **$12$ paramètres** (contre $20$ sur $\mathcal{L}_6$), rendant la recherche multi-départs dans `frustopt` et la réduction de Siegel sur $\mathbb{H}_3$ directement praticables.

---

## 6. Hygiène d'analogie (Règle 7 de `AGENTS.md`)

Afin d'éviter toute confusion scientifique :
- **GKP multimodes $\subset \mathbb{R}^{2m}$ :** possèdent l'**involution exacte de Poisson symplectique** $\theta_{\Lambda^\perp}(\alpha) = D \alpha^{-m}\theta_\Lambda(1/\alpha)$ ($q \leftrightarrow p$). C'est l'application directe des sections 3 et 5 de ce dépôt.
- **Cat qubits dissipatifs 1D (ex. Alice & Bob) :** ne sont **pas** des codes de grille GKP 2D et leur compromis en nombre moyen de photons $|\alpha|^2$ ($p_X \propto e^{-2|\alpha|^2} + p_X^{\mathrm{sat}}$ vs $p_Z \propto |\alpha|^2 (\kappa_1/\kappa_2)$) ne possède **pas** d'involution exacte $\alpha \leftrightarrow 1/\alpha$. Le lien avec `frustopt` est uniquement algorithmique : l'API générique de minimisation minimax multi-régimes (analogue au cas jouet `prop:toy` / U5, sans identité de Poisson). Ce chantier est isolé dans `xaviercallens/SocrateAI-Scientific-QuantumComputing` (QC Stream 2 — W1).

---

## 7. Ébauche de pré-enregistrement — Axe A2-Sp (à figer et taguer `prereg/A2-Sp` avant tout code)

> **Règle d'arrêt :** aucune implémentation ne démarre avant (i) clôture ou bilan de l'Axe A2 (3D), (ii) accord humain sur le périmètre et (iii) commit + tag `prereg/A2-Sp` dans `program.md`.

- **Cible A2-Sp-1 (Couche Solve, Tier X) :** ajouter une paramétrisation optionnelle `SiegelSp(m)` dans `rust/frustopt` (sans modifier les résultats existants F7).
  - *Contrôles positifs obligatoires :* $m = 1$ retrouve $A_2$ ($\Phi_2^{\mathrm{Sp}} < 10^{-12}$) ; $m = 2$ retrouve $D_4$ ($\Phi_4^{\mathrm{Sp}} < 10^{-12}$) ; identité $G^{-1} = J^\top G J$ vérifiée à $< 10^{-14}$ pour tout $(X, Y)$.
  - *Contrôle négatif :* un réseau $L \in \mathcal{L}_6^{\mathrm{Sp}}$ ne doit jamais atteindre $\lambda(L) > \lambda(E_6) \approx 1{,}665366$ (sinon bug de déterminant ou de Cholesky).
  - *Mesure :* rapporter les candidats minimisant $\theta_L(\alpha)$ sur $\mathbb{H}_3$ pour $\alpha \in [1, 8]$, calculer $\Phi_6^{\mathrm{amb,Sp}}$ (contre $E_6$) et tester numériquement si $\Phi_6^{\mathrm{Sp}} > 0$ ou $\approx 0$.
- **Cible A2-Sp-2 (Couche Certify, Tier B proposé) :** certifier par Arb (`python-flint`) une borne inférieure rigoureuse $\Phi_6^{\mathrm{amb,Sp}} \ge \Phi_6 \ge t_6 > 0$ en réutilisant l'architecture de l'Axe A2 (ou certifier explicitement l'écart de densité / thêta entre tout réseau symplectique 6D réduit et $E_6$ en une échelle $\alpha_0$ bien choisie).
  - *Vérification indépendante (Règle 2) :* un second agent (modèle distinct) réimplémente le calcul de $\theta_{G(X,Y)}(\alpha)$ en Python/Arb, vérifie les queues analytiques et tente de réfuter la borne.
  - *Critère d'échec :* si la dimension 12/20 empêche la clôture du branch-and-bound en budget fixe, documenter le volume non couvert et basculer sur une certification analytique/intervalle de l'écart à $E_6$ sur le bord de la réduction symplectique, sans surdéclarer.
