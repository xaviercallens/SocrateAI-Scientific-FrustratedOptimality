# Lean

Statut (14 déc. 2026) : `D5D6Uniqueness.lean` **type** et D5, D6 sont démontrés (Tier A *proposé*, relecture en
attente). S1, S2, U1 restent `sorry`. `LeechZeros.lean` et `LadderE1.lean` n'ont pas été compilés.
Mathlib épinglé au commit `85e3a25e00` (toolchain `v4.34.0-rc2`).
Compilation faite sans `lake` (disque plein) : `LEAN_PATH` pointant vers un build Mathlib existant du même commit, puis `lean <fichier>`.

Fichiers :
- `LeechZeros.lean` — F1 (énoncés ; preuve Lean d'un certificat Arb = chantier long).
- `D5D6Uniqueness.lean` — D5, D6 (conditionnels RH/GRH), S1–S2, U1 (Montgomery).
- `LadderE1.lean` — Stepanov–Bombieri sur F_q[X] et spécification `MultiplicityEngine`.

Mise à jour (16 déc., v3.7.0) : `LeechCoeff`, `LeechTau`, `LeechM2b`, `LeechZeta`, `LeechHecke` compilent sans `sorry`
(tier A proposé, non accepté), hors `lake build` ; voir `LEECH_*_VERIFY.md`.
