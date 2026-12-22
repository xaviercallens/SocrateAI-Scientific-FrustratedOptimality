# F48 — Wurtzite idéale : borne de queue rigoureuse (rayon de recouvrement explicite) et certification V2

- **Auteur (implémentation wurtzite dans `cert_check_g.rs` et certification F48) :** Antigravity / Gemini (Google), Linux `devbox` (4 vCPUs, 15 GiB RAM, exécution séquentielle `nice -n 19` sans `taskset -c 4,5`), `rustc 1.100.0`, `python-flint 0.9.0`.
- **Statut épistémique :** **code producteur d'agy** pour l'ajout de `Material::Wurtzite` dans `rust/frustopt/src/bin/cert_check_g.rs` (commit local `115fa8b`) — rejeu / V2 indépendante par Claude due avant toute promotion. **Aucun palier promu.**
- **PREREG vérifié :** `experiments/F48_wurtzite/PREREG.md` (tag `prereg/F48`, non modifié).
- **Date (UTC) :** 2026-12-22.

---

## 1. Preuve rigoureuse de la borne de queue de la wurtzite idéale ($h = \sqrt{41/96}$)

### 1.1 Géométrie et pavage disjoint par 4 tranches de prismes hexagonaux

La wurtzite idéale ($a = 1$, $c/a = \sqrt{8/3}$, $u = 3/8$) a pour réseau de Bravais hexagonal
$$\Lambda = A_2 \oplus c\Z, \qquad \mathbf{a}_1 = (1,0,0),\quad \mathbf{a}_2 = \left(-\frac12, \frac{\sqrt{3}}{2}, 0\right),\quad \mathbf{a}_3 = \left(0, 0, \sqrt{\frac{8}{3}}\right),$$
de volume de maille exact $V(\Lambda) = \frac{\sqrt{3}}{2}\sqrt{\frac{8}{3}} = \sqrt{2}$, et une base de 4 sites disjoints modulo $\Lambda$ :
- $\mathrm{Zn}$ ($q = +1$) : $\mathbf{b}_0 = (0,0,0)$ et $\mathbf{b}_1 = (\frac13, \frac23, \frac12)$ ;
- $\mathrm{S}$ ($q = -1$) : $\mathbf{b}_2 = (0,0,\frac38)$ et $\mathbf{b}_3 = (\frac13, \frac23, \frac78)$.

La norme entière vaut $n(x) = 72|x|^2 = 8(D_1^2 - D_1 D_2 + D_2^2) + 3 D_3^2$ avec $D_1 = 3d_1, D_2 = 3d_2, D_3 = 8d_3$.

**Pavage disjoint de $\R^3$ par prismes hexagonaux de volume égal :**
On partitionne l'axe $z$ modulo $c$ en quatre tranches d'épaisseur **strictement égale à $c/4$** :
- tranche 0 (site $\mathbf{b}_0$ en $z = 0$) : $z \in [-\frac{1}{16}, +\frac{3}{16}]\,c$ ;
- tranche 1 (site $\mathbf{b}_2$ en $z = \frac{6}{16}c$) : $z \in [\frac{3}{16}, \frac{7}{16}]\,c$ ;
- tranche 2 (site $\mathbf{b}_1$ en $z = \frac{8}{16}c$) : $z \in [\frac{7}{16}, \frac{11}{16}]\,c$ ;
- tranche 3 (site $\mathbf{b}_3$ en $z = \frac{14}{16}c$) : $z \in [\frac{11}{16}, \frac{15}{16}]\,c$.

Dans chaque tranche, les sites forment un translaté unique du réseau plan $A_2$, dont les hexagones de Voronoï $H_{A_2}$ (aire $\frac{\sqrt{3}}{2}$, rayon circonscrit exact $R_{A_2} = \frac{1}{\sqrt{3}}$) pavent $\R^2$ de façon disjointe. Ainsi, à chaque site $x \in S = \bigcup_{k=0}^3 (\Lambda + \mathbf{b}_k)$ est associé un prisme hexagonal $C_x$ de :
- **volume exact :** $V_c = \frac{\sqrt{3}}{2}\cdot\frac{c}{4} = \frac{1}{2\sqrt{2}}$ (densité exacte de sites $\rho = 1/V_c = 2\sqrt{2}$) ;
- **rayon de recouvrement exact** (identique pour les 4 sites, écart vertical maximal $\frac{3}{16}c$) :
  $$h = \max_{y \in C_x} |y - x| = \sqrt{R_{A_2}^2 + \left(\frac{3c}{16}\right)^2} = \sqrt{\frac{1}{3} + \frac{9}{256}\cdot\frac{8}{3}} = \sqrt{\frac{1}{3} + \frac{3}{32}} = \sqrt{\frac{41}{96}} \approx 0{,}6535161309.$$

### 1.2 Théorème de séparation mod 8 (zéro annulation de charge)

Pour tout site, $n \equiv 3 D_3^2 \pmod 8$. Les sites $\mathrm{Zn}$ ont $D_3 \equiv 0 \pmod 4 \implies n \equiv 0 \pmod 8$ ; les sites $\mathrm{S}$ ont $D_3$ impair $\implies D_3^2 \equiv 1 \pmod 8 \implies n \equiv 3 \pmod 8$. Comme $0 \not\equiv 3 \pmod 8$, **aucun site $\mathrm{Zn}$ et aucun site $\mathrm{S}$ ne partagent jamais la même norme $n$**, donc pour tout $n \ge 1$ :
$$|a_{\mathrm{wurtz}}(n)| = \#\{x \in S : 72|x|^2 = n\} \qquad \text{(égalité exacte)}.$$

### 1.3 Borne supérieure rigoureuse et borne inférieure C2

Soit $r = \sqrt{N/72}$. Pour tout $N > 288 h^2 = 123$ (soit $N \ge 124$, garde explicite dans `cert_check_g.rs`), $u_0 := r - 2h > 0$. Pour tout $x \in S$ avec $|x| > r$ et tout $y \in C_x$, on a $|y| > r - h$ et $|x| \ge |y| - h > u_0 > 0$, d'où $|x|^{-2\sigma} \le (|y|-h)^{-2\sigma}$. Par intégration sur les prismes disjoints $C_x \subset \{|y| > r - h\}$ (changement $u = |y| - h$) :
$$\sum_{n > N} |a_{\mathrm{wurtz}}(n)| n^{-\sigma} \le 72^{-\sigma}\cdot 8\sqrt{2}\,\pi \left(\frac{u_0^{3-2\sigma}}{2\sigma - 3} + \frac{2h\,u_0^{2-2\sigma}}{2\sigma - 2} + \frac{h^2\,u_0^{1-2\sigma}}{2\sigma - 1}\right).$$

Symétriquement, pour le contrôle **C2**, on somme exactement $|a_{\mathrm{wurtz}}(n)| n^{-\sigma}$ sur $N < n \le 2N$, puis tout $y$ avec $|y| > r_2 + h$ ($r_2 = \sqrt{2N/72}$) appartient à un $C_x$ avec $|x| > r_2$ et $|x| \le |y| + h$, donnant avec $u_2 = r_2 + 2h$ :
$$\sum_{n > 2N} |a_{\mathrm{wurtz}}(n)| n^{-\sigma} \ge 72^{-\sigma}\cdot 8\sqrt{2}\,\pi \left(\frac{u_2^{3-2\sigma}}{2\sigma - 3} - \frac{2h\,u_2^{2-2\sigma}}{2\sigma - 2} + \frac{h^2\,u_2^{1-2\sigma}}{2\sigma - 1}\right).$$

À $N = 20\,000, \sigma = 2{,}19$ (`01_wurtzite_tail_proof_check.log`) : `C2_lower = 4.2608e-5 < RIGOR_upper = 5.3375e-5` (ratio `1.253`). Note sur `torus_g.rs` : la queue `f64` de `torus_g` (`4.946e-5`) omettait le facteur géométrique $(|y|-h)^{-2\sigma}$ et sous-estimait notre borne rigoureuse de `3.9e-6` (compensé par la marge `pad` lors de la recherche).

---

## 2. Test de la prédiction figée de `prereg/F48` et résultats de certification

**Prédiction figée dans `prereg/F48` :** *« the target 2.15 is NOT reached within the budget (`2·10^7` nodes), and the lowest $\sigma$ certified lies in `[2.19, 2.197]`. »*

**Verdict sur la prédiction : RÉFUTÉE (MISS honnêtement consigné, non réajusté).**
La cible `2.15` est **atteinte et certifiée** en `2 998 299` nœuds (`15%` du budget `2·10^7`), et la certification descend jusqu'à **`[2.1295, 2.1305]`** (`9 747 347` nœuds, `4 873 674` feuilles) !

| Bande certifiée (`w = 0.001`) | `pad` | Recherche `torus_g` (nœuds, temps) | `cert_check_g wurtzite` (feuilles `o1`/`o2`, `slack`, pire borne, temps) | SHA-256 du certificat |
|---|---:|---|---|---|
| `[2.1965, 2.1975]` | `0.00003` | `833 031` (`33 s`) | `416 516` (`145 070` / `271 446`), `6.421e-4`, **`+8.354e-9`**, `certified=True` | (sonde) |
| `[2.1945, 2.1955]` | `0.00003` | `868 839` (`32 s`) | `434 420` (`149 048` / `285 372`), `6.512e-4`, **`+3.214e-9`**, `certified=True` | (sonde) |
| `[2.1895, 2.1905]` | `0.00003` | `965 575` (`39 s`) | `482 788` (`159 094` / `323 694`), `6.745e-4`, **`+1.771e-9`**, `certified=True` | (sonde) |
| **`[2.1495, 2.1505]` (cible PREREG)** | `0.00003` | `2 998 299` (`116,0 s`) | `1 499 150` (`260 292` / `1 238 858`), `8.957e-4`, **`+2.821e-9`**, `87,1 s`, **`certified=True`** | `bc8daf07bf423cbe...` |
| `[2.1395, 2.1405]` | `0.00004` | `5 170 931` (`195,6 s`) | `2 585 466` (`317 412` / `2 268 054`), `9.624e-4`, **`+2.182e-9`**, `154,5 s`, **`certified=True`** | `3ce122507d1e8b61...` |
| **`[2.1295, 2.1305]` (plus basse certifiée)** | `0.00004` | `9 747 347` (`398 s`) | `4 873 674` (`363 204` / `4 510 470`), `1.034e-3`, **`+3.114e-10`**, `324 s`, **`certified=True`** | `b4c5561154cc7a86...` |
| `2.1200` (sonde échec) | `0.00004` | `UNDECIDED` à cap `2 000 000` (`71 s`, `vol=0.0053`, `slack=0.0011 ≈ min|Z|`) | Non certifiable (`slack` rejoint `min|Z| ≈ 0.0011`) | — |

### Contrôles complets (`03_f48_controls_and_frontier.log`, `04_f48_wurtzite_21300_cert.log`)

Sur **les trois bandes** (`2.15`, `2.14`, `2.13`) :
- `PI`, `C0`, `C1`, `C2` (`max_site_q: 1, q_max: 1`) : **PASS**.
- `drop_leaf` : **REJETÉ** (`C1_complete_tree_drop_leaf: FAIL`, `rc = 2`).
- `--plant` : **REJETÉ** (`C3_planted_zero_not_certified: pass`, `rc = 0`, `worst = -8.48e-4 / -9.24e-4 / -1.01e-3`).
- `--sound` : **PASS** (`C5: 70 boxes, 0 violations`, `C6: 40 points, 0 violations, slack_decomposition: true`).
- Bande trop large `[2.12, 2.16]` sur `2.14` : **REJETÉE** (`certified=False`, `worst = -5.46e-4`, `rc = 1`).

**Pourquoi `prereg/F48` a-t-il raté sa prédiction d'échec ?**
L'estimation exploratoire de `prereg/F48` avait testé `2.19` avec un plafond de `2·10^5` nœuds et `2.15` avec `10^6` nœuds (1/20 du budget figé). En réalité, la borne du second ordre `o2` ferme `83%` des feuilles à `2.15` et `92,5%` à `2.13` ; le mur réel du tore où `slack` rejoint `min|Ztrunc| ≈ 0,0011` se situe vers `2.12`–`2.125`, soit `0,07` sous la dominance (`2.1974`) — comparable aux cristaux cubiques !

---

*Implémentation wurtzite et certifications F48 réalisées par Antigravity / Gemini (Google), assistance IA déclarée. Relecture / V2 indépendante par Claude due sur `Material::Wurtzite`. Aucun palier promu.*
