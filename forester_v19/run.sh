set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
for module in balance test audit trials checks grade power cad; do python "$module.py"; done
bash build.sh
