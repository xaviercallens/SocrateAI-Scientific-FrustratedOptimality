# VERIFICATION_REQUESTS.md — ce que nous demandons aux relecteurs (humains et agents) et comment

Nous cherchons des **relecteurs indépendants** : mathématiciens, spécialistes de Lean 4/Mathlib, de calcul certifié (Arb), de sommes de réseau et séries de Dirichlet, et agents d'une **autre famille de modèles** que le producteur (Claude). Aucun résultat du dépôt n'a été relu par des pairs. Un échec que vous trouvez est un résultat : nous le consignons (`LL.md`, `RESULTS_LOG.md`) et retirons ce qui tombe.

## Comment répondre
1. Clone neuf au tag indiqué (`git clone … && git checkout <tag>`), sans lire les `RESULT.md` avant d'avoir refait le calcul quand c'est possible.
2. Rejouez la commande, comparez aux nombres, essayez de **réfuter** : mutants (énoncé ou constante faussés qui doivent échouer), recalcul avec votre propre code, relecture des énoncés Lean (un énoncé plus faible que son nom est un défaut), recherche du résultat dans la littérature (LL-20 §4).
3. Écrivez `VERIFY_<id>_<vous>.md` : verdict `accept` / `accept_with_notes` / `reject`, commandes, sorties, défauts classés par gravité, et ce que vous n'avez **pas** vérifié. Envoyez-le par pull request (ce fichier seul) ou issue.
4. Vous ne posez jamais de tier ; vous écrivez « proposé ». Les tiers sont une décision humaine (`AGENTS.md`).
Autres familles de modèles (Gemini, GPT, Mistral, …) : même procédure, sur une autre machine si possible ; indiquez modèle, version, date. Le brief prêt à l'emploi pour un agent est la section « Brief » en bas.

## Demandes ouvertes (état au 19 déc. 2026)
| ID | À vérifier | Tag / chemin | Commande | Attendu | V1 | V2 |
|---|---|---|---|---|---|---|
| VR-01 | Lean : 7 fichiers, axiomes standard, énoncés | `lean/CERTIFICATION.md` | `bash repro/lean_certify.sh` | `ALL OK` | partielle | **due** |
| VR-02 | Q5 : `q5_ne_zero` dit-il ce que le README dit (hypothèse arcsin seule) ? | `lean/ArgBound/Q5.lean` | idem | — | non | **faite 20 déc. : reject (R9)** |
| VR-03 | F22c-cert : zéros de la blende et de CsCl | `prereg/F22c-cert-a1` | `experiments/F22c_crystals_why/E1/CMD.txt` | 1,76173161316177 + 12,3044394673752 i ; 1,85488414074901 + 45,3097119638443 i | oui | **due** |
| VR-04 | F30 : quatre zéros de `pent2` | `prereg/F30` | `experiments/F30_pent2_cert/E1/CMD.txt` | t = 3,8895 ; 13,2362 ; 14,9742 ; 21,2567 | **due** | **faite 20 déc. : accept_with_notes** |
| VR-05 | F29 : test hors échantillon | `prereg/F29` | `experiments/F29_harmonic_holdout/PREREG.md` | voir `RESULT.md` | oui | **due** |
| VR-06 | F18b–e : demi-plan sans zéro Re s ≥ 1,1323 | `prereg/F18-*` | `experiments/F18_beyond_lattices/` | voir `VERIFY_*.md` | oui | **due** |
| VR-07 | Revue bibliographique : les items « U » et « S » (non lus en texte intégral) | `experiments/LIT_REVIEW_2026-12/HARMONIC.md` | lecture | statut de chaque référence | non | humain bienvenu |
| VR-08 | La factorisation du damier et du triangulaire contre Borwein et al. | `lean/Harmonic/` | lecture | identités classiques | non | humain bienvenu |
| VR-09 | F33 : demi-plans zéro-libres du tore de Bohr (NaCl Re s ≥ 2,24 ; col Re s ≥ 2,48) | `prereg/F33-a1` | `experiments/F33_torus_cert/E1/CMD.txt` | tous les contrôles passent ; strips certifiés | non | **due** |
| VR-10 | F37 : comptes de zéros de NaCl par principe de l'argument (t ≤ 3,1·T₂ ; extension t ≤ 11,1·T₂ en cours) | `prereg/F37p`, `prereg/F37e` | `experiments/F37_harmonic_localisation/E1/run_all.sh` | B₁ = 1, autres rectangles 0 | non | **due** |
| VR-11 | F38 / `Harmonic.InfiniteZeros` : infinité de zéros (hypothèses explicites : sommabilité de r₃, zéro certifié, point w) | `prereg/F38` | `bash repro/lean_certify.sh` | `ALL OK` | non | **due** |
| VR-12 | `Harmonic.Checkerboard`, `Harmonic.Triangular` : factorisations sous hypothèses de Jacobi et d'Eisenstein | `lean/Harmonic/` | idem | `ALL OK` | non | **faite 20 déc. : accept_with_notes** |
| VR-13 | F34 : résultat négatif (CsCl, blende) — relire la cause (marge de queue ≈ minimum du tore) | `prereg/F34-a1` | `experiments/F34_ionic_cert/E1/run2.sh` | aucune bande certifiée | non | souhaitée |
| VR-14 | Z0 : identité D = −20, borne sans zéro Re s ≥ 1,05, lecture des énoncés (Dedekind contre Epstein) | `prereg/Z0` | `python3 experiments/Z0_dedekind_vs_epstein/z0c.py` (19 min) | `RESULT_Z0c.json` (un diagnostic flottant peut différer à 1e-15) | rejeu | **due** |
| VR-15 | Z0-d : 35 zéros hors droite de Z_{x²+5y²} ; critère d'enroulement ; re-certification | `prereg/Z0d` | `z0d.py` puis `rejeu/z0d_recert.py RESULT_Z0d.json` | 30 certifiés (lot), 35 sur 35 (rejeu) | rejeu | **due** |
| VR-16 | N1 : les 24 ordres \|Aut\| contre Conway–Sloane, table 16.1 (édition et page à noter) | `prereg/N1` | `n1.py --a1` | masse exacte ; **table non lue dans le livre** | rejeu | **due ; humain nécessaire** |
| VR-17 | N2 : σ_dom(h) et son recoupement avec F21 (U(h)) ; lecture du verdict N2-c | `prereg/N2` | `n2.py`, `n2_nonvac.py` (numpy et python-flint) | JSON identiques ; table de `rejeu/REJEU.md` | rejeu | **due** |
| VR-18 | N3 : 18 zéros certifiés les plus à droite trouvés (t ≤ 1000), complétude de la fenêtre, comptes de changements de signe | `prereg/N3` | voir `experiments/N3_rightmost_zero/RESULT.md` (rejeu) | Spearman −0,9876 ; 3 617 / 311 | non | **due** |
| VR-19 | L1 : six théorèmes de `lean/Harmonic/TwoShell.lean` (adéquation, mutants) et table des 315 paires (numéros VR-14 à VR-18 pris sur les branches Z0-N2-rejeu et N3) | `prereg/L1` | `python3 -I experiments/L1_two_shell_radius/l1.py` ; compilation selon `lean/lc_leech.sh` | 0 paire satisfaite ; q min 4,28 | agy (Gemini), 27 déc. : accepté avec corrections, `experiments/L1_two_shell_radius/verify_agy/REPORT.md` | faite ; palier à poser par Xav |
| VR-20 | PINCE-PC : 2,196 (h117) et 2,2065 (F41) même quantité, écart dû à la seule queue ; relire `tail3` de `round10_lib.py:184-202` (densité 1/8 de la blende) | `prereg/PINCE` | `python3 h117.py` ; `dom_diamond_v3.py` ; `experiments/PINCE/PC/pc_bridge.py <worktree>` (python-flint) | 0 écart de coefficients ; queue/premier terme 0,0265 (F41) et [0,00298 ; 0,00338] (h117) à σ = 2,196 | rejeu | **faite 28 déc. (agy) : accept_with_notes** ; palier à poser par Xav |
| VR-21 | PINCE-PA : non-atteinte de σ*(Λ₂₄) ; relire la preuve d'unicité par cas d'égalité (`PA.md` §2), redériver le lemme P2 avec son cas d'égalité, recalculer B(y) > 0 à σ = 12,8 ; adéquation de `BohrPoint.lean`, deux mutants à soi | `prereg/PINCE` | `experiments/PINCE/PA.md` ; `lean/lc_leech.sh lean/Harmonic/BohrPoint.lean` | preuve ou réfutation ; axiomes standard | agy (Gemini, machine distante), 28 déc. : `experiments/PINCE/PA/V2_agy/REPORT.md` | **faite 28 déc. (agy, machine distante) : accept_with_notes** ; palier à poser par Xav |
| VR-22 | PINCE-PB étage X : racines réelles des séries tordues (NaCl 1,8028, CsCl 2,1281, ZnS 1,9422) avec un code indépendant ; contrôle A₂ ; relation de Hecke r₃(p²n) et formule de torsion à un premier (`PB/EVALUATOR.md` §2) redérivées, source écrite à trouver ; chiffrage de l'étage B ; adéquation de l'énoncé `lean/Harmonic/BohrBridge.lean` à Righetti Th. B | `prereg/PINCE` | `experiments/PINCE/RESULT_PB.md` | racines à ±0,002 ; identité exacte | non | **due** |

## Brief pour un agent d'une autre famille (à coller tel quel)
« Vous êtes un vérificateur indépendant. Dépôt public `SocrateAI-Scientific-FrustratedOptimality`, tag <TAG>. Lisez `AGENTS.md`, `LL.md` (LL-18 à LL-26), puis l'entrée <ID> de `VERIFICATION_REQUESTS.md`. Refaites le calcul ou la compilation depuis un clone neuf, avec votre propre code pour tout recalcul, essayez de réfuter, ne promouvez aucun tier, n'éditez rien d'autre que `VERIFY_<ID>_<modèle>.md`. Rendez : verdict, commandes, sorties, défauts classés, et la liste de ce que vous n'avez pas vérifié. »
Protocole d'isolation (autre machine) : `git clone` au tag, pas d'accès aux notes du producteur, une seule fois par entrée ; recette détaillée : skill `cross-model-verification`.

## Lien avec le modèle Éléphant–Poisson rouge (Google, oct. 2026)
Le billet de Google Open Source (opensource.googleblog.com/2026/10/introducing-elephant-goldfish-model-plugin.html, dépôt google/elephant-goldfish-model, Apache 2.0) décrit : un **Éléphant** (session longue, mémoire du projet, ne code pas) et des **Poissons rouges** (sessions sans état et sans contexte, qui valident). Trois contrôles : compréhension (le poisson doit réexpliquer l'architecture), revue antagoniste (plusieurs poissons sceptiques), préparation à l'implémentation (go/no-go). Le billet ne mentionne ni « poisson rouge » comme rôle de vérification de preuves ni revue inter-modèles : la correspondance suivante est **notre lecture**, pas la leur.
- Éléphant = le producteur (session longue, PREREG, LOG). Poisson rouge = le vérificateur à contexte vierge : clone neuf, aucun accès aux notes du producteur, `VERIFY_*.md`.
- Compréhension : le vérificateur redit en ses mots ce qu'un énoncé Lean affirme avant de compiler (un énoncé plus faible que son nom est un défaut).
- Antagoniste : plusieurs poissons, de **familles différentes** (Gemini, GPT, …) quand le quota Gemini revient, chacun avec mutants et recalcul indépendant.
- Prêt-à-implémenter / go-no-go : verdict `accept` / `accept_with_notes` / `reject`.
Notre « premier filtre » actuel est un poisson rouge de la **même** famille (Claude) : il ne couvre pas les angles morts communs, d'où la demande inter-familles.
