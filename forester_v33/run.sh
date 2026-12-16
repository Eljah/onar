set -eu
export OPENBLAS_NUM_THREADS=1
for f in verify inspect33 profile33 active balance transfer test33 movie plot
do
 python "$f.py"
done
