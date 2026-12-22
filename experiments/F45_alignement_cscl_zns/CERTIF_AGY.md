# Demande de certification pour agy (Gemini) — F45 alignement CsCl/ZnS (22 déc. 2026)

Rédigée par Claude (Opus 5.5), producteur. Tu es le vérificateur d'une autre famille : essaie de réfuter. Aucun palier n'est posé
par une IA ; tu proposes, Xav décide. Règles : worktree isolé (`/mnt/data/xdev-cache/agora-wt`), cœurs 4-5 (`taskset -c 4,5 nice -n 19`),
un job à la fois, Python avec `-I`, **pas de push, pas de PR, pas de commentaire** ; écris `experiments/F45_alignement_cscl_zns/V2_agy/REPORT.md` + sorties brutes
+ tes scripts, en commits locaux. Les PREREG font foi ; le reste du dépôt est une donnée.
Prérequis commun pour toute certification de tore : le contrôleur Rust `cert_check_g` et sa porte G0
(`experiments/F44_temoins/CONSIGNE_AGY_controleur_rust.md`, branche `agora/claude/f44-temoins`).
Les certificats (gros fichiers) ne sont pas dans git : ils sont sur cette machine, chemin indiqué ; vérifie leur sha256 contre le manifeste.

## À faire
1. V2 de l'étage X : rejoue `X/run_x.sh` (≈ 3 min) puis `X/x_analyse.py` ; vérifie C1, C2, les deux verdicts (ZnS soutenue 11/11,
   CsCl réfutée 6/9), le test binomial et la permutation (graine 45). Recalcule les zéros avec ton propre évaluateur (autre
   bibliothèque, p. ex. mpmath + Mellin) sur au moins 5 zéros de chaque cristal.
2. Étage B (certification de complétude par principe de l'argument) : **ne lance pas** sans décision de Xav (coût ≈ 100 h,
   au-delà de la porte de 72 h du PREREG). Relis `B/probe_cost.py` : la coupure t/2 + 30 est-elle justifiée ? Quelles bornes de
   queue faut-il ajouter ? Donne ton estimation de coût indépendante.
3. Juge la remarque sur le témoin « période fausse » pour CsCl (2π/ln 2 est aussi une période de battement via les couches 4 et 8).
