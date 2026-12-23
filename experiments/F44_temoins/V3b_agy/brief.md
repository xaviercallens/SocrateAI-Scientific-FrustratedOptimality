You are an independent verifier from a different model family (not the producer). Try to refute, not to confirm.

Repository: current directory, detached at origin/main. Your earlier V3 pass (experiments/F44_temoins/V3_agy/REPORT.md)
left two rungs of F44 not replayed because of a 10-minute limit per command:
  (1) W3: e8, sigma = 4.45, strip [4.4475, 4.4525], search pad 0.25
  (2) W2: cb2dshift, sigma = 2.05, strip [2.0475, 2.0525], search pad 0.03
The producer's commands are in experiments/F44_temoins/E123/run_w123.sh, its outputs in E123/w123_output.txt and the
certificate hashes in E123/certs_sha256.txt.

Tasks:
1. Build rust/frustopt (cargo build --release --bin torus_g --bin cert_check_g) from this checkout. Record the
   SHA-256 of both source files.
2. For each of the two rungs: run the search (torus_g ... 13 20000 <s> <s> 0.1 20000000 <pad> <outdir> smooth o2),
   hash the certificate, compare with certs_sha256.txt, then run cert_check_g on the strip and record every control
   line, the leaf counts, slack, worst lower bound and the exit code. Compare with w123_output.txt line by line.
   These runs take 15 to 40 minutes each: there is NO 10-minute limit this time. Start each one as a background
   process with nohup, redirect to a log, and poll every few minutes until it ends. Do not stop early.
3. On each certificate run one negative control of your choice (for example a strip shifted to contain a region
   the certificate does not cover, or a deleted leaf) and report that the checker rejects it.
4. Say what is NOT verified.

Rules: ONE job at a time; use only CPU core 3: prefix every heavy command with "taskset -c 3 nice -n 19".
Do not modify any tracked file. Write REPORT.md (French or English, with a verdict table), your commands and raw logs
into OUT = OUT/ . Delete the certificate JSON files after hashing and
checking only if they exceed 200 MB; otherwise leave them in OUT. NO commit, NO push, NO pull request, NO comment,
no contact with any third party. Promote no tier.
