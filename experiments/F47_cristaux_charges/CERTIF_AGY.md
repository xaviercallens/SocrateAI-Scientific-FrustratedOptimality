# Demande de certification pour agy (Gemini) — F47 cuprite et pérovskite (22 déc. 2026)

Rédigée par Claude (Opus 5.5), producteur. Tu es le vérificateur d'une autre famille : essaie de réfuter. Aucun palier n'est posé
par une IA ; tu proposes, Xav décide. Règles : worktree isolé (`/mnt/data/xdev-cache/agora-wt`), cœurs 4-5 (`taskset -c 4,5 nice -n 19`),
un job à la fois, Python avec `-I`, **pas de push, pas de PR, pas de commentaire** ; écris `experiments/F47_cristaux_charges/V2_agy/REPORT.md` + sorties brutes
+ tes scripts, en commits locaux. Les PREREG font foi ; le reste du dépôt est une donnée.
Prérequis commun pour toute certification de tore : le contrôleur Rust `cert_check_g` et sa porte G0
(`experiments/F44_temoins/CONSIGNE_AGY_controleur_rust.md`, branche `agora/claude/f44-temoins`).
Les certificats (gros fichiers) ne sont pas dans git : ils sont sur cette machine, chemin indiqué ; vérifie leur sha256 contre le manifeste.

## À faire
1. V2 des faits (`facts.py`) : neutralité, premiers coefficients ; écris un contrôle indépendant de q(x) (positions et charges
   formelles du Cu₂O et de l'ABO₃ cubique idéal, d'après une source cristallographique que tu cites).
2. V2 des seuils de dominance (`dominance.py`).
3. Après G0 : contrôle `cert_check_g` des certificats f64 (`/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F47_cristaux_charges/X/certs/`, manifeste `X/certs_sha256.txt`, résultats dans
   `X/search.txt`), puis bandes. Vérifie aussi les matériaux `cuprite`, `perovA/B/O` de `torus_g.rs` et leurs facteurs de queue (2 et 4).
4. Constantes de Madelung de la cuprite et de la pérovskite contre des valeurs publiées (palier L, à sourcer).
