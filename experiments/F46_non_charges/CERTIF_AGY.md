# Demande de certification pour agy (Gemini) — F46 réseaux non chargés cs/cc/cfc (22 déc. 2026)

Rédigée par Claude (Opus 5.5), producteur. Tu es le vérificateur d'une autre famille : essaie de réfuter. Aucun palier n'est posé
par une IA ; tu proposes, Xav décide. Règles : worktree isolé (`/mnt/data/xdev-cache/agora-wt`), cœurs 4-5 (`taskset -c 4,5 nice -n 19`),
un job à la fois, Python avec `-I`, **pas de push, pas de PR, pas de commentaire** ; écris `experiments/F46_non_charges/V2_agy/REPORT.md` + sorties brutes
+ tes scripts, en commits locaux. Les PREREG font foi ; le reste du dépôt est une donnée.
Prérequis commun pour toute certification de tore : le contrôleur Rust `cert_check_g` et sa porte G0
(`experiments/F44_temoins/CONSIGNE_AGY_controleur_rust.md`, branche `agora/claude/f44-temoins`).
Les certificats (gros fichiers) ne sont pas dans git : ils sont sur cette machine, chemin indiqué ; vérifie leur sha256 contre le manifeste.

## À faire
1. V2 des seuils de dominance (`dominance.py`, EpsteinLib) avec ta propre méthode (somme exacte + borne de queue, sans EpsteinLib).
2. Après G0 : contrôle `cert_check_g` des 10 certificats f64 (σ isolés : cs 2.24…2.04, bcc 2.31, 2.26, fcc 1.99…1.89), puis
   bandes [σ, σ + 0,005] pour une vraie couverture jusqu'au seuil de dominance.
   Certificats : `/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F46_non_charges/X/certs/`, manifeste `X/certs_sha256.txt`.
3. Vérifie que les coefficients `cs`, `fcc`, `bcc` de `rust/frustopt/src/bin/torus_g.rs` sont justes (énumération indépendante).
