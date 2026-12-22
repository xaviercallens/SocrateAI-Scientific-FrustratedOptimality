# F48 — Wurtzite idéale ($\mathrm{ZnS}$) : borne de queue de Voronoï prouvée, intégration dans `cert_check_g`, et test de la prédiction `prereg/F48`

**Date** : 22 décembre 2026  
**Auteur / Vérificateur** : Antigravity (`agy`, Gemini Carbon High)  
**Branche** : `agora/agy/cert-check-v2`  
**PREREG de référence** : `experiments/F48_wurtzite/PREREG.md` (figé sous le tag `prereg/F48`, non modifié)  
**Palier** : aucun palier posé par l'agent (proposition pour Xav uniquement).

---

## Synthèse exécutive

1. **Borne de queue rigoureuse établie et implémentée (§2)** :  
   L'ensemble des 4 sites par maille hexagonale de la wurtzite idéale ($c/a = \sqrt{8/3}$, $u = 3/8$) est **transitif sous isométries euclidiennes** ($\langle \tau, \rho, \Lambda \rangle$). Ses cellules de Dirichlet–Voronoï $\mathcal{V}(x)$ sont toutes isométriques, de volume physique exact $\frac{\sqrt{2}}{4}$ (soit un volume entier exact **$216 = 6^3$** dans les coordonnées mises à l'échelle $\tilde{x} = \sqrt{72}\,x$ de norme entière $n = |\tilde{x}|^2 = 72|x|^2$), et de **rayon de recouvrement exact** :
   $$h = \sqrt{\frac{41}{96}} \approx 0{,}65351613, \qquad \tilde{h} = \sqrt{72}\,h = \frac{\sqrt{123}}{2} \approx 5{,}54526825.$$
   Ce rayon est démontré analytiquement en 6 lignes et confirmé indépendamment par l'intersection rationnelle exacte sur $\mathbb{Q}$ du polyèdre de Voronoï $\mathcal{V}(0)$ ($15$ sommets, $11$ faces, normes carrées des sommets $\{11/32, 41/96\}$) dans [verify_wurtzite_tail.py](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F48_wurtzite/V2_agy/verify_wurtzite_tail.py).
2. **Contrôleur `cert_check_g` étendu et testé** :  
   Le matériau `wurtzite` est ajouté dans [cert_check_g.rs](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/rust/frustopt/src/bin/cert_check_g.rs) avec `tail_upper`, son volet inférieur `TailC2Data` (qui rejette une queue divisée par 2 avec `rc = 2`, mutant **M9**), le test unitaire `wurtzite_coefficients_and_c2_guard` (12/12 tests `cargo test` verts), et le mutant de paramètre interne $u = 4/8$ au lieu de $3/8$ (**M10**, rejeté avec `rc = 1`). La formule provisoire de [torus_g.rs](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/rust/frustopt/src/bin/torus_g.rs) (qui omettait le facteur $(\tilde{R}/(\tilde{R}-\tilde{h}))^{2\sigma}$ et prenait $h=1$ sans preuve) a été alignée sur la borne prouvée.
3. **Verdict sur la prédiction figée de `prereg/F48` — PRÉDICTION D'ÉCHEC RÉFUTÉE (`2,15` EST ATTEINTE ET CERTIFIÉE !)** :  
   `prereg/F48` prédisait que la cible $\sigma_T = 2{,}15$ **ne serait pas atteinte** dans le budget ($M = 13$, $N = 20\,000$, plafond $2\cdot 10^7$ nœuds, `smooth o2`) et que la plus basse valeur certifiable tomberait dans $[2{,}19 ; 2{,}197]$.  
   **Résultat observé (non réajusté)** : `torus_g` atteint et clôt **toute l'échelle jusqu'à la cible $\sigma_T = 2{,}1500$ incluse**, en **`3 233 675` nœuds** ($1\,616\,838$ feuilles, soit **$6{,}2\times$ sous le plafond de $2\cdot 10^7$ nœuds**), et `cert_check_g wurtzite` **certifie la bande $[2{,}1495 ; 2{,}1505]$ en arithmétique d'intervalles** (`rc = 0`, `worst_lower_bound = [3.3114074e-10 +/- 4.48e-16]`).

---

## 1. Preuve complète de la borne de queue et du volet C2 pour la wurtzite idéale

### 1.1 Réseau, base à 4 sites et séparation modulo 8 des espèces
Dans le groupe d'espace $P6_3mc$ (n° 186, positions de Wyckoff $2b$, *International Tables for Crystallography*, vol. A), la wurtzite idéale de paramètres $a = 1$, $c/a = \sqrt{8/3}$, $u = 3/8$ a pour réseau de Bravais hexagonal primitif :
$$\Lambda = \mathbb{Z}\mathbf{a}_1 \oplus \mathbb{Z}\mathbf{a}_2 \oplus \mathbb{Z}\mathbf{a}_3, \qquad \mathbf{a}_1 = (1,0,0),\quad \mathbf{a}_2 = \left(-\tfrac{1}{2}, \tfrac{\sqrt{3}}{2}, 0\right),\quad \mathbf{a}_3 = \left(0, 0, \sqrt{\tfrac{8}{3}}\right),$$
de covolume $\operatorname{covol}(\Lambda) = |\det(\mathbf{a}_1,\mathbf{a}_2,\mathbf{a}_3)| = \frac{\sqrt{3}}{2}\sqrt{\frac{8}{3}} = \sqrt{2}$, et pour base translatée (origine en $\mathrm{Zn}_1$) :
$$\mathbf{b}_0 = \mathbf{0}\ (+1), \quad \mathbf{b}_1 = \tfrac{1}{3}\mathbf{a}_1 + \tfrac{2}{3}\mathbf{a}_2 + \tfrac{1}{2}\mathbf{a}_3\ (+1), \quad \mathbf{b}_2 = \tfrac{3}{8}\mathbf{a}_3\ (-1), \quad \mathbf{b}_3 = \tfrac{1}{3}\mathbf{a}_1 + \tfrac{2}{3}\mathbf{a}_2 + \tfrac{7}{8}\mathbf{a}_3\ (-1).$$
En posant $(D_1, D_2, D_3) = (3m_1+o_1, 3m_2+o_2, 8m_3+o_3) \in \mathbb{Z}^3$ avec $(o_1,o_2,o_3) \in \{(0,0,0), (1,2,4), (0,0,3), (1,2,7)\}$, la norme entière vaut :
$$n = 72\,|x|^2 = 8(D_1^2 - D_1 D_2 + D_2^2) + 3 D_3^2.$$
Les 4 classes résiduelles $(D_1 \bmod 3, D_2 \bmod 3, D_3 \bmod 8)$ sont deux à deux distinctes, donc l'ensemble des sites $S_{\text{wurtz}} = \bigsqcup_{\alpha=0}^3 (\Lambda + \mathbf{b}_\alpha)$ est une union disjointe où chaque site porte une charge unique $q(x) \in \{\pm 1\}$.  
De plus, $D_3 \equiv 0 \pmod 4$ sur $\mathrm{Zn}$ donne $n \equiv 0 \pmod 8$, tandis que $D_3$ impair sur $\mathrm{S}$ donne $D_3^2 \equiv 1 \pmod 8 \implies n \equiv 3 \pmod 8$ : **aucune couche $n$ ne mélange $\mathrm{Zn}$ et $\mathrm{S}$**, si bien que $|a_{\text{wurtz}}(n)| = \#\{x \in S_{\text{wurtz}} : 72|x|^2 = n\}$ pour tout $n \ge 1$.

### 1.2 Transitivité sous isométries et pavage de Voronoï congruent
Notons $\mathbf{u}_B = \tfrac{1}{3}\mathbf{a}_1 + \tfrac{2}{3}\mathbf{a}_2$ et considérons les deux isométries euclidiennes de $\mathbb{R}^3$ :
$$\tau(x_\perp, z) = \left(\mathbf{u}_B - x_\perp,\; z + \frac{c}{2}\right), \qquad \rho(x_\perp, z) = \left(x_\perp,\; \frac{3}{8}c - z\right).$$
Comme $-\Lambda_{2\text{D}} = \Lambda_{2\text{D}}$ et $2\mathbf{u}_B \notin \Lambda_{2\text{D}}$ mais $\mathbf{u}_B - \mathbf{u}_B = \mathbf{0}$, $\tau$ échange $\mathrm{Zn}_1 \leftrightarrow \mathrm{Zn}_2$ et $\mathrm{S}_1 \leftrightarrow \mathrm{S}_2$, tandis que la réflexion plane $\rho$ échange $\mathrm{Zn}_1 \leftrightarrow \mathrm{S}_1$ et $\mathrm{Zn}_2 \leftrightarrow \mathrm{S}_2$. Le sous-groupe $\langle \tau, \rho, \Lambda \rangle \subset \operatorname{Isom}(\mathbb{R}^3)$ agit donc **transitivement** sur $S_{\text{wurtz}}$.  
Par conséquent, toutes les cellules de Dirichlet–Voronoï $\mathcal{V}(x) = \{y \in \mathbb{R}^3 : |y-x| \le |y-x'|\ \forall x' \in S_{\text{wurtz}}\}$ sont isométriques, pavent $\mathbb{R}^3$ à intérieurs disjoints, et ont toutes le même volume :
$$\operatorname{vol}(\mathcal{V}(x)) = \frac{\operatorname{covol}(\Lambda)}{4} = \frac{\sqrt{2}}{4}.$$

### 1.3 Calcul analytique exact du rayon de recouvrement $h = \sqrt{41/96}$
Soit $p = (p_\perp, z) \in \mathbb{R}^3$. Les sites de $S_{\text{wurtz}}$ se répartissent sur deux familles de tiges verticales :
- **Tiges A** ($p_\perp \in \Lambda_{2\text{D}}$), portant les cotes $z \in c(\mathbb{Z} \cup (\mathbb{Z} + \tfrac{3}{8}))$ ;
- **Tiges B** ($p_\perp \in \mathbf{u}_B + \Lambda_{2\text{D}}$), portant les cotes $z \in c((\mathbb{Z} + \tfrac{4}{8}) \cup (\mathbb{Z} + \tfrac{7}{8}))$.

Le réseau triangulaire 2D $\Lambda_{2\text{D}}$ de côté $1$ (ainsi que son translaté $\mathbf{u}_B + \Lambda_{2\text{D}}$) a pour rayon de recouvrement 2D le rayon circonscrit d'un triangle équilatéral de côté $1$, soit $\frac{1}{\sqrt{3}}$. Ainsi, pour tout $p_\perp \in \mathbb{R}^2$,
$$D_A(p_\perp) := \operatorname{dist}(p_\perp, \Lambda_{2\text{D}})^2 \le \frac{1}{3} \qquad\text{et}\qquad D_B(p_\perp) := \operatorname{dist}(p_\perp, \mathbf{u}_B + \Lambda_{2\text{D}})^2 \le \frac{1}{3},$$
les deux bornes étant atteintes simultanément sur l'axe du canal hexagonal vide $\mathbf{u}_C = \tfrac{2}{3}\mathbf{a}_1 + \tfrac{1}{3}\mathbf{a}_2$.  
Pour tout $z = t\,c$ ($t \in \mathbb{R}$), en notant $\delta_A(z)$ et $\delta_B(z)$ les distances verticales 1D aux cotes des tiges A et B, on a donc :
$$\operatorname{dist}(p, S_{\text{wurtz}})^2 = \min\big(D_A(p_\perp) + \delta_A(z)^2,\; D_B(p_\perp) + \delta_B(z)^2\big) \;\le\; \frac{1}{3} + \min\big(\delta_A(z)^2, \delta_B(z)^2\big).$$
Or $\min(\delta_A(tc), \delta_B(tc)) = c\,\operatorname{dist}_{\mathbb{R}/\mathbb{Z}}\!\left(t, \{0, \tfrac{3}{8}, \tfrac{4}{8}, \tfrac{7}{8}\}\right)$. Sur le cercle $\mathbb{R}/\mathbb{Z}$, les quatre intervalles entre $\{0, \tfrac{3}{8}, \tfrac{4}{8}, \tfrac{7}{8}\}$ ont pour longueurs $\tfrac{3}{8}, \tfrac{1}{8}, \tfrac{3}{8}, \tfrac{1}{8}$, donc la demi-longueur maximale vaut exactement $\frac{3}{16}$ (atteinte en $t = \tfrac{3}{16}$ et $t = \tfrac{11}{16}$). Avec $c^2 = \frac{8}{3}$ :
$$h^2 = \max_{p \in \mathbb{R}^3} \operatorname{dist}(p, S_{\text{wurtz}})^2 = \frac{1}{3} + \left(\frac{3}{16}\right)^2 \frac{8}{3} = \frac{1}{3} + \frac{3}{32} = \frac{41}{96} \quad\Longrightarrow\quad h = \sqrt{\frac{41}{96}}.$$

### 1.4 Formules en norme entière $n = 72|x|^2$ (`tail_upper` et C2)
Dans l'espace homothétique $\tilde{x} = \sqrt{72}\,x$ ($|\tilde{x}|^2 = n$), chaque cellule $\tilde{\mathcal{V}}(\tilde{x}) = \sqrt{72}\,\mathcal{V}(x)$ a un volume entier exact :
$$\operatorname{vol}(\tilde{\mathcal{V}}) = 72^{3/2}\cdot \frac{\sqrt{2}}{4} = 432\sqrt{2}\cdot \frac{\sqrt{2}}{4} = 216,$$
et un rayon circonscrit $\tilde{h} = \sqrt{72 \cdot \frac{41}{96}} = \frac{\sqrt{123}}{2}$. Par le même argument intégral F32 que pour $\mathbb{Z}^3$ (pour $\sqrt{N} > \tilde{h}$, c.-à-d. $N \ge 31$, et $\sigma > 3/2$) :
$$\sum_{n > N} |a_{\text{wurtz}}(n)|\,n^{-\sigma} \;\le\; \frac{1}{216}\left(\frac{\sqrt{N}}{\sqrt{N} - \tilde{h}}\right)^{2\sigma} \frac{4\pi\,\left(\sqrt{N} - \tilde{h}\right)^{3 - 2\sigma}}{2\sigma - 3} \;=:\; U_{\text{wurtz}}(\sigma, N),$$
et la borne inférieure C2 correspondante (exacte sur $N < n \le 2N$ + intégrale minorante sur $|y| > \sqrt{2N} + \tilde{h}$, $u_0 = \sqrt{2N} + 2\tilde{h}$) vaut :
$$\sum_{n > N} |a_{\text{wurtz}}(n)|\,n^{-\sigma} \;\ge\; \sum_{N < n \le 2N} |a_{\text{wurtz}}(n)|\,n^{-\sigma} + \frac{4\pi}{216}\left(\frac{u_0^{3-2\sigma}}{2\sigma-3} - \frac{2\tilde{h}\,u_0^{2-2\sigma}}{2\sigma-2} + \frac{\tilde{h}^2 u_0^{1-2\sigma}}{2\sigma-1}\right).$$
*(Vérification numérique à $N = 20\,000, \sigma = 2{,}20$ dans [verify_wurtzite_tail_output.txt](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F48_wurtzite/V2_agy/verify_wurtzite_tail_output.txt) : somme directe sur $20\,000 < n \le 200\,000$ = `3.2467e-5`, borne inférieure C2 = `3.8028e-5`, borne supérieure prouvée = `5.1129e-5`. Seuil de dominance rigoureux à $N = 20\,000$ : **$2{,}1985818$** ; seuil de dominance de la somme infinie à $N = 200\,000$ : $\in [2{,}195238, 2{,}196824]$.)*

---

## 2. Résultats de la recherche et de la certification `cert_check_g` (test de `prereg/F48`)

Sorties brutes archivées :
- Sondage pas $0{,}001$ sur $[2{,}190 ; 2{,}198]$ : [probe_219_output.txt](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F48_wurtzite/V2_agy/probe_219_output.txt)
- Descente PREREG pas $0{,}01$ de $2{,}180$ jusqu'à la cible $\sigma_T = 2{,}150$ (`cap = 20 000 000`) : [descent_218_215_output.txt](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F48_wurtzite/V2_agy/descent_218_215_output.txt)

*(Note cruciale sur le `pad` de recherche : à cause du facteur global $72^{-\sigma} \approx 8{,}5\times 10^{-5}$, la variation de bande $E$ sur une bande de largeur $0{,}001$ à $\sigma = 2{,}15$ ne vaut que `1.59e-5` ! Un `pad` adapté à l'échelle de la série, `2.5e-5` à `3.0e-5`, couvre intégralement $E + \Delta\text{NS} + \Delta\text{tail}$ tout en préservant la marge du tore `~2e-4`.)*

| Bande certifiée $[s_1, s_2]$ | `pad` | Nœuds `torus_g` | Feuilles | 1er / 2e ordre | `slack` (`Iv`) | Pire marge inférieure (`Iv`) | Temps `torus_g` / `cert_check_g` | Verdict |
|---|---:|---:|---:|---|---:|---:|---|:-:|
| $[2{,}1975 ; 2{,}1985]$ | `2.5e-5` | $821\,759$ | $410\,880$ | $142\,594$ / $268\,286$ | `6.411193e-4` | `+8.0659304e-9` | `73.2s` / `59.8s` | **CERTIFIÉE (`rc=0`)** |
| $[2{,}1945 ; 2{,}1955]$ | `2.5e-5` | $875\,759$ | $437\,880$ | $148\,508$ / $289\,372$ | `6.547924e-4` | `+5.3309911e-10` | `74.3s` / `64.6s` | **CERTIFIÉE (`rc=0`)** |
| $[2{,}1895 ; 2{,}1905]$ | `2.5e-5` | $974\,871$ | $487\,436$ | $158\,906$ / $328\,530$ | `6.782756e-4` | `+1.8160629e-9` | `87.1s` / `80.4s` | **CERTIFIÉE (`rc=0`)** |
| $[2{,}1795 ; 2{,}1805]$ | `3.0e-5` | $1\,243\,915$ | $621\,958$ | $189\,110$ / $432\,848$ | `7.279768e-4` | `+2.2030933e-9` | `113.6s` / `95.5s` | **CERTIFIÉE (`rc=0`)** |
| $[2{,}1695 ; 2{,}1705]$ | `3.0e-5` | $1\,607\,727$ | $803\,864$ | $214\,746$ / $589\,118$ | `7.815800e-4` | `+6.4828162e-10` | `148.8s` / `123.3s` | **CERTIFIÉE (`rc=0`)** |
| $[2{,}1595 ; 2{,}1605]$ | `3.0e-5` | $2\,161\,827$ | $1\,080\,914$ | $243\,408$ / $837\,506$ | `8.394164e-4` | `+1.0361466e-9` | `201.5s` / `164.2s` | **CERTIFIÉE (`rc=0`)** |
| **$[2{,}1495 ; 2{,}1505]$** *(cible $\sigma_T = 2{,}15$)* | `3.0e-5` | **$3\,233\,675$** | **$1\,616\,838$** | $274\,054$ / $1\,342\,784$ | `9.018478e-4` | **`+3.3114074e-10`** | `284.5s` / `197.8s` | **CERTIFIÉE (`rc=0`)** |

*(Toutes les bandes intermédiaires au pas de $0{,}001$ entre $2{,}1900$ et $2{,}1980$ sont également certifiées dans `probe_219_output.txt`.)*

---

## 3. Diagnostic : pourquoi la prédiction d'échec de `prereg/F48` a manqué sa cible

Conformément à la règle de pré-enregistrement (« *If the prediction fails either way, it is reported as a miss, not re-fitted* »), la prédiction de `prereg/F48` est **infirmée** : la cible $\sigma_T = 2{,}15$ est bel et bien atteinte et certifiée en $3{,}23\cdot 10^6$ nœuds ($\ll 2\cdot 10^7$). Deux phénomènes expliquent l'écart avec l'estimation préalable du producteur :

1. **Effet d'échelle $72^{-\sigma}$ sur la marge apparente** :  
   En norme entière $n = 72|x|^2$, toute la série de Dirichlet est multipliée par $72^{-\sigma} \approx 8{,}5\times 10^{-5}$ par rapport aux distances physiques $|x|$. À $\sigma = 2{,}19$, la valeur centrale `0.0011` face à un `slack` de `0.0007` (écart absolu `4e-4`) n'est **pas** une marge relative dix fois plus étroite que dans les cristaux cubiques : rapportée au premier terme $|a(27)|\,27^{-2{,}19} \approx 0{,}00293$, la marge relative vaut $4\cdot 10^{-4} / 2{,}93\cdot 10^{-3} \approx \mathbf{13{,}6\%}$ (et encore $\mathbf{6\%}$ à $\sigma = 2{,}15$), comparable voire supérieure à CsCl à $2{,}3125$.
2. **Réponse à la question ouverte de `prereg/F48` sur la taille de l'arbre (~5 à 10× plus grand que ZnS cubique)** :  
   Si l'arbre de la wurtzite demande $9{,}75\cdot 10^5$ nœuds à $2{,}19$ (raison pour laquelle le sondage préliminaire arrêté à $2\cdot 10^5$ nœuds avait renvoyé `UNDECIDED`) et $3{,}23\cdot 10^6$ nœuds à $2{,}15$, cela tient à deux facteurs arithmétiques :
   - les exposants premiers des couches principales ($27 = 3^3$, $72 = 2^3\cdot 3^2$, somme des exposants $3$ et $5$ contre $1$ et $3$ pour $n_1=3, n_2=8$ dans ZnS cubique) gonflent la borne de variation $\sum |w_i|(K_i\cdot h)$ sur les boîtes larges, obligeant à subdiviser plus profondément selon $\theta_2$ et $\theta_3$ ;
   - les nouvelles couches propres à la wurtzite ($75 = 3\cdot 5^2$, $99 = 3^2\cdot 11$, $147 = 3\cdot 7^2$) portent chacune un **nombre premier libre distinct** ($5, 11, 7$), ce qui permet à 5 des 6 premières couches lisses supérieures ($72, 75, 99, 147, 192$) de s'aligner simultanément contre la première couche $27 = 3^3$ au point dyadique $(\theta_2,\theta_3,\theta_5,\theta_7,\theta_{11},\theta_{13}) = (\pi,\pi,\pi/2,\pi/2,0,\pi/2)$. Malgré cet alignement défavorable, le minimum vrai sur $\mathbb{T}^6$ (`0.0011`) reste nettement au-dessus de `slack` (`0.000902`) jusqu'à $\sigma = 2{,}15$.
