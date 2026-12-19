#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for f in base52 audit52 verify52 sensitivity52 compact52 draw52 ../forester_v38/confirm ../forester_v38/pine
do
 python "$f.py"
done
cmp pine.csv ../forester_v51/pine.csv
cmp checks.csv ../forester_v51/checks.csv
