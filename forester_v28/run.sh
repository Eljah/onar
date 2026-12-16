set -eu
export OPENBLAS_NUM_THREADS=1
for prog in cad dynamic seatcheck cycle bearing walktest show; do python "$prog.py"; done
