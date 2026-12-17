set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for f in audit46 draw46 ../forester_v38/confirm ../forester_v38/pine;do python "$f.py"; done
