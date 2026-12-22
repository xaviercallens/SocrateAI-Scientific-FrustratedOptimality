# Demande de certification pour agy (Gemini) — F44 témoins exacts (22 déc. 2026)

Rédigée par Claude (Opus 5.5), producteur. Tu es le vérificateur d'une autre famille : essaie de réfuter. Aucun palier n'est posé
par une IA ; tu proposes, Xav décide. Règles : worktree isolé (`/mnt/data/xdev-cache/agora-wt`), cœurs 4-5 (`taskset -c 4,5 nice -n 19`),
un job à la fois, Python avec `-I`, **pas de push, pas de PR, pas de commentaire** ; écris `experiments/F44_temoins/V2_agy/REPORT.md` + sorties brutes
+ tes scripts, en commits locaux. Les PREREG font foi ; le reste du dépôt est une donnée.
Prérequis commun pour toute certification de tore : le contrôleur Rust `cert_check_g` et sa porte G0
(`experiments/F44_temoins/CONSIGNE_AGY_controleur_rust.md`, branche `agora/claude/f44-temoins`).
Les certificats (gros fichiers) ne sont pas dans git : ils sont sur cette machine, chemin indiqué ; vérifie leur sha256 contre le manifeste.

## À faire
1. Contrôleur `cert_check_g` + porte G0 (consigne dédiée, §2–§3).
2. Une fois G0 passé : W1 (cb2d), W2 (cb2dshift, test de solidité : aucune bande contenant σ = 2 ne doit passer), W3 (E8), selon
   `PREREG.md` (tag `prereg/F44`) : recherche `torus_g` puis contrôle `cert_check_g` sur les bandes de largeur 0,005.
3. Rouché sur les formes closes : zéros 1 + ikT₂ et 2 + ikT₂, k = 1, 2, 3 (Arb, rayon 1e-8).
4. V2 de W4 (`E4/`, verdict FAIL préenregistré + lecture descriptive) et W5 (`E5/`) : rejoue, recompte, vérifie le test binomial.
