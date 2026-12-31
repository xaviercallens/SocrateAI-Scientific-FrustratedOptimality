# L7 — résultat (31 déc. 2026)

Rédigé avec l'assistance d'une IA (Claude). Pré-enregistrement : `PREREG.md` (sha256 dans `PREREG.sha256`), `ADDENDUM_1.md`
(bord gauche 11,42 pour le recensement haut, décidé après le pilote de comptage, avant toute somme). **Tour d'estimation,
palier X. Aucune borne n'est prouvée. Aucun palier n'est posé.** Le projet a été clos en v3.22 pendant que la somme
T = 10⁶ tournait ; ce résultat est consigné dans le dépôt, pas dans les articles (section de clôture).

Sortie complète : `out/l7.txt` ; sommes par blocs : `out/sum_T1e5.txt`, `out/sum_T1e6.txt`, `out/sum_T1e5_left1142.txt`.

## 1. Nombres

| somme | zéros gardés | premier y où S_ε(y) > 0 | log₁₀ x₂ | S/\|A_r\| au croisement |
|---|---|---|---|---|
| T = 10⁵ (ε = 5·10⁻⁵) | 22 565 | 38,103090 | **16,548** | 1,12·10⁻² |
| T = 10⁶ (ε = 5·10⁻⁶) | 122 532 | 33,603603 | **14,594** | 2,79·10⁻² |
| T = 10⁵, bord gauche 11,42 (mesure prévue par l'addendum) | 12 397 | 37,815340 | 16,423 | 9,09·10⁻³ |

A_r = −2,909756967·10⁻⁴ (résidu du zéro réel σ_r = 11,445335562).

## 2. Prédictions figées

| prédiction | valeur | verdict |
|---|---|---|
| **L7-a** : log₁₀ x₂(10⁶) entre 22 et 36 | 14,594 | **MANQUÉE** |
| **L7-b** : \|log₁₀ x₂(10⁶) − log₁₀ x₂(10⁵)\| < 3 (chance donnée : une sur deux) | 1,954 | **TENUE** |

L'estimation avant calcul (log₁₀ x ≈ 35 avec le seul zéro certifié, 27 à 40 à la main) était trop haute de 20 ordres de
grandeur : la somme de nombreux zéros proches de la droite Re s ≈ 11,44–11,55 franchit |A_r| bien plus tôt qu'un seul
terme. Le croisement recule quand T passe de 10⁵ à 10⁶ (de 16,55 à 14,59) : l'estimation n'est pas stabilisée en T, même
si l'écart reste sous le seuil de L7-b.

## 3. Contrôles (tous exécutés)

| contrôle | verdict | détail |
|---|---|---|
| K-a (bas) : zéros = variation d'argument | PASS | 340 zéros, variation 340,0000 |
| K-a (haut) : zéros = tours perdus à 1 % près | **FAIL** | pire écart 14,26 % ; le déficit croît avec la hauteur (droite 11,42 : 52 261 trouvés pour 57 126 tours perdus sur [951 000 ; 10⁶]) : **le recensement haut manque des zéros au-dessus d'environ 5·10⁵** |
| couverture en hauteur sans trou de 300 à T | PASS | |
| K-b recouvrement Rust / boules (300 < Im ≤ 600) | **FAIL** | 108 zéros en boules, 107 en Rust, 32 sans correspondant |
| K-b 30 zéros Rust refaits en boules | **FAIL** | Newton en boules en échec sur les 30 : le contrôle n'a pas pu comparer (écarts affichés 0 faute de calcul) |
| K-c témoin exact (M_9 jusqu'à 10⁶, lissé) | PASS | écart 0,00008 \|A_r\| contre 0,03200 avec A_r seul ; 340 zéros |
| K-d mutants (sans facteur 2 ; phase conjuguée) | PASS | K-c échoue pour chacun (0,01600 ; 0,05844) |
| K-e [T1e5] Rust contre Python direct | PASS | 1,56·10⁻¹⁰ |
| K-e [T1e6] Rust contre Python direct | **FAIL** | 2,93·10⁻⁹ contre la tolérance 10⁻⁹ ; l'effet de cet écart sur le croisement n'a pas été mesuré |
| K-e [T1e5, bord 11,42] | PASS | 1,56·10⁻¹⁰ |

Enveloppe des zéros écartés (chacun sous 10⁻⁴ |A_r| jusqu'à y = 120) : 0,27 |A_r| à T = 10⁵, **4,60 |A_r| à T = 10⁶**, mesurée à
y = 120. Elle croît avec y ; sa valeur au croisement (y ≈ 33,6) n'a pas été rapportée par le script.

## 4. Lecture

- Quatre contrôles figés échouent, dont la complétude du recensement haut (K-a) et la comparaison avec les boules (K-b,
  qui n'a en fait pas pu s'exécuter). **Le nombre log₁₀ x₂ ≈ 14,6 n'est donc pas une estimation fiable**, même au sens
  modeste du PREREG (moyenne lissée d'une formule tronquée). Ce qu'on peut dire : avec les zéros recensés, la somme
  lissée devient positive vers x ≈ 10¹⁴·⁶ à 10¹⁶·⁵, bien avant les 10²²–10³⁶ prévus.
- La mesure de l'addendum (bord gauche 11,30 contre 11,42 à T = 10⁵) déplace le croisement de 0,13 en log₁₀ x : les zéros
  à gauche de 11,42 pèsent peu, comme l'addendum le prévoyait.
- **Erreur de conception** (déjà écrite dans `LOG.md`, 28 déc.) : ε = 5/T rend la grille cent fois plus fine à T = 10⁶ qu'à
  10⁵ ; la somme T = 10⁶ a demandé environ 20,6 millions d'évaluations complètes et plusieurs jours de calcul sur un cœur.
- Pas de relance : le projet est clos. Un tour suivant devrait d'abord réparer le recensement haut (K-a) et le Newton en
  boules (K-b), et figer un ε indépendant de T.
- Rien de ceci ne touche un énoncé des articles. Aucun lien avec Riemann ou une hypothèse de Riemann n'est revendiqué.

## 5. Note de Xav (31 déc. 2026)

Xav, dans le fil du projet, 31 déc. 2026 : « on prend note de seuil plus modeste mais assez positifs ». Consigné tel quel :
le croisement de la somme lissée arrive à un seuil bien plus modeste que prévu (x vers 10¹⁴·⁶ à 10¹⁶·⁵, contre 10²² à
10³⁶), ce qui est encourageant pour un tour futur. Ce n'est pas un verdict de palier : le résultat reste au palier X et,
tant que K-a et K-b n'auront pas été réparés, ce seuil n'est qu'une indication.

