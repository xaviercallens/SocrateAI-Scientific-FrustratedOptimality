# F28 / F29 — une notion harmonique de la matière : la zêta d'un cristal comme accord de cordes (19 déc. 2026)

Statut : producteur Claude (Sonnet 5.5) ; documents Harmonie 1 à 3 produits dans la nuit du 18 au 19 décembre par une autre session, reçus
sans modification (hashes des PREREG vérifiés contre ceux du Drive : 6c7cda0e…, 49d13ffe…, 5c9bfacb…). Calculs en flottant (tier X) ; seuls les
zéros F22b/F22c sont certifiés (Arb). Les théorèmes Lean portent sur un jouet à deux couches. Aucun tier n'est posé ici.

## L'image
- **La corde et ses partiels.** Une corde tendue vibre en une somme de modes dont les hauteurs se composent ; deux notes jouées ensemble battent à la
  différence de leurs fréquences. Dans la somme de réseau d'un cristal, Z(σ + it) = Σ a(n) n^(−σ) e^(−it log n), chaque couche de voisins, de norme n,
  est un **partiel** : son amplitude est a(n)·n^(−σ), sa phase tourne à la vitesse log n quand t avance.
- **La hauteur est un logarithme.** Musicalement, la hauteur est le logarithme de la fréquence : l'octave multiplie par 2 (on ajoute log 2), la quinte par 3/2,
  la quarte par 4/3. Le « son » de la couche n est donc à la hauteur log n ; deux couches n₁ < n₂ forment l'intervalle n₂/n₁ ; leur **battement** a pour période
  T = 2π / log(n₂/n₁) en t.
- **Le silence.** Un zéro de Z est un instant de silence parfait de tout l'accord. Les charges ± sont des phases opposées : deux couches de charges opposées se
  compensent quand leurs phases sont alignées, deux couches de même signe quand elles sont en opposition (demi-battement).
- **La tension.** Le « frustré » du programme est cette tension : des contributions qui se tirent en sens contraires (attraction, répulsion) et ne peuvent être
  toutes satisfaites. Le zéro est l'endroit où la tension se résout exactement. (Image, pas dérivation.)

## Ce qui est démontré (Lean 4, noyau, axiomes standard) — `lean/Harmonic/TwoLayer.lean`
Sur le jouet à deux partiels a₁n₁^(−s) + a₂n₂^(−s) : ses zéros sont **exactement** σ₀ + 2πik/log(n₂/n₁) (signes opposés) ou décalés d'un demi-battement (même signe) ;
la période d'un battement est exacte ; le facteur local 1 − p^(1−s) (le cas 2D exact, damier et triangulaire) s'annule exactement en 1 + 2πik/log p, les harmoniques de p sur
Re s = 1 ; octave + quinte = douzième en hauteur ; (3/2)^12 ≠ 2^7 (le comma pythagoricien) ; T₂ = 2π/log 2 et T₃ = 2π/log 3 sont incommensurables : l'octave et la quinte ne se
referment jamais ; les trois premières couches du sel (−6, 12, −8) sont comptées par le noyau.
**Ce qui n'est pas démontré** : que les zéros du vrai ζ d'un cristal suivent ce jouet. Le jouet donne l'espacement des battements, pas la partie réelle (les zéros du sel sont à Re s ≈ 1,6–1,8, le jouet à 1).

## Ce qui est mesuré
- **Harmonie 1** (hors échantillon, t ∈ [200, 400], tier X). Sel et CsCl : 12 zéros sur 13 à moins de 0,1 d'un multiple de 2π/log 2 ; avec le test adapté (KS de la distance doublée) p ≈ 1,3e-7, binomial exact p ≈ 4e-8 ; trois cristaux, 27 zéros, p ≈ 4e-6. `replay_harmonie1.py` reproduit les moyennes (0,048 ; 0,192 ; 0,123).
- **Harmonies 2-3** (post hoc puis hors échantillon) : chaque cristal « joue » l'intervalle de ses deux premières couches : sel l'octave (2/1), CsCl la quarte (4/3), blende la onzième (8/3), pérovskite la quinte (3/2). Fluorite = 2 × blende (mêmes zéros : pas un test indépendant, comme dit dans le document).
- **Les cinq zéros certifiés** (Arb) sont tous à moins de 0,08 de la grille : `certified_zero_phases.py` (le diamant, aux deux premières couches de même signe, tombe sur les demi-battements 2,552 et 3,468 : distance 0,052 et 0,032). Lecture a posteriori.
- **F29, hors échantillon préenregistré** (`experiments/F29_harmonic_holdout`) : règle généralisée (deux premières couches non nulles, décalage ½ si même signe) : tient pour le sel (10 zéros dans la fenêtre figée, moyenne 0,016) et pour un ordre à cinq états `pent2` (48 zéros, 0,137, p 2e-7 ; vérification : `VERIFY.md`, accept_with_notes) ; l'absence de zéros pour `tri3` et `pent` dans t ∈ [150, 400] tient ; le test décisif sur `col` **échoue** (deux périodes s'ajustent aussi bien).

## Revue des documents reçus (corrections)
1. `analyse.py` de la livraison lit `/home/claude/zetascan/` (absent ici) et teste la partie fractionnaire contre l'uniforme : test faible (p ≈ 0,02), plus faible que les p annoncés (1,7e-8). Les p annoncés correspondent au test de la distance ; la correction est dans `replay_harmonie1.py`.
2. Harmonie 2 choisit, pour chaque cristal, la meilleure des ≈ 6 périodes candidates (post hoc) : les p ne sont pas corrigés du choix ; seuls les tests hors échantillon (pérovskite, F29) comptent.
3. « Les deux premières couches de charges opposées » est ambigu dès que le premier voisinage a même signe (stripe, `col`) ; F29 fige une règle sans ambiguïté et la teste.
4. La blende (7 zéros sur [400, 500], minimum 8) est non concluante, ce que le document dit.
5. Le jouet n'explique pas l'existence : CsCl a des zéros alors que son jouet est à σ₀ = −1.
