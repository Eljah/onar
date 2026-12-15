set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
python layout.py
python audit.py
python stress.py
python thermal.py
python chart.py
