set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
python envelope.py
python frame.py
python seat.py
python limits.py
python arms.py
python energy.py
python roll.py
python verify.py
python visual.py
