# SocrateAI-Scientific-FrustratedOptimality

DOI (toutes versions) : [10.5281/zenodo.25205382](https://doi.org/10.5281/zenodo.25205382) — v3.8.0 : [10.5281/zenodo.25309097](https://doi.org/10.5281/zenodo.25309097) — v3.7.0 : [10.5281/zenodo.25291259](https://doi.org/10.5281/zenodo.25291259) — v3.6.0 : [10.5281/zenodo.25276092](https://doi.org/10.5281/zenodo.25276092)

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
- la recherche (grille, sans garantie d'exhaustivité) a couvert 12,1 ≤ Re s ≤ 13,5 et 0 < Im s ≤ 1000 : 51 zéros certifiés, centres des carrés de Re s = 12,0027 à 12,6964 (borne certifiée pour le plus à droite : Re ρ > 12,6864) (`certificate_1000.json`). Un argument classique de dominance du premier terme donne Re ρ < 13,412 pour tout zéro (valeur certifiée par Arb, relecture en attente : `certify_dominance.py`) ; la méthode est connue (par exemple Banks 2026, prop. 4.1 ; Nakamura 2022, lemme 2.9), seule la valeur certifiée pour Leech est à nous ;
- l'encadrement certifié de sup Re ρ (voir l'article) applique la méthode de Bombieri–Ghosh (2011, th. 7) ; seul le calcul certifié est à nous.

Reproduire : voir `experiments/F1_leech_zeros/README.md` (environ 10 minutes sur deux cœurs).

### Ce qui est formalisé en Lean 4

État au 17 décembre 2026 (v3.8.0). Tout ce qui suit
est **tier A proposé, en attente de revue** : vérifié par le noyau Lean et par un second agent indépendant, mais
aucun tier n'est encore accepté par un humain. Tous ces résultats concernent des mathématiques connues (voir plus
haut) ; ce qui est à nous, ce sont les preuves formelles et les certificats.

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

**Tier.** Le 17 décembre 2026, Xav a accepté en tier A tous les jalons du tableau (M1 à M5, R1–R3, M3′), chacun après
la vérification indépendante citée (`LL.md`, LL-14).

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
- `FrustratedOptimality.lean` importe `LeechZeros`, donc `lake build` compile maintenant aussi les modules Leech jusqu'à
  M4 (environ 7 minutes, environ 7 Go). M3′ (`LeechZeros51`) n'est pas importé par la racine.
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

**Versions épinglées.** Dépôt principal `lean/` : Lean `v4.34.0-rc2` (`lean/lean-toolchain`), Mathlib
`85e3a25e006c35636f0e53b0e9296caca2685bc0` (`lean/lakefile.lean`). Paquet `lean-m5/` : Lean `v4.36.0`,
TauCeti `d91980bdc255e6e50506be147ad9bcb88eb9fcc0`, Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`.

**Route utilisée** (testée, chemins propres à la machine du projet, à adapter en tête du script) :
`lean/lc_leech.sh` compile un fichier avec le `lean` de la version épinglée et les `.olean` de Mathlib déjà
construits, un fichier à la fois, dans l'ordre des imports :

    cd lean
    for M in LeechCoeff LeechTau LeechM2b LeechZeta LeechHecke LeechZeroExist LeechEM LeechEncl LeechZero1 LeechM2d LeechM4; do
      ./lc_leech.sh FrustratedOptimality/$M.lean FrustratedOptimality.$M || break
    done

Pour compiler un clone neuf : `ROOT=<clone>/lean ./lc_leech.sh …`. Durée totale : environ 7 minutes sur deux
cœurs ; LeechZero1 est le plus long (environ 2 minutes). Mémoire : environ 7 Go par compilation.

Pour M3′, ensuite, dans cet ordre (environ 1 h 30 sur cette machine, 6 minutes au plus par fichier, jusqu'à environ
10,5 Go de mémoire ; un seul fichier à la fois ; `VMEM_KB` relève la limite de mémoire virtuelle du script) :

    for M in LeechZeroGen LeechZeroGen2 LeechTau170 LeechZeroGen3 \
             LeechZeros51_{A,B,C,D,E,F,G,H,I,J,M} LeechZeros51_Z{17,30,41,42,43,44,46,47,48,49,50} LeechZeros51; do
      VMEM_KB=40000000 ./lc_leech.sh FrustratedOptimality/$M.lean FrustratedOptimality.$M || break
    done

**Route standard** (non testée telle quelle) : dans `lean/`, `lake exe cache get` puis
`lake env lean FrustratedOptimality/LeechM4.lean` (et de même pour chaque module, dans l'ordre ci-dessus).

**Contrôles à refaire.** Dans un fichier qui importe le module : `#print axioms <théorème>` doit afficher
seulement `[propext, Classical.choice, Quot.sound]`. Relecture par le noyau : `leanchecker -v
FrustratedOptimality.<Module>` avec le `leanchecker` de la même version (mettre son `bin/` en tête du `PATH`,
voir `lean/LEECH_KERNEL_REPLAY.md`). Comparer les empreintes sha256 n'a de sens qu'avec la même version de Lean et
de Mathlib.

**Contrôles numériques.** `lean/leech_m2d_budget.py` et `lean/leech_m4_budget.py` (python-flint) redonnent les
marges citées dans les budgets ; les vérificateurs ont aussi leurs propres scripts, cités dans chaque `*_VERIFY.md`.

**Paquet M5.** Voir `lean-m5/README.md` : la construction utilisée se fait sans réseau à partir d'une copie déjà
compilée de TauCeti, dans un bac à sable sans réseau ni accès au répertoire personnel (TauCeti est du code tiers).
Compter environ 45 minutes pour compiler les 255 modules TauCeti nécessaires sur deux cœurs, après le
téléchargement du cache Mathlib (7,4 Go).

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

Les erreurs trouvées en route sont consignées dans `LL.md`. Corrections et objections
bienvenues (issues).

## Structure

| Chemin | Contenu |
|---|---|
| `AGENTS.md` | règles communes aux agents (tiers, énoncés figés, producteur ≠ vérificateur) |
| `CLAUDE.md`, `GEMINI.md`, `.agent/rules/` | points d'entrée Claude Code, Gemini CLI, Antigravity |
| `program.md` | boucle autoresearch, échelons, budget |
| `RESEARCH_DIRECTIONS.md` | pistes et statut |
| `LL.md` | journal des erreurs et corrections |
| `experiments/F1_leech_zeros/` | recherche, double vérification, certificat |
| `lean/` | preuves Lean 4 et énoncés cibles |
| `paper/` | brouillon d'article (XeLaTeX) |

Travail mené avec l'aide de Claude (Anthropic). Les vérifications indépendantes par
d'autres personnes ou d'autres modèles restent à faire.
