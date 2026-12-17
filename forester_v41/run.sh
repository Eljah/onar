set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for f in path41 relay audit41 verify41 drag animate41 ../forester_v38/confirm ../forester_v38/pine; do python "$f.py"; done
