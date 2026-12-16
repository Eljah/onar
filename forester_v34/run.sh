set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
python search.py
python lock.py
python regression.py
python plot.py
