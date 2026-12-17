# Lean

Statut (17 déc. 2026). Compiler et contrôler : `repro/lean.sh` depuis la racine du dépôt (voir `REPRODUCE.md`).
Toolchain `v4.34.0-rc2`, Mathlib `85e3a25e00`, autres dépendances dans `lake-manifest.json`.

- `Leech*.lean` : sans `sorry`, tier A (LL-14) ; tableau des jalons dans le `README.md` de la racine, vérifications dans
  `LEECH_*_VERIFY.md`.
- `D5D6Uniqueness.lean` : D5, D6 démontrés (tier A *proposé*) ; S1, S2, U1 restent `sorry`.
- `LadderE1.lean` : les énoncés typent depuis le 17 déc. 2026 (LL-15) ; aucun n'est démontré.

Fichiers :
- `LeechZeros.lean` — F1 (énoncés figés, démontrés à partir de M1, M3 et M4).
- `D5D6Uniqueness.lean` — D5, D6 (conditionnels RH/GRH), S1–S2, U1 (Montgomery).
- `LadderE1.lean` — Stepanov–Bombieri sur F_q[X] et spécification `MultiplicityEngine`.
