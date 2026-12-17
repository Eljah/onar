set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for f in comparison45 stock45 options45 audit45 draw45 ../forester_v38/confirm ../forester_v38/pine;do python "$f.py"; done
