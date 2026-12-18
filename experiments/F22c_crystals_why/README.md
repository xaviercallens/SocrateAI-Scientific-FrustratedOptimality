# F22c — why does charged NaCl "sing" and not zinc blende? (handoff of 2026-12-18, producer Claude, unverified, tier X)
Files `PREREG.md` (sha256 20429189…, matches the handoff) and `RESULT.md` are as received; `scan_*.txt` are the Rust
scan outputs (`rust/zetascan`, 3 unit tests pass). After the scan, the answer of the note is: all three crystals have
rebellious zeros below t = 200 (NaCl 10, ZnS 13, CsCl 7), so H1–H3 are refuted and the question rested on a search that
stopped too low. The two new first zeros, ZnS 1.7617316271 + 12.3044394712 i and CsCl 1.8548841229 + 45.3097119727 i,
are floating point only. Their Rouché certification is the next step (see `LOG` of the round that follows).
