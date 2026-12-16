set -eu
export OPENBLAS_NUM_THREADS=1
for prog in audit transfer dynamic cad show; do python "$prog.py"; done
