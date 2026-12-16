#!/bin/bash
# It11 (N3): Arb enclosure of the gap m_X - m_mcc for each refined best non-lattice configuration X (scratch/refined).
# Usage: bash it11_cert.sh k2 k3 ...   (appends one JSON line per configuration to it11_cert_output.jsonl)
cd "$(dirname "$0")"
for kk in "$@"; do
  for f in scratch/refined/${kk}_a*.json; do
    a=$(echo $f | sed 's/.*_a\([0-9.]*\)\.json/\1/')
    taskset -c 2,3 nice -n 10 /mnt/data/xdev-cache/venv-arb/bin/python cert_config.py $a $f | sed "s#^{#{\"file\": \"$f\", #" >> it11_cert_output.jsonl
  done
done
