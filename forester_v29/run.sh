set -eu
export OPENBLAS_NUM_THREADS=1
for prog in steps compare continue_up dynamic walktest compromise movie; do python "$prog.py"; done
