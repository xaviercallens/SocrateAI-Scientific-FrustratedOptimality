# PB, étage B pour ZnS — certificat Arb d'une racine réelle d'une série tordue (28 déc. 2026)

Producteur : Claude. Méthode, configuration et prédiction figées dans `ADDENDUM_PB_ZNS_2026-12-28.md` (tag `prereg/PINCE-PB-ZNS`,
commit 707b44f, poussé avant tout calcul ZnS de l'étage B). Aucun palier n'est posé. V2 (agy, VR-24, commit eec31cd) : **accept_with_notes**, aucune faille de soundness (§4 bis). `paper/` non touché.

## 1. Ce qui est certifié

| id | cristal | T (premiers à −1) | F_χ(σ_a) | F_χ(σ_b) | racine réelle certifiée | zéro certifié de l'article 1 | prédiction |
|---|---|---|---|---|---|---|---|
| Z1 | ZnS | {7, 11, 19} | F(1,855) = +0,0084483244084968… ± 4·10⁻²⁸ | F(1,880) = −0,0079732480802367… ± 5·10⁻²⁸ | dans (1,855 ; 1,880) | 1,7617 | tenue |

Boules Arb à 256 bits (milieux complets dans `B/Z1_zns_7_11_19.json`). Termes d'erreur au point 1,855 : TAIL_D ≈ 1,8·10⁻⁹⁶,
TAIL_U ≈ 2,7·10⁻⁶⁰, QERR ≈ 5,1·10⁻³⁴ (31 segments, U = 160/c′ ≈ 1,74·10⁹). Le vérificateur `pb_check.py`, étendu à ZnS, recalcule
ces bornes et accepte : « real root of F in [1.85499999999999999999999999999999971, 1.88000000000000000000000000000000029] ».

**Conséquence, aux deux mêmes conditions que `RESULT_PB_B.md` §1** (relation de Hecke r₃(p²n), vérifiée par force brute seulement ;
Righetti, arXiv:1601.05212, Th. B, non refait ni formalisé) : **σ*(ZnS) ≥ 1,855** (à 10⁻³³ près). Contre le demi-plan sans zéro
certifié 2,200, la pince de ZnS est **[1,855 ; 2,200]**. La mâchoire basse monte de 1,7617 (zéro isolé de l'article 1) à 1,855.
Le contrôle de cohérence gratuit tient : 1,855 < 2,200.

**Ce qui n'est pas aveugle.** La valeur d'étage X 1,8673 était connue au gel de l'addendum ; seule la certification était en jeu.
L'étage X de ZnS était, lui, à l'aveugle (ZnS non estimé au gel du PREREG).

**Ce qui reste.** La meilleure configuration d'étage X, T = {2, 3, 17} (σ_R ≈ 1,9422), contient 2. Elle demande une réduction 2-adique
et le terme polaire en s = 3/2 (`EVALUATOR.md` §3). Ce n'est pas fait : la pince de ZnS pourrait se resserrer jusqu'à ≈ 1,94.

## 2. Contrôles (addendum §4), tous exécutés avant le verdict

| contrôle | attendu | obtenu | fichier |
|---|---|---|---|
| C-bound | borne de §2 tenue pour les 1 463 valeurs de a et c′u ∈ {1, 2, 5, 10, 20, 40} ; la borne écrite avec c doit échouer | 8 778 couples, borne tenue partout (rapport max 7,4·10⁻⁷) ; bras faux : 2 160 couples la dépassent, **le contrôle discrimine** | `PB/zns_cbound.py`, `PB/zns_cbound_output.txt` |
| C-direct | F_χ(3) contre la somme directe flottante (N = 300 000) à 10⁻¹⁰ | −0,11091326700755… contre −0,110913267008 ; T = ∅ : −0,13304942972832… contre −0,133049429728 | `B/Cdirect_zns_7_11_19*`, `PB/cdirect_float_output.txt` |
| C-vac | ZnS, T = ∅, zéro de `data/zeros/zns.json` : \|Z\| < 10⁻¹², pas de Newton < 10⁻¹² | \|Z(s₀)\| = 1,45·10⁻¹⁹, pas de Newton 1,9·10⁻¹⁹ (corrigé après la V2 : 10⁻²² venait d'un pas h mal recopié) | `B/Cvac_zns*` |
| C-mut | les mutants de `pb_mutants.py` et le mutant ZnS (queue en u écrite avec les constantes de CsCl) refusés | 43 sur 43 refusés, dont le mutant ZnS (« claimed TAIL_U 4,2·10⁻²⁶⁹ < recomputed 2,7·10⁻⁶⁰ ») | `B/mutants/Z1_*`, `B/check_output.txt` (fin) |
| C-fourier | auto-contrôle de l'étage B | écart 0 | `B/Z1_zns_7_11_19.json` |

Non-régression : les 200 appels antérieurs de `B/check_output.txt` (certificats B0, B1, B2, mutants, certificats d'agy) ont été
rejoués avec le vérificateur étendu ; aucun verdict ne change.

## 3. Écarts et limites

- La configuration certifiée n'est pas la meilleure d'étage X ; l'addendum le dit (§1) avant calcul.
- Les sommes de Gauss sont bornées trivialement (√u/2 par terme dual) ; la borne est très pessimiste (rapport ≤ 7·10⁻⁷) mais
  suffit : TAIL_U ≈ 10⁻⁶⁰.
- Limite déjà dite du contrat du vérificateur (`RESULT_PB_B.md` §10) : il recalcule les bornes d'erreur, pas les valeurs. Un
  certificat de ZnS relabellisé « cscl » garderait des queues supérieures aux bornes de CsCl et serait accepté ; les valeurs se
  rejouent par `pb_stageB.py`, c'est la vérification croisée qui couvre ce point.
- C-direct reste un contrôle de cohérence en flottant, sans borne rigoureuse de troncature, comme à l'étage B.

## 4 bis. V2 agy (VR-24) : accept_with_notes

Rapport : `PB/V2_agy_Z/REPORT.md`. agy a redérivé la borne de la queue en u (somme de Gauss de θ₄ nulle pour tout a, période duale 2q,
K = 42), sa version complexe sur l'ellipse, la convention b(n) contre `data/zeros/zns.json` et la q-expansion de Φ_a ; il a refait
F(1,855) et F(1,880) avec son propre code (224 bits, t₀ = 1,25, Clenshaw–Curtis) : mêmes signes, boules qui se recouvrent. Huit
certificats faux ZnS : sept refusés ; le huitième est accepté avec un encadrement **vrai** (limites (M) déjà dites). Notes mineures,
toutes corrigées : F1 fichiers `.sha256` sans nom de fichier (corrigé pour les trois addenda ZnS) ; F2 pas de Newton de C-vac
sous-estimé d'un facteur 10³ (h = 10⁻¹⁴ et non 10⁻¹⁷ ; vraie valeur 1,9·10⁻¹⁹, le contrôle passe toujours) ; F3 limites (M)
connues ; F4 ligne d'usage de `pb_stageB.py` périmée.

## 4. Coût et reproduction

Z1 : 3 min 44 s de mur, 224 s utilisateur (`B/Z1_zns_time.txt`), sous le plafond de 24 h-cœur. Depuis `experiments/PINCE/PB/` :

    $PY -I pb_stageB.py zns 7,11,19 B/Z1_zns_7_11_19.json 1.855 1.88
    $PY -I pb_check.py B/Z1_zns_7_11_19.json
    $PY -I zns_cbound.py
    $PY -I pb_mutants.py B/Z1_zns_7_11_19.json Z1

`$PY` est un Python avec python-flint 0.9.

---

# Z2 — ZnS avec la torsion par 2, T = {2, 3, 17} (28 déc. 2026, soir)

Méthode et prédiction figées dans `ADDENDUM_PB_ZNS2_2026-12-28.md` (tag `prereg/PINCE-PB-ZNS2`, commit fd8728a) ; contrôle C-direct
remplacé, avant le calcul de Z2, par `ADDENDUM_PB_ZNS2b_2026-12-28.md` (tag `prereg/PINCE-PB-ZNS2b`, commit 6d51f32). Évaluateur
`PB/pb_stageB2.py`. Aucun palier posé. **V2 (agy) due** (VR-25).

## 5. Ce qui est certifié

| id | cristal | T | F_χ(σ_a) | F_χ(σ_b) | racine réelle certifiée | prédiction |
|---|---|---|---|---|---|---|
| Z2 | ZnS | {2, 3, 17} | F(1,93) = −0,0217920448274719… ± 4·10⁻²⁷ | F(1,96) = +0,0111946669204536… ± 3·10⁻²⁷ | dans (1,93 ; 1,96) | tenue |

Termes d'erreur à 1,93 : TAIL_D ≈ 2,2·10⁻⁹⁶, TAIL_U ≈ 5,2·10⁻⁶³, QERR ≈ 6,9·10⁻³⁸ (24 segments, U = 160/c″ ≈ 8,5·10⁶, L = 4).
`pb_check.py` (mode 2-adique) accepte : « real root of F in [1.92999999999999999999999999999999951, 1.96000000000000000000000000000000050] ».
Signe à grand σ : le premier terme est b(3)χ(3)3^{−s} = +4·3^{−s} > 0, cohérent avec F(1,96) > 0.

**Conséquence, aux deux mêmes conditions** (Hecke pour les premiers impairs, force brute ; Righetti Th. B) : **σ*(ZnS) ≥ 1,93**
(à 10⁻³³ près). La pince de ZnS passe de [1,855 ; 2,200] à **[1,93 ; 2,200]**, largeur 0,27. La réduction 2-adique elle-même
n'utilise que r₃(4m) = r₃(m), qui est exacte.

## 6. Contrôles

| contrôle | obtenu | fichier |
|---|---|---|
| identité 2-adique (flottant, avant gel) | écart ≤ 2·10⁻¹⁵ à s = 4 pour quatre T | `PB/zns2_identity_check_output.txt` |
| C-fourier | 2,8·10⁻⁷⁴ | `B/Z2_zns_2_3_17.json` |
| C-polar | C par les sommes de Gauss et par la densité se recouvrent à 10⁻²² près (C(1,93) = −0,0388993610642…) | idem, `controls` |
| **C-direct (forme figée)** | **échec** : écarts 2,7·10⁻⁹ (T = {2}) et 1,3·10⁻⁹ (T = {2, 3, 17}) contre le seuil 10⁻⁹ ; cause : la référence tronquée à N = 3·10⁵ | `B/Cdirect_zns2_*`, `ADDENDUM_PB_ZNS2b` §1 |
| C-direct′ (second addendum, avant Z2) | référence à N = 3·10⁶ : écarts 8,6·10⁻¹¹ et 4,1·10⁻¹¹, passe | `PB/zns2_cdirect_convergence_output.txt` |
| C-bound | borne tenue aux six points (rapport ≤ 4·10⁻⁷) ; **bras faux (4c″) : 0 échec, le contrôle ne discrimine pas** | `PB/zns2_cbound_output.txt` |
| C-mut | 45 sur 45 refusés, dont C doublé et TAIL_U écrit avec 4c″ | `B/mutants/Z2_*`, `B/check_output.txt` (fin) |

Non-régression : les 244 appels antérieurs (B0, B1, B2, Z1, leurs mutants, certificats d'agy) rejoués avec le vérificateur 2-adique ;
aucun verdict ne change.

## 7. Ce que le bras faux non discriminant veut dire

R(u) décroît bien plus vite que e^{−c″u} : au point c″u = 20, |R| ≈ 3·10⁻³⁰ contre e^{−20} ≈ 2·10⁻⁹. La période duale vraie est donc
plus petite que 4q, ou les premiers termes duaux s'annulent. La borne reste vraie (elle est seulement pessimiste) : la conclusion n'en
dépend pas. Mais le contrôle n'a pas montré qu'il pouvait échouer. C'est un point à faire relire en V2, pas une faille trouvée.

## 8. Coût et reproduction

Z2 : 39 s de mur (`B/Z2_zns_time.txt`). Depuis `experiments/PINCE/PB/` :

    $PY -I pb_stageB2.py 2,3,17 B/Z2_zns_2_3_17.json 1.93 1.96
    $PY -I pb_check.py B/Z2_zns_2_3_17.json
    $PY -I zns2_cbound.py
    python3 -I zns2_identity_check.py ; python3 -I zns2_cdirect_convergence.py 2,3,17
