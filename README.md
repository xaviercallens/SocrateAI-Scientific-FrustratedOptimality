# SocrateAI-Scientific-FrustratedOptimality

DOI (toutes versions) : [10.5281/zenodo.25205382](https://doi.org/10.5281/zenodo.25205382) — **v3.22.0, version finale (projet clos)** : [10.5281/zenodo.25799334](https://doi.org/10.5281/zenodo.25799334) ([GitHub](https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality/releases/tag/v3.22.0)) — v3.20.0 : [10.5281/zenodo.25782474](https://doi.org/10.5281/zenodo.25782474) ([GitHub](https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality/releases/tag/v3.20.0) ; journal de labo v3.20 : pince [1,855 ; 2,065] du σ* de NaCl au palier B, relecture de CV1 et CV1b ; ajouts postérieurs à la relecture de l'auteur, qui s'arrête à la v3.18) — v3.18.0 : [10.5281/zenodo.25763319](https://doi.org/10.5281/zenodo.25763319) ([GitHub](https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality/releases/tag/v3.18.0)) — v3.16.3 : [10.5281/zenodo.25485659](https://doi.org/10.5281/zenodo.25485659) ([GitHub](https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality/releases/tag/v3.16.3)) — v3.14.0 : [10.5281/zenodo.25466128](https://doi.org/10.5281/zenodo.25466128) — v3.12.0 : [10.5281/zenodo.25409060](https://doi.org/10.5281/zenodo.25409060) — v3.11.0 : [10.5281/zenodo.25401365](https://doi.org/10.5281/zenodo.25401365) — v3.10.0 : [10.5281/zenodo.25398193](https://doi.org/10.5281/zenodo.25398193) — v3.9.0 : [10.5281/zenodo.25369457](https://doi.org/10.5281/zenodo.25369457) — v3.8.0 : [10.5281/zenodo.25309097](https://doi.org/10.5281/zenodo.25309097) — v3.7.0 : [10.5281/zenodo.25291259](https://doi.org/10.5281/zenodo.25291259) — v3.6.0 : [10.5281/zenodo.25276092](https://doi.org/10.5281/zenodo.25276092)

**Article (v3.18.0, 29 déc. 2026, relu et approuvé par l'auteur — mathématicien de formation, non de profession, spécialiste de l'IA neuro-symbolique ; l'objectif est la méthode plus que le résultat ; non relu par des pairs ; [prépublication alphaXiv](https://www.alphaxiv.org/abs/2612.charged-lattice-sums-zero-free))** : [`paper/article_charged_lattice_zeros.tex`](paper/article_charged_lattice_zeros.tex) ([PDF EN](paper/article_charged_lattice_zeros.pdf), [PDF FR](paper/article_charged_lattice_zeros_fr.pdf), [compagnon](paper/cristaux_a_la_main_fr.pdf)) — demi-plans sans zéro certifiés des sommes de réseau chargées, et zéros du sel gemme alignés sur les battements. Les deux documents `paper/*programme*.tex` deviennent le **journal de labo** daté du programme.

Volet physique : [SocrateAI-Scientific-FrustratedMatter](https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedMatter)

Carnet de recherche de SocrateAI Lab, ouvert et en cours. Ce n'est pas une théorie :
c'est un ensemble de questions, des calculs certifiés, et des énoncés à vérifier.

**Question de départ.** Les réseaux E8 et Leech sont optimaux pour tous les potentiels
complètement monotones à la fois (on dit « universellement optimaux » ; Cohn, Kumar, Miller,
Radchenko, Viazovska, *Annals* 2022). Pour A2, c'était la conjecture de Cohn et Kumar ; OpenAI
en a annoncé une preuve en 2026, non relue par des pairs à notre connaissance. Par le théorème de
Bernstein, c'est être optimal à toutes les échelles en même temps. Nous appelons
*frustration* le cas contraire, où l'optimum dépend du critère. Ce dépôt étudie si cette
absence de frustration géométrique se retrouve dans l'arithmétique de ces réseaux.

**Par où commencer**

| Vous voulez | Allez à |
|---|---|
| comprendre l'idée, avec un cahier et un crayon | [`paper/leech_a_la_main_fr.pdf`](paper/leech_a_la_main_fr.pdf) |
| vérifier nos résultats vous-même | [`REPRODUCE.md`](REPRODUCE.md), ou la section [Reproduire](#reproduire) |
| savoir ce qui est prouvé en Lean | [le tableau des jalons](#ce-qui-est-formalisé-en-lean-4) |
| savoir ce qui n'est **pas** établi | [la liste](#ce-qui-nest-pas-établi) |
| lire l'article | [anglais](paper/frustrated_optimization_programme.pdf), [français](paper/optimisation_frustree_programme_fr.pdf) |

## Appel à collaboration : relecture et reproduction (agents et humains)

Rien ici n'est relu par des pairs ; plusieurs résultats sont en flottant (tier X) ; la vérification par une **autre famille de modèles** reste due (premier filtre = même famille que le producteur, Claude). Nous cherchons :
- des **relecteurs humains** (séries de Dirichlet et sommes de réseau, Lean 4/Mathlib, calcul certifié) ;
- des **agents d'autres familles** (Gemini, GPT, Mistral, …) qui rejouent depuis un clone neuf et tentent de réfuter ;
- des **réplications** sur d'autres machines (`bash repro/lean_certify.sh`, scripts Arb).
Mode d'emploi, demandes ouvertes et brief prêt à coller : [`VERIFICATION_REQUESTS.md`](VERIFICATION_REQUESTS.md). État de la certification Lean : [`lean/CERTIFICATION.md`](lean/CERTIFICATION.md). **Journal daté de chaque résultat, avec son statut et sa vérification : [`RESULTS_LOG.md`](RESULTS_LOG.md)** (mis à jour à chaque résultat). Pull requests et issues bienvenues ; un échec trouvé est un résultat. Résultats retirés ou corrigés : [`RETRACTIONS.md`](RETRACTIONS.md).

**Directions** (détail et « à ne pas faire » : [`RESEARCH_DIRECTIONS.md`](RESEARCH_DIRECTIONS.md) §7), du plus modeste au plus novateur : (1) hygiène, journal, appel aux relecteurs ; (2) vérification inter-familles ; (3) Lean : factorisation du damier, puis triangulaire ; (4) encadrer σ_B : fait pour NaCl et `col` (F32, F33, B proposé), F34 pour la blende et CsCl, énoncé Lean à écrire ; (5) certifier d'autres zéros (CsCl à σ ≈ 2,01, `col`) ; (6) règle d'existence par le tore de Bohr : prédictions préenregistrées sur matériaux nouveaux ; (7) quasi-cristaux, dimensions ≥ 4, ordres de charge aléatoires. Nous ne présentons **pas** la règle des intervalles musicaux comme nouveauté (c'est le principe classique des deux exponentielles dominantes, et un test décisif a échoué) ; l'image des cordes est une explication.

## Projet clos (v3.22, 30 décembre 2026)

Le journal de labo est clos. La section « Closing the programme » / « Clôture du programme » des articles ([EN](paper/frustrated_optimization_programme.pdf), [FR](paper/optimisation_frustree_programme_fr.pdf)) trie les résultats par statut :
- **posés par Xav** : palier A pour les jalons Lean de Leech (LL-14) ; palier B (LL-21, par délégation) pour F18 (E1–E3), les inégalités Arb de F18b, F18c, F18e (leurs demi-plans restent au palier C) et les zéros de F22b ; palier B (LL-52, LL-56) pour les deux bornes de la pince σ*(NaCl) ∈ [1,855 ; 2,065], chacune sous ses appuis (borne haute : F33 et F32, palier B proposé). Chaque étage de la chaîne [2,065 ; +∞) a été revu par une autre famille (vérificateur et 4 bandes sur 21 feuille par feuille sur [2,065 ; 2,24], 5 bandes sur 5 feuille par feuille sur [2,24 ; 2,29], dominance à 2,29) ;
- **corrigé à la clôture** : le demi-plan de l'ordre en colonnes n'est pas continu ; les certificats couvrent 2,48 ≤ Re s ≤ 2,53 et Re s ≥ 2,531 seulement, l'intervalle (2,530 ; 2,531) n'est pas couvert (la dominance échoue jusqu'à 2,53078…) (V2 F33, D1) ;
- **proposé, non posé** : tout le reste (encadrement A3 de Leech, non-atteinte du σ* de Leech (PINCE-PA, palier C proposé), convergence CV1, bord des zéros de A₁²⁴ et A₂¹²…) ;
- **ouvert** : atteinte de σ*(NaCl), écart [1,855 ; 2,065], intervalle de l'ordre en colonnes ; l'estimation L7 (palier X, deuxième changement de signe de M₉) tournait encore à la clôture, son résultat sera consigné dans `RESULTS_LOG.md` tel quel.
- **relecture de la clôture** : agy (Gemini), accept_with_notes, dix constats appliqués (`program/release_reviews/v3.22.0_agy_REPORT.md`).

Aucun nouveau tour n'est lancé. Les relectures et réplications restent bienvenues (`VERIFICATION_REQUESTS.md`).

## Nouveau dans v3.21 (30 décembre 2026) : quatre vérifications d'une autre famille de modèles

Aucun résultat nouveau, aucun palier promu : ce sont des rapports de vérification d'agy (Gemini), fusionnés tels quels.

- **F33** (`experiments/F33_torus_cert/V2_agy/REPORT.md`) : les certificats de NaCl sur [2,24 ; 2,29] et de col sur [2,48 ; 2,53] revérifiés feuille par feuille par un vérificateur Arb écrit à neuf ; la dominance F32 refaite pour NaCl (2,29) et col (seuls ces deux matériaux). La borne σ*(NaCl) ≤ 2,065 n'a plus de maillon non vérifié. **D1 : pour col, trou non certifié (2,530 ; 2,53078…)** entre la dernière bande F33 et la dominance F32 ; le demi-plan de col n'est donc pas continu au-dessus de 2,48 (NaCl n'est pas touché). D2–D3 : l'ancien vérificateur F33 laisse passer deux mutants (M4, M8) ; D4 : il plante (IndexError) sur M7 au lieu d'un échec nommé ; les nombres ne changent pas (refaits ici). D5–D6 mineures, D7 déjà divulguée.
- **NIEMEIER-SUP**, VR-32 (`experiments/NIEMEIER_SUP/V2_agy/REPORT.md`) : les trois lemmes relus, les deux racines refaites en PARI/GP, accept_with_notes.
- **NIEMEIER-SUP**, antériorité VR-33 (`experiments/NIEMEIER_SUP/LIT_agy/REPORT.md`) : Z_N = Z_Leech + 24h·L(Δ) est connue ; le seuil 2730/691, la formule close de σ*, les valeurs 12,569… et 12,194… et la non-atteinte n'ont pas été trouvés, mais la méthode générale est connue (Bombieri–Ghosh, Righetti).
- **CP-193** (`program/retro_prs/cp193_readout_c23/verify_agy/REPORT.md`) : accept with corrections ; corrections pas encore appliquées.

## Nouveau dans v3.19 (29–30 décembre 2026) : la pince de σ*(NaCl) passe à [1,855 ; 2,065]

σ* est la borne des parties réelles des zéros de la somme de NaCl Z(s) = Σ (−1)^(x+y+z) (x²+y²+z²)^(−s). Depuis la v3.20 (30 déc.), la pince est aussi dans les articles (section « Going further » / « Aller plus loin »), les deux bornes au palier B (LL-52, LL-56).

- **Borne basse 1,855** (PB2 étage B, `experiments/PINCE/RESULT_PB2_B.md`) : zéro complexe certifié en Arb (Krawczyk) d'une série tordue ; avec le théorème B de Righetti (non formalisé), σ*(NaCl) ≥ 1,855. **Palier B posé par Xav** (LL-52). V2 agy : accept_with_notes.
- **Structure (P-C étage 0, `experiments/SIGMA_STAR_PC/RESULT_PC0.md`)** : par la relation de Hecke de r₃, Z = (produit eulérien sans zéro) × G, où G est une somme infinie de produits eulériens pondérés par des nombres de classes ; les zéros rebelles sont ceux de G. Zéros flottants (palier X) jusqu'à Re s = 1,934. Identité probablement classique (non revendiquée). V2 agy : accept_with_notes.
- **Borne haute 2,065** (P-C étage 1A, `experiments/SIGMA_STAR_PC/RESULT_PC1A.md`) : 21 bandes contiguës certifiées en Arb sans zéro pour 2,065 ≤ Re s ≤ 2,24 (troncature lisse de F42) ; avec F33 et F32, σ*(NaCl) ≤ 2,065 (contre 2,24). **Palier B posé par Xav le 30 déc. 2026** (LL-56) ; F33 revérifié feuille par feuille par agy (PR #94), d'où une chaîne [2,065 ; +∞) sans trou. V2 agy : accept_with_notes (certificats refaits par un vérificateur indépendant).

## Où s'arrêtent les zéros « rebelles » des cristaux chargés (résultats proposés, non vérifiés)

Pour une somme chargée Z(s) = Σ a(n) n^(−s) sur le réseau cubique, on borne par le haut l'abscisse σ_B au-delà de laquelle il n'y a plus de zéro. Tier **B proposé** (calcul Arb, bornes de queue) ; F33 et F32 pour NaCl et col ont été revus par une autre famille (agy, PR #94) ; les autres lignes n'ont **pas encore été relues par un vérificateur extérieur** ; ces lignes, d'où leur absence des articles (règle : seuls les résultats acceptés y entrent). Un vérificateur de la même famille de modèles a relu F32 (NaCl, pent2) et F30 : accept_with_notes.

| Ordre | zéro rebelle observé le plus à droite | demi-plan sans zéro, dominance (F32) | demi-plan sans zéro, tore de Bohr (F33) |
|---|---|---|---|
| NaCl | Re ≈ 1,77 | Re s ≥ 2,29 | **Re s ≥ 2,24** |
| col | Re ≈ 2,27 | Re s ≥ 2,531 | **2,48 ≤ Re s ≤ 2,53 et Re s ≥ 2,531** ((2,530 ; 2,531) non couvert ; la dominance échoue jusqu'à 2,53078…, V2 F33 D1) |
| blende, CsCl | 1,85 ; 2,01 | 2,2065 ; 2,363 | F34 : aucune bande certifiée (échec annoncé), dominance inchangée ; F42 (exploration f64, non certifiée) : CsCl sans zéro à σ = 2,315 en f64 avec le mode « lisse » |

Méthode F33 : le programme Rust `rust/frustopt/src/bin/torus.rs` (flottants, non fiable) propose un arbre de boîtes sur le tore des phases p^(−it) ; le vérificateur Arb `experiments/F33_torus_cert/E1/check_cert.py` recalcule tout (complétude de l'arbre en rationnels exacts, coefficients entiers exacts, queue Z³). L'écart entre le zéro observé et la borne reste ouvert : ce sont des bornes supérieures de σ_B, pas sa valeur. Premier essai : NaCl non certifié (marge de remplissage préenregistrée trop faible), corrigé par un addendum post hoc, signalé dans `experiments/F33_torus_cert/RESULT.md`. Aucune nouveauté revendiquée. Journal : [`RESULTS_LOG.md`](RESULTS_LOG.md).

## Nouveau dans v3.13 (19–20 décembre 2026, tout est proposé et non vérifié par une autre famille de modèles)

- **Comptes certifiés de zéros (principe de l'argument, modèles de Taylor, Arb).** NaCl chargé, t ≤ 11,1 T₂ : six zéros, tous dans les bandes préenregistrées (F37) ; ordre à cinq états pent2 : cinq zéros dans les bandes prédites (F39). Recensement hors échantillon de NaCl pour 11,1 < t/T₂ ≤ 16,1 **en cours** (F40, préenregistré, aucune fenêtre lue).
- **Lean 4 (`lean/Harmonic/`, axiomes standard seulement).** Σ r₃(n) n^(−σ) sommable pour σ > 3/2 ; les zéros d'une série de Dirichlet ayant un zéro dans son demi-plan de convergence absolue sont relativement denses ; comptage linéaire des zéros, minoration et majoration (Jensen) uniformes en hauteur ; χ₃ égal au caractère de Mathlib. Conséquence (F38) : une infinité de zéros pour NaCl, blende, CsCl, pent2, diamant (F41 : demi-plan de dominance 2,2065) et fluorite (vue depuis un Ca, conditionnelle à cette convention d'origine).
- **Exploration F42** : le mur de F34 (erreur de troncature égale au minimum sur le tore) cède en principe avec une somme principale sur tous les entiers lisses et une borne de second ordre ; CsCl sans zéro à σ = 2,315 en flottants seulement. Rien n'est revendiqué avant un préenregistrement et un vérificateur Arb adapté : [`experiments/F42_smooth_torus/EXPLORATION.md`](experiments/F42_smooth_torus/EXPLORATION.md).
- **Contributions extérieures** : vérification indépendante de WC4 et du conducteur 43 intégrée par le mainteneur d'un dépôt public de recherche arithmétique (PR #60, close avec crédit), puis rejeu propre des 35 vérificateurs Python de ce dépôt (PR #61, ouverte). Les limites signalées par le mainteneur sont notées dans [`RESULTS_LOG.md`](RESULTS_LOG.md).

## Zéros de Leech dans Re s > 12 : ce qui est connu, ce que nous ajoutons

La fonction zêta d'Epstein du réseau de Leech, ζ_Λ(s) = Σ |x|^{-2s}, a des zéros dans son
demi-plan de convergence absolue Re s > 12. **Ce n'est pas un résultat à nous** :

- **connu (théorème)** : Nakamura et Pańkowski démontrent qu'elle a une infinité de zéros dans
  Re s > 12 (*J. Math. Anal. Appl.* 433 (2016) 566–577, corollaire 1.6 ; ils nomment ζ(s; L24) et
  le demi-plan σ > 12) ;
- **connu (calcul)** : Proskurin (*Zap. Nauchn. Semin. POMI* 404 (2012) 214–221 ; *J. Math. Sci.*
  193 (2013) 124–128) a calculé 3,2 millions de zéros jusqu'à Im s ≤ 1 845 107, de parties réelles
  comprises entre 11,13 et 12,85, sans certificat et sans table de valeurs.

Ce que nous ajoutons, dans la limite de nos recherches (`literature/F4_revue.md`,
`literature/F4_VERIFY.md`) : des **certificats** pour des zéros explicites, par arithmétique
d'intervalles (bibliothèque Arb, principe de l'argument). Ce sont des calculs certifiés pour des
instances de méthodes connues, pas un théorème nouveau. Trois exemples :

| centre du carré (demi-côté 0,01) | nombre de zéros certifié |
|---|---|
| 12.38401494645 + 23.32995957481 i | 1 |
| 12.35043286231 + 38.41490865739 i | 1 |
| 12.22245643537 + 52.45043044130 i | 1 |

Par contraste, les zêtas de A2 et E8 sont des produits eulériens et n'ont pas de zéro dans
ce demi-plan (fait élémentaire). Ce contraste reste modeste :

- la revue F4 (zbMATH et suivi des citations, vérifiée par un second agent) a trouvé les deux sources ci-dessus, que la revue F1 (`literature/F1_revue.md`, arXiv seulement) avait manquées (voir `LL.md`, LL-13). Verdict de nouveauté recommandé : « partiellement connu » ; les corrections ont été décidées par le propriétaire du dépôt ;
- le phénomène est attendu pour une série de Dirichlet qui n'est pas un produit eulérien ;
- la recherche (grille, sans garantie d'exhaustivité) a couvert 12,1 ≤ Re s ≤ 13,5 et 0 < Im s ≤ 1000 : 51 zéros certifiés, centres des carrés de Re s = 12,0027 à 12,6964 (bord gauche du carré Arb le plus à droite : 12,68635… ; jusqu'à la v3.8 nous imprimions « Re ρ > 12,6864 », borne inférieure arrondie vers le haut, donc fausse pour ce carré — trouvé par la seconde certification, `LL.md`, LL-16 ; pour ce même zéro, le disque Lean M3′ donne Re s > 12,6961) (`certificate_1000.json`). Un argument classique de dominance du premier terme donne Re ρ < 13,412 pour tout zéro (valeur certifiée par Arb, relecture en attente : `certify_dominance.py`) ; la méthode est connue (par exemple Banks 2026, prop. 4.1), seule la valeur certifiée pour Leech est à nous ;
- l'encadrement certifié de sup Re ρ (voir l'article) applique la méthode de Bombieri–Ghosh (2011, th. 7) ; seul le calcul certifié est à nous.

Reproduire ces certificats : `python3 -I repro/numeric.py` (voir `REPRODUCE.md`) ; détail des scripts dans
`experiments/F1_leech_zeros/README.md`.

### Ce qui est formalisé en Lean 4

État au 17 décembre 2026. Tout ce qui suit est vérifié par le noyau Lean et par un second agent indépendant, puis
accepté en **tier A** par Xav (`LL.md`, LL-14). La version Zenodo v3.8.0, publiée avant cette décision, disait encore
« tier A proposé » et ne contenait ni M3′ ni F1 ; les articles v3.9 (Zenodo v3.9.0) les contiennent. Tous ces résultats concernent des mathématiques connues
(voir plus haut) ; ce qui est à nous, ce sont les preuves formelles et les certificats.

La série est Z(s) = Σ a(n) n^{-s}, où `leechCoeff n` = a(n) est défini par une formule en sommes de diviseurs σ₁₁, σ₅.

| Jalon | Énoncé Lean (fichier, théorème principal) | Vérification |
|---|---|---|
| M1 | a(1), a(2), a(3) = 0, 196560, 16773120 ; a(n) ≥ 0 ; ‖a(n)‖ ≤ 259·n¹¹ ; Z converge pour Re s > 12 ; Z(s) ≠ 0 pour Re s ≥ 14 (`LeechCoeff.lean`) | `lean/LEECH_M1_VERIFY.md` |
| M1b | 691·a(n) = 65520·(σ₁₁(n) − τ(n)), τ(n) coefficient de Δ dans Mathlib (`LeechTau.lean`, `leechCoeff_eq_sigma_sub_tau`) | `lean/LEECH_M1b_VERIFY.md` |
| M1c | Z(s) = (65520/691)(ζ(s)ζ(s−11) − L(Δ,s)) pour Re s > 12 (`LeechZeta.lean`, `leech_LSeries_eq_zeta_sub_tau`) | `lean/LEECH_M2e_VERIFY.md` |
| M2e | ‖τ(n)‖ ≤ (6/5)·n⁶, borne explicite de type Hecke (`LeechHecke.lean`, `norm_tau_le`) | `lean/LEECH_M2e_VERIFY.md` |
| M2b | Z(s) ≠ 0 pour Re s ≥ 27/2 (`LeechM2b.lean`) | `lean/LEECH_M1b_VERIFY.md` |
| **M2d** | Z(s) ≠ 0 pour Re s ≥ 13,412 = 3353/250 (`LeechM2d.lean`, `leech_LSeries_ne_zero_of_3353_div_250_le_re`) ; certificat en un point réel, vérifié par `decide +kernel` | `lean/LEECH_M2D_VERIFY.md` |
| R1–R3 | encadrements rationnels de exp, log, n^{-s} ; Euler–Maclaurin explicite pour ζ ; existence d'un zéro dans un disque (`LeechEncl.lean`, `LeechEM.lean`, `LeechZeroExist.lean`) | `lean/LEECH_M3_VERIFY.md` |
| **M3** | un zéro avec 12,384 < Re s < 12,385 et 23,3299 < Im s < 23,3300, la série convergeant en ce point (`LeechZero1.lean`, `leech_LSeries_has_zero_beyond_abscissa`) | `lean/LEECH_M3_ZERO_VERIFY.md` |
| **M3′** | les 51 zéros de la liste calculée, forme « disques » : 51 disques fermés deux à deux disjoints, chacun contenant exactement un zéro, la série convergeant en ce point, tous avec Re s > 12 (`LeechZeros51.lean`, `boxes_zero`, `leech_LSeries_zeros_M3p`) ; l'un d'eux vérifie 12,6961 < Re s < 12,6966 et 875,0110 < Im s < 875,0115, donc Re s > 12,6864 (`leech_LSeries_zero_F6`) | `lean/LEECH_M3P_VERIFY.md` |
| **M4** | une infinité de zéros : pour tout T et tout δ > 0, un zéro avec Im s > T et 12,384 − δ < Re s < 12,385 + δ ; l'ensemble des zéros de la bande 12,383 < Re s < 12,386 est infini (`LeechM4.lean`, `leech_LSeries_zeros_near_M3_unbounded`, `leech_LSeries_zeros_infinite`). Preuve par presque-périodicité de Bohr (1922) et zéros isolés, sans calcul numérique | `lean/LEECH_M4_VERIFY.md` |
| **F1** | les énoncés figés de `LeechZeros.lean` (F1.0, F1.1, F1.2), avec `a := leechCoeff` (décision de Xav du 17 décembre 2026) : corollaires de M1, M3 et M4 | `lean/LEECH_F1_VERIFY.md` |
| **M5** | a(m) = nombre de vecteurs de norme 2m du réseau de Leech (m ≥ 1), et M3 reformulé pour ces comptages (`lean-m5/LeechM5/Bridge.lean`, `BridgeZero.lean`), via la bibliothèque TauCeti | `lean-m5/BRIDGE_VERIFY.md` |

Contrôle global : `lean/LEECH_KERNEL_REPLAY.md` (relecture par `leanchecker` des 10 modules Leech et du pont M5 :
12/12 réussis ; empreintes sha256 des `.olean` ; union des axiomes de toutes les constantes = `propext`,
`Classical.choice`, `Quot.sound`). Les 27 fichiers de M3′ sont venus après : `leanchecker` 27/27 réussis, axiomes
contrôlés théorème par théorème (`lean/LEECH_M3P_VERIFY.md`).

**Ce qu'il faut croire** (base de confiance) :

- le noyau de Lean 4 et les trois axiomes standard ; Mathlib (épinglée, voir plus bas) ;
- les **énoncés** : le noyau vérifie les preuves, pas que les énoncés disent ce qu'on croit. Chaque fichier
  `*_VERIFY.md` contient la relecture des énoncés par le vérificateur, avec leur forme `pp.all` quand c'est utile ;
- pour M5 seulement : que la **définition** `TauCeti.leechLattice` (code de Golay, construction B) soit bien le
  réseau de Leech. TauCeti est une bibliothèque tierce **écrite par une IA**. Le vérificateur l'a recalculée
  (poids du code de Golay 1, 759, 2576, 759, 1 ; déterminant 1 ; 196560 vecteurs de norme 4) et a réduit la
  question à une vingtaine de lignes, en tête de `lean-m5/verify/Ground.lean`, que Xav a relues et acceptées le
  17 décembre 2026.

**Limites.**

- Les énoncés figés de `lean/FrustratedOptimality/LeechZeros.lean` sont prouvés depuis le 17 décembre 2026, avec
  `a := leechCoeff` (ligne F1 du tableau), par décision de Xav : ils portent désormais sur cette série explicite.
- M3′ ne dit pas que la liste est complète (d'autres zéros peuvent exister sous la hauteur 985), ne prouve pas la
  forme « un zéro exactement par carré » des certificats Arb, et ne donne pas de borne supérieure sur Re s.
- M4 ne compte pas les zéros jusqu'à la hauteur T et ne donne pas leurs hauteurs (elles sont astronomiques).
- `lake build` compile les modules Leech jusqu'à M4, mais pas M2b ni M3′, que la racine n'importe pas ; `repro/lean.sh m3p`
  compile tout. La racine contient aussi des énoncés **non démontrés** (`sorry`) sans rapport avec le tableau, dans
  `LadderE1.lean` et `D5D6Uniqueness.lean`.
- Le paquet `lean-m5/` n'a jamais été construit à partir d'un téléchargement neuf de ses dépendances.
- Les prouveurs automatiques hébergés que nous avons testés (DeepSeek-Prover, Goedel-Prover, JEPA-LeanLM)
  n'ont fourni aucune preuve utilisée ici (`lean/LEECH_M4_SCOUT.md`). Toutes les preuves ont été écrites par des
  agents Claude et vérifiées par le noyau.

### Protocole de rigueur

Règles complètes dans `AGENTS.md`. Pour chaque jalon :

1. **Essai numérique d'abord** (Arb, python-flint) : marge et budget d'erreur écrits avant toute preuve
   (`lean/LEECH_M2D_BUDGET.md`, `lean/LEECH_M4_BUDGET.md`, `lean/leech_m3_zero_dryrun.py`), avec un critère d'arrêt.
2. **Producteur ≠ vérificateur.** Le producteur écrit la preuve et un journal (`*_LOG.md`) ; un second agent, qui
   n'a rien écrit, refait tout depuis un **clone neuf** avec des `.olean` neufs et rédige `*_VERIFY.md`.
3. Le vérificateur contrôle : compilation sans erreur ; `#print axioms` limité à `propext`, `Classical.choice`,
   `Quot.sound` ; absence de `sorry`, `native_decide`, `axiom`, `opaque`, `unsafe`, `implemented_by` ; relecture
   des énoncés ; **recalcul numérique indépendant** avec son propre code ; **mutants** (énoncés faussés qui doivent
   échouer, par exemple un seuil déplacé ou une constante modifiée) et un témoin qui doit passer.
4. **Tiers** : [A] Lean, [B] Arb, [C] preuve à la main, [L] cité, [X] calcul flottant. Un agent ne promeut jamais
   lui-même un tier ; il écrit « proposé ». Les promotions, les changements de sens d'un énoncé figé, les versions
   et les DOI sont des décisions humaines.
5. Commits petits, un jalon par commit, message `E<id>: <énoncé> — <tier>`, sortie de `#print axioms` collée
   dans le message.

### Reproduire

Guide complet, avec ce que chaque contrôle prouve et ne prouve pas : [`REPRODUCE.md`](REPRODUCE.md).

| Niveau | Ce qui est contrôlé | Commande | Durée (2 cœurs) |
|---|---|---|---|
| 0 | fichiers intacts | `sha256sum -c --quiet SHA256SUMS` | secondes |
| 1 | certificats numériques (Arb) | `python3 -I repro/numeric.py` | 5 min |
| 2 | preuves Lean M1 à M4 et F1 | `repro/lean.sh` | 15 min + téléchargement |
| 3 | les mêmes, plus les 51 zéros (M3′) | `repro/lean.sh m3p` | 3 h 30 |

`SHA256SUMS` décrit le commit qui l'a modifié en dernier : `git checkout $(git log -1 --format=%H -- SHA256SUMS)` avant de
vérifier. Une empreinte montre qu'un fichier est intact, pas qu'il est juste ; ce sont les niveaux 1 à 3 qui testent
le contenu.

**Versions épinglées.** `lean/` : Lean `v4.34.0-rc2`, Mathlib `85e3a25e006c35636f0e53b0e9296caca2685bc0`, autres
dépendances dans `lean/lake-manifest.json`. `lean-m5/` : Lean `v4.36.0`, TauCeti
`d91980bdc255e6e50506be147ad9bcb88eb9fcc0`, Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`. Python :
`repro/requirements.lock`, avec empreintes.

**Paquet M5.** Non couvert par ces scripts, voir `lean-m5/README.md` : la construction utilisée part d'une copie déjà
compilée de TauCeti, dans un bac à sable sans réseau ni accès au répertoire personnel (TauCeti est du code tiers).
Compter environ 45 minutes pour compiler les 255 modules TauCeti nécessaires sur deux cœurs, après le téléchargement du
cache Mathlib (7,4 Go).

**Autres contrôles.** `lean/leech_m2d_budget.py` et `lean/leech_m4_budget.py` redonnent les marges citées dans les
budgets. `lean/lc_leech.sh` est la route de compilation des producteurs, sans `lake`, avec des chemins propres à la
machine du projet.

**Seconde certification sur une autre machine et un autre outil** (17–18 déc. 2026, commit `1da4783`) : Google Antigravity
(Gemini, red team indépendant, clone neuf sur Linux 6.18.65 / 4× Intel Xeon) a reproduit les niveaux 0, 1, 2 et **3
complet** (**39/39 modules Lean** recompilés de zéro, axiomes **17/17**, **`leanchecker` 39/39**, **39/39 `.olean`
identiques au bit près**, 2 h 39), ainsi que les certificats d'optimisation frustrée (`rust/frustopt` `phi3` et `s1`,
contrôles `cert2.py`), et a consigné 4 défauts de harnais/documentation
(`repro/RED_TEAM_REPORT_2026-12-17_ANTIGRAVITY.md`, `LL.md`, LL-16). **Pas encore reproduit par une personne extérieure
au projet.** Si vous essayez, dites-nous le résultat, réussite ou échec (issue ; la fin de `REPRODUCE.md` dit quoi
joindre).

Article : `paper/frustrated_optimization_programme.pdf` (EN) et `paper/optimisation_frustree_programme_fr.pdf` (FR). Le premier brouillon `paper/frustrated_optimality.pdf` est périmé : sa remarque sur la nouveauté précède la revue F4.

## Ce qui n'est pas établi

- **Lean** : les jalons Leech du tableau, y compris les énoncés figés F1 de `LeechZeros.lean`, sont en tier A depuis le
  17 décembre 2026 (`LL.md`, LL-14). Restent hors de Lean : la complétude de la liste des 51 zéros, la forme « un zéro
  par carré », et l'encadrement fin de sup Re ρ (F8, tier B).
- **D5, D6** (zéros des énergies de A2 et E8) dépendent de RH/GRH, importées de l'archive
  Lean d'Alpöge–Claude (20 novembre 2026). Elle n'est pas relue par des pairs et elle est
  discutée : une critique de Nielsen la conteste, un audit indépendant
  ([arXiv:2611.37492](https://arxiv.org/abs/2611.37492)) répond à cette objection précise sans
  certifier la preuve. Nous n'avons pas compilé l'archive.
- **U2** (unicité de A2 parmi les configurations périodiques) n'est **pas un résultat à nous** :
  Faulhuber et Petersen l'ont publié en prépublication
  ([arXiv:2611.06278](https://arxiv.org/abs/2611.06278)), à partir de la preuve d'OpenAI.
- **U4** et la conjecture sur l'indice de frustration sont des conjectures.
- **Scripts de contrôle** : la seconde certification a trouvé quatre défauts (LL-16). D1 (borne 12,6864 arrondie vers le
  haut) est corrigé dans le texte (README, articles v3.9) ; les scripts `certify_1000.py`/`certify_Z.py` impriment encore
  l'arrondi fautif. D2 et D3 (`repro/numeric.py`, `repro/lean.sh` et `check_axioms.py` laissaient passer des falsifications
  plantées) ont un correctif fusionné (PR #5, `repro/test_controls.py` 30/30), mais `repro/lean.sh` n'a pas été rejoué
  depuis. D4 (workflow `lean.yml` documenté mais absent) reste à corriger : un PASS de ces scripts ne vaut que ce que
  valent leurs contrôles.
- **Rondes du 18 décembre 2026 (v3.10).** Tiers décidés le soir même, par délégation explicite de Xav (`LL.md`, LL-21) :
  F18 E1–E3 en **B** ; pour F18b/c/e, les inégalités Arb en **B** et les demi-plans sans zéro en **C** ; les trois zéros
  de F22b en **B** ; F20 et F21 sans tier. Chacune est préenregistrée (tag `prereg/…`) et relue par un
  second agent **de la même famille de modèles** : c'est un premier filtre, pas un audit indépendant. La vérification
  par une autre famille de modèles (agy / Gemini) reste due ; son quota était épuisé ce jour-là.
  - **F18b–F18e** (`experiments/F18_beyond_lattices/`), fonction zêta hors réseau ½(1+3·5^−s)ζ(s)+½L(s,(·/5)) : aucun zéro
    avec Re s ≥ 1,1323, si les preuves à la main sont acceptées (tier C). Les valeurs numériques sont certifiées en Arb.
    Le noyau logique des critères est compilé en Lean (`lean/ArgCriterion.lean`, axiomes standard), mais pas la
    factorisation ni les bornes terme à terme. Le critère de l'argument seul s'arrête à 1,1325 ; la fonction support ne
    peut pas descendre sous ≈ 1,13224 (flottant). F18d a réfuté ses deux hypothèses, à cause d'une grille de directions
    placée du mauvais côté (LL-20).
  - **F22b** (`experiments/F22b_crystal_zeros/`) : trois zéros des sommes de réseau de NaCl chargé et du diamant, à droite
    de l'abscisse 3/2, sont certifiés par Rouché par une voie indépendante (constantes thêta). Constante de Madelung de
    NaCl à 3,6e-26.
  - **F20** (`experiments/F20_mcc_robustness/`), robustesse de la phase m.c.c. sous une troisième échelle : aux points
    des grilles certifiées, il existe une fenêtre où m.c.c. est métastable avant d'être déstabilisée. Ce n'est qu'une
    propriété des points calculés : elle tombe pour a ≳ 48,33, et rien n'est dit entre les points.
  - **F21, F21c** (`experiments/F21_niemeier/`) : bornes sur sup Re ρ des zêtas de Niemeier, cohérentes avec le résultat
    H1 de l'article mais plus faibles que lui (H1 encadre déjà ces valeurs à 2e-5). Ce sont des recoupements, pas des
    bornes nouvelles.
- **Ajouts du 18-19 décembre (v3.11), sans tier ; premier filtre de même famille, contrôle inter-familles (agy) dû.**
  - **F22c** (`experiments/F22c_crystals_why/`) : premiers zéros de la blende (1,76173161316177 + 12,3044394673752 i) et de CsCl
    (1,85488414074901 + 45,3097119638443 i) certifiés par Rouché en Arb (`PREREG_CERT.md`, addendum 1, `VERIFY_cert.md`). Le premier essai
    avait une borne de queue fausse pour ZnS et un majorant qui n'était pas Z³ (trouvé par le vérificateur, corrigé, relancé : mêmes zéros).
    Les autres zéros des balayages (NaCl 10, ZnS 13, CsCl 7 sous t = 200) sont en flottant (tier X).
  - **F27** (`experiments/F27_fibonacci_chain/`) : zéro de la chaîne de Fibonacci (F6, 1,0116433785 + 2892,3989984 i) recertifié à
    l'identique, fonction confrontée à une construction directe ; la borne de queue |E| ≤ 3 et la chaîne ne sont pas redérivées.
  - **`rust/zetascan`** : balayage de zéros de fonctions zêta de cristaux, 3 tests (`cargo test --release`).
  - **`lean/ArgBound/`** : `OnePrime`, `Criterion`, `TailInt`, `Q5`, compilés (rc 0, axiomes standard). `Q5.lean` prouve que
    ½(1+3·5^−s)ζ(s)+½L(s,χ5) ≠ 0 pour Re s > 1 sous une hypothèse `hA` en arcsin sur les premiers inertes. **Corrigé le 20 déc. (R9)** : `hA` n'est PAS l'inégalité certifiée par F18 (F18 certifie la version en arctan, plus faible) ; `hA` est fausse aux seuils de F18 et ne tient qu'à partir de Re s ≈ 1,1504. Le théorème est juste, mais ne s'applique pas aux demi-plans de F18. **Réparé en partie le même jour** : `q5_ne_zero_arctan` (même fichier) prouve la conclusion sous l'inégalité en arctan (A(σ) < π), celle de F18b ; elle tient exactement à partir de σ ≈ 1,13568, donc couvre Re s ≥ 1,136 mais **pas** les seuils de F18c (1,133) ni de F18e (1,1323), qui reposent sur d'autres bornes non formalisées (R10, trouvé par le vérificateur Gemini le 21 déc.), avec le lemme |Im(Log(1−w) − Log(1+w))| ≤ 2 arctan|w| ; compilé hors lake (rc 0, axiomes standard), recompilation par `lean_certify.sh` en file. La queue sur les
    nombres premiers et le format de certificat restent à faire.
- **Une notion harmonique de la matière (19 déc., v3.12), sans tier ; premier filtre de même famille, contrôle inter-familles dû.** Fiche
  d'explication par les cordes, la hauteur (logarithme d'une fréquence), les battements et l'harmonie : `experiments/F28_harmonie_octave/README.md`.
  - **Lean 4** `lean/Harmonic/TwoLayer.lean` (12 théorèmes, rc 0, axiomes standard) : zéros exacts d'un jouet à deux partiels (σ₀ + 2πik/log(n₂/n₁), demi-battement si
    même signe), facteur local 1 − p^(1−s) (harmoniques de p sur Re s = 1), octave + quinte, comma pythagoricien, incommensurabilité de 2π/log 2 et 2π/log 3, premières couches du
    sel comptées par le noyau. Le jouet donne l'espacement, pas la partie réelle ni l'existence des zéros du vrai ζ.
  - **F28** : documents Harmonie 1 à 3 reçus et intégrés sans modification ; rejeu et revue (le `analyse.py` livré teste la phase, p ≈ 0,02, plus faible que les p annoncés ; avec le test
    de la distance, p ≈ 1e-7 sur sel + CsCl, 12 zéros sur 13 à moins de 0,1 de k·2π/log 2). Les cinq zéros certifiés (sel, blende, CsCl, diamant ×2) sont à moins de 0,08 de la grille
    des deux premières couches (lecture a posteriori).
  - **F29** (préenregistré, tag `prereg/F29`, t ∈ [150, 400]) : la règle « deux premières couches, décalage ½ si même signe » tient pour le sel et pour un ordre à cinq états (48 zéros, p ≈ 2e-7), l'absence
    de zéros de deux autres ordres tient dans sa fenêtre ; le test décisif sur un ordre en colonnes **échoue**. `VERIFY.md` : accept_with_notes (fenêtre σ corrigée).
- **Autres travaux, sans tier** : revue de littérature Q4–Q6 (`experiments/LIT_REVIEW_2026-12/PHYSICS.md`) ;
  préenregistrement F19 non exécuté ; contribution externe au dépôt des chtoucas absolus de JoseBrox (PR #60, fermée sans fusion le 19 déc. 2026 : contrôles numériques repris par le mainteneur avec crédit, énoncé Lean jugé arithmétique seulement,
  non fusionnée).

Les erreurs trouvées en route sont consignées dans `LL.md`. Corrections et objections
bienvenues (issues).

## Structure

| Chemin | Contenu |
|---|---|
| `AGENTS.md` | règles communes aux agents (tiers, énoncés figés, producteur ≠ vérificateur) |
| `CLAUDE.md`, `GEMINI.md`, `.agent/rules/` | points d'entrée Claude Code, Gemini CLI, Antigravity |
| `program.md` | boucle autoresearch, échelons, budget |
| `RESEARCH_DIRECTIONS.md` | pistes et statut |
| `program/FRONTIER_DIRECTIONS_2026-12.md` | 38 pistes Tier C (32 initiales + 6 ajoutées le 18 déc. 2026 : Leech, optimalité frustrée, Möbius, formalisation/chtoucas/Epstein, ponts physique ; statut vague 1 et vague 2) |
| `literature/WATCH_2026-12-18_ALPOGE_SCHOLZE_EPSTEIN.md` | veille du 18 déc. 2026 (Alpöge–Sutherland, Scholze, ULAM.AI, OpenAI ERH/`abc`/Schanuel, Colbrook et prépublications Epstein, correctif `D1`–`D4` en attente) |
| `literature/NOTE_2026-12-18_ULAM_SHTUKAS_SPEC_Z.md` | lecture critique `[T]` de *Shtukas over Spec Z* (Ulam.AI, 15 déc. 2026, 60 pp.), grille `Ladder.E2`, audits `JoseBrox` et script `check_ulam_shtuka_props.py` |
| `LL.md` | journal des erreurs et corrections |
| `REPRODUCE.md`, `repro/`, `SHA256SUMS` | guide, scripts et empreintes pour tout revérifier |
| `experiments/F1_leech_zeros/` | recherche, double vérification, certificat |
| `lean/`, `lean-m5/` | preuves Lean 4 et énoncés cibles ; pont vers le réseau de Leech (M5) |
| `paper/` | articles (XeLaTeX) et démonstration à la main |
| `experiments/F9_frontier/H1/`, `experiments/NIEMEIER_SUP/` | zéros des 24 réseaux de Niemeier ; partie en Lean dans le dépôt voisin [Ramanujan, `lean-niemeier`](https://github.com/xaviercallens/SocrateAI-Scientific-Agora-RamanujanNeuroSymbolic/tree/main/dualscale/lean-niemeier) |

Travail mené avec l'aide de Claude (Anthropic), avec une seconde certification et un audit red team indépendants par
Google Antigravity (Gemini) sur une autre machine au commit `1da4783`
(`repro/RED_TEAM_REPORT_2026-12-17_ANTIGRAVITY.md`). Les vérifications indépendantes par des personnes extérieures au
projet restent à faire.
