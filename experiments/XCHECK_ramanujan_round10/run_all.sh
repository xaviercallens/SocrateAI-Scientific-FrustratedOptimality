#!/bin/bash
# Replays the five scripts (Python standard library only, about one minute) and rebuilds TABLE.md.
# Exit code 0 only if every script exits 0.
cd "$(dirname "$(readlink -f "$0")")" || exit 2
rc=0
for n in 115 116 117 123 130; do
  python3 "h$n.py" > "outputs/h${n}_output.json" 2> "outputs/h${n}_stderr.txt" || rc=1
done
python3 make_table.py || rc=1
exit $rc
