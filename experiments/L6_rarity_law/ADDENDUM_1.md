# ADDENDUM 1 à L6 — 27 déc. 2026, avant tout calcul du modèle

Rédigé avec l'assistance d'une IA. Le PREREG n'est pas modifié.
1. **Correction d'un fait du PREREG.** Il dit que seules les deux premières tranches du balayage de nuit avaient été
   lues. C'est inexact : avant le gel, une commande avait déjà montré que les **sept** premières tranches
   (10⁶ à 4,5·10⁶) ne contiennent aucun événement pour h ≥ 14. La prédiction L6-b pour h = 14 n'est donc « hors
   échantillon » que pour la partie 4,5·10⁶ à 10⁷ ; le verdict sera donné sur la fenêtre entière **et** sur cette partie.
2. **Précisions de calcul, fixées ici** (le PREREG ne les donnait pas) :
   - premiers p ≤ 2000 : facteur complet (ζ(s), ζ(s−11), L(Δ, s)), moyenne sur la phase par trapèzes ;
     p > 2000 : seul le facteur de ζ(s−11) est gardé, et sa loi est prise circulaire (fonction de Bessel J₀,
     développée à l'ordre 8) ; le tirage direct de K1 garde le logarithme complet de ce facteur ;
   - grille de Fourier : |ξ| ≤ 20 par composante, pas 0,125 ; abscisses de 11,50 à 12,00 par pas de 0,01 ;
     branches k = −3 … 2 ; K3 : pas de Fourier divisé par deux et quadrature doublée, sur une abscisse sur quatre ;
   - K1 est fait avec P = 6325 et porte aussi sur la moyenne de |Λ'|² dans chaque rectangle (plus exigeant que prévu) ;
   - outil : numpy vectorisé (pas de boucle Python chaude) ; temps mesuré dans la sortie.
3. **Constat annoncé, sans effet sur les verdicts** : la densité est aussi calculée de 12,00 à 12,40 (des zéros
   peuvent exister un peu à droite de 12, que la borne 11,99 du PREREG ignore) et pour une liste de coupures P de
   2·10³ à 10⁸.
