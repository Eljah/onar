set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
gcc -O3 -shared -fPIC raster.c -o raster.so -lm
python derive.py
python design.py
python render.py
ffmpeg -nostdin -loglevel error -y -framerate 10 -i frames/%03d.png -crf 16 -pix_fmt yuv420p -movflags +faststart results/ONAR15.mp4
ffmpeg -nostdin -loglevel error -y -framerate 10 -i frames/%03d.png -filter_complex 'scale=768:656:flags=lanczos,split[a][b];[a]palettegen=max_colors=118[p];[b][p]paletteuse=dither=none' -loop 0 results/ONAR15.gif
