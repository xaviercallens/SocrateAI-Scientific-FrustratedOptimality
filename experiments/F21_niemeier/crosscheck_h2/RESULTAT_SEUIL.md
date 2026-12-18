---
title: "Le seuil de frustration des réseaux de Niemeier : module contre argument"
subtitle: "SocrateAI Lab — note de travail, 18 décembre 2026"
author: "Xavier Callens, avec l'assistance de Claude (Anthropic). Non relu par un tiers."
lang: fr
geometry: margin=2.3cm
fontsize: 11pt
---

> **Correction du 18 décembre, 21 h 50.** Ce calcul **n'est pas nouveau**. L'article du dépôt FO (section F9,
> résultat H1, paliers C+B) certifie déjà sup Re ρ pour chaque classe de Niemeier : σ*(2) = 12,569074758974… et
> σ*(3) = 12,194126786027…, à 10⁻²⁹ près, et des encadrements de largeur 2·10⁻⁵ pour h ≥ 4, tous sous 12,035. L'ordre
> strict y est h = 0 > 2 > 3 > 9 > 10 > 8 > 12 > … > 4. Nos valeurs flottantes 12,5691 et 12,1941 reproduisent H1. C'est
> une contre-vérification indépendante, pas un résultat. Le dépôt a fait la même erreur avec F21, F21c et F21d.
> Leçon (LL-20 §4) : avant de lancer un calcul, chercher la même quantité dans l'article et dans les tours précédents.

**Statut.** Palier X pour les nombres : calcul flottant, queue des nombres premiers estimée par le théorème des
nombres premiers. Palier C pour l'argument de finesse. Rien n'est promu. Prédiction figée avant le calcul :
`PREDICTION_SEUIL.md`, sha256 83e4c7bb…bbf0f.

# 1. La question

Les zéros rebelles de Z_h (Re s > 12) sont les solutions de G(s) = ζ(s)ζ(s−11)/L(Δ,s) = w_h, avec w_h = 1 − 24h/K et
K = 65520/691. Le dépôt (F21, F21c) a certifié l'ordre de tête : Leech, puis A1^24. Il a aussi montré qu'aucun réseau
avec h ≥ 4 n'a de zéro à Re s ≥ 12,035. Il restait à comprendre ce qui sépare les deux groupes, et où passe le seuil.

# 2. La méthode : la géométrie des valeurs de Bohr

Sur la droite Re s = σ, les phases p^(−it) se comportent comme des variables indépendantes (Kronecker). L'adhérence
des valeurs de log G est donc la somme de Minkowski des courbes C_p(σ) = log R_p(cercle unité), une courbe par nombre
premier. Ces courbes sont symétriques par rapport à l'axe réel. Elles sont convexes pour p < 100 aux deux valeurs
testées (σ = 12,05 et 12,5).

La cible est P_h = (log|w_h|, 0) si w_h > 0, et (log|w_h|, π) si w_h < 0. Si P_h est hors de la somme des enveloppes
convexes, aucun zéro n'est possible sur la droite : c'est une borne supérieure. On calcule cette somme par les
fonctions d'appui, H(θ) = Σ_p h_p(θ). On définit σ_conv(h) comme le plus grand σ où P_h est encore dans l'enveloppe.
Ce critère contient les deux critères du dépôt :

- la direction θ = π donne le module minimal ;
- la direction θ = π/2 donne la portée de l'argument A(σ) ;
- les autres directions donnent les cas intermédiaires.

# 3. Résultats

| h | w_h | σ_conv(h) | connu (dépôt) |
|---|---|---|---|
| 0 (Leech) | +1,0000 | aucune borne (cible au centre) | zéro certifié à 12,7253 |
| 2 (A1^24) | +0,4938 | **12,5691** | zéros certifiés jusqu'à 12,435 ; U = 12,582 |
| 3 (A2^12) | +0,2407 | **12,1941** | U = 12,199 ; aucun zéro trouvé (t ≤ 1500) |
| 4 (A3^8) | −0,0125 | **12,0029** | U = 12,008 |
| 5 | −0,2656 | 12,0235 | ≤ 12,035 |
| 6 | −0,5187 | 12,0301 | ≤ 12,035 |
| 8 | −1,0249 | **12,0338** (maximum) | ≤ 12,035 |
| 12 | −2,0374 | 12,0328 | ≤ 12,035 |
| 25 | −5,3278 | 12,0248 | ≤ 12,035 |
| 46 (D24) | −10,6432 | 12,0176 | U = 12,083 puis ≤ 12,035 |

Contrôles de cohérence :

- Pour h = 2 et 3, le critère du module minimal donne exactement le même nombre que σ_conv. La cible entre donc par
  le bord gauche, comme prévu.
- Le seuil d'argument calculé ici, A(σ) = π en σ = 12,0341, tombe dans l'intervalle certifié par F21c, entre 12,034 et
  12,035.
- Toutes les valeurs sont compatibles avec les zéros certifiés et les bornes certifiées du dépôt.

Verdict sur la prédiction figée :

- **P1** (trois régimes) : **confirmée**. Leech n'a aucune borne par l'enveloppe ; h = 2 et 3 sont limités par le
  module ; h ≥ 4 par l'argument.
- **P2** (12,435 ≤ σ_conv(2) ≤ 12,582) : **confirmée**, avec 12,569.
- **P3** (σ_conv(3) ≤ 12,199) : **confirmée**, avec 12,194.
- **P4** : **partiellement réfutée**. La valeur σ_conv(4) < 12,01 est confirmée, et toutes les valeurs restent sous
  12,035. Mais la croissance avec h est fausse : la courbe monte jusqu'à h ≈ 8, puis redescend. Échec consigné.
- **P5** (convexité, p < 100) : **confirmée** aux deux valeurs de σ testées.

# 4. Ce que cela montre : le signe du mélange décide du régime

**Trois régimes.** Ils dépendent de l'endroit où tombe la cible dans l'ensemble des valeurs.

1. **w = 1 (Leech) : la cible est au centre.** L'enveloppe ne borne rien. Ce qui limite les zéros, c'est le trou
   intérieur de l'ensemble des valeurs : la courbe du premier 2 domine les autres (condition de Jessen). C'est pourquoi
   Leech va si loin, jusqu'à au moins 12,725.
2. **0 < w < 1 (h = 2, 3) : la cible est sur l'axe réel, à gauche.** Il suffit de faire baisser le module. Celui de
   ζ(1 + ε + it) descend facilement, donc les zéros vont loin. La valeur σ*(w) croît avec w et tend vers l'infini quand
   w tend vers 1.
3. **w < 0 (h ≥ 4) : la cible est à l'argument π.** Il faut faire tourner la phase d'un demi-tour. La portée de
   l'argument est bornée par A(σ), qui passe sous π dès σ ≈ 12,034. Il y a donc un **plafond universel**, le même
   pour tous les w négatifs. Le maximum est atteint vers w ≈ −1 (h ≈ 8), là où la partie réelle de la cible coïncide
   avec l'endroit où l'ensemble des valeurs monte le plus haut.

**Le seuil est continu, mais asymétrique.** Les deux côtés tendent vers 12 quand w tend vers 0 : h = 4, avec
w = −0,0125, n'atteint que 12,003. Le saut entre h = 3 et h = 4 vient de ce que w passe par zéro entre ces deux entiers,
en h = K/24 ≈ 3,95. Il vient aussi de l'asymétrie : le côté positif n'a pas de plafond, le côté négatif en a un.

**Énoncé proposé (palier C).** Pour tout w < 0, sup Re ρ ≤ σ_π ≈ 12,0345 : c'est le plafond d'argument, certifié par
F21c. Pour 0 < w < 1, sup Re ρ = σ_m(w), racine de m(σ) = w, et cette valeur tend vers l'infini quand w tend vers 1.
Si l'argument de finesse ci-dessous tient, les valeurs du tableau ne sont pas seulement des bornes : ce sont les vraies
valeurs de sup Re ρ.

**Esquisse de l'argument de finesse (palier C, à vérifier).** Au bord de la somme des enveloppes, le point est une
somme de points des courbes elles-mêmes. Avec au moins deux courbes de courbure strictement positive, la somme des
courbes recouvre un voisinage intérieur de ce bord, tant que le trou central reste loin. Il reste loin pour h ≥ 2, car
de nombreuses courbes de taille comparable contribuent. Par le théorème de Bohr sur les séries de Dirichlet
presque périodiques, une valeur intérieure est atteinte une infinité de fois : il y a donc des zéros dont la partie
réelle approche σ_conv(h). Ces zéros peuvent être à des hauteurs astronomiques.

# 5. Limites et suite

- Le calcul est en flottant. Les premiers sont pris jusqu'à 3·10⁶. Au-delà de 1000, on utilise un développement au
  second ordre, et la queue au-delà de 3·10⁶ est estimée par le théorème des nombres premiers. Ce n'est pas certifié.
- Suite B : certifier σ_conv(2) et σ_conv(3) en Arb, avec une queue rigoureuse comme dans F21c. Cela améliorerait les
  bornes U(2) = 12,582 et U(3) = 12,199 du dépôt.
- Suite C : écrire et faire vérifier l'argument de finesse. Le bon cadre est probablement celui de Righetti et de
  Saias–Weingartner sur les combinaisons de produits eulériens. Nouveauté non établie.
- Leech relève d'un autre mécanisme, le trou de Jessen. Calculer le rayon intérieur donnerait une borne supérieure
  meilleure que 13,412.
