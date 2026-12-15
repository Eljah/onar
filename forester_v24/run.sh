set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
python layout.py
python validate.py
python roll.py
python fast.py
python boost.py
python sizing.py
python movie.py
