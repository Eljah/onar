set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for file in audit42 verify42 resistance torque42 animate42 interface42 ../forester_v38/confirm ../forester_v38/pine; do python "$file.py"; done
