set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
for prog in packagecad recover supports seat limits push energy arms verify gif side; do
 python "$prog.py"
done
