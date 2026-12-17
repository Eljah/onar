set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for f in limits47 previous47 audit47 draw47 ../forester_v38/confirm ../forester_v38/pine;do python "$f.py"; done
