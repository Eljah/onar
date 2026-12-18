set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for f in audit49 low49 balance49 knee49 draw49 ../forester_v38/confirm ../forester_v38/pine;do python "$f.py"; done
