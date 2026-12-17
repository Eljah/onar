set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
for file in confirm pine scan limbs shift draw; do python "$file.py"; done
