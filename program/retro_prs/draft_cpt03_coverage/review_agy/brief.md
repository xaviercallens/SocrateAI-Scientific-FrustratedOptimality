You are an independent verifier from a different model family. You did not write this work. Try to refute it.

Repository: the current directory is a checkout (detached, commit a6763b32) of a third-party repository.
Work under review: the directory research/independent/cp-t03-sample-coverage/ (README.md, coverage.mjs, coverage.json,
rust/, rust_runs.txt, SHA256SUMS). It audits computations/CP-T03/check.js, which must stay unmodified.

Tasks:
1. Check SHA256SUMS. Re-run: node research/independent/cp-t03-sample-coverage/coverage.mjs > OUT/coverage_replay.json
   (about one minute) and compare with coverage.json byte for byte.
2. Recompute with YOUR OWN code (Python integers, no floats, do not import or copy coverage.mjs) the sample of line 23
   of check.js for M = 125 and 625: number of distinct triples, multiplicities, distinct residues per coordinate,
   distinct values of top(t, M), periodicity, whether (0,0,0) is drawn, whether the second coordinate is ever
   divisible by 5. Compare each number with the README table.
3. Read coverage.mjs: are the five textual hooks faithful (do they change what check.js computes)? Is any reported
   count an artefact of the instrumentation?
4. Read rust/src/main.rs against lines 15-40 of check.js: is the port faithful? Build it (cargo build --release in
   rust/) and re-run the short runs of rust_runs.txt (everything except "full 625", which takes 30 minutes: do NOT run
   it). Write at least two mutants of your own in a COPY of main.rs and say whether the program detects them.
   Independently enumerate M = 5 and M = 25 fully with your own Python code for at least the "grade" and
   "monic target" assertions, and if time allows M = 125.
5. Check every sentence of README.md that describes an output against the output itself, line by line. Check that
   the wording is measured (supporting verification, not a theorem) and that "What this does not establish" is complete.
6. Say what is NOT verified by your pass.

Rules: one job at a time, nice -n 19, cores 0-3 only. Each command under 8 minutes. Do not modify any file in the
checkout. Write everything (REPORT.md in English with a verdict table, your scripts, raw logs) into
OUT = OUT/ . NO commit, NO push, NO pull request, NO comment anywhere,
no network contact with any third party. Promote no tier.
