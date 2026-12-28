# Addendum daté au PREREG `prereg/PINCE` — étage B de PB pour ZnS (28 déc. 2026, avant tout calcul de ZnS en étage B)

Producteur : Claude. Le PREREG et l'addendum `prereg/PINCE-PB-B` ne sont pas modifiés. Ce texte est figé et taggé
(`prereg/PINCE-PB-ZNS`) avant le premier calcul ZnS de l'étage B. Base : l'étage X (`RESULT_PB.md`, `PB/x_few_zns_output.txt`)
et l'évaluateur de l'étage B tel qu'il est sorti des six V2 d'agy (`RESULT_PB_B.md`, commit a341014).

## 1. Ce qui change, et pourquoi pas le premier 2

L'étage X donne pour ZnS σ_R ≈ 1,9422 avec T = {2, 3, 17}. Le premier 2 demande une réduction 2-adique propre et un terme polaire
en s = 3/2 (W̃(0) ≠ 0, `EVALUATOR.md` §3) : ce n'est pas fait ici. On certifie la meilleure configuration à **premiers impairs**
seulement de l'étage X : T = {7, 11, 19} (σ_R ≈ 1,8673, dérive N contre N/2 de 0,0002), q = 1 463, comme B2 pour CsCl.
La torsion par 2 reste un lot à part.

## 2. Évaluateur pour ZnS (figé)

Coefficients (coordonnées doublées, n = |x|²) : b(n) = [8 | n] r₃(n/4) − ½ [n ≡ 3 mod 8] r₃(n), comme `PB/x_scan.py` et
`data/zeros/zns.json`. Pour p impair, p² ≡ 1 mod 8 et (−n/p) = (−(n/4)/p) : la relation de Hecke de `EVALUATOR.md` §2 vaut pour b,
et le poids W_σ(n) = Π_{p∈T} ℓ_p(n mod p) est celui de l'étage B, sans changement.

Thêta : Φ_a(t) = ½ [θ₃(τ)³ + θ₄(τ)³ − θ₂(τ)³], τ = 8a/q + 4it (convention de `data/zeros/zns.json`).

Queue en u (u = 1/t > U). Poisson coordonnée par coordonnée. Pour θ₃ et θ₂ à partie réelle 8a/q, la période est q et les termes
k = 0 sont égaux et se compensent dans θ₃³ − θ₂³, comme pour CsCl : |θ₃³ − θ₂³| ≤ (3/2) u^{3/2} E (1 + 2E)², E(u) = Σ_{k≥1} e^{−cu k²},
c = π/(4q²). Pour θ₄(τ) = θ₃(τ + 1), la période est 2q et le terme k = 0 est la somme de Gauss Σ_{r mod 2q} e^{2πi (8a+q) r²/(2q)}, nulle
car 8a + q est impair et 2q/pgcd ≡ 2 mod 4 ; d'où |θ₄| ≤ √u E′, E′(u) = Σ_{k≥1} e^{−c′u k²}, **c′ = π/(16q²) = c/4**. Comme E ≤ E′ :
|Φ_a(1/u)| ≤ u^{3/2} E′ [(3/4)(1 + 2E′)² + ½ E′²]. Avec E′ ≤ 2 e^{−c′u} quand c′u ≥ 1 et u^{1/2−σ} ≤ 1 :
**TAIL_U ≤ Σ_a |Ŵ(a)| · K / c′ · e^{−c′U}, K = 42** (½·(3/2)·2·25 + ½·2·4 ≤ 42). Par défaut U = 160/c′.
Quadrature : même règle de Gauss–Legendre et même borne de Trefethen (ρ = 4, exposant 2(GLn − 1)), avec, sur l'ellipse,
|z| à la place de u et E′(Re z) ≤ min(√(π/(c′ Re z))/2, e^{−c′ Re z}/(1 − e^{−3c′ Re z})).
Queue directe : |b(n)| ≤ 54 n^{3/2} tient pour ZnS (|b(n)| ≤ r₃ d'un seul entier), même TAIL_D.

Le vérificateur `pb_check.py` reçoit la branche ZnS (K = 42, c′) ; il est écrit séparément de l'évaluateur comme avant.

## 3. Configuration et prédiction figées

| id | cristal | T | σ_R d'étage X | prédiction figée |
|---|---|---|---|---|
| Z1 | ZnS | {7, 11, 19} | 1,8673 | zéro réel certifié dans [1,855 ; 1,880], d'où σ*(ZnS) ≥ 1,855 (sous Hecke et Righetti Th. B) |

Contrôle de cohérence gratuit : 1,855 doit rester sous le demi-plan sans zéro de ZnS, 2,200, et au-dessus du zéro certifié 1,7617
(sinon la torsion n'apporte rien). L'étage X sur ZnS était à l'aveugle (ZnS non estimé avant le gel du PREREG) ; la valeur 1,8673
est connue avant ce gel : la prédiction n'est **pas** aveugle sur le nombre, seulement sur la certification.
Pari : Z1 tient à 85 %. Risque : la queue en u, qui décroît 4 fois moins vite que pour CsCl, demande un U plus grand.

## 4. Contrôles (avant tout verdict ; un échec arrête le lot sans verdict)

- **C-bound** : pour T = {7, 11, 19} (q = 1 463), aux six valeurs c′u ∈ {1, 2, 5, 10, 20, 40}, |Φ_a(1/u)| calculé en Arb doit être
  sous la borne de §2 pour tous les a mod q. Bras faux : la même borne écrite avec c à la place de c′ doit échouer pour au moins un
  couple (a, u) ; si elle n'échoue jamais, le contrôle ne discrimine pas, et le rapport le dira sans changer de borne.
  Justification de la borne (à relire en V2) : k = 0 de θ₄ nul, car G(m; 2q) = d G(m/d; 2q/d) avec 2q/d ≡ 2 mod 4, d = pgcd(m, q),
  m = 8a + q ; chaque terme dual k ≠ 0 est majoré par √u/2 (somme de Gauss bornée trivialement).
- **C-direct** : F_χ(3) par l'évaluateur contre la somme directe flottante (N = 300 000), à 10⁻¹⁰ près (contrôle de cohérence, pas
  de borne rigoureuse de troncature, comme à l'étage B).
- **C-vac** : ZnS, T = ∅, s = 1,7617316131617681290 + 12,304439467375193626 i (`data/zeros/zns.json`) : |Z(s)| < 10⁻¹² et un pas de
  Newton < 10⁻¹².
- **C-mut** : les mutants de `pb_mutants.py` sur le certificat Z1 doivent tous être refusés ; plus un mutant propre à ZnS : le
  même certificat relu avec K et c′ de CsCl (K = 75, c) doit être refusé si sa queue TAIL_U stockée est celle de CsCl.
- **C-fourier** : l'auto-contrôle de l'étage B.

## 5. Coût

Plafond 24 h-cœur pour ce lot. B2 (CsCl, même q) a pris 2 minutes ; on attend moins de 30 minutes.
