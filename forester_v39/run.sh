set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
for file in validate draw ../forester_v38/confirm ../forester_v38/pine; do python "$file.py"; done
