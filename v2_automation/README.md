# Boucle horaire de scan et vérification automatique V2 (protocole Elenchus / Consigne V2b)

Ce dossier implémente la boucle automatique de veille et de vérification indépendante **toutes les heures** pour le dépôt `xaviercallens/SocrateAI-Scientific-FrustratedOptimality`.

## Invariants de sécurité (règles non négociables)

1. **Lecture seule sur `origin/main` :** aucune écriture sur `main`, aucun `git push`, aucune fusion automatique, aucun contact extérieur.
2. **Producteur ≠ vérificateur :** aucune modification de code producteur ni de fichier `PREREG*`.
3. **Aucune promotion de palier :** tous les paliers restent `proposé` ; verdicts strictement dans `{confirmé, confirmé partiel, écart, non exécuté}`.
4. **Piège R-4 :** chaque passe exécute ses rejeux dans un répertoire temporaire vierge (`scratch_tmp/`, détruit en fin de passe), en supprimant explicitement tout dossier `verdicts/` ou `certs/` préexistant.
5. **Exclusion P-D :** les chemins hors périmètre (`691`, `T691`, `flaneries`, `ADM_HD.lean`, `leptogen`) sont ignorés automatiquement.

## Portes exécutées automatiquement sur chaque nouveau commit ou tag

| Porte | Ce qui est vérifié automatiquement | Condition d'`écart` |
|---|---|---|
| **G0 — Intégrité & contrôles** | `sha256sum -c SHA256SUMS`, `repro/sha256.py check`, `repro/test_controls.py` (`30/30`) | Un fichier diverge ou un contrôle sur 30 échoue |
| **G1 — Chronologie & PREREG** | Ordre UTC de tous les tags `prereg/*` vs `result/*`, empreinte SHA-256 des `PREREG.md` figés vs `HEAD`, inventaire des nouvelles lignes `V2 due` dans `RESULTS_LOG.md` | Inversion `result < prereg` ou `PREREG.md` modifié après son dernier tag `prereg/*` |
| **G2 — Lean + `Lean.collectAxioms` + garde Q5** | Test d'échec fermé de `repro/lean_certify.sh` (R-1), compilation sur Mathlib épinglé de tous les `.lean` modifiés (ou des 16 modules sur passe initiale), audit métaprogrammé `Lean.collectAxioms` sur **toutes** les constantes, garde Arb 200 bits de non-vacuité sur `Q5.lean` | Échec de compilation, `axiom` brut, `sorryAx`, `Lean.ofReduceBool`, ou axiome hors `{propext, Classical.choice, Quot.sound}` |
| **G3 — Rejeux rapides en dossier propre (R-4)** | `torus_partition_check.py --selftest`, portes de mutants (`F41-a3` 5/5 + tout nouveau `mutants*.py` détecté dans le diff), tests Arb bornés (`F22c-cert`, `F40-a1 test`), avec budget fixe (`--check-timeout`, 300 s par défaut) | Échec d'un contrôle ou d'un mutant |
| **G4 — Livrable horodaté** | `runs/<UTC>_<sha>/V2_AUTO_REPORT.md`, `logs/*.log`, `SHA256SUMS` auto-vérifié, mise à jour de `LATEST_STATUS.md`, `watch.log` et `state.json` | Échec d'auto-vérification `sha256sum -c` |

## Utilisation

### 1. Exécution d'une passe unique (test ou déclenchement manuel)

```bash
./v2_hourly_loop.sh --once --force
```

### 2. Boucle horaire continue (3 600 s)

```bash
./v2_hourly_loop.sh 3600
```

### 3. Déploiement sur une autre machine Linux (cron horaire)

```cron
0 * * * * V2_WATCH_DIR=/chemin/vers/v2_hourly_watch /chemin/vers/v2_hourly_watch/v2_hourly_loop.sh --once >> /chemin/vers/v2_hourly_watch/cron.log 2>&1
```

Options utiles de `v2_auto_verifier.py` :
- `--lake-cache-dir <dir>` : dossier `lean/` contenant le cache `.lake` Mathlib épinglé ;
- `--arb-python <python3>` : interpréteur Python disposant de `python-flint` (Arb) ;
- `--check-timeout <sec>` : budget maximal par sous-vérification (défaut `300`) ;
- `--full-lean` : force la recompilation des 16 modules même si aucun `.lean` n'a changé.

## Consulter l'état en direct

- Dernier rapport généré : `LATEST_STATUS.md`
- Journal horaire cumulatif : `watch.log`
- État persistant JSON : `state.json`
- Archives immuables par commit : `runs/<UTC>_<sha>/`
