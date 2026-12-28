# La relation de Hecke de r₃ : preuve, source, contrôles (28 déc. 2026)

Producteur : Claude. V2 agy (VR-26, commit b0de565) : **accept_with_notes**, notes traitées au §6. Aucun palier posé.

Jusqu'ici, tous les certificats de l'étage B (NaCl, CsCl, ZnS) supposaient, pour chaque premier impair p de leur torsion,

  (H)  r₃(p²n) = (p + 1 − (−n/p)) r₃(n) − p r₃(n/p²),  n ≥ 1,  r₃(x) = 0 si x ∉ ℤ,

vérifiée seulement par force brute. Ce texte en donne une preuve, une source publiée, et un contrôle exact avec ses bras faux.

## 1. Source publiée

M. D. Hirschhorn et J. A. Sellers, « On representations of a number as a sum of three squares », *Discrete Math.* 199 (1999)
85–101, éq. (4) p. 3 : preuve élémentaire pour p = 3, et preuve pour tout premier impair p par les formes de poids 3/2 (§7),
avec les mêmes références à Koblitz que le §2 ci-dessous. Les auteurs attribuent l'énoncé complet et la preuve du §7 à leur
rapporteur anonyme. Je n'avais pas lu l'article ; agy l'a lu (VR-26) et confirme. La relation est plus ancienne : forme
multiplicative chez G. Pall, *J. London Math. Soc.* 5 (1930) 102–105 (selon Cooper et Hirschhorn, *Ramanujan J.* 13 (2007), p. 20),
et preuve sans formes modulaires par les nombres de classes de Hurwitz, r₃(n) = 12(H(4n) − 2H(n)) (Gauss, Hurwitz ; Bateman,
*Trans. AMS* 71 (1951) ; Grosswald, 1985, chap. 4). Berkovich (arXiv:0907.1725) en donne une preuve élémentaire pour p = 5.

## 2. Preuve (formes modulaires de poids 3/2, théorie de Shimura)

Notations de N. Koblitz, *Introduction to Elliptic Curves and Modular Forms* (2ᵉ éd., GTM 97), chap. IV. θ(z) = Σ_{n∈ℤ} qⁿ²,
q = e^{2πiz}, de sorte que θ³ = Σ_{n≥0} r₃(n) qⁿ.

1. θ³ ∈ M_{3/2}(Γ̃₀(4)) (θ ∈ M_{1/2}(Γ̃₀(4)) par définition du facteur d'automorphie j(γ, z) = θ(γz)/θ(z)).
2. dim M_{3/2}(Γ̃₀(4)) = 1 : Koblitz, chap. IV, §1, Prop. 4 (dim M_{k/2}(Γ̃₀(4)) = 1 + ⌊k/4⌋, k impair positif ; base θ^{k−4j} F^j).
3. Pour p ∤ 4, l'opérateur T_{p²} envoie M_{k/2}(Γ̃₀(4)) dans lui-même et agit sur les coefficients, avec λ = (k − 1)/2 et caractère
   trivial, par
     a(n) ↦ a(p²n) + ((−1)^λ n / p) p^{λ−1} a(n) + p^{k−2} a(n/p²)
   (Koblitz, chap. IV, §3, Prop. 13 ; Shimura, *Ann. of Math.* 97 (1973), Thm 1.7). Pour k = 3 : λ = 1, et le coefficient devient
     a(p²n) + (−n/p) a(n) + p a(n/p²).
4. Par 2 et 3, θ³ est propre pour T_{p²} : T_{p²} θ³ = c_p θ³. Le coefficient n = 0 donne c_p : (0/p) = 0, et a(0/p²) = a(0) = 1,
   d'où c_p · 1 = 1 + p · 1, c'est-à-dire c_p = p + 1.
5. En comparant les coefficients de qⁿ : r₃(p²n) + (−n/p) r₃(n) + p r₃(n/p²) = (p + 1) r₃(n), ce qui est (H). ∎

**Ce qui est admis** : les deux énoncés de manuel cités en 2 et 3 (dimension, formule de T_{p²}). Je les citais de mémoire ; agy
(VR-26) a confirmé les numéros (Koblitz p. 184 et p. 207 ; Shimura p. 450) sur trois transcriptions indépendantes, sans voir les
pages de l'éditeur. Il confirme que (−1)^λ est dans le symbole et que p^{λ−1} = 1 pour k = 3, et redémontre la dimension 1 par
les ordres d'annulation de θ aux pointes. L'argument du terme constant est valide : la formule de Koblitz vaut pour n = 0.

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

r₃ est calculé par une FFT flottante arrondie à l'entier, recoupée par une convolution entière directe sur n ≤ 20 000 ; agy a
refait r₃ en entiers sans flottant (FLINT) jusqu'à 2,5·10⁶ : identique. Il porte sur p ≤ 47 et p²n ≤ 2·10⁶,
pour r₃, les trois poids et le poids de ZnS tordu par 2 (ajouté après VR-26).
- (H) tient partout.
- Bras faux 1, (n/p) au lieu de (−n/p) : il échoue partout où il diffère de (H), c'est-à-dire pour p ≡ 3 (mod 4). Pour p ≡ 1 (mod 4),
  (n/p) = (−n/p) et ce mutant est équivalent.
- Bras faux 2, +p au lieu de −p : il échoue partout où le terme b(n/p²) intervient dans le domaine testé.
- Bras faux 3, p − 1 au lieu de p + 1 : il échoue pour tous les p.
- Bras faux 4 (ajouté après VR-26), −(n/p) au lieu de (−n/p), le signe hors du symbole : il couvre les p ≡ 1 (mod 4), où le
  bras 1 est aveugle, et y échoue partout. Les bras 1 et 4 ensemble testent le symbole pour tous les p ≤ 47.
- p = 2 n'est pas couvert par (H). La formule naïve y échoue, et r₃(4n) = r₃(n) tient.

Première version du script : elle comptait comme bras faux des mutants équivalents sur le domaine testé (p ≡ 1 mod 4 pour le
bras 1 ; pour le bras 2, p⁴ > M pour r₃, 3p⁴ > M pour CsCl et ZnS, dont le premier coefficient non nul est b(3)). Elle a donc déclaré à tort que ces bras « tenaient ». Le critère est maintenant calculé sur les
données : un mutant n'est un bras faux que là où sa prédiction diffère de celle de (H).

## 5. Ce que cela change

Les bornes basses σ*(NaCl) ≥ 1,79, σ*(CsCl) ≥ 2,10 et σ*(ZnS) ≥ 1,93 ne dépendent plus d'une relation vérifiée seulement par
force brute. Elles dépendent d'une relation publiée (Hirschhorn–Sellers 1999, Pall 1930), dont la preuve ici repose sur deux
énoncés de manuel, et toujours du Th. B de Righetti.

## 6. V2 agy (VR-26) : accept_with_notes

Rapport : `PB/V2_agy_H/REPORT.md`. agy a lu Hirschhorn–Sellers 1999, Berkovich, Cooper–Hirschhorn 2004 et 2007. Il a vérifié (H)
en entiers sans flottant pour 248 premiers impairs p ≤ 1579 et p²n ≤ 2,5·10⁶, sur cinq poids, sans échec. Il donne une seconde
preuve, sans formes modulaires, par les nombres de classes de Hurwitz. Ses cinq bras faux échouent tous. Notes, toutes traitées :
- F1 : le script ne rendait pas un code de sortie non nul en cas d'échec, et plantait pour M < 20 000. Corrigé.
- F2 : le bras faux 1 est aveugle pour p ≡ 1 (mod 4), et le seuil du bras 2 était mal dit. Bras 4 ajouté, seuil corrigé (§4).
- F3 : « entiers exacts » était trop fort pour une FFT flottante arrondie, et le poids 2-tordu de ZnS manquait. Texte corrigé, poids
  ajouté, parité de r₃ sur n ≡ 3 (mod 8) vérifiée.
- F4 : attribution (rapporteur anonyme, Pall 1930, nombres de classes) et condition k > 0. Corrigés au §1 et au §2.
