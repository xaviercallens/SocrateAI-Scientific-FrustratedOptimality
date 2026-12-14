# leech_scan — seconde implémentation (Rust, f64, non certifiée)

Recherche F1-bis (12,1 ≤ Re s ≤ 13,5, 0 < Im s ≤ 200) en Rust pur, sans dépendance, 8 fils.
ζ par Euler-Maclaurin ; Z(s) = (65520/691)(ζ(s)ζ(s−11) − Σ_{n≤500} τ(n) n^{−s}).

    CARGO_TARGET_DIR=/mnt/data/xdev-cache/cargo-target/leech_scan cargo build --release
    $CARGO_TARGET_DIR/release/leech_scan > rust_zeros_output.txt
    python3 -I compare.py rust_zeros_output.txt ../../experiments/F1_leech_zeros/zeros_ext.json

Résultat (14 déc. 2026) : 14 zéros en 0,3 s (Python/Arb : 184 s), écart avec Python : voir `compare_output.txt`.
**Aucune certification** : f64 seulement. Le certificat reste celui d'Arb (`certify_ext.py`). Un moteur Rust
d'enclosures (arithmétique de boules, ζ rigoureuse) est la phase 2 du plan Numerica, pas encore écrite.
