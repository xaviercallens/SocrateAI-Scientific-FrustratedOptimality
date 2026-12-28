# Addendum daté au PREREG `prereg/PINCE` — étage B de PB (28 déc. 2026, avant tout calcul d'étage B)

Producteur : Claude. Le PREREG n'est pas modifié. Ce texte est figé et taggé (`prereg/PINCE-PB-B`) avant le premier calcul
d'étage B. Base : l'étage X de `RESULT_PB.md` (commit d144d58) et la conception de `PB/EVALUATOR.md`.

## 1. Écart de méthode par rapport au PREREG

Le PREREG prévoyait de certifier un zéro de F_θ par le principe de l'argument (chaîne de `F45`). Pour une configuration réelle
(χ(p) = ±1), F_χ est réelle sur l'axe réel. Un signe certifié en deux points réels σ_a < σ_b, tous deux > 3/2, donne donc un zéro réel
dans (σ_a, σ_b) par les valeurs intermédiaires. C'est un certificat plus simple, qui n'utilise pas de contour. Le pont de Bohr
(Righetti, Th. B, `PB/literature.md`) donne alors σ*(Z) ≥ σ_a. Les configurations complexes (PB2) ne sont pas traitées ici.

## 2. Évaluateur (figé)

F_χ(σ) = Σ_n b(n) W_σ(n) n^{−σ}, avec W_σ(n) = Π_{p∈T} ℓ_p(n mod p) et
ℓ_p(r) = α_p + β_p [r = 0] + γ_p (−r/p),
où x = p^{−2σ}, D = (1 − x)(1 − p x), α_p = 1 + 2x(p + 1 − p x)/D, β_p = −2/D, γ_p = −2x/D.
Ces coefficients s'obtiennent en itérant la formule à un premier de `EVALUATOR.md` §2 ; la multiplication des poids est
ponctuelle et la période vaut q = Π p. Ŵ est obtenu par le théorème des restes chinois.
Θ_W(t) = Σ_{a mod q} Ŵ(a) Φ_a(t), avec :
- NaCl : Φ_a = θ₃(1 + 2a/q + it)³ ;
- CsCl : Φ_a = θ₃(τ)³ − θ₂(τ)³, τ = 8a/q + 4it.

π^{−σ} Γ(σ) F_χ(σ) = Σ_{n≥1} W(n) b(n) (πn)^{−σ} Γ(σ, πn) + ∫_1^U u^{−σ−1} Θ_W(1/u) du − W(0)/σ + queues.
La queue directe (n > N) et la queue en u > U sont bornées par Poisson (`pb_stageB.py`, en-tête). Le calcul est fait en Arb
(python-flint 0.9, 256 bits), avec intégration validée (`acb.integral`).

## 3. Configurations et prédictions figées

| id | cristal | T (premiers à −1) | σ_R d'étage X | prédiction figée |
|---|---|---|---|---|
| B0 | CsCl | {11} | 1,8828 | essai de bout en bout de la chaîne : zéro réel certifié dans [1,873 ; 1,893] |
| B1 | NaCl | {3, 5, 11, 17, 29} | 1,8027 | **= PB1** : zéro réel certifié dans [1,79 ; 1,815], d'où σ*(NaCl) ≥ 1,79. **Pas à l'aveugle** (configuration du PREREG 0.3). |
| B2 | CsCl | {7, 11, 19} | 2,1145 | zéro réel certifié dans [2,10 ; 2,13], d'où σ*(CsCl) ≥ 2,10 |

ZnS est reporté, car son meilleur T contient 2, qui demande un traitement 2-adique à part.
Le pari est que B0 et B2 tiennent, et que B1 tient à 70 %. Le risque est que la dérive N contre N/2 de l'étage X cache un biais
de lissage de l'ordre de 0,01.

## 4. Contrôles (exécutés avant tout verdict ; un échec arrête le lot sans verdict)

- **C-direct** : pour chaque T, F_χ(3) calculé par l'évaluateur et par la somme directe tronquée (N = 200 000) doivent s'accorder
  à la borne de troncature près.
- **C-vac (non-vacuité, celui du PREREG)** : NaCl, T = ∅, s = 1,75209738616538 + 9,41645709877172 i. Un pas de Newton depuis
  ce point doit bouger de moins de 10⁻¹².
- **C-neg (A₂)** : non refait à l'étage B. Le résultat d'étage X (0/1024) est gardé, et la limite est dite.
- **C-mut (mutant du PREREG)** : un certificat dont la queue est divisée par deux doit être refusé par le vérificateur
  (`pb_check.py`), qui recalcule les bornes à partir des paramètres.
- **C-mut2** : un évaluateur sans le facteur 2 de β_p et γ_p doit échouer à C-direct.

## 5. Coût

Le plafond est de 72 h-cœur pour tout le lot. Le premier point σ de B1 est mesuré. S'il dépasse 24 h-cœur, on s'arrête et on chiffre.
