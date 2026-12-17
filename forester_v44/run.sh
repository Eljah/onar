set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for f in verify44 handoff clearance44 compact variant draw44 ../forester_v38/confirm ../forester_v38/pine;do python "$f.py"; done
