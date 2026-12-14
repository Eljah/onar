set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
for mod in size strength cad weight draw verify; do python "$mod.py"; done
