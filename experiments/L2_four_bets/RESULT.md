# RESULT L2 — quatre paris rapides sur les réseaux (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Protocole : `PREREG.md` (étiquette `prereg/L2`), figé avant
calcul ; un seul passage. **Aucun palier posé. Non vérifié par une autre famille à cette date.** Nombres copiés de `out/`.

| Pari | Prédiction | Résultat | Verdict |
|---|---|---|---|
| B3 | la continuation de h = 8 à 46 retombe sur les 11 zéros certifiés à 10⁻⁶ | 760 pas de Newton ; pire écart 6,4·10⁻¹⁰ (`out/b3.txt`) | **tenue** |
| B4 | les 11 hauteurs d'équilibre du sel gemme chargé sont ≤ 1, donc les 11 hypothèses sont fausses | les 11 valent −1 ; −1 ; −1 ; 0 ; 0 ; 0,2619 ; 0,6309 ; 0,7565 ; 0,7737 ; 0,8614 ; 1 (`out/b4.txt`) | **tenue** pour la partie numérique ; l'argument est à relire |
| B7 | un seul changement de signe pour chaque h ≥ 9 jusqu'à 10⁶ ; h = 8 dépasse 311 | 1 pour les 11 valeurs h ≥ 9 (en n = 2) ; h = 8 : 1 855 (`out/b7_n3b_X1000000.txt`) | **tenue** (je donnais 70 % pour h = 9) |
| B8 | N3-a sur 1000 < t ≤ 2000 : Spearman ≤ −0,8 avec 18 certificats | 18 zéros certifiés ; Spearman = **−0,9670** (`out/b8_verdict.txt`) | **tenue** (estimation : vers −0,95) |

## B3 : ce que cela dit
Les douze zéros « les plus à droite » de N3 pour h ≥ 8 sont douze points d'une même courbe de zéros de G(s) = w, parcourue
quand w varie. Ce n'est pas surprenant (fonctions implicites, tant que G′ ne s'annule pas), mais N3 le disait sans
l'avoir testé. Contrôle : avec le mutant τ(2) = +24 la continuation manque les cibles de 4·10⁻³ (`out/b3_mutant.txt`).
Limite : continuation en flottant, pas une preuve de connexité ; rien sur ce que devient la courbe pour h < 8.

## B4 : l'argument (à faire relire ; rien de nouveau, théorème de Bohr de 1913)
f = série du sel gemme chargé, Σ (−1)ⁿ r₃(n) n^(−s), entière ; abscisse de convergence absolue 3/2 exactement, puisque
Σ r₃(n) n^(−σ) diverge en σ = 3/2. Si f − P était bornée sur Re s ≥ θ, f le serait aussi (P est une somme de deux termes
n^(−s), bornée sur tout demi-plan droit). Une série de Dirichlet bornée sur Re s > θ converge uniformément sur
Re s ≥ θ + δ pour tout δ > 0, et l'abscisse de convergence absolue dépasse celle de convergence uniforme d'au plus 1/2 :
donc 3/2 ≤ θ + 1/2, soit θ ≥ 1. Le lemme demande la borne sur Re s ≥ σ₀ − r avec r > 0 : il faut σ₀ > 1. Les 11 hauteurs
sont ≤ 1 (la paire (1, 2) vaut exactement 1, car 12/6 = 2). Donc les 11 hypothèses sont fausses.
**Bilan de L1 mis à jour, si l'argument est accepté** : sur 315 paires, 315 hypothèses fausses (296 par un pôle, selon
le vérificateur de L1 ; 8 par la moyenne de Bohr ; 11 par ce théorème). Le texte de L1 n'est pas modifié.

## B7
Comptes jusqu'à 10⁶ pour h = 2 à 8 : 173 ; 730 ; 3 266 ; 8 670 ; 15 014 ; 16 996 ; 1 855. Le rapport h = 7 / h = 8 passe
de 11,6 (à 10⁵) à 9,16. Le contraste entre h = 8 (qui continue de changer de signe, dernier changement en n = 974 863) et
h ≥ 9 (plus jamais après n = 2) est net jusqu'à 10⁶ ; aucune explication n'est donnée, et « jamais » n'est pas prouvé.
**Contrôle prévu non exécuté** : le PREREG demandait de retrouver les comptes à 10⁵ « par le même passage » ; le script
n'a pas de sortie intermédiaire. Erreur de conception du producteur. Ce qui tient lieu de contrôle, plus faible : le
mutant du script (482 362 changements au lieu de 16 996) et le fait que c'est le script de N3-b, inchangé.

## B8
Zéro certifié le plus à droite trouvé pour 1000 < t ≤ 2000 (fenêtre Re s ∈ [11 ; σ_dom]) :
h = 2 : 12,440224910 (t = 1735,68) ; 3 : 11,888119428 ; 4 : 11,503809467 ; 5 : 11,538070288 ; 6 : 11,538648301 ;
7 : 11,531631224 ; 8 : 11,520353684 ; 9 : 11,507378269 ; 10 : 11,493889228 ; 12 : 11,467295326 ; 13 : 11,455021389 ;
14 : 11,443835396 ; 16 : 11,422628891 ; 18 : 11,402985516 ; 22 : 11,367935267 ; 25 : 11,344791989 ; 30 : 11,313193561 ;
46 : 11,236554703. Inversions : (4,5), (4,6), (4,7), (4,8), (4,9), (5,6) : h = 4 reste l'exception, comme sur t ≤ 1000.
Contrôles : Rust contre Arb en 4 points de hauteur 1200 à 1999 (pire écart 1,9·10⁻¹¹, `out/b8_k1.txt`) ; le zéro de F21
12,436035 + 1083,4179 i est retrouvé (12,436035142561 + 1083,4179207317 i) ; mailles toutes de tour 0 ou +1.
Les lignes « K2 » et « K3 » de `out/b8_verdict.txt` affichent FAIL : ce sont les témoins de N3 situés sous t = 1000,
hors de cette fenêtre ; elles ne s'appliquent pas ici. Le zéro pour h = 2 (12,4402) est plus à droite que tous ceux
connus du dépôt pour h = 2. Limites : complétude en flottant ; ce ne sont pas des bornes ; jamais « σ* ».

## Demande de vérification
B3 : refaire la continuation avec un autre code. B4 : juger l'argument. B7 : recompter deux valeurs de h. B8 :
recertifier trois zéros et recalculer le Spearman à partir du fichier de certification.

## Corrections après vérification croisée (27 déc. 2026)
Vérificateur : agy (famille Gemini) ; rapport dans `verify_agy/REPORT.md` (chemins de machine remplacés par des marqueurs,
rien d'autre changé ; le rapport couvre aussi quatre paris d'un autre dépôt). Verdicts : B3 accepté ; B4, B7, B8 acceptés
avec corrections. Le texte ci-dessus est laissé tel qu'écrit.
1. **B3** : agy a refait la continuation avec son propre évaluateur et a certifié en boules, par 32 tubes de Rouché, que
   la courbe est unique et lisse pour h de 8 à 12. De 12 à 46 cela reste une continuation numérique. Mise en garde
   d'agy, que j'accepte : ces zéros ne sont « les plus à droite » que dans la fenêtre t ≤ 1000 ; B8 montre que le gagnant
   d'une fenêtre change de courbe d'une fenêtre à l'autre.
2. **B4** : argument jugé correct ligne à ligne (théorème de Bohr de 1913 ; abscisse 3/2 exacte ; la paire (1, 2) est
   bien traitée car r > 0). Corrections : il manquait un script reproductible et `out/b4.txt` affichait
   1,0000000000000002 (artefact flottant). Ajouté : `b4_exact.py`, test en entiers (`out/b4_exact.txt` : 11 paires avec
   σ₀ ≤ 1, dont une exactement 1 ; 4 paires au-delà de 3/2). Portée : le théorème du demi-plan, les 6 premières couches.
3. **B7** : comptes retrouvés par un code indépendant pour h = 8, 9, 10, y compris le contrôle à 10⁵ que mon passage
   ne donnait pas. **Apport d'agy, vérifié par moi à la main (voir L3) : pour h = 9, « plus jamais après n = 2 » est
   faux à l'infini.** Par le théorème de Landau, si M_L gardait un signe constant à partir d'un certain rang, l'inverse
   de la série n'aurait pas de singularité à droite de son zéro réel (11,4453 pour h = 9) ; or B8 a certifié un zéro
   complexe en 11,5074 + 1379,43 i. Donc M_L change de signe une infinité de fois pour h = 9, bien qu'on n'en voie qu'un
   jusqu'à 10⁶. Ce point est repris et certifié dans `experiments/L3_landau/`.
4. **B8** : valeurs, Spearman et quatre zéros recertifiés ; aucune racine manquée sur une sous-fenêtre de hauteur 100
   à pas quatre fois plus fin (h = 4 et 5). Deux défauts d'outils trouvés, sans effet sur les résultats : (i) dans
   `N3_rightmost_zero/rust/src/main.rs`, les σ_dom sont arrondis au plus près et non par excès comme le dit le
   commentaire (pour h = 4 la vraie valeur dépasse de 2·10⁻⁷ ; la grille de pas 0,01 couvre quand même) ; (ii) dans
   `n3_arb.py`, le calcul de l'argument passe par un flottant sans vérifier la coupure, et un rayon est ignoré. À
   corriger avant tout nouvel usage de ces outils ; non corrigé ici.
