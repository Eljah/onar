set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
for f in transfer roll draw ../forester_v38/confirm ../forester_v38/pine; do python "$f.py"; done
