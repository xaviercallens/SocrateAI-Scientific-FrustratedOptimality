# Marge m_a (troisième addendum de WENG6) — choix de la décomposition, écrit avant tout calcul (26 déc. 2026)

Rédigé avec l'assistance d'une IA (Claude Code). Observable exploratoire, palier R, **aucune prédiction**, aucun verdict
modifié. Aucun palier posé.

## Mécanisme de Lagarias–Suzuki : ce qui a été vérifié
`../LITTERATURE_LS.md` (lecture par sous-agent, pp. 13-14 et 21 non vues) : leurs théorèmes portent sur le rang 2 et ne
s'appliquent pas tels quels à nos moyennes. La forme « h(s) − h(1 − s) avec domination d'un côté » citée de mémoire dans
l'addendum n'a pas été relue ligne à ligne ici. La marge est donc une **analogie**, pas une transposition d'un théorème.

## La décomposition n'est pas canonique. Choix retenu
Réseau tétragonal centré de covolume 1 et de rapport r. Chaîne verticale : vecteur primitif de longueur
ℓ(r) = 2^(1/3) r^(2/3). Plan horizontal : aire A(r) = (2/r)^(2/3) = ℓ(√2/r) (la dualité r ↔ √2/r échange chaîne et plan).
Avec ξ(w) = 2 π^(−w/2) Γ(w/2) ζ(w) :
- terme de chaîne de Λ_r(s) : ℓ(r)^(−2s) ξ(2s) (les vecteurs de la chaîne) ;
- terme de plan : A(r)^(2s−3) ξ(2s−2) = terme de chaîne du réseau dual en 3/2 − s (fréquence nulle de la somme de Poisson
  le long du plan).
Intégrés sur la fenêtre symétrique [a ; √2/a] avec dr/r :
    h_a(s) = ξ(2s) · 2^(−2s/3) · (3/(4s)) · (a^(−4s/3) − (√2/a)^(−4s/3)),
    F_a(s) = h_a(s) + h_a(3/2 − s) + D_a(s).
Ce choix ne retient que les termes de rang 1 (analogues des deux termes constants du rang 2). **Ce qu'il laisse dans
D_a** : la zêta d'Epstein du plan lui-même et son partenaire ; D_a a donc des pôles en s = 1/2 et s = 1 (hors de la
droite relevée). Un autre choix (y mettre aussi les termes du plan de rang 2) est possible ; il n'est pas calculé.

## Relevé
s = 0,80 + i t, t de 1 à 320 au pas 0,05 ; a ∈ {2^(−1/2) (le « 0,7071 » de l'addendum) ; 0,74 ; 0,77 ; 0,80}.
m_a(t) = |D_a(s)| / ( |h_a(s)| − |h_a(3/2 − s̄)| ) ; le signe du dénominateur est relevé.
Résumé par fenêtres [1;20], [20;40], [40;80], [80;160], [160;320] : maximum, médiane, part des points où m_a < 1.

## Contrôles (peuvent échouer)
- C1 : F_a(6 + 3i) par l'évaluateur contre une somme directe sur les points du réseau, intégrée en r.
- C2 : près de s = 3/2, le pôle de F_a (résidu = masse de la fenêtre) est annulé par h_a(3/2 − s) : |D_a| reste borné.
- C3 : mutant (facteur 2 de ξ oublié) : C2 doit échouer.
- C4 : sur la droite Re s = 3/4, F_a rendu par ce script concorde avec `f_line` de WENG6.
