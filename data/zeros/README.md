# Certified zero table (P3)

**Tier B proposed, set by nobody.** Producer: Claude (Opus 5.5), 22 Dec 2026. Verification due: agy, then Xav.

One file per structure (`nacl.json`, `cscl.json`, `zns.json`, `diamond.json`): for each zero, the centre, a radius
(10⁻⁸), multiplicity 1, the Rouché data (M, |F(c)|, |F′(c)|, lhs, rhs, R₁, e), the certificate it comes from with its
sha256 and the sha256 of the script that produced it, and the code version. Columns `derived` (t/T and the offset to the
nearest multiple) are **derived, not certified**, and are marked as such in every entry.

`completeness.json` holds the certified zero *counts* per rectangle, by the argument principle. Only the NaCl rectangle
of Theorem 3 is there (7 zeros); the CsCl and ZnS rectangles of F45 are listed with `certified_zero_count: null`
because stage B has not been run.

`check_table.py` is a standalone verifier: python-flint only, it re-derives every Rouché inequality from the crystal's
theta series and never imports or runs the search code. `check_table.py --mutants` builds 10 falsified tables and
requires that all 10 be rejected.

```
/mnt/data/xdev-cache/venv-arb/bin/python3 -I data/zeros/check_table.py            # 5 entries, 0 rejected
/mnt/data/xdev-cache/venv-arb/bin/python3 -I data/zeros/check_table.py --mutants  # 10/10 rejected
```

Outputs: `check_table_output.txt`, `check_table_mutants_output.txt`.

**Producer error found by the mutation test and fixed before this was committed:** the first version of `check_table.py`
accepted mutant 5 (R₁ inflated to 2.0), because it did not check that the Cauchy disc |s − c| ≤ R₁ stays inside the
region where M = ζ_{Z³}(Re c − R₁) is a valid majorant. The guard `Re c − R₁ > 1.51` was added. Without the mutation
test the hole would not have been visible: the five real certificates passed either way.

Sources of the certificates: F22b (`nacl`, `diamond`), F22c (`cscl`, `zns`). No zero is listed without a certificate
that this checker re-reads.
