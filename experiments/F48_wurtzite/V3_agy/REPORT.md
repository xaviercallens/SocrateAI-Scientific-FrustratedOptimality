# Vérification croisée V3 — Priorité 2.3 : Wurtzite idéale (preuve 1 page, contrôle rationnel pur de $h^2 = 41/96$ et volume `216`, rejeu `2,15`)

- **Consigne :** `program/CONSIGNE_AGY_V3_2026-12-23.md` (§2.3)
- **Commit de base (`origin/main`) :** `69916b7f4b1b3fe79fccc5e61b0cdb419711f0a5`
- **Branche locale isolée :** `agora/agy/v3-crosscheck` (aucun push, aucune PR)
- **PREREG de référence (non modifié) :** `experiments/F48_wurtzite/PREREG.md` (`prereg/F48`)
- **Preuve autonome rédigée pour relecture humaine (1 page) :** [`PROOF_1PAGE.md`](PROOF_1PAGE.md)
- **Date UTC :** `2026-12-23` (`12:45:35Z` – `12:49:59Z`)
- **Vérificateur & machine :** Antigravity / Gemini (Google), Linux 6.18.65 x86_64, **4 vCPUs** (< 6 cœurs : exécution séquentielle `nice -n 19`), 15 GiB RAM, `rustc 1.100.0`, `Python 3.12.16`, `python-flint 0.9.0`.
- **Politique de paliers :** **Aucun palier promu** par cet agent (seul Xav décide).

---

## Tableau de verdicts

| Composant vérifié | Verdict | Portion couverte | Durée | Commit | Journal brut |
|---|---|---|---:|---|---|
| Preuve analytique 1 page (`PROOF_1PAGE.md`) : volume `216`, $h^2 = 41/96$, bornes `tail_upper` & `C2` | **confirmé** *(en attente de relecture humaine)* | Preuve complète autonome (4 étapes, zéro raccourci) | — | `69916b7` | `PROOF_1PAGE.md` |
| Contrôle rationnel pur ($\mathbb{Q}$, **zéro flottant**) des 4 polyèdres de Voronoï + queues Arb | **confirmé** *(une imprécision de commentaire `V2_agy` corrigée : 3 sommets/cellule à $41/96$, pas 6)* | 4/4 sites de Wyckoff ($\mathrm{Zn}_1, \mathrm{Zn}_2, \mathrm{S}_1, \mathrm{S}_2$), complétude boîte `[-3,3]^3`, Euler, convexité, volume `1/8 ⇒ 216`, $h^2 = 41/96$, Arb `N = 20 000` vs somme directe `200 000` | `15 s` | `69916b7` | `01_wurtzite_voronoi_exact.log` |
| Rejeu de `wurtzite [2,1495 ; 2,1505]` (`pad = 3e-5`) + 3 contrôles sur `cert_check_g` fusionné de `main` | **confirmé** | Bande complète (`1 616 838` feuilles), SHA-256 identique à `wurtzite_replayed_by_claude.txt`, contrôles `--plant`, `--sound`, `drop_leaf` 3/3 PASS | `224 s` | `69916b7` | `02_wurtzite_215_replay.log` |

---

## 1. Preuve lisible en une page par un humain

La preuve complète et autonome est consignée dans [`experiments/F48_wurtzite/V3_agy/PROOF_1PAGE.md`](PROOF_1PAGE.md). Elle tient en une page et suit quatre étapes élémentaires :
1. Définition cristallographique ($P6_3mc$, $a=1$, $c=\sqrt{8/3}$, $u=3/8$), norme entière $n = 72|x|^2 = 8(D_1^2 - D_1 D_2 + D_2^2) + 3 D_3^2$ et séparation modulo 8 des espèces ($\mathrm{Zn} : n \equiv 0 \pmod 8$, $\mathrm{S} : n \equiv 3 \pmod 8$, d'où $|a(n)| = \#\{x \in S : 72|x|^2 = n\}$).
2. Transitivité isométrique sous $\langle \tau, \rho, \Lambda \rangle$ $\implies$ toutes les cellules de Voronoï ont pour volume $\frac{\operatorname{covol}(\Lambda)}{4} = \frac{\sqrt{2}}{4}$, soit $72^{3/2}\cdot\frac{\sqrt{2}}{4} = \mathbf{216}$ dans les coordonnées $\tilde{x} = \sqrt{72}\,x$.
3. Décomposition en tiges verticales A et B : majoration horizontale $D_A, D_B \le \frac{1}{3}$ (rayon circonscrit du triangle équilatéral de côté $1$) + majoration verticale $\min(\delta_A, \delta_B) \le \frac{3}{16}c$ (demi-longueur du plus grand trou entre $\{0, \frac{3}{8}, \frac{4}{8}, \frac{7}{8}\}$ sur $\mathbb{R}/\mathbb{Z}$), donnant $h^2 \le \frac{1}{3} + (\frac{3}{16})^2\frac{8}{3} = \mathbf{\frac{41}{96}}$, et atteinte exacte au centre de cage $p^\star = (\mathbf{u}_C, \frac{3}{16}c)$ (équidistant de 6 atomes).
4. Passage à la borne supérieure `tail_upper` (via $(1+u)(1-u) = 1 - u^2 < 1 \implies |y|/|\tilde{x}| < \sqrt{N}/(\sqrt{N}-\tilde{h})$) et au volet inférieur `C2`.

---

## 2. Contrôle indépendant en arithmétique rationnelle pure (`v3_wurtzite_voronoi_exact.py`)

### Amélioration par rapport à `V2_agy/verify_wurtzite_tail.py`
Dans `V2_agy/verify_wurtzite_tail.py`, le tri cyclique des sommets de chaque face utilisait `math.atan2(float(...), float(...))` (un passage en flottant) et ne construisait la cellule que pour le site $\mathrm{Zn}_1$. Le script V3 `v3_wurtzite_voronoi_exact.py` supprime **100 % des flottants** de toute la géométrie de Voronoï (tri cyclique par déterminants exacts dans $\mathbb{Q}$, test strict de convexité par déterminant à chaque coin de face, vérification de variété fermée orientable arête par arête, formule d'Euler $V - E + F = 2$, tétraèdres orientés tous strictement positifs) et exécute la construction sur **les 4 sites de Wyckoff indépendamment**.

### Résultats bruts (`01_wurtzite_voronoi_exact.log`, `15 s`)
- **Preuve algébrique de complétude de la boîte `[-3, 3]^3` :** tout vecteur relatif hors `[-3, 3]^3` vérifie $n \ge \min(726, 600, 867) = 600 > 250$ (`PASS`).
- **4/4 sites de Wyckoff (`Zn1`, `Zn2`, `S1`, `S2`) :** chacun donne exactement :
  - $V = 15$ sommets, $E = 24$ arêtes, $F = 11$ faces ($V - E + F = 2$, chaque arête dirigée appariée une et une seule fois à son opposée) ;
  - spectre des faces `(n_voisin, nb_côtés)` identique : `[(27, 6)×3, (27, 9), (72, 3)×6, (75, 3)]` (les 4 premiers voisins tétraédriques à $n=27$ dont une face ennéagonale axiale, 6 seconds voisins à $n=72$, et 1 troisième voisin axial à $n=75$) ;
  - spectre des normes carrées des sommets : **`{11/32 : 12 sommets, 41/96 : 3 sommets}`** $\implies \max |v|^2 = \mathbf{41/96}$ ;
  - auto-certification de coupure : $72(2h)^2 = 288 \cdot \frac{41}{96} = \mathbf{123} < 180 < 250$ ;
  - volume rationnel exact : $\operatorname{vol}_{\mathbb{Q}^3} = \mathbf{1/8} \implies \operatorname{vol}_{\mathrm{phys}} = 2\sqrt{2}\cdot\frac{1}{8} = \frac{\sqrt{2}}{4} \implies \operatorname{vol}_{\mathrm{scaled}} = \mathbf{216}$ (`72^3 * 2 / 16 = 46656 = 216^2`).
- **Note corrective sur un commentaire de `V2_agy` :** le commentaire d'en-tête de `V2_agy/verify_wurtzite_tail.py` (ligne 17) parlait de *« 6 hexagonal-channel cage centers (u_C, +-3c/16) »*. Le décompte exact ci-dessus clarifie ce point : **chaque cellule de Voronoï** $V(x)$ possède exactement **3 sommets** à distance carrée $41/96$ (les 3 centres de cage du bon côté axial ; du côté opposé, un atome d'une tige B est plus proche), tandis que **chaque centre de cage** $p^\star = (\mathbf{u}_C, \frac{3}{16}c)$ est équidistant de **6 atomes** (`3 Zn1` à $z=0$ et `3 S1` à $z = \frac{3}{8}c$). Cela ne change ni $h^2 = 41/96$ ni le volume `216`, mais corrige une imprécision de commentaire.
- **Queues Arb 256 bits (`N = 20 000`, somme directe jusqu'à `200 000`) :**
  - `0` couche mixte Zn/S sur $1 \le n \le 200\,000$ ;
  - $\sigma = 2,15$ : `direct(to 200k) = 5.5623432e-5 < C2_lower = 6.7299291e-5 < U_wurtz = 8.9624399e-5` (`PASS`) ;
  - $\sigma = 2,20$ : `direct(to 200k) = 3.2467078e-5 < C2_lower = 3.8027918e-5 < U_wurtz = 5.1128667e-5` (`PASS`).

### Ce que ce contrôle rationnel **prouve** exactement, et ce qu'il **suppose**

- **Ce qu'il prouve (sans flottant pour la géométrie) :**
  1. Que la boîte entière `[-3, 3]^3` contient **tous** les vecteurs relatifs de norme $n \le 250$ entre deux sites quelconques de $S$ (borne quadratique algébrique $\ge 600 > 250$).
  2. Que pour **chacun des 4 sites de Wyckoff** indépendamment (sans postuler la transitivité), l'intersection des demi-espaces médiateurs de $n \le 180$ (vérifiée contre tous les $n \le 250$) est un polyèdre convexe borné à 15 sommets, 24 arêtes et 11 faces dont **tous** les sommets vérifient $|v|^2 \le 41/96$, avec égalité atteinte en 3 sommets par cellule.
  3. Que **aucun** site de $S$ hors $n \le 180$ ne peut couper ce polyèdre (car tout point de distance $> 2h$, soit $n > 288 \cdot \frac{41}{96} = 123$, a son demi-espace médiateur strictement disjoint de la boule de rayon $h$). Le polyèdre calculé est donc **exactement** la cellule de Voronoï de l'ensemble infini $S$.
  4. Que le volume exact de chacune des 4 cellules est $1/8$ en coordonnées rationnelles $(X, Y_t, Z_t)$, soit $\sqrt{\det G}/8 = \sqrt{2}/4$ en unités physiques et exactement `216` en coordonnées $\tilde{x} = \sqrt{72}\,x$.
  5. Que le point $p^\star = (\mathbf{u}_C, \frac{3}{16}c)$ atteint exactement $\operatorname{dist}(p^\star, S)^2 = 41/96$.

- **Ce qu'il suppose explicitement :**
  1. **La définition cristallographique de la wurtzite idéale** ($P6_3mc$, $c/a = \sqrt{8/3}$, $u = 3/8$, 4 classes $(D_1, D_2, D_3) \bmod (3,3,8)$ données dans `PREREG.md`). La wurtzite réelle de ZnS ($c/a \ne \sqrt{8/3}$) est hors périmètre.
  2. **L'invariance par translation de $S$ sous $\Lambda$** (qui ramène l'infinité des cellules de Voronoï aux 4 représentants $\mathbf{b}_0, \dots, \mathbf{b}_3$), ainsi que les théorèmes classiques de géométrie convexe/euclidienne (le diagramme de Voronoï d'un ensemble discret périodique pave $\mathbb{R}^3$ à intérieurs disjoints ; le maximum de la fonction convexe $|p|^2$ sur un polytope compact est atteint en un sommet ; et l'argument de comparaison intégrale de `PROOF_1PAGE.md` §4).
  3. **La correction de l'interpréteur Python (`fractions.Fraction`)** pour la géométrie rationnelle, et celle de `python-flint` (Arb) uniquement pour la vérification numérique finale des queues.

---

## 3. Rejeu de `wurtzite [2,1495 ; 2,1505]` sur `cert_check_g` fusionné de `main` (`69916b7`)

Journal brut : `02_wurtzite_215_replay.log` (`123 s` de recherche + `96 s` de vérification + contrôles, total `224 s`).
- **SHA-256 régénéré :** `f7c9c404d124f6d2c0140cc3a677082da7c0cb9740d580b6fb7782944420b028` — **coïncide exactement** avec le préfixe `f7c9c404d124f6d2c014...` consigné dans `V2_agy/wurtzite_replayed_by_claude.txt`.
- **Sortie `cert_check_g` :** `leaves=1616838 (274054 + 1342784)`, `slack=[9.018478e-4 +/- 1.51e-16]`, `worst_lower_bound=[3.3114074e-10 +/- 4.48e-16]`, `STRIP_CERTIFIED: pass` (`rc = 0`) — identique chiffre pour chiffre.
- **Contrôles de bout en bout sur `main` :**
  - `--plant` : `C3_planted_zero_not_certified: pass` (`rc = 0`, `worst = -8.546e-4`) ;
  - `--sound` : `C5` (`70` boîtes, `0` violation) + `C6` (`40` points, `0` violation, `E = 1.24163e-5`) (`rc = 0`) ;
  - `drop_leaf` : `C1_complete_tree_drop_leaf: FAIL` (`rc = 2`, rejet attendu).

---

## Ce que ce rapport ne montre pas

1. **Aucune relecture humaine encore effectuée :** la preuve d'une page `PROOF_1PAGE.md` et le script `v3_wurtzite_voronoi_exact.py` sont produits par une IA (famille Gemini) et attendent la relecture d'un mathématicien humain (et/ou du producteur Claude).
2. **Preuve non formalisée en Lean 4 :** ni le théorème $h^2 = 41/96$ ni l'inégalité intégrale de queue ne sont encore vérifiés par le noyau Lean 4.
3. **Bande isolée et structure idéale uniquement :** `[2,1495 ; 2,1505]` est une bande isolée de largeur `0,001` (pas un demi-plan complet jusqu'à `2,1986`), et porte uniquement sur la wurtzite idéale ($c/a = \sqrt{8/3}$, $u = 3/8$).

---

*Vérification croisée V3 (Priorité 2.3 — Wurtzite) réalisée par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM, exécution séquentielle `nice -n 19`) le 2026-12-23, assistance IA déclarée. Aucun palier promu.*
