# LOG — Campagne `agora/agy/cert-check-v2` (22 décembre 2026)

- **Consigne exécutée :** `experiments/F44_temoins/CONSIGNE_AGY_relance.md` (commit base `cf2b92a4303b6faa00264e30780ee627d93718c2`, branche `origin/agora/claude/cert-check-materials`, PR #21).
- **Agent / modèle :** Antigravity / Gemini (Google), assistance IA déclarée.
- **Machine :** Linux `devbox` (`6.18.65 x86_64`), **4 vCPUs** (`0..3`), 15 GiB RAM. Conformément au §0 (< 6 cœurs), aucune utilisation de `taskset -c 4,5` ; **exécution strictement séquentielle avec `nice -n 19`**.
- **Outillage :** `rustc 1.100.0`, Python `3.12.16`, `python-flint 0.9.0`, `mpmath 1.4.1`.
- **Worktree / branche :** `/home/antigravity/wt_cert_check_v2`, branche locale `agora/agy/cert-check-v2` (**commits locaux uniquement, aucun push, aucune PR**).
- **Règles respectées :** aucun `PREREG*` modifié (tags `prereg/F46`, `prereg/F47`, `prereg/F48` lus en lecture seule) ; aucun palier promu ; aucun contact externe.

---

## Journal chronologique (UTC, 2026-12-22)

### Phase 1 — Mise en place et réfutation V2 des 7 matériaux de Claude (`cf2b92a`)
- **12:34–12:50 UTC :** création du worktree isolé `/home/antigravity/wt_cert_check_v2` sur `agora/agy/cert-check-v2` à partir de `origin/agora/claude/cert-check-materials` (`cf2b92a`). Compilation de `torus_g` et `cert_check_g` (10/10 tests unitaires initiaux OK).
- **12:39–12:44 UTC :** écriture et exécution de `verify_f46_f47_materials.py` (énumération indépendante depuis les positions de Wyckoff publiées, neutralité de maille, comparaison aux 4 formes thêta de `theta_check.py` à 50 décimales, majoration $q_{\max}\cdot\mathrm{tail}_{\Z^3}$, test d'insuffisance de $q_{\max}=1$ sur pérovskite).
  - *Incident mineur corrigé :* au premier essai, l'assertion `direct_200 > tz1` sur $201..2000$ a échoué (la somme tronquée à $2000$ ne couvre que 75% de la queue et `tail_Z3(200)` a un surcoût Voronoï de $1{,}32\times$). Corrigé par un calcul exact par symétrie d'octant sur $20\,001..100\,000$ montrant que la somme partielle `perovA`/`perovB` atteint déjà $97{,}83\%$ de $1\times\mathrm{tail}_{\Z^3}(2{,}2, 20000)$, soit une vraie queue complète à $\approx 1{,}46\times$ (démontrant rigoureusement la fausseté de $q_{\max}=1$).
  - Résultat archivé : `experiments/F44_temoins/V2_agy/01_wyckoff_and_theta_audit.log` (`rc = 0`).
- **12:44–12:50 UTC :** banc de 11 mutants (`run_mutants_v2.py`) compilés et exécutés contre `cert_check_g.rs` non modifié (`cf2b92a`).
  - *Incident mineur corrigé :* première invocation de `rustc -O` échouée faute de `--edition 2021 --extern frustopt=...` ; corrigé en compilant `libfrustopt.rlib` une fois dans `/tmp/v2_mutants_build/`.
  - **Résultat archivé (`02_mutants_cf2b92a.log`) — 3 constats réels :**
    1. **Mutant `M1` (`q_max = 1` sur pérovskite, cité au §1.4) SURVIT** à `cargo test` (10/10) **ET** au contrôle C2 à l'exécution (`pass`), certifiant `perovA`/`perovB` avec une queue 4× trop petite.
    2. **Mutant `M8` (`cs` à charge 2 avec `q_max = 1`) SURVIT** au C2 à l'exécution (même cause : `q_max` se simplifie des deux côtés de C2, qui ne contrôle jamais $\max|q(x)| \le q_{\max}$).
    3. **Mutant `M5` (`bcc` sans contrôle de parité `z`) SURVIT** à `cargo test` (10/10) car les couches nulles `n=1,2,5,6,7` ne sont pas testées.
    4. **`Q1`** (omission de `q_max` sur `tail_upper` seul) rejeté par C2 (`rc=2`) ; **`Q2`** (omission de `q_max` sur C2 seul + queue `perovA` réduite à `2.0`) passe C2 (démontrant §1.2) ; **`M6`** (`cuprite (3,3,1) -> (3,3,3)`) démontré mathématiquement équivalent pour la somme radiale ($x \mapsto -x$ échange $1 \leftrightarrow 3 \pmod 4$).
    5. Piège `pad = 0` sur `cs [2.2395, 2.2405]` reproduit (`rc = 1`, `certified = False` vs `pad = 0.02`, `rc = 0`, `worst = +8.7576542e-4`).
- **12:50:03 UTC — Commit local `db94cfe` :** revue V2 pure sur `cf2b92a` (`REVIEW_MATERIALS.md` + scripts + logs).

### Phase 2 — Implémentation de la wurtzite idéale ($h = \sqrt{41/96}$) et durcissement C2 *(code producteur d'agy)*
- **12:50–12:54 UTC :**
  - Dérivation et vérification numérique indépendante (`experiments/F48_wurtzite/V2_agy/verify_wurtzite_tail.py`, `01_wurtzite_tail_proof_check.log`) de la borne de queue rigoureuse de la wurtzite idéale : pavage disjoint par 4 tranches de prismes hexagonaux d'épaisseur $c/4$, volume $V_c = \frac{1}{2\sqrt{2}}$, rayon de recouvrement exact $h = \sqrt{\frac{1}{3} + \left(\frac{3c}{16}\right)^2} = \sqrt{\frac{41}{96}} \approx 0{,}65351613$, garde $N \ge 124$, séparation exacte modulo 8 ($\mathrm{Zn} \equiv 0$, $\mathrm{S} \equiv 3 \pmod 8$, zéro annulation de charge), borne inférieure C2 correspondante.
  - Ajout dans `rust/frustopt/src/bin/cert_check_g.rs` de `Material::Wurtzite`, du suivi `max_site_q` dans `exact_coefs_with_qmax` avec garde C2 `max_site_q <= mat.q_max()`, et des tests unitaires contigus `1..=16` + 14 matériaux dans `tails_exceed_direct_sums_and_c2_lower_bounds` + `wurtzite_covering_radius_and_mod8_separation`.
  - Vérification : **11/11 `cargo test` PASS** ; rejeu de `run_mutants_v2.py` (`03_mutants_after_hardening.log`) → **10/10 mutants non équivalents tués** (y compris `M1`, `M5`, `M8`, `Q1`, `Q2`).
- **12:54:52 UTC — Commit local `115fa8b` :** `Material::Wurtzite` + durcissement C2 + tests unitaires. *(Statut : code producteur d'agy, V2 par Claude due.)*

### Phase 3 — Certification F48 (`wurtzite`) et test de la prédiction d'échec `prereg/F48`
- **12:55–13:29 UTC :**
  - *Incidents de plafond sandbox (10 min par commande) :* deux scripts regroupant trop de sondes (`run_f48_v2.py` et une sonde combinée) ont atteint le plafond de 10 min de la sandbox ; les certificats déjà produits sont restés valides et la fin a été découpée en commandes unitaires (`02_f48_wurtzite_cert.log`, `03_f48_controls_and_frontier.log`, `04_f48_wurtzite_21300_cert.log`).
  - **Résultat majeur :** la prédiction d'échec figée dans `prereg/F48` (*cible 2.15 non atteinte, plus basse dans `[2.19, 2.197]`*) est **RÉFUTÉE** :
    - `2.197, 2.195, 2.190` certifiées (`~33–39 s` chacune) ;
    - cible PREREG `[2.1495, 2.1505]` **CERTIFIÉE** (`1 499 150` feuilles, `116 s + 87 s`, `worst = +2.821e-9`) ;
    - `[2.1395, 2.1405]` **CERTIFIÉE** (`2 585 466` feuilles, `196 s + 155 s`, `worst = +2.182e-9`) ;
    - `[2.1295, 2.1305]` **CERTIFIÉE** (`4 873 674` feuilles, `398 s + 324 s`, `worst = +3.114e-10`) ;
    - `2.1200` → `UNDECIDED` au cap `2e6` (`71 s`, `slack = 0.0011 ≈ min|Z|`).
    - Tous les contrôles (`drop_leaf`, `--plant`, `--sound`, et bande trop large `[2.12, 2.16]` rejetée) vérifiés sur `2.15`, `2.14`, `2.13`.
- **13:29:12 UTC — Commit local `2dc5c0b` :** `experiments/F48_wurtzite/V2_agy/` (`REPORT.md`, scripts, logs).

### Phase 4 — Certifications F46 (`cs`, `fcc`, `bcc`) et F47 (`cuprite`, `perovA`, `perovB`, `perovO`) avec marge `pad`
- **13:29–13:41 UTC (`cs`, F46) :**
  - `01_f46_cs_fcc.log` : reproduction exacte de `cs [2.2395, 2.2405]` (`pad = 0.02`, `2 390` feuilles, `worst = +8.7576542e-4`), puis descente de `2.22` à `2.0450` (`2.0400` `TIMEOUT > 75 s`). Plafond sandbox 10 min atteint juste avant la vérif de `2.0450`.
  - `01_f46_cs_finalize.log` : `cs [2.0445, 2.0455]` **CERTIFIÉE** (`194 944` feuilles, `58 s`, `worst = +5.5816e-5`), 3 contrôles `pass`, `[2.0975, 2.1025]` (`w = 0.005`) **CERTIFIÉE** (`40 596` feuilles).
  - *Adaptation opérationnelle :* passage à **un seul matériau par commande** puis **bissection sur grille `0.005`** dans `run_f46_f47_cert.py` pour rester sous le plafond de 10 min par commande.
- **13:41–13:50 UTC (`fcc`, F46 — `527,9 s`, `02_f46_fcc.log`) :** cible `1.99` certifiée (`64 212` feuilles) ; descente jusqu'à **`[1.9495, 1.9505]`** (`210 964` feuilles, `worst = +2.7238e-5`, 3 contrôles `pass`) ; `[1.9525, 1.9575]` (`w = 0.005`) certifiée (`199 198` feuilles) ; `1.9400` (`TIMEOUT > 60 s`), `1.9450` (`TIMEOUT > 80 s`).
- **13:50–13:57 UTC (`bcc`, F46 — `399,2 s`, `03_f46_bcc.log`) :** cible `2.31` certifiée (`74 070` feuilles) ; bissection jusqu'à **`[2.2645, 2.2655]`** (`284 160` feuilles, `worst = +2.8618e-6`, 3 contrôles `pass`) ; `2.2600` (`TIMEOUT > 55 s`) et `2.2700 w = 0.005` (`TIMEOUT > 65 s`).
- **13:57–14:05 UTC (`cuprite` passe rapide, F47 — `451,5 s`, `01_f47_cuprite.log`) :** `2.1000` (`TIMEOUT > 90 s`), `2.1100` (`TIMEOUT > 70 s`), `2.1150` (`TIMEOUT > 70 s`) ; **`[2.1195, 2.1205]`** certifiée (`460 804` feuilles, 3 contrôles `pass`) et **`[2.1225, 2.1275]`** (`w = 0.005`) certifiée (`430 584` feuilles).
- **14:05–14:15 UTC (`perovA`, F47 — `575,8 s`, `02_f47_perovA.log`) :** cible `2.45` certifiée (`9 998` feuilles) ; descente/bissection jusqu'à **`[2.2945, 2.2955]`** (`182 986` feuilles, `worst = +4.8588e-6`, 3 contrôles `pass`) ; **`[2.2975, 2.3025]`** (`w = 0.005`) certifiée (`183 342` feuilles) ; `2.25/2.275/2.285/2.29` en timeout (`55–65 s`).
- **14:15–14:22 UTC (`perovB`, F47 — `396,8 s`, `03_f47_perovB.log`) :** cible `1.97` certifiée (`42 950` feuilles) ; bissection jusqu'à **`[1.9345, 1.9355]`** (`210 454` feuilles, `worst = +7.7735e-7`, 3 contrôles `pass`) ; **`[1.9375, 1.9425]`** (`w = 0.005`) certifiée (`176 898` feuilles) ; `1.92/1.93` en timeout (`55–65 s`).
- **14:22–14:28 UTC (`perovO`, F47 — `342,0 s`, `04_f47_perovO.log`) :** cible `2.01` certifiée (`25 396` feuilles) ; bissection jusqu'à **`[1.9695, 1.9705]`** (`151 052` feuilles, `worst = +8.7275e-5`, 3 contrôles `pass`) ; **`[1.9725, 1.9775]`** (`w = 0.005`) certifiée (`129 416` feuilles) ; `1.96/1.965` en timeout (`55–65 s`).
- **14:28–14:40 UTC (`cuprite` cible PREREG `2.1000`, F47) :**
  - `05_f47_cuprite_target210_probe.log` : recherche `3 748 935` nœuds terminée (`CERT_NO_ZERO(f64)`) juste avant `timeout 260`, tuée (`rc = 124`) pendant l'écriture du JSON.
  - `06_f47_cuprite_21000_cert.log` : relance sans plafond court → recherche `266 s` (`3 748 935` nœuds), vérification `cert_check_g` `198 s` → **`[2.0995, 2.1005]` CERTIFIÉE** (`1 874 468` feuilles, `worst = +3.7245e-7`, 3 contrôles `pass`). **Les 8/8 matériaux (F46 + F47 + F48) atteignent et certifient leur cible PREREG.**
- **14:41–14:45 UTC :** rédaction de `F46/V2_agy/REPORT.md`, `F47/V2_agy/REPORT.md` et `F44/V2_agy/LOG.md`, nettoyage `/tmp/v2_*`, contrôle final `cargo test --release --bin cert_check_g` (11/11), commit local final.

**Temps mural total de la campagne :** ≈ 2 h 10 min (`12:34` → `14:45 UTC`), entièrement en séquentiel (`nice -n 19`).

---

## Désaccords et remarques critiques sur `CONSIGNE_AGY_relance.md` (demandés au §0 & §4)

1. **Règle « Commits locaux, pas de push, pas de PR » (§0) — incompatible avec une VM distante :**
   La consigne §0 interdit le push en supposant que `agy` tourne localement dans `/mnt/data/xdev-cache/agora-wt` sur `xavkal-svr2`, où Xav et Claude peuvent lire le worktree sur le système de fichiers local. Or Antigravity s'exécute ici dans une **VM distante isolée (`devbox`)** à `/home/antigravity/wt_cert_check_v2`. Nous avons respecté la règle à la lettre (zéro push, zéro PR), mais cela rend nos 4 commits locaux **inaccessibles** à Xav et Claude sur `xavkal-svr2` tant que Xav ne nous autorise pas explicitement à pousser la branche dédiée `agora/agy/cert-check-v2` (sans PR ni fusion). **Proposition :** pour les sessions sur VM distante, distinguer « pas de PR ni fusion sur `main` » (toujours vrai) de « push de la branche de travail `agora/agy/*` pour relecture » (nécessaire pour transférer les artefacts).
2. **Faiblesse structurelle de C2 lorsque `q_max` multiplie les deux côtés (§1.2) :**
   La consigne demandait de vérifier que `q_max` multiplie les deux côtés de C2 afin que C2 garde sa force. En réalité, multiplier les deux côtés par la même constante `mat.q_max()` protège contre une omission asymétrique (`Q1`), mais **se simplifie algébriquement** et laisse totalement passer un `q_max()` sous-estimé des deux côtés (`M1` : `q_max = 1` sur pérovskite, pourtant cité au §1.4 ; et `M8` : `cs` à charge 2). La correction nécessaire (implémentée en `115fa8b`) est que C2 mesure le vrai $\max |q(x)|$ issu de l'énumération des sites et exige `max_site_q <= mat.q_max()`.
3. **Arbre de base `cf2b92a` incomplet vis-à-vis des PREREG F46/F47 :**
   La branche `agora/claude/cert-check-materials` (`cf2b92a`) ne contenait pas les dossiers `experiments/F46_non_charges/` ni `experiments/F47_cristaux_charges/` (présents sur `main` et les tags `prereg/F46`, `prereg/F47`). Les PREREG ont donc été vérifiés directement via les tags git (`prereg/F46`, `prereg/F47`), sans altération.
4. **Queue `f64` de `torus_g.rs` pour `wurtzite` :**
   `torus_g.rs` (lignes 59–60) calcule une queue approchée sans le facteur géométrique $(|y|-h)^{-2\sigma}$, sous-estimant notre borne rigoureuse d'environ `3,9e-6` à $\sigma = 2{,}19$. Cela ne compromet pas la sûreté du vérificateur `cert_check_g` (qui utilise sa propre borne rigoureuse avec $h = \sqrt{41/96}$), mais impose une marge `pad` suffisante lors de la recherche.
5. **Distinction producteur / vérificateur sur `115fa8b` :**
   Nos modifications dans `rust/frustopt/src/bin/cert_check_g.rs` (wurtzite + garde `max_site_q <= q_max` + tests unitaires) relèvent du rôle **producteur**. Une revue/rejeu V2 indépendant par Claude sur le commit `115fa8b` est donc requise avant toute promotion de palier sur F48 (et recommandée sur le durcissement C2 utilisé pour F46/F47).

---

*Journal consigné par Antigravity / Gemini (Google), 2026-12-22 UTC. Assistance IA déclarée. Aucun palier promu.*
