# La relation de Hecke de r₃ : preuve, source, contrôles (28 déc. 2026)

Producteur : Claude. **V2 due** (VR-26). Aucun palier posé.

Jusqu'ici, tous les certificats de l'étage B (NaCl, CsCl, ZnS) supposaient, pour chaque premier impair p de leur torsion,

  (H)  r₃(p²n) = (p + 1 − (−n/p)) r₃(n) − p r₃(n/p²),  n ≥ 1,  r₃(x) = 0 si x ∉ ℤ,

vérifiée seulement par force brute. Ce texte en donne une preuve, une source publiée, et un contrôle exact avec ses bras faux.

## 1. Source publiée

M. D. Hirschhorn et J. A. Sellers, « On representations of a number as a sum of three squares », *Discrete Math.* 199 (1999)
85–101. D'après A. Berkovich (arXiv:0907.1725, §1, éq. (1.1)), cet article prouve (H) de façon élémentaire pour p = 3, et pour
tout premier impair p par la théorie des formes modulaires. Berkovich en donne une preuve élémentaire pour p = 5 (§2). **Je n'ai
pas lu l'article de Hirschhorn et Sellers lui-même** : l'attribution vient de Berkovich. La preuve du §2 ne dépend pas de cette
lecture.

## 2. Preuve (formes modulaires de poids 3/2, théorie de Shimura)

Notations de N. Koblitz, *Introduction to Elliptic Curves and Modular Forms* (2ᵉ éd., GTM 97), chap. IV. θ(z) = Σ_{n∈ℤ} qⁿ²,
q = e^{2πiz}, de sorte que θ³ = Σ_{n≥0} r₃(n) qⁿ.

1. θ³ ∈ M_{3/2}(Γ̃₀(4)) (θ ∈ M_{1/2}(Γ̃₀(4)) par définition du facteur d'automorphie j(γ, z) = θ(γz)/θ(z)).
2. dim M_{3/2}(Γ̃₀(4)) = 1 : Koblitz, chap. IV, §1, Prop. 4 (dim M_{k/2}(Γ̃₀(4)) = 1 + ⌊k/4⌋, k impair ; base θ^{k−4j} F^j).
3. Pour p ∤ 4, l'opérateur T_{p²} envoie M_{k/2}(Γ̃₀(4)) dans lui-même et agit sur les coefficients, avec λ = (k − 1)/2 et caractère
   trivial, par
     a(n) ↦ a(p²n) + ((−1)^λ n / p) p^{λ−1} a(n) + p^{k−2} a(n/p²)
   (Koblitz, chap. IV, §3, Prop. 13 ; Shimura, *Ann. of Math.* 97 (1973), Thm 1.7). Pour k = 3 : λ = 1, et le coefficient devient
     a(p²n) + (−n/p) a(n) + p a(n/p²).
4. Par 2 et 3, θ³ est propre pour T_{p²} : T_{p²} θ³ = c_p θ³. Le coefficient n = 0 donne c_p : (0/p) = 0, et a(0/p²) = a(0) = 1,
   d'où c_p · 1 = 1 + p · 1, c'est-à-dire c_p = p + 1.
5. En comparant les coefficients de qⁿ : r₃(p²n) + (−n/p) r₃(n) + p r₃(n/p²) = (p + 1) r₃(n), ce qui est (H). ∎

**Ce qui est admis** : les deux énoncés de manuel cités en 2 et 3 (dimension, formule de T_{p²}). Ils sont standard, mais je les
cite de mémoire pour les numéros de proposition. La vérification doit les relire dans le livre, en particulier le signe (−1)^λ et
l'exposant p^{λ−1}. Une erreur de signe là échangerait (−n/p) et (n/p). Le bras faux 1 du §4 distingue ces deux formes.

**Lean** : non formalisé. Mathlib n'a pas, à ma connaissance, les formes modulaires de poids demi-entier ni les opérateurs de
Shimura. C'est un énoncé à importer, comme le Th. B de Righetti.

## 3. Passage aux poids des cristaux (élémentaire)

Pour p impair, p² ≡ 1 (mod 8) et 4 = 2² :
- NaCl, b(n) = (−1)ⁿ r₃(n) : (−1)^{p²n} = (−1)ⁿ, donc b vérifie (H).
- CsCl, b(n) = [4|n] r₃(n/4) − [n ≡ 3 mod 8] r₃(n) : p²n ≡ n (mod 8), 4 | p²n ⟺ 4 | n, et (−(n/4)/p) = (−n/p).
- ZnS, b(n) = [8|n] r₃(n/4) − ½[n ≡ 3 mod 8] r₃(n) : même argument, avec 8 | p²n ⟺ 8 | n.

Chaque terme de b vérifie (H) avec le même symbole, et (H) est linéaire, donc b vérifie (H). Avec la torsion par 2 de ZnS,
b′ = χ₂ b vérifie encore (H) pour p impair, car v₂(p²n) = v₂(n) (VR-25, §2.1, l'a redérivé).

## 4. Contrôle exact et bras faux (`hecke_proof_check.py`, sortie `hecke_proof_check_output.txt`)

Le contrôle est en entiers exacts : r₃ par FFT, recoupé par convolution directe sur n ≤ 20 000. Il porte sur p ≤ 47 et p²n ≤ 2·10⁶,
pour r₃ et pour les trois poids.
- (H) tient partout.
- Bras faux 1, (n/p) au lieu de (−n/p) : il échoue partout où il diffère de (H), c'est-à-dire pour p ≡ 3 (mod 4). Pour p ≡ 1 (mod 4),
  (n/p) = (−n/p) et ce mutant est équivalent.
- Bras faux 2, +p au lieu de −p : il échoue partout où le terme b(n/p²) intervient dans le domaine testé.
- Bras faux 3, p − 1 au lieu de p + 1 : il échoue pour tous les p.
- p = 2 n'est pas couvert par (H). La formule naïve y échoue, et r₃(4n) = r₃(n) tient.

Première version du script : elle comptait comme bras faux des mutants équivalents sur le domaine testé (p ≡ 1 mod 4 pour le
bras 1, et p⁴ > M pour le bras 2). Elle a donc déclaré à tort que ces bras « tenaient ». Le critère est maintenant calculé sur les
données : un mutant n'est un bras faux que là où sa prédiction diffère de celle de (H).

## 5. Ce que cela change

Les bornes basses σ*(NaCl) ≥ 1,79, σ*(CsCl) ≥ 2,10 et σ*(ZnS) ≥ 1,93 ne dépendent plus d'une relation vérifiée seulement par
force brute. Elles dépendent de deux énoncés de manuel sur les formes de poids 3/2, et toujours du Th. B de Righetti. Ce
changement ne vaut qu'après la V2 (VR-26).
