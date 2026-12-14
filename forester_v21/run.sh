set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
for step in trials balance size drive scan check cad verify speed draw; do python "$step.py"; done
