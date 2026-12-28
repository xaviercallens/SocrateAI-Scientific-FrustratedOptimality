# Addendum daté au PREREG `prereg/PINCE` — étage B de PB pour ZnS avec la torsion par 2 (28 déc. 2026, avant tout calcul Arb de cette configuration)

Producteur : Claude. Le PREREG et les addenda `prereg/PINCE-PB-B` et `prereg/PINCE-PB-ZNS` ne sont pas modifiés. Ce texte est
figé et taggé (`prereg/PINCE-PB-ZNS2`) avant le premier calcul Arb de la configuration ci-dessous. Seul calcul fait avant : le
contrôle flottant de l'identité de §2 à s = 3 et s = 4, loin de toute racine (`PB/zns2_identity_check_output.txt`).

## 1. Objet

L'étage X donne pour ZnS σ_R ≈ 1,9422 avec T = {2, 3, 17} (dérive N contre N/2 de 0,0027 ; 1,9396 à N = 100 000). Le lot
`prereg/PINCE-PB-ZNS` a certifié σ*(ZnS) ≥ 1,855 avec des premiers impairs seulement. Ce lot traite le premier 2.

## 2. Réduction 2-adique (figée)

Notations : b(n) = [8 | n] r₃(n/4) − ½ [n ≡ 3 mod 8] r₃(n) (coordonnées doublées) ; T_odd = {3, 17}, q = 51 ; W = poids de Hecke
des premiers impairs (`ADDENDUM_PB_B` §2), périodique mod q ; χ₂(n) = (−1)^{v₂(n)}.

(a) b′ = χ₂ b vérifie la relation de Hecke des premiers impairs (p² ≡ 1 mod 8 et χ₂(p²n) = χ₂(n)) ; donc F_χ = Σ b′(n) W(n) n^{−s}.
(b) Sur n ≡ 3 mod 8, χ₂ = 1. Sur n = 4m, m pair, on écrit m = 4^j r avec r impair (j ≥ 1) ou r ≡ 2 mod 4 (j ≥ 0), et r₃(4^j r) = r₃(r).
Avec L = ord_q(4) (= 4 pour q = 51) et D = 1 − 4^{−Ls} :

  F_χ(s) = Σ_{x ∈ Z³} Ṽ(|x|²) (4|x|²)^{−s} − ½ Σ_{y ∈ (2Z+1)³} W(|y|²) |y|^{−2s},
  Ṽ(r) = [r impair] Σ_{i<L} 4^{−(i+1)s} W(4^{i+2} r)/D − [r ≡ 2 mod 4] Σ_{i<L} 4^{−is} W(4^{i+1} r)/D, Ṽ = 0 si 4 | r (dont r = 0).

Ṽ est périodique mod 4q. Contrôle flottant (fait, s = 3 et 4) : écart ≤ 2·10⁻¹⁵ à s = 4 pour T = {2}, {2, 3}, {2, 3, 17}, {2, 7, 11, 19}.

## 3. Thêta, terme polaire, queues (figés)

Θ(t) = Σ_{c mod 4q} V̂(c) θ₃(c/(2q) + 4it)³ − ½ Σ_{a mod q} Ŵ(a) θ₂(8a/q + 4it)³, V̂ et Ŵ par transformée de Fourier discrète.
Θ(∞) = Ṽ(0) = 0 : pas de terme en s = 0. Quand t → 0, Θ(1/u) = C u^{3/2} + R(u), avec

  C = Σ_c V̂(c) G₀(c)³/(8q)³ − ½ Σ_a Ŵ(a) G(a; q)³/(2q)³,  G₀(c) = Σ_{r mod 4q} e(c r²/(4q)),  G(a; q) = Σ_{r mod q} e(a r²/q).

π^{−s} Γ(s) F_χ(s) = Σ_{n ≤ N} b̃(n) (πn)^{−s} Γ(s, πn t₀) + ∫_{1/t₀}^U u^{−s−1} R(u) du + C t₀^{s−3/2}/(s − 3/2) + queues,
b̃(4r) = r₃(r) Ṽ(r), b̃(n) = −½ r₃(n) W(n) pour n ≡ 3 mod 8.

Bornes. Poisson : θ₃(c/(2q) + 4i/u) a la période duale P = 4q, d'où c″ = π/(64 q²) ; chaque terme dual est majoré par √u/2
(somme de Gauss bornée trivialement) ; θ₂ décroît plus vite (π/(4q²)). Avec E = Σ_{m≥1} e^{−c″u m²} :
|R(u)| ≤ SA · u^{3/2} E (3/4)(1 + 2E)², SA = Σ_c |V̂(c)| + ½ Σ_a |Ŵ(a)|.
TAIL_U ≤ SA · K/c″ · e^{−c″U}, K = 38 (E ≤ 2e^{−c″u} si c″u ≥ 1, u^{1/2−σ} ≤ 1) ; U = 160/c″ par défaut.
QERR : Gauss–Legendre et borne de Trefethen inchangées (ρ = 4, exposant 2(GLn − 1)), avec |z| pour u et E(Re z) sur l'ellipse.
TAIL_D inchangé, avec Wmax = max(max |Ṽ|, ½ max |W|).

Le vérificateur `pb_check.py` reçoit ce mode (T contient 2) ; il recalcule SA, Wmax, TAIL_D, TAIL_U, QERR et C.

## 4. Configuration et prédiction figées

| id | cristal | T | σ_R d'étage X | prédiction figée |
|---|---|---|---|---|
| Z2 | ZnS | {2, 3, 17} | 1,9422 (1,9396 à N/2) | zéro réel certifié dans [1,93 ; 1,96], d'où σ*(ZnS) ≥ 1,93 (sous Hecke et Righetti Th. B) |

Contrôle de cohérence gratuit : 1,93 < 2,200 (demi-plan sans zéro de ZnS). Pas d'autre encadrement essayé dans ce lot si celui-ci
échoue : un échec est rapporté tel quel. La valeur 1,9422 est connue au gel ; la prédiction ne porte que sur la certification.
Pari : 75 % (risque : la dérive de l'étage X, dix fois plus grande que pour Z1).

## 5. Contrôles (avant tout verdict ; un échec arrête le lot sans verdict)

- **C-polar** : C par les sommes de Gauss (§3) et C par la moyenne, (1/8)[moy_{x mod 4q} Ṽ(|x|²) − ½ moy_{y mod q} W(|y|²)], doivent
  se recouvrir en Arb, à σ = 1,93 et 1,96.
- **C-bound** : aux six valeurs c″u ∈ {1, 2, 5, 10, 20, 40}, |R(u)| calculé en Arb (s = 1,93) sous la borne de §3 ; bras faux : la
  borne écrite avec 4c″ doit échouer au moins une fois, sinon on dit que le contrôle ne discrimine pas.
- **C-direct** : F_χ(3) contre la somme directe flottante (N = 300 000) à 10⁻⁹ près, pour T = {2} et T = {2, 3, 17}.
- **C-mut** : les mutants de `pb_mutants.py` sur Z2, plus deux mutants propres : C remplacé par 0 dans la valeur stockée n'est pas
  détectable par le vérificateur (contrat : il ne recalcule pas les valeurs), donc on stocke C et le vérificateur le recalcule :
  un C faux d'un facteur 2 doit être refusé ; TAIL_U écrit avec 4c″ doit être refusé.
- **C-fourier** : V̂ et Ŵ reproduisent Ṽ et W.

## 6. Coût

Plafond 24 h-cœur. Attendu : quelques minutes (q = 51, 4q + q = 255 thêtas par nœud).
