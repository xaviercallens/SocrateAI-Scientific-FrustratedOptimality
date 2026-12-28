# PB — évaluateur rigoureux des séries tordues réelles (conception, 28 déc. 2026)

Producteur : Claude. Rien ici n'est certifié : c'est la conception de l'étage B et son chiffrage (porte de coût de G-PB2).

## 1. Pourquoi les évaluateurs du dépôt ne suffisent pas

`F33`/`F42` bornent la queue en valeur absolue. À σ ≈ 1,8 elle décroît comme N^{1,5−σ} = N^{−0,3} : sans issue.
`F22c` certifie des zéros de Z vers 1,75 par la méthode thêta–Mellin, mais elle exige un poids **périodique**. Un poids tordu
χ(n) = Π_{p∈T} (−1)^{v_p(n)} ne l'est pas.

## 2. Réduction de Hecke : une torsion réelle n'est qu'une combinaison finie de sommes périodiques

Pour p premier impair et tout n ≥ 1 :

  r₃(p²n) = (p + 1 − (−n/p)) r₃(n) − p r₃(n/p²)   (r₃(n/p²) = 0 si p² ∤ n),  et  r₃(4n) = r₃(n).

Ces identités sont vérifiées par force brute pour n ≤ 4000 et p = 2, 3, 5, 7 (`hecke_check.py`, 0 échec). Il faut encore citer la
source écrite (relation de l'opérateur T(p²) sur θ³ en poids 3/2) avant tout usage en étage B. Pour p impair, p² ≡ 1 mod 8 et
(−n/p) = (−(n/4)/p), donc la même relation vaut pour les coefficients b(n) de NaCl, CsCl et ZnS (qui sont construits à partir de r₃ sur des classes mod 8).

Soient x = p^{−2s}, E_j = Σ_{v_p(n)=j} b(n) n^{−s}, et χ_p la torsion χ(p) = −1 (+1 ailleurs). La relation donne des récurrences
de polynôme caractéristique (1 − xt)(1 − pxt) sur les familles paire et impaire. On les somme :

  **F_{χ_p}(s) = Z(s) − 2 E₁(s) / ((1 − p^{−2s})(1 − p^{1−2s}))**,

  E₁ = Z_{[p|·]} − x((p + 1 − p x) Z − Z_{ψ_p}),  avec Z_{[p|·]} = Σ_{p|n} b(n) n^{−s}, Z_{ψ_p} = Σ (−n/p) b(n) n^{−s}.

Le contrôle flottant est `hecke_formula_check.py` : NaCl et CsCl, p = 3, 7, 11, σ = 3 et 4, écart max 5,8·10⁻¹³. Les opérateurs
attachés à des premiers distincts commutent. Pour un ensemble T de premiers impairs tordus, F_χ est donc une combinaison à
coefficients rationnels en p^{−s} d'au plus 3^{|T|} séries Σ w(n) b(n) n^{−s}, dont le poids w est **périodique de période q_T = Π_{p∈T} p**
(produits de [p|n] et de (−n/p)). Le premier 2 demande un traitement à part, mais r₃(4n) = r₃(n) le rend du même type.

## 3. Évaluation thêta–Mellin d'une somme à poids périodique

On écrit w(n) = Σ_{a mod q} ŵ(a) e(an/q). Alors Σ_x w(|x|²) e^{−πτ|x|²} = Σ_a ŵ(a) θ(a/q + iτ)³, où θ est la thêta à une
variable. Pour les petits τ, on applique la formule de Poisson coordonnée par coordonnée :
θ(a/q + iτ) = (q√τ)^{−1} Σ_k G(a, k; q) e^{−πk²/(q²τ)}, où G est une somme de Gauss quadratique à terme linéaire.
On coupe en τ₀ ≈ 1/q comme dans `F22c`. Le côté direct et le côté dual convergent alors exponentiellement. Les termes polaires
(s = 3/2, s = 0) se calculent explicitement. **Erratum (V2 agy, N1)** : ils ne valent pas ŵ(0) fois ceux de `F22c`. Le terme en s = 0
est −W(0) τ₀^s / s, et W(0) ≠ ŵ(0) dès CsCl {11}. Le terme en s = 3/2 a pour coefficient W̃(0) = Q^{−3} Σ_{x mod Q} W(|x|²) ; il est nul
pour des premiers impairs (les termes k = 0 se compensent) mais pas si 2 est tordu (≈ −0,0373 pour ZnS {2, 3, 17}). L'évaluateur de
l'étage B (`pb_stageB.py`) utilise −W(0) t₀^s / s et intègre le côté dual sans inversion, sans terme en s = 3/2 ; ZnS est reporté.

Coût d'un point σ : de l'ordre de q·√q·Q évaluations, avec Q ≈ 200 nœuds de quadrature validée (Arb).

**Certificat d'un zéro réel.** χ est réel et σ réel, donc F_χ(σ) est réel. Le signe certifié de F_χ en deux points
σ_a < σ_b > 3/2 donne un zéro réel s₀ ∈ (σ_a, σ_b) par les valeurs intermédiaires. Il n'y a pas besoin du principe de l'argument.
Le pont de Bohr (`literature.md`, énoncé P4) donne ensuite σ*(Z) ≥ σ_a.

## 4. Chiffrage (porte de coût de G-PB2 : 72 h-cœur)

Les meilleures configurations de l'étage X (`x_few_*`) sont :

| cristal | premiers tordus (−1) | σ_R (étage X) | q_T | coût estimé par point σ | au-dessus du zéro certifié de l'article 1 ? |
|---|---|---|---|---|---|
| CsCl | 11 | 1,883 | 11 | négligeable | oui (1,8549) |
| CsCl | 7, 11, 19 | 2,115 | 1 463 | ~10⁷ évaluations, minutes | oui |
| ZnS | 2, 3, 17 | 1,940 | 51 (+ 2-adique) | négligeable | oui (1,7617) |
| NaCl | 3, 5, 11, 17, 29 | 1,803 | 81 345 | ~5·10⁹ évaluations, quelques heures-cœur | oui (1,7521) |

La configuration de NaCl est exactement celle de l'estimation du PREREG (0.3) : ce point n'est donc **pas à l'aveugle**.
Avec 3 premiers tordus au plus, NaCl plafonne à 1,689 et 4 premiers donnent 1,7505, sous le zéro connu.

Tout reste sous la porte des 72 h-cœur, à deux conditions : chaque point σ certifie un signe, et il faut deux points par configuration.
L'étage B est donc **autorisé par la règle de la porte**. Il reste à l'écrire : en Rust avec Arb, ou en python-flint pour un premier jet,
ce qui n'est pas mesuré.

## 5. Bras faux et contrôles propres à l'évaluateur

- Non-vacuité : avec T = ∅, l'évaluateur doit redonner Z et le zéro 1,75209738616538 + 9,41645709877172 i de `F22c` (via la chaîne de `F22c`).
- Cohérence : pour T = {p}, comparer à la somme directe à σ = 3 et 4 (écart < queue rigoureuse).
- Mutant : une queue divisée par deux (`TAIL/2`) doit faire échouer au moins un certificat de signe près de la racine.
- Négatif : A₂ (produit eulérien) : aucune torsion réelle ne change de signe pour σ > 1 (étage X : `x_a2.py`).
- Bras faux mathématique : si la relation de Hecke était fausse pour un n hors de la plage testée, la comparaison directe à σ = 3 la détecterait.

## 6. V2 (agy, 28 déc.) : accept_with_notes

`V2_agy/REPORT.md`. Coefficients, racines d'étage X (quatre lissages, N = 5·10⁴ et 10⁵) et contrôle A₂ refaits sans écart. La relation
de Hecke r₃(p²n) est redérivée pour tout n (θ³ engendre M_{3/2}(Γ₀(4)), de dimension 1 ; T(p²) de Shimura) et transportée à b(n) pour p
impair. Notes : N1 (termes polaires, corrigé ci-dessus), N2 (mutant M1 de `BohrBridge.lean`, corrigé), N3 (couverture de
`hecke_formula_check.py`, arrondi 2,114 → 2,115, durée par cristal).
