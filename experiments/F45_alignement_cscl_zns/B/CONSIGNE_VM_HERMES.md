# F45 étage B sur le nœud Agora-Hermes — consigne pour la session Claude Code de la VM (22 déc. 2026)

Accord de Xav : `socreateai-agora-hermes-node1`, **6 cœurs sur 8** (les 2 autres restent au travail GPU et au système).
Calcul **CPU uniquement** : pas de GPU, pas de bail GPU, pas de `t4_job`, ne jamais toucher `/opt/hivemind/t4/`, ne jamais
arrêter la VM ni décharger le modèle Ollama d'une autre session.

## 0. Règles
- Dépôt de travail : `xaviercallens/SocrateAI-Scientific-FrustratedOptimality` (public), branche `agora/claude/f45-alignement-cscl-zns`.
- Le PREREG `experiments/F45_alignement_cscl_zns/PREREG.md` (tag `prereg/F45`) et l'addendum
  `ADDENDUM_2026-12-22_stageB.md` font foi : **ne les modifie pas** (addenda datés seulement).
- Aucun palier posé par une IA. Producteur ≠ vérificateur : tu produis, agy vérifie ensuite.
- Un échec s'écrit tel quel. Pas de Zenodo, pas de contact tiers, pas de force-push, pas de merge.
- Ne mets ni chemins de la VM, ni noms de dépôts privés, ni bloc `agora_task` dans le dépôt public ci-dessus.

## 1. Ce qu'il faut écrire : `experiments/F45_alignement_cscl_zns/B/f45b.py`
Portage de `experiments/F40_beat_outofsample/E1/f40.py` (lis-le en entier d'abord) de NaCl vers **CsCl et ZnS**.
Ce qui change par rapport à f40.py :
1. **Représentation de Mellin par cristal.** Λ(s) = π^{−s}Γ(s)Z(s). Avec θ_k(a) = θ_k(0, e^{−πa}) :
   Θ_CsCl(τ) = θ₃(4τ)³ − θ₂(4τ)³ ; Θ_ZnS(τ) = (θ₃(4τ)³ + θ₄(4τ)³)/2 − θ₂(4τ)³/2.
   Ces deux identités sont déjà contrôlées par `repro/check_cubic_family_facts.py` (ALL OK) : rejoue-le d'abord.
   Λ(s) = −1/s + ∫₀¹ τ^{s−1}Θ(τ)dτ + ∫₁^∞ τ^{s−1}(Θ(τ)−1)dτ, la première intégrale ramenée sur [1,∞) par l'inversion de Jacobi.
2. **Troncature dépendante de t.** Couper les intégrales à Tc ≥ t/2 + 30 (voir `B/probe_cost.py` : à Tc = 40 fixe le résultat
   est faux dès t ≈ 200, |Z| ≈ 10⁷⁶). **Ajoute les bornes de queue en boules** (balles symétriques ajoutées au résultat),
   sur le modèle de `tail = arb(4)**j * 32 * (-arb("0.7")*PI*T).exp()` de f40.py, recalculées pour ces θ : f40.py utilise
   |θ₄³−1| ≤ 6e^{−πτ} et θ₂³ ≤ 8,05e^{−3πτ/4} ; ici les arguments sont 4τ, donc les décroissances sont plus rapides —
   **redémontre la borne, ne la recopie pas**, et écris l'argument dans `B/TAIL_BOUNDS.md`.
3. **J = 24** coefficients de Taylor (au lieu de 16), R0 = 0,04, demi-longueur de pièce ≤ 0,02, `ctx.prec` adaptée à t
   (≈ 600 bits à t = 200, ≈ 1300 à t = 500 ; prends une marge).
4. **M** (borne de |Z| sur Re s ≥ 1,51) : M = ζ_{Z³}(1,51) ≤ 632,14354 + 3,65e-6, valable car |a_X(n)| ≤ r₃(n) dans les
   coordonnées entières utilisées. Justifie-le en une ligne dans le script.
5. **Deux tâches par cristal** :
   - *bord* : enroulement de Z sur le bord du rectangle W_X (CsCl σ ∈ [1,55 ; 2,31], t ∈ [200 ; 500] ;
     ZnS σ ∈ [1,55 ; 2,20], t ∈ [200 ; 360]) ; doit valoir **9 pour CsCl, 11 pour ZnS** (zéros de l'étage X) ;
   - *boîtes* : enroulement 1 sur chaque boîte |σ−σ₀| ≤ 0,01, |t−t₀| ≤ 0,01 autour des 20 zéros listés dans `X/x_output.txt`.
6. **Parallélisme et reprise** : 6 processus au plus (`taskset -c 0-5 nice -n 19`), un point de reprise JSON par segment,
   comme `align_checkpoint.json` de f40.py. Relancer le script doit reprendre où il s'est arrêté.

## 2. Contrôles obligatoires avant le long run (dry run, `B/dry_output.txt`)
- **C3** : le coefficient de Taylor d'ordre 0 aux 4 points de `B/C3_reference_values.txt` concorde avec les |Z| flottants
  qui y sont notés, à 10⁻³ près.
- **C4** : boîte autour du zéro CsCl connu 1,8549 + 45,3097i ⇒ enroulement 1 ; boîte en 1,80 + 46,0i ⇒ enroulement 0
  (|Z| de référence 8,095e-1 dans C3).
- **C5** : zéro planté (méthode C2b de `experiments/F40_beat_outofsample/E1/f40_c2b.py` : g = Z·(s−s₀)/(s−s₁)) détecté.
- Tout échec ⇒ **NO VERDICT**, on n'enchaîne pas sur le long run (utilise `repro/prereg_guard.py`, `G.require()`).
- Mesure le temps d'une pièce à t = 200 et à t = 500 et **publie la projection** avant de lancer : si elle dépasse
  **72 h de temps réel sur 6 cœurs** (porte du PREREG), ne lance pas, écris la projection et rends compte.

## 3. Livrables
`B/f45b.py`, `B/TAIL_BOUNDS.md`, `B/dry_output.txt`, `B/run_output.txt`, `B/f45b_results.json`, mise à jour de
`RESULT.md` (section « étage B ») et une ligne dans `RESULTS_LOG.md`. Commits sur la branche ci-dessus, un par étape,
terminés par « — no tier promoted ». Push autorisé sur cette branche ; **pas de merge**.
Message de fin : ce qui passe, ce qui échoue, le temps réel, tes désaccords avec cette consigne.
