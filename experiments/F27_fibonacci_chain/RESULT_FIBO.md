---
title: "Fibonacci 1 — la chaîne quasi-cristalline chante-t-elle ? Résultats"
subtitle: "SocrateAI Lab, 18 décembre 2026 (nuit) — producteur Claude ; non vérifié ; aucun palier promu"
lang: fr
geometry: margin=2.3cm
fontsize: 11pt
---

**Pré-enregistrement :** `PREREG_FIBO.md`, sha256 57cbfd3e…0569, figé avant le calcul.
**Code :** `fibz.c` (56bc607d…), `approx_hurwitz.py` (80409cf3…), `certify_approx.py` (25a6fbeb…).

# Objet

On note τ le nombre d'or. La chaîne de Fibonacci est formée de tuiles S = 1 et L = τ. Sa zêta des distances s'écrit
Z(s) = 2 Σ f(d) d^(−s). Les distances d parcourent les éléments positifs de ℤ[τ], et le poids f(d) est un
triangle (1 − |d′|/τ)₊ sur le conjugué d′ : c'est l'autocorrélation du schéma de coupe et projection. La queue est
rigoureuse, car l'écart de comptage reste au plus 3.

Témoin : avec α = 0, on retrouve 2ζ(s). Le code reproduit ζ(2) et ζ(1,3 + 7i) dans la barre d'erreur annoncée.

# Résultats

| Prédiction | Résultat | Verdict |
|---|---|---|
| P1 : zéro rebelle (Re s > 1) de la chaîne pour t ≤ 200 | aucun ; min \|Z/2\| ≈ 0,13 près de Re s = 1 | **réfutée dans la boîte** |
| P2 : σ_dom entre 2 et 4 | σ_dom = 2,3799 | **confirmée** |
| P3 : les approximants convergent vers la chaîne | voir ci-dessous | **confirmée sous une forme reformulée** |
| Contrôle 2ζ : aucun zéro | aucun | **contrôle réussi** |

**Recherche prolongée sur la droite Re s = 1,01, pour t ≤ 3000 (flottant, palier X) :**

| Objet | Période | min \|Z/2\| | Hauteur |
|---|---|---|---|
| Approximant F6 | 8 tuiles | 1,2·10⁻³ | 2892 |
| Approximant F8 | 21 tuiles | 0,053 | 2448 |
| Approximant F10 | 55 tuiles | 0,100 | 1078 |
| Chaîne de Fibonacci | aucune | 0,100 | 1913 |

**Zéro rebelle certifié (palier B, Arb 256 bits et Rouché) de l'approximant F6.** Il est exactement une combinaison
de fonctions zêta de Hurwitz, et il y a un unique zéro dans un disque de rayon 10⁻¹⁰ autour de
**1,0116433785146361466 + 2892,3989983764043229 i**. Le membre gauche vaut 3,1·10⁻¹⁴, le membre droit 6,1·10⁻¹¹.
Contrôle négatif : avec le centre décalé de 2·10⁻³, la certification échoue, comme prévu.

# Lecture

1. **Le cristal périodique chante, le quasi-cristal ne chante pas encore.** L'approximant de période 8 a un vrai zéro
   rebelle. C'est cohérent avec le théorème de Davenport–Heilbronn et Cassels pour les fonctions de Hurwitz à
   paramètre rationnel. Plus la période grandit, plus le module minimal remonte vers celui de la chaîne : 0,001, puis
   0,05, puis 0,10. La chaîne, qui n'a aucune période, reste loin de zéro jusqu'à t = 3000.
2. **Un mécanisme possible (palier C, à vérifier).** Le poids f(d) dépend du conjugué d′. En le développant en série
   de Fourier selon « l'angle » des idéaux de ℤ[τ], Z devient une combinaison infinie de fonctions L de Hecke à
   Grössencharakter. Par analogie avec Saias–Weingartner, on s'attend à des zéros rebelles. Mais les coefficients
   décroissent vite, ce qui pourrait les repousser à des hauteurs énormes. Rien n'est prouvé ici.
3. **Pour notre thèse.** Ce n'est pas la perte du miroir qui fait chanter : la chaîne a un miroir d'échelle, la
   substitution τ, et elle chante moins que ses approximants. Ce qui compte semble être la quantité d'arithmétique
   « non eulérienne » visible à basse hauteur. C'est une hypothèse, pas un résultat.

# Suite

- Écrire la décomposition en fonctions L de Hecke et vérifier qu'elle reproduit Z numériquement (palier B), puis
  chercher dans la littérature : zêta de paires des quasi-cristaux, Baake et Grimm, Lagarias.
- Prolonger la recherche de zéros de la chaîne au-delà de t = 3000 avec un évaluateur accéléré.
- Certifier le module minimal de F8 et F10 : y a-t-il un zéro tout près de Re s = 1,01, ou non ?
