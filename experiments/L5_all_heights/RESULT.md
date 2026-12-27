# RESULT L5 — toutes les hauteurs : la somme change de signe une infinité de fois (27 déc. 2026)

Producteur : Claude Code (rédigé avec l'assistance d'une IA). Pré-enregistrement : `PREREG.md` (étiquette `prereg/L5`),
figé avant le calcul ; il contient la preuve proposée. Sortie : `out/l5.txt` (nombres copiés de là).
**Non vérifié par une autre famille de modèles. C'est une preuve à la main appuyée sur trois constantes certifiées et
sur deux théorèmes cités ; elle doit être relue avant d'être crue.** Aucun palier posé.

## Les trois calculs figés : tous tiennent
- **C1** : A = ζ(11,5) − 1 = 0,00034865588 ; B = Σ_{n≥2} |τ(n)| n^(−11,5) ≤ 0,0093434760 ; ε₀ ≤ 0,00978354 < 0,0099.
- **C2** : 0,06 − 1,06 ε₀ ≥ 0,049629443 > 0,049 ; il suffit d'approcher f à mieux que 0,049149 · |w| près.
- **C3** : Z_h < 0 sur [11,915 ; 11,999] pour les 18 hauteurs (42 boîtes chacune, aucune non décidée ; la moins
  négative : −48,88 pour h = 46).
Contrôles : (i) pour h = 46, la même couverture partant de 11,90 échoue (331 boîtes non décidées : le zéro réel est en
11,9103) ; (ii) au zéro certifié de L4 pour h = 10, l'équation ζ(s−11) H(s) = w est vérifiée à 2·10⁻⁶ ; (iii) |H − 1|
mesuré en 200 points de la droite 11,5 : au plus 0,009705, sous ε₀.

## Ce que cela donne, si la preuve est acceptée
Pour chacune des 18 hauteurs (2 à 46), Z_h a une infinité de zéros de partie réelle entre 11,92 et 11,98, donc à
droite de son plus grand zéro réel, et la somme M_h change de signe une infinité de fois. La question laissée ouverte
par L3 et L4 est alors close : **le signe ne se stabilise pour aucune hauteur**, alors que pour h ≥ 9 on n'observe
qu'un seul changement jusqu'à 10⁶. Les zéros responsables sont de plus en plus rares quand h grandit (L4 : environ
22 000 candidats par million pour h = 10, 43 pour h = 12, 1 pour h = 13, aucun vu au-delà).

## Ce que la preuve utilise
- le théorème d'universalité de Voronin (1975), forme du disque de rayon < 1/4 centré en 3/4, **cité de mémoire, énoncé
  à vérifier sur la source** ; seule l'existence de τ non bornés est utilisée ;
- le théorème de Rouché ; le théorème de Landau (1905) et l'argument de L3 (relu par agy pour L3) ;
- la borne de Deligne pour τ(n) ; les trois constantes ci-dessus.
L'idée tient en une ligne : à droite de 11,5 le facteur ζ(s)/L(Δ, s) vaut 1 à moins de 1 % près, donc résoudre Z_h = 0
revient à demander à ζ de prendre une valeur proche de w_h, ce que l'universalité permet partout dans la bande.

## Limites
- Non effectif : aucune hauteur pour ces zéros, aucune borne pour le prochain changement de signe.
- Rien sur le réseau de Leech.
- La même preuve vaut pour toute constante w non nulle : elle ne dit rien de particulier aux réseaux de Niemeier.
  C'est sans doute un cas particulier de résultats connus sur les zéros de combinaisons de produits eulériens ;
  je n'ai pas trouvé cet énoncé précis, et je ne le présente pas comme nouveau.
- Non formalisé en Lean (ni Voronin ni Landau ne sont dans Mathlib).

## Demande de vérification
Relire la preuve ligne à ligne (points 1 à 5 du PREREG), en particulier l'énoncé exact du théorème de Voronin, la
géométrie des deux disques, l'inégalité de Rouché, et le raccord avec Landau ; recalculer C1 à C3.

## Note du même jour : énoncé de Voronin contrôlé sur des sources secondaires
Recherche web du 27 déc. 2026 : la forme utilisée (rayon 0 < r < 1/4, disque centré en 3/4, f continue sans zéro sur le
disque fermé et holomorphe à l'intérieur, existence de τ pour tout ε, densité inférieure positive des τ) est celle que
donnent MathWorld (« Voronin Universality Theorem ») et le survol de Matsumoto (arXiv:1407.4216), qui renvoient à
Voronin, Izv. Akad. Nauk SSSR Ser. Mat. 39 (1975), 475–486. L'article d'origine n'a pas été lu.
