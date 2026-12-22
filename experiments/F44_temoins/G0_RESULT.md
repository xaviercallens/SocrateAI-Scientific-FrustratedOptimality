# F44 Porte G0 — validation du contrôleur Rust `cert_check_g` (21 déc. 2026)

Producteur du contrôleur : Antigravity / Gemini (famille de modèles distincte du producteur Claude de F42/F44).
Vérification indépendante du contrôleur par Claude : à faire après livraison (règle producteur ≠ vérificateur).
Aucun palier promu par IA.

## 1. Environnement, commits et empreintes SHA-256

- Branche de travail : `agora/agy/cert-check-rust`, issue de `agora/claude/f44-temoins` (`b9cf1d83e983e88c5fc8cf189bdb916170b5ca5e`, tag `prereg/F44`).
- Machine : `Linux devbox 6.18.65 #1-DevBox SMP PREEMPT_DYNAMIC x86_64`, 4 vCPUs (`0..3`), 15 GiB RAM.
  - Note matérielle : cette VM cloud ne dispose que de 4 vCPUs (`0..3`), donc `taskset -c 4,5` n'est pas applicable ici ; les exécutions ont été lancées séquentiellement avec `nice -n 19`.
- Compilateur : `rustc 1.100.0 (0ef1bc386 2026-11-09)`, `cargo 1.100.0 (3acc79c0c 2026-11-05)`, zéro dépendance externe (`Cargo.toml` inchangé).
- Date d'exécution de la porte G0 : `2026-12-21T20:28:13Z` – `2026-12-21T20:29:34Z`.
- Note sur les certificats F42 : `experiments/F42_smooth_torus/E1/certs/` n'est pas versionné dans git ; les trois certificats utilisés pour G0 ont été régénérés par le binaire `torus` de F42 et vérifiés bit à bit contre les empreintes SHA-256 archivées dans `experiments/F42_smooth_torus/E1/verdicts/` (correspondance exacte sur les 3 fichiers).

```text
ee9c9da79a1550cc9c717a2a34ef9095c1b9ed59edc3991a7edc0826e8791214  rust/frustopt/src/bin/cert_check_g.rs
f19e41f7744004b92fe622ecdbca56c3d04fdd24724eed974c41f8ddab1ab730  rust/frustopt/target/release/cert_check_g
295f3ad64e5f5ff34683b5c5814f9f341735180cb7eac2b01b6886a565cbcff8  cert_cscl_2.3125.json (match F42 verdict)
784888ffba1bc650aa5194088ab24bf5cbb4977d30134ddd7f51b15ef6316dd6  cert_zns_2.2025.json (match F42 verdict)
ac9a072a838e4d8704a5fa13e63cd18618d25c0cbd936826a31257e688fec095  cert_zns_2.1725.json (match F42 verdict)
```

## 2. Synthèse Porte G0 (critères de `PREREG.md` et `CONSIGNE_AGY_controleur_rust.md` §3)

| Cas G0 | Verdict archivé Arb | Verdict `cert_check_g` | Pente Arb / Rust | 1er / 2e ordre Arb / Rust | Pire borne Arb / Rust | Durée | Code sortie | Statut |
|---|---|---|---|---|---|---|---|---|
| `cscl [2.310, 2.315]` cert `2.3125` | `True` | `True` | `0.0899350` / `0.08993498` | `57086 / 269722` / `57086 / 269722` | `1.8546480e-6` / `1.8546480e-6` | `49.971s` | `0` | **PASS** (< 2 min, 8 ch. identiques) |
| `zns [2.200, 2.205]` cert `2.2025` | `True` | `True` | `0.0747475` / `0.07474747` | `66554 / 74174` / `66554 / 74174` | `1.3675413e-6` / `1.3675413e-6` | `14.898s` | `0` | **PASS** (< 2 min, 8 ch. identiques) |
| `zns [2.170, 2.175]` cert `2.1725` | `False` | `False` | `0.0881835` / `0.08818355` | `27 / 22` / `27 / 22` | `-2.0095054e-5` / `-2.0095054e-5` | `0.850s` | `1` | **PASS** (échec reproduit à 8 ch.) |
| `cscl 2.3125 drop_leaf` | C1 FAIL | C1 FAIL | — | — | — | `0.372s` | `2` | **PASS** (`kraft_eq_one=false`, `exact_partition=false`) |
| `cscl 2.3125 --plant` | `False` (C3 pass) | `False` (C3 pass) | `0.08819828` | `18 / 0` puis échec | `-4.6823287e-3` | `0.691s` | `0` | **PASS** (`C3_planted_zero_not_certified: pass`) |
| `cscl 2.3125 --sound` | C5 & C6 pass | C5 & C6 pass | — | 70 boîtes / 40 pts | 0 violation | `0.955s` | `0` | **PASS** (`C5`, `C6` pass) |
| `cscl [2.300, 2.315]` cert `2.3125` (trop large) | `False` | `False` | `0.1043386` | `0 / 2` puis échec | `-1.4309517e-2` | `0.713s` | `1` | **PASS** (bande trop large rejetée) |

**Résultat Porte G0 : PASS (7/7 critères remplis, zéro écart de feuilles 1er/2e ordre, pente exacte à 7–8 chiffres, pire borne exacte à 8 chiffres, temps max `49.97s` < 2 min).**

Note sur les codes de sortie : conformément à `CONSIGNE_AGY_controleur_rust.md` §2, `cert_check_g` renvoie `0` (bande certifiée, ou `--plant` rejetant bien le zéro planté, ou `--sound` passant C5/C6), `1` (bande non certifiée après succès des contrôles amont), et `2` (échec d'un contrôle PI/C0/C1/C2/C3/C5/C6 ou erreur d'entrée). Par comparaison, `check_cert42.py` renvoyait `2` sur bande non certifiée via `G.control("STRIP_CERTIFIED", ok)`.

## 3. Tests unitaires (`cargo test --bin cert_check_g`)

9 tests unitaires (tous verts en `0.14s`) :
- `pi_control_passes` : `interval::pi()` inclus dans `interval::pi_series()` (Machin) et encadré dans `[3.141592653589793, 3.141592653589794]`.
- `trig_known_exact_angles` : 25 multiples de $\pi/4$ (négatifs et $> 2\pi$), $\pi/6$, $\pi/3$, identité de Pythagore $\cos^2 + \sin^2 \ni 1$.
- `trig_fast_vs_slow_and_u64_equivalence` : recoupement sur 50 000 points aléatoires de `cos_sin_small` (Horner borné Higham eq. (5.3)) contre `cos_sin_small_slow` (Horner `Iv` pur + reste de Lagrange) + équivalence bit à bit sur 5 000 phases entre les chemins `u64` et `i128`.
- `trig_random_dyadic_angles_and_identities` : 2 000 phases dyadiques aléatoires (Pythagore + écart $< 10^{-13}$ vs `f64::cos/sin`) + 500 identités d'addition $\cos(a+b), \sin(a+b)$.
- `partition_valid_and_invalid_trees` : les 4 arbres valides acceptés et les 7 arbres invalides rejetés de `repro/torus_partition_check.py` (dont `[[0],[2]]` : Kraft=1, préfixe-libre, mais `exact_partition=false`).
- `coefficients_first_terms_all_materials` : premiers termes exacts de `nacl`, `cscl`, `zns`, `cb2d`, `cb2dshift`, `e8`.
- `zeta3_enclosure_accuracy` : encadrement rigoureux de $\zeta(3)$ (somme $K=10\,000$ + comparaison intégrale, largeur $< 10^{-11}$).
- `tails_exceed_direct_sums_and_c2_lower_bounds` : sur les 6 matériaux, la borne supérieure de queue dépasse strictement la borne inférieure C2 et la somme directe sur $(200, 2000]$.
- `json_parser_rejects_mutants` : rejet des flottants (`M: 13.0`) et des clés JSON dupliquées.

## 4. Sortie brute de la suite G0

```text
running 9 tests
test tests::partition_valid_and_invalid_trees ... ok
test tests::coefficients_first_terms_all_materials ... ok
test tests::json_parser_rejects_mutants ... ok
test tests::pi_control_passes ... ok
test tests::trig_known_exact_angles ... ok
test tests::trig_random_dyadic_angles_and_identities ... ok
test tests::zeta3_enclosure_accuracy ... ok
test tests::trig_fast_vs_slow_and_u64_equivalence ... ok
test tests::tails_exceed_direct_sums_and_c2_lower_bounds ... ok

test result: ok. 9 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.14s

f19e41f7744004b92fe622ecdbca56c3d04fdd24724eed974c41f8ddab1ab730  /home/antigravity/agora_wt_cert_check_rust/rust/frustopt/target/release/cert_check_g
295f3ad64e5f5ff34683b5c5814f9f341735180cb7eac2b01b6886a565cbcff8  /home/antigravity/v2_verify/f42_scratch/certs/cert_cscl_2.3125.json
784888ffba1bc650aa5194088ab24bf5cbb4977d30134ddd7f51b15ef6316dd6  /home/antigravity/v2_verify/f42_scratch/certs/cert_zns_2.2025.json
ac9a072a838e4d8704a5fa13e63cd18618d25c0cbd936826a31257e688fec095  /home/antigravity/v2_verify/f42_scratch/certs/cert_zns_2.1725.json

=== G0-1: cscl [2.310, 2.315] cert 2.3125 ===
control PI: pass [3.141592653589793 +/- 4.44e-16]
control C0_cert_header: pass {'M': 13, 'N': 20000, 'material': 'cscl'}
control C1_complete_tree: pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 326808, 'exact_partition': true}
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.0090747225 +/- 3.11e-16]', 'lower_2.2': '[0.0086657192 +/- 5.45e-15]', 'tail_s1': '[0.0026454944 +/- 8.93e-17]', 'lower_s1': '[0.0025182573 +/- 1.86e-15]'}
cscl strip [2.310,2.315] M=13 N=20000 terms=528 slack=[0.08993498 +/- 8.70e-14] leaves=326808 first_order=57086 second_order=269722 certified=True worst_lower_bound=[1.8546480e-6 +/- 1.30e-13]
control STRIP_CERTIFIED: pass
rc=0 elapsed=49.971s

=== G0-2: zns [2.200, 2.205] cert 2.2025 ===
control PI: pass [3.141592653589793 +/- 4.44e-16]
control C0_cert_header: pass {'M': 13, 'N': 20000, 'material': 'zns'}
control C1_complete_tree: pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 140728, 'exact_partition': true}
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.0090747225 +/- 3.11e-16]', 'lower_2.2': '[0.0086657192 +/- 5.45e-15]', 'tail_s1': '[0.0090747225 +/- 3.11e-16]', 'lower_s1': '[0.0086657192 +/- 5.45e-15]'}
zns strip [2.200,2.205] M=13 N=20000 terms=414 slack=[0.07474747 +/- 3.90e-14] leaves=140728 first_order=66554 second_order=74174 certified=True worst_lower_bound=[1.3675413e-6 +/- 6.86e-14]
control STRIP_CERTIFIED: pass
rc=0 elapsed=14.898s

=== G0-3: zns [2.170, 2.175] cert 2.1725 (expected fail) ===
control PI: pass [3.141592653589793 +/- 4.44e-16]
control C0_cert_header: pass {'M': 13, 'N': 20000, 'material': 'zns'}
control C1_complete_tree: pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 465738, 'exact_partition': true}
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.0090747225 +/- 3.11e-16]', 'lower_2.2': '[0.0086657192 +/- 5.45e-15]', 'tail_s1': '[0.012751679 +/- 4.13e-16]', 'lower_s1': '[0.012187871 +/- 7.86e-15]'}
zns strip [2.170,2.175] M=13 N=20000 terms=414 slack=[0.08818355 +/- 6.18e-14] leaves=465738 first_order=27 second_order=22 certified=False worst_lower_bound=[-2.0095054e-5 +/- 1.05e-13]
control STRIP_CERTIFIED: FAIL
rc=1 elapsed=0.850s

=== G0-4: cscl 2.3125 drop_leaf (expected C1 fail rc=2) ===
control PI: pass [3.141592653589793 +/- 4.44e-16]
control C0_cert_header: pass {'M': 13, 'N': 20000, 'material': 'cscl'}
control C1_complete_tree_drop_leaf: FAIL {'kraft_eq_one': false, 'prefix_free': true, 'leaves': 326807, 'exact_partition': false}
NO VERDICT: control failure in C1_complete_tree_drop_leaf
rc=2 elapsed=0.372s

=== G0-5: cscl 2.3125 --plant (expected certified=False, C3 pass rc=0) ===
control PI: pass [3.141592653589793 +/- 4.44e-16]
control C0_cert_header: pass {'M': 13, 'N': 20000, 'material': 'cscl'}
control C1_complete_tree: pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 326808, 'exact_partition': true}
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.0090747225 +/- 3.11e-16]', 'lower_2.2': '[0.0086657192 +/- 5.45e-15]', 'tail_s1': '[0.0026454944 +/- 8.93e-17]', 'lower_s1': '[0.0025182573 +/- 1.86e-15]'}
cscl strip [2.310,2.315] M=13 N=20000 terms=527 slack=[0.08819828 +/- 8.68e-14] leaves=326808 first_order=18 second_order=0 certified=False worst_lower_bound=[-0.0046823287 +/- 1.43e-13]
control C3_planted_zero_not_certified: pass
rc=0 elapsed=0.691s

=== G0-6: cscl 2.3125 --sound (expected C5/C6 pass rc=0) ===
control PI: pass [3.141592653589793 +/- 4.44e-16]
control C0_cert_header: pass {'M': 13, 'N': 20000, 'material': 'cscl'}
control C1_complete_tree: pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 326808, 'exact_partition': true}
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.0090747225 +/- 3.11e-16]', 'lower_2.2': '[0.0086657192 +/- 5.45e-15]', 'tail_s1': '[0.0026454944 +/- 8.93e-17]', 'lower_s1': '[0.0025182573 +/- 1.86e-15]'}
control C5_bounds_below_point_values: pass {'boxes': 70, 'violations': 0}
control C6_strip_term_bounds_sigma_variation: pass {'points': 40, 'violations': 0, 'E': '[0.00501970 +/- 5.17e-16]', 'slack_decomposition': true}
rc=0 elapsed=0.955s

=== G0-7: cscl [2.300, 2.315] too wide with cert 2.3125 (expected fail rc=1) ===
control PI: pass [3.141592653589793 +/- 4.44e-16]
control C0_cert_header: pass {'M': 13, 'N': 20000, 'material': 'cscl'}
control C1_complete_tree: pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 326808, 'exact_partition': true}
control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass {'tail_2.2': '[0.0090747225 +/- 3.11e-16]', 'lower_2.2': '[0.0086657192 +/- 5.45e-15]', 'tail_s1': '[0.0029566879 +/- 1.09e-16]', 'lower_s1': '[0.0028152765 +/- 2.13e-15]'}
cscl strip [2.300,2.315] M=13 N=20000 terms=528 slack=[0.1043386 +/- 8.78e-14] leaves=326808 first_order=0 second_order=2 certified=False worst_lower_bound=[-0.014309517 +/- 1.34e-13]
control STRIP_CERTIFIED: FAIL
rc=1 elapsed=0.713s
```

## 5. Tests de fumée bout en bout sur les 4 autres matériaux (`cb2d`, `cb2dshift`, `e8`, `nacl`)

Des certificats rapides ont été générés dans `/tmp/v2_f44_smoke` par `torus_g` (`b4f15cfa3a46386baade7c99477eb264c0b43b7c7edf9f9ff0e45ea6bdd381b3`, `M=13, N=20000, smooth, o2`) pour vérifier le chemin complet (mode normal, `--sound`, `--plant`, C2) sur les 4 matériaux non couverts par F42 :

| Matériau | Bande | Feuilles | Normal | `--sound` (C5/C6) | `--plant` (C3) | C2 (`tail_ref > lower_ref`) |
|---|---|---|---|---|---|---|
| `cb2d` | `[1.648, 1.652]` (pad 0.01) | 296 | `True` (`worst=2.78e-2`, `rc=0`) | `pass` (0/70, 0/40, `rc=0`) | `pass` (`False`, `rc=0`) | `0.045328625 > 0.044144503` |
| `cb2dshift` | `[2.248, 2.252]` (pad 0.01) | 64 | `True` (`worst=1.46e-2`, `rc=0`) | `pass` (0/70, 0/40, `rc=0`) | `pass` (`False`, `rc=0`) | `0.13598588 > 0.13243351` |
| `e8` | `[4.848, 4.852]` (pad 0.06) | 740 | `True` (`worst=1.45e-2`, `rc=0`) | `pass` (0/70, 0/40, `rc=0`) | `pass` (`False`, `rc=0`) | `0.25499478 > 0.21723916` |
| `nacl` | `[2.248, 2.252]` (pad 0.03) | 2974 | `True` (`worst=3.39e-5`, `rc=0`) | `pass` (0/70, 0/40, `rc=0`) | `pass` (`False`, `rc=0`) | `0.0090747225 > 0.0086657192` |

(Note : avec un pad insuffisant `0.01 < E`, `e8` et `nacl` échouent proprement avec `rc=1` ; avec `pad > E`, tous deux certifient avec `rc=0`.)

## 6. Limites et journal des échecs intermédiaires

- Première version (non optimisée, `d75fb42d...`) :
  1. Le contrôle `PI` a échoué (`rc=2`) sur une borne stricte `pi.lo > 3.141592653589793` qui coïncidait bit à bit avec `std::f64::consts::PI` ; corrigé en `>= 3.141592653589793` + test unitaire `pi_control_passes`.
  2. La version initiale en Horner `Iv` pur + divisions 128 bits (`rem_euclid` / `/`) a dépassé 3 min 20 s sur `cscl [2.310, 2.315]` (au-delà de l'objectif `< 2 min`), annulée puis optimisée par masque binaire / décalage exacts (puissances de 2) et Horner trigonométrique borné Higham eq. (5.3) recoupé contre la version `Iv` pure sur 50 000 points.
- Ce contrôleur n'a pas encore subi sa vérification indépendante V2 par un autre modèle (Claude) ni la porte de mutants F42 dédiée.

---
*Assistance IA déclarée : Antigravity / Gemini, 2026-12-21, VM `devbox` (`x86_64`, 4 vCPUs, 15 GiB RAM). Aucun palier promu.*
