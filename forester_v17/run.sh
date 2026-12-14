set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
python balance.py
python audit.py
bash build.sh
python performance.py
