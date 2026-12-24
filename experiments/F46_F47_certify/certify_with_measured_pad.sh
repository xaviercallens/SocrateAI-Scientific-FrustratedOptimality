#!/bin/bash
# Search + interval check of one strip, with the pad MEASURED instead of bounded (added 23 Dec 2026, see the addendum of RESULT.md).
# The old rule (pad >= a bound of the strip term E) is not sufficient in general and far too large for sparse structures.
# The checker's slack on the strip does not depend on the leaves of the certificate, so:
#   1. search with pad 0: prints the search slack S0 at the centre, and writes a certificate (the cheapest search);
#   2. checker on that certificate: prints its slack S1 on the strip (it normally REJECTS this certificate: expected);
#   3. pad = (S1 - S0) + MARGIN, search again, check again. Only step 3 decides.
# Usage: certify_with_measured_pad.sh MATERIAL SIGMA WIDTH [NODE_CAP] [CORES]   (run from the repository root, binaries built)
set -u
mat=$1; s=$2; w=$3; cap=${4:-20000000}; cores=${5:-4,5}; MARGIN=0.0003
T=rust/frustopt/target/release/torus_g; K=rust/frustopt/target/release/cert_check_g
s1=$(python3 -c "print(f'{$s-$w/2:.4f}')"); s2=$(python3 -c "print(f'{$s+$w/2:.4f}')"); name=cert_${mat}_$(printf '%.4f' $s).json
d0=$(mktemp -d); d1=$(mktemp -d)
echo "== $mat strip [$s1,$s2]"
out0=$(taskset -c $cores nice -n 19 $T $mat 13 20000 $s $s 0.1 $cap 0 $d0 smooth o2); echo "pad 0 : $out0"
case "$out0" in *CERT_NO_ZERO*) ;; *) echo "search UNDECIDED at pad 0: nothing to measure, strip not certified"; exit 3;; esac
S0=$(echo "$out0" | sed -n 's/.* slack=\([0-9.]*\).*/\1/p')
chk0=$(taskset -c $cores nice -n 19 $K $mat $d0/$name $s1 $s2 | grep " strip \["); S1=$(echo "$chk0" | sed -n 's/.* slack=\[\([0-9.]*\).*/\1/p')
pad=$(python3 -c "print(f'{max($S1-$S0,0)+$MARGIN:.5f}')")
echo "search slack S0=$S0  checker slack S1=$S1  pad=$pad"
out1=$(taskset -c $cores nice -n 19 $T $mat 13 20000 $s $s 0.1 $cap $pad $d1 smooth o2); echo "padded: $out1"
case "$out1" in *CERT_NO_ZERO*) ;; *) echo "search UNDECIDED with the measured pad: strip not certified"; exit 3;; esac
sha256sum $d1/$name | sed "s#$d1/##"
taskset -c $cores nice -n 19 $K $mat $d1/$name $s1 $s2 | tail -2; rc=${PIPESTATUS[0]}; echo "check rc=$rc"
echo "certificates left in $d0 and $d1: delete them by hand"; exit $rc
