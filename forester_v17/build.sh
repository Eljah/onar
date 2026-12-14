set -eu
export OPENBLAS_NUM_THREADS=1
mkdir -p results
gcc -O3 -shared -fPIC raster.c -o raster.so -lm
python render.py
ffmpeg -nostdin -loglevel error -y -framerate 16 -i frames/%03d.png -crf 16 -pix_fmt yuv420p -movflags +faststart results/ONAR17.mp4
ffmpeg -nostdin -loglevel error -y -framerate 16 -i frames/%03d.png -filter_complex 'scale=800:640:flags=lanczos,split[a][b];[a]palettegen=max_colors=118[p];[b][p]paletteuse=dither=none' -loop 0 results/ONAR17.gif
