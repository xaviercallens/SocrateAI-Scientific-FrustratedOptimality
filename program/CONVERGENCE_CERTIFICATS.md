# Première convergence : un seul certificat pour CHSH, le Max-Cut frustré et le pentagone

*Note de programme, 29 décembre 2026. Aucun palier n'est posé : chaque énoncé porte le palier **proposé**,
et la pose revient à un vérificateur humain. Les preuves et contrôles sont dans
`experiments/CV1_certificats_duaux/`.*

## 0. La question commune

Trois chantiers posent la même question :
- la physique de FrustratedMatter (CHSH, cycles de Born) ;
- l'optimisation de ce dépôt et de WP5 (Max-Cut et Ising sur graphes frustrés) ;
- le pentagone KCBS (nombre de Lovász).

**Quand la version « vecteurs » d'un problème frustré donne-t-elle exactement la valeur « signes » ?**

Partout, la réponse a la même forme. Il faut un **certificat dual** : une matrice semi-définie positive
qui a la solution discrète dans son noyau. Les sections 1 à 3 montrent que, pour le Max-Cut, ce
certificat est **forcé** : il n'y a pas à le chercher, seulement à le tester.

## 1. Le motif : la complémentarité fixe le certificat

On maximise xᵀJx sur x ∈ {±1}ⁿ. La relaxation de Goemans–Williamson remplace les signes par des
vecteurs unitaires : on maximise ⟨J, X⟩ sous X ⪰ 0 et diag X = 1. Son dual est min Σyᵢ sous
Diag(y) − J ⪰ 0.

**Fait (palier L : Delorme–Poljak 1993 ; Hong–Lee–Wei 2021, §5.1).** La relaxation est exacte en x si
et seulement si

  Z_x = Diag(x ∘ Jx) − J ⪰ 0.

*Pourquoi.* Si X = xxᵀ est optimale, la complémentarité impose (Diag(y) − J)x = 0. Donc
yᵢ = xᵢ(Jx)ᵢ : le dual est entièrement déterminé par x. Réciproquement, Z_x ⪰ 0 est un dual réalisable
de même valeur que xᵀJx, donc l'optimum. (Les deux problèmes sont strictement réalisables, X = I et y
grand : la dualité forte vaut et l'optimum dual est atteint.)

Bandeira (2015, lemme 2.2) donne la version stricte : si de plus λ₂(Z_x) > 0, xxᵀ est l'**unique**
optimum. Elle est suffisante seulement ; à la frontière de l'exactitude, λ₂(Z_x) = 0 et la relaxation
reste exacte.

Dans la jauge x = 1, qui revient à changer les signes de J, Z_x est un **laplacien signé** :

  Z = L_sat − L_viol,

où L_sat est le laplacien pondéré des liaisons satisfaites par x, et L_viol celui des liaisons violées.
La question « vecteurs = signes ? » devient une question d'électricité : **le réseau des liaisons
satisfaites domine-t-il celui des liaisons violées ?**

## 2. CHSH est déjà un Max-Cut

Mettons les quatre observables A₀, A₁, B₀, B₁ aux sommets d'un 4-cycle. On place +1 sur les liaisons
A₀B₀, A₀B₁ et A₁B₀, et −1 sur A₁B₁. Ce cycle porte un nombre impair de signes moins : il est frustré.
On a alors :
- le maximum de CHSH sur des valeurs ±1 (modèle local) est le Max-Cut de ce cycle signé, soit **2** ;
- le maximum sur des vecteurs unitaires est la relaxation de Goemans–Williamson du même cycle, soit
  **2√2** (Tsirelson).

C'est le lien connu entre les jeux XOR et les SDP (Tsirelson 1980 ; Cleve–Høyer–Toner–Watrous 2004).
Palier L ; recalculé ici au palier X : SDP = 2,8284271246.

Le critère des résistances en série de FrustratedMatter (`experiments/EPR_born_chsh/`) est donc
**exactement** le critère d'exactitude du Max-Cut sur un cycle frustré. Entre EPR et WP5, ce n'est pas
une analogie : c'est le même calcul. Avec des poids égaux, le critère échoue (1 ≥ 3 est faux). Le
certificat a alors une valeur propre négative (−0,618 dans la normalisation du script), et l'avantage
quantique apparaît.

## 3. Le théorème du cycle, dans les deux sens

Prenons un cycle frustré pondéré. Dans la jauge où seule la liaison la plus faible (poids a) est
violée :

  Z ⪰ 0 ⟺ a · Σⱼ 1/wⱼ ≤ 1 ⟺ 1/w_min ≥ Σ_{j ≠ min} 1/wⱼ.

**Lecture électrique :** le poids de la liaison violée, multiplié par la résistance en série du reste du
cycle, doit valoir au plus 1.

- **Statut littérature (L).** Le théorème est connu, dans les deux sens et pour toute longueur : Hong,
  Lee et Wei, arXiv:2109.02238, théorème 2. Nous ne le revendiquons pas.
- **Côté dual, Lean (A proposé).** `experiments/CV1_certificats_duaux/lean/SeriesCriterion.lean` :
  - `series_criterion` : la forme (∀d, a(Σd)² ≤ Σ w d²) équivaut au critère ;
  - `cycle_certificate_psd_iff` : la forme quadratique du certificat est positive ⟺ critère, pour
    toute longueur ;
  - `equal_weights_not_psd` : à poids égaux, le certificat échoue sur tout cycle frustré d'au moins
    trois liaisons.

  Axiomes standard seulement. Trois mutants faux ne compilent pas.
- **Côté primal, Lean (FrustratedMatter, A proposé).** `born_general_cycle_series_resistance_iff`
  (`BornGeneralCycles.lean`) : un avantage vectoriel dans l'espace de Born existe ⟺ le critère échoue,
  pour toute longueur N ≥ 1.

Les deux fichiers sont les deux faces d'une même dualité : quand le certificat existe, aucun vecteur ne
bat les signes. **Le lien formel entre les deux** (dualité faible écrite en Lean) reste à faire ; voir
§7.

## 4. Au-delà du cycle : la résistance effective

Sur un graphe quelconque, l'exactitude en x équivaut à **L_viol ⪯ L_sat** (§1). Deux bornes en
découlent. Notons R_sat(e) la résistance effective, dans le réseau des liaisons satisfaites, entre les
extrémités d'une liaison violée e.

- **Nécessaire :** w_e · R_sat(e) ≤ 1 pour chaque liaison violée e.
  *Preuve :* w_e L_e ⪯ L_viol ⪯ L_sat, et w_e b bᵀ ⪯ L ⟺ (b ∈ im L et w_e bᵀL⁺b ≤ 1). On pose
  R_sat(e) = +∞ quand b ∉ im L_sat, c'est-à-dire quand les extrémités de e sont dans deux composantes
  du réseau satisfait (le script fait de même). Sans cette convention, L_sat = 0 donnerait bᵀL⁺b = 0.
- **Suffisante :** Σ_e w_e · R_sat(e) ≤ 1.
  *Preuve :* L_e ⪯ R_sat(e) · L_sat pour chaque e (inégalité classique, Spielman–Srivastava), puis on
  somme.

Sur un cycle, R_sat(e) est la résistance en série du reste du cycle, et les deux bornes coïncident avec
le §3.

**Contrôle numérique (X).** 216 petits graphes, poids hors des familles WP5 :
- L_viol ⪯ L_sat ⟺ SDP exact : 0 désaccord ;
- la borne nécessaire n'est jamais violée sur un cas exact ;
- la borne suffisante est vraie sur 82 cas, tous exacts.

**Statut (palier L).** La question L_viol ⪯ L_sat est celle de la positivité d'un laplacien signé, déjà
résolue en automatique. Wei, Johansson, Sandberg, Johansson et Chen (2018, théorème 3) : L_sat − L_viol ⪰ 0
si et seulement si les extrémités de chaque liaison violée sont dans une même composante du réseau
satisfait et W_viol⁻¹ ⪰ B_violᵀ L_sat⁺ B_viol (matrice des résistances effectives entre liaisons
violées). Le cas d'une seule liaison violée est le théorème III.3 de Zelazo et Bürger (2014) ; Chen et
al. (2021, théorème 3) donnent la version de corang 1. Nos deux bornes en sont la diagonale et la
trace : pour K = W^{1/2} Bᵀ L⁺ B W^{1/2} ⪰ 0, max K_ee ≤ ‖K‖ ≤ tr K = Σ w_e R_sat(e). Elles n'ont donc
rien de nouveau. *Note :* notre première recherche de littérature, trop courte, avait manqué ces
articles ; c'est la relecture par une seconde famille de modèles (CV1, 29 déc. 2026) qui les a trouvés.

**Corollaire pour ±J.** Si tous les poids valent 1, l'exactitude exige R_sat(e) ≤ 1 pour chaque liaison
violée. Il faut donc, autour de chaque liaison violée, assez de chemins satisfaits en parallèle. Supposons
qu'en un optimum x, une liaison violée ne referme qu'un seul chemin satisfait, de longueur au moins 2.
Alors le certificat de cet optimum n'est pas positif, et la relaxation est inexacte. Il n'est pas
nécessaire que l'optimum soit unique : si la relaxation est exacte, la complémentarité (avec la dualité
forte du §1) force Z_x ⪰ 0 en **chaque** optimum discret x.

## 5. Le pentagone : même méthode, autre relaxation

Le chantier KCBS utilise le nombre de Lovász θ au lieu de Goemans–Williamson. Les documents sont dans
le Drive du laboratoire, pas encore dans un dépôt. Palier X, non formalisé.

La **méthode** est la même. On impose la solution dans le noyau du certificat,
M = αI − √w √wᵀ + Y avec Mv = 0. Cela fixe presque tout. Il reste deux paramètres libres, réglés par la
complétion d'une matrice positive sur un motif cordal.
- **Tour 1** (« α ≥ Σw/2 ») : réfuté par le banc numérique (231 contradictions sur 429 jeux).
- **Tour 2** (frontière par certificat) : 0 contradiction sur 3 969 jeux. Valeur
  f* = (4 − 2m)/(4 − m) sur la famille symétrique.

Le tour 1 réfuté est un exemple de l'apport décrit au §6 : c'est le banc numérique qui l'a fait tomber.

## 6. Ce que chaque côté apporte à l'autre

- **La physique donne une prédiction testable.**
  - Avec des poids égaux, le critère échoue sur tout cycle frustré (Lean, `equal_weights_not_psd`).
  - Sur des instances ±J frustrées, la relaxation devrait donc rarement être exacte : c'est
    l'hypothèse **H2 de WP5**. Sa famille (Erdős–Rényi ±J, p = 0,3) est **dense**, pas creuse : de
    nombreux chemins satisfaits en parallèle y sont possibles.
  - *Prudence.* Le théorème du cycle ne prouve pas H2. Sur un graphe, des chemins satisfaits en
    parallèle font baisser R_sat, et la borne nécessaire du §4 peut alors tenir. H2 reste une
    prédiction sur une famille précise (Erdős–Rényi ±J, p = 0,3). Le §4 en donne le mécanisme. Sa borne
    nécessaire est un test bon marché **en un optimum global connu** ; en un x heuristique, son échec
    réfute seulement l'exactitude en x. La borne suffisante, elle, certifie depuis n'importe quel x à la
    fois l'optimalité de x et l'exactitude.
  - Sur cette famille dense, le degré satisfait moyen croît comme n : R_sat(e) est de l'ordre de 1/n,
    donc la borne nécessaire liaison par liaison est vide dès n de l'ordre de 30. Ce qui peut échouer
    alors, c'est la condition collective L_viol ⪯ L_sat, pas une liaison seule (relecture CV1).
  - Aucune donnée de cette famille n'a été tirée avant le gel du pré-enregistrement WP5.
- **Les mathématiques donnent des cibles Lean précises** (§7).
- **L'IA donne l'échelle et les contre-exemples.** C'est le banc numérique qui a réfuté le tour 1 du
  pentagone, et qui a montré ici qu'une tolérance de 1e-5 était trop grossière (l'écart SDP est
  quadratique dans la marge ; voir le journal de CV1). L'IA doit aussi mesurer en joules ce qu'on
  économise quand un certificat bon marché évite un SDP (H5, H6 de WP5). **Cette mesure n'a pas été
  faite ici.**

## 7. Cibles Lean

| Cible | État |
|---|---|
| Critère en série, deux sens, toute longueur (côté dual) | fait, A proposé (CV1) |
| Poids égaux ⇒ certificat du cycle frustré non positif | fait, A proposé (CV1) |
| Côté primal dans l'espace de Born, toute longueur | fait dans FrustratedMatter, A proposé |
| Lemme du certificat sous forme matricielle (`Matrix.PosSemidef`) : Z_x ⪰ 0 ⇒ xᵀJx ≥ ⟨J, X⟩ pour tout X réalisable | à faire |
| Domination L_e ⪯ R_eff(e) · L et bornes du §4, avec la condition b ∈ im L explicite | à faire |
| Pont dual ↔ primal sur le cycle (les deux fichiers ci-dessus) | à faire |
| Certificat du pentagone (noyau imposé + complétion cordale) | à faire, après vérification du tour 2 |

## 8. Ce qui n'est pas revendiqué

- **Aucune nouveauté pour le critère du cycle** : il est chez Hong, Lee et Wei (2021).
- **Aucune nouveauté pour le lien CHSH/SDP** : il remonte à Tsirelson, et à Cleve et al. pour les jeux
  XOR.
- **Aucune nouveauté pour les bornes du §4** : le critère exact est publié (Wei et al. 2018) et les
  bornes en sont la diagonale et la trace.
- **Aucun résultat sur H2–H6 de WP5** : rien n'a été mesuré sur leurs familles, ni en joules.
- **Le pentagone reste au palier X**, hors dépôt.
- **Aucun palier n'est posé.** A, B et L sont des propositions à vérifier.

## Références

- A. S. Bandeira, *Random Laplacian matrices and convex relaxations*, arXiv:1504.03987 (lemmes 2.1–2.2 :
  condition suffisante stricte, pour l'unicité).
- D. Hong, H. Lee, A. Wei, *Optimal solutions and ranks in the max-cut SDP*, arXiv:2109.02238 (théorème 2).
- A. Bhardwaj, H. Gogoi, V. Narayanan, A. Pathapati, *On exactness of SDP relaxation for the maximum cut
  problem*, arXiv:2505.05200 (tableau 1 : familles exactes connues).
- C. Delorme, S. Poljak, *Laplacian eigenvalues and the maximum cut problem*, Math. Programming 62 (1993).
- M. K. de Carli Silva, L. Tunçel, *Strict complementarity in semidefinite optimization with elliptopes
  including the maxcut SDP*, SIAM J. Optim. 29 (2019).
- M. X. Goemans, D. P. Williamson, J. ACM 42 (1995).
- B. S. Tsirelson, Lett. Math. Phys. 4 (1980) ; R. Cleve, P. Høyer, B. Toner, J. Watrous, CCC 2004.
- D. A. Spielman, N. Srivastava, *Graph sparsification by effective resistances*, SIAM J. Comput. 40 (2011).
- D. Zelazo, M. Bürger, *On the definiteness of the weighted Laplacian and its connection to effective
  resistance*, Proc. 53rd IEEE CDC (2014) 2895–2900 ; arXiv:1408.2187 (théorème III.3).
- J. Wei, A. Johansson, H. Sandberg, K. H. Johansson, J. Chen, *Optimal weight allocation of dynamic
  distribution networks and positive semi-definiteness of signed Laplacians*, arXiv:1803.05640 (2018)
  (théorème 3).
- W. Chen, D. Wang, J. Liu, Y. Chen, S. Z. Khong, T. Başar, K. H. Johansson, L. Qiu, *On spectral
  properties of signed Laplacians with connections to eventual positivity*, arXiv:2009.03581 (théorème 3).
- FrustratedMatter, `experiments/EPR_born_chsh/` (critère en série dans l'espace de Born).
