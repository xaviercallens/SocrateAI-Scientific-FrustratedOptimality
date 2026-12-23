# Preuve autonome (1 page) — Volume de Voronoï (`216`), rayon de recouvrement ($h^2 = 41/96$) et borne de queue de la wurtzite idéale

## 1. Définition géométrique et norme entière $n = 72|x|^2$

Dans le groupe d'espace $P6_3mc$ (positions de Wyckoff $2b$), la wurtzite idéale ($a = 1$, $c/a = \sqrt{8/3}$, $u = 3/8$) est l'union de 4 translatés du réseau de Bravais hexagonal primitif $\Lambda = \mathbb{Z}\mathbf{a}_1 \oplus \mathbb{Z}\mathbf{a}_2 \oplus \mathbb{Z}\mathbf{a}_3$, où :
$$\mathbf{a}_1 = (1, 0, 0), \qquad \mathbf{a}_2 = \left(-\tfrac{1}{2}, \tfrac{\sqrt{3}}{2}, 0\right), \qquad \mathbf{a}_3 = \left(0, 0, c\right), \qquad c = \sqrt{\tfrac{8}{3}},$$
de covolume $\operatorname{covol}(\Lambda) = |\det(\mathbf{a}_1, \mathbf{a}_2, \mathbf{a}_3)| = \frac{\sqrt{3}}{2}\sqrt{\frac{8}{3}} = \sqrt{2}$. En plaçant l'origine en $\mathrm{Zn}_1$ et en posant $\mathbf{u}_B := \frac{1}{3}\mathbf{a}_1 + \frac{2}{3}\mathbf{a}_2 = (0, \frac{1}{\sqrt{3}}, 0)$, les 4 sites de la maille sont :
$$\mathbf{b}_0 = \mathbf{0}\ (+1), \qquad \mathbf{b}_1 = \mathbf{u}_B + \tfrac{1}{2}\mathbf{a}_3\ (+1), \qquad \mathbf{b}_2 = \tfrac{3}{8}\mathbf{a}_3\ (-1), \qquad \mathbf{b}_3 = \mathbf{u}_B + \tfrac{7}{8}\mathbf{a}_3\ (-1),$$
et l'ensemble des sites est $S = \bigsqcup_{\alpha=0}^3 (\Lambda + \mathbf{b}_\alpha)$. Tout $x \in S$ s'écrit $x = \frac{D_1}{3}\mathbf{a}_1 + \frac{D_2}{3}\mathbf{a}_2 + \frac{D_3}{8}\mathbf{a}_3$ avec $(D_1, D_2, D_3) \in \mathbb{Z}^3$ vérifiant $(D_1 \bmod 3, D_2 \bmod 3, D_3 \bmod 8) \in \{(0,0,0), (1,2,4), (0,0,3), (1,2,7)\}$ (4 classes disjointes). Comme $\mathbf{a}_1 \cdot \mathbf{a}_2 = -\frac{1}{2}$ et $|\mathbf{a}_3|^2 = \frac{8}{3}$ :
$$|x|^2 = \frac{D_1^2 - D_1 D_2 + D_2^2}{9} + \frac{D_3^2}{64}\cdot\frac{8}{3} = \frac{8(D_1^2 - D_1 D_2 + D_2^2) + 3 D_3^2}{72} =: \frac{n}{72}, \qquad n \in \mathbb{Z}_{\ge 0}.$$
Sur $\mathrm{Zn}$ ($D_3 \equiv 0 \pmod 4$), $n \equiv 0 \pmod 8$ ; sur $\mathrm{S}$ ($D_3$ impair), $D_3^2 \equiv 1 \pmod 8 \implies n \equiv 3 \pmod 8$. Les deux espèces ne se mélangent donc dans aucune couche $n$, d'où $|a_{\mathrm{wurtz}}(n)| = \#\{x \in S : 72|x|^2 = n\}$.

## 2. Transitivité isométrique et volume exact $\operatorname{vol}(\widetilde{V}) = 216$

Notons $\Lambda_{2\mathrm{D}} = \mathbb{Z}\mathbf{a}_1 \oplus \mathbb{Z}\mathbf{a}_2$ et considérons les deux isométries euclidiennes de $\mathbb{R}^3$ (parties linéaires $\operatorname{diag}(-1,-1,+1)$ et $\operatorname{diag}(+1,+1,-1)$) :
$$\tau(x_\perp, z) := (\mathbf{u}_B - x_\perp,\; z + \tfrac{c}{2}), \qquad \rho(x_\perp, z) := (x_\perp,\; \tfrac{3c}{8} - z).$$
Comme $-\Lambda_{2\mathrm{D}} = \Lambda_{2\mathrm{D}}$ et $\mathbf{u}_B - \mathbf{u}_B = \mathbf{0}$, on vérifie directement modulo $\Lambda$ :
- $\tau(\Lambda + \mathbf{b}_0) = \Lambda + \mathbf{b}_1$, $\tau(\Lambda + \mathbf{b}_1) = \Lambda + \mathbf{b}_0$, $\tau(\Lambda + \mathbf{b}_2) = \Lambda + \mathbf{b}_3$, $\tau(\Lambda + \mathbf{b}_3) = \Lambda + \mathbf{b}_2$ ;
- $\rho(\Lambda + \mathbf{b}_0) = \Lambda + \mathbf{b}_2$, $\rho(\Lambda + \mathbf{b}_2) = \Lambda + \mathbf{b}_0$, $\rho(\Lambda + \mathbf{b}_1) = \Lambda + \mathbf{b}_3$, $\rho(\Lambda + \mathbf{b}_3) = \Lambda + \mathbf{b}_1$ (car $\frac{3}{8} - \frac{4}{8} = -\frac{1}{8} \equiv \frac{7}{8} \pmod 1$).

Le groupe $\langle \tau, \rho, \Lambda \rangle \subset \operatorname{Isom}(\mathbb{R}^3)$ préserve donc $S$ et agit **transitivement** sur $S$. Toutes les cellules de Dirichlet–Voronoï $V(x) = \{y \in \mathbb{R}^3 : |y - x| \le |y - x'|\ \forall x' \in S\}$ sont isométriques, pavent $\mathbb{R}^3$ à intérieurs disjoints, et contiennent 4 cellules par maille fondamentale de $\Lambda$, d'où :
$$\operatorname{vol}(V(x)) = \frac{\operatorname{covol}(\Lambda)}{4} = \frac{\sqrt{2}}{4}.$$
Dans les coordonnées homothétiques $\tilde{x} = \sqrt{72}\,x$ (où $|\tilde{x}|^2 = n$), chaque cellule $\widetilde{V}(\tilde{x}) = \sqrt{72}\,V(x)$ a pour volume entier exact :
$$\operatorname{vol}(\widetilde{V}(\tilde{x})) = (\sqrt{72})^3 \cdot \frac{\sqrt{2}}{4} = 72 \cdot 6\sqrt{2} \cdot \frac{\sqrt{2}}{4} = \mathbf{216}.$$

## 3. Calcul exact du rayon de recouvrement $h = \sqrt{41/96}$ ($\tilde{h} = \sqrt{123}/2$)

Les sites de $S$ forment deux familles de tiges verticales :
- **Tiges A** ($x_\perp \in \Lambda_{2\mathrm{D}}$), cotes $z \in c(\mathbb{Z} \cup (\mathbb{Z} + \frac{3}{8}))$ ;
- **Tiges B** ($x_\perp \in \mathbf{u}_B + \Lambda_{2\mathrm{D}}$), cotes $z \in c((\mathbb{Z} + \frac{4}{8}) \cup (\mathbb{Z} + \frac{7}{8}))$.

**Majoration.** Posons $D_A(p_\perp) := \operatorname{dist}(p_\perp, \Lambda_{2\mathrm{D}})^2$ et $D_B(p_\perp) := \operatorname{dist}(p_\perp, \mathbf{u}_B + \Lambda_{2\mathrm{D}})^2$. Le réseau triangulaire $\Lambda_{2\mathrm{D}}$ pave $\mathbb{R}^2$ par triangles équilatéraux de côté $1$, dont le rayon circonscrit vaut $\frac{1}{\sqrt{3}}$ ; donc pour tout $p_\perp \in \mathbb{R}^2$, $D_A(p_\perp) \le \frac{1}{3}$ et par translation $D_B(p_\perp) \le \frac{1}{3}$. En notant $\delta_A(z)$ et $\delta_B(z)$ les distances 1D de $z$ aux cotes des tiges A et B, pour tout $p = (p_\perp, z) \in \mathbb{R}^3$ :
$$\operatorname{dist}(p, S)^2 = \min\big(D_A(p_\perp) + \delta_A(z)^2,\; D_B(p_\perp) + \delta_B(z)^2\big) \le \frac{1}{3} + \min\big(\delta_A(z)^2,\; \delta_B(z)^2\big).$$
Or $\min(\delta_A(tc), \delta_B(tc)) = c \cdot \operatorname{dist}_{\mathbb{R}/\mathbb{Z}}(t, \{0, \frac{3}{8}, \frac{4}{8}, \frac{7}{8}\})$. Les quatre intervalles circulaires séparant $\{0, \frac{3}{8}, \frac{4}{8}, \frac{7}{8}\}$ sur $\mathbb{R}/\mathbb{Z}$ ont pour longueurs $\frac{3}{8}, \frac{1}{8}, \frac{3}{8}, \frac{1}{8}$ ; la demi-longueur maximale est $\frac{3}{16}$ (atteinte en $t \equiv \frac{3}{16}, \frac{11}{16} \pmod 1$). Avec $c^2 = \frac{8}{3}$ :
$$\operatorname{dist}(p, S)^2 \le \frac{1}{3} + \left(\frac{3}{16}\right)^2 \cdot \frac{8}{3} = \frac{1}{3} + \frac{3}{32} = \mathbf{\frac{41}{96}}.$$

**Atteinte (exactitude).** Prenons $p^\star = (\mathbf{u}_C, \frac{3}{16}c)$ avec $\mathbf{u}_C := \frac{2}{3}\mathbf{a}_1 + \frac{1}{3}\mathbf{a}_2 = (\frac{1}{2}, \frac{1}{2\sqrt{3}})$. Pour tout $(m_1, m_2) \in \mathbb{Z}^2$, $|m_1 \mathbf{a}_1 + m_2 \mathbf{a}_2 - \mathbf{u}_C|^2 = \frac{1}{9}((3m_1 - 2)^2 - (3m_1 - 2)(3m_2 - 1) + (3m_2 - 1)^2) \ge \frac{3}{9} = \frac{1}{3}$ (la forme quadratique entière définie positive $u^2 - uv + v^2$ vaut $u^2 - uv + v^2 \equiv 0 \pmod 3$ sur $(u,v) \equiv (1,2) \pmod 3$, donc est $\ge 3$, atteint en $(1,-1)$), d'où $D_A(\mathbf{u}_C) = \frac{1}{3}$ ; le même calcul pour $\mathbf{u}_C - \mathbf{u}_B = \frac{1}{3}\mathbf{a}_1 - \frac{1}{3}\mathbf{a}_2$ donne $D_B(\mathbf{u}_C) = \frac{1}{3}$. Comme $\delta_A(\frac{3}{16}c) = \frac{3}{16}c < \frac{5}{16}c = \delta_B(\frac{3}{16}c)$, on a exactement $\operatorname{dist}(p^\star, S)^2 = \frac{1}{3} + \frac{3}{32} = \frac{41}{96}$ (équidistant des 6 atomes des 3 tiges A entourant le canal C aux cotes $z = 0$ et $z = \frac{3}{8}c$).

Le rayon de recouvrement exact vaut donc $h = \sqrt{41/96}$, soit en coordonnées $\tilde{x} = \sqrt{72}\,x$ :
$$\tilde{h} = \sqrt{72 \cdot \frac{41}{96}} = \mathbf{\frac{\sqrt{123}}{2}}.$$

## 4. Conséquence : borne supérieure de queue (`tail_upper`) et borne inférieure C2

Pour tout $\tilde{x} \in \widetilde{S}$ avec $|\tilde{x}|^2 = n > N > \tilde{h}^2 = \frac{123}{4}$ (soit $N \ge 31$) et tout $y \in \widetilde{V}(\tilde{x})$, l'inégalité triangulaire $|y - \tilde{x}| \le \tilde{h}$ donne :
1. $|y| \ge |\tilde{x}| - \tilde{h} > \sqrt{N} - \tilde{h} > 0$, donc $\bigsqcup_{|\tilde{x}|^2 > N} \widetilde{V}(\tilde{x}) \subset \{y \in \mathbb{R}^3 : |y| > \sqrt{N} - \tilde{h}\}$ ;
2. $|y| \le |\tilde{x}| + \tilde{h} < |\tilde{x}|\left(1 + \frac{\tilde{h}}{\sqrt{N}}\right) < |\tilde{x}| \cdot \frac{1}{1 - \tilde{h}/\sqrt{N}} = |\tilde{x}| \cdot \frac{\sqrt{N}}{\sqrt{N} - \tilde{h}}$ (car $(1+u)(1-u) = 1 - u^2 < 1$ pour $u = \tilde{h}/\sqrt{N} \in (0,1)$), d'où $|\tilde{x}|^{-2\sigma} \le \left(\frac{\sqrt{N}}{\sqrt{N}-\tilde{h}}\right)^{2\sigma} |y|^{-2\sigma}$ pour $\sigma > 3/2$.

En intégrant sur chaque cellule disjointe $\widetilde{V}(\tilde{x})$ de volume $216$ puis en sommant sur $n > N$ :
$$\sum_{n > N} |a_{\mathrm{wurtz}}(n)|\,n^{-\sigma} \le \frac{1}{216}\left(\frac{\sqrt{N}}{\sqrt{N}-\tilde{h}}\right)^{2\sigma} \int_{|y| > \sqrt{N}-\tilde{h}} |y|^{-2\sigma}\,dy = \frac{1}{216}\left(\frac{\sqrt{N}}{\sqrt{N}-\tilde{h}}\right)^{2\sigma} \frac{4\pi (\sqrt{N}-\tilde{h})^{3-2\sigma}}{2\sigma - 3}.$$

Symétriquement (volet inférieur C2), tout $y \in \mathbb{R}^3$ de norme $|y| > \sqrt{2N} + \tilde{h}$ appartient à une cellule $\widetilde{V}(\tilde{x})$ avec $|\tilde{x}| \ge |y| - \tilde{h} > \sqrt{2N}$ (donc $n > 2N$) et $|\tilde{x}| \le |y| + \tilde{h}$, d'où $|\tilde{x}|^{-2\sigma} \ge (|y| + \tilde{h})^{-2\sigma}$ ; le changement de variable $u = r + \tilde{h}$ ($u_0 = \sqrt{2N} + 2\tilde{h}$) donne :
$$\sum_{n > N} |a_{\mathrm{wurtz}}(n)|\,n^{-\sigma} \ge \sum_{N < n \le 2N} |a_{\mathrm{wurtz}}(n)|\,n^{-\sigma} + \frac{4\pi}{216}\left(\frac{u_0^{3-2\sigma}}{2\sigma-3} - \frac{2\tilde{h}\,u_0^{2-2\sigma}}{2\sigma-2} + \frac{\tilde{h}^2 u_0^{1-2\sigma}}{2\sigma-1}\right). \qquad \square$$
