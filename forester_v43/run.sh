set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for f in check43 steps43 exit43 margin43 draw43 ../forester_v38/confirm ../forester_v38/pine; do python "$f.py"; done
