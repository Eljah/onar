set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
python ankle.py
python lite.py
python hipcad.py
python audit.py
python slope.py
python response.py
python lowering.py
bash video.sh
