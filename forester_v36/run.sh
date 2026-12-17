set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
for file in compare sector regression trace tune traction chart; do python "$file.py"; done
