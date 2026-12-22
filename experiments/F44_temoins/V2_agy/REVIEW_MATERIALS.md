# Relecture V2 indépendante des sept matériaux ajoutés dans `cert_check_g` (F44 / F46 / F47)

**Date** : 22 décembre 2026  
**Vérificateur** : Antigravity (`agy`, Gemini Carbon High) — famille distincte du producteur (Claude Opus 5.5)  
**Branche de travail** : `agora/agy/cert-check-v2` (créée depuis `agora/claude/cert-check-materials`, ancêtre producteur `b51f3d6`)  
**Périmètre** : §1 de `CONSIGNE_AGY_relance.md` — vérification cristallographique indépendante des 7 matériaux ajoutés (`cs`, `fcc`, `bcc`, `cuprite`, `perovA`, `perovB`, `perovO`), audit du facteur `q_max` des deux côtés (`tail_upper` et C2), preuve de la borne de queue $\mathbb{Z}^3$ mise à l'échelle, et batterie de mutants avec sorties brutes archivées.  
**Palier** : aucun palier promu par l'agent (proposition pour Xav uniquement).

---

## Synthèse exécutive du §1

1. **Charges $q(x)$, neutralité, couches et formes thêta (§1.1) — CONFIRMÉ (0 écart sur $N = 20\,000$)** :  
   Notre énumération indépendante construite directement depuis les positions de Wyckoff publiées (*International Tables for Crystallography*, vol. A, groupes n° 221, 224, 225, 229 ; Wyckoff, *Crystal Structures*, vol. 1–2) reproduit **exactement** $a(n)$ pour tout $1 \le n \le 20\,000$ sur chacun des 7 matériaux, vérifie la neutralité électrique de maille de $\mathrm{Cu_2O}$ et $AB\mathrm{O}_3$, l'invariance par changement de site équivalent ($\mathrm{O}(2a)$ pour la cuprite, les trois sites $\mathrm{O}(3c)$ pour `perovO`), les identités algébriques croisées avec `nacl`/`cscl`, et les formes closes en fonctions thêta de Jacobi à 256 bits dans `python-flint`/Arb (`|diff| <= 2e-73` pour $\tau \in \{0{,}25 ; 0{,}35 ; 0{,}60\}$).
2. **Facteur `q_max` des deux côtés (§1.2) — FAILLE DE COUPLAGE TROUVÉE SUR `b51f3d6`, PUIS CORRIGÉE** :  
   - Dans `b51f3d6`, `mat.q_max()` multiplie bien à la fois `tail_upper` (ligne 742) et les deux termes de `TailC2Data` (`s_exact` ligne 792 et `beyond` ligne 851). Les mutants unilatéraux **M1** (`q_max` omis dans `tail_upper` seul) et **M2b** (facteur divisé par 2 dans `tail_upper`) sont bien rejetés par C2 (`rc = 2`), tandis que **M2a** (`q_max` omis dans C2) montre effectivement l'affaiblissement de C2 (`rc = 0`).
   - **Réfutation partielle de `b51f3d6` (mutant M3)** : parce que `tail_upper` et `TailC2Data` appelaient **la même fonction** `Material::q_max()`, le mutant exact demandé au §1.4 — **mettre `q_max` à `1.0` pour la pérovskite dans `Material::q_max()`** — divisait simultanément les deux côtés par $4$, **franchissait C2 (`rc = 0`) ainsi que `cargo test` (`10/10 ok`)**, et **certifiait à tort (`rc = 0, certified=True`)** un certificat `perovA` sans marge (`pad = 0`, $N = 2000$) que le vrai contrôleur rejette (`rc = 1`) ! Or pour `perovA` et `perovB`, la queue $\mathbb{Z}^3$ non mise à l'échelle ($q_{\max}=1$) est **mathématiquement fausse** (strictement inférieure d'environ $25\%$ à la vraie queue $\sim 1{,}5\,T_{\mathbb{Z}^3}$).
   - **Correctif appliqué** : dans `TailC2Data::build`, le facteur `c2_qmax` est désormais calculé indépendamment en balayant `|z3_site_charge(mat, x, y, z)|` sur une super-maille période $4\times 4\times 4$, sans appeler `Material::q_max()`, et les 14 matériaux sont couverts par `tails_exceed_direct_sums_and_c2_lower_bounds`. En Phase B, **M3 est immédiatement rejeté par C2 (`rc = 2`) et par les tests unitaires (`rc = 101`)**.
3. **Borne de queue $q_{\max} \cdot U_{\mathbb{Z}^3}(\sigma, N)$ (§1.3) — CONFIRMÉE ET OPTIMALE** :  
   Preuve complète rédigée au §3 ci-dessous (injectivité dans $\mathbb{Z}^3$, majoration $|a(n)| \le q_{\max} r_3(n)$, intégrale sur les cubes unités disjoints de rayon de recouvrement $h = \sqrt{3}/2$), complétée par la preuve que la constante $q_{\max}$ est **optimale** (atteinte sur une infinité de couches $n \equiv 12 \pmod{32}$ pour `cuprite` et `perovB`, et $n \equiv 3 \pmod 8$ pour `perovA`).
4. **Mutants (§1.4) — 8/8 non équivalents rejetés en Phase B** (+ identification d'une isospectralité radiale exacte sur la cuprite, mutant M8 vs M8b).

---

## 1. Vérification cristallographique indépendante des charges $q(x)$, couches et formes thêta (§1.1)

Script indépendant : [verify_materials_v2.py](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F44_temoins/V2_agy/verify_materials_v2.py)  
Sorties archivées : [verify_materials_v2_output.txt](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F44_temoins/V2_agy/verify_materials_v2_output.txt), [dominance_v2_output.txt](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F44_temoins/V2_agy/dominance_v2_output.txt).

### 1.1 Sources cristallographiques utilisées
- *International Tables for Crystallography*, Vol. A : *Space-Group Symmetry* (5e éd., Th. Hahn éd., Springer, 2005) :
  - **Groupe n° 221 ($Pm\bar{3}m$)** : positions spéciales $1a\ (0,0,0)$, $1b\ (\tfrac{1}{2},\tfrac{1}{2},\tfrac{1}{2})$, $3c\ (0,\tfrac{1}{2},\tfrac{1}{2}), (\tfrac{1}{2},0,\tfrac{1}{2}), (\tfrac{1}{2},\tfrac{1}{2},0)$ (centres des faces), et $3d\ (\tfrac{1}{2},0,0), (0,\tfrac{1}{2},0), (0,0,\tfrac{1}{2})$ (milieux des arêtes, inoccupés dans $AB\mathrm{O}_3$ lorsque $A$ est en $1a$ et $B$ en $1b$).
  - **Groupe n° 224 ($Pn\bar{3}m$, choix d'origine 1 en $\bar{4}3m$)** :
    - Wyckoff $2a$ (symétrie ponctuelle $\bar{4}3m$) : $(0,0,0)$ et $(\tfrac{1}{2},\tfrac{1}{2},\tfrac{1}{2})$ ;
    - Wyckoff $4b$ (symétrie ponctuelle $\bar{3}m$) : $(\tfrac{1}{4},\tfrac{1}{4},\tfrac{1}{4})$, $(\tfrac{3}{4},\tfrac{3}{4},\tfrac{1}{4})$, $(\tfrac{3}{4},\tfrac{1}{4},\tfrac{3}{4})$, $(\tfrac{1}{4},\tfrac{3}{4},\tfrac{3}{4})$.
  - **Groupe n° 225 ($Fm\bar{3}m$)** : Wyckoff $4a$ $(0,0,0), (0,\tfrac{1}{2},\tfrac{1}{2}), (\tfrac{1}{2},0,\tfrac{1}{2}), (\tfrac{1}{2},\tfrac{1}{2},0)$.
  - **Groupe n° 229 ($Im\bar{3}m$)** : Wyckoff $2a$ $(0,0,0), (\tfrac{1}{2},\tfrac{1}{2},\tfrac{1}{2})$.
- R. W. G. Wyckoff, *Crystal Structures*, 2e éd., Interscience : Vol. 1 (1963), chap. IV, structure $C3$ ($\mathrm{Cu_2O}$, cuprite : $\mathrm{O}$ en $2a$, coordination tétraédrique par $4\,\mathrm{Cu}$ ; $\mathrm{Cu}$ en $4b$, coordination linéaire par $2\,\mathrm{O}$) ; Vol. 2 (1964), chap. VII, structure $E2_1$ (pérovskite cubique idéale $AB\mathrm{O}_3$, ex. $\mathrm{SrTiO_3}$ / $\mathrm{BaTiO_3}$ : $A^{2+}$ en $1a$ coordonné à $12\,\mathrm{O}^{2-}$, $B^{4+}$ en $1b$ coordonné octaédriquement à $6\,\mathrm{O}^{2-}$ en $3c$).

### 1.2 Passage aux coordonnées entières dans $\mathbb{Z}^3$, neutralité et conventions de signe
Dans `verify_materials_v2.py`, nous avons énuméré $X = s(\mathbf{m} + \mathbf{r}_\alpha - \mathbf{r}_0)$ directement sur les translations de Bravais $\mathbf{m} \in \mathbb{Z}^3$ et la base fractionnaire $\{\mathbf{r}_\alpha\}$, sans utiliser les règles modulo du producteur :

| Matériau | Échelle $s$ | Base fractionnaire et charges | Somme maille | $q_{\max}$ | $\overline{|q|}/\mathbb{Z}^3$ | 6 premières couches $(n, a(n))$ |
|---|---:|---|---:|---:|---:|---|
| `cs` | $\times 1$ | $1a:(0,0,0)\ [+1]$ | $+1$ | $1$ | $1$ | $(1,6),(2,12),(3,8),(4,6),(5,24),(6,24)$ |
| `fcc` | $\times 2$ | $4a\ [+1]$ ($\Leftrightarrow x_1+x_2+x_3$ pair) | $+4$ | $1$ | $1/2$ | $(2,12),(4,6),(6,24),(8,12),(10,24),(12,8)$ |
| `bcc` | $\times 2$ | $2a\ [+1]$ ($\Leftrightarrow x_1\equiv x_2\equiv x_3 \pmod 2$) | $+2$ | $1$ | $1/4$ | $(3,8),(4,6),(8,12),(11,24),(12,8),(16,6)$ |
| `cuprite` | $\times 4$ | $\mathrm{O}(2a)\ [+2]$, $\mathrm{Cu}(4b)\ [-1]$, origine $\mathrm{O}(0,0,0)$ | $2(2)+4(-1)=\mathbf{0}$ | $2$ | $1/8$ | $(3,-4),(11,-12),(12,16),(16,12),(19,-12),(27,-16)$ |
| `perovA` | $\times 2$ | $A(1a)\ [+2], B(1b)\ [+4], \mathrm{O}(3c)\ [-2]$, orig. $A$ | $2+4+3(-2)=\mathbf{0}$ | $4$ | $3/2$ | $(2,-24),(3,32),(4,12),(6,-48),(8,24),(10,-48)$ |
| `perovB` | $\times 2$ | idem, origine $B(\tfrac{1}{2},\tfrac{1}{2},\tfrac{1}{2})$ | $\mathbf{0}$ | $4$ | $3/2$ | $(1,-12),(3,16),(4,24),(5,-48),(8,48),(9,-60)$ |
| `perovO` | $\times 2$ | idem, origine $\mathrm{O}_z(\tfrac{1}{2},\tfrac{1}{2},0)$ | $\mathbf{0}$ | $4$ | $3/2$ | $(1,8),(2,-8),(4,-12),(5,32),(6,-16),(8,-24)$ |

**Remarque sur la convention de signe globale (sans impact mathématique)** :
- Pour $\mathrm{Cu_2O}$, les charges ioniques formelles chimiques sont $q(\mathrm{Cu}^+) = +1$ et $q(\mathrm{O}^{2-}) = -2$. Le PREREG F47 et le code somment $q_{\text{eff}}(x) = -q_{\text{formel}}(x) = \operatorname{sgn}(q_0)^{-1} q_{\text{formel}}(x)$ depuis l'oxygène origine, de sorte que le site origine porte $+2$ et ses $4$ premiers voisins $\mathrm{Cu}$ en $n=3$ donnent $a(3) = -4 < 0$ (convention de Madelung où les voisins de signe opposé contribuent négativement).
- Pour `perovA`, `perovB` et `perovO`, le PREREG F47 et le code conservent la même charge formelle brute $(A:+2, B:+4, \mathrm{O}:-2)$ quelle que soit l'origine : pour `perovO` (origine sur un anion $\mathrm{O}^{2-}$), les $2$ premiers voisins linéaires $B^{4+}$ en $n=1$ donnent ainsi $a(1) = +8 > 0$ (potentiel électrostatique brut $\Phi(\mathrm{O})$, opposé de $-q_{\text{eff}}$). Comme $|-Z(s)| = |Z(s)|$, un facteur global $-1$ laisse invariants les zéros, les seuils de dominance et toutes les bornes de feuilles sur le tore de Bohr.

**Contrôles supplémentaires validés** :
- **Égalité exacte** `a_basis(n) == a_producer(n)` pour tout $1 \le n \le 20\,000$ sur les 7 matériaux (`0` différence).
- **Invariance d'origine sur orbite de Wyckoff** : placer l'origine sur le second site $\mathrm{O}(2a) = (\tfrac{1}{2},\tfrac{1}{2},\tfrac{1}{2})$ de la cuprite ou sur $\mathrm{O}_x = (0,\tfrac{1}{2},\tfrac{1}{2})$ / $\mathrm{O}_y = (\tfrac{1}{2},0,\tfrac{1}{2})$ de la pérovskite donne exactement la même série ($N = 2000$).
- **Identités algébriques exactes** ($1 \le n \le 20\,000$) :
  $$a_{\text{nacl}}(n) = 2\,a_{\text{fcc}}(n) - a_{\text{cs}}(n), \qquad a_{\text{cscl}}(n) + a_{\text{bcc}}(n) = 2\,a_{\text{cs}}(n/4)\,\mathbf{1}_{4\mid n},$$
  $$a_{\text{perovA}}(n) + a_{\text{perovB}}(n) + 3\,a_{\text{perovO}}(n) + 3\,a_{\text{perov},3d}(n) = 0.$$
- **Formes thêta de Jacobi en arithmétique de boules Arb (256 bits)** : avec $e = \theta_3(0, e^{-4\pi\tau})$ et $o = \theta_2(0, e^{-4\pi\tau})$, la comparaison directe entre $q(0) + \sum_{n=1}^{1600} a(n)e^{-\pi\tau n}$ et les 7 formes closes ($\theta_3(\tau)^3$, $\tfrac{1}{2}(\theta_3(\tau)^3+\theta_4(\tau)^3)$, $e^3+o^3$, $2(\theta_3(16\tau)^3+\theta_2(16\tau)^3) - \tfrac{1}{2}o^3$, $2e^3+4o^3-6eo^2$, $4e^3+2o^3-6e^2o$, $-2e(e-o)^2$) donne `|diff| <= 1.99e-73` pour $\tau \in \{0{,}25 ; 0{,}35 ; 0{,}60\}$ (confirmant aussi `theta_check.py`).
- **Seuils de dominance indépendants en Arb** (`dominance_v2_output.txt`, sans EpsteinLib) :
  - à $N = 20\,000$ avec la queue $q_{\max} U_{\mathbb{Z}^3}$ : `cuprite` $2{,}1536105$ (PREREG $2{,}1536$), `perovA` $2{,}5009297$ ($2{,}5009$), `perovB` $2{,}0208077$ ($2{,}0208$), `perovO` $2{,}0638412$ ($2{,}0638$) ;
  - encadrement rigoureux de la somme infinie à $N = 80\,000$ : `cs` $\in [2{,}289408, 2{,}289519]$ (PREREG $2{,}289517$), `fcc` $\in [2{,}040410, 2{,}044062]$ ($2{,}042242$), `bcc` $\in [2{,}361329, 2{,}361896]$ ($2{,}361469$).

---

## 2. Audit du facteur `q_max` des deux côtés (`tail_upper` et C2) (§1.2)

### 2.1 État du code producteur (`b51f3d6`)
Dans `b51f3d6`, `Material::q_max()` renvoie `2.0` pour `Cuprite`, `4.0` pour `PerovA | PerovB | PerovO`, et `1.0` pour `Cs | Fcc | Bcc | NaCl | CsCl | ZnS`. Ce facteur multiplie effectivement :
1. `tail_upper` : `(factor * pi.scale(4.0) * pwr / (two_s - Iv::point(3.0))).scale(mat.q_max())` ;
2. les deux composantes de `TailC2Data::lower_bound` : la somme exacte sur $N < n \le 2N$ (`(c as u128) * qm` dans `TailC2Data::build`) et le reste intégral au-delà de $2N$ (`.scale(self.mat.q_max())`).

Les mutants unilatéraux construits dans [run_mutants_v2.py](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F44_temoins/V2_agy/run_mutants_v2.py) confirment l'effet d'un oubli d'un seul côté sur `perovA [2.4695, 2.4705]` :
- **Mutant M1 (`q_max` omis dans `tail_upper`, conservé dans C2)** : **attrapé par C2 (`rc = 2`)** — `tail_2.2 = 0.00907472 < lower_2.2 = 0.03466288`.
- **Mutant M2a vs M2b (rôle de `q_max` dans C2)** : si `tail_upper` utilise par erreur un facteur moitié trop petit (`2.0` au lieu de `4.0` sur `perovA`), le contrôle C2 sans `q_max` (**M2a**) laisse passer l'erreur (`0.018149 > 0.008666`, `rc = 0`), tandis que le contrôle C2 avec `q_max` des deux côtés (**M2b**) **l'attrape immédiatement (`rc = 2`, `0.018149 < 0.034663`)**.

### 2.2 Faille de couplage découverte (mutant M3) et correction
Parce que `tail_upper` et `TailC2Data` appelaient dans `b51f3d6` **exactement le même accesseur `Material::q_max()`**, toute erreur dans `Material::q_max()` affectait identiquement la borne supérieure et le garde-fou C2 :
- Avec **M3** (`Material::PerovA | PerovB | PerovO => 1.0` dans `fn q_max(self)`, mutant explicitement cité au §1.4 de la consigne), C2 comparait $1{,}0 \cdot U_{\mathbb{Z}^3}$ à $1{,}0 \cdot L_{\mathbb{Z}^3}$ et **passait (`rc = 0`)** !
- Pis : sur un certificat `perovA` à `pad = 0` et $N = 2000$ sur `[2.4690, 2.4710]`, le vrai binaire `b51f3d6` rejette légitimement la bande (`rc = 1`, `worst_lower_bound = -0.16588885`), tandis que le mutant **M3 la certifiait à tort (`rc = 0`, `worst_lower_bound = +1.6500977e-5`, `STRIP_CERTIFIED: pass`)**, et `cargo test` passait 10/10 car les 7 nouveaux matériaux n'avaient pas été ajoutés à `tails_exceed_direct_sums_and_c2_lower_bounds`.
- Or pour `perovA` et `perovB`, poser `q_max = 1` n'est pas seulement une perte de marge : c'est **mathématiquement faux**, car la moyenne asymptotique de $|q|$ par point de $\mathbb{Z}^3$ vaut $\frac{2+4+6}{8} = \frac{3}{2} > 1$ (sans aucune annulation intra-couche pour `perovA` puisque $n \bmod 4$ sépare $A$, $B$ et $\mathrm{O}$). Dès $N = 1000$ à $\sigma = 2{,}2$, la seule somme finie $\sum_{1000 < n \le 20000} |a_{\text{perovA}}(n)| n^{-2{,}2} = 0{,}093712$ dépasse déjà strictement `tail_Z3(2.2, 1000) = 0.083758` !

**Correction intégrée dans `cert_check_g.rs`** : `TailC2Data::build` calcule désormais `c2_qmax` indépendamment par balayage direct de `|z3_site_charge(mat, x, y, z)|` sur $(x,y,z) \in \{0,1,2,3\}^3$, sans appeler `Material::q_max()`. Dès lors, M3 échoue en C2 (`rc = 2`) et échoue aux tests unitaires (`rc = 101`).

*Note sémantique mineure sur le nom de C2* : pour les sous-réseaux dilués (`fcc`, `bcc`, `cscl`, `zns`, `cuprite`, `perov*`), $q_{\max} L_{\mathbb{Z}^3}(\sigma, N)$ est une borne inférieure rigoureuse de la **queue majorante** $q_{\max} \sum_{n>N} r_3(n)n^{-\sigma}$ (et non de la queue vraie $\sum_{n>N} |a(n)|n^{-\sigma}$, qui est plus petite d'un facteur $\overline{|q|}/q_{\max}$). C'est précisément ce qu'il faut pour empêcher une sous-évaluation de la formule $q_{\max} U_{\mathbb{Z}^3}$ réellement utilisée dans `slack`.

---

## 3. Preuve que $q_{\max} \cdot U_{\mathbb{Z}^3}(\sigma, N)$ est une borne supérieure rigoureuse (§1.3)

**Proposition.** *Pour chacun des matériaux $M \in \{\text{cs}, \text{fcc}, \text{bcc}, \text{cuprite}, \text{perovA}, \text{perovB}, \text{perovO}\}$, avec $q_{\max}(M) \in \{1, 1, 1, 2, 4, 4, 4\}$, tout entier $N \ge 1$ et tout réel $\sigma > 3/2$, on a :*
$$\sum_{n > N} |a_M(n)|\,n^{-\sigma} \;\le\; q_{\max}(M)\,\left(\frac{\sqrt{N}}{\sqrt{N} - h}\right)^{2\sigma} \frac{4\pi\,\left(\sqrt{N} - h\right)^{3 - 2\sigma}}{2\sigma - 3}, \qquad h = \frac{\sqrt{3}}{2}.$$

**Démonstration.**
1. **Injectivité des sites dans $\mathbb{Z}^3$ (absence de superposition de charges en un même point).**  
   Dans les coordonnées entières mises à l'échelle ($s = 1$ pour `cs`, $s = 2$ pour `fcc`, `bcc`, `perovA/B/O`, $s = 4$ pour `cuprite`), le réseau de périodes de la maille cubique est $(s\mathbb{Z})^3$, et les sites de la base translatée $s(\mathbf{r}_\alpha - \mathbf{r}_0)$ appartiennent à des classes résiduelles **deux à deux distinctes** dans $(\mathbb{Z}/s\mathbb{Z})^3$ :
   - `cs` ($s=1$) : $1$ classe $(0,0,0)$ ;
   - `fcc` ($s=2$) : $4$ classes de somme paire dans $(\mathbb{Z}/2\mathbb{Z})^3$ ;
   - `bcc` ($s=2$) : $2$ classes $(0,0,0)$ et $(1,1,1)$ dans $(\mathbb{Z}/2\mathbb{Z})^3$ ;
   - `cuprite` ($s=4$) : $6$ classes distinctes $(0,0,0), (2,2,2), (1,1,1), (3,3,1), (3,1,3), (1,3,3)$ dans $(\mathbb{Z}/4\mathbb{Z})^3$ ;
   - `perovA/B/O` ($s=2$) : $5$ classes distinctes dans $(\mathbb{Z}/2\mathbb{Z})^3$ ($1$ de parité $0$, $1$ de parité $3$, $3$ de parité $2$).  
   Ainsi, l'application $(\mathbf{m}, \alpha) \mapsto x = s\mathbf{m} + s(\mathbf{r}_\alpha - \mathbf{r}_0) \in \mathbb{Z}^3$ est **injective** : chaque point $x \in \mathbb{Z}^3$ porte au plus un site du cristal, donc une unique charge $q_M(x)$ vérifiant $|q_M(x)| \le q_{\max}(M)$ (et $q_M(x) = 0$ hors des classes occupées).
2. **Majoration couche par couche.**  
   Pour tout entier $n \ge 1$, tous les sites de norme entière $n$ sont des points distincts de la sphère $\{x \in \mathbb{Z}^3 : |x|^2 = n\}$, de cardinal $r_3(n)$. Par inégalité triangulaire :
   $$|a_M(n)| = \left|\sum_{\substack{x \in \mathbb{Z}^3 \\ |x|^2 = n}} q_M(x)\right| \;\le\; \sum_{\substack{x \in \mathbb{Z}^3 \\ |x|^2 = n}} |q_M(x)| \;\le\; q_{\max}(M)\,\sum_{\substack{x \in \mathbb{Z}^3 \\ |x|^2 = n}} 1 \;=\; q_{\max}(M)\,r_3(n).$$
   *(Point délicat souligné dans la consigne : si deux sites physiques distincts avaient pu tomber sur le même $x \in \mathbb{Z}^3$, leurs charges auraient pu s'additionner au-delà de $q_{\max}$ ; l'injectivité établie en 1 l'exclut.)*
3. **Comparaison intégrale sur les cubes unités de Voronoï de $\mathbb{Z}^3$.**  
   Pour chaque $x \in \mathbb{Z}^3$ tel que $|x|^2 > N$ (donc $|x| > R := \sqrt{N} \ge 1 > h := \sqrt{3}/2$), associons-lui son cube unité centré $C_x = x + [-\tfrac{1}{2}, \tfrac{1}{2}]^3$, de volume $1$ et de demi-diagonale (rayon de recouvrement de $\mathbb{Z}^3$) $\sup_{u \in [-\frac{1}{2},\frac{1}{2}]^3} |u| = \frac{\sqrt{3}}{2} = h$. Les intérieurs des cubes $\{C_x\}_{|x|>R}$ sont deux à deux disjoints. Pour tout $y \in C_x$, on a $|y - x| \le h$, d'où :
   - $|y| \ge |x| - h > R - h > 0$, donc $\bigsqcup_{|x|>R} C_x \subset \{y \in \mathbb{R}^3 : |y| > R - h\}$ ;
   - $|y| \le |x| + h \implies \dfrac{|y|}{|x|} \le 1 + \dfrac{h}{|x|} < 1 + \dfrac{h}{R} = \dfrac{R+h}{R} < \dfrac{R}{R-h}$ (car $R^2 - h^2 < R^2$), donc $|x|^{-2\sigma} \le \left(\dfrac{R}{R-h}\right)^{2\sigma} |y|^{-2\sigma}$.  
   En intégrant sur $y \in C_x$ puis en sommant sur $|x| > R$ pour $\sigma > 3/2$ :
   $$\sum_{n > N} r_3(n)\,n^{-\sigma} = \sum_{\substack{x \in \mathbb{Z}^3 \\ |x| > R}} |x|^{-2\sigma} \le \left(\frac{R}{R-h}\right)^{2\sigma} \int_{|y| > R - h} |y|^{-2\sigma}\,dy = \left(\frac{R}{R-h}\right)^{2\sigma} \frac{4\pi\,(R - h)^{3 - 2\sigma}}{2\sigma - 3}.$$
   La multiplication par $q_{\max}(M) > 0$ conclut la preuve, et l'arrondi sortant de `Iv` dans `tail_upper` préserve l'inégalité. $\square$

**Remarque d'optimalité de $q_{\max}$ dans $|a_M(n)| \le q_{\max} r_3(n)$** :
- Si $n \equiv 3 \pmod 8$, les carrés modulo $8$ étant $\{0,1,4\}$, $x^2+y^2+z^2 = n$ impose $x,y,z$ tous impairs : sur chacune de ces couches (en nombre infini), **tous** les points de $\mathbb{Z}^3$ tombent sur le sous-réseau $B^{4+}$ de `perovA`, donc $a_{\text{perovA}}(n) = +4\,r_3(n) = q_{\max} r_3(n)$ avec égalité exacte.
- Si $n \equiv 12 \pmod{32}$, $x^2+y^2+z^2 \equiv 0 \pmod 4$ impose $x=2u, y=2v, z=2w$, puis $u^2+v^2+w^2 \equiv 3 \pmod 8$ impose $u,v,w$ impairs, soit $(x,y,z) \equiv (2,2,2) \pmod 4$ pour **toute** représentation de $n$ : sur cette infinité de couches, $a_{\text{cuprite}}(n) = +2\,r_3(n)$ et $a_{\text{perovB}}(n) = +4\,r_3(n)$ atteignent tous deux $q_{\max} r_3(n)$ avec égalité exacte.

---

## 4. Batterie de mutants (§1.4) et sorties brutes

Harnais reproductible : [run_mutants_v2.py](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F44_temoins/V2_agy/run_mutants_v2.py)  
Sorties brutes intégrales :
- Phase A (sur `b51f3d6` non modifié) : [mutants_phaseA_b51f3d6_output.txt](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F44_temoins/V2_agy/mutants_phaseA_b51f3d6_output.txt)
- Phase B (après durcissement de `c2_qmax` et ajout de `wurtzite`) : [mutants_phaseB_hardened_output.txt](file:///mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/cert-check-v2/experiments/F44_temoins/V2_agy/mutants_phaseB_hardened_output.txt)

### 4.1 Tableau récapitulatif des mutants

| ID | Cible et mutation | Phase A (`b51f3d6` producteur) | Phase B (`cert_check_g` durci) | Verdict |
|---|---|---|---|---|
| **M1** | §1.2 : omission de `.scale(mat.q_max())` dans `tail_upper` seul | `rc=2` (`C2: FAIL`, `0.00907 < 0.03466`) | `rc=2` (`C2: FAIL`) | **Rejeté (C2)** |
| **M2a** | §1.2 (démo) : `q_max` omis dans C2 + `tail_upper` divisé par 2 sur `perovA` | `rc=0` (C2 affaibli contourné) | *(démo Phase A uniquement)* | Prouve la nécessité du facteur des 2 côtés |
| **M2b** | §1.2 : `tail_upper` divisé par 2 (`2.0` au lieu de `4.0`) avec C2 bilatéral | `rc=2` (`C2: FAIL`, `0.01815 < 0.03466`) | `rc=2` (`C2: FAIL`) | **Rejeté (C2)** |
| **M3** | §1.4 : `q_max` mis à `1.0` pour `PerovA/B/O` dans `Material::q_max()` | **`rc=0` (FUITE ! Certifie même à tort `perovA_lowpad` rejeté en base, tests `rc=0`)** | **`rc=2` (`C2: FAIL`, `0.00907 < 0.03466`) et tests `rc=101`** | **Faille trouvée puis corrigée** |
| **M4** | §1.4 : inversion du signe de $\mathrm{Cu}$ dans `cuprite` (`-1 -> +1`) | `rc=1` (`worst=-0.2027`, tests `rc=101`) | `rc=1` (`worst=-0.2063`, tests `rc=101`) | **Rejeté** |
| **M5** | §1.4 : inversion du signe de $\mathrm{O}$ dans la pérovskite (`-2 -> +2`) | `rc=1` (`worst=-3.7579`, tests `rc=101`) | `rc=1` (`worst=-3.7579`, tests `rc=101`) | **Rejeté** |
| **M6** | §1.4 : décalage de parité faux sur `perovO` (`(1,0,0)` site $3d$ vide au lieu de `(1,1,0)` $3c$) | `rc=1` (`worst=-6.6348`, tests `rc=101`) | `rc=1` (`worst=-6.6348`, tests `rc=101`) | **Rejeté** |
| **M7** | §1.4 : parité `bcc` fausse (sous-réseau pair seul, oubli de `(1,1,1)`) | `rc=1` (`worst=-0.1089`, tests `rc=101`) | `rc=1` (`worst=-0.1089`, tests `rc=101`) | **Rejeté** |
| **M8** | §1.4 : coset `(3,3,3)` au lieu de `(3,3,1)` dans `cuprite` | `rc=0` (**mutant mathématiquement équivalent**, cf. note ci-dessous) | remplacé par **M8b** | Isospectralité radiale exacte |
| **M8b** | §1.4 : coset `(3,3,2)` hors sous-réseau impair au lieu de `(3,3,1)` dans `cuprite` | — | `rc=1` (`worst=-0.0471`, tests `rc=101`) | **Rejeté** |
| **M9** | §2 : queue de Voronoï de `wurtzite` divisée par 2 | — | `rc=2` (`C2: FAIL`, `2.556e-5 < 3.803e-5`, tests `rc=101`) | **Rejeté (C2)** |
| **M10** | §2 : paramètre interne $u$ faux sur `wurtzite` (`(0,0,4)` soit $u=1/2$ au lieu de `(0,0,3)` $u=3/8$) | — | `rc=1` (`worst=-2.574e-5`, tests `rc=101`) | **Rejeté** |

**Note mathématique sur M8 et sur l'inversion globale $q \mapsto -q$** :
1. Dans M8, remplacer `(3,3,1)` par `(3,3,3)` mod $4$ détruit la géométrie tétraédrique 3D mais laisse $a_{\text{cuprite}}(n)$ **identiquement invariant pour tout $n \ge 1$** : la réflexion $(x,y,z) \mapsto (x,y,-z)$ préserve $x^2+y^2+z^2$ et envoie bijectivement $(4\mathbb{Z}+3)^2 \times (4\mathbb{Z}+1)$ sur $(4\mathbb{Z}+3)^3$. Vue depuis $\mathrm{O}=(0,0,0)$, toute classe impaire $(r_1,r_2,r_3) \in \{1,3\}^3$ a la même série thêta $(\theta_2(4\tau)/2)^3$. Dès que la faute de frappe sort de $\{1,3\}^3$ (**M8b** : `(3,3,2)`), le certificat est immédiatement rejeté (`rc = 1`).
2. De même, une inversion **globale** $q(x) \mapsto -q(x)$ remplace $Z(s)$ par $-Z(s)$, qui possède exactement le même module $|-Z_S(\sigma,\theta)| = |Z_S(\sigma,\theta)|$ et les mêmes zéros (elle est rejetée par les tests unitaires `coefficients_first_terms_f46_f47_materials`, mais un certificat d'absence de zéro de $Z$ certifie légitimement aussi $-Z$). Toute inversion **relative** entre espèces (**M4**, **M5**) modifie $|Z_S|$ et est rejetée à la fois à l'exécution (`rc = 1`) et par `cargo test` (`rc = 101`).

### 4.2 Extraits bruts décisifs (M3 avant et après durcissement)

**Phase A (`b51f3d6`, fuite de M3 sur le certificat `perovA_lowpad` rejeté en base)** :
```text
[baseline perovA_lowpad] rc=1 (expected 1)
perovA strip [2.4690,2.4710] M=13 N=2000 terms=247 slack=[0.2828427 +/- 4.33e-14] leaves=7688 first_order=124 second_order=21 certified=False worst_lower_bound=[-0.16588885 +/- 3.41e-13]
control STRIP_CERTIFIED: FAIL

--- M3_perov_qmax_1_in_helper (Phase A, b51f3d6) ---
[unit-tests] rc=0
[run perovA perovA_lowpad [2.4690,2.4710]] rc=0
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.049160666 +/- 1.44e-15]', 'lower_2.2': '[0.042479523 +/- 3.66e-15]', 'tail_s1': '[0.0046941067 +/- 1.44e-16]', 'lower_s1': '[0.0039612349 +/- 4.01e-16]'}
perovA strip [2.4690,2.4710] M=13 N=2000 terms=247 slack=[0.2687604 +/- 4.29e-14] leaves=7688 first_order=6666 second_order=1022 certified=True worst_lower_bound=[1.6500977e-5 +/- 3.36e-13]
control STRIP_CERTIFIED: pass
```

**Phase B (`cert_check_g.rs` durci, rejet immédiat de M3 en C2 avec `rc = 2` et en tests unitaires avec `rc = 101`)** :
```text
--- M3_perov_qmax_1_in_helper (Phase B, hardened) ---
[unit-tests] rc=101
[run perovA perovA_ok [2.4695,2.4705]] rc=2
control C2_tail_formula_exceeds_lower_bound_of_true_tail: FAIL {'tail_2.2': '[0.0090747225 +/- 3.12e-16]', 'lower_2.2': '[0.034662877 +/- 2.18e-14]', 'tail_s1': '[4.5722688e-4 +/- 1.67e-17]', 'lower_s1': '[0.0017334118 +/- 1.40e-15]'}
NO VERDICT: control failure in C2_tail_formula_exceeds_lower_bound_of_true_tail
[run perovA perovA_lowpad [2.4690,2.4710]] rc=2
control C2_tail_formula_exceeds_lower_bound_of_true_tail: FAIL {'tail_2.2': '[0.049160666 +/- 1.44e-15]', 'lower_2.2': '[0.16991809 +/- 1.46e-14]', 'tail_s1': '[0.0046941067 +/- 1.44e-16]', 'lower_s1': '[0.015844940 +/- 1.60e-15]'}
NO VERDICT: control failure in C2_tail_formula_exceeds_lower_bound_of_true_tail
```
