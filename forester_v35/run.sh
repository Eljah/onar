set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
for s in geometry anchors balance35 check final35 radius work35 plot35; do python "$s.py"; done
