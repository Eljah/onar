set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
for script in payload trial ground split size verify37 plot37; do python "$script.py"; done
