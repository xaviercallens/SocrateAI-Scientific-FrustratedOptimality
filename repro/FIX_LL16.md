# Correctif des défauts LL-16 (audit Antigravity / Gemini du 17 déc. 2026)

*Proposé le 18 déc. 2026 par un modèle de langage (Claude, Anthropic). Non relu par une personne. Aucun tier promu.
À faire vérifier par un autre modèle ou une personne avant fusion (règle producteur ≠ vérificateur).*

| Défaut | Correctif | Test de mutation (`repro/test_controls.py`) |
|---|---|---|
| D1 — `.4f` arrondit vers le haut une borne inférieure | `certify_Z.py`, `certify_1000.py` impriment la borne arrondie **vers le bas** (`floor_str`) ; les JSON restent identiques (vérifié : `certify_Z.py` relancé, `certificate.json` identique à l'archive) | borne 12,6864 sur le carré #45 rejetée |
| D2a — `numeric.py` ne compare que le verdict oui/non | `controls.compare_certificate` : tous les champs de la revendication doivent être identiques à l'archive (sauf les boules imprimées) ; en plus, contrôles sémantiques : enroulement qui encadre 1, marge > 0, borne ≤ bord gauche exact du carré (en double), carrés disjoints, à droite de Re s = 12 | `re_lower_bound` 13,4 ; enroulement falsifié ou égal à 2 ; carré dupliqué ; carré non certifié ; carré qui traverse 12 ; marge falsifiée ou négative |
| D2b — `prints("OK")` accepte « NOT OK » | `controls.exact_line` : la ligne attendue doit être une ligne entière, et aucune ligne ne doit contenir FAIL, NOT OK ou ERROR | « EVERYTHING FAILED - NOT OK », « NOT OK », « SOME FAIL 50 / 51 » |
| D2c — disques Lean agrandis ou dupliqués acceptés | `numeric.py` épingle la liste des 51 disques (`repro/LEAN_BOXES_SHA256`) et vérifie en rationnels exacts : 51 disques, deux à deux disjoints, Re(c) − r > 12 ; le script Krawczyk fait les mêmes vérifications et exige que le zéro listé soit dans le disque | rayon du disque #0 doublé ; 51 copies du disque #0 ; 50 disques ; disque qui traverse 12 |
| D3 — `axiom` / `sorry` non référencés acceptés ; écrasement dans `check_axioms.py` | `repro/scan_sources.py` (appelé par `lean.sh`) refuse `axiom`, `sorry`, `admit`, `native_decide`, `implemented_by`, `extern`, `unsafe` hors commentaires et chaînes dans tous les modules construits ; `lean.sh` échoue si la construction annonce `declaration uses 'sorry'` ; `check_axioms.py` refuse les réponses dupliquées et toute occurrence de `sorryAx` | mutant L1 (axiome + sorry ajoutés à `LeechZeros.lean`) ; ligne `sorryAx` masquée par une ligne propre ; réponse manquante ; fichier d'audit vide |
| D4 — `lean.yml` documenté mais absent | `REPRODUCE.md` corrigé : le niveau 2 n'est pas refait sur GitHub | — |

Résultat local : `python3 -I repro/test_controls.py` → 30/30. Non testé ici : `repro/lean.sh` et `repro/numeric.py` de bout en
bout (Lean et 5 min d'Arb) ; à relancer sur ta machine. `repro/LEAN_BOXES_SHA256` est à refaire si les disques changent.

Limite connue : `scan_sources.py` est une analyse de texte. Une vérification par l'environnement Lean (toutes les
déclarations des modules construits, comme dans `LEECH_KERNEL_REPLAY.md`) reste la bonne solution à terme.
